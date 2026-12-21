"""Browser viewer for the live tools: replaces cv2.imshow / cv2.waitKeyEx (standard library only).

    view = WebView("track can", buttons=[("t", "track on/off"), ("q", "quit")])
    while not view.closed:
        view.show(img_bgr)                 # newest frame only, served as MJPEG at /stream
        view.status({"nn fps": "14.9"})    # side panel readouts
        k = view.wait_key(0.005)           # like cv2.waitKeyEx(5): next key code or None
    view.close()                           # or use it as a context manager

Keys come back as the codes cv2.waitKeyEx gives on Linux: ord(char) for printable keys, 65361-65364 for the
arrows (KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN), 27 Esc, 13 Enter. Ctrl/Alt combos stay with the browser.

.closed turns True when the quit key (q) is pressed in the page, or when the last page has been gone ~2 s after
one had connected (closing the tab or window ends the script). Before the first page connects it stays False.

Opens a Chrome/Chromium app window (no tabs or address bar) if one is installed, else the default browser.
--no-browser just prints the URLs (localhost and the LAN address) for viewing from another machine or a phone.
The server listens on 0.0.0.0, port 8080 or the next free one.
"""
import collections
import json
import shutil
import socket
import subprocess
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import cv2

KEY_LEFT, KEY_UP, KEY_RIGHT, KEY_DOWN = 65361, 65362, 65363, 65364
NAMED = {"ArrowLeft": KEY_LEFT, "ArrowUp": KEY_UP, "ArrowRight": KEY_RIGHT, "ArrowDown": KEY_DOWN,
         "Escape": 27, "Enter": 13, "Backspace": 8, "Tab": 9, "Delete": 65535}
GONE_S = 2.0  # page gone this long (after one had connected) -> closed
BOUNDARY = "frame"


def key_code(name):
    """Browser KeyboardEvent.key -> cv2.waitKeyEx code, or None for keys we don't forward."""
    if name in NAMED:
        return NAMED[name]
    if len(name) == 1:
        return ord(name)
    return None


def add_args(ap):
    """Add --no-browser and --port to an argparse parser."""
    ap.add_argument("--no-browser", action="store_true", help="don't open a browser; print the viewer URL")
    ap.add_argument("--port", type=int, default=8080, help="viewer port (the next free one if busy)")


def lan_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))  # no packet is sent; just picks the outgoing interface
            return s.getsockname()[0]
    except OSError:
        return None


def open_app_window(url):
    """Chrome/Chromium --app window if available, else the default browser. Never blocks."""
    for exe in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        path = shutil.which(exe)
        if path:
            try:
                subprocess.Popen([path, "--app=" + url, "--window-size=1600,900"], stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                return exe
            except OSError:
                pass
    webbrowser.open(url)
    return "webbrowser"


class WebView:
    def __init__(self, title, port=8080, open_browser=True, buttons=(), quit_key="q", jpeg_quality=80,
                 help_key="h"):
        """buttons: (key, label) pairs shown as on-screen buttons; key is a browser key name
        ("t", " ", "ArrowLeft", ...). help_key toggles the button panel in the page (it is still forwarded)."""
        self.title, self.buttons, self.quality = title, list(buttons), jpeg_quality
        self.quit_code = None if quit_key is None else key_code(quit_key)
        self.help_key = help_key
        self._cv = threading.Condition()
        self._raw, self._raw_id = None, 0          # newest frame from show()
        self._jpeg, self._jpeg_id = None, 0        # newest encoded frame
        self._status, self._status_id = {}, 0
        self._keys = collections.deque(maxlen=64)
        self._quit, self._stopping = False, False
        self._pages, self._ever, self._gone_t = 0, False, 0.0
        self._streams = 0
        self._t0 = time.monotonic()
        self._warned = False
        self._server = self._bind(port)
        self.port = self._server.server_address[1]
        self.url = "http://localhost:%d" % self.port
        threading.Thread(target=self._server.serve_forever, kwargs={"poll_interval": 0.2},
                         name="webview-http", daemon=True).start()
        threading.Thread(target=self._encoder, name="webview-jpeg", daemon=True).start()
        lan = lan_address()
        print("viewer: %s%s" % (self.url, "   (LAN: http://%s:%d)" % (lan, self.port) if lan else ""), flush=True)
        self.open_browser = open_browser
        if open_browser:
            how = open_app_window(self.url)
            print("viewer: opened with", how, "- press q in the page or close it to quit", flush=True)

    @classmethod
    def from_args(cls, title, a, **kw):
        """Build from argparse args that went through add_args()."""
        return cls(title, port=a.port, open_browser=not a.no_browser, **kw)

    # ---------------------------------------------------------------- server
    def _bind(self, port):
        view = self

        class Handler(_Handler):
            pass
        Handler.view = view
        last = None
        for p in range(port, port + 10):
            try:
                srv = ThreadingHTTPServer(("0.0.0.0", p), Handler)
                srv.daemon_threads = True
                return srv
            except OSError as e:
                last = e
        raise OSError("no free port in %d-%d: %s" % (port, port + 9, last))

    def _encoder(self):
        """Encode the newest frame, only while a stream is open. Older frames are simply overwritten."""
        done = 0
        while True:
            with self._cv:
                self._cv.wait_for(lambda: self._stopping or (self._raw_id != done and self._streams > 0))
                if self._stopping:
                    return
                img, done = self._raw, self._raw_id
            ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, self.quality])
            if ok:
                with self._cv:
                    self._jpeg, self._jpeg_id = buf.tobytes(), self._jpeg_id + 1
                    self._cv.notify_all()

    # ---------------------------------------------------------------- API
    def show(self, img_bgr):
        """Display this frame (copied, so the caller may reuse the array)."""
        with self._cv:
            self._raw, self._raw_id = img_bgr.copy(), self._raw_id + 1
            self._cv.notify_all()

    def status(self, d):
        """Side-panel readouts: {label: value}; values are shown with str()."""
        d = {str(k): str(v) for k, v in d.items()}
        with self._cv:
            if d != self._status:
                self._status, self._status_id = d, self._status_id + 1
                self._cv.notify_all()

    def poll_key(self):
        """Next key or button press from the page as a cv2.waitKeyEx code, or None."""
        self._check_start()
        with self._cv:
            return self._keys.popleft() if self._keys else None

    def wait_key(self, timeout=0.005):
        """Like cv2.waitKeyEx(ms) but in seconds: wait up to timeout for a key; the code or None."""
        self._check_start()
        with self._cv:
            self._cv.wait_for(lambda: self._keys or self._stopping, timeout)
            return self._keys.popleft() if self._keys else None

    @property
    def closed(self):
        with self._cv:
            if self._quit or self._stopping:
                return True
            return self._ever and self._pages == 0 and time.monotonic() - self._gone_t > GONE_S

    def close(self):
        with self._cv:
            if self._stopping:
                return
            self._stopping = True
            self._cv.notify_all()
        self._server.shutdown()
        self._server.server_close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def _check_start(self):
        if not self._warned and not self._ever and time.monotonic() - self._t0 > 15:
            self._warned = True
            print("viewer: no page has connected yet; open %s" % self.url, flush=True)

    def _key(self, name):
        code = key_code(name)
        if code is None:
            return
        with self._cv:
            self._keys.append(code)
            if code == self.quit_code:
                self._quit = True
            self._cv.notify_all()


class _Handler(BaseHTTPRequestHandler):
    view = None
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        v = self.view
        path = self.path.split("?")[0]
        if path == "/":
            self._send(200, page(v).encode(), "text/html; charset=utf-8")
        elif path == "/stream":
            self._stream(v)
        elif path == "/events":
            self._events(v)
        elif path == "/status":
            with v._cv:
                body = json.dumps({"status": v._status, "quit": v._quit}).encode()
            self._send(200, body, "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        v = self.view
        if self.path.split("?")[0] != "/key":
            self._send(404, b"not found", "text/plain")
            return
        n = int(self.headers.get("Content-Length") or 0)
        v._key(self.rfile.read(min(n, 64)).decode("utf-8", "replace"))
        self._send(204, b"", "text/plain")

    def _stream(self, v):
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=" + BOUNDARY)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with v._cv:
            v._streams += 1
            v._cv.notify_all()
        sent = 0
        try:
            while True:
                with v._cv:
                    v._cv.wait_for(lambda: v._stopping or (v._jpeg is not None and v._jpeg_id != sent), 1.0)
                    if v._stopping:
                        return
                    if v._jpeg is None or v._jpeg_id == sent:
                        continue
                    jpg, sent = v._jpeg, v._jpeg_id
                self.wfile.write(b"--%s\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n"
                                 % (BOUNDARY.encode(), len(jpg)))
                self.wfile.write(jpg)
                self.wfile.write(b"\r\n")
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, TimeoutError, OSError):
            pass
        finally:
            with v._cv:
                v._streams -= 1

    def _events(self, v):
        """Server-sent events: status updates. An open connection is the page's heartbeat."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        with v._cv:
            v._pages += 1
            v._ever = True
        sent, last = -1, 0.0
        try:
            while True:
                with v._cv:
                    v._cv.wait_for(lambda: v._stopping or v._quit or v._status_id != sent, 0.3)
                    msg = {"status": v._status, "quit": v._quit or v._stopping}
                    changed = v._status_id != sent or msg["quit"]
                    sent = v._status_id
                now = time.monotonic()
                if changed or now - last > 0.3:  # keepalive: a closed page shows up as a failed write
                    self.wfile.write(b"data: " + json.dumps(msg).encode() + b"\n\n")
                    self.wfile.flush()
                    last = now
                if msg["quit"]:
                    return
        except (BrokenPipeError, ConnectionResetError, TimeoutError, OSError):
            pass
        finally:
            with v._cv:
                v._pages -= 1
                v._gone_t = time.monotonic()


def _label(key):
    return {" ": "space", "ArrowLeft": "\u2190", "ArrowRight": "\u2192", "ArrowUp": "\u2191",
            "ArrowDown": "\u2193", "Escape": "Esc"}.get(key, key)


def page(v):
    btns = "".join('<button data-k="%s"><b>%s</b> %s</button>' % (_esc(k), _esc(_label(k)), _esc(t))
                   for k, t in v.buttons)
    return PAGE.replace("__TITLE__", _esc(v.title)).replace("__BUTTONS__", btns).replace(
        "__HELP__", json.dumps(v.help_key or ""))


def _esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


PAGE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
 html, body { margin: 0; height: 100%; background: #111; color: #ddd; font: 14px system-ui, sans-serif; overflow: hidden; }
 #wrap { display: flex; height: 100%; }
 #video { flex: 1; display: flex; align-items: center; justify-content: center; min-width: 0; background: #000; }
 #video img { max-width: 100%; max-height: 100%; object-fit: contain; }
 #side { width: 320px; padding: 10px; box-sizing: border-box; overflow-y: auto; border-left: 1px solid #333; }
 h1 { font-size: 15px; margin: 0 0 8px; color: #fff; }
 table { border-collapse: collapse; width: 100%; margin-bottom: 12px; }
 td { padding: 2px 4px; vertical-align: top; font-variant-numeric: tabular-nums; }
 td.k { color: #888; white-space: nowrap; width: 1%; padding-right: 12px; }
 td.v { color: #eee; word-break: break-word; }
 #btns button { display: block; width: 100%; text-align: left; margin: 3px 0; padding: 5px 8px; background: #222;
   color: #ddd; border: 1px solid #444; border-radius: 4px; font: inherit; cursor: pointer; }
 #btns button:hover { background: #2c2c2c; } #btns button:active { background: #3a3a3a; }
 #btns b { display: inline-block; min-width: 46px; color: #fc6; }
 #msg { position: fixed; top: 0; left: 0; right: 320px; padding: 6px 10px; background: #a22; color: #fff; display: none; }
 #hint { color: #666; font-size: 12px; margin-top: 10px; }
 @media (max-width: 800px) { #wrap { flex-direction: column; } #side { width: 100%; height: 45%; border: 0; } #msg { right: 0; } }
</style></head><body>
<div id="wrap">
 <div id="video"><img id="img" src="/stream" alt=""></div>
 <div id="side"><h1>__TITLE__</h1><table id="st"></table><div id="btns">__BUTTONS__</div>
 <div id="hint">keys work anywhere in this window</div></div>
</div>
<div id="msg"></div>
<script>
const HELP = __HELP__;
const msg = document.getElementById('msg');
function say(t) { msg.textContent = t; msg.style.display = t ? 'block' : 'none'; }
function send(k) { fetch('/key', {method: 'POST', body: k}).catch(() => {}); }
document.querySelectorAll('#btns button').forEach(b => b.addEventListener('click', e => { send(b.dataset.k); b.blur(); }));
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.altKey || e.metaKey) return;
  const k = e.key;
  if (k.length !== 1 && !k.startsWith('Arrow') && !['Escape', 'Enter', 'Backspace', 'Tab', 'Delete'].includes(k)) return;
  e.preventDefault();
  if (HELP && k === HELP) { const b = document.getElementById('btns'); b.style.display = b.style.display === 'none' ? '' : 'none'; }
  send(k);
});
let ended = false, lost = false;
const st = document.getElementById('st');
const es = new EventSource('/events');
es.onopen = () => {
  if (ended) return;
  say('');
  if (lost) document.getElementById('img').src = '/stream?' + Date.now();  // script restarted: new stream
  lost = false;
};
es.onmessage = ev => {
  const m = JSON.parse(ev.data);
  st.replaceChildren(...Object.entries(m.status).map(([k, v]) => {
    const tr = document.createElement('tr'), a = document.createElement('td'), b = document.createElement('td');
    a.className = 'k'; b.className = 'v'; a.textContent = k; b.textContent = v; tr.append(a, b); return tr; }));
  if (m.quit) { ended = true; es.close(); say('stopped - you can close this window'); setTimeout(() => window.close(), 300); }
};
es.onerror = () => { if (!ended) { lost = true; say('script not running (waiting to reconnect)'); } };
</script></body></html>
"""
