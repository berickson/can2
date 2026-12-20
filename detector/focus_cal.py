"""Measure the OAK-D colour camera's lens position vs focus distance; writes head/focus.yaml.

    ~/can_data/.venv/bin/python detector/focus_cal.py            # tilts the head (pan stays), desk as the target
    ~/can_data/.venv/bin/python detector/focus_cal.py --here     # no head motion: one sweep at what's in view

At each tilt it sweeps the lens (0-255), scores sharpness (variance of the Laplacian) in the centre of the image,
and pairs the sharpest lens position with the distance along the optical axis to what's there: stereo depth when
it's valid (> ~0.2 m), otherwise the URDF ray to the surface the rig stands on. Then it fits
lens = a + b / distance (lens travel is close to linear in dioptres) for the tracker's focus control.
--here records one sample and adds it to the file (e.g. hold a can lid 10 cm from the lens to find the near limit).
"""
import argparse
import math
import sys
import time
from pathlib import Path

import cv2
import depthai as dai
import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "head"))
from depth_check import add_stereo  # noqa: E402
from live_oak_nn import make_pipeline  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "head" / "focus.yaml"


def sharp(img):
    h, w = img.shape[:2]
    g = cv2.cvtColor(img[h // 2 - 160:h // 2 + 160, w // 2 - 160:w // 2 + 160], cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(g, cv2.CV_64F).var())


class Cam:
    def __init__(self, dev):
        self.qi = dev.getOutputQueue("isp", 4, False)
        self.qd = dev.getOutputQueue("depth", 4, False)
        self.qc = dev.getInputQueue("control")

    def lens(self, lp):
        c = dai.CameraControl(); c.setManualFocus(int(lp)); self.qc.send(c)

    def frame(self, settle=0.25):
        time.sleep(settle)
        self.qi.tryGetAll()
        return self.qi.get().getCvFrame()

    def depth_centre(self):
        self.qd.tryGetAll()
        d = self.qd.get().getFrame()
        h, w = d.shape
        c = d[h // 2 - 20:h // 2 + 20, w // 2 - 20:w // 2 + 20].astype(float)
        c = c[c > 0]
        return float(np.median(c)) / 1000 if len(c) > 400 else None


def sweep(cam):
    scores = {}
    for lp in range(0, 256, 8):
        cam.lens(lp); scores[lp] = sharp(cam.frame())
    best = max(scores, key=scores.get)
    for lp in range(max(0, best - 6), min(255, best + 6) + 1, 2):
        if lp not in scores:
            cam.lens(lp); scores[lp] = sharp(cam.frame())
    best = max(scores, key=scores.get)
    vals = np.array(list(scores.values()))
    contrast = float(scores[best] / (np.median(vals) + 1e-9))  # how clear the peak is
    return best, contrast, scores


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--here", action="store_true")
    ap.add_argument("--tilts", default="-8,-12,-18,-25,-35,-50,-70,-90")
    a = ap.parse_args()
    data = yaml.safe_load(OUT.read_text()) if OUT.exists() else {}
    samples = data.get("samples", [])

    p = make_pipeline(None, 15, 2, 129, control=True)
    add_stereo(p)
    with dai.Device(p) as dev:
        cam = Cam(dev)
        cam.frame(1.0)
        if a.here:
            d = cam.depth_centre()
            best, contrast, _ = sweep(cam)
            if d is None:
                d = float(input("stereo has no depth here (closer than ~0.2 m?). distance lens->target in metres: "))
            samples.append(dict(dist=round(float(d), 3), lens=int(best), contrast=round(float(contrast), 2), src="here"))
            print(f"distance {d:.3f} m -> lens {best} (peak contrast {contrast:.1f})")
        else:
            from head import Head, Kinematics
            kin = Kinematics()
            samples = [s for s in samples if s.get("src") == "here"]
            with Head(max_speed=math.radians(30)) as head:
                pan = head.joints()["pan"]
                for t in [float(v) for v in a.tilts.split(",")]:
                    head.set_target(pan=pan, tilt=math.radians(t))
                    time.sleep(abs(math.degrees(head.joints()["tilt"]) - t) / 30 + 1.2)
                    T = kin.fk(head.joints())
                    dz = T[2, 2]  # optical axis z component in the rig frame
                    geo = -T[2, 3] / dz if dz < -0.05 else None
                    d = cam.depth_centre()
                    best, contrast, _ = sweep(cam)
                    dist = d if d is not None else geo
                    print(f"tilt {t:6.1f}  stereo {d if d else float('nan'):.3f}  ray {geo if geo else float('nan'):.3f}"
                          f"  -> lens {best:3d}  (peak contrast {contrast:.1f})", flush=True)
                    if dist:
                        samples.append(dict(dist=round(float(dist), 3), lens=int(best), contrast=round(float(contrast), 2),
                                            src="stereo" if d else "ray", tilt=t))
                head.set_target(pan=pan, tilt=math.radians(-20))
                time.sleep(3)

    good = [s for s in samples if s["contrast"] >= 1.5]
    fit = {}
    if len(good) >= 2:
        x = np.array([1 / s["dist"] for s in good]); y = np.array([s["lens"] for s in good], float)
        b, a0 = np.polyfit(x, y, 1)
        res = y - (a0 + b * x)
        fit = dict(a=float(a0), b=float(b), rms=float(np.sqrt(np.mean(res ** 2))),
                   near_limit_m=float(b / (255 - a0)) if b > 0 and a0 < 255 else None)
        print("fit lens = %.1f + %.2f / d   (rms %.1f lens steps; lens 255 focuses at %.3f m)" % (
            a0, b, fit["rms"], fit["near_limit_m"] or float("nan")))
        for s in sorted(good, key=lambda s: s["dist"]):
            print("   d %.3f  lens %3d  fit %5.1f" % (s["dist"], s["lens"], a0 + b / s["dist"]))
    OUT.write_text("# lens position vs focus distance for the OAK-D colour camera (detector/focus_cal.py)\n"
                   "# lens = a + b / distance_m, clamped to 0-255\n" + yaml.safe_dump(dict(fit=fit, samples=samples), sort_keys=False))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
