"""Widen a trained YOLO-pose model from 8 to 9 keypoints without losing what it learned.

    python detector/expand_kpts.py ~/can_data/runs/n640_v2/weights/best.pt ~/can_data/runs/init/n640_v2_9kp.pt

Keypoint 8 (lid centre, see detector/sim/gen_cans.py) is new. Ultralytics only transfers tensors whose shapes
match, and for the nano model the keypoint branch's hidden width is max(ch/4, 3 * keypoints), so 8 -> 9 points
changes 24 -> 27 channels and the whole branch would restart from random. Here the old weights go into the top-left
block of each widened tensor, the new hidden channels start with zero influence on the old outputs, and the new
point's x, y and confidence start as the mean of the four lid-rim points (4-7): the lid centre in the image is
close to their average. The widened model gives exactly the old outputs for points 0-7.
"""
import argparse
import sys
from copy import deepcopy
from pathlib import Path

import torch
from ultralytics import YOLO
from ultralytics.nn.tasks import PoseModel

ap = argparse.ArgumentParser()
ap.add_argument("src")
ap.add_argument("dst")
ap.add_argument("--nkpt", type=int, default=9)
ap.add_argument("--init-from", type=int, nargs="+", default=[4, 5, 6, 7], help="old points averaged for each new one")
a = ap.parse_args()

src = YOLO(a.src).model.float()
old_k = src.kpt_shape[0]
assert src.kpt_shape[1] == 3 and a.nkpt > old_k
dst = PoseModel(src.yaml, ch=3, nc=len(src.names), data_kpt_shape=(a.nkpt, 3), verbose=False).float()
dst.names = src.names
sd_s, sd_d = src.state_dict(), dst.state_dict()
new_sd, widened = {}, []
for k, vd in sd_d.items():
    vs = sd_s.get(k)
    if vs is None:
        new_sd[k] = vd
        continue
    if vs.shape == vd.shape:
        new_sd[k] = vs.clone()
        continue
    widened.append(f"{k} {tuple(vs.shape)} -> {tuple(vd.shape)}")
    v = vd.clone()
    if v.dim() == 4:  # conv weight (out, in, kh, kw)
        v.zero_() if ".cv4." in k else None
    if v.dim() >= 1:
        sl = tuple(slice(0, n) for n in vs.shape)
        if v.dim() == 4 and vs.shape[1] < v.shape[1]:
            v[:, vs.shape[1]:] = 0  # new input channels: no influence yet
        v[sl] = vs
    new_sd[k] = v
dst.load_state_dict(new_sd)

# final 1x1 conv of each keypoint branch: rows are (k*3 + {x, y, conf}); new rows = mean of the chosen old points
head = dst.model[-1]
branches = [head.cv4] + ([head.one2one_cv4] if getattr(head, "one2one_cv4", None) is not None else [])
with torch.no_grad():
    for br in branches:
        for seq in br:
            last = seq[-1]
            for nk in range(old_k, a.nkpt):
                for c in range(3):
                    rows = [p * 3 + c for p in a.init_from]
                    last.weight[nk * 3 + c] = last.weight[rows].mean(0)
                    last.bias[nk * 3 + c] = last.bias[rows].mean(0)
        # the new hidden channels of the first two convs keep their random init (they only feed zeros onward)
        for seq in br:
            for conv in list(seq)[:2]:
                w = conv.conv.weight
                oc = w.shape[0]
                if oc > 3 * old_k and oc == 3 * a.nkpt:
                    torch.nn.init.normal_(w[3 * old_k:], 0, 0.01)
head.kpt_shape = (a.nkpt, 3)
dst.kpt_shape = (a.nkpt, 3)
dst.yaml["kpt_shape"] = [a.nkpt, 3]

# check: old points unchanged, new point = mean of the rim points
dst.eval(); src.eval()
x = torch.rand(1, 3, 384, 640)
with torch.no_grad():
    ys, yd = src(x)[0], dst(x)[0]
n_box = ys.shape[1] - old_k * 3
diff = (ys - yd[:, : ys.shape[1]]).abs().max().item()
print("widened:", *widened, sep="\n  ")
print(f"max |old - new| on points 0-{old_k - 1}: {diff:.2e}")
assert diff < 1e-3, diff
ck = torch.load(a.src, map_location="cpu", weights_only=False)
ck = {k: ck[k] for k in ("train_args", "date", "version", "license", "docs") if k in ck}
ck.update({"model": deepcopy(dst).half(), "ema": None, "updates": None, "optimizer": None, "epoch": -1, "best_fitness": None})
Path(a.dst).parent.mkdir(parents=True, exist_ok=True)
torch.save(ck, a.dst)
y = YOLO(a.dst)
print("saved", a.dst, "kpt_shape", y.model.kpt_shape)
