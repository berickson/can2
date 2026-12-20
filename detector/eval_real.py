"""Compare pose models on saved real OAK-D frames, the way the camera runs them.

    python detector/eval_real.py --models ~/can_data/runs/n640_v2/weights/best.pt ~/can_data/runs/n640_v3/weights/best.pt \
        --dirs ~/can_data/real/depth_check ~/can_data/real/track --out detector/results/real_round3

Each 1280x720 JPG is shrunk to 640x360 and padded to 640x384 like the on-device ImageManip, run through the PyTorch
model, and decoded with live_oak_nn.decode (the blob's decoder), so the numbers match the device up to FP16.
Per frame and model: confident detections (conf >= --min-conf), keypoint confidence of standing cans, PnP distance and
fit, and where the frame has a saved stereo depth map (*_depth.npy from depth_check.py), the stereo / PnP ratio on the
can's front face (1.00 = keypoints match the real can's size). Frames are split by head tilt at capture (overhead =
tilt below -60 deg) when the JSON has joints_at_capture.
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from can_geometry import pnp_pose  # noqa: E402
from depth_check import stereo_ratio  # noqa: E402
from live_oak_nn import NH, NW, PAD, decode  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--models", nargs="+", required=True)
ap.add_argument("--dirs", nargs="+", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--min-conf", type=float, default=0.6)
ap.add_argument("--intrinsics", default=str(Path.home() / "can_data/real/oak_live/intrinsics.json"))
ap.add_argument("--sheet", type=int, default=12, help="frames in the side-by-side contact sheet (overhead first)")
a = ap.parse_args()

from ultralytics import YOLO  # noqa: E402

K = np.array(json.loads(Path(a.intrinsics).read_text())["K"])
frames = []
for d in a.dirs:
    for jp in sorted(Path(d).expanduser().glob("*.jpg")):
        if jp.stem.endswith("_det"):
            continue
        js = jp.with_suffix(".json")
        meta = json.loads(js.read_text()) if js.exists() else {}
        tilt = meta.get("joints_at_capture", {}).get("tilt")
        dp = jp.with_name(jp.stem + "_depth.npy")
        frames.append({"jpg": jp, "tilt": None if tilt is None else float(np.degrees(tilt)), "depth": dp if dp.exists() else None})
print(len(frames), "frames,", sum(f["depth"] is not None for f in frames), "with depth")


def device_input(img):
    small = cv2.resize(img, (NW, NW * img.shape[0] // img.shape[1]), interpolation=cv2.INTER_AREA)
    out = np.full((NH, NW, 3), 114, np.uint8)
    out[PAD:PAD + small.shape[0]] = small
    return torch.from_numpy(out[..., ::-1].copy()).permute(2, 0, 1)[None].float() / 255


results = {}
for mp in a.models:
    name = Path(mp).parent.parent.name
    m = YOLO(mp).model.float().eval().cuda()
    per = []
    for f in frames:
        img = cv2.imread(str(f["jpg"]))
        with torch.no_grad():
            y = m(device_input(img).cuda())[0][0].cpu().numpy()
        cans = [c for c in decode(y, 0.3) if c["conf"] >= a.min_conf]
        depth = np.load(f["depth"]) if f["depth"] is not None else None
        for c in cans:
            if c["pose"] != "standing":
                continue
            kc = np.array(c["kconf"])
            c["kconf_med"] = float(np.median(kc[:8]))
            c["n_kp"] = int((kc >= 0.3).sum())
            pp = pnp_pose(K, np.array(c["keypoints"]), kc)
            if pp is not None:
                c["pnp_dist"], c["pnp_err"] = float(np.linalg.norm(pp[1])), float(pp[2])
                c["pp"] = pp
                if depth is not None:
                    c["ratio"] = stereo_ratio(K, depth, pp[0], pp[1])
        per.append({"frame": f["jpg"].stem, "tilt": f["tilt"], "cans": cans})
    results[name] = per


def summarize(per, sel):
    rows = [p for p in per if sel(p)]
    st = [c for p in rows for c in p["cans"] if c["pose"] == "standing"]
    rat = [c["ratio"] for c in st if c.get("ratio") is not None]
    return {"frames": len(rows), "dets_per_frame": sum(len(p["cans"]) for p in rows) / max(1, len(rows)),
            "standing": len(st), "kconf_med": float(np.median([c["kconf_med"] for c in st])) if st else None,
            "pnp_ok": sum("pnp_dist" in c for c in st), "pnp_err_med": float(np.median([c["pnp_err"] for c in st if "pnp_err" in c])) if any("pnp_err" in c for c in st) else None,
            "ratios": len(rat), "ratio_med": float(np.median(rat)) if rat else None,
            "ratio_iqr": [float(np.percentile(rat, 25)), float(np.percentile(rat, 75))] if rat else None}


groups = {"all": lambda p: True, "overhead (tilt < -60)": lambda p: p["tilt"] is not None and p["tilt"] < -60,
          "oblique (tilt >= -60)": lambda p: p["tilt"] is not None and p["tilt"] >= -60,
          "no head pose (handheld)": lambda p: p["tilt"] is None}
summary = {n: {g: summarize(per, s) for g, s in groups.items()} for n, per in results.items()}
out = Path(a.out).expanduser()
out.mkdir(parents=True, exist_ok=True)
(out / "real_eval.json").write_text(json.dumps(summary, indent=1))


def fmt(x, f="{:.2f}"):
    return "-" if x is None else f.format(x)


lines = [f"Real OAK-D frames from {', '.join(Path(d).name for d in a.dirs)}; detections at conf >= {a.min_conf}, device-style 640x384 input.", "",
         "| model | frames | detections/frame | standing cans | median kp conf | PnP solved | PnP fit px | stereo/PnP n | stereo/PnP median (IQR) |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for g in groups:
    lines.append(f"| **{g}** | | | | | | | | |")
    for n in results:
        s = summary[n][g]
        if not s["frames"]:
            continue
        iqr = "" if s["ratio_iqr"] is None else " (%.3f-%.3f)" % tuple(s["ratio_iqr"])
        lines.append(f"| {n} | {s['frames']} | {s['dets_per_frame']:.2f} | {s['standing']} | {fmt(s['kconf_med'])} | {s['pnp_ok']} | "
                     f"{fmt(s['pnp_err_med'], '{:.1f}')} | {s['ratios']} | {fmt(s['ratio_med'], '{:.3f}')}{iqr} |")
# per-frame ratio pairs (same frames, same can by box overlap is overkill: report the best-conf standing can)
lines += ["", "Per frame with depth (most confident standing can): stereo/PnP ratio and median kp conf", "",
          "| frame | tilt | " + " | ".join(results) + " |", "| --- | --- | " + " | ".join("---" for _ in results) + " |"]
names = list(results)
for i, f in enumerate(frames):
    if f["depth"] is None and (f["tilt"] is None or f["tilt"] >= -60):
        continue
    cells = []
    for n in names:
        st = [c for c in results[n][i]["cans"] if c["pose"] == "standing"]
        if not st:
            cells.append("none")
            continue
        c = max(st, key=lambda c: c["conf"])
        cells.append("%s / kp %.2f" % (fmt(c.get("ratio"), "{:.3f}"), c["kconf_med"]))
    lines.append(f"| {f['jpg'].stem} | {fmt(f['tilt'], '{:.0f}')} | " + " | ".join(cells) + " |")
(out / "real_eval.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

# contact sheet: each frame drawn once per model, side by side
from live_oak import draw  # noqa: E402

order = sorted(range(len(frames)), key=lambda i: (frames[i]["tilt"] is None, frames[i]["tilt"] or 0))[: a.sheet]
rows = []
for i in order:
    img = cv2.imread(str(frames[i]["jpg"]))
    tiles = []
    for n in names:
        vis = img.copy()
        cans = results[n][i]["cans"]
        for c in cans:
            if "pp" in c:
                from can_geometry import can_outline
                c["outline"] = can_outline(K, c["pp"][0], c["pp"][1])
        draw(vis, cans, K, False)
        cv2.putText(vis, f"{n}  tilt {fmt(frames[i]['tilt'], '{:.0f}')}", (10, 700), 0, 1.0, (0, 255, 255), 2)
        tiles.append(cv2.resize(vis, (640, 360)))
    rows.append(np.hstack(tiles))
if rows:
    cv2.imwrite(str(out / "real_sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
