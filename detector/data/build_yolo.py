"""Build an Ultralytics pose dataset from sim runs (and optional real box-only sets).

    python detector/data/build_yolo.py --out ~/can_data/yolo/v1 \
        --train ~/can_data/sim/train_* --val ~/can_data/sim/val_* \
        [--openimages ~/can_data/real/openimages]

Classes: 0 can_standing, 1 can_lying. 8 keypoints (see detector/sim/gen_cans.py).
Images are symlinked, labels written in YOLO pose format. Real box-only images get
their keypoints marked unlabeled (v=0), so they train the box and class only; their
standing/lying class is guessed from the box shape. Train with detector/train_pose.py, whose
loss ignores keypoint visibility for boxes with no keypoint labels (v1 trained it toward
"invisible", which zeroed keypoint confidence on real photos).

--aug-frac replaces that fraction of sim training images with a camera-degraded copy
(sensor noise, motion/defocus blur, exposure and white balance, flicker banding, JPEG).
"""

import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--train", nargs="+", default=[])
ap.add_argument("--val", nargs="+", default=[])
ap.add_argument("--openimages", default=None)
ap.add_argument("--roboflow", default=None, help="root of get_roboflow.py downloads")
ap.add_argument("--aug-frac", type=float, default=0.0)
ap.add_argument("--min-visible-px", type=int, default=30)
args = ap.parse_args()

out = Path(args.out).expanduser()
K = 8
CLASSES = {"standing": 0, "lying": 1}


import random  # noqa: E402
import zlib  # noqa: E402

import cv2  # noqa: E402
import numpy as np  # noqa: E402

AUG = []


def degrade(src, dst, seed):
    """Camera effects the renderer doesn't produce."""
    r = np.random.default_rng(seed)
    im = cv2.imread(str(src)).astype(np.float32)
    H, W = im.shape[:2]
    if r.random() < 0.5:  # exposure / gamma
        im = 255 * (im / 255) ** r.uniform(0.6, 1.6) * r.uniform(0.6, 1.4)
    if r.random() < 0.5:  # white balance
        im *= r.uniform(0.85, 1.15, 3)
    if r.random() < 0.3:  # flicker banding from mains-powered lights with a rolling shutter
        y = np.arange(H, dtype=np.float32)[:, None, None]
        im *= 1 + r.uniform(0.03, 0.15) * np.sin(2 * np.pi * y / r.uniform(40, 300) + r.uniform(0, 6.3))
    if r.random() < 0.35:  # motion blur (robot turning) or defocus
        k = int(r.integers(3, 12))
        if r.random() < 0.6:
            ker = np.zeros((k, k), np.float32)
            ker[k // 2] = 1
            M = cv2.getRotationMatrix2D((k / 2 - 0.5, k / 2 - 0.5), r.uniform(0, 180), 1)
            ker = cv2.warpAffine(ker, M, (k, k))
            im = cv2.filter2D(im, -1, ker / max(ker.sum(), 1e-6))
        else:
            im = cv2.GaussianBlur(im, (0, 0), r.uniform(0.6, 1.8))
    if r.random() < 0.6:  # sensor noise, stronger in the dark
        sigma = r.uniform(2, 10)
        im += r.normal(0, sigma, im.shape) * (1.3 - im / 255)
    im = np.clip(im, 0, 255).astype(np.uint8)
    cv2.imwrite(str(dst), im, [cv2.IMWRITE_JPEG_QUALITY, int(r.integers(45, 92))])


def write(split, name, img_path, lines, aug=False):
    (out / "images" / split).mkdir(parents=True, exist_ok=True)
    (out / "labels" / split).mkdir(parents=True, exist_ok=True)
    link = out / "images" / split / (name + Path(img_path).suffix)
    if aug:
        if link.is_symlink():
            link.unlink()
        if not link.exists():
            AUG.append((img_path, link, zlib.crc32(name.encode())))
    elif not link.exists():
        link.symlink_to(Path(img_path).resolve())
    (out / "labels" / split / (name + ".txt")).write_text("\n".join(lines) + ("\n" if lines else ""))


def sim_split(dirs, split):
    n = 0
    for d in dirs:
        d = Path(d).expanduser()
        for jf in sorted((d / "labels").glob("*.json")):
            rec = json.loads(jf.read_text())
            W, H = rec["width"], rec["height"]
            lines = []
            for c in rec["cans"]:
                if c["visible_pixels"] < args.min_visible_px:
                    continue
                x0, y0, x1, y1 = c["bbox_amodal"]
                x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
                if x1 - x0 < 2 or y1 - y0 < 2:
                    continue
                vals = [CLASSES[c["pose"]], (x0 + x1) / 2 / W, (y0 + y1) / 2 / H, (x1 - x0) / W, (y1 - y0) / H]
                for u, v, vis in c["keypoints"]:
                    vals += [u / W, v / H, vis] if vis else [0, 0, 0]
                lines.append(" ".join(f"{x:.6f}" if isinstance(x, float) else str(x) for x in vals))
            aug = split == "train" and random.random() < args.aug_frac
            write(split, f"{d.name}_{jf.stem}", d / rec["image"], lines, aug)
            n += 1
    print(split, "sim images:", n)


def openimages(root):
    root = Path(root).expanduser()
    meta = json.loads((root / "boxes.json").read_text())
    from PIL import Image

    n = 0
    for iid, m in meta.items():
        if m["depiction"] or m["group"]:
            continue  # drawings and "group of cans" boxes don't fit per-can training
        img = root / "images" / m["split"] / f"{iid}.jpg"
        if not img.exists():
            continue
        W, H = Image.open(img).size
        lines = []
        for x0, y0, x1, y1 in m["boxes"]:
            aspect = (x1 - x0) * W / max((y1 - y0) * H, 1)
            cls = 1 if aspect > 1.6 else 0
            lines.append(" ".join([str(cls)] + [f"{v:.6f}" for v in ((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0)] + ["0"] * (3 * K)))
        split = "val" if m["split"] == "validation" else "train"
        write(split if split == "train" else "val_real", f"oi_{iid}", img, lines)
        n += 1
    print("openimages:", n)


# Roboflow Universe sets (CC BY 4.0, see their ATTRIBUTION.csv): class name -> keep as a can, or
# None to drop the box (bottles: the image stays, so they become negatives). Collage/mixed-product
# sets with unlabeled cans (personal-g5mzf, shreya-sarpal) are not used.
RF_USE = {
    "nandine-mrpzn__coke-classification-rbzab": {"diet": True, "original": True},
    "chohui__coke_can": {"coke_can": True},
    "cyberwarriorstemcamp__soda-can-qr4c4": {"soda-can": True},
    "yuki-takai__coke-can": {"coke-can": True},
    "new-workspace-ihwlk__coke-cans": {"Coke Bottle 600ml": None, "Coke Can 355ml": True, "Fanta Bottle 600ml": None,
                                       "Fanta Can 355ml": True, "Sprite Can 355ml": True},
}


def roboflow(root):
    import ast

    root = Path(root).expanduser()
    n = 0
    for ds, use in RF_USE.items():
        d = root / ds
        if not (d / "data.yaml").exists():
            print("missing", d)
            continue
        line = next(ln for ln in (d / "data.yaml").read_text().splitlines() if ln.startswith("names:"))
        names = ast.literal_eval(line.split(":", 1)[1].strip())
        for sub in ("train", "valid", "test"):
            for lf in sorted((d / sub / "labels").glob("*.txt")):
                imgs = list((d / sub / "images").glob(lf.stem + ".*"))
                if not imgs:
                    continue
                lines = []
                for row in lf.read_text().split("\n"):
                    p = row.split()
                    if len(p) != 5:
                        continue  # polygons / empty
                    keep = use.get(names[int(p[0])])
                    if not keep:
                        continue
                    x, y, w, h = map(float, p[1:])
                    cls = 1 if w > 1.6 * h else 0  # images are square-ish; rough lying guess from shape
                    lines.append(" ".join([str(cls)] + [f"{v:.6f}" for v in (x, y, w, h)] + ["0"] * (3 * K)))
                write("train", f"rf_{ds[:12]}_{sub}_{lf.stem[:60]}", imgs[0], lines)
                n += 1
    print("roboflow:", n)


random.seed(0)
sim_split(args.train, "train")
sim_split(args.val, "val")
if args.openimages:
    openimages(args.openimages)
if args.roboflow:
    roboflow(args.roboflow)
if AUG:
    from concurrent.futures import ProcessPoolExecutor

    with ProcessPoolExecutor(16) as ex:
        list(ex.map(degrade, *zip(*AUG), chunksize=64))
    print("augmented sim images:", len(AUG))

(out / "data.yaml").write_text(
    f"""path: {out}
train: images/train
val: images/val
kpt_shape: [{K}, 3]
flip_idx: [0, 3, 2, 1, 4, 7, 6, 5]
names:
  0: can_standing
  1: can_lying
"""
)
print("wrote", out / "data.yaml")
