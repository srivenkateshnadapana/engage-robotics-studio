#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Robotics Studio Local Server & REST API

Serves the workspace cleanly on http://127.0.0.1:8765 (avoiding file:/// CORS issues)
AND provides real local API endpoints:
  GET  /api/health       -> server + data root + Python/Typst status
  GET  /api/catalog      -> latest catalog_index.json
  GET  /api/curriculum   -> D:/RoboticsStudio/curriculum/grades_1_to_10.json
  POST /api/curriculum   -> backs up & saves updated grades_1_to_10.json directly to D:
  GET  /api/layout       -> latest live sandbox <-> 3D studio layout
  POST /api/layout       -> saves live sandbox layout to D:/RoboticsStudio/cache/live_layout.json
  POST /api/scan         -> runs tools/scan-assets.ps1 and returns fresh summary
  POST /api/upload-photo -> saves base64 component photo directly into D:/RoboticsStudio/components/<cat>/<id>/photos/
  POST /api/build-manuals-> triggers Smart Circuit manual publisher in background
"""

import base64
import functools
import http.server
import json
import mimetypes
import re
import shutil
import socketserver
import subprocess
import sys
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

WORKSPACE = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
DATA_ROOT = Path(r"D:\RoboticsStudio")
CURR_FILE = DATA_ROOT / "curriculum" / "grades_1_to_10.json"
BACKUP_DIR = DATA_ROOT / "cache" / "backups"
LIVE_LAYOUT_FILE = DATA_ROOT / "cache" / "live_layout.json"
CATALOG_FILE = DATA_ROOT / "catalog_index.json"
DEFAULT_PORT = 8765

build_state = {"running": False, "last_status": "idle", "last_log": "", "updated_at": None}
_lock = threading.Lock()


def _safe_slug(s):
    return re.sub(r"[^a-zA-Z0-9_-]", "", str(s or ""))[:64]


def _run_manuals_bg(target):
    with _lock:
        build_state.update({"running": True, "last_status": "running", "last_log": f"Starting {target} manual build...", "updated_at": datetime.now().isoformat(timespec="seconds")})
    try:
        script_map = {
            "combined_books": "generate_combined_manuals.py",
            "smart_circuit": "generate_sc_manuals.py",
            "straws_sticks": "generate_manuals.py",
        }
        script = WORKSPACE / "tools" / script_map.get(target, "generate_combined_manuals.py")
        if not script.exists():
            raise FileNotFoundError(str(script))
        p = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=300)
        ok = p.returncode == 0
        tail = ((p.stdout or "") + "\n" + (p.stderr or "")).strip()[-1800:]
        with _lock:
            build_state.update({"running": False, "last_status": "ok" if ok else "error", "last_log": tail, "updated_at": datetime.now().isoformat(timespec="seconds")})
    except Exception as exc:
        with _lock:
            build_state.update({"running": False, "last_status": "error", "last_log": str(exc), "updated_at": datetime.now().isoformat(timespec="seconds")})


class StudioHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        path = urlparse(self.path).path.lower()
        if path == "/" or path.endswith((".html", ".css", ".js", ".svg", ".json")):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
        super().end_headers()

    def _send_json(self, code, payload):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self):
        ln = int(self.headers.get("Content-Length", "0") or 0)
        if ln <= 0 or ln > 25 * 1024 * 1024:
            return None
        return json.loads(self.rfile.read(ln).decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health":
            typst_ver = "missing"
            try:
                tp = subprocess.run(["typst", "--version"], capture_output=True, text=True, timeout=5)
                typst_ver = tp.stdout.strip() or typst_ver
            except Exception:
                pass
            return self._send_json(200, {
                "ok": True,
                "brand": "ENGAGE — THE YOUNGAGE",
                "data_root_exists": DATA_ROOT.exists(),
                "python": sys.version.split()[0],
                "typst": typst_ver,
                "build_state": build_state,
            })
        if path == "/api/catalog":
            if CATALOG_FILE.exists():
                return self._send_json(200, json.loads(CATALOG_FILE.read_text(encoding="utf-8")))
            return self._send_json(404, {"error": "catalog_index.json not found"})
        if path == "/api/curriculum":
            if CURR_FILE.exists():
                return self._send_json(200, json.loads(CURR_FILE.read_text(encoding="utf-8")))
            return self._send_json(404, {"error": "grades_1_to_10.json not found"})
        if path == "/api/layout":
            if LIVE_LAYOUT_FILE.exists():
                return self._send_json(200, json.loads(LIVE_LAYOUT_FILE.read_text(encoding="utf-8")))
            return self._send_json(200, {"layout": None})
        if path == "/api/build-status":
            return self._send_json(200, build_state)
        if path == "/":
            self.path = "/dashboard.html"
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            if path == "/api/curriculum":
                data = self._read_json()
                if not isinstance(data, dict) or not isinstance(data.get("grades"), list):
                    return self._send_json(400, {"error": "Expected JSON object with 'grades' array."})
                BACKUP_DIR.mkdir(parents=True, exist_ok=True)
                if CURR_FILE.exists():
                    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                    shutil.copy2(CURR_FILE, BACKUP_DIR / f"grades_1_to_10_{ts}.json")
                CURR_FILE.parent.mkdir(parents=True, exist_ok=True)
                CURR_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
                return self._send_json(200, {"ok": True, "saved_to": str(CURR_FILE)})

            if path == "/api/layout":
                data = self._read_json()
                if not isinstance(data, dict) or not isinstance(data.get("layout"), dict):
                    return self._send_json(400, {"error": "Expected {name, layout}."})
                LIVE_LAYOUT_FILE.parent.mkdir(parents=True, exist_ok=True)
                LIVE_LAYOUT_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
                return self._send_json(200, {"ok": True})

            if path == "/api/scan":
                ps = subprocess.run(
                    ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(WORKSPACE / "tools" / "scan-assets.ps1")],
                    capture_output=True, text=True, timeout=60,
                )
                return self._send_json(200 if ps.returncode == 0 else 500, {
                    "ok": ps.returncode == 0,
                    "output": ((ps.stdout or "") + "\n" + (ps.stderr or "")).strip(),
                })

            if path == "/api/upload-photo":
                data = self._read_json() or {}
                cat = _safe_slug(data.get("category"))
                cid = _safe_slug(data.get("component_id"))
                fname = Path(str(data.get("filename", "photo.jpg"))).name
                ext = Path(fname).suffix.lower()
                if not cat or not cid or ext not in (".jpg", ".jpeg", ".png", ".webp"):
                    return self._send_json(400, {"error": "Invalid category, component_id, or file extension."})
                raw_b64 = str(data.get("data_base64", "")).split(",")[-1]
                blob = base64.b64decode(raw_b64)
                dest_dir = DATA_ROOT / "components" / cat / cid / "photos"
                dest_dir.mkdir(parents=True, exist_ok=True)
                dest = dest_dir / re.sub(r"[^a-zA-Z0-9._-]", "_", fname)
                dest.write_bytes(blob)
                return self._send_json(200, {"ok": True, "saved_to": str(dest), "bytes": len(blob)})

            if path == "/api/build-manuals":
                data = self._read_json() or {}
                t = str(data.get("target", "combined_books"))
                target = t if t in ("combined_books", "smart_circuit", "straws_sticks") else "combined_books"
                if build_state["running"]:
                    return self._send_json(409, {"error": "A manual build is already running."})
                threading.Thread(target=_run_manuals_bg, args=(target,), daemon=True).start()
                return self._send_json(202, {"ok": True, "target": target})

            return self._send_json(404, {"error": f"Unknown API endpoint: {path}"})
        except Exception as exc:
            return self._send_json(500, {"error": str(exc)})


class ReusableServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    mimetypes.add_type("model/gltf-binary", ".glb")
    port = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else DEFAULT_PORT
    no_open = "--no-browser" in sys.argv
    handler = functools.partial(StudioHandler, directory=str(WORKSPACE))
    srv = ReusableServer(("127.0.0.1", port), handler)
    url = f"http://127.0.0.1:{port}/dashboard.html"
    print(f"ENGAGE Robotics Studio Server running at {url}")
    print(f"Data Root: {DATA_ROOT}  |  Press Ctrl+C to stop.")
    if not no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
