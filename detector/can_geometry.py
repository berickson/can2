"""Can floor position from detector keypoints.

Two estimators for a standing can, both using the keypoint layout of detector/sim/gen_cans.py
(0-3 bottom ring r 33 mm at z 9 mm: front, right, back, left; 4-7 lid rim r 27 mm at z 122 mm):

- floor_from_rays: needs the camera pose relative to the floor (height and tilt, which the
  robot knows from its pan-tilt angles). Each bottom-ring keypoint's ray is intersected
  with the plane z = 9 mm, and the ring center is fit from those points and the known
  radius. This is the "ellipse plus known diameter on a known floor" method.
- pose_from_pnp: needs only the intrinsics. All 8 points go into PnP against the can model,
  giving the can's full pose in the camera frame. Works without the camera pose.

Lying can (keypoints 0, 1 = end centers): rays through both are cut with the plane z = 33 mm
(the axis height), and the midpoint gives the can center on the floor.
"""

import cv2
import numpy as np

R_BODY, R_LID, Z_RING, CAN_H = 0.033, 0.027, 0.009, 0.122

MODEL_PTS = np.array(
    [[R_BODY, 0, Z_RING], [0, R_BODY, Z_RING], [-R_BODY, 0, Z_RING], [0, -R_BODY, Z_RING],
     [R_LID, 0, CAN_H], [0, R_LID, CAN_H], [-R_LID, 0, CAN_H], [0, -R_LID, CAN_H]], np.float64)
# Model frame: x = d (horizontal, toward the camera), z = up, so "right" = cross(z, d) = +y,
# matching the front, right, back, left order in gen_cans.py.


def rays(K, uv):
    uv = np.asarray(uv, np.float64).reshape(-1, 2)
    h = np.c_[uv, np.ones(len(uv))]
    return h @ np.linalg.inv(K).T  # camera-frame directions (OpenCV)


def floor_from_rays(K, R_cv, cam_t, kps, conf=None, min_conf=0.3):
    """kps: (8,2) pixels. R_cv: world-from-camera rotation (columns = camera axes in world),
    cam_t: camera position in world (floor is z = 0). Returns floor center (world xyz) or None."""
    kps = np.asarray(kps, np.float64)
    idx = [i for i in range(4) if conf is None or conf[i] >= min_conf]
    if len(idx) < 2:
        return None
    d = rays(K, kps[idx]) @ R_cv.T  # world directions
    if (d[:, 2] >= -1e-6).any():
        return None
    s = (Z_RING - cam_t[2]) / d[:, 2]
    P = cam_t + s[:, None] * d  # points on the bottom ring plane
    P2 = P[:, :2]
    # Fit a circle of known radius through the points (Gauss-Newton on the center).
    c = P2.mean(0)
    # front/back pair gives a good start: the center is between them
    if 0 in idx and 2 in idx:
        c = (P2[idx.index(0)] + P2[idx.index(2)]) / 2
    elif 1 in idx and 3 in idx:
        c = (P2[idx.index(1)] + P2[idx.index(3)]) / 2
    else:
        # only near-side points: push the center away from the camera by the radius
        away = c - cam_t[:2]
        c = c + away / (np.linalg.norm(away) + 1e-9) * R_BODY * (0.5 if len(idx) >= 3 else 1.0)
    for _ in range(10):
        r = P2 - c
        dist = np.linalg.norm(r, axis=1) + 1e-9
        res = dist - R_BODY
        J = -r / dist[:, None]
        step, *_ = np.linalg.lstsq(J, -res, rcond=None)
        c = c + step
    return np.array([c[0], c[1], 0.0])


def pose_from_pnp(K, kps, conf=None, min_conf=0.3):
    """Returns the floor center in the camera frame (x right, y down, z forward), or None."""
    kps = np.asarray(kps, np.float64)
    idx = [i for i in range(8) if conf is None or conf[i] >= min_conf]
    if len(idx) < 5:
        return None
    ok, rvec, tvec = cv2.solvePnP(MODEL_PTS[idx], kps[idx], K, None, flags=cv2.SOLVEPNP_SQPNP)
    if not ok:
        return None
    rvec, tvec = cv2.solvePnPRefineLM(MODEL_PTS[idx], kps[idx], K, None, rvec, tvec)
    return tvec.ravel()


def lying_center(K, R_cv, cam_t, kps):
    kps = np.asarray(kps, np.float64)[:2]
    d = rays(K, kps) @ R_cv.T
    if (d[:, 2] >= -1e-6).any():
        return None
    s = (R_BODY - cam_t[2]) / d[:, 2]
    P = cam_t + s[:, None] * d
    c = P.mean(0)
    axis = P[1] - P[0]
    return np.array([c[0], c[1], 0.0]), axis / (np.linalg.norm(axis) + 1e-9)
