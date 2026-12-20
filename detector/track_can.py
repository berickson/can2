"""Point the pan-tilt head at a can: detector on the OAK-D, head over nerd-servo-buddy, TF from the URDF.

    ~/can_data/.venv/bin/python detector/track_can.py [--blob path.blob] [--max-speed 60] [--depth]

--depth also runs stereo depth and labels each can with stereo/PnP depth on its front face (see depth_check.py),
and CORRECTS the PnP distance with it (outline, rig position and range use the stereo scale; PnP keeps the pose).

Focus: with head/focus.yaml (detector/focus_cal.py) the lens follows the top of the tracked can (lid centre from
the pose), or with no can, where the optical axis meets can-top height (12.2 cm above the rig's surface).
--focus N fixes the lens instead.

Needs head/calibration.yaml calibrated (head/calibrate.py). Starts HOLDING where the head is; nothing moves until
you press a key.

Each detection is turned into absolute pan/tilt angles using the head pose at the frame's CAPTURE time (from the
servo readback history), so the ~140 ms network latency doesn't make it overshoot or hunt. The PnP can pose goes
through the URDF to base_footprint (the surface the rig stands on): a can standing on that surface should read
z ~ 0, which checks the URDF heights and the calibration together.

Keys: t track on/off | space stop here | c centre (pan 0, tilt -20) | v look straight down | arrows jog 5 deg
      q quit | s save | k keypoint ids | o outline | w weak boxes | h help
"""
import argparse
import json
import math
import sys
import time
from collections import deque
from pathlib import Path

import cv2
import depthai as dai
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "head"))
from can_geometry import can_outline, pnp_pose  # noqa: E402
from head import Head, Kinematics  # noqa: E402
from live_oak import draw, text, to_json  # noqa: E402
from live_oak_nn import DEFAULT_BLOB, H, W, decode, make_pipeline  # noqa: E402

HELP = ["t track on/off   space stop   c centre   v straight down   arrows jog 5 deg",
        "q quit   s save   k keypoint ids   o outline   w weak boxes   h hide help"]
KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364  # cv2.waitKeyEx codes on Linux/GTK


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blob", default=str(DEFAULT_BLOB))
    ap.add_argument("--fps", type=float, default=15)
    ap.add_argument("--conf", type=float, default=0.3)
    ap.add_argument("--min-conf", type=float, default=0.6)
    ap.add_argument("--focus", type=int, default=None, help="fixed lens position 0-255 (default: auto from focus.yaml)")
    ap.add_argument("--max-speed", type=float, default=60, help="deg/s")
    ap.add_argument("--deadband", type=float, default=1.0, help="deg; smaller aim errors are ignored")
    ap.add_argument("--lost", type=float, default=1.5, help="s without the can before it stops and holds")
    ap.add_argument("--depth", action="store_true", help="add stereo depth and the stereo/PnP scale check")
    ap.add_argument("--save-dir", default=None, help="default ~/can_data/real/track (depth_check with --depth)")
    a = ap.parse_args()
    save = Path(a.save_dir or Path.home() / "can_data/real" / ("depth_check" if a.depth else "track"))
    save.mkdir(parents=True, exist_ok=True)
    focus_fit = None
    fy = Path(__file__).resolve().parent.parent / "head" / "focus.yaml"
    if a.focus is None and fy.exists():
        import yaml
        focus_fit = yaml.safe_load(fy.read_text()).get("fit") or None
    pipeline = make_pipeline(a.blob, a.fps, 2, a.focus if a.focus is not None else 129, control=True)
    if a.depth:
        from depth_check import add_stereo, stereo_ratio
        add_stereo(pipeline)
    kin = Kinematics()

    with Head(max_speed=math.radians(a.max_speed)) as head, \
            dai.Device(pipeline) as dev:
        K = np.array(dev.readCalibration().getCameraIntrinsics(dai.CameraBoardSocket.CAM_A, W, H))
        Kinv = np.linalg.inv(K)
        q_isp = dev.getOutputQueue("isp", maxSize=8, blocking=False)
        q_nn = dev.getOutputQueue("nn", maxSize=4, blocking=False)
        q_d = dev.getOutputQueue("depth", maxSize=8, blocking=False) if a.depth else None
        q_ctl = dev.getInputQueue("control")
        lens_now, lens_sent_t, focus_d = (a.focus if a.focus is not None else 129), 0.0, None
        depths, ratio_hist, depth = deque(maxlen=10), {}, None
        frames, nn_times, lat = {}, deque(maxlen=30), 0.0
        show_ids, show_outline, show_weak, show_help = False, True, True, True
        tracking, last_seen, locked = False, 0.0, None  # locked: base-frame aim direction of the tracked can
        cans, vis_frame, tracked = [], None, None
        log_path = save / "track_log.csv"
        log = open(log_path, "a")
        log.write("# t_cap,pan,tilt,box_cx,box_cy,box_w,box_h,conf,pose,n_strong,aim_xyz,pan_target,tilt_target,moved\n")
        print("logging tracking to", log_path)
        win = "track can"
        cv2.namedWindow(win, cv2.WINDOW_NORMAL); cv2.resizeWindow(win, W, H)
        while True:
            for m in q_isp.tryGetAll():
                frames[m.getSequenceNum()] = m
            if q_d is not None:
                for m in q_d.tryGetAll():
                    depths.append((m.getTimestamp().total_seconds(), m.getFrame()))
            got = False
            for m in q_nn.tryGetAll():
                seq = m.getSequenceNum()
                cans = decode(np.array(m.getFirstLayerFp16(), np.float32).reshape(30, -1), a.conf)
                t_cap = m.getTimestamp().total_seconds()  # depthai syncs this to the host's monotonic clock
                nn_times.append(time.monotonic())
                lat = (time.monotonic() - t_cap) * 1000
                if seq in frames:
                    vis_frame = frames[seq].getCvFrame()
                    depth = min(depths, key=lambda d: abs(d[0] - t_cap))[1] if depths else None
                got = True
                for s in [s for s in frames if s <= seq]:
                    del frames[s]
            if len(frames) > 30:
                for s in sorted(frames)[:-30]:
                    del frames[s]

            if got:
                q_cap = head.joints_at(t_cap)
                T = kin.fk(q_cap)
                tracked = None
                for c in cans:
                    c["weak"] = c["conf"] < a.min_conf
                    if c["weak"]:
                        continue
                    x0, y0, x1, y1 = c["box"]
                    d = T[:3, :3] @ (Kinv @ np.array([(x0 + x1) / 2, (y0 + y1) / 2, 1.0]))
                    c["dir"] = d / np.linalg.norm(d)
                    if c["pose"] == "standing":
                        pp = pnp_pose(K, np.array(c["keypoints"]), np.array(c["kconf"]))
                        if pp is not None:
                            c["pnp_dist"], c["pnp_err"] = float(np.linalg.norm(pp[1])), float(pp[2])
                            c["outline"] = can_outline(K, pp[0], pp[1])
                            c["base_xyz"] = (T @ np.append(pp[1].ravel(), 1.0))[:3].tolist()
                            if depth is not None:
                                r = stereo_ratio(K, depth, pp[0], pp[1])
                                if r is not None:
                                    cell = tuple(np.round(np.array(c["base_xyz"][:2]) / 0.05).astype(int))
                                    ratio_hist.setdefault(cell, deque(maxlen=60)).append(r)
                                    c["ratio"], c["ratio_med"] = r, float(np.median(ratio_hist[cell]))
                                    c["pp"] = pp
                                    # stereo sets the scale, PnP keeps the pose: slide the can along its ray
                                    c["pnp_base_xyz"] = c["base_xyz"]
                                    tv = pp[1] * r
                                    c["stereo_dist"] = float(np.linalg.norm(tv))
                                    c["outline"] = can_outline(K, pp[0], tv)
                                    c["base_xyz"] = (T @ np.append(tv.ravel(), 1.0))[:3].tolist()
                            c["tvec_used"] = pp[1] * c.get("ratio", 1.0)
                            c["rvec"] = pp[0]
                strong = [c for c in cans if not c["weak"]]
                if strong:
                    # keep the can we were on (nearest in direction); otherwise take the most confident
                    tracked = (max(strong, key=lambda c: float(c["dir"] @ locked)) if locked is not None
                               else max(strong, key=lambda c: c["conf"]))
                    if locked is not None and float(tracked["dir"] @ locked) < math.cos(math.radians(15)):
                        tracked = max(strong, key=lambda c: c["conf"])
                    locked, last_seen = tracked["dir"], time.monotonic()
                    if tracking:
                        # 3D aim point: the detection's ray (from the capture-time camera) meets the height of
                        # the can's visible centre: mid-can seen from the side, the lid seen from above. Exact IK
                        # to that point accounts for the camera sitting 68 mm above the tilt axis, which makes
                        # direction-only aiming overshoot and hunt when the can is within ~15 cm.
                        dvec, C = tracked["dir"], T[:3, 3]
                        zt = 0.033 if tracked["pose"] == "lying" else 0.061 + 0.061 * max(0.0, -dvec[2])
                        X = None
                        if dvec[2] < -0.05 and C[2] > zt:
                            X = C + (zt - C[2]) / dvec[2] * dvec
                            pan_t, tilt_t = kin.aim_point(X)
                        else:
                            pan_t, tilt_t = Kinematics.aim(dvec)
                        tq = head.get_target()
                        pan_t = tq["pan"] if pan_t is None else pan_t  # straight below the pan axis: keep pan
                        tilt_t = tq["tilt"] if tilt_t is None else tilt_t
                        moved = max(abs(pan_t - tq["pan"]), abs(tilt_t - tq["tilt"])) > math.radians(a.deadband)
                        if moved:
                            head.set_target(pan=pan_t, tilt=tilt_t)
                        tracked["aim_X"] = X
                        bx0, by0, bx1, by1 = tracked["box"]
                        log.write("%.3f,%.2f,%.2f,%.0f,%.0f,%.0f,%.0f,%.2f,%s,%d,%s,%.2f,%.2f,%d\n" % (
                            t_cap, math.degrees(q_cap["pan"]), math.degrees(q_cap["tilt"]), (bx0 + bx1) / 2,
                            (by0 + by1) / 2, bx1 - bx0, by1 - by0, tracked["conf"], tracked["pose"], len(strong),
                            "" if X is None else "%.3f;%.3f;%.3f" % tuple(X), math.degrees(pan_t),
                            math.degrees(tilt_t), moved))
                        log.flush()
                elif tracking and time.monotonic() - last_seen > a.lost:
                    head.set_target(**head.joints())  # lost it: stop where we are
                    locked = None

            if got and focus_fit:
                if tracked is not None and "tvec_used" in tracked:
                    R, _ = cv2.Rodrigues(tracked["rvec"])
                    focus_d = float((R @ np.array([0, 0, 0.122]) + np.ravel(tracked["tvec_used"]))[2])  # lid centre depth
                else:
                    dz = T[2, 2]
                    focus_d = (0.122 - T[2, 3]) / dz if dz < -0.05 else 2.0  # axis meets can-top height
                focus_d = min(max(focus_d, 0.05), 3.0)
                lens = int(round(min(max(focus_fit["a"] + focus_fit["b"] / focus_d, 0), 255)))
                if abs(lens - lens_now) >= 3 and time.monotonic() - lens_sent_t > 0.2:
                    ctl = dai.CameraControl(); ctl.setManualFocus(lens); q_ctl.send(ctl)
                    lens_now, lens_sent_t = lens, time.monotonic()

            if vis_frame is None or not got:
                k = cv2.waitKeyEx(5)
            else:
                strong = [c for c in cans if not c.get("weak")]
                vis = vis_frame.copy()
                if show_weak:
                    for c in cans:
                        if c.get("weak"):
                            x0, y0, x1, y1 = map(int, c["box"])
                            cv2.rectangle(vis, (x0, y0), (x1, y1), (150, 150, 150), 1)
                            text(vis, "weak %.2f" % c["conf"], (max(x0, 0), max(y0 - 6, 14)), 0.5, (190, 190, 190))
                draw(vis, strong, K, show_ids, show_outline)
                for c in strong:
                    if "ratio" in c:
                        stereo_ratio(K, depth, c["pp"][0], c["pp"][1], vis)  # cyan dots where depth is read
                        x0, y0, x1, y1 = map(int, c["box"])
                        text(vis, "stereo/pnp %.3f  running %.3f  -> %.3f m" % (c["ratio"], c["ratio_med"], c["stereo_dist"]),
                             (x0, min(y1 + 44, H - 40)), 0.6, (255, 255, 0), 2)
                cv2.drawMarker(vis, (int(K[0, 2]), int(K[1, 2])), (255, 255, 255), cv2.MARKER_CROSS, 30, 1)
                if tracked is not None:
                    x0, y0, x1, y1 = map(int, tracked["box"])
                    cv2.rectangle(vis, (x0 - 5, y0 - 5), (x1 + 5, y1 + 5), (255, 255, 255), 3)
                    text(vis, "TRACKED", (x0, max(y0 - 50, 14)), 0.6, (255, 255, 255), 2)
                    cx, cy = int((x0 + x1) / 2), int((y0 + y1) / 2)
                    cv2.drawMarker(vis, (cx, cy), (255, 255, 255), cv2.MARKER_TILTED_CROSS, 24, 2)
                    cv2.line(vis, (cx, cy), (int(K[0, 2]), int(K[1, 2])), (255, 255, 255), 1)
                    if "base_xyz" in tracked:
                        bx, by, bz = tracked["base_xyz"]
                        text(vis, "rig x %.2f y %.2f z %+.3f m  (range %.2f%s)" % (
                            bx, by, bz, math.hypot(bx, by), ", stereo-scaled" if "ratio" in tracked else ""),
                             (x0, min(y1 + 22, H - 40)), 0.6, (255, 0, 255), 2)
                q = head.joints()
                nn_fps = (len(nn_times) - 1) / (nn_times[-1] - nn_times[0]) if len(nn_times) > 1 else 0.0
                tl = head.load.get("tilt", 0)
                hud = "%s  pan %+.1f  tilt %+.1f (load %d%%, sag corr %+.1f)  %s  nn %.1f fps  latency %.0f ms%s" % (
                    "TRACKING" if tracking else "HOLDING", math.degrees(q["pan"]), math.degrees(q["tilt"]), abs(tl) // 10,
                    math.degrees(head.offset.get("tilt", 0.0)),
                    ("focus %.2f m (lens %d)" % (focus_d, lens_now)) if focus_fit and focus_d else "lens %d" % lens_now,
                    nn_fps, lat, "  [%s]" % head.error if head.error else "")
                if abs(tl) > 500:
                    text(vis, "TILT LOAD %d%%: against the stop? jog up" % (abs(tl) // 10), (10, H - 44), 0.8, (0, 0, 255), 2)
                text(vis, hud, (10, H - 12), 0.7, (0, 255, 0) if tracking else (0, 255, 255), 2)
                if show_help:
                    for hi, t in enumerate(HELP):
                        text(vis, t, (10, 24 + 22 * hi), 0.6, (255, 255, 255))
                cv2.imshow(win, vis)
                k = cv2.waitKeyEx(1)
                if k == ord("s"):
                    stem = time.strftime("%Y%m%d_%H%M%S")
                    cv2.imwrite(str(save / f"{stem}.jpg"), vis_frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                    cv2.imwrite(str(save / f"{stem}_det.jpg"), vis, [cv2.IMWRITE_JPEG_QUALITY, 85])
                    (save / f"{stem}.json").write_text(json.dumps(
                        {"blob": a.blob, "joints_at_capture": q_cap, "lens": lens_now, "focus_m": focus_d, "cans": cans}, default=to_json))
                    if a.depth and depth is not None:
                        np.save(save / f"{stem}_depth.npy", depth)
                    print("saved", stem, ["%.3f" % c["ratio"] for c in cans if "ratio" in c])

            if k == ord("q") or cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1:
                break
            if k == ord("t"):
                tracking = not tracking
                if not tracking:
                    head.set_target(**head.joints())
            elif k == ord(" "):
                tracking = False
                head.set_target(**head.joints())
            elif k == ord("v"):
                tracking = False
                head.set_target(tilt=math.radians(-90))
            elif k == ord("c"):
                tracking = False
                head.set_target(pan=0.0, tilt=math.radians(-20))
            elif k in (KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN):
                tracking = False
                tq = head.get_target()
                step = math.radians(5)
                head.set_target(pan=tq["pan"] + step * ((k == KEY_LEFT) - (k == KEY_RIGHT)),
                                tilt=tq["tilt"] + step * ((k == KEY_UP) - (k == KEY_DOWN)))
            show_ids ^= k == ord("k"); show_outline ^= k == ord("o")
            show_weak ^= k == ord("w"); show_help ^= k == ord("h")
    cv2.destroyAllWindows()
    print("stopped commanding; the failsafe holds the head. `python head/host_link.py /dev/ttyUSB0 release` frees it")


if __name__ == "__main__":
    main()
