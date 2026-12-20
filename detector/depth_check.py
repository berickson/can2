"""Check the PnP can scale against the OAK-D's stereo depth (no tape measure, no can model in the depth).

    ~/can_data/.venv/bin/python detector/depth_check.py [--blob path.blob]

For each confident standing can with a PnP pose, it projects points on the can's front face (the side facing
the camera, 30-95 mm up the body), reads the stereo depth there (aligned to the RGB camera), and compares it
with the depth PnP predicts for the same points. ratio = stereo / PnP:
    ~1.00  the keypoints and the can model agree with the real can's size
    < 1    the can is really closer than PnP says: keypoints sit inside the real edges, so the drawn can is small
The HUD keeps a running median per can position; s saves frame + numbers to ~/can_data/real/depth_check.
Works from ~0.2 m (extended disparity); stereo depth error is ~1% at 0.5 m on the original OAK-D.
"""
import argparse
import json
import sys
import time
from collections import deque
from pathlib import Path

import cv2
import depthai as dai
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from can_geometry import R_BODY, can_outline, pnp_pose  # noqa: E402
from live_oak import draw, text, to_json  # noqa: E402
from live_oak_nn import DEFAULT_BLOB, H, W, decode, make_pipeline  # noqa: E402

FACE = np.array([[R_BODY * np.cos(a), R_BODY * np.sin(a), z]
                 for z in (0.030, 0.045, 0.060, 0.075, 0.090) for a in np.radians([-20, 0, 20])])


def add_stereo(p):
    left, right = p.create(dai.node.MonoCamera), p.create(dai.node.MonoCamera)
    for m, s in ((left, dai.CameraBoardSocket.CAM_B), (right, dai.CameraBoardSocket.CAM_C)):
        m.setBoardSocket(s)
        m.setResolution(dai.MonoCameraProperties.SensorResolution.THE_400_P)
        m.setFps(15)
    st = p.create(dai.node.StereoDepth)
    st.setDefaultProfilePreset(dai.node.StereoDepth.PresetMode.HIGH_ACCURACY)
    st.setLeftRightCheck(True)
    st.setExtendedDisparity(True)  # min depth ~0.2 m at 400p
    st.setDepthAlign(dai.CameraBoardSocket.CAM_A)
    st.setOutputSize(W, H)
    left.out.link(st.left); right.out.link(st.right)
    x = p.create(dai.node.XLinkOut); x.setStreamName("depth"); st.depth.link(x.input)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blob", default=str(DEFAULT_BLOB))
    ap.add_argument("--min-conf", type=float, default=0.6)
    ap.add_argument("--focus", type=int, default=129)
    ap.add_argument("--save-dir", default=str(Path.home() / "can_data/real/depth_check"))
    a = ap.parse_args()
    save = Path(a.save_dir); save.mkdir(parents=True, exist_ok=True)
    p = make_pipeline(a.blob, 15, 2, a.focus)
    add_stereo(p)
    with dai.Device(p) as dev:
        K = np.array(dev.readCalibration().getCameraIntrinsics(dai.CameraBoardSocket.CAM_A, W, H))
        q_isp, q_nn, q_d = (dev.getOutputQueue(n, maxSize=8, blocking=False) for n in ("isp", "nn", "depth"))
        frames, depths = {}, deque(maxlen=10)
        hist = {}  # rounded can position -> deque of ratios
        win = "PnP vs stereo depth"
        cv2.namedWindow(win, cv2.WINDOW_NORMAL); cv2.resizeWindow(win, W, H)
        while True:
            for m in q_isp.tryGetAll():
                frames[m.getSequenceNum()] = m
            for m in q_d.tryGetAll():
                depths.append((m.getTimestamp().total_seconds(), m.getFrame()))
            msgs = q_nn.tryGetAll()
            if not msgs or not depths:
                if cv2.waitKey(5) & 0xFF == ord("q"):
                    break
                continue
            m = msgs[-1]
            seq, t = m.getSequenceNum(), m.getTimestamp().total_seconds()
            if seq not in frames:
                continue
            img = frames[seq].getCvFrame()
            for s in [s for s in frames if s <= seq]:
                del frames[s]
            td, depth = min(depths, key=lambda d: abs(d[0] - t))
            cans = [c for c in decode(np.array(m.getFirstLayerFp16(), np.float32).reshape(30, -1))
                    if c["conf"] >= a.min_conf and c["pose"] == "standing"]
            results = []
            for c in cans:
                pp = pnp_pose(K, np.array(c["keypoints"]), np.array(c["kconf"]))
                if pp is None:
                    continue
                rvec, tvec, err = pp
                c["pnp_dist"], c["pnp_err"] = float(np.linalg.norm(tvec)), float(err)
                c["outline"] = can_outline(K, rvec, tvec)
                R, _ = cv2.Rodrigues(rvec)
                Pc = (R @ FACE.T + tvec.reshape(3, 1)).T  # camera-frame face points
                uv = (K @ Pc.T).T; uv = uv[:, :2] / uv[:, 2:]
                ratios = []
                for (u, v), z in zip(uv, Pc[:, 2]):
                    u, v = int(round(u)), int(round(v))
                    if 3 <= u < W - 3 and 3 <= v < H - 3:
                        patch = depth[v - 3:v + 4, u - 3:u + 4].astype(float)
                        patch = patch[patch > 0]
                        if len(patch) > 20:
                            ratios.append(np.median(patch) / 1000 / z)
                            cv2.circle(img, (u, v), 3, (255, 255, 0), -1)
                if len(ratios) >= 6:
                    r = float(np.median(ratios))
                    key = tuple(np.round(tvec.ravel()[[0, 2]] / 0.05).astype(int))
                    hist.setdefault(key, deque(maxlen=60)).append(r)
                    c["ratio"], c["ratio_med"] = r, float(np.median(hist[key]))
                    c["dt_ms"] = (td - t) * 1000
                    results.append(c)
            vis = img.copy()
            draw(vis, cans, K, False, True)
            for c in results:
                x0, y0, x1, y1 = map(int, c["box"])
                text(vis, "stereo/pnp %.3f  running %.3f  (%.2f m)" % (c["ratio"], c["ratio_med"], c["pnp_dist"]),
                     (x0, min(y1 + 22, H - 40)), 0.65, (255, 255, 0), 2)
            text(vis, "cyan dots: front-face points where stereo depth is read   q quit  s save", (10, H - 12), 0.6, (255, 255, 255))
            cv2.imshow(win, vis)
            k = cv2.waitKey(1) & 0xFF
            if k == ord("q") or cv2.getWindowProperty(win, cv2.WND_PROP_VISIBLE) < 1:
                break
            if k == ord("s"):
                stem = time.strftime("%Y%m%d_%H%M%S")
                cv2.imwrite(str(save / f"{stem}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
                cv2.imwrite(str(save / f"{stem}_det.jpg"), vis, [cv2.IMWRITE_JPEG_QUALITY, 85])
                np.save(save / f"{stem}_depth.npy", depth)
                (save / f"{stem}.json").write_text(json.dumps({"blob": a.blob, "K": K, "cans": results}, default=to_json))
                print("saved", stem, ["%.3f" % c["ratio"] for c in results])
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
