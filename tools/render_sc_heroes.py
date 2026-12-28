#!/usr/bin/env python3
"""
Deterministic batch 3D hero renderer for all 50 Smart Circuit activities.
Uses tools/cdp_capture.py (ONE Chrome instance + dataset.scReady polling -> 0 blank frames!).
Outputs: D:/RoboticsStudio/products/smart_circuit/<id>/renders/hero.png
"""

import functools
import http.server
import json
import socketserver
import sys
import threading
import time
from pathlib import Path

WS = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
DR = Path(r"D:\RoboticsStudio")
SC_PROD = DR / "products" / "smart_circuit"
sys.path.insert(0, str(WS / "tools"))
from cdp_capture import capture_batch  # noqa: E402


class QuietServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    def handle_error(self, *a): pass


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def main():
    force = "--force" in sys.argv
    raw = (WS / "sc_activities_data.js").read_text(encoding="utf-8")
    acts = json.loads(raw[raw.index("["):raw.rindex("]") + 1])
    port = 8841
    srv = QuietServer(("127.0.0.1", port), functools.partial(QuietHandler, directory=str(WS)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.3)

    jobs = []
    for a in acts:
        out = SC_PROD / a["id"] / "renders" / "hero.png"
        if not force and out.exists() and out.stat().st_size > 150000:
            continue
        url = f"http://127.0.0.1:{port}/smart_circuit_studio.html?capture=1&clean=1&view=activity&num={a['num']}&angle=iso"
        jobs.append((url, out, "document.body.dataset.scReady === '1'", 0.12))

    try:
        if not jobs:
            print("All 50 Smart Circuit 3D hero PNGs already rendered.")
            return
        print(f"Rendering {len(jobs)} Smart Circuit 3D hero PNGs deterministically via CDP...")
        t0 = time.time()
        res = capture_batch(jobs, width=960, height=580, debug_port=9234)
        ok = sum(1 for _, sz in res if sz > 120000)
        small = [(n, s) for n, s in res if s <= 120000]
        print(f"DONE in {time.time() - t0:.1f}s -> {ok}/{len(res)} crisp PNGs (small={len(small)})")
        if small:
            print("Small files:", small[:10])
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
