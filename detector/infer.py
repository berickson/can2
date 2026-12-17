"""Run the full can pipeline on images: detector -> floor position -> attributes.

    python detector/infer.py --model best.pt --attr attr.pt image.jpg [...] \
        --cam-height 0.28 --tilt-deg 30 [--hfov 69] [--out annotated_dir]

Prints one JSON line per image with, for each can:
  pose (standing/lying) + conf, floor_xy_m (camera-yaw frame: x forward, y left, on the floor
  below the camera), dist_m, color + conf, brand + conf, partial + conf, graspable.
The camera pose comes from --cam-height/--tilt-deg (pitch down, no roll); on the robot it
comes from TF.
"""

import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from attr.train_attr import BRANDS, COLORS, AttrNet, crop  # noqa: E402
from can_geometry import floor_from_rays, lying_center  # noqa: E402


def camera_R(tilt_down_rad):
    """World-from-camera rotation for a camera at yaw 0 looking along +x, pitched down."""
    p = -tilt_down_rad
    fwd = np.array([math.cos(p), 0.0, math.sin(p)])
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    down = np.cross(fwd, right)
    return np.stack([right, down, fwd], axis=1)


class CanPipeline:
    def __init__(self, model, attr=None, imgsz=1280, conf=0.3, device="cuda"):
        from ultralytics import YOLO

        self.det = YOLO(model)
        self.imgsz, self.conf = imgsz, conf
        self.attr = None
        if attr:
            self.attr = AttrNet(pretrained=False).to(device).eval()
            self.attr.load_state_dict(torch.load(attr, map_location=device))
        self.device = device

    def __call__(self, img_bgr, K, R_cv, cam_t):
        H, W = img_bgr.shape[:2]
        r = self.det.predict(img_bgr, imgsz=self.imgsz, conf=self.conf, verbose=False)[0]
        boxes = r.boxes.xyxy.cpu().numpy()
        cls = r.boxes.cls.cpu().numpy().astype(int)
        bconf = r.boxes.conf.cpu().numpy()
        kxy = r.keypoints.xy.cpu().numpy()
        kcf = r.keypoints.conf.cpu().numpy()
        rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        cans = []
        crops = []
        for j in range(len(boxes)):
            c = {"box": [round(float(x), 1) for x in boxes[j]], "pose": "standing" if cls[j] == 0 else "lying",
                 "conf": round(float(bconf[j]), 3), "keypoints": np.round(kxy[j], 1).tolist(),
                 "kconf": np.round(kcf[j], 3).tolist()}
            if cls[j] == 0:
                p = floor_from_rays(K, R_cv, cam_t, kxy[j], kcf[j])
            else:
                lc = lying_center(K, R_cv, cam_t, kxy[j])
                p = None if lc is None else lc[0]
                if lc is not None:
                    c["axis_xy"] = [round(float(x), 3) for x in lc[1][:2]]
            if p is not None:
                c["floor_xy_m"] = [round(float(p[0] - cam_t[0]), 4), round(float(p[1] - cam_t[1]), 4)]
                c["dist_m"] = round(float(np.hypot(*c["floor_xy_m"])), 3)
            edge = boxes[j][0] <= 1 or boxes[j][1] <= 1 or boxes[j][2] >= W - 1 or boxes[j][3] >= H - 1
            c["touches_edge"] = bool(edge)
            cans.append(c)
            crops.append(crop(rgb, boxes[j], W, H))
        if self.attr is not None and crops:
            x = torch.from_numpy(np.stack(crops)).permute(0, 3, 1, 2).float().div(255).to(self.device)
            with torch.no_grad():
                oc, ob, op = self.attr(x)
            pc, pb, pp = oc.softmax(1).cpu().numpy(), ob.softmax(1).cpu().numpy(), torch.sigmoid(op).cpu().numpy()
            for c, a, b, q in zip(cans, pc, pb, pp):
                c["color"], c["color_conf"] = COLORS[a.argmax()], round(float(a.max()), 3)
                c["brand"], c["brand_conf"] = BRANDS[b.argmax()], round(float(b.max()), 3)
                c["partial_conf"] = round(float(q), 3)
                c["partial"] = bool(q > 0.5 or c["touches_edge"])
        for c in cans:
            c["graspable"] = (not c.get("partial", c["touches_edge"])) and "floor_xy_m" in c
        return cans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("images", nargs="+")
    ap.add_argument("--model", required=True)
    ap.add_argument("--attr", default=None)
    ap.add_argument("--imgsz", type=int, default=1280)
    ap.add_argument("--hfov", type=float, default=69.0)
    ap.add_argument("--cam-height", type=float, default=0.28)
    ap.add_argument("--tilt-deg", type=float, default=30.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    pipe = CanPipeline(args.model, args.attr, args.imgsz)
    for f in args.images:
        img = cv2.imread(f)
        H, W = img.shape[:2]
        fx = (W / 2) / math.tan(math.radians(args.hfov) / 2)
        K = np.array([[fx, 0, W / 2], [0, fx, H / 2], [0, 0, 1]])
        R = camera_R(math.radians(args.tilt_deg))
        t = np.array([0, 0, args.cam_height])
        cans = pipe(img, K, R, t)
        print(json.dumps({"image": f, "cans": cans}))
        if args.out:
            Path(args.out).mkdir(parents=True, exist_ok=True)
            for c in cans:
                x0, y0, x1, y1 = map(int, c["box"])
                col = (0, 200, 0) if c["graspable"] else (200, 0, 200)
                cv2.rectangle(img, (x0, y0), (x1, y1), col, 2)
                for u, v in c["keypoints"]:
                    cv2.circle(img, (int(u), int(v)), 4, (0, 255, 255), -1)
                txt = f"{c['pose'][:5]} {c.get('color', '')} {c.get('brand', '')} {c.get('dist_m', '?')}m"
                cv2.putText(img, txt, (x0, max(y0 - 6, 14)), 0, 0.6, (255, 255, 255), 2)
            cv2.imwrite(str(Path(args.out) / Path(f).name), img)


if __name__ == "__main__":
    main()
