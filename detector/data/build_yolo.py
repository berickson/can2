"""Build an Ultralytics pose dataset from sim runs (and optional real box-only sets).

    python detector/data/build_yolo.py --out ~/can_data/yolo/v1 \
        --train ~/can_data/sim/train_* --val ~/can_data/sim/val_* \
        [--openimages ~/can_data/real/openimages]

Classes: 0 can_standing, 1 can_lying. 8 keypoints (see detector/sim/gen_cans.py).
Images are symlinked, labels written in YOLO pose format. Real box-only images get
their keypoints marked unlabeled (v=0), so they train the box and class only; their
standing/lying class is guessed from the box shape.
"""

import argparse
import json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--train", nargs="+", default=[])
ap.add_argument("--val", nargs="+", default=[])
ap.add_argument("--openimages", default=None)
ap.add_argument("--min-visible-px", type=int, default=30)
args = ap.parse_args()

out = Path(args.out).expanduser()
K = 8
CLASSES = {"standing": 0, "lying": 1}


def write(split, name, img_path, lines):
    (out / "images" / split).mkdir(parents=True, exist_ok=True)
    (out / "labels" / split).mkdir(parents=True, exist_ok=True)
    link = out / "images" / split / (name + Path(img_path).suffix)
    if not link.exists():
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
            write(split, f"{d.name}_{jf.stem}", d / rec["image"], lines)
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


sim_split(args.train, "train")
sim_split(args.val, "val")
if args.openimages:
    openimages(args.openimages)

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
