#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | GitHub Pages Bundle Builder (`docs/`)

Builds a clean, self-contained (~5.6 MB) static web deploy bundle inside ./docs/
ready for GitHub Desktop -> Commit -> Push -> GitHub Pages!

- Copies only the 4 studio HTML apps, data JS files, assets/, approved brand/, and sc_assets/
- Copies ONLY the 6 required Three.js ES module files (2.28 MB) instead of node_modules/ (18.3 MB)
- Rewrites importmaps inside docs/*.html ONLY (leaves workspace root HTML untouched)
- Creates docs/index.html + docs/.nojekyll
- Verifies 0 letterhead files and 0 broken local references inside docs/
"""

import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

# Resolve dynamically so this works identically on Windows, macOS, Linux, and GitHub Actions CI
WS = Path(__file__).resolve().parent.parent
OUT = WS / "docs"
NM_THREE = WS / "node_modules" / "three"

HTML_FILES = [
    "dashboard.html",
    "smart_circuit_sandbox.html",
    "smart_circuit_studio.html",
    "studio3d.html",
]
JS_FILES = [
    "smart_circuit_data.js",
    "sc_activities_data.js",
    "studio3d_data.js",
]
PWA_FILES = [
    "manifest.webmanifest",
    "sw.js",
]
BRAND_ALLOWED = [
    "Logo Transparent.png",
    "Icon Watermark.png",
    "Icon_Watermark_Subtle.png",
]
THREE_FILES = [
    "build/three.module.js",
    "build/three.core.js",
    "examples/jsm/controls/OrbitControls.js",
    "examples/jsm/loaders/GLTFLoader.js",
    "examples/jsm/utils/BufferGeometryUtils.js",
    "examples/jsm/utils/SkeletonUtils.js",
]


def bump_version():
    """Keep semver tag from engage_version.js and refresh build timestamp."""
    ver_file = WS / "assets" / "engage_version.js"
    sw_file = WS / "sw.js"
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    build_date = datetime.datetime.now(ist).strftime("%Y-%m-%d %H:%M IST")

    cur_ver = read_current_version()
    # Preserve semver (e.g. v2.0.2); only use date-seq if no semver set
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.\-]+)?", cur_ver):
        today = datetime.date.today().strftime("%Y.%m.%d")
        seq = 1
        if ver_file.exists():
            m = re.search(rf'v{re.escape(today)}-(\d+)', ver_file.read_text(encoding="utf-8"))
            if m:
                seq = int(m.group(1)) + 1
        cur_ver = f"v{today}-{seq:02d}"

    ver_file.write_text(
        "/* ENGAGE — THE YOUNGAGE | Build version & date (auto-synced on release) */\n"
        f'window.ENGAGE_VERSION = "{cur_ver}";\n'
        f'window.ENGAGE_BUILD_DATE = "{build_date}";\n',
        encoding="utf-8",
    )
    sw_txt = sw_file.read_text(encoding="utf-8")
    sw_txt = re.sub(r'const SW_VERSION = "[^"]+";', f'const SW_VERSION = "{cur_ver}";', sw_txt)
    sw_file.write_text(sw_txt, encoding="utf-8")
    return cur_ver


def read_current_version():
    ver_file = WS / "assets" / "engage_version.js"
    if ver_file.exists():
        m = re.search(r'"(v[^"]+)"', ver_file.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return f"v{datetime.date.today().strftime('%Y.%m.%d')}-01"


def main():
    skip_bump = ("--no-bump" in sys.argv) or (os.environ.get("NO_VERSION_BUMP") == "1")
    build_ver = read_current_version() if skip_bump else bump_version()

    # Preserve committed docs/vendor/three/ in memory in case node_modules/three isn't installed (e.g. GitHub Actions CI)
    three_backup = {}
    existing_vendor = OUT / "vendor" / "three"
    for rel in THREE_FILES:
        src_nm = NM_THREE / rel
        src_doc = existing_vendor / rel
        if src_nm.exists():
            three_backup[rel] = src_nm.read_bytes()
        elif src_doc.exists():
            three_backup[rel] = src_doc.read_bytes()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. HTML (rewrite Three.js importmap inside docs/ ONLY)
    for fn in HTML_FILES:
        src = WS / fn
        txt = src.read_text(encoding="utf-8")
        txt = txt.replace("./node_modules/three/", "./vendor/three/")
        (OUT / fn).write_text(txt, encoding="utf-8")

    # Root entry redirect so GitHub Pages opens directly into the ERP Dashboard
    (OUT / "index.html").write_text(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/>'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0"/>'
        '<meta name="theme-color" content="#0B70B8"/>'
        '<link rel="manifest" href="manifest.webmanifest"/>'
        '<link rel="icon" type="image/png" sizes="32x32" href="brand/icons/favicon-32.png"/>'
        '<link rel="icon" type="image/x-icon" href="brand/icons/favicon.ico"/>'
        '<link rel="apple-touch-icon" href="brand/icons/apple-touch-icon.png"/>'
        '<script>location.replace("dashboard.html");</script>'
        '<noscript><meta http-equiv="refresh" content="0; url=dashboard.html"/></noscript>'
        '<title>ENGAGE — Robotics Studio</title></head>'
        '<body><p>Opening <a href="dashboard.html">ENGAGE Robotics Studio</a>...</p></body></html>\n',
        encoding="utf-8",
    )
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    # 2. Data JS feeds + PWA manifest & Service Worker
    for fn in JS_FILES + PWA_FILES:
        shutil.copy2(WS / fn, OUT / fn)

    # 3. Styles/runtime, approved brand assets + icons ONLY, and Smart Circuit GLB/SVG assets
    shutil.copytree(WS / "assets", OUT / "assets")
    (OUT / "brand").mkdir(parents=True, exist_ok=True)
    for bf in BRAND_ALLOWED:
        shutil.copy2(WS / "brand" / bf, OUT / "brand" / bf)
    if (WS / "brand" / "icons").exists():
        shutil.copytree(WS / "brand" / "icons", OUT / "brand" / "icons")
    shutil.copytree(WS / "sc_assets", OUT / "sc_assets")

    # 4. Minimal Three.js runtime (6 files = 2.28 MB, from node_modules OR preserved docs/vendor/three/)
    missing_three = []
    for rel in THREE_FILES:
        dst = OUT / "vendor" / "three" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if rel in three_backup:
            dst.write_bytes(three_backup[rel])
        else:
            missing_three.append(rel)
    if missing_three:
        print("ERRORS: Missing Three.js runtime files:", missing_three)
        sys.exit(1)

    # 4b. Auto-generate docs/latest.json with EXACT direct release URLs (never releases/latest HTML page!)
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    now_ist = datetime.datetime.now(ist).strftime("%Y-%m-%d %H:%M IST")
    sem = build_ver.lstrip("vV")
    rel_base = f"https://github.com/srivenkateshnadapana/engage-robotics-studio/releases/download/{build_ver}"
    latest_meta = {
        "version": sem,
        "releaseDate": now_ist,
        "notes": f"ENGAGE Robotics Studio {build_ver}",
        "downloads": {
            "windows_exe": f"{rel_base}/ENGAGE.Robotics.Studio_{sem}_x64-setup.exe",
            "windows_msi": f"{rel_base}/ENGAGE.Robotics.Studio_{sem}_x64_en-US.msi",
            "android_apk": f"{rel_base}/ENGAGE-Robotics-Studio-{build_ver}.apk",
        },
    }
    (OUT / "latest.json").write_text(json.dumps(latest_meta, indent=2) + "\n", encoding="utf-8")

    # 5. Verify zero letterhead, valid manifest JSON, & zero broken local links inside docs/
    errors = []
    manifest = json.loads((OUT / "manifest.webmanifest").read_text(encoding="utf-8"))
    for ic in manifest.get("icons", []):
        ip = OUT / unquote(ic["src"].lstrip("./"))
        if not ip.exists():
            errors.append(f"manifest missing icon {ic['src']}")
    for p in OUT.glob("*.html"):
        txt = p.read_text(encoding="utf-8")
        if "ety_letterhead" in txt.lower():
            errors.append(f"Letterhead reference in {p.name}")
        for r in set(re.findall(r'(?:href|src)=["\']([^"\'#?]+)', txt)):
            if r.startswith(("http", "data:", "${", "/api/")):
                continue
            if not (OUT / unquote(r)).exists():
                errors.append(f"{p.name}: missing {r}")
    if any("letterhead" in f.name.lower() for f in (OUT / "brand").iterdir()):
        errors.append("Letterhead file found in docs/brand/")
    for forbidden in ("admin_local.html", "DEVELOPMENT_GUIDE.md", "DEVELOPMENT_GUIDE.docx", "DEVELOPMENT_GUIDE.pdf"):
        if (OUT / forbidden).exists():
            errors.append(f"Internal file leaked into docs/: {forbidden}")

    total_bytes = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file())
    file_count = sum(1 for f in OUT.rglob("*") if f.is_file())
    print(f"Built docs/ bundle ({build_ver}): {file_count} files, {total_bytes / 1024 / 1024:.2f} MB")
    if errors:
        print("ERRORS:", errors)
        sys.exit(1)
    print("CHECK PASSED: 0 broken links, 0 letterhead files, PWA manifest/SW ready for GitHub Pages!")


if __name__ == "__main__":
    main()
