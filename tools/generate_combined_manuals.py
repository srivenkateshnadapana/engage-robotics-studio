#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Combined Grade 1–10 Activity Book Publisher (B2B & B2C Print Ready)

Every activity across Magic Straws, Smart Sticks, AND Smart Circuits displays:
  - Real progressive Step-by-Step 3D Render Cards (step_1.png .. step_N.png)
    matching EXACTLY what students see when clicking Step 1..N in the Robotics Studio!
  - Top-Down Wiring Map SVG for Smart Circuits (C0–C8, R0–R6)
  - Crisp, up-to-the-point, non-bulgy textbook layout (white paper, #0B70B8 blue, #F37E20 accent, ZERO sci-fi!)
  - Relatable everyday Indian-student analogies, What Happens, Why It Works, Try This & Safety

Outputs all 5 formats per grade -> D:/RoboticsStudio/exports/grade_books/Grade_XX/:
  Digital PDF | Print PDF/A-2b (216x303mm bleed) | EPUB 3 | HTML5 | DOCX | edition_manifest.json
Plus: B2B_School_Edition_Index.csv & B2C_Retail_Catalog_Summary.md
"""

import base64
import csv
import html
import json
import shutil
import subprocess
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape as xesc

WS = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
DR = Path(r"D:\RoboticsStudio")
PRODUCTS = DR / "products"
OUT_ROOT = DR / "exports" / "grade_books"
BRAND = WS / "brand"

GRADE_META = {
    1:  ("Starter Builders & First Sparks",    "Ages 6–7",   "Simple shapes, sturdy models, glowing LEDs, and spinning fans."),
    2:  ("Junior Makers & Everyday Circuits",  "Ages 7–8",   "Houses, rockets, street lights, and doorbells inspired by home."),
    3:  ("Young Explorers & Smart Machines",   "Ages 8–9",   "Bridges, windmills, Ferris wheels, and switched circuits."),
    4:  ("Circuit Designers & Safety Logic",   "Ages 9–10",  "Fan regulators, mixie safety locks, and parallel wiring."),
    5:  ("Logic & Dashboard Builders",         "Ages 10–11", "AND/OR logic, seat-belt alerts, and dimmer lamps."),
    6:  ("Applied Electricity Architects",     "Ages 11–12", "Series vs. parallel circuits, conductors, and resistors."),
    7:  ("Smart Sensor Engineers",             "Ages 12–13", "Rain alarms, water-tank, soil, and sunlight/sunset sensors."),
    8:  ("Automation & Control Innovators",    "Ages 13–14", "Capacitors, diodes, appliance locks, and multi-zone boards."),
    9:  ("Applied Physics & Systems Makers",   "Ages 14–15", "Ohm's Law lab, NOR truth tables, and dusk-sensing lamps."),
    10: ("Capstone Smart-Home Engineers",      "Ages 15–16", "Backup power, diode blocking, and the 4-zone smart home board."),
}

COMP_DISPLAY = {
    "ms_hollow_straw_tube": "Blue Flexible Hollow Straw",
    "ms_6way_cross_connector": "Yellow 6-Way Cross Connector",
    "ss_cclip_connector_rods": "C-Clip Connector Rods (Long/Med/Short)",
    "ss_square_frame_set": "Square Frames (Large/Small)",
    "ss_triangle_frame_set": "Triangle Frames (Large/Small)",
    "ss_circle_ring_set": "Circle / Ring Frames (Large/Small)",
    "ss_star_frame_set": "5-Point Star Frames (Large/Small)",
}


def t_esc(s):
    return (str(s or "")
            .replace("\\", "\\\\").replace("#", "\\#").replace("[", "\\[")
            .replace("]", "\\]").replace("$", "\\$").replace("*", "\\*")
            .replace("_", "\\_").replace("<", "\\<").replace(">", "\\>"))


def load_all():
    raw_sc = (WS / "sc_activities_data.js").read_text(encoding="utf-8")
    sc_acts = json.loads(raw_sc[raw_sc.index("["):raw_sc.rindex("]") + 1])
    sc_by_id = {a["id"]: a for a in sc_acts}

    raw_comp = (WS / "smart_circuit_data.js").read_text(encoding="utf-8")
    sc_comps = json.loads(raw_comp[raw_comp.index("["):raw_comp.rindex("]") + 1])
    comp_names = {**COMP_DISPLAY, **{c["id"]: f"#{c['num']} {c['name']}" for c in sc_comps}}

    curr = json.loads((DR / "curriculum" / "grades_1_to_10.json").read_text(encoding="utf-8"))
    return sc_by_id, comp_names, curr


def collect_grade_items(gobj, sc_by_id, comp_names):
    order_cats = ("magic_straws", "smart_sticks", "smart_circuit")
    buckets = {c: [] for c in order_cats}
    skipped = []

    for pid in gobj["products"]:
        if pid.startswith("sc_act_") and pid in sc_by_id:
            a = sc_by_id[pid]
            pdir = PRODUCTS / "smart_circuit" / pid
            rdir = pdir / "renders"
            buckets["smart_circuit"].append({
                "kind": "smart_circuit",
                "id": pid,
                "name": a["name"],
                "difficulty": a["difficulty"],
                "minutes": a["minutes"],
                "objective": a["objective"],
                "story": a.get("story", {}),
                "layout": a["layout"],
                "bom_text": " • ".join(f"{comp_names.get(b['component_id'], b['component_id'])} ×{b['qty']}" for b in a["bom"]),
                "steps": a["steps"],
                "hero": rdir / "hero.png",
                "schematic": pdir / "schematic.svg",
                "step_imgs": [rdir / f"step_{k}.png" for k in range(1, len(a["steps"]) + 1)],
            })
        elif pid.startswith(("ms_", "ss_")):
            cat = "magic_straws" if pid.startswith("ms_") else "smart_sticks"
            pdir = PRODUCTS / cat / pid
            pj = pdir / "product.json"
            aj = pdir / "assembly.json"
            if not pj.exists():
                skipped.append(pid)
                continue
            p = json.loads(pj.read_text(encoding="utf-8"))
            asm = json.loads(aj.read_text(encoding="utf-8")) if aj.exists() else {"steps": []}
            steps = asm.get("steps", [])
            rdir = pdir / "renders"
            story = {
                "analogy": "Like engineers building scaled test models before making real bridges, houses, or machines.",
                "what_happens": p.get("stem_experiment", "Your finished model stands firm and keeps its exact shape."),
                "why_it_works": (p.get("learning_objectives") or ["Locked joints and triangles stop structures from wobbling."])[0],
                "try_this": "Push gently on the side — does it bend or hold firm? Try making the base wider!",
                "safety_tip": "Small parts: keep connectors away from mouths and snap pieces gently.",
            }
            buckets[cat].append({
                "kind": cat,
                "id": pid,
                "name": p.get("name", pid),
                "difficulty": p.get("difficulty", "beginner"),
                "minutes": p.get("estimated_time_minutes", 25),
                "objective": (p.get("learning_objectives") or [""])[0],
                "story": story,
                "layout": {},
                "bom_text": " • ".join(f"{comp_names.get(b['component_id'], b['component_id'])} ×{b['qty']}" for b in p.get("bom", [])),
                "steps": steps,
                "hero": rdir / "hero.png",
                "schematic": None,
                "step_imgs": [rdir / f"step_{k}.png" for k in range(1, len(steps) + 1)],
            })
        else:
            skipped.append(pid)

    items = []
    for c in order_cats:
        items.extend(buckets[c])
    return items, buckets, skipped


def build_step_grid_typst(step_entries, cols, img_max_h_mm=None, txt_pt="6.8pt"):
    """Renders a crisp, uniform visual step-by-step build card grid matching the Robotics Studio."""
    cells = []
    for k, title, rel_img in step_entries:
        img_block = (
            f'#image("{rel_img}", width: 100%, height: {img_max_h_mm}mm, fit: "contain")'
            if (rel_img and img_max_h_mm) else
            (f'#image("{rel_img}", width: 100%)' if rel_img else '#v(4mm)')
        )
        cells.append(
            f'[#box(stroke: 0.55pt + rgb("#CBD5E1"), radius: 3.5pt, clip: true, width: 100%, fill: white)['
            f'#box(fill: rgb("#EFF6FB"), width: 100%, inset: (x: 4pt, y: 2pt), stroke: (bottom: 0.45pt + rgb("#CBD5E1")))[#text(6.8pt, weight: "bold", fill: rgb("#0B70B8"))[STEP {k}]]'
            f'#box(fill: rgb("#F8FAFC"), width: 100%, inset: 1.5pt)[#align(center)[{img_block}]]'
            f'#box(width: 100%, inset: (x: 4pt, y: 3pt))[#text({txt_pt}, fill: rgb("#1E293B"))[{t_esc(title)}]]]]'
        )
    col_spec = "(" + ", ".join(["1fr"] * cols) + ")"
    return f'#grid(columns: {col_spec}, column-gutter: 4.5pt, row-gutter: 4.5pt, {", ".join(cells)})'


def build_typst_book(grade, items, buckets, asset_dir, is_print=False):
    title, ages, intro = GRADE_META[grade]
    page_cfg = (
        'width: 216mm, height: 303mm, margin: (top: 15mm, bottom: 14mm, left: 15mm, right: 15mm)'
        if is_print else
        'paper: "a4", margin: (top: 12mm, bottom: 12mm, left: 12mm, right: 12mm)'
    )
    has_sc = len(buckets["smart_circuit"]) > 0
    kit_summary = "  •  ".join(
        f"{k.replace('_',' ').title()} ({len(v)})" for k, v in buckets.items() if v
    )

    lines = [
        f'#set document(title: "ENGAGE Grade {grade} Activity Book", author: "ENGAGE — THE YOUNGAGE")',
        f'#set page({page_cfg}, background: place(center + horizon, image("assets/watermark.svg", width: 102mm, height: 102mm, fit: "contain")), '
        f'header: context [ #if counter(page).get().first() > 1 [ #grid(columns: (1fr, auto), align(left, text(7.5pt, fill: rgb("#0B70B8"), weight: "bold")[ENGAGE — THE YOUNGAGE  |  Grade {grade} Activity Book ({t_esc(ages)})]), align(right, image("assets/logo.png", height: 6mm))) #v(-2pt) #line(length: 100%, stroke: 0.7pt + rgb("#F37E20")) ] ], '
        f'footer: context [ #if counter(page).get().first() > 1 [ #line(length: 100%, stroke: 0.45pt + rgb("#CBD5E1")) #grid(columns: (1fr, auto), align(left, text(7.2pt, fill: rgb("#505355"))[B2B School & B2C Retail Edition  •  Step-by-Step Visual Workbook]), align(right, text(7.5pt, fill: rgb("#0B70B8"), weight: "bold")[Page #counter(page).display()])) ] ])',
        '#set text(font: "Segoe UI", size: 8.4pt, fill: rgb("#1E293B"))',
        '#set par(leading: 0.46em)',

        # ---- COVER PAGE (Clean, crisp, print-shop workbook) ----
        '#align(center)[',
        '  #v(14mm)',
        '  #image("assets/logo.png", width: 92mm)',
        '  #v(6mm)',
        '  #line(length: 76%, stroke: 2.4pt + rgb("#F37E20"))',
        '  #v(10mm)',
        f'  #box(fill: rgb("#0B70B8"), inset: (x: 16pt, y: 7pt), radius: 4pt)[#text(11pt, weight: "bold", fill: white)[GRADE {grade}  •  {t_esc(ages.upper())}]]',
        '  #v(7mm)',
        '  #text(27pt, weight: "bold", fill: rgb("#0F172A"))[Robotics & Electronics\\ Activity Book]',
        '  #v(4mm)',
        f'  #text(13.5pt, weight: "semibold", fill: rgb("#0B70B8"))[{t_esc(title)}]',
        '  #v(4mm)',
        f'  #text(9.8pt, fill: rgb("#505355"))[{t_esc(intro)}]',
        '  #v(9mm)',
        '  #image("assets/icon.png", width: 28mm)',
        '  #v(9mm)',
        f'  #box(fill: rgb("#F8FAFC"), stroke: 0.8pt + rgb("#CBD5E1"), inset: 10pt, radius: 5pt, width: 86%)[#text(9.2pt, weight: "bold", fill: rgb("#0B70B8"))[{len(items)} Activities  •  Visual Step-by-Step 3D Build Cards]\\ #v(2pt)#text(8.2pt, fill: rgb("#505355"))[{t_esc(kit_summary)}]]',
        '  #v(10mm)',
        '  #box(stroke: 0.9pt + rgb("#0B70B8"), inset: 11pt, radius: 5pt, width: 86%)[#align(left)[#text(8.5pt, weight: "bold", fill: rgb("#0B70B8"))[STUDENT DETAILS] #v(6pt) #grid(columns: (1fr, 1fr), row-gutter: 9pt, column-gutter: 12pt, [Name: #box(width: 55mm, stroke: (bottom: 0.5pt + rgb("#64748B")))[]], [Class / Sec: #box(width: 46mm, stroke: (bottom: 0.5pt + rgb("#64748B")))[]], [School: #box(width: 54mm, stroke: (bottom: 0.5pt + rgb("#64748B")))[]], [Roll No.: #box(width: 51mm, stroke: (bottom: 0.5pt + rgb("#64748B")))[]])]]',
        '  #v(6mm)',
        f'  #text(7.8pt, fill: rgb("#64748B"))[B2B School & B2C Retail Edition  •  {"Print PDF/A-2b (216×303 mm bleed)" if is_print else "A4 Digital"}]',
        ']',
        '#pagebreak()',

        # ---- COMPACT SAFETY, BOARD GUIDE & TOC ----
        f'#text(15pt, weight: "bold", fill: rgb("#0B70B8"))[Safety & Contents — Grade {grade}]',
        '#line(length: 100%, stroke: 1.4pt + rgb("#F37E20"))',
        '#v(3mm)',
        '#grid(columns: (' + ('1fr, 1fr' if has_sc else '1fr') + '), column-gutter: 8pt,',
        '  [#box(fill: rgb("#FFF7ED"), stroke: 0.7pt + rgb("#F37E20"), inset: 8pt, radius: 4pt, width: 100%)[#text(8.5pt, weight: "bold", fill: rgb("#9A3412"))[Safety Rules]\n  - Build on a clean, flat, dry table.\n  - Small parts & magnets — keep away from mouths.\n  - Use *ONLY* the kit 9V battery (never wall sockets).\n  - Keep fingers clear of spinning fan blades.\n  - Pack all parts neatly after class.]],',
    ]
    if has_sc:
        lines.append(
            '  [#box(fill: rgb("#EFF6FB"), stroke: 0.7pt + rgb("#0B70B8"), inset: 8pt, radius: 4pt, width: 100%)[#text(8.5pt, weight: "bold", fill: rgb("#0B70B8"))[9×7 Magnet Board Guide]\n  - Columns *C0–C8* across, rows *R0–R6* down.\n  - Round silver rings are *magnets* (0 loose wires).\n  - *TOP*: Level 0 ring. *UNDER*: elevated ring (flat!). *BETWEEN*: L0+L2 middle slot.\n  - Blue highlight in step photos = *new part to add*.\n  - Plug *9V → OTG → USB* last!]]'
        )
    lines += [
        ')',
        '#v(4mm)',
        '#table(columns: (auto, auto, 1fr, auto, auto, auto), inset: 4pt, stroke: 0.45pt + rgb("#CBD5E1"), fill: (c, r) => if r == 0 { rgb("#0B70B8") } else if calc.even(r) { rgb("#F8FAFC") } else { white },',
        '  [#text(fill: white, weight: "bold")[No.]], [#text(fill: white, weight: "bold")[Kit]], [#text(fill: white, weight: "bold")[Activity]], [#text(fill: white, weight: "bold")[Steps]], [#text(fill: white, weight: "bold")[Level]], [#text(fill: white, weight: "bold")[Time]],',
    ]
    for idx, it in enumerate(items, 1):
        kl = {"magic_straws": "Magic Straws", "smart_sticks": "Smart Sticks", "smart_circuit": "Smart Circuit"}[it["kind"]]
        lines.append(f'  [{idx:02d}], [{kl}], [{t_esc(it["name"])}], [{len(it["steps"])}], [{t_esc(it["difficulty"].title())}], [{it["minutes"]}m],')
    lines += [')', '#pagebreak()']

    # ---- ACTIVITIES: VISUAL STEP-BY-STEP 3D BUILD CARDS (Matching Robotics Studio!) ----
    for idx, it in enumerate(items, 1):
        kit_lbl = {"magic_straws": "MAGIC STRAWS", "smart_sticks": "SMART STICKS", "smart_circuit": "SMART CIRCUIT"}[it["kind"]]
        st_obj = it.get("story", {})

        # Copy step images into Typst assets
        step_entries = []
        for si, s in enumerate(it["steps"], 1):
            src_img = it["step_imgs"][si - 1] if si - 1 < len(it["step_imgs"]) else None
            rel_img = None
            if src_img and src_img.exists():
                dst_name = f"a{idx:02d}_s{si:02d}.png"
                shutil.copy2(src_img, asset_dir / dst_name)
                rel_img = f"assets/{dst_name}"
            step_entries.append((s.get("step", si), s.get("title", ""), rel_img))

        has_sch = it["schematic"] is not None and it["schematic"].exists()
        sch_rel = None
        if has_sch:
            sn = f"a{idx:02d}_sch.svg"
            shutil.copy2(it["schematic"], asset_dir / sn)
            sch_rel = f"assets/{sn}"

        n = len(step_entries)
        hdr = f'#box(fill: rgb("#0B70B8"), inset: (x: 9pt, y: 5pt), radius: 4pt, width: 100%)[#grid(columns: (1fr, auto), align(left, text(10.5pt, weight: "bold", fill: white)[Activity {idx:02d} — {t_esc(it["name"])}]), align(right, text(7.6pt, fill: rgb("#FDE047"), weight: "bold")[{kit_lbl}  •  {n} STEPS  •  {it["minutes"]} MIN]))]'

        lines.append(hdr)
        lines.append('#v(2mm)')

        # Compact top info strip (Parts + Analogy + Power mount if Smart Circuit)
        if it["kind"] == "smart_circuit":
            pm = it["layout"].get("pos_mount", "top").upper()
            nm = it["layout"].get("neg_mount", "top").upper()
            pwr_line = f'Red (+) *C{it["layout"]["pos"][0]}, R{it["layout"]["pos"][1]} ({pm})*  |  Black (−) *C{it["layout"]["neg"][0]}, R{it["layout"]["neg"][1]} ({nm})*'
            note_extra = ""
            if it["layout"].get("requires_light"):
                note_extra = (
                    '  |  *Dark-ON:* ON in Dark, OFF in Light!'
                    if it["layout"].get("ldr_mode") == "dark_on_shunt" else
                    '  |  *Light-ON:* Shine Sun/Torch to activate!'
                )
            lines.append(f'#grid(columns: (1.55fr, 1fr), column-gutter: 6pt, [#box(fill: rgb("#F8FAFC"), stroke: 0.5pt + rgb("#CBD5E1"), inset: 5pt, radius: 4pt, width: 100%)[#text(7.2pt)[*Like home:* {t_esc(st_obj.get("analogy",""))}\\ *Power:* {pwr_line}{note_extra}\\ *Parts:* {t_esc(it["bom_text"])}]]], [#box(stroke: 0.5pt + rgb("#CBD5E1"), radius: 4pt, clip: true, width: 100%)[#image("{sch_rel}", width: 100%, height: 32mm, fit: "contain")]])')
        else:
            lines.append(f'#box(fill: rgb("#F8FAFC"), stroke: 0.5pt + rgb("#CBD5E1"), inset: 5.5pt, radius: 4pt, width: 100%)[#text(7.6pt)[*Like home:* {t_esc(st_obj.get("analogy",""))}\\ *Parts:* {t_esc(it["bom_text"])}]]')

        lines.append('#v(2.2mm)')
        lines.append(f'#text(8.6pt, weight: "bold", fill: rgb("#0B70B8"))[Step-by-Step Visual Connections  #text(7pt, fill: rgb("#64748B"), weight: "regular")[(Blue highlight = new part added at that step)]]')
        lines.append('#v(1.2mm)')

        # Clean responsive step grid sizing so EVERY step picture stays big, crisp & print-legible!
        if n <= 4:
            lines.append(build_step_grid_typst(step_entries, cols=2, img_max_h_mm=56 if it["kind"] != "smart_circuit" else 44, txt_pt="7.4pt"))
        elif n <= 6:
            lines.append(build_step_grid_typst(step_entries, cols=3, img_max_h_mm=34, txt_pt="6.8pt"))
        elif n <= 9:
            lines.append(build_step_grid_typst(step_entries, cols=3, img_max_h_mm=29, txt_pt="6.4pt"))
        elif n <= 12:
            lines.append(build_step_grid_typst(step_entries, cols=3, img_max_h_mm=24, txt_pt="6.0pt"))
        else:
            # Large multi-zone capstone (#50): split cleanly across 2 crisp pages so NO tiny unreadable boxes!
            mid = (n + 1) // 2
            lines.append(build_step_grid_typst(step_entries[:mid], cols=3, img_max_h_mm=26, txt_pt="6.1pt"))
            lines.append('#pagebreak()')
            lines.append(f'#text(9.5pt, weight: "bold", fill: rgb("#0B70B8"))[Activity {idx:02d} — {t_esc(it["name"])} (Steps {mid+1}–{n})]')
            lines.append('#v(2mm)')
            lines.append(build_step_grid_typst(step_entries[mid:], cols=3, img_max_h_mm=26, txt_pt="6.1pt"))

        # Compact result footer (zero bloat!)
        lines += [
            '#v(2.2mm)',
            '#grid(columns: (1.25fr, 0.75fr), column-gutter: 5pt,',
            f'  [#box(fill: rgb("#F8FAFC"), stroke: 0.5pt + rgb("#CBD5E1"), inset: 5.5pt, radius: 4pt, width: 100%)[#text(7.3pt)[*What Happens:* {t_esc(st_obj.get("what_happens",""))}\\ *Why It Works:* {t_esc(st_obj.get("why_it_works","")) }]]],',
            f'  [#box(fill: rgb("#EFF6FB"), stroke: 0.5pt + rgb("#0B70B8"), inset: 5.5pt, radius: 4pt, width: 100%)[#text(7.3pt)[*Try This:* {t_esc(st_obj.get("try_this",""))}\\ *Safety:* {t_esc(st_obj.get("safety_tip","")) }]]]',
            ')',
            '#v(1.8mm)',
            '#box(fill: rgb("#F0FDF4"), stroke: 0.5pt + rgb("#6AB42D"), inset: 5pt, radius: 4pt, width: 100%)[#grid(columns: (1fr, auto), align(left, text(7.4pt, fill: rgb("#166534"))[*Check-off:*  Built ☐   Tested ☐   Explained ☐]), align(right, text(7.2pt, fill: rgb("#505355"))[Teacher Sign: #box(width: 24mm, stroke: (bottom: 0.5pt + rgb("#505355")))[]]))]',
        ]
        if idx < len(items):
            lines.append('#pagebreak()')

    # ---- CERTIFICATE OF COMPLETION ----
    lines += [
        '#pagebreak()',
        '#v(20mm)',
        '#align(center)[#box(stroke: 2.2pt + rgb("#0B70B8"), inset: 22pt, radius: 6pt, width: 90%)[',
        '  #image("assets/logo.png", width: 68mm)',
        '  #v(5mm)#line(length: 62%, stroke: 1.8pt + rgb("#F37E20"))#v(8mm)',
        '  #text(23pt, weight: "bold", fill: rgb("#0B70B8"))[Certificate of Completion]',
        '  #v(6mm)#text(10.5pt, fill: rgb("#505355"))[Awarded to]#v(8mm)',
        '  #box(width: 108mm, stroke: (bottom: 0.9pt + rgb("#0F172A")))[]#v(3mm)',
        f'  #text(10pt, fill: rgb("#334155"))[for building, testing, and explaining all *{len(items)} activities*\\ in the *ENGAGE Grade {grade} Activity Book*.]',
        '  #v(14mm)',
        '  #grid(columns: (1fr, 1fr), column-gutter: 24pt, [#box(width: 54mm, stroke: (bottom: 0.6pt + rgb("#64748B")))[]\\ #text(8pt, fill: rgb("#505355"))[Teacher Signature]], [#box(width: 54mm, stroke: (bottom: 0.6pt + rgb("#64748B")))[]\\ #text(8pt, fill: rgb("#505355"))[Date & School Stamp]])',
        ']]',
    ]
    return "\n".join(lines)


def write_html_book(grade, items, out_path):
    title, ages, intro = GRADE_META[grade]
    logo_b64 = base64.b64encode((BRAND / "Logo Transparent.png").read_bytes()).decode()
    cards = []
    for idx, it in enumerate(items, 1):
        st = it.get("story", {})
        step_cards = []
        for si, s in enumerate(it["steps"], 1):
            src = it["step_imgs"][si - 1] if si - 1 < len(it["step_imgs"]) else None
            im = f'<img src="data:image/png;base64,{base64.b64encode(src.read_bytes()).decode()}" />' if (src and src.exists()) else ''
            step_cards.append(f'<div class="step-c"><div class="st-hd">STEP {s.get("step",si)}</div>{im}<p>{html.escape(s.get("title",""))}</p></div>')
        sch_html = ""
        if it["schematic"] is not None and it["schematic"].exists():
            sch_html = f'<img class="sch" src="data:image/svg+xml;base64,{base64.b64encode(it["schematic"].read_bytes()).decode()}" />'
        cards.append(f"""<article class="card">
          <div class="hd"><span>Activity {idx:02d} — {html.escape(it['name'])}</span><span class="tag">{html.escape(it['kind'].replace('_',' ').upper())} • {len(it['steps'])} STEPS • {it['minutes']}m</span></div>
          <div class="top-row"><div><strong>Like home:</strong> {html.escape(st.get('analogy',''))}<br/><strong>Parts:</strong> {html.escape(it['bom_text'])}</div>{sch_html}</div>
          <div class="step-grid">{''.join(step_cards)}</div>
          <div class="explain">
            <div><strong>What Happens:</strong> {html.escape(st.get('what_happens',''))}<br/><strong>Why It Works:</strong> {html.escape(st.get('why_it_works',''))}</div>
            <div class="try"><strong>Try This:</strong> {html.escape(st.get('try_this',''))}<br/><strong>Safety:</strong> {html.escape(st.get('safety_tip',''))}</div>
          </div>
        </article>""")
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
    <title>ENGAGE Grade {grade} Activity Book</title>
    <style>body{{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#f4f6f8;color:#1e293b;}}
    header{{background:#fff;border-bottom:3px solid #f37e20;padding:12px 24px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;}}
    header img{{height:32px;}} main{{max-width:1080px;margin:20px auto;padding:0 16px;}}
    .banner{{background:#0b70b8;color:#fff;border-radius:6px;padding:16px 20px;margin-bottom:16px;}}
    .card{{background:#fff;border:1px solid #dfe3e8;border-radius:6px;padding:14px;margin-bottom:16px;}}
    .hd{{display:flex;justify-content:space-between;align-items:center;background:#0b70b8;color:#fff;padding:8px 12px;border-radius:4px;font-weight:700;margin-bottom:10px;flex-wrap:wrap;gap:8px;font-size:13.5px;}}
    .tag{{background:#f37e20;padding:2px 7px;border-radius:3px;font-size:10.5px;}}
    .top-row{{display:grid;grid-template-columns:1.5fr 1fr;gap:10px;align-items:center;background:#f8fafc;border:1px solid #cbd5e1;padding:8px 10px;border-radius:4px;font-size:12px;line-height:1.5;margin-bottom:10px;}}
    .top-row .sch{{width:100%;max-height:140px;object-fit:contain;background:#fff;border:1px solid #cbd5e1;border-radius:4px;}}
    .step-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:8px;margin-bottom:10px;}}
    .step-c{{border:1px solid #cbd5e1;border-radius:4px;overflow:hidden;background:#fff;}}
    .st-hd{{background:#eff6fb;color:#0b70b8;font-weight:700;font-size:11px;padding:3px 7px;border-bottom:1px solid #cbd5e1;}}
    .step-c img{{width:100%;aspect-ratio:16/10;object-fit:contain;background:#f8fafc;display:block;}}
    .step-c p{{margin:0;padding:6px 7px;font-size:11.5px;line-height:1.38;}}
    .explain{{display:grid;grid-template-columns:1.2fr .8fr;gap:8px;font-size:12px;line-height:1.45;background:#f8fafc;border:1px solid #cbd5e1;padding:8px 10px;border-radius:4px;}}
    .try{{background:#eff6fb;border:1px solid #b8d7ee;padding:6px 8px;border-radius:4px;}}
    @media(max-width:720px){{.top-row,.explain{{grid-template-columns:1fr;}}}}
    </style></head><body>
    <header><img src="data:image/png;base64,{logo_b64}" alt="ENGAGE"/><strong>Grade {grade} Activity Book ({ages}) — Visual Step-by-Step Edition</strong></header>
    <main><div class="banner"><h1 style="margin:0 0 3px;font-size:20px;">Grade {grade}: {html.escape(title)}</h1><p style="margin:0;font-size:13px;">{html.escape(intro)} ({len(items)} activities)</p></div>
    {''.join(cards)}</main></body></html>"""
    out_path.write_text(doc, encoding="utf-8")


def write_epub3_book(grade, items, out_path):
    title, ages, _ = GRADE_META[grade]
    uid = str(uuid.uuid4())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with zipfile.ZipFile(out_path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>', '<item id="logo" href="images/logo.png" media-type="image/png"/>']
        z.write(BRAND / "Logo Transparent.png", "OEBPS/images/logo.png")
        spine, nav_lis = [], []
        for idx, it in enumerate(items, 1):
            aid = f"act{idx:02d}"
            st = it.get("story", {})
            step_blocks = []
            for si, s in enumerate(it["steps"], 1):
                src = it["step_imgs"][si - 1] if si - 1 < len(it["step_imgs"]) else None
                img_x = ""
                if src and src.exists():
                    iname = f"images/{aid}_s{si:02d}.png"
                    z.write(src, f"OEBPS/{iname}")
                    manifest.append(f'<item id="img_{aid}_{si}" href="{iname}" media-type="image/png"/>')
                    img_x = f'<p><img src="{iname}" alt="Step {si}" style="max-width:100%;"/></p>'
                step_blocks.append(f'<h4>Step {s.get("step",si)}</h4>{img_x}<p>{html.escape(s.get("title",""))}</p>')
            page = (
                f'<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml"><head><title>{html.escape(it["name"])}</title></head>'
                f'<body style="font-family:sans-serif;color:#1e293b;">'
                f'<h1 style="color:#0b70b8;">Activity {idx:02d}: {html.escape(it["name"])}</h1>'
                f'<p><b>Like home:</b> {html.escape(st.get("analogy",""))}</p>'
                f'<p><b>Parts:</b> {html.escape(it["bom_text"])}</p>'
                f'{"".join(step_blocks)}'
                f'<p><b>What Happens:</b> {html.escape(st.get("what_happens",""))}</p>'
                f'<p><b>Why It Works:</b> {html.escape(st.get("why_it_works",""))}</p>'
                f'<p><b>Try This:</b> {html.escape(st.get("try_this",""))}</p></body></html>'
            )
            z.writestr(f"OEBPS/{aid}.xhtml", page)
            manifest.append(f'<item id="{aid}" href="{aid}.xhtml" media-type="application/xhtml+xml"/>')
            spine.append(f'<itemref idref="{aid}"/>')
            nav_lis.append(f'<li><a href="{aid}.xhtml">{idx:02d}. {html.escape(it["name"])}</a></li>')
        nav = f'<?xml version="1.0" encoding="utf-8"?><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Contents</title></head><body><nav epub:type="toc"><h1>Grade {grade} Contents</h1><ol>{"".join(nav_lis)}</ol></nav></body></html>'
        opf = (
            f'<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">'
            f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">urn:uuid:{uid}</dc:identifier>'
            f'<dc:title>ENGAGE Grade {grade} Activity Book ({title})</dc:title>'
            f'<dc:creator>ENGAGE — THE YOUNGAGE</dc:creator><dc:language>en</dc:language>'
            f'<meta property="dcterms:modified">{now}</meta></metadata>'
            f'<manifest>{"".join(manifest)}</manifest><spine>{"".join(spine)}</spine></package>'
        )
        z.writestr("OEBPS/nav.xhtml", nav)
        z.writestr("OEBPS/content.opf", opf)


def write_docx_book(grade, items, out_path):
    title, ages, intro = GRADE_META[grade]
    def p(txt, bold=False, sz=19, color="1E293B", space=60):
        b = "<w:b/>" if bold else ""
        return f'<w:p><w:pPr><w:spacing w:after="{space}"/></w:pPr><w:r><w:rPr>{b}<w:color w:val="{color}"/><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve">{xesc(txt)}</w:t></w:r></w:p>'

    body = [
        p("ENGAGE — THE YOUNGAGE", True, 26, "0B70B8", 50),
        p(f"Grade {grade} Robotics & Electronics Activity Book ({ages})", True, 32, "F37E20", 100),
        p(f"{title} — {intro} ({len(items)} activities)", False, 20, "505355", 160),
    ]
    for idx, it in enumerate(items, 1):
        st = it.get("story", {})
        body.append(p(f"Activity {idx:02d} — {it['name']} ({it['kind'].replace('_',' ').upper()}, {len(it['steps'])} steps, {it['minutes']}m)", True, 24, "0B70B8", 70))
        body.append(p(f"Like home: {st.get('analogy','')}", True, 18, "4D9319", 45))
        body.append(p(f"Parts: {it['bom_text']}", False, 18, "505355", 45))
        for s in it["steps"]:
            body.append(p(f"  Step {s.get('step','')}: {s.get('title','')}", False, 18, "1E293B", 30))
        body.append(p(f"What Happens: {st.get('what_happens','')} | Why It Works: {st.get('why_it_works','')}", False, 18, "1E293B", 35))
        body.append(p(f"Try This: {st.get('try_this','')} | Safety: {st.get('safety_tip','')}", True, 18, "0B70B8", 160))

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:body>{"".join(body)}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="850" w:right="850" w:bottom="850" w:left="850"/></w:sectPr></w:body></w:document>'
    )
    ct = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>'
    )
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc_xml)


def main():
    sc_by_id, comp_names, curr = load_all()
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    b2b_rows = []
    b2c_lines = [
        "# ENGAGE — THE YOUNGAGE | B2C & B2B Grade 1–10 Visual Step-by-Step Activity Books",
        "",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "",
        "| Grade | SKU | Book Title | Age | Activities | Visual Step Cards | Kits Included | Print Format |",
        "| :---: | :---: | :--- | :---: | :---: | :---: | :--- | :---: |",
    ]

    for gobj in curr["grades"]:
        g = gobj["grade"]
        title, ages, _ = GRADE_META[g]
        items, buckets, skipped = collect_grade_items(gobj, sc_by_id, comp_names)
        if not items:
            continue
        gdir = OUT_ROOT / f"Grade_{g:02d}"
        tsrc = gdir / "_typst_src"
        assets = tsrc / "assets"
        if assets.exists():
            shutil.rmtree(assets)
        assets.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BRAND / "Logo Transparent.png", assets / "logo.png")
        shutil.copy2(BRAND / "Icon Watermark.png", assets / "icon.png")
        wm_b64 = base64.b64encode((BRAND / "Icon_Watermark_Subtle.png").read_bytes()).decode()
        (assets / "watermark.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1056 1046" width="1056" height="1046">'
            f'<image href="data:image/png;base64,{wm_b64}" width="1056" height="1046" opacity="0.04"/></svg>',
            encoding="utf-8",
        )

        stem = f"ENGAGE_Grade_{g:02d}_Activity_Book"
        dig_typ = tsrc / f"{stem}.typ"
        dig_pdf = gdir / f"{stem}.pdf"
        dig_typ.write_text(build_typst_book(g, items, buckets, assets, is_print=False), encoding="utf-8")
        r1 = subprocess.run(["typst", "compile", str(dig_typ), str(dig_pdf)], capture_output=True, text=True)
        if r1.returncode != 0:
            raise RuntimeError(f"G{g} Digital PDF failed: {r1.stderr}")

        prn_typ = tsrc / f"{stem}_Print.typ"
        prn_pdf = gdir / f"{stem}_Print.pdf"
        prn_typ.write_text(build_typst_book(g, items, buckets, assets, is_print=True), encoding="utf-8")
        r2 = subprocess.run(["typst", "compile", "--pdf-standard", "a-2b", str(prn_typ), str(prn_pdf)], capture_output=True, text=True)
        if r2.returncode != 0:
            raise RuntimeError(f"G{g} Print PDF failed: {r2.stderr}")

        write_epub3_book(g, items, gdir / f"{stem}.epub")
        write_html_book(g, items, gdir / f"{stem}.html")
        write_docx_book(g, items, gdir / f"{stem}.docx")

        tot_steps = sum(len(x["steps"]) for x in items)
        kits_str = ", ".join(f"{k.replace('_',' ').title()} ({len(v)})" for k, v in buckets.items() if v)
        sku = f"ETY-AB-G{g:02d}"
        manifest = {
            "sku": sku,
            "grade": g,
            "title": title,
            "ages": ages,
            "total_activities": len(items),
            "total_visual_step_cards": tot_steps,
            "kits": {k: len(v) for k, v in buckets.items() if v},
            "skipped_drafts": skipped,
            "formats": ["pdf", "print_pdf_a2b_216x303mm", "epub3", "html5", "docx"],
        }
        (gdir / "edition_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        b2b_rows.append([sku, f"Grade {g}", title, ages, len(items), tot_steps, kits_str, "; ".join(skipped) or "None", str(prn_pdf)])
        b2c_lines.append(f"| G{g} | `{sku}` | {title} | {ages} | {len(items)} | {tot_steps} | {kits_str} | PDF/A-2b (3mm bleed) |")
        print(f"  [OK] Grade {g:2d} ({len(items):2d} acts, {tot_steps:3d} step imgs) -> PDF {dig_pdf.stat().st_size//1024}KB | Print {prn_pdf.stat().st_size//1024}KB")

    with (OUT_ROOT / "B2B_School_Edition_Index.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["SKU", "Grade", "Title", "Age Group", "Total Activities", "Total Visual Step Cards", "Kits Included", "Skipped Drafts", "Print PDF Path"])
        w.writerows(b2b_rows)
    (OUT_ROOT / "B2C_Retail_Catalog_Summary.md").write_text("\n".join(b2c_lines) + "\n", encoding="utf-8")
    print(f"\nDONE: All 10 Combined Visual Step-by-Step Grade Books saved to {OUT_ROOT}")


if __name__ == "__main__":
    main()
