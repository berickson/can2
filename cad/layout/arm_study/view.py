import numpy as np, arm, scan
M = arm.mount_T(192.0, -250, 140, 180)
lens = np.array([0, -225, 415.0])   # head tilted ~-45 deg toward the can
def occl(q, cx, cy):
    pts = arm.arm_points(M, q, 1.0); pts.pop("base_link")
    A = np.vstack(list(pts.values()))
    th = np.linspace(0, 2*np.pi, 36, endpoint=False)
    C = [np.array([cx+33*np.cos(t), cy+33*np.sin(t), z]) for t in th for z in (10, 40, 61, 90, 120)]
    C += [np.array([cx+r*np.cos(t), cy+r*np.sin(t), 122]) for t in th for r in (0, 15, 30)]
    vis = 0; blocked = 0
    for c in C:
        n = np.array([c[0]-cx, c[1]-cy, 0]) if c[2] < 122 else np.array([0,0,1.0])
        if (lens - c) @ n <= 0: continue   # back face
        vis += 1
        d = c - lens; L = np.linalg.norm(d); d /= L
        t = (A - lens) @ d
        m = (t > 0) & (t < L - 5)
        perp = np.linalg.norm((A[m] - lens) - np.outer(t[m], d), axis=1)
        if perp.size and perp.min() < 3: blocked += 1
    return vis, blocked
for cx, cy in [(0,-520),(-60,-520),(60,-520),(0,-460),(0,-580)]:
    g = scan.grasp(M, cx, cy); q = np.radians(g["q"])
    Minv=np.linalg.inv(M); Fg=arm.link_frames(q)["gripper_frame_link"]
    qp = arm.KIN.ik(Fg[:3,3]-0.06*Fg[:3,2], Fg[:3,2], q)
    tilt = np.degrees(np.arctan2(415-61, np.hypot(cx, cy+225)))
    print((cx,cy), "tilt down", round(tilt), "grasp: visible/blocked", occl(q,cx,cy), " pre-grasp:", occl(qp,cx,cy), "approach tilt", g["tilt"], "clear", g["clear"])
