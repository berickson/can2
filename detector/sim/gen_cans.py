"""Isaac Sim synthetic data for the can detector.

Renders soda cans on a randomized floor from a robot-height camera with OAK-D-like
intrinsics and writes, per frame, an RGB JPEG, an instance mask and a JSON record with
exact ground truth: each can's pose, color, brand, standing/lying, keypoints and how
much of it is visible.

Run inside the Isaac Sim 6.0.1 container (see detector/sim/run_gen.sh):

    /isaac-sim/python.sh /work/sim/gen_cans.py --out /data/sim/run1 --frames 2000 --seed 1

Conventions
- World: Z up, meters. Floor is z = 0.
- Can frame: origin at the center of the can's bottom on the floor, +Z along the axis
  toward the lid. Can height 122 mm, body diameter 66 mm.
- Keypoints (8, in this order), defined relative to the camera so they are
  well-defined for a symmetric can. d = horizontal unit vector from the can axis toward
  the camera, s = cross(z, d) (camera's right side).
    standing: 0-3 bottom ring (body bottom edge, r 33 mm, z 9 mm): front(+d), right(+s),
              back(-d), left(-s); 4-7 top ring (lid rim, r 27 mm, z 122 mm), same order.
    lying:    0 = bottom-end center, 1 = lid-end center, 2-7 unused.
- Camera: OpenCV pinhole (x right, y down, z forward), no distortion.
"""

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

os.umask(0)  # files written as the container user stay editable by the host user

parser = argparse.ArgumentParser()
parser.add_argument("--out", required=True)
parser.add_argument("--frames", type=int, default=100)
parser.add_argument("--seed", type=int, default=0)
parser.add_argument("--textures", default="/data/textures")
parser.add_argument("--width", type=int, default=1280)
parser.add_argument("--height", type=int, default=720)
# Original OAK-D color camera (IMX378): Luxonis lists HFOV 69 deg for the 16:9 modes.
parser.add_argument("--hfov", type=float, default=69.0)
parser.add_argument("--eval", action="store_true", help="eval layout: no lying cans, even distance spread")
args, _ = parser.parse_known_args()

from isaacsim import SimulationApp  # noqa: E402

app = SimulationApp({"headless": True, "renderer": "RayTracedLighting", "width": args.width, "height": args.height})

import omni.replicator.core as rep  # noqa: E402
import omni.usd  # noqa: E402
from pxr import Gf, Sdf, UsdGeom, UsdLux, UsdShade, Vt  # noqa: E402

rng = np.random.default_rng(args.seed)
W, H = args.width, args.height
FX = (W / 2) / math.tan(math.radians(args.hfov) / 2)
FY = FX
CX, CY = W / 2, H / 2

CAN_H = 0.122
R_BODY = 0.033
R_LID = 0.027
Z_BOTTOM_RING = 0.009
MAX_CANS = 8
MAX_DIST = 12

out = Path(args.out)
(out / "images").mkdir(parents=True, exist_ok=True)
(out / "masks").mkdir(parents=True, exist_ok=True)
(out / "labels").mkdir(parents=True, exist_ok=True)

tex_root = Path(args.textures)
labels_by_kind = {k: sorted(str(p) for p in (tex_root / "label").glob(f"{k}_*.png")) for k in ("coke", "diet", "red", "green", "blue")}
floor_tex = sorted(str(p) for p in (tex_root / "floor").glob("*.png"))
wall_tex = sorted(str(p) for p in (tex_root / "wall").glob("*.png"))
assert floor_tex and wall_tex and all(labels_by_kind.values()), f"textures missing under {tex_root}"

ctx = omni.usd.get_context()
ctx.new_stage()
stage = ctx.get_stage()
UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.z)
UsdGeom.SetStageMetersPerUnit(stage, 1.0)
root = UsdGeom.Xform.Define(stage, "/World")


# ---------------------------------------------------------------- materials
def make_material(path, color=(0.5, 0.5, 0.5), tex=None, metallic=0.0, rough=0.5, tile=1.0):
    mat = UsdShade.Material.Define(stage, path)
    sh = UsdShade.Shader.Define(stage, path + "/pbr")
    sh.CreateIdAttr("UsdPreviewSurface")
    sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(metallic)
    sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(rough)
    dc = sh.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f)
    dc.Set(Gf.Vec3f(*color))
    st = UsdShade.Shader.Define(stage, path + "/st")
    st.CreateIdAttr("UsdPrimvarReader_float2")
    st.CreateInput("varname", Sdf.ValueTypeNames.Token).Set("st")
    xf = UsdShade.Shader.Define(stage, path + "/xf")
    xf.CreateIdAttr("UsdTransform2d")
    xf.CreateInput("in", Sdf.ValueTypeNames.Float2).ConnectToSource(st.ConnectableAPI(), "result")
    xf.CreateInput("scale", Sdf.ValueTypeNames.Float2).Set(Gf.Vec2f(tile, tile))
    tx = UsdShade.Shader.Define(stage, path + "/tex")
    tx.CreateIdAttr("UsdUVTexture")
    tx.CreateInput("st", Sdf.ValueTypeNames.Float2).ConnectToSource(xf.ConnectableAPI(), "result")
    tx.CreateInput("wrapS", Sdf.ValueTypeNames.Token).Set("repeat")
    tx.CreateInput("wrapT", Sdf.ValueTypeNames.Token).Set("repeat")
    tx.CreateInput("sourceColorSpace", Sdf.ValueTypeNames.Token).Set("sRGB")
    fileattr = tx.CreateInput("file", Sdf.ValueTypeNames.Asset)
    tx.CreateOutput("rgb", Sdf.ValueTypeNames.Float3)
    if tex:
        fileattr.Set(tex)
        dc.ConnectToSource(tx.ConnectableAPI(), "rgb")
    mat.CreateSurfaceOutput().ConnectToSource(sh.ConnectableAPI(), "surface")
    return {"mat": mat, "sh": sh, "tex": tx, "xf": xf, "dc": dc}


def set_tex(m, tex):
    m["tex"].GetInput("file").Set(tex)
    m["dc"].ConnectToSource(m["tex"].ConnectableAPI(), "rgb")


def set_color(m, color):
    m["dc"].DisconnectSource()
    m["dc"].Set(Gf.Vec3f(*[float(c) for c in color]))


def bind(prim, m):
    UsdShade.MaterialBindingAPI.Apply(prim).Bind(m["mat"])


# ---------------------------------------------------------------- geometry
def revolve(path, profile, segs=64, v_range=None):
    """Mesh of revolution about Z. profile: list of (r, z). UV u = angle, v from z."""
    pts, uvs, idx, cnt = [], [], [], []
    n = len(profile)
    zs = [p[1] for p in profile]
    z0, z1 = v_range if v_range else (min(zs), max(zs))
    for j in range(segs + 1):
        a = 2 * math.pi * j / segs
        for r, z in profile:
            pts.append(Gf.Vec3f(r * math.cos(a), r * math.sin(a), z))
            uvs.append(Gf.Vec2f(j / segs, (z - z0) / max(z1 - z0, 1e-6)))
    for j in range(segs):
        for i in range(n - 1):
            a, b = j * n + i, (j + 1) * n + i
            idx += [a, b, b + 1, a + 1]
            cnt.append(4)
    mesh = UsdGeom.Mesh.Define(stage, path)
    mesh.CreatePointsAttr(pts)
    mesh.CreateFaceVertexCountsAttr(cnt)
    mesh.CreateFaceVertexIndicesAttr(idx)
    mesh.CreateSubdivisionSchemeAttr("none")
    pv = UsdGeom.PrimvarsAPI(mesh).CreatePrimvar("st", Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex)
    pv.Set(uvs)
    return mesh


def set_pose(prim, R, t):
    """R: 3x3 world rotation (columns = local axes), t: translation."""
    # USD row-vector convention: row j = local axis j in world, last row = translation.
    # (Assigning m[j][i] on a Gf.Matrix4d edits a temporary copy, so build it whole.)
    rows = [[float(R[0, j]), float(R[1, j]), float(R[2, j]), 0.0] for j in range(3)]
    rows.append([float(t[0]), float(t[1]), float(t[2]), 1.0])
    m = Gf.Matrix4d(rows)
    xf = UsdGeom.Xformable(prim)
    ops = xf.GetOrderedXformOps()
    op = ops[0] if ops else xf.AddTransformOp()
    op.Set(m)


def set_visible(prim, vis):
    UsdGeom.Imageable(prim).GetVisibilityAttr().Set("inherited" if vis else "invisible")


# Can: label band (body) + metal ends (bottom chamfer/dome, shoulder, lid).
body_profile = [(R_BODY, Z_BOTTOM_RING), (R_BODY, 0.104)]
metal_profile = [(0.0, 0.010), (0.022, 0.006), (0.025, 0.0), (0.030, 0.004), (R_BODY, Z_BOTTOM_RING)]
top_profile = [(R_BODY, 0.104), (0.031, 0.110), (0.0285, 0.116), (R_LID, 0.120), (R_LID, CAN_H), (0.0255, CAN_H), (0.025, 0.118), (0.0, 0.118)]

# One material per texture, created once. Swapping texture files on a live material
# every frame crashed RTX with GPU page faults, so frames rebind materials instead.
label_mats = {kind: [make_material(f"/World/Looks/label_{kind}_{i}", tex=t, rough=float(rng.uniform(0.15, 0.6)),
                                   metallic=float(rng.uniform(0.0, 0.4)))
                     for i, t in enumerate(files)] for kind, files in labels_by_kind.items()}
floor_mats = [make_material(f"/World/Looks/floor_{i}", tex=t, rough=float(rng.uniform(0.25, 0.9)), tile=float(rng.uniform(6, 30)))
              for i, t in enumerate(floor_tex)]
wall_mats = [make_material(f"/World/Looks/wall_{i}", tex=t, rough=0.8) for i, t in enumerate(wall_tex)]
metal_mat = make_material("/World/Looks/aluminum", color=(0.75, 0.76, 0.78), metallic=1.0, rough=0.25)

cans = []
for k in range(MAX_CANS):
    p = f"/World/can_{k}"
    x = UsdGeom.Xform.Define(stage, p)
    body = revolve(p + "/body", body_profile)
    bottom = revolve(p + "/bottom", metal_profile, segs=48)
    top = revolve(p + "/top", top_profile, segs=48)
    cans.append({"prim": x.GetPrim(), "path": p, "body": body.GetPrim(), "ends": [bottom.GetPrim(), top.GetPrim()]})

# Floor, walls, tape, paper, distractors.
floor = UsdGeom.Mesh.Define(stage, "/World/floor")
S = 15.0
floor.CreatePointsAttr([(-S, -S, 0), (S, -S, 0), (S, S, 0), (-S, S, 0)])
floor.CreateFaceVertexCountsAttr([4])
floor.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
UsdGeom.PrimvarsAPI(floor).CreatePrimvar("st", Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex).Set([(0, 0), (1, 0), (1, 1), (0, 1)])

walls = []
for k in range(4):
    c = UsdGeom.Cube.Define(stage, f"/World/wall_{k}")
    c.CreateSizeAttr(1.0)
    walls.append(c)

tapes = []
for k in range(4):
    c = UsdGeom.Cube.Define(stage, f"/World/tape_{k}")
    c.CreateSizeAttr(1.0)
    m = make_material(f"/World/Looks/tape_{k}", color=(0.02, 0.02, 0.02), rough=0.4)
    bind(c.GetPrim(), m)
    tapes.append((c, m))
paper = UsdGeom.Cube.Define(stage, "/World/paper")
paper.CreateSizeAttr(1.0)
bind(paper.GetPrim(), make_material("/World/Looks/paper", color=(0.92, 0.92, 0.9), rough=0.9))

distractors = []
for k in range(MAX_DIST):
    kind = ["cube", "sphere", "cyl", "cyl", "cone", "cube"][k % 6]
    p = f"/World/dist_{k}"
    if kind == "cube":
        g = UsdGeom.Cube.Define(stage, p); g.CreateSizeAttr(1.0)
    elif kind == "sphere":
        g = UsdGeom.Sphere.Define(stage, p); g.CreateRadiusAttr(0.5)
    elif kind == "cyl":
        g = UsdGeom.Cylinder.Define(stage, p); g.CreateRadiusAttr(0.5); g.CreateHeightAttr(1.0)
    else:
        g = UsdGeom.Cone.Define(stage, p); g.CreateRadiusAttr(0.5); g.CreateHeightAttr(1.0)
    m = make_material(f"/World/Looks/dist_{k}", color=(0.5, 0.5, 0.5))
    bind(g.GetPrim(), m)
    distractors.append((g, m, kind))

# Lights.
dome = UsdLux.DomeLight.Define(stage, "/World/dome")
sun = UsdLux.DistantLight.Define(stage, "/World/sun")
lamps = []
for k in range(3):
    l = UsdLux.RectLight.Define(stage, f"/World/lamp_{k}")
    l.CreateWidthAttr(0.6); l.CreateHeightAttr(1.2)
    lamps.append(l)

# Camera with OAK-D-like intrinsics.
cam = UsdGeom.Camera.Define(stage, "/World/cam")
HAP = 20.955
cam.CreateHorizontalApertureAttr(HAP)
cam.CreateVerticalApertureAttr(HAP * H / W)
cam.CreateFocalLengthAttr(FX * HAP / W)
cam.CreateClippingRangeAttr(Gf.Vec2f(0.01, 100.0))

rp = rep.create.render_product(str(cam.GetPath()), (W, H))
ann_rgb = rep.AnnotatorRegistry.get_annotator("rgb")
ann_rgb.attach(rp)
ann_seg = rep.AnnotatorRegistry.get_annotator("instance_id_segmentation_fast", init_params={"colorize": False})
ann_seg.attach(rp)
rep.orchestrator.set_capture_on_play(False)

import cv2  # noqa: E402  (bundled with Isaac Sim's python)


# ---------------------------------------------------------------- helpers
def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def camera_pose(height, yaw, pitch, roll):
    """World rotation of the USD camera (local -Z forward, +Y up) and of the OpenCV camera."""
    fwd = np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    right = np.cross(fwd, [0, 0, 1.0]); right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    # roll about forward
    cr, sr = math.cos(roll), math.sin(roll)
    right, up = cr * right + sr * up, -sr * right + cr * up
    R_usd = np.stack([right, up, -fwd], axis=1)
    R_cv = np.stack([right, -up, fwd], axis=1)  # columns: cv x, y, z axes in world
    return R_usd, R_cv


def project(Pw, R_cv, t):
    Pc = (np.asarray(Pw) - t) @ R_cv
    z = Pc[..., 2]
    u = FX * Pc[..., 0] / z + CX
    v = FY * Pc[..., 1] / z + CY
    return np.stack([u, v], -1), z


def can_surface_points(R, t, n=48):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = []
    for r, z in [(0.025, 0.0), (R_BODY, Z_BOTTOM_RING), (R_BODY, 0.104), (R_LID, CAN_H)]:
        rings.append(np.stack([r * np.cos(a), r * np.sin(a), np.full_like(a, z)], 1))
    P = np.concatenate(rings)
    return P @ R.T + t


def random_can_kind():
    r = rng.random()
    if r < 0.6:
        return "painted", ["red", "green", "blue"][rng.integers(3)]
    return ("coke", "red") if r < 0.82 else ("diet", "silver")


# ---------------------------------------------------------------- frame loop
def randomize_scene():
    # Camera on red-crash's pan-tilt: optical center about 0.2-0.35 m up (deck 84 mm
    # plus the pan-tilt), tilted from level to steeply down.
    cam_h = rng.uniform(0.20, 0.36)
    pitch = -math.radians(rng.uniform(5, 65))
    roll = math.radians(rng.normal(0, 1.5))
    yaw = rng.uniform(-math.pi, math.pi)
    cam_t = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), cam_h])
    R_usd, R_cv = camera_pose(cam_h, yaw, pitch, roll)
    set_pose(cam.GetPrim(), R_usd, cam_t)

    fwd = R_cv[:, 2]
    fwd_h = np.array([fwd[0], fwd[1], 0.0]); fwd_h /= np.linalg.norm(fwd_h)
    side_h = np.cross([0, 0, 1.0], fwd_h)

    # Floor, walls and props.
    bind(floor.GetPrim(), floor_mats[rng.integers(len(floor_mats))])
    room = rng.uniform(3.0, 6.0)
    for k, c in enumerate(walls):
        a = k * math.pi / 2 + yaw
        center = cam_t[:2] + room * np.array([math.cos(a), math.sin(a)]) + rng.uniform(-0.5, 0.5, 2)
        Rz = rot_z(a)
        set_pose(c.GetPrim(), Rz @ np.diag([0.1, 2 * room + 2, 3.0]), [center[0], center[1], 1.5])
        bind(c.GetPrim(), wall_mats[rng.integers(len(wall_mats))])
        set_visible(c.GetPrim(), rng.random() < 0.85)

    # Contest-style tape lines (19 mm black, sometimes yellow) and the white paper target.
    for c, m in tapes:
        if rng.random() < 0.5:
            L = rng.uniform(0.5, 3.0)
            center = cam_t[:2] + fwd_h[:2] * rng.uniform(0.3, 3.0) + side_h[:2] * rng.uniform(-1.5, 1.5)
            a = rng.uniform(0, math.pi)
            set_pose(c.GetPrim(), rot_z(a) @ np.diag([L, 0.019, 0.0008]), [center[0], center[1], 0.0004])
            set_color(m, (0.02, 0.02, 0.02) if rng.random() < 0.75 else (0.85, 0.75, 0.05))
            set_visible(c.GetPrim(), True)
        else:
            set_visible(c.GetPrim(), False)
    if rng.random() < 0.3:
        center = cam_t[:2] + fwd_h[:2] * rng.uniform(0.5, 3.0) + side_h[:2] * rng.uniform(-1.5, 1.5)
        set_pose(paper.GetPrim(), rot_z(rng.uniform(0, math.pi)) @ np.diag([0.279, 0.216, 0.0005]), [center[0], center[1], 0.0003])
        set_visible(paper.GetPrim(), True)
    else:
        set_visible(paper.GetPrim(), False)

    # Cans.
    n_cans = int(rng.integers(1, MAX_CANS + 1)) if rng.random() < 0.7 else int(rng.integers(1, 4))
    placed = []
    records = []
    for k, can in enumerate(cans):
        if k >= n_cans:
            set_visible(can["prim"], False)
            continue
        lying = (not args.eval) and rng.random() < 0.25
        xy = None
        want_full = rng.random() < 0.7  # otherwise anywhere, often cut by the frame edge
        for _ in range(200):
            # Pick a pixel (a little past the frame edges, so some cans are cut off) and
            # put the can where that pixel's ray meets the floor.
            u = rng.uniform(-0.08, 1.08) * W
            v = rng.uniform(-0.02, 1.08) * H
            ray = R_cv @ np.array([(u - CX) / FX, (v - CY) / FY, 1.0])
            if ray[2] > -1e-3:
                continue
            cand = (cam_t + (-cam_t[2] / ray[2]) * ray)[:2]
            d = float(np.linalg.norm(cand - cam_t[:2]))
            if d < 0.15 or d > 3.8:
                continue
            if not args.eval and d > 1.2 and rng.random() < 0.35:
                continue  # favor the grasp range a bit
            if want_full:
                # keep the whole can in frame (checked as if standing, plus a margin)
                uv, z = project(can_surface_points(np.eye(3), np.array([cand[0], cand[1], 0.0])), R_cv, cam_t)
                m = 0.06 * W if lying else 2
                if (z <= 0).any() or uv[:, 0].min() < m or uv[:, 1].min() < m or uv[:, 0].max() > W - m or uv[:, 1].max() > H - m:
                    continue
            if all(np.linalg.norm(cand - q) > 0.075 + (0.07 if (lying or ql) else 0) for q, ql in placed):
                xy = cand
                break
        if xy is None:
            set_visible(can["prim"], False)
            continue
        placed.append((xy, lying))
        yaw_c = rng.uniform(-math.pi, math.pi)
        if lying:
            # Axis along the can's local +Z, laid down along heading yaw_c; body touches floor.
            R = rot_z(yaw_c) @ np.array([[0, 0, 1.0], [0, 1, 0], [-1.0, 0, 0]])
            t = np.array([xy[0], xy[1], R_BODY]) - R @ np.array([0, 0, CAN_H / 2])
        else:
            R = rot_z(yaw_c)
            t = np.array([xy[0], xy[1], 0.0])
        scale = rng.uniform(0.98, 1.02)
        set_pose(can["prim"], R * scale, t)
        set_visible(can["prim"], True)
        kind, color = random_can_kind()
        mats = label_mats[color if kind == "painted" else kind]
        m = mats[rng.integers(len(mats))]
        bind(can["body"], m)
        ends = m if (kind == "painted" and rng.random() < 0.7) else metal_mat  # painted all over, lid included
        for e in can["ends"]:
            bind(e, ends)
        records.append({"k": k, "R": R, "t": t, "lying": lying, "kind": kind, "color": color, "scale": scale})

    # Distractor props: anything but a can.
    for g, m, kind in distractors:
        if rng.random() < 0.55:
            s = rng.uniform(0.04, 0.4, 3)
            if kind in ("sphere",):
                s[:] = s[0]
            if kind == "cyl":
                s[1] = s[0]
                # keep cylinders clearly not can-sized: bigger or much thinner/flatter
                if 0.05 < s[0] < 0.09:
                    s[0] = s[1] = rng.choice([0.03, 0.2])
            d = rng.uniform(0.3, 4.0)
            xy = cam_t[:2] + fwd_h[:2] * d + side_h[:2] * rng.uniform(-1.3, 1.3) * d * 0.7
            if any(np.linalg.norm(xy - q) < 0.08 + s[:2].max() / 2 for q, _ in placed):
                set_visible(g.GetPrim(), False)
                continue
            set_pose(g.GetPrim(), rot_z(rng.uniform(0, 6.3)) @ np.diag(s), [xy[0], xy[1], s[2] / 2])
            if rng.random() < 0.15:  # same colors as the cans to teach that color alone is not a can
                col = [(0.7, 0.05, 0.05), (0.05, 0.5, 0.1), (0.05, 0.15, 0.7)][rng.integers(3)]
            else:
                col = rng.uniform(0.02, 0.95, 3)
            set_color(m, col)
            m["sh"].GetInput("roughness").Set(float(rng.uniform(0.1, 0.9)))
            m["sh"].GetInput("metallic").Set(float(rng.choice([0.0, 0.0, 1.0])))
            set_visible(g.GetPrim(), True)
        else:
            set_visible(g.GetPrim(), False)

    # Lighting: indoor fluorescent/LED hallway most of the time, sometimes dim or harsh.
    dome.CreateIntensityAttr(float(rng.uniform(100, 1500)))
    dome.CreateColorAttr(Gf.Vec3f(*[float(x) for x in rng.uniform(0.85, 1.0, 3)]))
    sun_on = rng.random() < 0.3
    sun.CreateIntensityAttr(float(rng.uniform(500, 3000)) if sun_on else 0.0)
    set_pose(sun.GetPrim(), rot_z(rng.uniform(0, 6.3)) @ rot_x(rng.uniform(0.1, 1.0)), [0, 0, 0])
    for l in lamps:
        on = rng.random() < 0.7
        l.CreateIntensityAttr(float(rng.uniform(2000, 15000)) if on else 0.0)
        temp = rng.uniform(0.85, 1.0, 3)
        l.CreateColorAttr(Gf.Vec3f(*[float(x) for x in temp]))
        xy = cam_t[:2] + rng.uniform(-2.5, 2.5, 2)
        set_pose(l.GetPrim(), rot_z(rng.uniform(0, 6.3)), [xy[0], xy[1], rng.uniform(2.3, 3.0)])

    return cam_t, R_cv, records


def label_can(rec, cam_t, R_cv, inst_mask):
    R, t = rec["R"], rec["t"]
    s = rec["scale"]
    up = R[:, 2]
    if rec["lying"]:
        kp3 = np.stack([t, t + up * CAN_H * s])
    else:
        d = cam_t - t
        d[2] = 0
        d /= np.linalg.norm(d)
        side = np.cross([0, 0, 1.0], d)
        kp3 = []
        for r, z in [(R_BODY, Z_BOTTOM_RING), (R_LID, CAN_H)]:
            c = t + up * z * s
            for v in (d, side, -d, -side):
                kp3.append(c + v * r * s)
        kp3 = np.stack(kp3)
    kp2, kz = project(kp3, R_cv, cam_t)

    surf, sz = project(can_surface_points(R * s, t), R_cv, cam_t)
    if (sz <= 0.02).any():
        return None
    hull = cv2.convexHull(surf.astype(np.float32))
    x0, y0 = surf.min(0)
    x1, y1 = surf.max(0)
    if x1 < 0 or y1 < 0 or x0 >= W or y0 >= H:
        return None
    amodal = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(amodal, np.round(hull[:, 0] * 4).astype(np.int32), 1, lineType=cv2.LINE_8, shift=2)
    amodal_area_in = int(amodal.sum())
    amodal_area_full = float(cv2.contourArea(hull))
    vis_area = int(inst_mask.sum())
    in_frame_frac = amodal_area_in / max(amodal_area_full, 1e-6)
    vis_frac = vis_area / max(amodal_area_in, 1)
    cut_by_edge = x0 < -0.5 or y0 < -0.5 or x1 > W - 0.5 or y1 > H - 0.5
    occluded = vis_frac < 0.9
    # keypoint visibility: 2 = in frame and the can's own pixels are there; 1 = in frame
    # but hidden (behind the can itself or something else); 0 = outside the frame.
    # Self-occlusion first: a ring point is hidden if the can's side faces away from
    # the camera there (bottom ring always; lid ring only if the camera is below the lid).
    # A lying can's end center is hidden if that end faces away.
    self_vis = []
    if rec["lying"]:
        for P, n in ((kp3[0], -up), (kp3[1], up)):
            self_vis.append(float(np.dot(cam_t - P, n)) > 0)
    else:
        for i, P in enumerate(kp3):
            ring_c = t + up * (Z_BOTTOM_RING if i < 4 else CAN_H) * s
            n = P - ring_c
            n /= np.linalg.norm(n)
            facing = float(np.dot(cam_t - P, n)) > -1e-4
            above_lid = i >= 4 and cam_t[2] > P[2]
            self_vis.append(facing or above_lid)
    vis = []
    for (u, v), sv in zip(kp2, self_vis):
        if not (0 <= u < W and 0 <= v < H):
            vis.append(0)
            continue
        if not sv:
            vis.append(1)
            continue
        ui, vi = int(u), int(v)
        win = inst_mask[max(vi - 2, 0):vi + 3, max(ui - 2, 0):ui + 3]
        vis.append(2 if win.any() else 1)
    if rec["lying"]:
        vis += [0] * 6
        kp2 = np.concatenate([kp2, np.zeros((6, 2))])
    # floor point of the can: bottom center (standing) or axis midpoint dropped to the floor (lying)
    floor_pt = t.copy() if not rec["lying"] else (t + up * CAN_H * s / 2) * np.array([1, 1, 0])
    floor_cam = (floor_pt - cam_t) @ R_cv
    return {
        "pose": "lying" if rec["lying"] else "standing",
        "color": rec["color"],
        "brand": {"coke": "coke", "diet": "diet_coke"}.get(rec["kind"], "none"),
        "kind": rec["kind"],
        "partial": bool(cut_by_edge or occluded),
        "cut_by_edge": bool(cut_by_edge),
        "occluded": bool(occluded),
        "visible_fraction": round(float(vis_frac), 4),
        "in_frame_fraction": round(float(in_frame_frac), 4),
        "visible_pixels": vis_area,
        "bbox_amodal": [float(x0), float(y0), float(x1), float(y1)],
        "keypoints": [[round(float(u), 2), round(float(v), 2), int(f)] for (u, v), f in zip(kp2, vis)],
        "floor_world": [float(x) for x in floor_pt],
        "floor_cam": [float(x) for x in floor_cam],
        "dist_cam": float(np.linalg.norm(floor_cam)),
        "can_R_world": R.tolist(),
        "can_t_world": [float(x) for x in t],
        "scale": float(s),
        "inst_id": rec["k"] + 1,
    }


# Warm up the renderer and material loading.
randomize_scene()
for _ in range(3):
    rep.orchestrator.step(rt_subframes=8)

for f in range(args.frames):
    cam_t, R_cv, records = randomize_scene()  # always draw, so the rng sequence is the same on resume
    if (out / "labels" / f"{args.seed:03d}_{f:06d}.json").exists():
        continue
    rep.orchestrator.step(rt_subframes=6)
    rgb = ann_rgb.get_data()[..., :3]
    seg = ann_seg.get_data()
    ids = seg["data"].astype(np.uint32)
    id2path = seg["info"]["idToLabels"]
    can_mask = np.zeros((H, W), np.uint8)
    for sid, path in id2path.items():
        path = path if isinstance(path, str) else str(path)
        for rec in records:
            if path.startswith(cans[rec["k"]]["path"] + "/"):
                can_mask[ids == int(sid)] = rec["k"] + 1
    objs = []
    for rec in records:
        lab = label_can(rec, cam_t, R_cv, can_mask == rec["k"] + 1)
        if lab is not None and lab["visible_pixels"] > 0:
            objs.append(lab)
    name = f"{args.seed:03d}_{f:06d}"
    cv2.imwrite(str(out / "images" / f"{name}.jpg"), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(str(out / "masks" / f"{name}.png"), can_mask)
    with open(out / "labels" / f"{name}.json", "w") as fh:
        json.dump({
            "image": f"images/{name}.jpg",
            "width": W, "height": H,
            "K": [[FX, 0, CX], [0, FY, CY], [0, 0, 1]],
            "cam_t_world": cam_t.tolist(),
            "cam_R_world_cv": R_cv.tolist(),
            "cans": objs,
        }, fh)
    if f % 50 == 0:
        print(f"[gen_cans] frame {f}/{args.frames} cans={len(objs)}", flush=True)

app.close()
