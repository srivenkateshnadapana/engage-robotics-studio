#!/usr/bin/env python3
"""
Headless 3D Step & Hero Renderer for Robotics Manual Studio.
Renders clean WebGL step-by-step and hero illustrations directly into:
  D:/RoboticsStudio/products/<category>/<product_id>/renders/step_<n>.png
  D:/RoboticsStudio/products/<category>/<product_id>/renders/hero.png
  D:/RoboticsStudio/cache/manual_assets/*.png
"""

import http.server
import json
import os
import socketserver
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

WORKSPACE_ROOT = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
DATA_ROOT = Path(r"D:\RoboticsStudio")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 8812


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WORKSPACE_ROOT), **kwargs)

    def log_message(self, fmt, *args):
        pass


def start_server():
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    httpd = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), QuietHandler)
    httpd.daemon_threads = True
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd


def map_angle(prod_id, cam_name):
    # Orient side-built models (bicycle/airplane/helicopter) cleanly!
    if prod_id in ("ss_bicycle_model", "ss_airplane_model", "ss_helicopter_model"):
        if cam_name == "side_iso":
            return "zside"
    mapping = {
        "top_ortho": "top",
        "top_iso": "iso",
        "front_iso": "front",
        "front_low": "iso",
        "side_iso": "zside" if prod_id.startswith("ss_") else "iso",
        "hero_iso": "iso",
    }
    return mapping.get(cam_name, "iso")


def capture_job(job):
    name, url, out_path = job
    if out_path.exists() and out_path.stat().st_size > 5000:
        return name, out_path.stat().st_size
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        CHROME,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu-sandbox",
        "--enable-webgl",
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader",
        "--ignore-gpu-blocklist",
        "--window-size=840,540",
        f"--screenshot={out_path}",
        url,
    ]
    try:
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=45, check=False)
    except subprocess.TimeoutExpired:
        pass
    size = out_path.stat().st_size if out_path.exists() else 0
    return name, size


def main():
    raw = (WORKSPACE_ROOT / "studio3d_data.js").read_text(encoding="utf-8")
    data = json.loads(raw.split("=", 1)[1].rstrip(";"))

    jobs = []
    # Component overview grid
    jobs.append((
        "components_flatlay",
        f"http://127.0.0.1:{PORT}/studio3d.html?capture=1&clean=1&view=grid&mode=components",
        DATA_ROOT / "cache" / "manual_assets" / "components_flatlay.png",
    ))
    jobs.append((
        "magic_straws_showcase",
        f"http://127.0.0.1:{PORT}/studio3d.html?capture=1&clean=1&view=grid&mode=magic_straws",
        DATA_ROOT / "cache" / "manual_assets" / "magic_straws_showcase.png",
    ))
    jobs.append((
        "smart_sticks_showcase",
        f"http://127.0.0.1:{PORT}/studio3d.html?capture=1&clean=1&view=grid&mode=smart_sticks",
        DATA_ROOT / "cache" / "manual_assets" / "smart_sticks_showcase.png",
    ))

    # Every product hero + step renders
    for p in data["products"]:
        pid = p["id"]
        cat = p["category"]
        ren_dir = DATA_ROOT / "products" / cat / pid / "renders"
        hero_angle = "zside" if pid == "ss_bicycle_model" else "iso"
        jobs.append((
            f"{pid}/hero",
            f"http://127.0.0.1:{PORT}/studio3d.html?capture=1&clean=1&view=product&id={pid}&step={p['step_count']}&angle={hero_angle}",
            ren_dir / "hero.png",
        ))
        for s in p["steps"]:
            sn = s["step"]
            ang = map_angle(pid, s.get("camera", "iso"))
            jobs.append((
                f"{pid}/step_{sn}",
                f"http://127.0.0.1:{PORT}/studio3d.html?capture=1&clean=1&view=product&id={pid}&step={sn}&angle={ang}",
                ren_dir / f"step_{sn}.png",
            ))

    print(f"Rendering {len(jobs)} clean 3D illustrations across 4 workers...")
    t0 = time.time()
    httpd = start_server()
    ok = 0
    failed = []
    try:
        with ThreadPoolExecutor(max_workers=4) as ex:
            futs = {ex.submit(capture_job, j): j[0] for j in jobs}
            for i, f in enumerate(as_completed(futs), 1):
                name, sz = f.result()
                if sz > 5000:
                    ok += 1
                else:
                    failed.append((name, sz))
                if i % 10 == 0 or i == len(jobs):
                    print(f"  Progress: {i}/{len(jobs)} done ({ok} OK, {len(failed)} small/failed)")
    finally:
        httpd.shutdown()

    print(f"Finished in {time.time() - t0:.1f}s — {ok}/{len(jobs)} illustrations rendered.")
    if failed:
        print("Issues:", failed)


if __name__ == "__main__":
    main()
