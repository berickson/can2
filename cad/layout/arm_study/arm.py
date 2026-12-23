"""SO-101 + can side gripper on red-crash: FK of every link, mesh point clouds, clearances.

World frame = layout frame (mm): floor z=0, forward -Y, +X = robot left.
"""
import os
import xml.etree.ElementTree as ET

import numpy as np
import trimesh

from so_arm_kinematics import ArmKinematics, _rpy

HERE = os.path.dirname(os.path.abspath(__file__))
URDF = os.path.join(HERE, "side.urdf")  # xacro of so_arm.xacro + can_side_gripper.xacro
MESHDIR = "/home/brian/projects/so-arm/so_arm_description/meshes/"
XML = open(URDF).read()
KIN = ArmKinematics(XML, base="world", tip="gripper_frame_link")


def T(xyz=(0, 0, 0), rpy=(0, 0, 0)):
    M = np.eye(4)
    M[:3, :3] = _rpy(*rpy)
    M[:3, 3] = xyz
    return M


def rotz(a):
    return T(rpy=(0, 0, a))


root = ET.fromstring(XML)
JOINTS = {}
for j in root.findall("joint"):
    o = j.find("origin")
    xyz = [float(v) for v in o.get("xyz", "0 0 0").split()] if o is not None else [0, 0, 0]
    rpy = [float(v) for v in o.get("rpy", "0 0 0").split()] if o is not None else [0, 0, 0]
    ax = j.find("axis")
    JOINTS[j.find("child").get("link")] = dict(
        name=j.get("name"), parent=j.find("parent").get("link"), F=T(xyz, rpy), type=j.get("type"),
        axis=np.array([float(v) for v in ax.get("xyz").split()]) if ax is not None else None)

# visual point clouds per link (metres, link frame)
_cache = {}
LINKPTS = {}
for l in root.findall("link"):
    pts = []
    for v in l.findall("visual"):
        m = v.find("geometry/mesh")
        fn = MESHDIR + os.path.basename(m.get("filename"))
        sc = float(m.get("scale", "1 1 1").split()[0])
        if fn not in _cache:
            mesh = trimesh.load(fn)
            p, _ = trimesh.sample.sample_surface_even(mesh, 1200, seed=1)
            _cache[fn] = np.vstack([p, mesh.vertices[:: max(1, len(mesh.vertices) // 600)]])
        o = v.find("origin")
        xyz = [float(x) for x in o.get("xyz").split()]
        rpy = [float(x) for x in o.get("rpy").split()]
        M = T(xyz, rpy)
        P = _cache[fn] * sc
        pts.append(P @ M[:3, :3].T + M[:3, 3])
    if pts:
        LINKPTS[l.get("name")] = np.vstack(pts)

ARM = ["shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex", "wrist_roll", "gripper"]


def link_frames(q, grip=1.0):
    qq = dict(zip(ARM, list(q) + [grip]))
    out = {"world": np.eye(4)}

    def get(link):
        if link in out:
            return out[link]
        j = JOINTS[link]
        M = get(j["parent"]) @ j["F"]
        if j["type"] == "revolute":
            a = j["axis"]
            K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
            t = qq[j["name"]]
            R = np.eye(4)
            R[:3, :3] = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
            M = M @ R
        out[link] = M
        return M

    for l in JOINTS:
        get(l)
    return out


GRIPPER_LINKS = {"gripper_link", "moving_window_link"}


def arm_points(mount, q, grip=1.0):
    """mount: 4x4 world(mm)<-base(m-scaled). Returns {link: Nx3 world mm}."""
    F = link_frames(q, grip)
    res = {}
    for l, P in LINKPTS.items():
        Fl = F[l].copy()
        Fl[:3, 3] *= 1000.0
        M = mount @ Fl
        res[l] = (P * 1000.0) @ M[:3, :3].T + M[:3, 3]
    return res


def mount_T(x, y, z, yaw_deg):
    """base_link origin at world (x,y,z) mm, base +X turned to world heading yaw (deg from +X)."""
    M = rotz(np.radians(yaw_deg))
    M[:3, 3] = [x, y, z]
    return M


# ---------------- obstacles -----------------
class Box:
    def __init__(self, name, lo, hi):
        self.name, self.lo, self.hi = name, np.array(lo, float), np.array(hi, float)

    def dist(self, P):
        d = np.maximum(self.lo - P, P - self.hi)
        out = np.linalg.norm(np.maximum(d, 0), axis=1)
        inside = np.max(d, axis=1)
        return np.where(inside < 0, inside, out)


class CylX:  # axis along x
    def __init__(self, name, c, r, x0, x1):
        self.name, self.c, self.r, self.x0, self.x1 = name, np.array(c, float), r, x0, x1

    def dist(self, P):
        rad = np.hypot(P[:, 1] - self.c[1], P[:, 2] - self.c[2]) - self.r
        ax = np.maximum(self.x0 - P[:, 0], P[:, 0] - self.x1)
        out = np.hypot(np.maximum(rad, 0), np.maximum(ax, 0))
        return np.where((rad < 0) & (ax < 0), np.maximum(rad, ax), out)


class CylZ:
    def __init__(self, name, cx, cy, r, z0, z1):
        self.name, self.cx, self.cy, self.r, self.z0, self.z1 = name, cx, cy, r, z0, z1

    def dist(self, P):
        rad = np.hypot(P[:, 0] - self.cx, P[:, 1] - self.cy) - self.r
        ax = np.maximum(self.z0 - P[:, 2], P[:, 2] - self.z1)
        out = np.hypot(np.maximum(rad, 0), np.maximum(ax, 0))
        return np.where((rad < 0) & (ax < 0), np.maximum(rad, ax), out)


class Floor:
    name = "floor"

    def dist(self, P):
        return P[:, 2]


FRAME = [
    Box("rail_L", (132, -336, 38), (180, 96, 86)),
    Box("rail_R", (-180, -336, 38), (-132, 96, 86)),
    Box("xmember_front", (-132, -216, 38), (132, -168, 86)),
    Box("tower", (-24, -216, 91), (24, -168, 235)),
    Box("deck", (-180, -216, 86), (180, 24, 91)),
    Box("pillow_L", (131, -304, 46), (203, -272, 78)),
    CylX("wheel_FL", (0, -288, 62), 60, 193, 225),
    CylX("wheel_FR", (0, -288, 62), 60, -225, -193),
    Box("cam_dock", (-27, -226, 235), (27, -151.5, 250)),
    # pan-tilt head swept envelope (pan +-155, tilt -92..+46): conservative cylinder
    CylZ("head_sweep", 0, -192, 75, 250, 445),
    Floor(),
]


def can(cx, cy):
    return CylZ("can", cx, cy, 33, 0, 122)


def clearances(pts, obstacles, skip=()):
    """min distance per obstacle over all links (skip: set of (link, obstacle name))."""
    res = {}
    for ob in obstacles:
        best = (1e9, None)
        for l, P in pts.items():
            if (l, ob.name) in skip or (l == "*" and False):
                continue
            if ob.name == "can" and l in GRIPPER_LINKS:
                continue
            d = ob.dist(P).min()
            if d < best[0]:
                best = (d, l)
        res[ob.name] = best
    return res


def ik_world(mount, pos_mm, approach_world, seed=None):
    Minv = np.linalg.inv(mount)
    p = (Minv[:3, :3] @ np.asarray(pos_mm) + Minv[:3, 3]) / 1000.0
    a = Minv[:3, :3] @ np.asarray(approach_world, float)
    return KIN.ik(p, a, seed)


def pan_axis_world(mount):
    return (mount @ np.array([38.8353, 0, 0, 1]))[:3]
