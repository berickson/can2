"""Live can detector on an OAK-D used as a webcam (host-side inference on the GPU).

    python detector/live_oak.py [--model m1280|n640|path.pt] [--save-dir ~/can_data/real/oak_live] [--no-browser]

The view opens in a browser window (detector/webview.py; --no-browser prints the URL). q in it, or closing it, quits.

Reads the RGB intrinsics from the camera's EEPROM (printed and saved to intrinsics.json in --save-dir),
streams 1280x720, and runs detector + attribute net on each frame.

The camera is handheld, so there is no camera pose: the distance shown for standing cans comes from
PnP on the 8 rim keypoints (camera to can base centre, assumes a 66 mm can). Every full can also
shows a rough range from its box width (fx * 66 mm / pixels), which works even when keypoints do not.

Keys (in the viewer, also as buttons; h hides the buttons):  q quit | s save frame (raw + annotated) | a toggle auto-save every 2 s | m switch model | k keypoint ids | w gray boxes for weak detections (below --min-conf)
       o  toggle the virtual can outline (projected from the PnP pose; green = good fit, orange = > 3 px)
       1 / 2 / 3  save a frame tagged as a measured 0.5 / 1.0 / 2.0 m (camera lens to can center)
       , / .  lens position -/+ 3 (manual focus) | f  autofocus once on the center, then hold (read the lens position off the HUD)
       e  toggle the auto-exposure cap (--max-exposure-ms): short exposures = less motion blur, more noise
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import cv2
import depthai as dai
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from can_geometry import can_outline, pnp_pose  # noqa: E402
from infer import CanPipeline, camera_R  # noqa: E402
from webview import WebView, add_args  # noqa: E402

RUNS = Path.home() / "can_data/runs"
MODELS = {"m1280": (RUNS / "m1280_v2/weights/best.pt", 1280), "m1280v1": (RUNS / "m1280_v1/weights/best.pt", 1280), "n640": (RUNS / "n640_v1/weights/best.pt", 640)}
ATTR = Path.home() / "can_data/attr/v1/best.pt"
KCOL = [(80, 255, 80), (0, 220, 255), (60, 60, 255), (255, 120, 0)]  # front, right, back, left (BGR)
KCOL_LID = (255, 255, 255)  # point 8 (9-keypoint models): lid centre
W, H = 1280, 720


BUTTONS = [("s", "save"), ("a", "auto-save every 2 s"), ("1", "save tagged 0.5 m"), ("2", "save tagged 1.0 m"),
           ("3", "save tagged 2.0 m"), ("m", "switch model"), ("k", "keypoint ids"), ("o", "can outline"),
           ("w", "weak (gray) boxes"), (",", "focus -"), (".", "focus +"), ("f", "autofocus once"),
           ("e", "exposure cap"), ("h", "hide buttons"), ("q", "quit")]


def text(img, t, org, scale, color, thick=1):
    """Text with a dark outline. The outline is the same text at the same thickness, shifted by 1-2 px:
    OpenCV's glyph spacing grows with thickness, so a thicker backing pass drifts sideways on long lines."""
    x, y = org
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            if dx or dy:
                cv2.putText(img, t, (x + dx, y + dy), 0, scale, (0, 0, 0), thick, cv2.LINE_AA)
    cv2.putText(img, t, (x, y), 0, scale, color, thick, cv2.LINE_AA)


def to_json(o):
    """json.dumps fallback for numpy arrays and scalars (keypoints, outline polylines, pnp error)."""
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(f"not JSON serializable: {type(o).__name__}")


def make_pipeline(fps):
    p = dai.Pipeline()
    cam = p.create(dai.node.ColorCamera)
    cam.setBoardSocket(dai.CameraBoardSocket.CAM_A)
    cam.setResolution(dai.ColorCameraProperties.SensorResolution.THE_1080_P)
    cam.setIspScale(2, 3)  # 1920x1080 -> 1280x720, full field of view
    cam.setInterleaved(False)
    cam.setFps(fps)
    out = p.create(dai.node.XLinkOut)
    out.setStreamName("isp")
    cam.isp.link(out.input)
    ctl = p.create(dai.node.XLinkIn)
    ctl.setStreamName("control")
    ctl.out.link(cam.inputControl)
    return p


def draw(img, cans, K, show_ids, show_outline=True):
    for c in cans:
        x0, y0, x1, y1 = map(int, c["box"])
        partial = c.get("partial", c["touches_edge"])
        cv2.rectangle(img, (x0, y0), (x1, y1), (255, 0, 255) if partial else (255, 255, 0), 2)
        if show_outline and "outline" in c:
            # virtual can from the PnP pose: green = keypoints agree with a real can shape (< 3 px), orange = poor fit
            col = (0, 220, 0) if c["pnp_err"] < 3 else (0, 140, 255)
            cv2.polylines(img, [np.round(l).astype(np.int32) for l in c["outline"]], False, col, 1, cv2.LINE_AA)
        kp = np.array(c["keypoints"]); kc = np.array(c["kconf"])
        n = 2 if c["pose"] == "lying" else len(kp)  # 8 or 9 (point 8 = lid centre)
        for i in range(n):
            u, v = kp[i]
            if kc[i] < 0.05:
                continue
            col = KCOL[i % 4] if i < 8 else KCOL_LID
            # filled >= 0.5, ring 0.3-0.5, small dot below 0.3 (below the PnP threshold)
            if kc[i] >= 0.3:
                cv2.circle(img, (int(u), int(v)), 5, col, -1 if kc[i] >= 0.5 else 2)
            else:
                cv2.circle(img, (int(u), int(v)), 2, col, -1)
            if show_ids:
                cv2.putText(img, str(i), (int(u) + 5, int(v) - 5), 0, 0.4, (255, 255, 255), 1)
        lines = (["TRACKED"] if c.get("tracked") else []) + ["%s %.2f" % (c["pose"][:5], c["conf"])]
        if "color" in c:
            lines.append("%s %.2f" % (c["color"], c["color_conf"]))
            lines.append("%s %.2f" % (c["brand"], c["brand_conf"]))
        lines.append("kp %.2f med, %d>=0.3" % (float(np.median(kc[:n])), int((kc[:n] >= 0.3).sum())))
        if "pnp_dist" in c:
            if "stereo_dist" in c:
                lines.append("pnp %.3f m  stereo %.3f m  (x%.3f)" % (c["pnp_dist"], c["stereo_dist"], c["ratio"]))
            else:
                lines.append("pnp %.3f m (fit %.1f px)" % (c["pnp_dist"], c["pnp_err"]))
        if "box_dist" in c:
            lines.append("%.2f m (box%s)" % (c["box_dist"], "" if c["pose"] == "standing" else ", rough"))
        if partial:
            lines.append("partial")
        for li, t in enumerate(lines):
            y = max(y0 - 8 - 18 * (len(lines) - 1 - li), 14)
            text(img, t, (max(x0, 0), y), 0.55, (255, 255, 255))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="m1280")
    ap.add_argument("--conf", type=float, default=0.3, help="detector threshold (weak detections are still drawn, in gray)")
    ap.add_argument("--min-conf", type=float, default=0.6,
                    help="a detection counts as a can at or above this; 2026-12-18 desk test: false positives <= 0.54, real floor cans >= 0.66")
    ap.add_argument("--fps", type=float, default=15, help="30 is unstable over USB2 / bus power")
    ap.add_argument("--max-exposure-ms", type=float, default=0.0,
                    help="cap auto-exposure, e.g. 10 (less motion blur on a moving robot, but at night the gain maxes out: dark and grainy); 0 = no cap")
    ap.add_argument("--focus", default="129",
                    help="lens position 0-255 (default 129: sharp from 0.5 m to 2 m on the desktop unit; calibrated at 135), 'calib', or 'auto'")
    ap.add_argument("--save-dir", default=str(Path.home() / "can_data/real/oak_live"))
    add_args(ap)
    a = ap.parse_args()
    save = Path(a.save_dir); save.mkdir(parents=True, exist_ok=True)

    names = list(MODELS) if a.model in MODELS else [a.model]
    mi = names.index(a.model) if a.model in MODELS else 0
    pipes = {}

    def get(name):
        if name not in pipes:
            path, sz = MODELS.get(name, (name, 1280))
            print("loading", path, "imgsz", sz)
            pipes[name] = CanPipeline(str(path), str(ATTR), imgsz=sz, conf=a.conf)
        return pipes[name]

    with dai.Device(make_pipeline(a.fps)) as dev, WebView.from_args("can detector", a, buttons=BUTTONS) as view:
        calib = dev.readCalibration()
        K = np.array(calib.getCameraIntrinsics(dai.CameraBoardSocket.CAM_A, W, H))
        dist = list(calib.getDistortionCoefficients(dai.CameraBoardSocket.CAM_A))[:8]
        hfov = math.degrees(2 * math.atan(W / 2 / K[0, 0]))
        info = {"device": dev.getDeviceInfo().name if hasattr(dev, "getDeviceInfo") else "",
                "mxid": dev.getMxId(), "product": calib.getEepromData().productName,
                "board": calib.getEepromData().boardName, "size": [W, H], "K": K.tolist(),
                "dist": dist, "hfov_deg": hfov}
        info["usb_speed"] = str(dev.getUsbSpeed())
        ctrl = dai.CameraControl()
        if a.focus == "auto":
            ctrl.setAutoFocusMode(dai.CameraControl.AutoFocusMode.CONTINUOUS_VIDEO)
            info["focus"] = "auto"
        else:
            lp = calib.getLensPosition(dai.CameraBoardSocket.CAM_A) if a.focus == "calib" else int(a.focus)
            lp = int(lp) if lp else 130
            ctrl.setManualFocus(lp)
            info["focus"] = {"manual_lens_position": lp, "source": a.focus}
        cap_on = a.max_exposure_ms > 0
        if cap_on:
            ctrl.setAutoExposureLimit(int(a.max_exposure_ms * 1000))
        info["max_exposure_ms"] = a.max_exposure_ms
        ctl_q = dev.getInputQueue("control")
        ctl_q.send(ctrl)
        lens = info["focus"]["manual_lens_position"] if isinstance(info["focus"], dict) else 130
        print(json.dumps(info, indent=1))
        (save / "intrinsics.json").write_text(json.dumps(info, indent=1))

        q = dev.getOutputQueue("isp", maxSize=2, blocking=False)
        R0, t0 = camera_R(math.radians(30)), np.array([0, 0, 0.3])  # dummy pose (rays unused here)
        auto, last_auto, show_ids, show_outline, fps, tprev = False, 0.0, False, True, 0.0, time.time()
        show_weak = True
        flash, last_tag = 0, ""
        while True:
            msg = q.get()
            frame = msg.getCvFrame()
            try:
                lens_now = msg.getLensPosition()
            except Exception:
                lens_now = lens
            pipe = get(names[mi])
            cans = pipe(frame, K, R0, t0)
            for c in cans:
                if c["pose"] == "standing":
                    pp = pnp_pose(K, np.array(c["keypoints"]), np.array(c["kconf"]))
                    if pp is not None:
                        c["pnp_dist"] = float(np.linalg.norm(pp[1]))
                        c["pnp_err"] = pp[2]
                        c["outline"] = can_outline(K, pp[0], pp[1])
                # Fallback range from apparent size: a can is 66 mm across whichever way it lies, so the
                # box width (standing) or narrower side (lying) gives distance = fx * 0.066 / pixels.
                # Not valid for partial or edge-clipped cans.
                x0, y0, x1, y1 = c["box"]
                px = (x1 - x0) if c["pose"] == "standing" else min(x1 - x0, y1 - y0)
                if px > 4 and not c.get("partial", c["touches_edge"]):
                    c["box_dist"] = float(K[0, 0] * 0.066 / px)
            for c in cans:
                c["weak"] = c["conf"] < a.min_conf
            strong = [c for c in cans if not c["weak"]]
            vis = frame.copy()
            if show_weak:
                for c in cans:
                    if c["weak"]:
                        x0, y0, x1, y1 = map(int, c["box"])
                        cv2.rectangle(vis, (x0, y0), (x1, y1), (150, 150, 150), 1)
                        text(vis, "weak %.2f" % c["conf"], (max(x0, 0), max(y0 - 6, 14)), 0.5, (190, 190, 190))
            draw(vis, strong, K, show_ids, show_outline)
            now = time.time(); fps = 0.9 * fps + 0.1 / max(now - tprev, 1e-3); tprev = now
            try:
                exp_ms, iso = msg.getExposureTime().total_seconds() * 1000, msg.getSensitivity()
            except Exception:
                exp_ms, iso = float("nan"), 0
            view.status({"model": names[mi], "fps": "%.0f" % fps,
                         "cans": "%d (+%d weak)" % (len(strong), len(cans) - len(strong)), "lens": lens_now,
                         "exposure": "%.1f ms%s" % (exp_ms, " (cap %g)" % a.max_exposure_ms if cap_on else " (no cap)"),
                         "iso": iso, "auto-save": "ON" if auto else "off"})
            if flash > 0:  # brief on-screen confirmation of a save
                cv2.putText(vis, "SAVED" + (" " + last_tag if last_tag else ""), (W - 260, 50), 0, 1.2, (0, 255, 0), 3, cv2.LINE_AA)
                flash -= 1
            view.show(vis)
            k = view.poll_key()
            tag = {ord("1"): "_d050", ord("2"): "_d100", ord("3"): "_d200"}.get(k, "")
            snap = k == ord("s") or bool(tag) or (auto and now - last_auto > 2.0)
            if snap:
                stem = time.strftime("%Y%m%d_%H%M%S") + "_%03d" % int((now % 1) * 1000) + tag
                cv2.imwrite(str(save / f"{stem}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                cv2.imwrite(str(save / f"{stem}_det.jpg"), vis, [cv2.IMWRITE_JPEG_QUALITY, 85])
                (save / f"{stem}.json").write_text(json.dumps({"model": names[mi], "cans": cans}, default=to_json))
                last_auto = now
                last_tag = {"_d050": "0.5 m", "_d100": "1.0 m", "_d200": "2.0 m"}.get(tag, "")
                print("saved", stem, len(strong), "cans", len(cans) - len(strong), "weak")
                flash = 6
            if k == ord("q") or view.closed:
                break
            if k == ord("a"):
                auto = not auto
            if k in (ord(","), ord(".")):
                lens = int(np.clip(lens_now + (3 if k == ord(".") else -3), 0, 255))
                c = dai.CameraControl(); c.setManualFocus(lens); ctl_q.send(c)
            if k == ord("e") and a.max_exposure_ms > 0:
                cap_on = not cap_on
                c = dai.CameraControl()
                c.setAutoExposureLimit(int(a.max_exposure_ms * 1000) if cap_on else 132000)
                ctl_q.send(c)
            if k == ord("f"):  # one autofocus sweep, then the lens stays where it landed
                c = dai.CameraControl(); c.setAutoFocusMode(dai.CameraControl.AutoFocusMode.AUTO); c.setAutoFocusTrigger(); ctl_q.send(c)
            if k == ord("k"):
                show_ids = not show_ids
            if k == ord("w"):
                show_weak = not show_weak
            if k == ord("o"):
                show_outline = not show_outline
            if k == ord("m") and len(names) > 1:
                mi = (mi + 1) % len(names)


if __name__ == "__main__":
    main()
