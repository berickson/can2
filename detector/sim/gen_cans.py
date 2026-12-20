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
- Keypoints (9, in this order), defined relative to the camera so they are
  well-defined for a symmetric can. d = horizontal unit vector from the can axis toward
  the camera, s = cross(z, d) (camera's right side). With the camera (nearly) straight above
  the can, d blends toward the image-down direction (KP_D_EPS), so it stays defined overhead.
    standing: 0-3 bottom ring (body bottom edge, r 33 mm, z 9 mm): front(+d), right(+s),
              back(-d), left(-s); 4-7 top ring (lid rim, r 27 mm, z 122 mm), same order;
              8 = lid centre: the centre of the rim circle at z 122 mm (a virtual point in the
              rim plane, independent of how deep the lid panel sits).
    lying:    0 = bottom-end center, 1 = lid-end center, 2-8 unused.
  v2 renders (before 2026-12-20) have 8 keypoints; build_yolo.py adds point 8 from their poses.
- Camera: OpenCV pinhole (x right, y down, z forward), no distortion.
- Camera geometry (--geom): "pantilt" (v3 default) puts the lens where red-crash's pan-tilt holds it
  (lens 68 mm above and 16 mm ahead of the tilt axis, which is 111.2 mm above the head base; the head
  base 85-300 mm above the floor, half of the frames at 200-300 mm for the tower mount), pitched 5-90 deg down with ~28% of frames at 60-90 deg. "close" is
  the overhead/close eval layout (45-90 deg, most at 70-90). "v2" is the old one (0.20-0.36 m, 5-65 deg).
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
# Original OAK-D color camera (IMX378) at 1280x720: the unit's EEPROM calibration gives fx 987.6 px
# (HFOV 65.9 deg); v1 used the 69 deg datasheet figure. Focal length is jittered per frame.
parser.add_argument("--hfov", type=float, default=65.9)
parser.add_argument("--hfov-jitter", type=float, default=0.03, help="relative focal-length jitter per frame")
parser.add_argument("--eval", action="store_true", help="eval layout: even distance spread")
parser.add_argument("--no-lying", action="store_true", help="no lying cans (v1 eval layout)")
parser.add_argument("--env", default=None, help="NVIDIA environment USD (path under the Isaac assets root, or URL)")
parser.add_argument("--geom", default="pantilt", choices=["pantilt", "close", "v2"], help="camera height/pitch model (see top)")
parser.add_argument("--tb-every", type=int, default=0, help="debug: dump the Python stack every N seconds")
args, _ = parser.parse_known_args()
if args.tb_every:
    import faulthandler
    faulthandler.dump_traceback_later(args.tb_every, repeat=True, file=sys.stderr)

from isaacsim import SimulationApp  # noqa: E402

app = SimulationApp({"headless": True, "renderer": "RayTracedLighting", "width": args.width, "height": args.height})

import omni.replicator.core as rep  # noqa: E402
import omni.usd  # noqa: E402
from pxr import Gf, Sdf, Usd, UsdGeom, UsdLux, UsdPhysics, UsdShade, Vt  # noqa: E402

rng = np.random.default_rng(args.seed)
W, H = args.width, args.height
FX0 = (W / 2) / math.tan(math.radians(args.hfov) / 2)
FX = FY = FX0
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
LABEL_KINDS = ("coke", "diet", "red", "green", "blue", "busyred", "busygreen", "busyblue", "busysilver")
labels_by_kind = {k: sorted(str(p) for p in (tex_root / "label").glob(f"{k}_*.png")) for k in LABEL_KINDS}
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
def make_material(path, color=(0.5, 0.5, 0.5), tex=None, metallic=0.0, rough=0.5, tile=1.0, clearcoat=0.0, emissive=None):
    mat = UsdShade.Material.Define(stage, path)
    sh = UsdShade.Shader.Define(stage, path + "/pbr")
    sh.CreateIdAttr("UsdPreviewSurface")
    sh.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(metallic)
    sh.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(rough)
    if clearcoat:
        sh.CreateInput("clearcoat", Sdf.ValueTypeNames.Float).Set(clearcoat)
        sh.CreateInput("clearcoatRoughness", Sdf.ValueTypeNames.Float).Set(0.03)
    if emissive is not None:
        sh.CreateInput("emissiveColor", Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*emissive))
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
# The print runs up through the neck taper to just under the lid seam; only the seam and lid are bare.
body_profile = [(R_BODY, Z_BOTTOM_RING), (R_BODY, 0.104), (0.031, 0.110), (0.0285, 0.116)]
metal_profile = [(0.0, 0.010), (0.022, 0.006), (0.025, 0.0), (0.030, 0.004), (R_BODY, Z_BOTTOM_RING)]
# Lid (v3): a double seam with real thickness (rolled bead from r ~24.5 to 27.2 mm, top at CAN_H), the
# countersink wall down to a groove, and the centre panel ~6 mm below the seam top with embossed rings.
# The seam and the panel are separate meshes so the rolled seam can be brighter than the panel.
Z_LID_PANEL = CAN_H - 0.006
seam_profile = [(0.0285, 0.116), (0.0272, 0.1172), (0.0273, 0.1195), (0.0272, 0.1210), (0.02695, 0.12175),
                (0.0265, CAN_H), (0.0258, CAN_H), (0.02525, 0.12175), (0.02485, 0.1210), (0.0246, 0.1195),
                (0.0243, 0.1175), (0.0240, 0.1160)]


def panel_profile(rings):
    """Countersink groove, then the flat centre panel with embossed rings: rings = [(r, width, height)]."""
    zp = Z_LID_PANEL
    prof = [(0.0240, 0.1160), (0.0236, zp - 0.0008), (0.0230, zp - 0.0009), (0.0225, zp - 0.0004), (0.0220, zp)]
    for r, w, h in sorted(rings, reverse=True):
        prof += [(r + w, zp), (r + w * 0.5, zp + h), (r - w * 0.5, zp + h), (r - w, zp)]
    prof += [(0.0, zp + 0.0003)]  # very slight dome
    return prof


LID_RING_SETS = [[], [(0.0185, 0.0012, 0.00045)], [(0.0185, 0.0012, 0.00045), (0.0105, 0.0009, 0.0003)],
                 [(0.0165, 0.0010, 0.0004)], [(0.0195, 0.0009, -0.0004), (0.0120, 0.0010, 0.0003)]]


def extrude_ring(path, outer, inner, z0, z1):
    """Flat part from a 2D outline with one hole, both sampled at the same angles around a point
    inside the hole (outer must be star-shaped from it). Top, bottom and both side walls."""
    n = len(outer)
    pts = [Gf.Vec3f(float(x), float(y), z1) for x, y in outer] + [Gf.Vec3f(float(x), float(y), z1) for x, y in inner] + \
          [Gf.Vec3f(float(x), float(y), z0) for x, y in outer] + [Gf.Vec3f(float(x), float(y), z0) for x, y in inner]
    idx, cnt = [], []
    for i in range(n):
        j = (i + 1) % n
        ot, it_, ob, ib = 0, n, 2 * n, 3 * n
        idx += [ot + i, ot + j, it_ + j, it_ + i]          # top
        idx += [ob + i, ib + i, ib + j, ob + j]            # bottom
        idx += [ob + i, ob + j, ot + j, ot + i]            # outer wall
        idx += [ib + i, it_ + i, it_ + j, ib + j]          # hole wall
        cnt += [4, 4, 4, 4]
    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(pts); m.CreateFaceVertexCountsAttr(cnt); m.CreateFaceVertexIndicesAttr(idx)
    m.CreateSubdivisionSchemeAttr("none"); m.CreateDoubleSidedAttr(True)
    return m


def disc(path, outline, z):
    """Flat filled polygon (fan from its centroid)."""
    c = np.mean(outline, 0)
    pts = [Gf.Vec3f(float(c[0]), float(c[1]), z)] + [Gf.Vec3f(float(x), float(y), z) for x, y in outline]
    n = len(outline)
    idx = sum(([0, i + 1, (i + 1) % n + 1] for i in range(n)), [])
    m = UsdGeom.Mesh.Define(stage, path)
    m.CreatePointsAttr(pts); m.CreateFaceVertexCountsAttr([3] * n); m.CreateFaceVertexIndicesAttr(idx)
    m.CreateSubdivisionSchemeAttr("none"); m.CreateDoubleSidedAttr(True)
    return m


def tab_outline(n=64):
    """Pull tab seen from above, lid frame (rivet at the lid center): rounded body from the nose
    (x -6 mm, over the opening) to the finger end (x +14 mm), 13 mm wide, finger hole near the end."""
    hc = np.array([0.0085, 0.0])                       # finger hole center
    x0, x1, hw, rc = -0.006, 0.014, 0.0065, 0.005      # outline extents, corner radius
    outer, inner = [], []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        d = np.array([math.cos(a), math.sin(a)])
        # march along the ray from the hole center to the rounded-rectangle edge
        lo, hi = 0.0, 0.03
        for _ in range(30):
            mid = (lo + hi) / 2
            q = hc + d * mid
            qx = min(max(q[0], x0 + rc), x1 - rc); qy = min(max(q[1], -hw + rc), hw - rc)
            inside = (q[0] - qx) ** 2 + (q[1] - qy) ** 2 <= rc * rc and x0 <= q[0] <= x1 and abs(q[1]) <= hw
            lo, hi = (mid, hi) if inside else (lo, mid)
        outer.append(hc + d * lo)
        inner.append(hc + d * np.array([0.0045, 0.0028]))
    return np.array(outer), np.array(inner)


def opening_outline(n=40):
    """Teardrop drinking opening between the rivet and the rim, narrow end toward the center."""
    pts = []
    for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
        x = -0.0137 + 0.0075 * math.cos(a)
        w = 0.0062 * (0.55 + 0.45 * (-0.0062 - x) / 0.015)  # wider toward the rim (more negative x)
        pts.append((x, w * math.sin(a)))
    return np.array(pts)


TAB_OUTER, TAB_INNER = tab_outline()
TAB_Z0, TAB_Z1 = Z_LID_PANEL + 0.0003, Z_LID_PANEL + 0.0013  # 1 mm thick (sheet plus its rolled edges)
OPENING = opening_outline()

# One material per texture, created once. Swapping texture files on a live material
# every frame crashed RTX with GPU page faults, so frames rebind materials instead.
# Can print is metallic ink on aluminum: glossy, often quite metallic.
label_mats = {kind: [make_material(f"/World/Looks/label_{kind}_{i}", tex=t, rough=float(rng.uniform(0.08, 0.5)),
                                   metallic=float(rng.uniform(0.0, 0.85)))
                     for i, t in enumerate(files)] for kind, files in labels_by_kind.items()}
# Each floor texture as a matte and a polished (clear-coated, reflective) version.
floor_mats_matte = [make_material(f"/World/Looks/floor_m{i}", tex=t, rough=float(rng.uniform(0.35, 0.9)), tile=float(rng.uniform(6, 30)))
                    for i, t in enumerate(floor_tex)]
floor_mats_gloss = [make_material(f"/World/Looks/floor_g{i}", tex=t, rough=float(rng.uniform(0.03, 0.2)), tile=float(rng.uniform(6, 30)),
                                  clearcoat=1.0) for i, t in enumerate(floor_tex)]
wall_mats = [make_material(f"/World/Looks/wall_{i}", tex=t, rough=0.8) for i, t in enumerate(wall_tex)]
metal_mats = [make_material(f"/World/Looks/aluminum_{i}", color=tuple(float(x) for x in rng.uniform(0.6, 0.85) * rng.uniform(0.97, 1.03, 3)),
                            metallic=1.0, rough=float(rng.uniform(0.05, 0.35))) for i in range(8)]
# the rolled seam is burnished: brighter and smoother than the panel
seam_mats = [make_material(f"/World/Looks/seam_{i}", color=tuple(float(x) for x in rng.uniform(0.78, 0.95) * rng.uniform(0.98, 1.02, 3)),
                           metallic=1.0, rough=float(rng.uniform(0.03, 0.15))) for i in range(4)]
dark_mat = make_material("/World/Looks/opening", color=(0.01, 0.01, 0.01), rough=0.9)

cans = []
for k in range(MAX_CANS):
    p = f"/World/can_{k}"
    x = UsdGeom.Xform.Define(stage, p)
    body = revolve(p + "/body", body_profile)
    bottom = revolve(p + "/bottom", metal_profile, segs=48)
    seam = revolve(p + "/seam", seam_profile, segs=64)
    # one panel variant per embossed-ring pattern; one is shown per frame
    panels_k = [revolve(p + f"/panel{j}", panel_profile(rs), segs=64).GetPrim() for j, rs in enumerate(LID_RING_SETS)]
    # pull tab and (on opened cans) the dark drinking opening, on the recessed lid panel. tabx turns the
    # whole group about the lid axis; tabl lifts the tab's finger end about the rivet.
    tabx = UsdGeom.Xform.Define(stage, p + "/tabx")
    tabl = UsdGeom.Xform.Define(stage, p + "/tabx/tabl")
    extrude_ring(p + "/tabx/tabl/tab", TAB_OUTER, TAB_INNER, TAB_Z0, TAB_Z1)
    # rivet: a domed bump through the tab, with a little collar on the panel
    rivet = revolve(p + "/tabx/rivet", [(0.0, TAB_Z1 + 0.0007), (0.0012, TAB_Z1 + 0.0006), (0.0020, TAB_Z1 + 0.0002),
                                        (0.0024, TAB_Z1 - 0.0002), (0.0026, Z_LID_PANEL + 0.0002), (0.0032, Z_LID_PANEL)], segs=24)
    hole = disc(p + "/tabx/hole", OPENING, Z_LID_PANEL + 0.0005)  # above the embossed ring beads
    bind(hole.GetPrim(), dark_mat)
    cans.append({"prim": x.GetPrim(), "path": p, "body": body.GetPrim(), "ends": [bottom.GetPrim()] + panels_k,
                 "panels": panels_k, "seam": seam.GetPrim(), "tab": tabx.GetPrim(), "tabl": tabl.GetPrim(), "hole": hole.GetPrim()})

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

# Can look-alikes (negatives, never labeled): jars with lids, bottles, cups, plain tubes.
LOOKALIKES = {
    "jar": ([(0.0, 0.0), (0.030, 0.0), (0.032, 0.005), (0.032, 0.085), (0.028, 0.090)],
            [(0.0295, 0.086), (0.030, 0.086), (0.030, 0.106), (0.0, 0.106)]),
    "bottle": ([(0.0, 0.0), (0.032, 0.0), (0.033, 0.005), (0.033, 0.14), (0.020, 0.18), (0.012, 0.20), (0.012, 0.215)],
               [(0.013, 0.212), (0.0135, 0.212), (0.0135, 0.228), (0.0, 0.228)]),
    "cup": ([(0.0, 0.0), (0.027, 0.0), (0.040, 0.11), (0.038, 0.11), (0.025, 0.004), (0.0, 0.004)], None),
    "tube": ([(0.0, 0.0), (0.031, 0.0), (0.031, 0.125), (0.0, 0.125)], None),
}
lookalikes = []
for k in range(6):
    kind = list(LOOKALIKES)[k % 4]
    p = f"/World/look_{k}"
    x = UsdGeom.Xform.Define(stage, p)
    bprof, cprof = LOOKALIKES[kind]
    b = revolve(p + "/body", bprof, segs=48)
    mb = make_material(f"/World/Looks/look_b{k}", color=(0.5, 0.5, 0.5))
    bind(b.GetPrim(), mb)
    mc = None
    if cprof:
        c = revolve(p + "/cap", cprof, segs=48)
        mc = make_material(f"/World/Looks/look_c{k}", color=(0.9, 0.9, 0.9))
        bind(c.GetPrim(), mc)
    lookalikes.append({"prim": x.GetPrim(), "kind": kind, "mb": mb, "mc": mc})

# Bright openings (doors / windows at a hallway end) and ceiling fixtures: emissive panels, so they
# show up in the image and, on polished floors, as glare in the floor's reflection.
panels = []
for k in range(8):
    g = UsdGeom.Mesh.Define(stage, f"/World/panel_{k}")
    g.CreatePointsAttr([(-0.5, -0.5, 0), (0.5, -0.5, 0), (0.5, 0.5, 0), (-0.5, 0.5, 0)])
    g.CreateFaceVertexCountsAttr([4]); g.CreateFaceVertexIndicesAttr([0, 1, 2, 3])
    g.CreateDoubleSidedAttr(True)
    m = make_material(f"/World/Looks/panel_{k}", color=(0, 0, 0), emissive=(1, 1, 1))
    bind(g.GetPrim(), m)
    panels.append((g, m))

# Lights.
dome = UsdLux.DomeLight.Define(stage, "/World/dome")
sun = UsdLux.DistantLight.Define(stage, "/World/sun")
lamps = []
for k in range(5):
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

# ---------------------------------------------------------------- NVIDIA environment (optional)
ENV = None
env_lights = []
FLOOR_TOL = 0.012


def floor_free(xy, r):
    return True


def env_free_xy(clearance):
    raise RuntimeError("no environment")


if args.env:
    import carb  # noqa: E402
    import omni.timeline  # noqa: E402
    from omni.physx import get_physx_scene_query_interface  # noqa: E402

    url = args.env
    if "://" not in url and not url.startswith("/data"):
        try:
            from isaacsim.storage.native import get_assets_root_path
            root_url = get_assets_root_path()
        except Exception:
            root_url = None
        root_url = root_url or "https://omniverse-content-production.s3-us-west-2.amazonaws.com/Assets/Isaac/6.0"
        url = root_url.rstrip("/") + "/" + url.lstrip("/")
    print("[gen_cans] env", url, flush=True)
    # the asset's root may carry its own transform ops, so scale/shift it through a parent Xform
    env_root = UsdGeom.Xform.Define(stage, "/World/envroot").GetPrim()
    env_prim = stage.DefinePrim("/World/envroot/env", "Xform")
    env_prim.GetReferences().AddReference(url)
    for _ in range(30):
        app.update()
    bb = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default", "render"]).ComputeWorldBound(env_prim).ComputeAlignedRange()
    size = bb.GetSize()
    env_xf = UsdGeom.Xformable(env_root)
    # units and up axis come from the asset's own layer metadata (a reference does not convert them)
    lay = Sdf.Layer.FindOrOpen(url)
    mpu = float(lay.pseudoRoot.GetInfo("metersPerUnit")) if lay and lay.pseudoRoot.HasInfo("metersPerUnit") else 1.0
    up = str(lay.pseudoRoot.GetInfo("upAxis")) if lay and lay.pseudoRoot.HasInfo("upAxis") else "Z"
    sc = mpu
    print(f"[gen_cans] env metersPerUnit {mpu} upAxis {up}", flush=True)
    # op order: world shift (meters, outermost), then up-axis rotation, then unit scale
    env_tr_op = env_xf.AddTranslateOp(UsdGeom.XformOp.PrecisionDouble, "shift")
    env_tr_op.Set(Gf.Vec3d(0, 0, 0))
    if up == "Y":
        env_xf.AddRotateXOp(UsdGeom.XformOp.PrecisionFloat, "yup").Set(90.0)
    env_scale_op = env_xf.AddScaleOp(); env_scale_op.Set(Gf.Vec3f(sc, sc, sc))
    for _ in range(5):
        app.update()
    bb = UsdGeom.BBoxCache(Usd.TimeCode.Default(), ["default", "render"]).ComputeWorldBound(env_root).ComputeAlignedRange()
    bmin = np.array(bb.GetMin())
    bmax = np.array(bb.GetMax())
    print(f"[gen_cans] env bbox {bmin.round(2)} {bmax.round(2)} scale {sc}", flush=True)
    for prim in Usd.PrimRange(env_prim):
        if prim.IsA(UsdGeom.Mesh) or prim.IsA(UsdGeom.Gprim):
            UsdPhysics.CollisionAPI.Apply(prim)
            if prim.IsA(UsdGeom.Mesh):
                UsdPhysics.MeshCollisionAPI.Apply(prim).CreateApproximationAttr("none")
        if prim.HasAPI(UsdLux.LightAPI) or prim.IsA(UsdLux.BoundableLightBase) or prim.IsA(UsdLux.NonboundableLightBase):
            la = UsdLux.LightAPI(prim)
            v = la.GetIntensityAttr().Get()
            if v:
                sky = prim.IsA(UsdLux.DomeLight) or prim.IsA(UsdLux.DistantLight)
                env_lights.append((la, float(v), sky))
    UsdPhysics.Scene.Define(stage, "/World/physics")
    timeline = omni.timeline.get_timeline_interface()
    timeline.play()
    for _ in range(10):
        app.update()
    sq = get_physx_scene_query_interface()

    def cast(o, d, dist):
        h = sq.raycast_closest(carb.Float3(*[float(x) for x in o]), carb.Float3(*[float(x) for x in d]), float(dist))
        return (float(h["distance"]), np.array(h["position"])) if h["hit"] else (None, None)

    # floor height: the most common height hit by downward rays from 1 m
    zs = []
    for _ in range(3000):
        xy = rng.uniform(bmin[:2], bmax[:2])
        dd, pos = cast([xy[0], xy[1], 1.0], [0, 0, -1], 3.0)
        if dd is not None and abs(pos[2]) < 0.6:
            zs.append(round(pos[2], 2))
    assert zs, "no floor found under the environment"
    vals, cnts = np.unique(zs, return_counts=True)
    zf = float(vals[cnts.argmax()])
    print(f"[gen_cans] floor z {zf} ({cnts.max()} of {len(zs)} hits); {len(env_lights)} env lights", flush=True)
    if abs(zf) > 1e-3:
        timeline.stop()
        env_tr_op.Set(Gf.Vec3d(0, 0, -zf))  # outermost op, so in meters
        for _ in range(5):
            app.update()
        timeline.play()
        for _ in range(10):
            app.update()

    def floor_free(xy, r):
        """Bare floor at xy for a footprint of radius r: nothing on top (from 1.2 m) and floor around it."""
        dd, pos = cast([xy[0], xy[1], 1.2], [0, 0, -1], 2.0)
        if dd is None or abs(pos[2]) > FLOOR_TOL:
            return False
        for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
            p = np.array([xy[0] + r * math.cos(a), xy[1] + r * math.sin(a), 0.25])
            dd, pos = cast(p, [0, 0, -1], 1.0)
            if dd is None or abs(pos[2]) > FLOOR_TOL:
                return False
        return True

    def env_free_xy(clearance):
        for _ in range(20000):
            xy = rng.uniform(bmin[:2], bmax[:2])
            if not floor_free(xy, 0.15):
                continue
            if cast([xy[0], xy[1], 0.3], [0, 0, 1], 6.0)[0] is None:
                continue  # indoors only: there must be a ceiling overhead
            if all(cast([xy[0], xy[1], 0.3], [math.cos(a), math.sin(a), 0], clearance)[0] is None
                   for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)):
                return xy
        raise RuntimeError("no free floor found for the camera")

    ENV = url
    for prim in [floor.GetPrim()] + [w.GetPrim() for w in walls]:
        set_visible(prim, False)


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
    right = np.array([math.sin(yaw), -math.cos(yaw), 0.0])  # = cross(fwd, z) normalized, also defined straight down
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


TILT_AXIS_Z = 0.1072 + 0.004  # above the head base (head/red_crash_head_rig.urdf: 71 + 40.2 mm)
LENS_UP, LENS_FWD = 0.068, 0.016  # lens offset from the tilt axis, in the tilting frame


def sample_geometry():
    """(lens height above the floor, pitch down in degrees) for --geom."""
    if args.geom == "v2":
        return rng.uniform(0.20, 0.36), rng.uniform(5, 65)
    if args.geom == "close":
        p = rng.uniform(70, 90) if rng.random() < 0.65 else rng.uniform(45, 70)
    else:
        u = rng.random()
        p = rng.uniform(5, 60) if u < 0.72 else (rng.uniform(60, 80) if u < 0.86 else rng.uniform(80, 90))
    # head base: half the frames on top of the goBILDA tower (0.20-0.30 m), the rest on the deck (91 mm +
    # dock plate) or the 95 mm bench box (0.085-0.13 m), plus some in between
    u = rng.random()
    base = rng.uniform(0.20, 0.30) if u < 0.5 else (rng.uniform(0.085, 0.13) if u < 0.85 else rng.uniform(0.13, 0.20))
    t = math.radians(p)
    return base + TILT_AXIS_Z + LENS_UP * math.cos(t) - LENS_FWD * math.sin(t), p


def random_can_kind():
    """(texture kind, color class). Painted contest cans, busy commercial print, coke/diet look-alikes."""
    # Contest plan: natural (unpainted) commercial cans; painted cans are the fallback, so kept as a minority.
    r = rng.random()
    if r < 0.15:
        c = ["red", "green", "blue"][rng.integers(3)]
        return c, c
    if r < 0.65:
        c = ["red", "green", "blue", "silver"][rng.integers(4)]
        return "busy" + c, c
    return ("coke", "red") if r < 0.83 else ("diet", "silver")


def kelvin_rgb(k):
    """Approximate blackbody color (0-1 RGB) for 1000-12000 K."""
    t = k / 100.0
    r = 255.0 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255.0 if t >= 66 else (0.0 if t <= 19 else 138.5 * math.log(t - 10) - 305.0)
    return np.clip(np.array([r, g, b]) / 255.0, 0, 1)


def light_temp():
    """Indoor light color temperature: warm LED/incandescent to cool fluorescent/daylight LED."""
    return float(rng.choice([rng.uniform(2700, 3500), rng.uniform(3500, 4500), rng.uniform(4500, 6500)]))


# ---------------------------------------------------------------- frame loop
def randomize_scene():
    global FX, FY
    FX = FY = FX0 * (1 + rng.uniform(-args.hfov_jitter, args.hfov_jitter))
    cam.GetFocalLengthAttr().Set(FX * HAP / W)
    cam_h, pitch_down = sample_geometry()
    pitch = -math.radians(pitch_down)
    roll = math.radians(rng.normal(0, 1.5))
    hallway = ENV is None and rng.random() < 0.5
    hall_dir = rng.uniform(-math.pi, math.pi)
    if hallway and rng.random() < 0.6:
        # look along the hallway (often toward the bright end), with some spread
        yaw = hall_dir + rng.choice([0.0, math.pi]) + rng.normal(0, 0.35)
    else:
        yaw = rng.uniform(-math.pi, math.pi)
    if ENV is not None:
        xy = env_free_xy(clearance=0.3)
        cam_t = np.array([xy[0], xy[1], cam_h])
    else:
        cam_t = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), cam_h])
    R_usd, R_cv = camera_pose(cam_h, yaw, pitch, roll)
    set_pose(cam.GetPrim(), R_usd, cam_t)

    fwd = R_cv[:, 2]
    fwd_h = np.array([fwd[0], fwd[1], 0.0]); fwd_h /= np.linalg.norm(fwd_h)
    side_h = np.cross([0, 0, 1.0], fwd_h)

    # Floor, walls and props (procedural scenes only; an NVIDIA environment brings its own).
    for g, m in panels:
        set_visible(g.GetPrim(), False)
    if ENV is None:
        pool = floor_mats_gloss if rng.random() < 0.45 else floor_mats_matte
        bind(floor.GetPrim(), pool[rng.integers(len(pool))])
        if hallway:
            # corridor 1.2-2.8 m wide along hall_dir, end walls 3-12 m away, often a bright door/window at an end
            width = rng.uniform(1.2, 2.8)
            hd = np.array([math.cos(hall_dir), math.sin(hall_dir)])
            hn = np.array([-hd[1], hd[0]])
            off = rng.uniform(-0.4, 0.4) * width  # camera not always centered
            ends = (rng.uniform(3, 12), rng.uniform(3, 12))
            specs = [(hall_dir, cam_t[:2] + hn * (width / 2 + off), 40.0), (hall_dir, cam_t[:2] - hn * (width / 2 - off), 40.0),
                     (hall_dir + math.pi / 2, cam_t[:2] + hd * ends[0], width + 0.4),
                     (hall_dir + math.pi / 2, cam_t[:2] - hd * ends[1], width + 0.4)]
            wm = wall_mats[rng.integers(len(wall_mats))]
            for c, (a, center, L) in zip(walls, specs):
                set_pose(c.GetPrim(), rot_z(a) @ np.diag([L, 0.1, 3.0]), [center[0], center[1], 1.5])
                bind(c.GetPrim(), wm)
                set_visible(c.GetPrim(), True)
            # door / window at the end walls: daylight 5000-7500 K, very bright relative to the room
            pi_ = 0
            for e, sign in ((0, 1), (1, -1)):
                if rng.random() < 0.6:
                    g, m = panels[pi_]; pi_ += 1
                    dw, dh = rng.uniform(0.8, min(width, 2.0)), rng.uniform(1.9, 2.6)
                    cpos = cam_t[:2] + sign * hd * (ends[e] - 0.06) + hn * (off + rng.uniform(-0.3, 0.3) * (width - dw))
                    R = rot_z(hall_dir + math.pi / 2) @ np.array([[1.0, 0, 0], [0, 0, 1], [0, 1, 0]])
                    set_pose(g.GetPrim(), R @ np.diag([dw, dh, 1.0]), [cpos[0], cpos[1], dh / 2])
                    m["sh"].GetInput("emissiveColor").Set(Gf.Vec3f(*(kelvin_rgb(rng.uniform(5000, 7500)) * rng.uniform(3, 30)).tolist()))
                    set_visible(g.GetPrim(), True)
            # ceiling fixtures in a row down the corridor (tubes / LED troffers)
            if rng.random() < 0.8:
                temp = kelvin_rgb(light_temp()) * rng.uniform(2, 15)
                spacing = rng.uniform(1.5, 3.5)
                z = rng.uniform(2.4, 3.0)
                start = rng.uniform(0, spacing)
                for g, m in panels[pi_:]:
                    d = -ends[1] + start
                    if d > ends[0]:
                        break
                    cpos = cam_t[:2] + hd * d + hn * off
                    set_pose(g.GetPrim(), rot_z(hall_dir) @ np.diag([rng.choice([1.2, 0.6]), rng.choice([0.15, 0.6]), 1.0]), [cpos[0], cpos[1], z])
                    m["sh"].GetInput("emissiveColor").Set(Gf.Vec3f(*temp.tolist()))
                    set_visible(g.GetPrim(), True)
                    start += spacing
        else:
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
            if not floor_free(center, 0.05):
                set_visible(c.GetPrim(), False)
                continue
            a = rng.uniform(0, math.pi)
            set_pose(c.GetPrim(), rot_z(a) @ np.diag([L, 0.019, 0.0008]), [center[0], center[1], 0.0004])
            set_color(m, (0.02, 0.02, 0.02) if rng.random() < 0.75 else (0.85, 0.75, 0.05))
            set_visible(c.GetPrim(), True)
        else:
            set_visible(c.GetPrim(), False)
    center = cam_t[:2] + fwd_h[:2] * rng.uniform(0.5, 3.0) + side_h[:2] * rng.uniform(-1.5, 1.5)
    if rng.random() < 0.3 and floor_free(center, 0.15):
        set_pose(paper.GetPrim(), rot_z(rng.uniform(0, math.pi)) @ np.diag([0.279, 0.216, 0.0005]), [center[0], center[1], 0.0003])
        set_visible(paper.GetPrim(), True)
    else:
        set_visible(paper.GetPrim(), False)

    # Cans.
    n_cans = int(rng.integers(1, MAX_CANS + 1)) if rng.random() < 0.7 else int(rng.integers(1, 4))
    if pitch_down > 60 and rng.random() < 0.6:  # overhead views are mostly of one or a few cans
        n_cans = int(rng.integers(1, 4))
    placed = []
    records = []
    for k, can in enumerate(cans):
        if k >= n_cans:
            set_visible(can["prim"], False)
            continue
        lying = (not args.no_lying) and rng.random() < 0.25
        xy = None
        want_full = rng.random() < 0.7  # otherwise anywhere, often cut by the frame edge
        for attempt in range(200):
            # Pick a pixel (a little past the frame edges, so some cans are cut off) and put the can where
            # that pixel's ray meets a plane at a random height on the can (the floor in v2), so up close
            # and overhead the pixel lands on the lid as often as on the base.
            u = rng.uniform(-0.08, 1.08) * W
            v = rng.uniform(-0.02, 1.08) * H
            ray = R_cv @ np.array([(u - CX) / FX, (v - CY) / FY, 1.0])
            if ray[2] > -1e-3:
                continue
            zh = 0.0 if args.geom == "v2" else rng.uniform(0, 2 * R_BODY if lying else CAN_H)
            cand = (cam_t + ((zh - cam_t[2]) / ray[2]) * ray)[:2]
            d = float(np.linalg.norm(cand - cam_t[:2]))
            if d > 3.8 or (args.geom == "v2" and d < 0.15):
                continue
            if not args.eval and d > 1.2 and rng.random() < 0.35:
                continue  # favor the grasp range a bit
            # the whole can must be in front of the camera (a can partly behind the image plane can't be labeled)
            uv, z = project(can_surface_points(np.eye(3), np.array([cand[0], cand[1], 0.0])), R_cv, cam_t)
            if (z <= 0.03).any():
                continue
            if want_full and attempt < 120:  # up close a whole can may not fit: then take a partial one
                # keep the whole can in frame (checked as if standing, plus a margin)
                m = 0.06 * W if lying else 2
                if uv[:, 0].min() < m or uv[:, 1].min() < m or uv[:, 0].max() > W - m or uv[:, 1].max() > H - m:
                    continue
            if not floor_free(cand, 0.075 if lying else 0.04):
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
        mats = label_mats[kind]
        m = mats[rng.integers(len(mats))]
        bind(can["body"], m)
        metal = metal_mats[rng.integers(len(metal_mats))]
        painted = kind in ("red", "green", "blue")
        ends = m if (painted and rng.random() < 0.1) else metal  # lids and bottoms are almost always bare aluminum
        for e in can["ends"]:
            bind(e, ends)
        bind(can["seam"], ends if ends is m else seam_mats[rng.integers(len(seam_mats))])
        pi_sel = rng.integers(len(can["panels"]))
        for j, pp in enumerate(can["panels"]):
            set_visible(pp, j == pi_sel)
        # pull tab (always) and the drinking hole (opened cans, ~50%), at a random spot around the lid;
        # the tab's finger end is lifted 0-10 deg about the rivet
        ta = rng.uniform(0, 2 * math.pi)
        set_pose(can["tab"], rot_z(ta), np.zeros(3))
        lift = math.radians(rng.uniform(0, 10) if rng.random() < 0.7 else rng.uniform(0, 2))
        Rl = np.array([[math.cos(lift), 0, -math.sin(lift)], [0, 1, 0], [math.sin(lift), 0, math.cos(lift)]])  # +x end rises
        pivot = np.array([0.0, 0.0, TAB_Z0])
        set_pose(can["tabl"], Rl, pivot - Rl @ pivot)
        tm = metal_mats[rng.integers(len(metal_mats))]
        bind(stage.GetPrimAtPath(can["path"] + "/tabx/tabl/tab"), tm)
        bind(stage.GetPrimAtPath(can["path"] + "/tabx/rivet"), tm)
        opened = rng.random() < 0.5
        set_visible(can["hole"], opened)
        kind = {"red": "painted", "green": "painted", "blue": "painted"}.get(kind, kind)
        records.append({"k": k, "R": R, "t": t, "lying": lying, "kind": kind, "color": color, "scale": scale})

    # Distractor props: anything but a can.
    for g, m, kind in distractors:
        if rng.random() < (0.55 if ENV is None else 0.2):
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
            if any(np.linalg.norm(xy - q) < 0.08 + s[:2].max() / 2 for q, _ in placed) or not floor_free(xy, s[:2].max() / 2):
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

    # Look-alike negatives near the cans: same size class, different shape details.
    for la in lookalikes:
        if rng.random() > 0.45:
            set_visible(la["prim"], False)
            continue
        ok = False
        for _ in range(40):
            d = rng.uniform(0.25, 3.0)
            xy = cam_t[:2] + fwd_h[:2] * d + side_h[:2] * rng.uniform(-1, 1) * d * 0.6
            if floor_free(xy, 0.06) and all(np.linalg.norm(xy - q) > 0.13 for q, _ in placed):
                ok = True
                break
        if not ok:
            set_visible(la["prim"], False)
            continue
        placed.append((xy, True))
        sc = rng.uniform(0.75, 1.35)
        if rng.random() < 0.2:  # on its side
            R = rot_z(rng.uniform(0, 6.3)) @ np.array([[0, 0, 1.0], [0, 1, 0], [-1.0, 0, 0]])
            t = np.array([xy[0], xy[1], 0.033 * sc])
        else:
            R, t = rot_z(rng.uniform(0, 6.3)), np.array([xy[0], xy[1], 0.0])
        set_pose(la["prim"], R * sc, t)
        set_color(la["mb"], rng.uniform(0.02, 0.95, 3) if rng.random() < 0.6 else
                  [(0.7, 0.05, 0.05), (0.05, 0.5, 0.1), (0.05, 0.15, 0.7), (0.75, 0.75, 0.75)][rng.integers(4)])
        la["mb"]["sh"].GetInput("roughness").Set(float(rng.uniform(0.05, 0.8)))
        la["mb"]["sh"].GetInput("metallic").Set(float(rng.choice([0.0, 0.0, 0.8])))
        if la["mc"]:
            set_color(la["mc"], (0.92, 0.92, 0.9) if rng.random() < 0.5 else rng.uniform(0.02, 0.95, 3))
        set_visible(la["prim"], True)

    if ENV is not None:
        for l, base, sky in env_lights:
            # the scene's sky lights the outdoors; indoors it only leaks through windows
            l.GetIntensityAttr().Set(float(base * (rng.uniform(0.02, 0.3) if sky else rng.uniform(0.4, 2.0))))
            if not sky:
                l.CreateEnableColorTemperatureAttr(True)
                l.CreateColorTemperatureAttr(light_temp())

    # Lighting: indoor fluorescent/LED hallway most of the time, sometimes dim or harsh.
    dome.CreateIntensityAttr(float(rng.uniform(100, 1500) if ENV is None else rng.uniform(0, 400)))
    dome.CreateColorAttr(Gf.Vec3f(*[float(x) for x in rng.uniform(0.85, 1.0, 3)]))
    sun_on = rng.random() < (0.3 if ENV is None else 0.1)
    sun.CreateIntensityAttr(float(rng.uniform(500, 3000)) if sun_on else 0.0)
    set_pose(sun.GetPrim(), rot_z(rng.uniform(0, 6.3)) @ rot_x(rng.uniform(0.1, 1.0)), [0, 0, 0])
    for l in lamps:
        on = rng.random() < (0.7 if ENV is None else 0.8)
        l.CreateIntensityAttr(float(rng.uniform(1000, 15000)) if on else 0.0)
        l.CreateColorAttr(Gf.Vec3f(1.0, 1.0, 1.0))
        l.CreateEnableColorTemperatureAttr(True)
        l.CreateColorTemperatureAttr(light_temp())
        xy = cam_t[:2] + rng.uniform(-2.5, 2.5, 2)
        z = rng.uniform(2.3, 3.0)
        if ENV is not None:  # just under the ceiling above that spot
            dd, pos = cast([xy[0], xy[1], 0.3], [0, 0, 1], 6.0)
            z = pos[2] - 0.05 if dd is not None else 2.5
        set_pose(l.GetPrim(), rot_z(rng.uniform(0, 6.3)), [xy[0], xy[1], z])

    return cam_t, R_cv, records


N_KPT = 9
KP_D_EPS = 0.015  # m: below this horizontal camera offset the "front" direction turns toward image-down


def front_dir(cam_t, t, R_cv):
    """Horizontal unit vector from the can axis toward the camera. Straight overhead that direction is
    undefined, so a small image-down term (the floor direction that appears downward in the image, which
    for a can ahead of a pitched camera is also toward the camera) keeps it continuous and well defined."""
    d = np.asarray(cam_t, float) - t
    d[2] = 0
    g = np.array([R_cv[0, 1], R_cv[1, 1], 0.0])
    gn = np.linalg.norm(g)
    if gn > 1e-6:
        d = d + KP_D_EPS * g / gn
    return d / max(np.linalg.norm(d), 1e-9)


def label_can(rec, cam_t, R_cv, inst_mask):
    R, t = rec["R"], rec["t"]
    s = rec["scale"]
    up = R[:, 2]
    if rec["lying"]:
        kp3 = np.stack([t, t + up * CAN_H * s])
    else:
        d = front_dir(cam_t, t, R_cv)
        side = np.cross([0, 0, 1.0], d)
        kp3 = []
        for r, z in [(R_BODY, Z_BOTTOM_RING), (R_LID, CAN_H)]:
            c = t + up * z * s
            for v in (d, side, -d, -side):
                kp3.append(c + v * r * s)
        kp3.append(t + up * CAN_H * s)  # 8: lid centre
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
            if i == 8:  # lid centre: seen whenever the camera is above the lid plane
                self_vis.append(float(np.dot(cam_t - P, up)) > 0)
                continue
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
        vis += [0] * (N_KPT - 2)
        kp2 = np.concatenate([kp2, np.zeros((N_KPT - 2, 2))])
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
    for attempt in range(5):
        rep.orchestrator.step(rt_subframes=6)
        rgb = ann_rgb.get_data()[..., :3]
        if rgb.std() > 8 and 18 < rgb.mean() < 225 and (rgb.max(-1) > 250).mean() < 0.35:
            break
        cam_t, R_cv, records = randomize_scene()  # blank view (inside geometry, black or blown out): redraw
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
