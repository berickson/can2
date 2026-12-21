"""Hardware-free check of webview.py: a moving test pattern, then the endpoints, keys, heartbeat and memory.

    ~/can_data/.venv/bin/python detector/webview_test.py            # automatic test (no browser), ~40 s
    ~/can_data/.venv/bin/python detector/webview_test.py --demo     # opens the viewer; q or closing it quits
"""
import argparse
import json
import resource
import sys
import threading
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from webview import KEY_LEFT, WebView, add_args  # noqa: E402

BUTTONS = [(" ", "pause"), ("ArrowLeft", "left"), ("ArrowRight", "right"), ("q", "quit")]


def pattern(i, x):
    img = np.zeros((720, 1280, 3), np.uint8)
    img[:, :, 0] = np.linspace(0, 255, 1280, dtype=np.uint8)[None, :]
    img[:, :, 1] = (i * 3) % 256
    cv2.circle(img, (int(x) % 1280, 360), 60, (255, 255, 255), -1)
    cv2.putText(img, "frame %d" % i, (40, 80), 0, 2, (0, 255, 255), 3)
    return img


def rss_mb():
    for line in open("/proc/self/status"):
        if line.startswith("VmRSS"):
            return int(line.split()[1]) / 1024


def demo(a):
    with WebView.from_args("webview demo", a, buttons=BUTTONS) as v:
        i, x, paused, dx = 0, 0, False, 8
        while not v.closed:
            if not paused:
                i += 1; x += dx
            v.show(pattern(i, x))
            v.status({"frame": i, "paused": paused, "speed": dx, "rss MB": "%.0f" % rss_mb()})
            k = v.wait_key(1 / 15)
            if k == ord(" "):
                paused = not paused
            elif k == KEY_LEFT:
                dx -= 4
            elif k == 65363:
                dx += 4
    print("demo ended cleanly")


def read_frames(url, n):
    """Read n parts of an MJPEG stream; return the JPEG payloads."""
    out = []
    with urllib.request.urlopen(url, timeout=5) as r:
        assert r.headers["Content-Type"].startswith("multipart/x-mixed-replace"), r.headers["Content-Type"]
        while len(out) < n:
            line = r.readline()
            if line.startswith(b"Content-Length:"):
                ln = int(line.split(b":")[1])
                r.readline()
                out.append(r.read(ln))
    return out


def auto(a):
    ok = True

    def check(cond, what):
        nonlocal ok
        ok &= bool(cond)
        print(("PASS " if cond else "FAIL ") + what, flush=True)

    v = WebView("webview test", port=a.port, open_browser=False, buttons=BUTTONS)
    base = "http://127.0.0.1:%d" % v.port
    stop = threading.Event()

    def producer():
        i = 0
        while not stop.is_set():
            i += 1
            v.show(pattern(i, i * 8))
            v.status({"frame": i})
            time.sleep(1 / 15)
    threading.Thread(target=producer, daemon=True).start()

    html = urllib.request.urlopen(base + "/", timeout=5).read().decode()
    check("<img" in html and "/stream" in html and "webview test" in html, "GET / serves the page")
    check(not v.closed, "not closed before any page connects")
    frames = read_frames(base + "/stream", 3)
    check(all(f[:2] == b"\xff\xd8" and f[-2:] == b"\xff\xd9" for f in frames), "/stream gives JPEG frames")
    img = cv2.imdecode(np.frombuffer(frames[-1], np.uint8), cv2.IMREAD_COLOR)
    check(img is not None and img.shape == (720, 1280, 3), "frame decodes to 1280x720")
    st = json.loads(urllib.request.urlopen(base + "/status", timeout=5).read())
    check(int(st["status"]["frame"]) > 0, "/status gives the status dict")

    # a page: hold /events open (the heartbeat), send keys
    ev = urllib.request.urlopen(base + "/events", timeout=5)
    line = ev.readline()
    check(line.startswith(b"data: ") and "frame" in json.loads(line[6:])["status"], "/events streams status")
    for k in ("t", "ArrowLeft", " ", "Shift"):
        urllib.request.urlopen(urllib.request.Request(base + "/key", data=k.encode(), method="POST"), timeout=5)
    got = [v.wait_key(0.5) for _ in range(4)]
    check(got == [ord("t"), KEY_LEFT, 32, None], "keys arrive as waitKeyEx codes: %s" % got)

    # memory flat while streaming at 15 fps (one reader) for 30 s
    rd_stop = threading.Event()
    count = [0]

    def reader():
        with urllib.request.urlopen(base + "/stream", timeout=5) as r:
            while not rd_stop.is_set():
                line = r.readline()
                if line.startswith(b"Content-Length:"):
                    r.readline(); r.read(int(line.split(b":")[1])); count[0] += 1
    threading.Thread(target=reader, daemon=True).start()
    time.sleep(3)
    m0 = rss_mb(); t0 = time.monotonic(); c0 = count[0]
    samples = []
    while time.monotonic() - t0 < a.mem_s:
        time.sleep(5)
        samples.append(round(rss_mb(), 1))
        ev.readline()  # keep reading the heartbeat stream like a page would
    fps = (count[0] - c0) / (time.monotonic() - t0)
    print("RSS MB start %.1f, every 5 s: %s; stream %.1f fps; peak RSS %.0f MB" % (
        m0, samples, fps, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024))
    check(max(samples) - m0 < 15, "memory flat over %d s (growth %.1f MB)" % (a.mem_s, max(samples) - m0))
    check(fps > 12, "stream keeps up (%.1f fps)" % fps)
    rd_stop.set()

    check(not v.closed, "open while a page is connected")
    ev.close()  # the page goes away
    time.sleep(1.0)
    check(not v.closed, "still open 1 s after the page left (grace for reloads)")
    time.sleep(2.5)
    check(v.closed, "closed ~2 s after the last page left")
    stop.set()
    v.close()

    # q in the page closes it
    v2 = WebView("webview test 2", port=a.port, open_browser=False)
    urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:%d/key" % v2.port, data=b"q", method="POST"), timeout=5)
    check(v2.closed and v2.poll_key() == ord("q"), "q closes it and is also returned by poll_key")
    # port busy -> next one
    v3 = WebView("webview test 3", port=v2.port, open_browser=False)
    check(v3.port != v2.port, "busy port -> next free one (%d -> %d)" % (v2.port, v3.port))
    v2.close(); v3.close()
    t = time.monotonic()
    while threading.active_count() > 3 and time.monotonic() - t < 3:
        time.sleep(0.1)
    print("threads left:", [th.name for th in threading.enumerate()])
    print("ALL PASS" if ok else "SOME FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--mem-s", type=int, default=30)
    add_args(ap)
    a = ap.parse_args()
    if a.demo:
        demo(a)
    else:
        a.port = a.port if a.port != 8080 else 8090
        sys.exit(auto(a))
