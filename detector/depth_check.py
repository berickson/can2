"""Check the PnP can scale against the OAK-D's stereo depth (no tape measure, no can model in the depth).

    ~/can_data/.venv/bin/python detector/depth_check.py [track_can options]
    (same as: detector/track_can.py --depth; all the head controls work)

For each confident standing can with a PnP pose, it projects points on the can's front face (the side facing
the camera, 30-95 mm up the body), reads the stereo depth there (aligned to the RGB camera), and compares it
with the depth PnP predicts for the same points. ratio = stereo / PnP:
    ~1.00  the keypoints and the can model agree with the real can's size
    < 1    the can is really closer than PnP says: keypoints sit inside the real edges, so the drawn can is small
The label keeps a running median per can position on the rig (5 cm cells); s saves the depth map too.
Works from ~0.2 m (extended disparity); stereo depth error is ~1% at 0.5 m on the original OAK-D.
"""
import sys
from pathlib import Path

import cv2
import depthai as dai
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from can_geometry import R_BODY  # noqa: E402
from live_oak_nn import H, W  # noqa: E402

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


def stereo_ratio(K, depth, rvec, tvec, img=None):
    """Median of stereo depth / PnP depth over the can's front-face points, or None. Draws the points on img."""
    R, _ = cv2.Rodrigues(rvec)
    Pc = (R @ FACE.T + np.asarray(tvec, float).reshape(3, 1)).T
    uv = (K @ Pc.T).T
    uv = uv[:, :2] / uv[:, 2:]
    ratios = []
    for (u, v), z in zip(uv, Pc[:, 2]):
        u, v = int(round(u)), int(round(v))
        if 3 <= u < W - 3 and 3 <= v < H - 3:
            patch = depth[v - 3:v + 4, u - 3:u + 4].astype(float)
            patch = patch[patch > 0]
            if len(patch) > 20:
                ratios.append(np.median(patch) / 1000 / z)
                if img is not None:
                    cv2.circle(img, (u, v), 3, (255, 255, 0), -1)
    return float(np.median(ratios)) if len(ratios) >= 6 else None


if __name__ == "__main__":
    import track_can
    sys.argv.insert(1, "--depth")
    track_can.main()
