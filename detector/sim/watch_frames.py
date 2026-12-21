"""Live view of sim generation: shows the newest rendered frame (labels drawn) as runs write them.

    python detector/sim/watch_frames.py ~/can_data/sim/train_v2_* [--no-browser]   (globs are re-checked)

Opens in a browser window (detector/webview.py). Keys (also buttons): q quit (or close the window), space pause,
l toggle labels. Same drawing as review_sheets.py.
"""
import glob
import json
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from review_sheets import COLS  # noqa: E402
from webview import WebView  # noqa: E402


def draw(img_path, rec, labels=True):
    im = cv2.imread(img_path)
    if im is None:
        return None
    if labels:
        for c in rec["cans"]:
            x0, y0, x1, y1 = map(int, c["bbox_amodal"])
            cv2.rectangle(im, (x0, y0), (x1, y1), (255, 0, 255) if c["partial"] else (255, 255, 0), 2)
            for i, (u, v, vis) in enumerate(c["keypoints"]):
                if c["pose"] == "lying" and i > 1:
                    break
                if vis:
                    cv2.circle(im, (int(u), int(v)), 6, COLS[i % 4], -1 if vis == 2 else 2)
            cv2.putText(im, "%s %s %.2fm" % (c["pose"][:5], c["color"], c["dist_cam"]),
                        (max(x0, 0), max(y0 - 6, 20)), 0, 0.8, (255, 255, 255), 2)
    return im


def main():
    args = [a for a in sys.argv[1:] if a != "--no-browser"]
    pats = [os.path.expanduser(p) for p in (args or ["~/can_data/sim/*"])]
    with WebView("sim frames", open_browser="--no-browser" not in sys.argv,
                 buttons=[(" ", "pause"), ("l", "labels"), ("q", "quit")]) as view:
        loop(view, pats)


def loop(view, pats):
    shown, paused, labels, last_scan, newest = None, False, True, 0, None
    while True:
        now = time.time()
        if not paused and now - last_scan > 0.4:
            last_scan = now
            cands = []
            for p in pats:
                for d in glob.glob(p):
                    lab = Path(d) / "labels"
                    if lab.is_dir():
                        fs = sorted(lab.glob("*.json"), key=lambda f: f.stat().st_mtime)[-1:]
                        cands += fs
            if cands:
                newest = max(cands, key=lambda f: f.stat().st_mtime)
        if newest is not None and newest != shown:
            try:
                rec = json.loads(newest.read_text())
                im = draw(str(newest.parent.parent / rec["image"]), rec, labels)
            except (json.JSONDecodeError, OSError):
                im = None
            if im is not None:
                tag = f"{newest.parent.parent.name}/{newest.stem}  cans={len(rec['cans'])}"
                cv2.rectangle(im, (0, 0), (14 + 11 * len(tag), 30), (0, 0, 0), -1)
                cv2.putText(im, tag, (8, 22), 0, 0.7, (0, 255, 255), 2, cv2.LINE_AA)
                view.show(im)
                view.status({"frame": tag, "paused": paused, "labels": labels})
                shown = newest
        k = view.wait_key(0.05)
        if k == ord("q") or view.closed:
            break
        if k == ord(" "):
            paused = not paused
        if k == ord("l"):
            labels = not labels
            shown = None


if __name__ == "__main__":
    main()
