"""Generate procedural textures for the synthetic can scenes.

Writes PNGs into <out>/{label,floor,wall}/. Run on the host (numpy + Pillow + OpenCV):

    python detector/sim/make_textures.py ~/can_data/textures

Can labels are generic look-alikes (a red can with a white wave, a silver can with a
red band, painted solid colors), not copies of any real artwork.
"""

import sys
from pathlib import Path

import cv2
import numpy as np

rng = np.random.default_rng(0)

# Label textures wrap once around the can body: u = angle, v = height.
LW, LH = 1024, 512


def noise(h, w, scale, octaves=4):
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    for o in range(octaves):
        s = max(1, int(scale / 2**o))
        small = rng.standard_normal((h // s + 2, w // s + 2)).astype(np.float32)
        out += amp * cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)
        amp *= 0.5
    out -= out.min()
    return out / (out.max() + 1e-6)


def save(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR))


def wave_band(img, color, y0, amp, thick, phase):
    xs = np.arange(LW)
    for x in xs:
        yc = y0 + amp * np.sin(2 * np.pi * x / LW * 2 + phase)
        a, b = int(yc - thick / 2), int(yc + thick / 2)
        img[max(a, 0):max(b, 0), x] = color


def text_blocks(img, color, y, h, n, rng_):
    # Stand-ins for lettering: a few rounded blobs.
    for _ in range(n):
        x = int(rng_.uniform(0, LW))
        w = int(rng_.uniform(40, 160))
        cv2.rectangle(img, (x, y), (min(x + w, LW - 1), y + h), color, -1, lineType=cv2.LINE_AA)


def coke_like(i):
    r = rng.uniform
    base = np.array([r(170, 215), r(5, 30), r(10, 35)])
    img = np.ones((LH, LW, 3), np.float32) * base
    wave_band(img, (245, 245, 245), LH * r(0.55, 0.75), LH * r(0.04, 0.1), LH * r(0.04, 0.09), r(0, 6.28))
    for k in range(2):  # script-like white lettering, twice around the can
        x0 = int(LW * (k / 2 + r(0, 0.1)))
        for j in range(int(r(5, 9))):
            cx, cy = x0 + j * int(r(25, 40)), int(LH * r(0.3, 0.45))
            cv2.ellipse(img, (cx, cy), (int(r(10, 22)), int(r(25, 50))), r(-30, 30), 0, 360, (250, 250, 250), int(r(5, 10)), cv2.LINE_AA)
    img *= (0.95 + 0.1 * noise(LH, LW, 64))[..., None]
    return img


def diet_like(i):
    r = rng.uniform
    g = r(165, 215)
    img = np.ones((LH, LW, 3), np.float32) * np.array([g, g, g * r(0.98, 1.03)])
    img *= (0.85 + 0.3 * noise(LH, LW, 256, 2))[..., None]  # brushed-metal shading
    wave_band(img, (r(180, 215), r(10, 30), r(15, 35)), LH * r(0.6, 0.75), LH * r(0.03, 0.08), LH * r(0.05, 0.1), r(0, 6.28))
    for k in range(2):
        x0 = int(LW * (k / 2 + r(0, 0.1)))
        cv2.rectangle(img, (x0, int(LH * 0.25)), (x0 + int(r(150, 260)), int(LH * 0.32)), (20, 20, 20), -1)
        for j in range(int(r(5, 9))):
            cx, cy = x0 + j * int(r(25, 40)), int(LH * r(0.4, 0.5))
            cv2.ellipse(img, (cx, cy), (int(r(10, 22)), int(r(25, 45))), r(-30, 30), 0, 360, (190, 20, 30), int(r(5, 10)), cv2.LINE_AA)
    return img


def painted(color_name, i):
    r = rng.uniform
    hues = {"red": (0, 8), "green": (45, 80), "blue": (100, 125)}  # OpenCV hue range 0-180
    lo, hi = hues[color_name]
    h = r(lo, hi) if color_name != "red" or r() < 0.6 else r(172, 180)
    s, v = r(150, 255), r(90, 240)
    hsv = np.zeros((LH, LW, 3), np.float32)
    hsv[..., 0] = h % 180
    hsv[..., 1] = s
    hsv[..., 2] = v
    hsv[..., 2] *= 0.9 + 0.2 * noise(LH, LW, 128)  # uneven spray paint
    if r() < 0.4:  # the old label showing faintly through the paint
        ghost = coke_like(0).mean(-1) / 255.0
        hsv[..., 2] *= 0.9 + 0.12 * ghost
    rgb = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB).astype(np.float32)
    return rgb


def busy(color_name, i):
    """Commercial-looking can print in one color class: a dominant hue (incl. maroon reds,
    light/dark blues), a logo, white/metal areas, a nutrition-facts panel, barcode, small print."""
    r = rng.uniform
    hue = {"red": [(0, 6), (170, 180)], "green": [(40, 85)], "blue": [(95, 128)], "silver": None}[color_name]
    if hue is None:
        g = r(150, 220)
        base = np.array([g, g, g * r(0.97, 1.04)])
        if r() < 0.4:  # light teal/blue tinted silver, like sparkling water cans
            base = base * np.array([r(0.8, 0.95), r(0.95, 1.0), 1.0])
    else:
        lo, hi = hue[int(rng.integers(len(hue)))]
        hsv = np.uint8([[[r(lo, hi) % 180, r(120, 255), r(70, 235)]]])
        base = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)[0, 0].astype(np.float32)
    img = np.ones((LH, LW, 3), np.float32) * base
    img *= (0.85 + 0.3 * noise(LH, LW, int(r(64, 256)), 3))[..., None]
    accent = rng.uniform(0, 255, 3)
    for k in range(int(rng.integers(1, 3))):  # logo panel, repeated around the can
        x0 = int(LW * (k / 2 + r(0, 0.2)))
        cy = int(LH * r(0.3, 0.6))
        cv2.ellipse(img, (x0 + 110, cy), (int(r(60, 130)), int(r(40, 90))), r(-15, 15), 0, 360,
                    tuple(float(x) for x in (accent if r() < 0.6 else (245, 245, 245))), -1, cv2.LINE_AA)
        for j in range(int(r(3, 8))):  # lettering strokes over the logo
            cv2.line(img, (x0 + 40 + j * 22, cy - 25), (x0 + 50 + j * 22, cy + 25), (20, 20, 20) if r() < 0.5 else (250, 250, 250),
                     int(r(4, 9)), cv2.LINE_AA)
    if r() < 0.6:  # stripes / bands
        y = int(LH * r(0.05, 0.9))
        cv2.rectangle(img, (0, y), (LW, y + int(r(8, 40))), tuple(float(x) for x in rng.uniform(0, 255, 3)), -1)
    # nutrition facts panel + barcode, on one side of the can
    nx = int(r(0, LW - 200))
    ny = int(LH * r(0.2, 0.4))
    cv2.rectangle(img, (nx, ny), (nx + int(r(120, 180)), ny + int(LH * r(0.35, 0.5))), (240, 240, 235), -1)
    for j in range(14):
        yy = ny + 8 + j * int(r(9, 13))
        cv2.line(img, (nx + 6, yy), (nx + int(r(60, 170)), yy), (30, 30, 30), 2)
    bx = nx + int(r(190, 260)) if nx + 300 < LW else max(nx - 120, 0)
    cv2.rectangle(img, (bx, ny), (bx + 70, ny + 50), (245, 245, 245), -1)
    for j in range(30):
        if rng.random() < 0.6:
            cv2.line(img, (bx + 4 + 2 * j, ny + 4), (bx + 4 + 2 * j, ny + 40), (10, 10, 10), 1)
    for _ in range(int(r(4, 12))):  # small print
        x, y = int(r(0, LW - 120)), int(r(0, LH - 10))
        cv2.line(img, (x, y), (x + int(r(40, 120)), y), (20, 20, 20) if r() < 0.6 else (240, 240, 240), int(r(1, 3)))
    return img


def wood_planks(i):
    """Glossy hardwood: planks with grain, staggered joints, per-plank tone."""
    W = 1024
    r = rng.uniform
    base = np.array([r(90, 190), r(45, 110), r(20, 70)])
    img = np.zeros((W, W, 3), np.float32)
    n_rows = int(rng.integers(4, 9))
    ph = W // n_rows
    for row in range(n_rows):
        x = -int(r(0, W))
        while x < W:
            L = int(r(250, 700))
            tone = base * r(0.75, 1.2)
            grain = cv2.resize(rng.random((4, 64)).astype(np.float32), (max(L, 1), ph), interpolation=cv2.INTER_CUBIC)
            fine = cv2.resize(rng.random((ph // 2 + 1, 6)).astype(np.float32), (max(L, 1), ph), interpolation=cv2.INTER_LINEAR)
            plank = tone * (0.75 + 0.35 * grain + 0.15 * fine)[..., None]
            a, b = max(x, 0), min(x + L, W)
            if b > a:
                img[row * ph:(row + 1) * ph, a:b] = plank[:, a - x:b - x]
                img[row * ph:(row + 1) * ph, a:a + 2] *= 0.55
            x += L
        img[row * ph:row * ph + 2] *= 0.55
    return img


def floor_tile(i):
    """Blotchy gray hallway tile (like the contest floor), with grout lines sometimes."""
    W = 1024
    r = rng.uniform
    g = r(90, 200)
    tint = np.array([r(0.93, 1.05), r(0.95, 1.03), r(0.93, 1.07)])
    n = 0.6 * noise(W, W, r(60, 250)) + 0.4 * noise(W, W, r(4, 16))
    img = (g * (0.75 + 0.5 * n))[..., None] * tint
    speck = rng.random((W, W)) < r(0.002, 0.03)
    img[speck] *= r(0.4, 1.6)
    if r() < 0.6:  # tile seams; one texture repeat = 2-4 tiles
        k = int(rng.integers(1, 3))
        for t in range(k + 1):
            p = int(t * W / k)
            img[:, max(p - 2, 0):p + 2] *= 0.7
            img[max(p - 2, 0):p + 2, :] *= 0.7
    if r() < 0.25:  # wood-ish or carpet-ish alternative
        base = np.array([r(80, 180), r(50, 130), r(30, 90)])
        streak = cv2.resize(rng.random((W, 8)).astype(np.float32), (W, W), interpolation=cv2.INTER_CUBIC)
        img = base * (0.8 + 0.4 * streak)[..., None]
    return img


def wall(i):
    r = rng.uniform
    base = np.array([r(60, 240), r(60, 240), r(60, 240)])
    base = base * 0.4 + base.mean() * 0.6
    return base * (0.85 + 0.3 * noise(512, 512, 128))[..., None]


def main(out):
    out = Path(out)
    for i in range(30):
        save(coke_like(i), out / "label" / f"coke_{i:02d}.png")
        save(diet_like(i), out / "label" / f"diet_{i:02d}.png")
        for c in ("red", "green", "blue"):
            save(painted(c, i), out / "label" / f"{c}_{i:02d}.png")
        for c in ("red", "green", "blue", "silver"):
            save(busy(c, i), out / "label" / f"busy{c}_{i:02d}.png")
        save(wood_planks(i), out / "floor" / f"wood_{i:02d}.png")
    for i in range(60):
        save(floor_tile(i), out / "floor" / f"floor_{i:02d}.png")
    for i in range(30):
        save(wall(i), out / "wall" / f"wall_{i:02d}.png")
    print("textures written to", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "textures")
