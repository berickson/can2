"""Live can detector running ON the OAK-D (Myriad X); the host only decodes the output and draws.

    python detector/live_oak_nn.py [--blob path.blob] [--fps 15] [--threads 2] [--no-browser]

Default blob: n640_v2 (YOLO11n-pose, 640, sweep-blur trained), 15 fps on the original OAK-D, ~140 ms latency.
The m1280_v2 blob also runs (best_640x384_6shave.blob next to its weights) but only at < 4 fps. The camera gives 1280x720
ISP frames for display and a 640x360 preview, padded to 640x384 (12 px top and bottom) for the network.
Output (1, 6 + 3K, 5040): rows 0-3 box cx, cy, w, h in input px; 4-5 class scores (standing, lying, already
sigmoid); then K keypoints as x, y, visibility (already sigmoid). K = 8 for the v2 blobs (30 rows) and 9 from v3 on
(33 rows; point 8 = lid centre); decode() reads K from the row count, so both kinds of blob work. NMS runs on the host.

The view opens in a browser window (detector/webview.py); its side panel shows the network's rate on the device
(nn fps) and the latency from capture to decoded result.

Keys (in the viewer, also as buttons): q quit (or close the window) | s save | k keypoint ids | o can outline |
      w weak boxes | h hide/show the buttons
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
from can_geometry import can_outline, pnp_pose  # noqa: E402
from live_oak import draw, text, to_json  # noqa: E402
from webview import WebView, add_args  # noqa: E402

W, H = 1280, 720
NW, NH, PAD = 640, 384, 12  # network input; the 640x360 preview is padded by 12 px top and bottom
SCALE = W / NW
DEFAULT_BLOB = Path.home() / "can_data/runs/n640_v3/weights/best_640x384_6shave.blob"  # YOLO11n-pose round 3: 9 keypoints, overhead/close data (n640_v2 read cans ~8% small)
BUTTONS = [("s", "save"), ("k", "keypoint ids"), ("o", "can outline"), ("w", "weak (gray) boxes"),
           ("h", "hide buttons"), ("q", "quit")]
N_ANCHORS = sum((NW // s) * (NH // s) for s in (8, 16, 32))  # 5040 at 640x384


def nn_output(msg):
    """The network's output as a (rows, anchors) array; rows = 6 + 3 * keypoints (30 or 33)."""
    a = np.array(msg.getFirstLayerFp16(), np.float32)
    return a.reshape(-1, N_ANCHORS)


def make_pipeline(blob, fps, threads, lens, control=False):
    """control=True adds an XLinkIn "control" for runtime CameraControl (focus)."""
    p = dai.Pipeline()
    cam = p.create(dai.node.ColorCamera)
    cam.setBoardSocket(dai.CameraBoardSocket.CAM_A)
    cam.setResolution(dai.ColorCameraProperties.SensorResolution.THE_1080_P)
    cam.setIspScale(2, 3)  # 1280x720, full field of view
    cam.setPreviewSize(NW, NW * H // W)  # 640x360, same field of view
    cam.setInterleaved(False)
    cam.setColorOrder(dai.ColorCameraProperties.ColorOrder.BGR)
    cam.setFps(fps)
    cam.initialControl.setManualFocus(lens)

    if control:
        ci = p.create(dai.node.XLinkIn)
        ci.setStreamName("control")
        ci.out.link(cam.inputControl)
    outs = [("isp", cam.isp)]
    if blob is not None:  # blob=None: camera only (focus calibration)
        manip = p.create(dai.node.ImageManip)
        manip.initialConfig.setResizeThumbnail(NW, NH, 114, 114, 114)  # letterbox 640x360 -> 640x384
        manip.initialConfig.setFrameType(dai.ImgFrame.Type.BGR888p)
        manip.setMaxOutputFrameSize(NW * NH * 3)
        manip.inputImage.setBlocking(False)  # newest frame wins: never queue old frames on the device
        manip.inputImage.setQueueSize(1)
        cam.preview.link(manip.inputImage)

        nn = p.create(dai.node.NeuralNetwork)
        nn.setBlobPath(str(blob))
        nn.setNumInferenceThreads(threads)
        nn.input.setBlocking(False)
        nn.input.setQueueSize(1)
        manip.out.link(nn.input)
        outs.append(("nn", nn.out))
    for name, src in outs:
        x = p.create(dai.node.XLinkOut)
        x.setStreamName(name)
        x.input.setBlocking(False)  # default is blocking, 8 deep: a slow USB link or host then shows stale frames
        x.input.setQueueSize(1)
        src.link(x.input)
    return p


def decode(out, conf=0.3, iou=0.5):
    """(6 + 3K, anchors) network output -> list of can dicts in 1280x720 pixels, each with K keypoints."""
    nk = (out.shape[0] - 6) // 3
    assert out.shape[0] == 6 + 3 * nk, out.shape
    sc = out[4:6].max(0)
    keep = np.nonzero(sc >= conf)[0]
    if len(keep) == 0:
        return []
    cx, cy, bw, bh = out[0:4, keep]
    boxes = np.stack([cx - bw / 2, cy - bh / 2, bw, bh], 1)
    idx = cv2.dnn.NMSBoxes(boxes.tolist(), sc[keep].tolist(), conf, iou)
    cans = []
    for j in np.array(idx).reshape(-1):
        a = keep[j]
        x0, y0 = (cx[j] - bw[j] / 2) * SCALE, (cy[j] - bh[j] / 2 - PAD) * SCALE
        x1, y1 = (cx[j] + bw[j] / 2) * SCALE, (cy[j] + bh[j] / 2 - PAD) * SCALE
        k = out[6:6 + 3 * nk, a].reshape(nk, 3)
        kp = np.stack([k[:, 0] * SCALE, (k[:, 1] - PAD) * SCALE], 1)
        cans.append({
            "box": [float(x0), float(y0), float(x1), float(y1)],
            "conf": float(sc[a]),
            "pose": "standing" if out[4, a] >= out[5, a] else "lying",
            "keypoints": kp.tolist(), "kconf": k[:, 2].tolist(),
            "touches_edge": bool(x0 < 2 or y0 < 2 or x1 > W - 2 or y1 > H - 2),
        })
    return cans


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--blob", default=str(DEFAULT_BLOB))
    ap.add_argument("--fps", type=float, default=15)
    ap.add_argument("--threads", type=int, default=2, help="inference threads on the device")
    ap.add_argument("--conf", type=float, default=0.3)
    ap.add_argument("--min-conf", type=float, default=0.6)
    ap.add_argument("--focus", type=int, default=129)
    ap.add_argument("--save-dir", default=str(Path.home() / "can_data/real/oak_nn"))
    add_args(ap)
    a = ap.parse_args()
    save = Path(a.save_dir); save.mkdir(parents=True, exist_ok=True)

    with dai.Device(make_pipeline(a.blob, a.fps, a.threads, a.focus)) as dev, \
            WebView.from_args("can detector on the OAK-D", a, buttons=BUTTONS) as view:
        K = np.array(dev.readCalibration().getCameraIntrinsics(dai.CameraBoardSocket.CAM_A, W, H))
        q_isp = dev.getOutputQueue("isp", maxSize=8, blocking=False)
        q_nn = dev.getOutputQueue("nn", maxSize=4, blocking=False)
        frames = {}  # isp frames by sequence number, waiting for their network result
        nn_times, lat = deque(maxlen=30), 0.0
        show_ids, show_outline, show_weak = False, True, True
        cans, vis_frame = [], None
        print("blob", a.blob)
        while True:
            for m in q_isp.tryGetAll():
                frames[m.getSequenceNum()] = m
            got = False
            for m in q_nn.tryGetAll():
                seq = m.getSequenceNum()
                cans = decode(nn_output(m), a.conf)
                nn_times.append(time.monotonic())
                lat = (dai.Clock.now() - m.getTimestamp()).total_seconds() * 1000
                if seq in frames:
                    vis_frame = frames[seq].getCvFrame()
                got = True
                for s in [s for s in frames if s <= seq]:
                    del frames[s]
            if len(frames) > 30:  # network fell far behind; drop the oldest frames
                for s in sorted(frames)[:-30]:
                    del frames[s]
            if not got:  # keys wait in the viewer's queue until the next frame; q also sets view.closed
                time.sleep(0.005)
                if view.closed:
                    break
                continue
            if vis_frame is None:
                continue

            for c in cans:
                c["weak"] = c["conf"] < a.min_conf
                if c["pose"] == "standing" and not c["weak"]:
                    pp = pnp_pose(K, np.array(c["keypoints"]), np.array(c["kconf"]))
                    if pp is not None:
                        c["pnp_dist"], c["pnp_err"] = float(np.linalg.norm(pp[1])), float(pp[2])
                        c["outline"] = can_outline(K, pp[0], pp[1])
            strong = [c for c in cans if not c["weak"]]
            vis = vis_frame.copy()
            if show_weak:
                for c in cans:
                    if c["weak"]:
                        x0, y0, x1, y1 = map(int, c["box"])
                        cv2.rectangle(vis, (x0, y0), (x1, y1), (150, 150, 150), 1)
                        text(vis, "weak %.2f" % c["conf"], (max(x0, 0), max(y0 - 6, 14)), 0.5, (190, 190, 190))
            draw(vis, strong, K, show_ids, show_outline)
            nn_fps = (len(nn_times) - 1) / (nn_times[-1] - nn_times[0]) if len(nn_times) > 1 else 0.0
            view.status({"model": "ON-DEVICE " + Path(a.blob).parent.parent.name, "nn": "%.1f fps" % nn_fps,
                         "latency": "%.0f ms" % lat, "cans": "%d (+%d weak)" % (len(strong), len(cans) - len(strong))})
            view.show(vis)
            k = view.poll_key()
            if k == ord("q") or view.closed:
                break
            if k == ord("s"):
                stem = time.strftime("%Y%m%d_%H%M%S")
                cv2.imwrite(str(save / f"{stem}.jpg"), vis_frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                cv2.imwrite(str(save / f"{stem}_det.jpg"), vis, [cv2.IMWRITE_JPEG_QUALITY, 85])
                (save / f"{stem}.json").write_text(json.dumps({"blob": a.blob, "cans": cans}, default=to_json))
                print("saved", stem)
            show_ids ^= k == ord("k"); show_outline ^= k == ord("o")
            show_weak ^= k == ord("w")


if __name__ == "__main__":
    main()
