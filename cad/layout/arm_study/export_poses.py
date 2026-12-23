import numpy as np, trimesh, os, xml.etree.ElementTree as ET, arm, scan
M = arm.mount_T(192.0, -250, 140, 180)
root = ET.fromstring(arm.XML)
vis = {}
for l in root.findall("link"):
    for v in l.findall("visual"):
        m = v.find("geometry/mesh"); fn = arm.MESHDIR + os.path.basename(m.get("filename"))
        sc = float(m.get("scale", "1 1 1").split()[0]); o = v.find("origin")
        vis.setdefault(l.get("name"), []).append((fn, sc, arm.T([float(x) for x in o.get("xyz").split()], [float(x) for x in o.get("rpy").split()])))
cache = {}
def posed(q, grip):
    F = arm.link_frames(q, grip); parts = []
    for l, lst in vis.items():
        Fl = F[l].copy(); Fl[:3, 3] *= 1000
        for fn, sc, V in lst:
            if fn not in cache: cache[fn] = trimesh.load(fn)
            mm = cache[fn].copy(); mm.apply_scale(sc * 1000)
            Vm = V.copy(); Vm[:3, 3] *= 1000
            mm.apply_transform(M @ Fl @ Vm); parts.append(mm)
    return trimesh.util.concatenate(parts)
g = scan.grasp(M, 0, -520)
poses = {"d_grasp_0_-520": (np.radians(g["q"]), 1.0),
         "d_stow": (np.radians([100, -70, 83, 30, -87.2]), 0.0),
         "d_bin_drop": (np.radians([-53.0, -30.0, 5.0, 25.0, -87.0]), 0.0)}

for n, (q, gr) in poses.items():
    m = posed(q, gr); print(n, len(m.faces), m.bounds.round(0).tolist())
    m.export(f"../work/{n}.stl")
    lite = m.simplify_quadric_decimation(face_count=60000) if len(m.faces) > 60000 else m
    lite.export(f"../work/{n}_lite.stl"); print("  lite", len(lite.faces))
