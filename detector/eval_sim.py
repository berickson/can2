"""Evaluate a trained can pose model on a sim run with exact ground truth.

    python detector/eval_sim.py --model runs/pose/x/weights/best.pt --data ~/can_data/sim/eval_s201 \
        --out detector/results/x [--imgsz 1280]

Reports, per camera-to-can distance bin: detection recall/precision for full cans, and
floor-position error of standing (and lying) cans that were detected, for
- rays: keypoints cast onto the floor with the exact camera pose,
- rays_noisy: same with camera tilt/roll off by N(0, 0.5 deg) and height by N(0, 5 mm),
  roughly how well the robot knows its own camera pose,
- pnp: PnP from the 8 keypoints (camera frame), placed on the floor with the noisy pose,
- fused: inverse-variance blend of rays_noisy and pnp (see fuse()).

Also per bin: keypoint pixel error (matched standing cans, GT points with visibility 2, so out-of-frame
points don't count) and median keypoint confidence; recall over all cans including partial ones; and an
overhead table by camera pitch. Works with 8- and 9-keypoint models and labels (point 8 = lid centre).
"""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blur import motion_blur  # noqa: E402
from can_geometry import floor_from_rays, lying_center, pose_from_pnp  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True)
ap.add_argument("--data", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--imgsz", type=int, default=1280)
ap.add_argument("--conf", type=float, default=0.25)
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--device", default=None)
ap.add_argument("--blur-px", type=float, default=0.0, help="apply linear motion blur of this length to every image")
ap.add_argument("--blur-deg", type=float, default=0.0, help="blur direction, 0 = horizontal (pan)")
args = ap.parse_args()

from ultralytics import YOLO  # noqa: E402

BINS = [0.0, 0.25, 0.4, 0.6, 0.8, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0]
PITCH_BINS = [0, 30, 45, 60, 75, 91]
rng = np.random.default_rng(0)


def rotm(axis, ang):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K


def fuse(e_rays, e_pnp, cam_t, tilt_sigma=np.radians(0.5), size_sigma=0.012):
    """Inverse-variance blend of the floor-ray and PnP estimates. Floor-ray error from a
    tilt error grows like (d^2 + h^2) / h; PnP error grows like d times the can-size spread."""
    if e_rays is None or e_pnp is None:
        return e_rays if e_pnp is None else e_pnp
    h = cam_t[2]
    d = np.linalg.norm((e_rays - cam_t)[:2])
    s_r = (d * d + h * h) / h * tilt_sigma + 0.002
    s_p = size_sigma * np.hypot(d, h) + 0.002
    w_r, w_p = 1 / s_r**2, 1 / s_p**2
    out = (w_r * e_rays + w_p * e_pnp) / (w_r + w_p)
    out[2] = 0.0
    return out


def iou(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9)


model = YOLO(args.model)
data = Path(args.data).expanduser()
files = sorted((data / "labels").glob("*.json"))
if args.limit:
    files = files[: args.limit]

rows = []  # one row per GT can
n_fp = np.zeros(len(BINS) - 1)
for i0 in range(0, len(files), 16):
    batch = [json.loads(f.read_text()) for f in files[i0 : i0 + 16]]
    imgs = [str(data / b["image"]) for b in batch]
    if args.blur_px > 0:
        imgs = [motion_blur(cv2.imread(im), args.blur_px, args.blur_deg) for im in imgs]
    preds = model.predict(imgs, imgsz=args.imgsz, conf=args.conf, verbose=False, device=args.device)
    for rec, pr in zip(batch, preds):
        K = np.array(rec["K"])
        R = np.array(rec["cam_R_world_cv"])
        t = np.array(rec["cam_t_world"])
        W, H = rec["width"], rec["height"]
        # the camera pose as the robot would know it
        Rn = rotm(R[:, 0], np.radians(rng.normal(0, 0.5))) @ rotm(R[:, 2], np.radians(rng.normal(0, 0.5))) @ R
        tn = t + np.array([0, 0, rng.normal(0, 0.005)])
        boxes = pr.boxes.xyxy.cpu().numpy()
        cls = pr.boxes.cls.cpu().numpy().astype(int)
        nk = model.model.kpt_shape[0] if hasattr(model.model, "kpt_shape") else 8
        kxy = pr.keypoints.xy.cpu().numpy() if pr.keypoints is not None else np.zeros((0, nk, 2))
        kcf = pr.keypoints.conf.cpu().numpy() if pr.keypoints is not None and pr.keypoints.conf is not None else np.ones((len(boxes), nk))
        used = set()
        gts = rec["cans"]
        for g in gts:
            gb = [max(g["bbox_amodal"][0], 0), max(g["bbox_amodal"][1], 0), min(g["bbox_amodal"][2], W), min(g["bbox_amodal"][3], H)]
            best, bj = 0.0, -1
            for j, b in enumerate(boxes):
                if j in used:
                    continue
                v = iou(gb, b)
                if v > best:
                    best, bj = v, j
            pitch = float(np.degrees(np.arcsin(-R[2, 2])))  # camera pitch down
            row = {"dist": g["dist_cam"], "pose": g["pose"], "partial": g["partial"], "vis": g["visible_pixels"], "det": best >= 0.5,
                   "pitch": pitch}
            if row["det"]:
                used.add(bj)
                row["cls_ok"] = int(cls[bj]) == (0 if g["pose"] == "standing" else 1)
                if g["pose"] == "standing" and cls[bj] == 0:
                    gk = np.array(g["keypoints"], float)
                    n = min(len(gk), kxy.shape[1])
                    sel = gk[:n, 2] == 2
                    if sel.any():
                        e = np.linalg.norm(kxy[bj][:n][sel] - gk[:n][sel, :2], axis=1)
                        row["kp_err"] = float(np.median(e))
                        row["kconf"] = float(np.median(kcf[bj][:n][sel]))
                        if n > 8 and sel[8]:
                            row["kp8_err"], row["kp8_conf"] = float(e[-1]), float(kcf[bj][8])
                gt = np.array(g["floor_world"])
                if g["pose"] == "standing" and cls[bj] == 0:
                    e = floor_from_rays(K, R, t, kxy[bj], kcf[bj])
                    row["err_rays"] = None if e is None else float(np.linalg.norm((e - gt)[:2]))
                    e = floor_from_rays(K, Rn, tn, kxy[bj], kcf[bj])
                    row["err_rays_noisy"] = None if e is None else float(np.linalg.norm((e - gt)[:2]))
                    p = pose_from_pnp(K, kxy[bj], kcf[bj])
                    # PnP gives the can in the camera frame; placing it on the floor still uses
                    # the (noisy) camera pose, but its error grows only like d * tilt error.
                    pw = None if p is None else tn + Rn @ p
                    row["err_pnp"] = None if pw is None else float(np.linalg.norm((pw - gt)[:2]))
                    f = fuse(e, pw, tn)
                    row["err_fused"] = None if f is None else float(np.linalg.norm((f - gt)[:2]))
                elif g["pose"] == "lying" and cls[bj] == 1:
                    r = lying_center(K, R, t, kxy[bj])
                    row["err_lying"] = None if r is None else float(np.linalg.norm((r[0] - gt)[:2]))
            rows.append(row)
        # unmatched predictions = false positives, binned by where they claim the can is
        for j in range(len(boxes)):
            if j in used:
                continue
            e = floor_from_rays(K, R, t, kxy[j], kcf[j]) if cls[j] == 0 else None
            dd = np.linalg.norm(e - t * [1, 1, 0]) if e is not None else 9.9
            n_fp[min(np.searchsorted(BINS, dd) - 1, len(BINS) - 2)] += 1


def med(v):
    v = [x for x in v if x is not None]
    return float(np.median(v)) if v else None


def stats(v):
    v = np.array([x for x in v if x is not None]) * 1000
    if len(v) == 0:
        return None
    return {"n": int(len(v)), "median_mm": float(np.median(v)), "p90_mm": float(np.percentile(v, 90)), "mean_mm": float(v.mean())}


table = []
for b0, b1 in zip(BINS[:-1], BINS[1:]):
    inb = [r for r in rows if b0 <= r["dist"] < b1]
    full = [r for r in inb if not r["partial"]]
    st = [r for r in full if r["pose"] == "standing" and r["det"]]
    ly = [r for r in full if r["pose"] == "lying" and r["det"]]
    table.append({
        "bin": f"{b0:g}-{b1:g} m",
        "full_cans": len(full),
        "recall_full": (sum(r["det"] for r in full) / len(full)) if full else None,
        "recall_partial": (sum(r["det"] for r in inb if r["partial"]) / max(1, sum(r["partial"] for r in inb))) if any(r["partial"] for r in inb) else None,
        "pose_class_acc": (sum(r.get("cls_ok", False) for r in full if r["det"]) / max(1, sum(r["det"] for r in full))) if full else None,
        "rays": stats(r.get("err_rays") for r in st),
        "rays_noisy": stats(r.get("err_rays_noisy") for r in st),
        "pnp": stats(r.get("err_pnp") for r in st),
        "fused": stats(r.get("err_fused") for r in st),
        "lying": stats(r.get("err_lying") for r in ly),
        "recall_all": (sum(r["det"] for r in inb) / len(inb)) if inb else None,
        "cans_all": len(inb),
        "kp_err_px": med(r.get("kp_err") for r in inb if r["det"]),
        "kconf": med(r.get("kconf") for r in inb if r["det"]),
    })
ptable = []
for b0, b1 in zip(PITCH_BINS[:-1], PITCH_BINS[1:]):
    inb = [r for r in rows if b0 <= r["pitch"] < b1]
    ptable.append({"bin": f"{b0}-{min(b1, 90)} deg", "cans": len(inb),
                   "recall_all": (sum(r["det"] for r in inb) / len(inb)) if inb else None,
                   "recall_full": (sum(r["det"] for r in inb if not r["partial"]) / max(1, sum(not r["partial"] for r in inb))) if inb else None,
                   "kp_err_px": med(r.get("kp_err") for r in inb if r["det"]), "kconf": med(r.get("kconf") for r in inb if r["det"]),
                   "kp8_err_px": med(r.get("kp8_err") for r in inb if r["det"]),
                   "pnp_mm": stats(r.get("err_pnp") for r in inb if r["det"] and r["pose"] == "standing")})
out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
summary = {"model": args.model, "data": str(data), "images": len(files), "imgsz": args.imgsz,
           "false_positives": int(n_fp.sum()), "false_positives_per_image": float(n_fp.sum() / max(1, len(files))), "bins": table, "pitch_bins": ptable}
(out / "eval.json").write_text(json.dumps(summary, indent=1))


def f(x, k="median_mm"):
    return "-" if x is None else f"{x[k]:.1f}"


lines = [f"Model `{Path(args.model).name}` on `{data.name}` ({len(files)} images, imgsz {args.imgsz}). "
         f"False positives: {int(n_fp.sum())} ({n_fp.sum() / max(1, len(files)):.3f}/image).", "",
         "| distance | full cans | recall full | recall partial | recall all | kp err px | kp conf | rays, exact pose: median / p90 mm | rays, noisy pose | PnP, noisy pose | fused, noisy pose | lying (exact pose) median mm |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]


def g(x, fmt="{:.3f}"):
    return "-" if x is None else fmt.format(x)


for r in table:
    rf = "-" if r["recall_full"] is None else f"{r['recall_full']:.3f}"
    rp = "-" if r["recall_partial"] is None else f"{r['recall_partial']:.3f}"
    lines.append(f"| {r['bin']} | {r['full_cans']} | {rf} | {rp} | {g(r['recall_all'])} | {g(r['kp_err_px'], '{:.1f}')} | {g(r['kconf'], '{:.2f}')} | {f(r['rays'])} / {f(r['rays'], 'p90_mm')} | "
                 f"{f(r['rays_noisy'])} / {f(r['rays_noisy'], 'p90_mm')} | {f(r['pnp'])} / {f(r['pnp'], 'p90_mm')} | "
                 f"{f(r['fused'])} / {f(r['fused'], 'p90_mm')} | {f(r['lying'])} |")
lines += ["", "By camera pitch (down):", "",
          "| pitch | cans | recall all | recall full | kp err px | kp conf | lid-centre err px | PnP noisy median mm |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
for r in ptable:
    lines.append(f"| {r['bin']} | {r['cans']} | {g(r['recall_all'])} | {g(r['recall_full'])} | {g(r['kp_err_px'], '{:.1f}')} | "
                 f"{g(r['kconf'], '{:.2f}')} | {g(r['kp8_err_px'], '{:.1f}')} | {f(r['pnp_mm'])} |")
(out / "eval.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
