import numpy as np, arm
M = arm.mount_T(192.0, -250, 140, 180)
def held_can_pts(q):
    """points on a held can: can centre at (+25,0,0) mm in gripper_frame_link, axis along jaw-normal.
    The can axis is perpendicular to the approach and to the (horizontal) jaw-closing axis x."""
    F = arm.link_frames(q, grip=0.0)["gripper_frame_link"].copy()
    F[:3, 3] *= 1000
    W = M @ F
    c = W[:3, 3] + W[:3, :3] @ np.array([25.0, 0, 0])
    axis = np.cross(W[:3, 0], W[:3, 2])
    axis /= np.linalg.norm(axis)
    if axis[2] < 0:
        axis = -axis
    u = W[:3, 0]
    v = np.cross(axis, u)
    th = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    hs = np.linspace(-61, 61, 13)
    P = [c + h * axis + 33 * (np.cos(t) * u + np.sin(t) * v) for h in hs for t in th]
    for h in (-61, 61):
        for r in (0, 15, 25):
            P += [c + h * axis + r * (np.cos(t) * u + np.sin(t) * v) for t in th]
    return np.array(P), c, axis


