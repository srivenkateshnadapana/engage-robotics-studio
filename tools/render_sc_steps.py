#!/usr/bin/env python3
"""
Ultra-fast single-browser batch renderer for ALL 380 progressive Smart Circuit 3D step PNGs!
Loads smart_circuit_studio.html ONCE, keeps all 21 GLBs cached in memory, keeps the camera
locked per activity so students watch each part snap into place step-by-step (previous parts
dimmed, active step highlighted in #0B70B8 — identical to clicking Step 1..N in the Studio!).

Outputs: D:/RoboticsStudio/products/smart_circuit/<id>/renders/step_<k>.png (640x380 crisp PNG)
"""

import base64
import functools
import http.server
import json
import socketserver
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

WS = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
SC_PROD = Path(r"D:\RoboticsStudio\products\smart_circuit")
sys.path.insert(0, str(WS / "tools"))
from cdp_capture import CHROME, SimpleWS  # noqa: E402


class QuietServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    def handle_error(self, *a): pass


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def ev_async(ws, expr):
    r = ws.call("Runtime.evaluate", {"expression": expr, "awaitPromise": True, "returnByValue": True})
    if "exceptionDetails" in r:
        raise RuntimeError(f"JS error: {r['exceptionDetails']}")
    return r.get("result", {}).get("value")


def main():
    raw = (WS / "sc_activities_data.js").read_text(encoding="utf-8")
    acts = json.loads(raw[raw.index("["):raw.rindex("]") + 1])
    port = 8861
    srv = QuietServer(("127.0.0.1", port), functools.partial(QuietHandler, directory=str(WS)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.3)

    debug_port = 9271
    proc = subprocess.Popen(
        [
            CHROME, "--headless=new", "--no-sandbox", "--disable-gpu-sandbox",
            "--enable-webgl", "--use-gl=angle", "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist",
            f"--remote-debugging-port={debug_port}",
            "--window-size=640,380", "about:blank",
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    t0 = time.time()
    total_saved = 0
    try:
        target_ws = None
        for _ in range(50):
            try:
                data = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{debug_port}/json/list", timeout=2).read().decode())
                pages = [x for x in data if x.get("type") == "page" and x.get("webSocketDebuggerUrl")]
                if pages:
                    target_ws = pages[0]["webSocketDebuggerUrl"]
                    break
            except Exception:
                time.sleep(0.2)
        ws = SimpleWS(target_ws, timeout=60)
        ws.call("Page.enable")
        ws.call("Runtime.enable")
        ws.call("Emulation.setDeviceMetricsOverride", {"width": 640, "height": 380, "deviceScaleFactor": 1, "mobile": False})
        ws.call("Page.navigate", {"url": f"http://127.0.0.1:{port}/smart_circuit_studio.html?capture=1&clean=1&view=activity&num=1&angle=iso"})

        # Wait for initial scene + API ready
        deadline = time.time() + 20.0
        while time.time() < deadline:
            if ev_async(ws, "Boolean(window.__SC_CAPTURE_API && document.body.dataset.scReady === '1')"):
                break
            time.sleep(0.2)

        for a in acts:
            rdir = SC_PROD / a["id"] / "renders"
            rdir.mkdir(parents=True, exist_ok=True)
            # Clear stale higher-numbered step PNGs from earlier layouts
            n_steps = len(a["steps"])
            for old in rdir.glob("step_*.png"):
                try:
                    k = int(old.stem.split("_")[1])
                    if k > n_steps:
                        old.unlink()
                except Exception:
                    pass
            max_s = ev_async(ws, f"window.__SC_CAPTURE_API.openActivity({a['num']}, 'iso')")
            for k in range(1, max_s + 1):
                data_url = ev_async(ws, f"window.__SC_CAPTURE_API.snapStep({k})")
                if not data_url or "," not in data_url:
                    raise RuntimeError(f"Empty capture for #{a['num']} step {k}")
                (rdir / f"step_{k}.png").write_bytes(base64.b64decode(data_url.split(",", 1)[1]))
                total_saved += 1
            if a["num"] % 10 == 0 or a["num"] == 1:
                print(f"  [OK] Rendered through #{a['num']:02d} ({total_saved} step PNGs, {time.time()-t0:.1f}s)")

        print(f"\nDONE: Rendered {total_saved} progressive Smart Circuit 3D step PNGs across 50 activities in {time.time()-t0:.1f}s!")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
