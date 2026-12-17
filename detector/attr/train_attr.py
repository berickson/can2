"""Second-stage classifier on can crops: color, brand and full/partial.

The detector finds cans and their keypoints; this small network looks at each crop and
answers color (red/green/blue/silver), brand (coke/diet_coke/none, a low-stakes guess with
its own confidence) and partial (cut off or occluded). MobileNetV3-small so it can run as a
second NN stage on the OAK-D.

    python detector/attr/train_attr.py --train ~/can_data/sim/train_s* --val ~/can_data/sim/val_s101 \
        --out ~/can_data/attr/v1
"""

import argparse
import json
import random
from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import torchvision

COLORS = ["red", "green", "blue", "silver"]
BRANDS = ["coke", "diet_coke", "none"]
SZ = 128


def crop(img, box, W, H, jitter=0.0):
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    w, h = x1 - x0, y1 - y0
    if jitter:
        x0 += random.uniform(-jitter, jitter) * w
        x1 += random.uniform(-jitter, jitter) * w
        y0 += random.uniform(-jitter, jitter) * h
        y1 += random.uniform(-jitter, jitter) * h
    pad = 0.1
    x0, x1 = int(max(x0 - pad * w, 0)), int(min(x1 + pad * w, W))
    y0, y1 = int(max(y0 - pad * h, 0)), int(min(y1 + pad * h, H))
    c = img[y0:max(y1, y0 + 1), x0:max(x1, x0 + 1)]
    # letterbox to a square so the can's shape is kept
    s = max(c.shape[:2])
    sq = np.full((s, s, 3), 114, np.uint8)
    oy, ox = (s - c.shape[0]) // 2, (s - c.shape[1]) // 2
    sq[oy:oy + c.shape[0], ox:ox + c.shape[1]] = c
    return cv2.resize(sq, (SZ, SZ), interpolation=cv2.INTER_AREA)


def edge_flag(box, W, H):
    x0, y0, x1, y1 = box
    return float(x0 <= 1 or y0 <= 1 or x1 >= W - 1 or y1 >= H - 1)


# Real Roboflow crops (CC BY 4.0): class -> (color, brand); -1 = unknown (no loss for that head).
RF_ATTR = {
    "nandine-mrpzn__coke-classification-rbzab": {"diet": ("silver", "diet_coke"), "original": ("red", "coke")},
    "chohui__coke_can": {"coke_can": ("red", "coke")},
    "new-workspace-ihwlk__coke-cans": {"Coke Can 355ml": ("red", "coke"), "Sprite Can 355ml": ("green", "none"),
                                       "Fanta Can 355ml": (None, "none")},
}


def roboflow_items(root, every=1, offset=0):
    import ast

    items = []
    root = Path(root).expanduser()
    for ds, cmap in RF_ATTR.items():
        d = root / ds
        line = next(ln for ln in (d / "data.yaml").read_text().splitlines() if ln.startswith("names:"))
        names = ast.literal_eval(line.split(":", 1)[1].strip())
        lfs = sorted(d.glob("*/labels/*.txt"))
        for j, lf in enumerate(lfs):
            if j % every != offset:
                continue
            imgs = list(lf.parent.parent.joinpath("images").glob(lf.stem + ".*"))
            if not imgs:
                continue
            im = cv2.imread(str(imgs[0]))
            if im is None:
                continue
            H, W = im.shape[:2]
            for row in lf.read_text().split("\n"):
                p = row.split()
                if len(p) != 5 or names[int(p[0])] not in cmap:
                    continue
                x, y, w, h = map(float, p[1:])
                if w * W < 24 or h * H < 24:
                    continue
                col, br = cmap[names[int(p[0])]]
                box = [(x - w / 2) * W, (y - h / 2) * H, (x + w / 2) * W, (y + h / 2) * H]
                items.append((str(imgs[0]), box, W, H, COLORS.index(col) if col else -1, BRANDS.index(br), -1))
    return items


class Crops(torch.utils.data.Dataset):
    def __init__(self, dirs, train, extra=()):
        self.items = list(extra)
        for d in dirs:
            d = Path(d).expanduser()
            for jf in sorted((d / "labels").glob("*.json")):
                rec = json.loads(jf.read_text())
                for c in rec["cans"]:
                    if c["visible_pixels"] < 150:
                        continue
                    self.items.append((str(d / rec["image"]), c["bbox_amodal"], rec["width"], rec["height"],
                                       COLORS.index(c["color"]), BRANDS.index(c["brand"]), int(c["partial"])))
        self.train = train

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        path, box, W, H, col, br, part = self.items[i]
        img = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        b = [max(box[0], 0), max(box[1], 0), min(box[2], W), min(box[3], H)]
        x = crop(img, b, W, H, jitter=0.08 if self.train else 0.0)
        if self.train:
            # lighting and white-balance changes, blur: the real camera won't match the renderer
            x = x.astype(np.float32)
            x *= np.random.uniform(0.6, 1.4)
            x *= np.random.uniform(0.85, 1.15, 3)
            x += np.random.uniform(-20, 20)
            x = np.clip(x, 0, 255).astype(np.uint8)
            if random.random() < 0.3:
                x = cv2.GaussianBlur(x, (5, 5), random.uniform(0.3, 1.5))
            if random.random() < 0.5:
                x = x[:, ::-1].copy()
        t = torch.from_numpy(x).permute(2, 0, 1).float() / 255.0
        return t, torch.tensor(edge_flag(b, W, H)), col, br, part  # -1 = unknown label


class AttrNet(nn.Module):
    def __init__(self, pretrained=True):
        super().__init__()
        w = torchvision.models.MobileNet_V3_Small_Weights.DEFAULT if pretrained else None
        m = torchvision.models.mobilenet_v3_small(weights=w)
        self.features = m.features
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.head = nn.Sequential(nn.Linear(576, 256), nn.Hardswish(), nn.Dropout(0.2), nn.Linear(256, len(COLORS) + len(BRANDS) + 1))
        self.register_buffer("mean", torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1))
        self.register_buffer("std", torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1))

    def forward(self, x):
        x = (x - self.mean) / self.std
        f = self.pool(self.features(x)).flatten(1)
        o = self.head(f)
        return o[:, :4], o[:, 4:7], o[:, 7]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", nargs="+", required=True)
    ap.add_argument("--val", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--epochs", type=int, default=12)
    ap.add_argument("--roboflow", default=None, help="add real Roboflow crops (every 5th held out for val)")
    args = ap.parse_args()
    out = Path(args.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    rf_tr = rf_va = []
    if args.roboflow:
        rf_tr = [it for k in range(1, 5) for it in roboflow_items(args.roboflow, 5, k)]
        rf_va = roboflow_items(args.roboflow, 5, 0)
        rf_tr = rf_tr * 3  # few real crops next to ~100k sim ones: weight them up
    tr, va = Crops(args.train, True, rf_tr), Crops(args.val, False)
    va_real = Crops([], False, rf_va) if rf_va else None
    print("train crops", len(tr), "val crops", len(va), "real val crops", len(rf_va))
    dl = torch.utils.data.DataLoader(tr, batch_size=128, shuffle=True, num_workers=8, drop_last=True)
    dv = torch.utils.data.DataLoader(va, batch_size=256, num_workers=8)
    net = AttrNet().cuda()
    opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, 2e-3, total_steps=args.epochs * len(dl))
    ce, bce = nn.CrossEntropyLoss(ignore_index=-1), nn.BCEWithLogitsLoss(reduction="none")
    best = 0
    for ep in range(args.epochs):
        net.train()
        for x, _, c, b, p in dl:
            x, c, b, p = x.cuda(), c.cuda(), b.cuda(), p.float().cuda()
            oc, ob, op = net(x)
            pm = (p >= 0).float()
            loss = ce(oc, c) + 0.5 * ce(ob, b) + (bce(op, p.clamp(min=0)) * pm).sum() / pm.sum().clamp(min=1)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        net.eval()
        n = cc = cb = cp = 0
        with torch.no_grad():
            for x, _, c, b, p in dv:
                oc, ob, op = net(x.cuda())
                cc += (oc.argmax(1).cpu() == c).sum().item()
                cb += (ob.argmax(1).cpu() == b).sum().item()
                cp += ((op.cpu() > 0).long() == p).sum().item()
                n += len(c)
        acc = (cc / n, cb / n, cp / n)
        real = ""
        if va_real is not None:
            rn = rc = rb = rcn = 0
            with torch.no_grad():
                for x, _, c, b, p in torch.utils.data.DataLoader(va_real, batch_size=256, num_workers=4):
                    oc, ob, _ = net(x.cuda())
                    m = c >= 0
                    rc += (oc.argmax(1).cpu()[m] == c[m]).sum().item(); rcn += m.sum().item()
                    rb += (ob.argmax(1).cpu() == b).sum().item(); rn += len(b)
            real = f" | real color {rc / max(rcn, 1):.4f} brand {rb / max(rn, 1):.4f}"
            acc = acc + (rc / max(rcn, 1), rb / max(rn, 1))
        print(f"epoch {ep} loss {loss.item():.3f} val color {acc[0]:.4f} brand {acc[1]:.4f} partial {acc[2]:.4f}{real}", flush=True)
        if sum(acc) > best:
            best = sum(acc)
            torch.save(net.state_dict(), out / "best.pt")
            (out / "val.json").write_text(json.dumps({"epoch": ep, "color": acc[0], "brand": acc[1], "partial": acc[2],
                                                      "real_color": acc[3] if len(acc) > 3 else None,
                                                      "real_brand": acc[4] if len(acc) > 4 else None}))


if __name__ == "__main__":
    main()
