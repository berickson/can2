"""Edge pass: round every remaining sharp edge of the printed bodies.

concave (joins) -> fillet 2 / 1 / 0.5, except inside fit-critical pockets
convex          -> fillet 0.8 / 0.5 / 0.3
convex on bed   -> chamfer 0.5 / 0.3
Commits each working group in the headless copy and writes the same steps
to edgepass.json for the live design.
"""
import json, sys
import numpy as np
import solidcraft as sc

D = "/private/tmp/claude-501/-Users-brianerickson-projects-can2/289630fb-330c-4bb4-b0b0-793e8ddd3425/scratchpad"
COMP = {"Base": "BaseAsm", "BearingCap": "BaseAsm", "PanHead": "PanHeadAsm", "PanHub": "PanHeadAsm",
        "RaceClamp": "PanHeadAsm", "TiltStrap": "PanHeadAsm", "Yoke": "YokeAsm"}
BED = {"Base": (2, -4.0), "BearingCap": (2, 52.0), "PanHead": (2, 67.0), "PanHub": (2, 67.0),
       "RaceClamp": (2, 59.0), "TiltStrap": (1, -16.5), "Yoke": (0, -22.0)}
ALL = "ALL"
EXCL_CONVEX = {"BearingCap": [((-21.3, -21.3, 58.8), (21.3, 21.3, 67))],
               # crush ribs inside the strap pocket stay square
               "TiltStrap": [((-12.95, -17, 87), (12.95, 17, 118.1))]}
EXCL = {  # boxes (min, max) where concave edges keep their shape
    "Base": [((-36.3, -13.3, -0.1), (11.3, 13.3, 53))],
    # bore ledge, and the whole stop tooth (fillets would move the stop and reach the race clamp)
    "BearingCap": [((-21.3, -21.3, 58.8), (21.3, 21.3, 67)), ((-13.6, -19.8, 51.9), (-4.7, -10.9, 59))],
    "PanHub": ALL,
    # bore, and the stop lug
    "RaceClamp": [((-11.2, -11.2, 56), (11.2, 11.2, 60)), ((3.5, 8.5, 52.4), (13.2, 18.6, 59.1))],
    "PanHead": [((-13, -18.3, 71.9), (13, 17.6, 89)),          # tilt pocket
                ((-8.1, -8.1, 66.9), (8.1, 8.1, 72.6)),         # pan-horn counterbores
                ((7.9, 18.3, 75.9), (12.6, 24.3, 80.5)), ((-12.6, 18.3, 75.9), (-7.9, 24.3, 80.5)),
                ((7.9, -23.2, 72.1), (12.6, -19.9, 76.7)), ((-12.6, -23.2, 72.1), (-7.9, -19.9, 76.7)),
                ((-19, 15.8, 87.5), (19, 18.1, 89.5))],         # stop block foot beside the strap
    # strap pocket, and the corners that sit over the holder's top outer edge
    "TiltStrap": [((-12.95, -17, 87), (12.95, 17, 118.1)),
                  ((18.4, -17, 87.5), (19.2, 17, 88.5)), ((-19.2, -17, 87.5), (-18.4, 17, 88.5))],
    # camera pocket, and the driven horn counterbores
    "Yoke": [((-17.1, -25.5, 135.1), (13.6, 25.5, 161)), ((-8.3, 21.4, 98.8), (8.3, 24.8, 115.6))],
}
SRC = sys.argv[1]
BODIES = sys.argv[2:] or list(COMP)


def load_stl(p):
    b = open(p, "rb").read()
    n = int.from_bytes(b[80:84], "little")
    a = np.frombuffer(b[84:], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), count=n)
    return a["v"].reshape(-1, 3, 3).astype(float)


def inside(tris, pts):
    d = np.array([0.5773, 0.5774, 0.5772])
    v0, v1, v2 = tris[:, 0], tris[:, 1], tris[:, 2]
    e1, e2 = v1 - v0, v2 - v0
    p = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, p)
    ok = np.abs(det) > 1e-12
    v0, e1, e2, p, det = v0[ok], e1[ok], e2[ok], p[ok], det[ok]
    inv = 1.0 / det
    res = []
    for o in pts:
        t = o - v0
        u = np.einsum("ij,ij->i", t, p) * inv
        q = np.cross(t, e1)
        v = (q @ d) * inv
        w = np.einsum("ij,ij->i", e2, q) * inv
        res.append(((u >= 0) & (v >= 0) & (u + v <= 1) & (w > 1e-9)).sum() % 2 == 1)
    return np.array(res)


rng = np.random.default_rng(1)
dirs = rng.normal(size=(80, 3))
dirs /= np.linalg.norm(dirs, axis=1)[:, None]


def in_box(p, b):
    return all(b[0][i] <= p[i] <= b[1][i] for i in range(3))


def classify(d, body):
    stl = f"{D}/_e_{body}.stl"
    d.call("file.export_stl", path=stl, bodies=[body], quality="fine")
    tris = load_stl(stl)
    edges = d.body_topology(body=body, edges={"min_length": 0.8})["edges"]
    ax, val = BED[body]
    out = {"concave": [], "convex": [], "bed": []}
    for e in edges:
        m = np.array(e["mid"])
        frac = inside(tris, m + 0.2 * dirs).mean()
        s, t = np.array(e.get("start", m)), np.array(e.get("end", m))
        on_bed = abs(s[ax] - val) < 0.02 and abs(t[ax] - val) < 0.02 and abs(m[ax] - val) < 0.02
        closed = np.linalg.norm(s - t) < 1e-6
        pick = [round(c, 4) for c in e["mid"]]
        if frac < 0.38:
            if any(in_box(pick, b) for b in EXCL_CONVEX.get(body, [])):
                continue
            out["bed" if on_bed else "convex"].append(pick)
        elif frac > 0.62 and not on_bed and not closed:
            ex = EXCL.get(body, [])
            if ex == ALL or any(in_box(pick, b) for b in ex):
                continue
            out["concave"].append(pick)
    return out


def step(kind, body, picks, r, name):
    cmd = "solid.chamfer" if kind == "bed" else "solid.fillet"
    p = {"edges": picks, "body": body, "name": name}
    p["distance" if kind == "bed" else "radius"] = r
    return {"command": cmd, "params": p}


def act(body):
    return {"command": "component.activate", "params": {"component": COMP[body]}}


def try_steps(d, body, sts):
    try:
        d.batch(commands=[act(body)] + sts, dry_run=True)
        return True
    except sc.SolidCraftError:
        return False


RADII = {"concave": [2.0, 1.0, 0.5], "convex": [0.8, 0.5, 0.3], "bed": [0.5, 0.3]}
with sc.session() as d:
    d.batch(commands=[{"command": "open", "params": {"path": SRC}}])
    for body in BODIES:
        steps = []
        for kind in ["concave", "convex", "bed"]:
            todo = classify(d, body)[kind]
            print(body, kind, "candidates", len(todo), flush=True)
            for r in RADII[kind]:
                if not todo:
                    break
                name = f"Edge{kind.capitalize()}{body}_{str(r).replace('.', 'p')}"
                if try_steps(d, body, [step(kind, body, todo, r, name)]):
                    good, todo = todo, []
                else:
                    good, bad = [], []
                    for i in range(0, len(todo), 8):
                        chunk = todo[i:i + 8]
                        if try_steps(d, body, [step(kind, body, good + chunk, r, name)]):
                            good += chunk
                            continue
                        for pk in chunk:
                            if try_steps(d, body, [step(kind, body, good + [pk], r, name)]):
                                good.append(pk)
                            else:
                                bad.append(pk)
                    todo = bad
                if good:
                    st = step(kind, body, good, r, name)
                    d.batch(commands=[act(body), st])
                    steps += [act(body), st]
                    print("  ", name, "applied", len(good), flush=True)
            if todo:
                print("  left sharp:", kind, len(todo), todo, flush=True)
        # one file per body, so a crash keeps finished bodies
        json.dump({"commands": steps + [{"command": "component.activate", "params": {"component": "root"}}]},
                  open(f"{D}/edgepass_{body}.json", "w"))
        print(body, "done", flush=True)
    print("all done", flush=True)
