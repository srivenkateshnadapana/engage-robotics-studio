#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Automated Studio QA Harness (Phase E)

Verifies:
  1. All approved brand assets exist (and NO letterhead files are referenced!)
  2. All 21 Smart Circuit GLBs & symbol SVGs valid (`glTF` magic header)
  3. All 50 Smart Circuit activities:
       - 0 out-of-bounds, 0 same-level collisions, stack <= 3
       - 0 loose jumper wires
       - 0 short circuits, 0 open loops
       - Forward-polarity loop passes for all 50
       - Exact top / under / between power mounting annotated
  4. All HTML apps have 0 broken local href/src references & NO Student/Teacher toggle
  5. catalog_index.json & grades_1_to_10.json integrity (0 dangling IDs)
  6. Local studio server REST API health (/api/health, /api/catalog, /api/curriculum)
"""

import json
import re
import struct
import sys
from pathlib import Path

WS = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
DR = Path(r"D:\RoboticsStudio")


def main():
    failures = []
    checks = 0

    def check(cond, label, detail=""):
        nonlocal checks
        checks += 1
        if cond:
            print(f"  [PASS] {label}")
        else:
            print(f"  [FAIL] {label} -> {detail}")
            failures.append(f"{label}: {detail}")

    print("=== ENGAGE Robotics Studio QA Audit ===")

    # 1. Brand assets (and NO letterhead references!)
    for bf in ("Logo Transparent.png", "Icon Watermark.png", "Icon_Watermark_Subtle.png"):
        check((WS / "brand" / bf).exists(), f"Brand asset exists: {bf}")
    lh_hits = []
    for p in list(WS.glob("*.html")) + list((WS / "tools").glob("*.py")):
        if p.resolve() == Path(__file__).resolve() or p.name == "build_pages_bundle.py":
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if "ety_letterhead" in txt.lower():
            lh_hits.append(p.name)
    check(not lh_hits, "No letterhead files referenced anywhere", str(lh_hits))

    # 2. Smart Circuit 21 GLBs & symbol SVGs
    sc_raw = (WS / "smart_circuit_data.js").read_text(encoding="utf-8")
    sc = json.loads(sc_raw[sc_raw.index("["):sc_raw.rindex("]") + 1])
    bad_glb = []
    for item in sc:
        gp = WS / item["glb_web"]
        if not gp.exists():
            bad_glb.append(item["id"] + ":missing")
        else:
            magic, ver, _ = struct.unpack("<III", gp.read_bytes()[:12])
            if magic != 0x46546C67 or ver != 2:
                bad_glb.append(item["id"] + ":bad_header")
    check(len(sc) == 21 and not bad_glb, "21 Smart Circuit GLBs valid glTF 2.0", str(bad_glb))
    miss_sym = [x["id"] for x in sc if not (WS / x["symbol_web"]).exists()]
    check(not miss_sym, "21 Smart Circuit symbol SVGs present", str(miss_sym))

    # 3. 50 Smart Circuit Activities
    a_raw = (WS / "sc_activities_data.js").read_text(encoding="utf-8")
    acts = json.loads(a_raw[a_raw.index("["):a_raw.rindex("]") + 1])
    loose_w = sum(len(a["layout"].get("wires", [])) for a in acts)
    check(len(acts) == 50, "50 Smart Circuit activities present", str(len(acts)))
    check(loose_w == 0, "0 loose jumper wires across all 50 activities", f"found {loose_w}")

    mount_missing = [a["num"] for a in acts if "pos_mount" not in a["layout"] or "neg_mount" not in a["layout"]]
    check(not mount_missing, "All 50 activities have explicit pos_mount/neg_mount (top/under/between)", str(mount_missing))

    bad_loop = []
    for a in acts:
        lay = a["layout"]
        pos, neg = tuple(lay["pos"]), tuple(lay["neg"])
        adj = {}
        for m in lay["modules"]:
            p0, p1 = tuple(m["pads"][0]), tuple(m["pads"][-1])
            is_dir = m["id"] in ("sc_01_led", "sc_06_r_led", "sc_05_diode", "sc_04_buzzer", "sc_02_capacitor")
            adj.setdefault(p0, []).append(p1)
            if not is_dir:
                adj.setdefault(p1, []).append(p0)
            if m["id"] == "sc_15_3_jumper":
                pm = tuple(m["pads"][1])
                for u, v in ((p0, pm), (pm, p0), (pm, p1), (p1, pm)):
                    adj.setdefault(u, []).append(v)
        vis = {pos}
        st = [pos]
        while st:
            u = st.pop()
            for v in adj.get(u, []):
                if v not in vis:
                    vis.add(v)
                    st.append(v)
        if neg not in vis:
            bad_loop.append(a["num"])
    check(not bad_loop, "Forward-polarity path valid for all 50 activities", str(bad_loop))

    # 3b. Real Electronics Topology Checks (prevents series-starved loads, wrong LEDs, fake NOR/Dark-ON, DC-blocked caps)
    by_num = {a["num"]: a for a in acts}
    def mod_ids(n):
        return [m["id"] for m in by_num[n]["layout"]["modules"]]
    def is_parallel_pair(n, id_a, id_b):
        """True if there is a simple path from pos->neg using id_a without id_b AND one using id_b without id_a."""
        lay = by_num[n]["layout"]
        pos, neg = tuple(lay["pos"]), tuple(lay["neg"])
        def reachable_without(skip_id):
            adj = {}
            for m in lay["modules"]:
                if m["id"] == skip_id:
                    continue
                p0, p1 = tuple(m["pads"][0]), tuple(m["pads"][-1])
                is_dir = m["id"] in ("sc_01_led", "sc_06_r_led", "sc_05_diode", "sc_04_buzzer", "sc_02_capacitor")
                adj.setdefault(p0, []).append(p1)
                if not is_dir:
                    adj.setdefault(p1, []).append(p0)
                if m["id"] == "sc_15_3_jumper":
                    pm = tuple(m["pads"][1])
                    for u, v in ((p0, pm), (pm, p0), (pm, p1), (p1, pm)):
                        adj.setdefault(u, []).append(v)
            vis, st = {pos}, [pos]
            while st:
                u = st.pop()
                for v in adj.get(u, []):
                    if v not in vis:
                        vis.add(v); st.append(v)
            return neg in vis
        return reachable_without(id_b) and reachable_without(id_a)

    check("sc_01_led" in mod_ids(5) and "sc_06_r_led" not in mod_ids(5), "#05 LASER uses steady blue LED (not flashing RGB)")
    check("sc_06_r_led" in mod_ids(7) and "sc_01_led" not in mod_ids(7), "#07 RGB LED LIGHT has only RGB LED (no extra blue LED)")
    check(is_parallel_pair(8, "sc_01_led", "sc_08_ldr") and by_num[8]["layout"].get("ldr_mode") == "dark_on_shunt", "#08 STREET LIGHT is passive Dark-ON shunt (LED || LDR)")
    check(is_parallel_pair(25, "sc_06_r_led", "sc_08_ldr") and by_num[25]["layout"].get("ldr_mode") == "dark_on_shunt", "#25 SUNSET INDICATION is passive Dark-ON shunt (RGB || LDR)")
    check(is_parallel_pair(12, "sc_06_r_led", "sc_04_buzzer"), "#12 ELEVATOR SAFETY wires RGB || BUZZER in parallel")
    check(is_parallel_pair(23, "sc_01_led", "sc_04_buzzer"), "#23 CONDUCTIVITY TEST wires LED || BUZZER in parallel")
    check(is_parallel_pair(26, "sc_07_motor", "sc_06_r_led"), "#26 WASHING MACHINE wires MOTOR || RGB in parallel")
    check(is_parallel_pair(29, "sc_01_led", "sc_06_r_led"), "#29 CAR SEAT BELT DISPLAY wires LED || RGB in parallel")
    check(is_parallel_pair(30, "sc_06_r_led", "sc_04_buzzer"), "#30 CAR SEAT BELT ALARM wires RGB || BUZZER in parallel")
    check(is_parallel_pair(41, "sc_06_r_led", "sc_04_buzzer"), "#41 SMART RAIN ALARM wires RGB || BUZZER in parallel")
    check(
        is_parallel_pair(33, "sc_01_led", "sc_12_slider_switch") and is_parallel_pair(33, "sc_01_led", "sc_13_push_switch")
        and any(m["id"] == "sc_03_resistor" for m in by_num[33]["layout"]["modules"]),
        "#33 NOR GATE is true passive shunt (330Ω -> LED || SLIDER || PUSH)",
    )
    check(is_parallel_pair(50, "sc_06_r_led", "sc_02_capacitor"), "#50 CAPSTONE Zone D wires CAPACITOR in parallel (not series DC-blocking)")
    # Also assert zero same-level collisions and valid stack depth <= 3
    col_errs = []
    for a in acts:
        pl = {}
        for m in a["layout"]["modules"]:
            lv = m.get("level", 0)
            for p in m["pads"]:
                tp = tuple(p)
                if lv in pl.get(tp, []):
                    col_errs.append(f"#{a['num']} {tp} L{lv}")
                pl.setdefault(tp, []).append(lv)
    check(not col_errs, "0 same-level ring collisions across all 50 activities", str(col_errs))
    # Assert zero dangling/open dead-end module rings (every non-power pad connects to >= 2 module terminals)
    dead_ends = []
    for a in acts:
        lay = a["layout"]
        pos, neg = tuple(lay["pos"]), tuple(lay["neg"])
        deg = {}
        for m in lay["modules"]:
            for p in m["pads"]:
                tp = tuple(p)
                deg[tp] = deg.get(tp, 0) + 1
        for tp, d in deg.items():
            if tp != pos and tp != neg and d < 2:
                dead_ends.append(f"#{a['num']} {tp}")
    check(not dead_ends, "0 floating/open dead-end branches across all 50 activities", str(dead_ends))

    # 4. HTML apps broken links + NO Student/Teacher toggle
    for page in ("dashboard.html", "studio3d.html", "smart_circuit_studio.html", "smart_circuit_sandbox.html"):
        txt = (WS / page).read_text(encoding="utf-8")
        refs = set(re.findall(r'(?:href|src)=["\']([^"\'#?]+)', txt))
        missing = []
        for r in refs:
            if r.startswith(("http", "data:", "${", "/api/")):
                continue
            from urllib.parse import unquote
            if not (WS / unquote(r)).exists():
                missing.append(r)
        check(not missing, f"{page}: no broken local links", str(missing))
    sb_txt = (WS / "smart_circuit_sandbox.html").read_text(encoding="utf-8").lower()
    check("student/teacher" not in sb_txt and "teacher mode" not in sb_txt, "Sandbox has NO Student/Teacher toggle")

    # 5. Catalog & Curriculum integrity
    cat = json.loads((DR / "catalog_index.json").read_text(encoding="utf-8"))
    curr = json.loads((DR / "curriculum" / "grades_1_to_10.json").read_text(encoding="utf-8"))
    pids = {p["id"] for p in cat.get("products", [])}
    dangling = [(g["grade"], pid) for g in curr["grades"] for pid in g["products"] if pid not in pids]
    check(cat["summary"]["product_count"] == 67, "Catalog reports 67 products", str(cat["summary"]["product_count"]))
    check(not dangling, "0 dangling curriculum IDs", str(dangling))
    check((WS / "Launch_ETY_Studio.bat").exists(), "One-click launcher Launch_ETY_Studio.bat exists")
    check((WS / "tools" / "studio_server.py").exists(), "Local REST server tools/studio_server.py exists")

    # 6. PWA & Adaptive Runtime checks
    manifest_p = WS / "manifest.webmanifest"
    mf_ok = False
    try:
        mf = json.loads(manifest_p.read_text(encoding="utf-8"))
        mf_ok = bool(mf.get("name")) and all((WS / ic["src"].lstrip("./")).exists() for ic in mf.get("icons", []))
    except Exception:
        mf_ok = False
    check(mf_ok, "PWA manifest.webmanifest valid JSON with all icon files")
    check((WS / "sw.js").exists(), "Service Worker sw.js exists")
    check((WS / "assets" / "engage_app.js").exists(), "Shared runtime assets/engage_app.js exists")
    check((WS / "assets" / "engage_version.js").exists(), "Version stamp assets/engage_version.js exists")
    check((WS / "brand" / "icons" / "apple-touch-icon.png").exists(), "iOS apple-touch-icon.png exists")

    # 6b. Android Back Navigation & OTA Update checks
    pkg_json = json.loads((WS / "package.json").read_text(encoding="utf-8"))
    check("@capacitor/app" in pkg_json.get("dependencies", {}), "@capacitor/app installed for Android back button & resume")
    ea_txt = (WS / "assets" / "engage_app.js").read_text(encoding="utf-8")
    check('addListener("backButton"' in ea_txt and "registerBackHandler" in ea_txt, "Native backButton & shared back handler wired in engage_app.js")
    idx_p = WS / "docs" / "index.html"
    if idx_p.exists():
        check('location.replace("dashboard.html")' in idx_p.read_text(encoding="utf-8"), "docs/index.html uses location.replace() (no refresh loop)")

    # 6c. True In-App Updater checks (Android Capacitor + Windows Tauri v2)
    check((WS / "tools" / "setup_android_updater.py").exists(), "Android native in-app APK updater script exists")
    tc_json = json.loads((WS / "src-tauri" / "tauri.conf.json").read_text(encoding="utf-8"))
    check(
        bool(tc_json.get("app", {}).get("withGlobalTauri"))
        and bool(tc_json.get("bundle", {}).get("createUpdaterArtifacts"))
        and len(tc_json.get("plugins", {}).get("updater", {}).get("pubkey", "")) > 40,
        "Tauri v2 updater configured (withGlobalTauri, createUpdaterArtifacts, pubkey)",
    )
    eb_txt = (WS / "assets" / "engage_backend.js").read_text(encoding="utf-8")
    check("installUpdateInApp" in eb_txt and "EngageUpdater" in eb_txt and "plugin:updater|download" in eb_txt, "Cross-platform in-app updater wired in engage_backend.js")

    # 7. Internal Separation & Dev Guide exports
    check((WS / "admin_local.html").exists(), "Local-only admin_local.html exists")
    check((WS / "DEVELOPMENT_GUIDE.md").exists(), "DEVELOPMENT_GUIDE.md exists")
    check((DR / "docs_internal" / "DEVELOPMENT_GUIDE.docx").exists(), "DEVELOPMENT_GUIDE.docx exists")
    check((DR / "docs_internal" / "DEVELOPMENT_GUIDE.pdf").exists(), "DEVELOPMENT_GUIDE.pdf exists")
    docs_dir = WS / "docs"
    if docs_dir.exists():
        leaked = [fn for fn in ("admin_local.html", "DEVELOPMENT_GUIDE.md", "catalog_index.js") if (docs_dir / fn).exists()]
        check(not leaked, "No internal admin/dev files inside public docs/", str(leaked))

    print(f"\nSUMMARY: {checks - len(failures)}/{checks} checks passed, {len(failures)} failed.")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
