#!/usr/bin/env python3
"""
Syncs exact release version (e.g. from GitHub tag `v2.0.2`) AND build date/time across:
  - package.json
  - src-tauri/tauri.conf.json
  - src-tauri/Cargo.toml
  - assets/engage_version.js (ENGAGE_VERSION + ENGAGE_BUILD_DATE)
  - sw.js
  - android/app/build.gradle (versionName, versionCode, and optional release signingConfigs)

Usage:
  python tools/sync_release_version.py v2.0.2
  python tools/sync_release_version.py v2.0.2 --dry-run
"""

import datetime
import json
import os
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


def ist_now_str() -> str:
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    return datetime.datetime.now(ist).strftime("%Y-%m-%d %H:%M IST")


def inject_android_signing(txt: str) -> str:
    """Inject release signingConfigs into Capacitor's generated build.gradle when env vars exist."""
    if "signingConfigs" in txt and "ANDROID_KEYSTORE_PATH" in txt:
        return txt
    signing_block = """
    signingConfigs {
        release {
            if (System.getenv("ANDROID_KEYSTORE_PATH")) {
                storeFile file(System.getenv("ANDROID_KEYSTORE_PATH"))
                storePassword System.getenv("ANDROID_KEYSTORE_PASSWORD")
                keyAlias System.getenv("ANDROID_KEY_ALIAS")
                keyPassword System.getenv("ANDROID_KEY_PASSWORD")
            }
        }
    }
"""
    txt = re.sub(r"(?m)(^\s*buildTypes\s*\{)", signing_block + r"\1", txt, count=1)
    txt = re.sub(
        r"(?s)(buildTypes\s*\{\s*release\s*\{)(.*?)(\})",
        lambda m: (
            m.group(1)
            + (m.group(2) if "signingConfig " in m.group(2) else '\n            signingConfig System.getenv("ANDROID_KEYSTORE_PATH") ? signingConfigs.release : signingConfigs.debug' + m.group(2))
            + m.group(3)
        ),
        txt,
        count=1,
    )
    return txt


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv[1:]
    if not args:
        print("Usage: python tools/sync_release_version.py <vX.Y.Z> [--dry-run]")
        sys.exit(1)

    sem, tag, vcode = parse_semver(args[0])
    build_date = ist_now_str()
    print(f"Syncing version={tag} (semver={sem}, code={vcode}, built={build_date}, dry_run={dry})")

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

    # 3. src-tauri/Cargo.toml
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
                "/* ENGAGE — THE YOUNGAGE | Build version & date (auto-synced on release) */\n"
                f'window.ENGAGE_VERSION = "{tag}";\n'
                f'window.ENGAGE_BUILD_DATE = "{build_date}";\n',
                encoding="utf-8",
            )
        print(f"  [OK] assets/engage_version.js -> {tag} ({build_date})")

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
        if os.environ.get("ANDROID_KEYSTORE_PATH") or os.environ.get("INJECT_ANDROID_SIGNING") == "1":
            txt = inject_android_signing(txt)
            print("  [OK] android/app/build.gradle -> release signingConfig injected")
        if not dry:
            ag_p.write_text(txt, encoding="utf-8")
        print(f"  [OK] android/app/build.gradle -> versionName={sem}, versionCode={vcode}")


if __name__ == "__main__":
    main()
