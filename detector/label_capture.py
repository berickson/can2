"""Turn a real can into a flat label texture for the sim (1024 x 512, like detector/sim/make_textures.py).

    ~/can_data/.venv/bin/python detector/label_capture.py record NAME [--no-browser]  # OAK-D + head; turn the can
    ~/can_data/.venv/bin/python detector/label_capture.py unwrap NAME   # -> ~/can_data/textures/label_real/NAME.png
    ~/can_data/.venv/bin/python detector/label_capture.py selftest      # synthetic check of the unwrap

record opens its view in a browser window (detector/webview.py); q in it, or closing it, quits.

record with the turntable (servo ID 13 on the head's bus, optional joint in head/calibration.yaml): put the can
on the platter, press s. It steps 5 deg at a time over ~350 deg and saves one settled frame per stop, with the
servo's angle; unwrap then uses those angles directly (the image correlation only checks the direction).

record by hand: stand the can on the bench about 25-40 cm from the camera, side on (tilt about -20 to -40 deg). Press r and
turn the can slowly in place by its LID with your fingertips, one and a half turns, keeping your hand off the label
as much as you can. Press r again to stop, q to quit. Frames, the detector box and the head angles at capture go
to ~/can_data/real/labels/NAME/. The head doesn't move (torque holds it where it is); aim it with track_can first.

unwrap: for each frame, the can's axis is placed from the detection (the box centre ray meets the can's front
surface at mid height, pushed back one radius) and is vertical in the rig frame (URDF + head angles). Points on the
cylinder within +-35 deg of facing the camera are projected into the frame and sampled, giving a strip in
(angle, height). Consecutive strips are phase-correlated to measure the turn, the turns are summed, the loop is
closed at 360 deg, and every texture pixel takes the median of all samples, which removes fingers and glare
that only some frames show.

Texture convention (gen_cans.revolve on body_profile): u = angle, increasing to the right seen from outside;
v covers z 9 mm (bottom row) to 116 mm (top row).
"""
import json
import math
import sys
import time
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "head"))

TW, TH = 1024, 512
Z0, Z1 = 0.009, 0.116          # texture v range (body profile)
R = 0.033                      # body radius (the neck taper above 104 mm is ignored: small at side views)
WIN = math.radians(35)         # use the part of the surface within this angle of facing the camera
ROOT = Path.home() / "can_data/real/labels"
OUT = Path.home() / "can_data/textures/label_real"


# ------------------------------------------------------------------ geometry
def surface_strip(img, K, T, axis_xy, n_cols=None):
    """Sample the cylinder around a vertical axis at axis_xy (rig frame) from one image.
    T: 4x4 rig <- camera optical. Returns strip (TH, n_cols, 3) over relative angles -WIN..WIN, where relative
    angle 0 faces the camera and positive is to the viewer's right, plus a validity mask."""
    n_cols = n_cols or int(round(TW * 2 * WIN / (2 * math.pi)))
    C = T[:3, 3]
    ax = np.array([axis_xy[0], axis_xy[1]])
    to_cam = C[:2] - ax
    phi0 = math.atan2(to_cam[1], to_cam[0])  # angle (rig frame) of the surface line facing the camera
    rel = np.linspace(-WIN, WIN, n_cols)
    # increasing u is to the right seen from outside = counter-clockwise from above (see module doc)
    ang = phi0 + rel
    zs = np.linspace(Z1, Z0, TH)  # top row first
    A, Zg = np.meshgrid(ang, zs)
    P = np.stack([ax[0] + R * np.cos(A), ax[1] + R * np.sin(A), Zg, np.ones_like(A)], -1).reshape(-1, 4)
    Pc = (np.linalg.inv(T) @ P.T).T[:, :3]
    uv = (K @ Pc.T).T
    uv = uv[:, :2] / uv[:, 2:3]
    mapx = uv[:, 0].reshape(TH, n_cols).astype(np.float32)
    mapy = uv[:, 1].reshape(TH, n_cols).astype(np.float32)
    h, w = img.shape[:2]
    valid = (mapx >= 0) & (mapx < w - 1) & (mapy >= 0) & (mapy < h - 1) & (Pc[:, 2].reshape(TH, n_cols) > 0)
    strip = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return strip, valid, phi0


def predicted_box(axis_xy, K, T):
    """Image bounding box of the whole can (r 33 body to 104 mm, lid r 27 at 122 mm, base r 25 at 0)."""
    a = np.linspace(0, 2 * math.pi, 72, endpoint=False)
    rings = [(0.0, 0.025), (0.009, R), (0.104, R), (0.122, 0.027)]
    P = np.concatenate([np.stack([axis_xy[0] + r * np.cos(a), axis_xy[1] + r * np.sin(a), np.full_like(a, z),
                                  np.ones_like(a)], 1) for z, r in rings])
    Pc = (np.linalg.inv(T) @ P.T).T[:, :3]
    if (Pc[:, 2] <= 0.01).any():
        return None
    uv = (K @ Pc.T).T
    uv = uv[:, :2] / uv[:, 2:3]
    return np.array([uv[:, 0].min(), uv[:, 1].min(), uv[:, 0].max(), uv[:, 1].max()])


def axis_from_box(box, K, T, iters=15):
    """Can axis (x, y) in the rig frame whose predicted whole-can box best matches the detected box
    (Gauss-Newton on the 4 box edges, started from the box-centre ray at mid height)."""
    x0, y0, x1, y1 = box
    d = T[:3, :3] @ (np.linalg.inv(K) @ np.array([(x0 + x1) / 2, (y0 + y1) / 2, 1.0]))
    d /= np.linalg.norm(d)
    C = T[:3, 3]
    if d[2] >= -0.02:
        return None
    hit = C + (0.061 - C[2]) / d[2] * d
    hz = np.array([d[0], d[1]]) / (np.hypot(d[0], d[1]) + 1e-12)
    ax = hit[:2] + R * hz
    target = np.array(box, float)
    for _ in range(iters):
        b = predicted_box(ax, K, T)
        if b is None:
            return None
        r = b - target
        J = np.zeros((4, 2))
        for i, e in enumerate(np.eye(2) * 1e-4):
            bi = predicted_box(ax + e, K, T)
            if bi is None:
                return None
            J[:, i] = (bi - b) / 1e-4
        step = np.linalg.lstsq(J, -r, rcond=None)[0]
        ax = ax + np.clip(step, -0.05, 0.05)
        if np.linalg.norm(step) < 1e-5:
            break
    return ax


def shift_cols(a, b, va, vb):
    """Columns by which strip b is shifted right relative to strip a (phase correlation on gray, valid rows)."""
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY).astype(np.float32)
    rows = (va.mean(1) > 0.95) & (vb.mean(1) > 0.95)
    if rows.sum() < TH // 4:
        return None, 0.0
    ga, gb = ga[rows], gb[rows]
    ga -= ga.mean(); gb -= gb.mean()  # else the window itself correlates and pins the peak at zero shift
    win = cv2.createHanningWindow((ga.shape[1], ga.shape[0]), cv2.CV_32F)
    (dx, dy), resp = cv2.phaseCorrelate(ga, gb, win)
    return dx, resp


def unwrap(frames, min_resp=0.03, known=None):
    """frames: list of (img, K, T, axis_xy). known: turntable angles (rad) per frame, if the can was turned by
    the servo; then those are used and the image correlation only decides the direction. Returns texture and info."""
    strips = [surface_strip(img, K, T, ax) for img, K, T, ax in frames]
    n_cols = strips[0][0].shape[1]
    step = 2 * WIN / (n_cols - 1)

    def turn(i, k):
        """Turn of frame k relative to frame i (rad), or None. A surface point turning by +t moves right in the
        strip by t minus the change of the camera-facing line's angle."""
        dx, resp = shift_cols(strips[i][0], strips[k][0], strips[i][1], strips[k][1])
        return (None, resp) if dx is None or resp < min_resp else (dx * step + strips[k][2] - strips[i][2], resp)

    n = len(strips)
    inc = np.full(n, np.nan)
    inc[0] = 0.0
    resps = []
    for k in range(1, n):
        m, resp = turn(k - 1, k)
        resps.append(resp)
        if m is not None:
            inc[k] = m
    # a static occluder (a finger) makes the correlation report ~no turn with confidence: reject steps far from
    # the local typical turn (hand turning is smooth over a few frames)
    for k in range(1, n):
        lo, hi = max(1, k - 4), min(n, k + 5)
        loc = np.nanmedian(np.r_[inc[lo:k], inc[k + 1:hi]]) if (hi - lo) > 1 else np.nan
        if np.isfinite(loc) and np.isfinite(inc[k]) and abs(inc[k] - loc) > max(0.5 * abs(loc), math.radians(1.0)):
            inc[k] = np.nan
    for k in range(2, n):  # occluded frames: bridge with a two-frame measurement
        if np.isnan(inc[k]) and not np.isnan(inc[k - 1]):
            m2, _ = turn(k - 2, k)
            if m2 is not None:
                inc[k] = m2 - inc[k - 1]
    if known is not None:
        kinc = np.diff(np.asarray(known, float), prepend=known[0])
        ok = np.isfinite(inc) & (np.abs(kinc) > 1e-4)
        agree = float(np.sum(inc[ok] * kinc[ok]))
        sgn = 1.0 if agree >= 0 else -1.0
        inc = sgn * kinc
        meas_err = float(np.degrees(np.nanmedian(np.abs(np.abs(np.where(ok, inc, np.nan)) - np.abs(kinc))))) if ok.any() else None
    n_filled = int(np.isnan(inc).sum())
    if n_filled:
        inc[np.isnan(inc)] = np.nanmedian(inc[1:]) if np.isfinite(inc[1:]).any() else 0.0
    phis = np.cumsum(inc)
    # loop closure: the frame about one turn after frame 0 should be exactly one turn plus its measured offset
    closed = None
    total = phis[-1]
    if known is None and abs(total) > 2 * math.pi + WIN:
        sgn = 1 if total > 0 else -1
        j0 = int(np.argmin(np.abs(phis - sgn * 2 * math.pi)))
        best = None
        for i0 in range(0, 4):  # several start frames x several frames near one turn: take the most confident
            for j in range(max(i0 + 1, j0 - 4), min(n, j0 + 5)):
                dx, resp = shift_cols(strips[i0][0], strips[j][0], strips[i0][1], strips[j][1])
                if dx is not None and resp >= min_resp and (best is None or resp > best[0]):
                    best = (resp, i0, j, dx * step + strips[j][2] - strips[i0][2])
        m = None
        if best is not None:
            _, i0, j, m = best
            m = m + phis[i0]  # turn of j relative to frame 0, modulo one turn
        if m is not None:
            true_j = sgn * 2 * math.pi + m
            scale = true_j / phis[j]
            phis = phis * scale
            closed = dict(frame=j, drift_deg=float(math.degrees(true_j - phis[j] / scale)), scale=float(scale))
    # every texture column collects samples from all frames that saw it; median removes fingers and glare
    stacks = [[] for _ in range(TW)]
    rel = np.linspace(-WIN, WIN, n_cols)
    for k, (strip, valid, phi0) in enumerate(strips):
        a = (rel - phis[k]) % (2 * math.pi)
        cols = np.round(a / (2 * math.pi) * TW).astype(int) % TW
        for c in np.unique(cols):
            sel = np.nonzero(cols == c)[0]
            s = sel[np.argmin(np.abs(rel[sel]))]
            if valid[:, s].mean() > 0.9:
                stacks[c].append(strip[:, s])
    tex = np.zeros((TH, TW, 3), np.uint8)
    covered = np.array([bool(st) for st in stacks])
    for c in range(TW):
        if stacks[c]:
            tex[:, c] = np.median(np.stack(stacks[c]), 0).astype(np.uint8)
    if covered.any() and not covered.all():
        idx = np.nonzero(covered)[0]
        for c in np.nonzero(~covered)[0]:
            left = idx[idx < c].max() if (idx < c).any() else idx.max() - TW
            right = idx[idx > c].min() if (idx > c).any() else idx.min() + TW
            wl = (right - c) / (right - left)
            tex[:, c] = (wl * tex[:, left % TW].astype(float) + (1 - wl) * tex[:, right % TW]).astype(np.uint8)
    info = dict(frames=n, turn_deg=float(math.degrees(phis[-1])), closure=closed, coverage=float(covered.mean()),
                median_samples=float(np.median([len(st) for st in stacks])), gaps_filled=n_filled,
                resp_median=float(np.median(resps)) if resps else 0.0,
                turntable=None if known is None else dict(direction=int(sgn)))
    return tex, info


# ------------------------------------------------------------------ synthetic self-test
def render_can(tex, K, T, axis_xy, turn, size=(720, 1280)):
    """Ray-cast a textured cylinder (label only) turned by `turn` rad; gray background."""
    h, w = size
    v, u = np.mgrid[0:h, 0:w]
    d = (np.linalg.inv(K) @ np.stack([u.ravel(), v.ravel(), np.ones(u.size)])).T
    d = (T[:3, :3] @ d.T).T
    C = T[:3, 3]
    ox, oy = C[0] - axis_xy[0], C[1] - axis_xy[1]
    a = d[:, 0] ** 2 + d[:, 1] ** 2
    b = 2 * (ox * d[:, 0] + oy * d[:, 1])
    c = ox ** 2 + oy ** 2 - R ** 2
    disc = b * b - 4 * a * c
    img = np.full((h * w, 3), 110, np.uint8)
    ok = disc > 0
    t = np.where(ok, (-b - np.sqrt(np.maximum(disc, 0))) / (2 * a + 1e-12), -1)
    P = C + t[:, None] * d
    ok &= (t > 0) & (P[:, 2] >= 0.0) & (P[:, 2] <= 0.122)   # whole can; bare metal outside the label band
    lab = ok & (P[:, 2] >= Z0) & (P[:, 2] <= Z1)
    img[ok] = (185, 185, 190)
    ang = np.arctan2(P[:, 1] - axis_xy[1], P[:, 0] - axis_xy[0]) - turn
    col = ((ang % (2 * math.pi)) / (2 * math.pi) * TW).astype(int) % TW
    row = ((Z1 - P[:, 2]) / (Z1 - Z0) * (TH - 1)).clip(0, TH - 1).astype(int)
    img[lab] = tex[row[lab], col[lab]]
    return img.reshape(h, w, 3)


def selftest():
    from head import Kinematics
    rng = np.random.default_rng(3)
    tex = np.zeros((TH, TW, 3), np.uint8)
    tex[:] = (40, 40, 200)
    for i in range(40):  # random blobs and text
        cv2.circle(tex, (int(rng.integers(0, TW)), int(rng.integers(0, TH))), int(rng.integers(8, 60)),
                   tuple(int(x) for x in rng.integers(0, 255, 3)), -1)
    for i, word in enumerate(["SODA", "COLA", "ZERO", "12 FL OZ"]):
        cv2.putText(tex, word, (60 + 240 * i, 120 + 80 * (i % 3)), cv2.FONT_HERSHEY_SIMPLEX, 2.2, (255, 255, 255), 6)
    cv2.line(tex, (0, 400), (TW - 1, 430), (0, 0, 0), 5)
    kin = Kinematics()
    K = np.array([[987.6, 0, 640], [0, 987.6, 360], [0, 0, 1.0]])
    T = kin.fk({"pan": 0.0, "tilt": math.radians(-30)})
    # place the can so its middle is near the image centre
    d = T[:3, 2]
    C = T[:3, 3]
    hit = C + (0.061 - C[2]) / d[2] * d
    axis_true = hit[:2] + R * d[:2] / np.linalg.norm(d[:2])
    turns = np.cumsum(np.r_[0, rng.uniform(math.radians(2), math.radians(6), 110)])  # ~1.25 turns, uneven
    frames = []
    for k, tr in enumerate(turns):
        img = render_can(tex, K, T, axis_true, tr)
        if k % 7 == 3:  # a "finger" over part of the label in some frames
            cv2.rectangle(img, (600, 250), (680, 420), (150, 120, 100), -1)
        box = predicted_box(axis_true, K, T) + rng.normal(0, 3, 4)  # a detector box: true shape, +-3 px noise
        frames.append([img, K, T, axis_from_box(box, K, T)])
    est_axis = np.median([f[3] for f in frames], 0)  # the can turns in place: one axis for all frames
    for f in frames:
        f[3] = est_axis
    out, info = unwrap([tuple(f) for f in frames])
    # compare up to a circular shift (u = 0 is arbitrary): best normalized correlation over shifts
    g1 = cv2.cvtColor(tex, cv2.COLOR_BGR2GRAY).astype(float)
    g2 = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY).astype(float)
    F = np.fft.fft(g1 - g1.mean(), axis=1) * np.conj(np.fft.fft(g2 - g2.mean(), axis=1))
    s = int(np.argmax(np.real(np.fft.ifft(F, axis=1)).sum(0)))
    g2s = np.roll(g2, s, axis=1)
    ncc = float(((g1 - g1.mean()) * (g2s - g2s.mean())).sum() / (g1.std() * g2s.std() * g1.size))
    print("axis true", np.round(axis_true, 4), "est", np.round(est_axis, 4))
    print("unwrap info", info)
    print("true turn %.1f deg, shift %d cols, NCC vs truth %.3f" % (math.degrees(turns[-1]), s, ncc))
    sp = Path("/tmp") if not Path("/tmp/claude-1000").exists() else Path("/tmp/claude-1000")
    cv2.imwrite(str(sp / "label_selftest.jpg"), np.vstack([tex, np.roll(out, s, axis=1)]))
    print("wrote", sp / "label_selftest.jpg", "(truth on top, unwrap below)")
    return ncc


# ------------------------------------------------------------------ record / unwrap real frames
def record(name, open_browser=True):
    import depthai as dai
    from head import Head, Kinematics
    from live_oak_nn import DEFAULT_BLOB, H, W, decode, make_pipeline
    from live_oak import text
    from webview import WebView
    d = ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    kin = Kinematics()
    with Head() as head, dai.Device(make_pipeline(str(DEFAULT_BLOB), 15, 2, 129, control=True)) as dev, \
            WebView("label capture: " + name, open_browser=open_browser,
                    buttons=[("r", "record by hand / stop"), ("s", "turntable scan"), ("q", "quit")]) as view:
        K = np.array(dev.readCalibration().getCameraIntrinsics(dai.CameraBoardSocket.CAM_A, W, H))
        q_isp = dev.getOutputQueue("isp", maxSize=8, blocking=False)
        q_nn = dev.getOutputQueue("nn", maxSize=4, blocking=False)
        q_ctl = dev.getInputQueue("control")
        try:
            import yaml
            fit = yaml.safe_load((HERE.parent / "head/focus.yaml").read_text())["fit"]
        except Exception:  # noqa: BLE001
            fit = None
        frames, rec, n, lens_now = {}, False, 0, 129
        has_tt = "turntable" in head.ids
        scan, scan_i, settled_at = None, 0, None
        step = math.radians(5)
        while True:
            for m in q_isp.tryGetAll():
                frames[m.getSequenceNum()] = m
            for m in q_nn.tryGetAll():
                seq = m.getSequenceNum()
                if seq not in frames:
                    continue
                img = frames[seq].getCvFrame()
                for s in [s for s in frames if s <= seq]:
                    del frames[s]
                t_cap = m.getTimestamp().total_seconds()
                q = head.joints_at(t_cap)
                T = kin.fk(q)
                cans = [c for c in decode(np.array(m.getFirstLayerFp16(), np.float32).reshape(-1, 5040))
                        if c["conf"] > 0.6 and c["pose"] == "standing"]
                vis = img.copy()
                if cans:
                    c = max(cans, key=lambda c: (c["box"][2] - c["box"][0]) * (c["box"][3] - c["box"][1]))
                    x0, y0, x1, y1 = map(int, c["box"])
                    cv2.rectangle(vis, (x0, y0), (x1, y1), (0, 255, 0) if not rec else (0, 0, 255), 2)
                    ax = axis_from_box(c["box"], K, T)
                    if ax is not None and fit:
                        dist = float(np.linalg.norm(T[:3, 3] - np.array([ax[0], ax[1], 0.061])) - R)
                        lens = int(round(min(max(fit["a"] + fit["b"] / dist, 0), 255)))
                        if abs(lens - lens_now) >= 3:
                            ctl = dai.CameraControl(); ctl.setManualFocus(lens); q_ctl.send(ctl); lens_now = lens
                    save_now = rec and ax is not None
                    if scan is not None and ax is not None:
                        # turntable scan: move, wait until settled, take one frame captured after settling
                        tt = head.joints().get("turntable", 0.0)
                        if abs(tt - scan[scan_i]) < math.radians(0.5):
                            settled_at = settled_at or time.monotonic()
                        else:
                            settled_at = None
                        save_now = settled_at is not None and t_cap > settled_at + 0.3
                    if save_now:
                        cv2.imwrite(str(d / f"{n:04d}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
                        meta = dict(box=c["box"], joints=q, K=K.tolist(), T=T.tolist(), axis=[float(v) for v in ax])
                        if scan is not None:
                            meta["turn"] = float(q.get("turntable", 0.0))
                        (d / f"{n:04d}.json").write_text(json.dumps(meta))
                        n += 1
                        if scan is not None:
                            scan_i += 1
                            settled_at = None
                            if scan_i >= len(scan):
                                scan = None
                                print(f"scan done: {n} frames")
                            else:
                                head.set_target(turntable=scan[scan_i])
                msg = ("TURNTABLE SCAN %d/%d" % (scan_i, len(scan))) if scan is not None else (
                    ("RECORDING %d frames - turn the can by its lid" % n) if rec else
                    "r: record by hand   %sq: quit   (%d saved)" % ("s: turntable scan   " if has_tt else "", n))
                text(vis, msg, (10, 30), 0.8, (0, 0, 255) if (rec or scan is not None) else (0, 255, 255), 2)
                view.show(vis)
                view.status({"frames saved": n, "recording": "yes" if rec else "no", "lens": lens_now,
                             "turntable": ("scan %d/%d" % (scan_i, len(scan))) if scan is not None else
                             ("ready" if has_tt else "not configured")})
            k = view.wait_key(0.005)
            if k == ord("q") or view.closed:
                break
            if k == ord("r"):
                rec = not rec
            if k == ord("s") and has_tt and scan is None:
                scan = list(np.arange(-math.radians(175), math.radians(175) + 1e-6, step))  # 71 stops, ~350 deg
                scan_i, settled_at = 0, None
                head.set_target(turntable=scan[0])
    print(f"saved {n} frames to {d}")


def unwrap_saved(name):
    d = ROOT / name
    files = sorted(d.glob("*.json"))
    if len(files) < 20:
        sys.exit(f"only {len(files)} frames in {d}")
    frames = []
    axes = []
    turns = []
    for f in files:
        j = json.loads(f.read_text())
        axes.append(j["axis"])
        turns.append(j.get("turn"))
        frames.append([cv2.imread(str(f.with_suffix(".jpg"))), np.array(j["K"]), np.array(j["T"]), None])
    # the can turns in place: a robust common axis beats noisy per-frame boxes (fingers change the box)
    ax = np.median(np.array(axes), 0)
    for fr in frames:
        fr[3] = ax
    known = np.array(turns, float) if all(t is not None for t in turns) else None
    tex, info = unwrap([tuple(f) for f in frames], known=known)
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / f"{name}.png"), tex)
    print("info", info)
    print("wrote", OUT / f"{name}.png")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "record":
        record(sys.argv[2], open_browser="--no-browser" not in sys.argv)
    elif cmd == "unwrap":
        unwrap_saved(sys.argv[2])
    else:
        selftest()
