"""`tsb preview` — live-reloading slide preview in Google Chrome.

Pipeline:
  watch the workspace (*.typ + assets) for changes
  on change -> full `typst compile` to SVG-per-page into a temp dir, then
               atomically swap it in (keeps the last good deck on a compile error)
  stdlib HTTP server -> index.html + /pages.json + SSE /events + the SVGs
  browser -> EventSource('/events') reloads pages on each successful compile

We run our own full compile (not `typst watch`) because watch exports pages
incrementally — unchanged pages keep old mtimes and removed pages leave orphan
files, which makes "which pages are current?" ambiguous. A clean full compile
(~100-150ms for a deck) writes exactly the current page set every time.

Designed to be launched with run_in_background and left running for the whole
authoring session.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .platform import have, open_in_chrome
from .util import ensure_dir, natural_key, slides_dir

# Shared state across handler threads.
_STATE = {"gen": 0, "error": ""}
_SVG_DIR = ""
_WORK = ""
_DECK = "deck.typ"


def _current_pages() -> list[str]:
    try:
        files = [f for f in os.listdir(_SVG_DIR) if f.endswith(".svg")]
    except FileNotFoundError:
        return []
    return sorted(files, key=natural_key)


def _watch_targets() -> dict[str, float]:
    """mtimes of every file that should trigger a recompile."""
    sig: dict[str, float] = {}
    for root, _dirs, names in os.walk(_WORK):
        # ignore generated output
        if (os.sep + "build" + os.sep) in (root + os.sep):
            continue
        for n in names:
            if n.endswith(".typ") or root.endswith("assets"):
                p = os.path.join(root, n)
                try:
                    sig[p] = os.path.getmtime(p)
                except OSError:
                    pass
    # include images dropped in assets/
    return sig


def _compile() -> tuple[bool, str]:
    """Full compile into a temp dir; on success, atomically replace _SVG_DIR."""
    tmp = os.path.join(_WORK, "build", ".svg_tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    ensure_dir(tmp)
    out_pattern = os.path.join("build", ".svg_tmp", "page-{p}.svg")
    r = subprocess.run(
        ["typst", "compile", "--root", ".", _DECK, out_pattern],
        cwd=_WORK, capture_output=True, text=True,
    )
    if r.returncode != 0:
        shutil.rmtree(tmp, ignore_errors=True)
        return False, (r.stderr or r.stdout)
    # Swap: clear svg dir, move fresh pages in.
    ensure_dir(_SVG_DIR)
    for f in os.listdir(_SVG_DIR):
        if f.endswith(".svg"):
            try:
                os.remove(os.path.join(_SVG_DIR, f))
            except OSError:
                pass
    for f in os.listdir(tmp):
        shutil.move(os.path.join(tmp, f), os.path.join(_SVG_DIR, f))
    shutil.rmtree(tmp, ignore_errors=True)
    return True, ""


def _watch_loop():
    last_sig = None
    while True:
        sig = _watch_targets()
        if sig != last_sig:
            last_sig = sig
            time.sleep(0.2)  # debounce: let editors finish writing
            ok, err = _compile()
            if ok:
                _STATE["error"] = ""
                _STATE["gen"] += 1
                sys.stdout.write(f"[tsb] recompiled ok (gen {_STATE['gen']}, "
                                 f"{len(_current_pages())} pages)\n")
            else:
                _STATE["error"] = err
                _STATE["gen"] += 1  # notify browser to show the error banner
                sys.stdout.write("[tsb] compile error:\n" + err + "\n")
            sys.stdout.flush()
        time.sleep(0.4)


INDEX_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>typst-slide-builder · preview</title>
<style>
  :root { color-scheme: dark; }
  body { margin: 0; background: #14161a; font-family: -apple-system, system-ui, sans-serif; }
  header {
    position: sticky; top: 0; z-index: 10; display: flex; align-items: center; gap: 12px;
    padding: 8px 16px; background: #1d2026; border-bottom: 1px solid #2a2e36;
    color: #cdd2db; font-size: 13px;
  }
  header .dot { width: 9px; height: 9px; border-radius: 50%; background: #3ad07a; box-shadow: 0 0 8px #3ad07a; }
  header .spacer { flex: 1; }
  header kbd { background:#2a2e36; border-radius:4px; padding:1px 6px; font-size:11px; }
  #deck { max-width: 1100px; margin: 0 auto; padding: 24px 16px 80px; }
  .slide { background:#fff; border-radius:8px; margin:0 0 22px; box-shadow:0 6px 24px rgba(0,0,0,.45); overflow:hidden; }
  .slide img { display:block; width:100%; height:auto; }
  .empty { color:#8a909c; text-align:center; padding:80px 0; }
  #err { display:none; white-space:pre-wrap; font-family:ui-monospace,Menlo,monospace; font-size:12px;
         color:#ffb4a3; background:#2a1a1a; border:1px solid #5a2d2d; border-radius:8px;
         max-width:1100px; margin:16px auto; padding:14px 16px; }
  .flash { animation: flash .5s ease; }
  @keyframes flash { from { box-shadow:0 0 0 3px #3ad07a; } to { box-shadow:0 6px 24px rgba(0,0,0,.45);} }
</style>
</head>
<body>
<header>
  <span class="dot" id="dot"></span>
  <strong>typst-slide-builder</strong>
  <span id="status">live preview</span>
  <span class="spacer"></span>
  <span id="count"></span>
  <span style="margin-left:12px">auto-reloads on save · <kbd>tsb pdf</kbd> to export</span>
</header>
<pre id="err"></pre>
<div id="deck"><div class="empty">Waiting for first compile…</div></div>
<script>
async function render() {
  const r = await fetch('/pages.json?_=' + Date.now());
  const data = await r.json();
  const deck = document.getElementById('deck');
  const err = document.getElementById('err');
  if (data.error) { err.style.display='block'; err.textContent = data.error; }
  else { err.style.display='none'; }
  document.getElementById('count').textContent = data.pages.length + ' slide' + (data.pages.length===1?'':'s');
  if (!data.pages.length) {
    deck.innerHTML = '<div class="empty">' + (data.error ? 'Compile error — see above.' : 'No pages yet.') + '</div>';
    return;
  }
  deck.innerHTML = '';
  for (const p of data.pages) {
    const wrap = document.createElement('div');
    wrap.className = 'slide flash';
    const img = document.createElement('img');
    img.src = '/svg/' + p + '?v=' + data.gen;
    wrap.appendChild(img);
    deck.appendChild(wrap);
  }
}
function setLive(on){ document.getElementById('dot').style.background = on?'#3ad07a':'#d0563a';
  document.getElementById('status').textContent = on?'live preview':'reconnecting…'; }
const es = new EventSource('/events');
es.onmessage = () => render();
es.onopen = () => setLive(true);
es.onerror = () => setLive(false);
render();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *_a):
        pass

    def _send(self, code, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self._send(200, INDEX_HTML.encode(), "text/html; charset=utf-8")
            return
        if path == "/pages.json":
            payload = json.dumps({
                "gen": _STATE["gen"], "pages": _current_pages(), "error": _STATE["error"],
            }).encode()
            self._send(200, payload, "application/json")
            return
        if path == "/events":
            self._serve_events()
            return
        if path.startswith("/svg/"):
            name = os.path.basename(path[len("/svg/"):])
            fp = os.path.join(_SVG_DIR, name)
            if name.endswith(".svg") and os.path.exists(fp):
                with open(fp, "rb") as fh:
                    self._send(200, fh.read(), "image/svg+xml")
            else:
                self._send(404, b"not found", "text/plain")
            return
        self._send(404, b"not found", "text/plain")

    def _serve_events(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        last = -1
        try:
            while True:
                gen = _STATE["gen"]
                if gen != last:
                    last = gen
                    self.wfile.write(f"data: {gen}\n\n".encode())
                else:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
                time.sleep(0.5)
        except (BrokenPipeError, ConnectionResetError):
            return


def run(args) -> int:
    global _SVG_DIR, _WORK, _DECK
    if not have("typst"):
        print("error: `typst` not found on PATH. Install: brew install typst", file=sys.stderr)
        return 1

    _WORK = slides_dir(args.dir)
    _DECK = args.deck
    deck = os.path.join(_WORK, _DECK)
    if not os.path.exists(deck):
        print(f"error: deck not found: {deck}\n  Run `tsb init` first.", file=sys.stderr)
        return 1

    _SVG_DIR = ensure_dir(os.path.join(_WORK, "build", "svg"))
    for f in os.listdir(_SVG_DIR):
        if f.endswith(".svg"):
            try:
                os.remove(os.path.join(_SVG_DIR, f))
            except OSError:
                pass

    # Initial compile so the first page load isn't empty.
    ok, err = _compile()
    if ok:
        _STATE["gen"] = 1
    else:
        _STATE["error"] = err
        sys.stdout.write("[tsb] initial compile error:\n" + err + "\n")

    threading.Thread(target=_watch_loop, daemon=True).start()

    httpd = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Live preview: {url}")
    print(f"Watching: {deck} (+ theme.typ, diagrams.typ, assets/)")
    print("Edit the deck and the browser reloads automatically. Ctrl-C to stop.")
    if not args.no_open:
        threading.Timer(0.8, lambda: open_in_chrome(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping preview.")
    finally:
        httpd.server_close()
    return 0
