"""Scan arm mounts over the left front wheel for side grasps of cans in front of the beams."""
import itertools
import json
import sys

import numpy as np

import arm

CAN_Z = 61.0  # TCP at can mid-height


def grasp(mount, cx, cy, tilts=range(0, 41, 10)):
    """Best (largest min clearance) side grasp for a can at (cx, cy); returns dict or None."""
    Minv = np.linalg.inv(mount)
    p = (Minv[:3, :3] @ np.array([cx, cy, CAN_Z]) + Minv[:3, 3]) / 1000.0
    radial = np.array([p[0] - 0.0388353, p[1], 0.0])
    radial /= np.linalg.norm(radial)
    obst = arm.FRAME + [arm.can(cx, cy)]
    best = None
    for t in tilts:
        tr = np.radians(t)
        a = np.cos(tr) * radial + np.array([0, 0, -np.sin(tr)])
        q = arm.KIN.ik(p, a)
        if q is None:
            continue
        pts = arm.arm_points(mount, q, grip=1.0)
        # pre-grasp: 60 mm back along the approach
        qp = arm.KIN.ik(p - 0.06 * a, a, q)
        if qp is None:
            continue
        ptsp = arm.arm_points(mount, qp, grip=1.0)
        pts.pop("base_link"); ptsp.pop("base_link")
        c = arm.clearances(pts, obst)
        cp = arm.clearances(ptsp, obst)
        worst = min(min(v[0] for v in c.values()), min(v[0] for v in cp.values()))
        wname = min(list(c.items()) + list(cp.items()), key=lambda kv: kv[1][0])
        margin = np.min(np.minimum(q - arm.KIN.lower, arm.KIN.upper - q))
        r = dict(tilt=t, q=np.degrees(q).round(1).tolist(), clear=round(float(worst), 1),
                 limiter=f"{wname[1][1]}~{wname[0]}", limit_margin_deg=round(float(np.degrees(margin)), 1))
        if best is None or r["clear"] > best["clear"]:
            best = r
    return best


def scan_mount(mount, xs, ys, min_clear=5.0):
    ok = []
    for cx, cy in itertools.product(xs, ys):
        g = grasp(mount, cx, cy)
        if g and g["clear"] >= min_clear:
            ok.append((cx, cy, g))
    return ok


XS = np.arange(-150, 121, 20)
YS = np.arange(-400, -581, -20)


def job(m):
    yaw, bx, by, bz = m
    M = arm.mount_T(bx, by, bz, yaw)
    ok = scan_mount(M, XS, YS)
    pa = arm.pan_axis_world(M)
    return dict(yaw=yaw, base=[bx, by, bz], pan=pa.round(1).tolist(), n=len(ok),
                pts=[(int(a), int(b), g["clear"], g["tilt"], g["limiter"]) for a, b, g in ok])


def mount_for(yaw, by, bz, xmax=223.0):
    """place base so its footprint's outer edge is at xmax"""
    P = arm.LINKPTS["base_link"] * 1000
    M = arm.mount_T(0, 0, 0, yaw)
    W = P @ M[:3, :3].T
    return (xmax - W[:, 0].max(), by, bz), (xmax - W[:, 0].max() + W[:, 0].min())


if __name__ == "__main__":
    from multiprocessing import Pool
    mounts = []
    for yaw in (-45, -60, -90, -120, 180):
        for by in (-250, -280, -310):
            (bx, _, _), xin = mount_for(yaw, by, 130)
            mounts.append((yaw, round(bx, 1), by, 130))
            print(yaw, by, "base x", round(bx, 1), "inner edge", round(xin, 1))
    with Pool(8) as pool:
        results = pool.map(job, mounts)
    for r in results:
        print(r["yaw"], r["base"], "pan", r["pan"], "n", r["n"])
        for p in r["pts"]:
            print("   ", p)
    json.dump(results, open(sys.argv[1] if len(sys.argv) > 1 else "scan1.json", "w"))
