#!/usr/bin/env python3
"""
Syncs the exact release version (e.g. from GitHub tag `v2.0.2`) into:
  - package.json
  - src-tauri/tauri.conf.json
  - src-tauri/Cargo.toml
  - assets/engage_version.js
  - sw.js
  - android/app/build.gradle (if present, sets versionName + numeric versionCode)

Usage:
  python tools/sync_release_version.py v2.0.2
  python tools/sync_release_version.py 2.0.2 --dry-run
"""

import json
import re
import sys
from pathlib import Path

WS = Path(__file__).resolve().parent.parent


def parse_semver(raw: str):
    clean = raw.strip().lstrip("vV")
    m = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)(?:[-+][A-Za-z0-9.\-]+)?", clean)
    if not m:
        raise ValueError(f"Expected semver like v2.0.2, got: {raw!r}")
    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    ver_code = major * 10000 + minor * 100 + patch
    return clean, f"v{clean}", ver_code


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if not args:
        print("Usage: python tools/sync_release_version.py <vX.Y.Z> [--dry-run]")
        sys.exit(1)

    sem, tag, vcode = parse_semver(args[0])
    print(f"Syncing release version -> semver={sem}, tag={tag}, androidVersionCode={vcode} (dry_run={dry})")

    # 1. package.json
    pkg_p = WS / "package.json"
    if pkg_p.exists():
        pkg = json.loads(pkg_p.read_text(encoding="utf-8"))
        pkg["version"] = sem
        if not dry:
            pkg_p.write_text(json.dumps(pkg, indent=2) + "\n", encoding="utf-8")
        print(f"  [OK] package.json -> {sem}")

    # 2. src-tauri/tauri.conf.json
    tc_p = WS / "src-tauri" / "tauri.conf.json"
    if tc_p.exists():
        tc = json.loads(tc_p.read_text(encoding="utf-8"))
        tc["version"] = sem
        if not dry:
            tc_p.write_text(json.dumps(tc, indent=2) + "\n", encoding="utf-8")
        print(f"  [OK] src-tauri/tauri.conf.json -> {sem}")

    # 3. src-tauri/Cargo.toml (only inside [package] version line)
    ct_p = WS / "src-tauri" / "Cargo.toml"
    if ct_p.exists():
        txt = ct_p.read_text(encoding="utf-8")
        new_txt, n = re.subn(r'(?m)^(version\s*=\s*")[^"]+(")', rf"\g<1>{sem}\g<2>", txt, count=1)
        if n and not dry:
            ct_p.write_text(new_txt, encoding="utf-8")
        print(f"  [OK] src-tauri/Cargo.toml -> {sem}")

    # 4. assets/engage_version.js
    ev_p = WS / "assets" / "engage_version.js"
    if ev_p.exists():
        if not dry:
            ev_p.write_text(
                "/* ENGAGE — THE YOUNGAGE | Build version (synced automatically on release) */\n"
                f'window.ENGAGE_VERSION = "{tag}";\n',
                encoding="utf-8",
            )
        print(f"  [OK] assets/engage_version.js -> {tag}")

    # 5. sw.js
    sw_p = WS / "sw.js"
    if sw_p.exists():
        txt = sw_p.read_text(encoding="utf-8")
        new_txt = re.sub(r'const SW_VERSION = "[^"]+";', f'const SW_VERSION = "{tag}";', txt)
        if not dry:
            sw_p.write_text(new_txt, encoding="utf-8")
        print(f"  [OK] sw.js -> {tag}")

    # 6. android/app/build.gradle (created by `npx cap add android` in CI)
    ag_p = WS / "android" / "app" / "build.gradle"
    if ag_p.exists():
        txt = ag_p.read_text(encoding="utf-8")
        txt = re.sub(r"(?m)(versionCode\s+)\d+", rf"\g<1>{vcode}", txt, count=1)
        txt = re.sub(r'(?m)(versionName\s+)"[^"]+"', rf'\g<1>"{sem}"', txt, count=1)
        if not dry:
            ag_p.write_text(txt, encoding="utf-8")
        print(f"  [OK] android/app/build.gradle -> versionName={sem}, versionCode={vcode}")


if __name__ == "__main__":
    main()
