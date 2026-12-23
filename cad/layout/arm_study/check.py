"""Detailed checks for one mount: reach map, nominal grasp, lift, carry, bin drop, stow, camera view."""
import json
import sys

import numpy as np

import arm
import scan

YAW, BY, BZ = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
(BX, _, _), XIN = scan.mount_for(YAW, BY, BZ)
M = arm.mount_T(BX, BY, BZ, YAW)
PAN = arm.pan_axis_world(M)
out = dict(yaw=YAW, base=[round(BX, 1), BY, BZ], pan=PAN.round(1).tolist(), base_inner_x=round(XIN, 1))
bp = arm.LINKPTS["base_link"] * 1000 @ M[:3, :3].T + M[:3, 3]
out["base_bbox"] = [bp.min(0).round(1).tolist(), bp.max(0).round(1).tolist()]
print(json.dumps(out))


def moving(pts):
    pts = dict(pts)
    pts.pop("base_link", None)
    return pts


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


def report(name, q, extra_obst=(), with_can=False, grip=1.0):
    pts = moving(arm.arm_points(M, q, grip))
    if with_can:
        pts["held_can"], c, ax = held_can_pts(q)
    c_ = arm.clearances(pts, arm.FRAME + list(extra_obst))
    worst = sorted(((round(float(v[0]), 1), k, v[1]) for k, v in c_.items()))[:4]
    allp = np.vstack(list(pts.values()))
    r = dict(pose=name, q=np.degrees(q).round(1).tolist(), tightest=worst,
             bbox=[allp.min(0).round(0).tolist(), allp.max(0).round(0).tolist()])
    if with_can:
        r["can_centre"] = c.round(0).tolist()
        r["can_axis_tilt_deg"] = round(float(np.degrees(np.arccos(ax[2]))), 1)
    print(json.dumps(r))
    return r


# 1. reach map, 10 mm grid
xs = np.arange(-160, 141, 10)
ys = np.arange(-390, -601, -10)
grid = {}
for cy in ys:
    for cx in xs:
        g = scan.grasp(M, cx, cy)
        if g and g["clear"] >= 5:
            grid[(int(cx), int(cy))] = g
print("reach map (clearance mm, '.' = no):")
print("      " + "".join(f"{x:>4}" for x in xs[::2]))
for cy in ys:
    print(f"{cy:>6}" + "".join(f"{grid[(int(x), int(cy))]['clear']:>4.0f}" if (int(x), int(cy)) in grid else "   ." for x in xs[::2]))
json.dump({f"{k[0]},{k[1]}": v for k, v in grid.items()}, open(f"reach_{int(YAW)}_{int(BY)}_{int(BZ)}.json", "w"))


# largest square window (side s) fully reachable with clear >= 10
def window_ok(cx, cy, h):
    return all((int(x), int(y)) in grid and grid[(int(x), int(y))]["clear"] >= 10
               for x in range(cx - h, cx + h + 1, 10) for y in range(cy - h, cy + h + 1, 10))


best = None
for (cx, cy) in grid:
    for h in (60, 50, 40, 30, 20):
        if window_ok(cx, cy, h):
            if best is None or h > best[2] or (h == best[2] and abs(cx) + abs(cy + 450) < abs(best[0]) + abs(best[1] + 450)):
                best = (cx, cy, h)
            break
print("best window centre", best)
NX, NY = best[0], best[1]

# 2. nominal grasp
g = scan.grasp(M, NX, NY)
q_grasp = np.radians(g["q"])
report("grasp_nominal", q_grasp, [arm.can(NX, NY)])

# 3. lift the held can 100 mm straight up keeping orientation
Fg = arm.link_frames(q_grasp)["gripper_frame_link"]
Minv = np.linalg.inv(M)
p = Fg[:3, 3].copy()
a = Fg[:3, 2].copy()
q_lift = arm.KIN.ik(p + Minv[:3, :3] @ np.array([0, 0, 0.10]), a, q_grasp)
if q_lift is not None:
    report("lift_100", q_lift, with_can=True, grip=0.0)


# 4. carry: search over joints for a pose holding the can upright-ish, inside the footprint, clear of all
def carry_score(q):
    pts = moving(arm.arm_points(M, q, 0.0))
    pts["held_can"], c, ax = held_can_pts(q)
    cl = arm.clearances(pts, arm.FRAME)
    worst = min(v[0] for v in cl.values())
    allp = np.vstack(list(pts.values()))
    width_excess = max(0, allp[:, 0].max() - 225)
    front_excess = max(0, -348 - allp[:, 1].min())
    return worst, width_excess, front_excess, c, ax


best_c = None
rng = np.random.default_rng(0)
for pan in np.radians(np.arange(-110, 111, 10)):
    for sl in np.radians(np.arange(-100, 101, 20)):
        for el in np.radians(np.arange(-90, 97, 15)):
            for wf in np.radians(np.arange(-90, 91, 15)):
                q = np.array([pan, sl, el, wf, q_grasp[4]])
                F = arm.link_frames(q)["gripper_frame_link"]
                # quick filter: can roughly upright -> approach axis roughly horizontal
                if abs(F[2, 2]) > 0.5:
                    continue
                w, we, fe, c, ax = carry_score(q)
                if w < 10 or we > 0:
                    continue
                s = (fe, -w)
                if best_c is None or s < best_c[0]:
                    best_c = (s, q)
if best_c:
    r = report("carry", best_c[1], with_can=True, grip=0.0)
else:
    print("no carry pose found")

# 5. bin drop: can bottom >= 320 (bin 300 tall), over a point in front
best_b = None
for bx in range(-100, 141, 20):
    for by in range(-420, -561, -20):
        for zc in (400, 420, 440):
            pos = Minv[:3, :3] @ np.array([bx, by, zc]) + Minv[:3, 3]
            for tilt in (0, 20, 40):
                rad = np.array([pos[0] / 1000 - 0.0388, pos[1] / 1000, 0])
                rad /= np.linalg.norm(rad)
                tr = np.radians(tilt)
                av = np.cos(tr) * rad + np.array([0, 0, -np.sin(tr)])
                q = arm.KIN.ik(pos / 1000, av)
                if q is None:
                    continue
                pts = moving(arm.arm_points(M, q, 0.0))
                cp, c, ax = held_can_pts(q)
                if c[2] - 61 < 320:
                    continue
                pts["held_can"] = cp
                w = min(v[0] for v in arm.clearances(pts, arm.FRAME).values())
                if w < 10:
                    continue
                key = (-(-by), )
                if best_b is None or by > best_b[0][1]:
                    best_b = ((bx, by, zc, tilt), by, q)
if best_b:
    print("bin drop nearest the robot:", best_b[0])
    report("bin_drop", best_b[2], with_can=True, grip=0.0)

# 6. stow without a can: minimise front overhang, inside width, low, clear by >= 8
best_s = None
for pan in np.radians(np.arange(-110, 111, 10)):
    for sl in np.radians(np.arange(-100, 101, 20)):
        for el in np.radians(np.arange(-90, 91, 20)):
            for wf in np.radians(np.arange(-90, 91, 30)):
                q = np.array([pan, sl, el, wf, q_grasp[4]])
                pts = moving(arm.arm_points(M, q, 0.0))
                allp = np.vstack(list(pts.values()))
                if allp[:, 0].max() > 225:
                    continue
                w = min(v[0] for v in arm.clearances(pts, arm.FRAME).values())
                if w < 8:
                    continue
                s = (max(0, -348 - allp[:, 1].min()), allp[:, 2].max())
                if best_s is None or s < best_s[0]:
                    best_s = (s, q)
if best_s:
    report("stow", best_s[1], grip=0.0)
