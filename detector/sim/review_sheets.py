"""Contact sheets of random sim training frames with their labels drawn, for a human eyeball review.

Picks frames in themed strata (near / mid / far standing cans, lying cans, empty frames, partial cans)
across all training seeds, and spreads floors by rejecting frames whose floor colour is close to one
already picked (floor texture ids are not stored in the labels, so the bottom image strip is a proxy).

Drawing matches docs/images/detector-sim-samples.jpg:
  box: cyan = full can, magenta = partial (edge-cut or occluded)
  keypoints 0-3 / 4-7 by ring position: green front, yellow right, red back, blue left
  filled = visible, ring = hidden (self-occlusion or another object); out-of-frame not drawn
  text: pose, colour, camera distance; plus frame id and brand in the tile corner.
  frames whose biggest can is < 70 px tall get a 2x zoom inset (raw pixels, small dots) bottom-right.

usage: python review_sheets.py --sim ~/can_data/sim --out docs/images/sim-review
"""
import argparse, glob, json, os, random
import cv2
import numpy as np

COLS = [(80, 255, 80), (0, 220, 255), (60, 60, 255), (255, 120, 0)]  # BGR: green, yellow, red, blue
TILE = (640, 360)


def load(sim, seeds):
    out = []
    for s in seeds:
        for f in sorted(glob.glob(os.path.join(sim, s, 'labels', '*.json'))):
            d = json.load(open(f))
            d['_json'] = f
            d['_img'] = os.path.join(sim, s, d['image'])
            d['_set'] = s
            out.append(d)
    return out


def floor_sig(path):
    im = cv2.imread(path)
    strip = im[int(im.shape[0] * 0.85):]
    return cv2.resize(strip, (8, 2), interpolation=cv2.INTER_AREA).astype(np.float32).ravel()


def strata():
    def dists(d):
        return [c['dist_cam'] for c in d['cans'] if c['visible_pixels'] >= 30]
    return [
        ('near standing (< 0.7 m)', lambda d: d['cans'] and all(c['pose'] == 'standing' for c in d['cans'])
            and min(dists(d) or [9]) < 0.7),
        ('mid standing (0.7-1.8 m)', lambda d: d['cans'] and all(c['pose'] == 'standing' for c in d['cans'])
            and 0.7 <= min(dists(d) or [9]) < 1.8),
        ('far standing (> 1.8 m)', lambda d: d['cans'] and all(c['pose'] == 'standing' for c in d['cans'])
            and min(dists(d) or [0]) >= 1.8),
        ('lying cans', lambda d: any(c['pose'] == 'lying' and c['visible_pixels'] >= 30 for c in d['cans'])),
        ('partial cans (edge-cut / occluded)', lambda d: sum(c['partial'] and c['visible_pixels'] >= 30
                                                              for c in d['cans']) >= 2),
        ('empty frames (no can)', lambda d: len(d['cans']) == 0),
    ]


def pick(frames, pred, n, rng, used, sigs):
    cand = [d for d in frames if d['_json'] not in used and pred(d)]
    rng.shuffle(cand)
    # Prefer spread across seeds, then different floors.
    chosen = []
    for thresh in (40.0, 25.0, 0.0):
        for d in cand:
            if len(chosen) >= n:
                break
            if d['_json'] in used:
                continue
            if sum(c['_set'] == d['_set'] for c in chosen) >= max(2, n // 3) and thresh > 0:
                continue
            s = floor_sig(d['_img'])
            if thresh > 0 and any(np.abs(s - t).mean() < thresh for t in sigs):
                continue
            chosen.append(d); used.add(d['_json']); sigs.append(s)
    return chosen, len(cand)


def inset(raw, d):
    """2x zoom of the raw frame around the biggest visible can, when that can is small."""
    cans = [c for c in d['cans'] if c['visible_pixels'] >= 30]
    if not cans:
        return None
    c = max(cans, key=lambda c: c['bbox_amodal'][3] - c['bbox_amodal'][1])
    x0, y0, x1, y1 = c['bbox_amodal']
    if y1 - y0 >= 70:
        return None
    H, W = raw.shape[:2]
    cx = int(np.clip((x0 + x1) / 2, 80, W - 80)); cy = int(np.clip((y0 + y1) / 2, 45, H - 45))
    crop = cv2.resize(raw[cy - 45:cy + 45, cx - 80:cx + 80], (320, 180), interpolation=cv2.INTER_CUBIC)
    for k in d['cans']:
        for i, (u, v, vis) in enumerate(k['keypoints']):
            if k['pose'] == 'lying' and i > 1:
                break
            p = (int((u - cx + 80) * 2), int((v - cy + 45) * 2))
            if vis and 0 <= p[0] < 320 and 0 <= p[1] < 180:
                cv2.circle(crop, p, 3, COLS[i % 4], -1 if vis == 2 else 1, cv2.LINE_AA)
    cv2.rectangle(crop, (0, 0), (319, 179), (255, 255, 255), 2)
    cv2.putText(crop, '2x zoom', (6, 172), 0, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
    return crop


def draw(d):
    im = cv2.imread(d['_img'])
    zoom = inset(im, d)
    for c in d['cans']:
        if c['visible_pixels'] < 1:
            continue
        x0, y0, x1, y1 = map(int, c['bbox_amodal'])
        cv2.rectangle(im, (x0, y0), (x1, y1), (255, 0, 255) if c['partial'] else (255, 255, 0), 2)
        for i, (u, v, vis) in enumerate(c['keypoints']):
            if c['pose'] == 'lying' and i > 1:
                break
            if vis == 2:
                cv2.circle(im, (int(u), int(v)), 6, COLS[i % 4], -1)
            elif vis == 1:
                cv2.circle(im, (int(u), int(v)), 6, COLS[i % 4], 2)
        cv2.putText(im, '%s %s %.2fm' % (c['pose'][:5], c['color'], c['dist_cam']),
                    (max(x0, 0), max(y0 - 6, 20)), 0, 0.8, (255, 255, 255), 2)
    im = cv2.resize(im, TILE, interpolation=cv2.INTER_AREA)
    if zoom is not None:
        im[TILE[1] - 180:, TILE[0] - 320:] = zoom
    tag = os.path.basename(d['_img'])[:-4]
    brands = sorted({c['brand'] for c in d['cans'] if c['brand'] != 'none'})
    if brands:
        tag += '  ' + ','.join(brands)
    cv2.rectangle(im, (0, 0), (12 + 9 * len(tag), 22), (0, 0, 0), -1)
    cv2.putText(im, tag, (6, 16), 0, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return im


def sheet(title, tiles, cols=2):
    blank = np.full_like(tiles[0], 40)
    while len(tiles) % cols:
        tiles.append(blank)
    grid = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    head = np.full((40, grid.shape[1], 3), 24, np.uint8)
    cv2.putText(head, title, (10, 28), 0, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    return np.vstack([head, grid])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sim', default=os.path.expanduser('~/can_data/sim'))
    ap.add_argument('--seeds', default='train_s1,train_s2,train_s3,train_s4,train_s5,train_s6')
    ap.add_argument('--out', default='docs/images/sim-review')
    ap.add_argument('--per', type=int, default=8)
    ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--max-kb', type=int, default=390)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    frames = load(a.sim, a.seeds.split(','))
    os.makedirs(a.out, exist_ok=True)
    used, sigs, index = set(), [], []
    for k, (name, pred) in enumerate(strata(), 1):
        ch, ncand = pick(frames, pred, a.per, rng, used, sigs)
        img = sheet('%d. %s  (%d of %d matching frames)' % (k, name, len(ch), ncand), [draw(d) for d in ch])
        fn = os.path.join(a.out, 'sheet%d.jpg' % k)
        for q in (85, 80, 75, 70, 65, 60):
            ok, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, q])
            if len(buf) <= a.max_kb * 1024:
                break
        open(fn, 'wb').write(buf.tobytes())
        index.append((fn, name, [os.path.basename(d['_img'])[:-4] for d in ch], len(buf) // 1024, q))
        print(fn, len(ch), '%d KB q%d' % (len(buf) // 1024, q))
    return index


if __name__ == '__main__':
    main()
