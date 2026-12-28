#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Smart Circuit Multi-Format Manual Publisher (Grades 1–10)

Single-source generator producing ALL 5 publishing formats per grade:
  1. Digital PDF          -> D:/RoboticsStudio/exports/smart_circuit/pdf/SC_Grade_<G>_Manual.pdf
  2. Print Book PDF       -> D:/RoboticsStudio/exports/smart_circuit/print/SC_Grade_<G>_Manual_Print.pdf
     (A4 + 3mm bleed = 216x303mm, PDF/A-2b)
  3. E-Book (EPUB 3)      -> D:/RoboticsStudio/exports/smart_circuit/epub/SC_Grade_<G>_Manual.epub
  4. Interactive HTML5    -> D:/RoboticsStudio/exports/smart_circuit/html/SC_Grade_<G>_Manual.html
  5. Editable Word (DOCX) -> D:/RoboticsStudio/exports/smart_circuit/docx/SC_Grade_<G>_Manual.docx

Uses ONLY approved brand assets (Logo Transparent.png, Icon Watermark.png, Icon_Watermark_Subtle.png).
Zero external pip dependencies — Typst 0.15.1 + Python stdlib!
"""

import base64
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
SC_PROD = DR / "products" / "smart_circuit"
OUT_ROOT = DR / "exports" / "smart_circuit"
BRAND = WS / "brand"

GRADE_META = {
    1:  ("Starter Spark",     "Ages 6–7",   "Observe glowing LEDs, spinning fans, and push buttons safely."),
    2:  ("Bright Explorer",   "Ages 7–8",   "Build everyday lights, buzzers, and light-sensing circuits."),
    3:  ("Circuit Builder",   "Ages 8–9",   "Master direct magnetic ring snapping and switch control."),
    4:  ("Young Engineer",    "Ages 9–10",  "Explore safety interlocks, dimmers, and parallel wiring."),
    5:  ("Logic Designer",    "Ages 10–11", "Compare series vs. parallel loads and basic AND/OR logic."),
    6:  ("Power Architect",   "Ages 11–12", "Investigate conductivity, resistance, and vehicle safety alarms."),
    7:  ("Sensor Specialist", "Ages 12–13", "Build water, rain, soil-moisture, and sunlight sensing systems."),
    8:  ("Systems Innovator", "Ages 13–14", "Combine capacitors, diodes, and multi-stage appliance logic."),
    9:  ("Applied Physicist", "Ages 14–15", "Measure series/parallel resistance behavior and RC timing."),
    10: ("Capstone Maker",    "Ages 15–16", "Integrate every Smart Circuit module into a 4-zone smart home board."),
}


def t_esc(s):
    return str(s).replace("\\", "\\\\").replace("#", "\\#").replace("[", "\\[").replace("]", "\\]").replace("$", "\\$").replace("*", "\\*").replace("_", "\\_")


def load_data():
    raw_a = (WS / "sc_activities_data.js").read_text(encoding="utf-8")
    acts = json.loads(raw_a[raw_a.index("["):raw_a.rindex("]") + 1])
    acts_by_id = {a["id"]: a for a in acts}

    raw_c = (WS / "smart_circuit_data.js").read_text(encoding="utf-8")
    comps = json.loads(raw_c[raw_c.index("["):raw_c.rindex("]") + 1])
    comp_names = {c["id"]: f"#{c['num']} {c['name']}" for c in comps}

    curr = json.loads((DR / "curriculum" / "grades_1_to_10.json").read_text(encoding="utf-8"))
    return acts_by_id, comp_names, curr


def build_typst_doc(grade, acts, comp_names, asset_dir, is_print=False):
    title, ages, intro = GRADE_META[grade]
    page_cfg = (
        'width: 216mm, height: 303mm, margin: (top: 19mm, bottom: 19mm, left: 19mm, right: 19mm)'
        if is_print else
        'paper: "a4", margin: (top: 16mm, bottom: 16mm, left: 16mm, right: 16mm)'
    )
    logo_rel = "assets/logo.png"
    wm_rel = "assets/watermark.svg"
    icon_rel = "assets/icon.png"

    lines = [
        f'#set document(title: "ENGAGE Smart Circuit Activity Manual — Grade {grade}", author: "ENGAGE — THE YOUNGAGE")',
        f'#set page({page_cfg}, background: place(center + horizon, image("{wm_rel}", width: 110mm, height: 110mm, fit: "contain")), '
        f'header: context [ #if counter(page).get().first() > 1 [ #grid(columns: (1fr, auto), align(left, text(8pt, fill: rgb("#0B70B8"), weight: "bold")[ENGAGE — THE YOUNGAGE | Smart Circuit Activity Manual • Grade {grade}]), align(right, image("{logo_rel}", height: 7mm))) #line(length: 100%, stroke: 0.7pt + rgb("#F37E20")) ] ], '
        f'footer: context [ #if counter(page).get().first() > 1 [ #line(length: 100%, stroke: 0.5pt + rgb("#CBD5E1")) #grid(columns: (1fr, auto), align(left, text(8pt, fill: rgb("#505355"))[Direct Magnetic Ring-to-Ring Assembly • 9V → OTG → USB]), align(right, text(8pt, fill: rgb("#0B70B8"), weight: "bold")[Page #counter(page).display()])) ] ])',
        '#set text(font: "Segoe UI", size: 9.5pt, fill: rgb("#1E293B"))',
        '#set par(leading: 0.58em)',
        # COVER PAGE
        '#align(center)[',
        '  #v(10mm)',
        f'  #image("{logo_rel}", width: 92mm)',
        '  #v(8mm)',
        '  #line(length: 75%, stroke: 3pt + rgb("#F37E20"))',
        '  #v(8mm)',
        f'  #box(fill: rgb("#0B70B8"), inset: (x: 14pt, y: 7pt), radius: 20pt)[#text(11pt, weight: "bold", fill: white)[GRADE {grade}  •  {t_esc(ages.upper())}]]',
        '  #v(6mm)',
        '  #text(28pt, weight: "bold", fill: rgb("#0B70B8"))[Smart Circuit\\ Activity Manual]',
        '  #v(4mm)',
        f'  #text(14pt, weight: "semibold", fill: rgb("#F37E20"))[{t_esc(title)}]',
        '  #v(5mm)',
        f'  #text(10.5pt, fill: rgb("#505355"))[{t_esc(intro)}]',
        '  #v(8mm)',
        f'  #image("{icon_rel}", width: 32mm)',
        '  #v(8mm)',
        f'  #box(fill: rgb("#F0F7FC"), stroke: 1.5pt + rgb("#0B70B8"), inset: 12pt, radius: 10pt)[#text(10pt, weight: "bold", fill: rgb("#0B70B8"))[{len(acts)} Direct-Snap Magnetic Activities  •  Zero Loose Jumper Wires\\ Powered by 9V Battery → OTG Socket → USB Cable]]',
        ']',
        '#pagebreak()',
        # TOC & SAFETY PAGE
        '#text(18pt, weight: "bold", fill: rgb("#0B70B8"))[How to Use This Manual & Safety]',
        '#line(length: 100%, stroke: 1.5pt + rgb("#F37E20"))',
        '#v(4mm)',
        '#box(fill: rgb("#FEF3C7"), stroke: 1pt + rgb("#F37E20"), inset: 10pt, radius: 8pt, width: 100%)[',
        '  #text(10pt, weight: "bold", fill: rgb("#92400E"))[Classroom Safety Rules]',
        '  - Always snap the circular metallic *MAGNET* rings firmly together — never force or bend plastic plates.',
        '  - Always include the *330Ω Resistor* in series with LEDs to protect them.',
        '  - Keep small magnets away from mouths and young siblings.',
        '  - Attach the *USB Power Cable* last: *TOP* on base-fixed (Level 0) rings, *UNDER* elevated (Level 1+) rings so modules sit flat!',
        '  - Disconnect the *9V Hi-Watt Battery* from the OTG Socket when done.',
        ']',
        '#v(6mm)',
        '#text(13pt, weight: "bold", fill: rgb("#0B70B8"))[Activities in Grade ' + str(grade) + ']',
        '#table(columns: (auto, 1fr, auto, auto), inset: 6pt, stroke: 0.5pt + rgb("#CBD5E1"), fill: (col, row) => if row == 0 { rgb("#0B70B8") } else if calc.even(row) { rgb("#F8FAFC") } else { white },',
        '  [#text(fill: white, weight: "bold")[No.]], [#text(fill: white, weight: "bold")[Activity Name]], [#text(fill: white, weight: "bold")[Level]], [#text(fill: white, weight: "bold")[Time]],',
    ]
    for a in acts:
        lines.append(f'  [\\#{a["num"]:02d}], [{t_esc(a["name"])}], [{t_esc(a["difficulty"])}], [{a["minutes"]}m],')
    lines.append(')')
    lines.append('#pagebreak()')

    # ONE CLEAN PAGE PER ACTIVITY
    for i, a in enumerate(acts):
        hero_dst = asset_dir / f"hero_{a['num']:02d}.png"
        hero_src = SC_PROD / a["id"] / "renders" / "hero.png"
        if hero_src.exists():
            shutil.copy2(hero_src, hero_dst)
        pm = a["layout"].get("pos_mount", "top").upper()
        nm = a["layout"].get("neg_mount", "top").upper()
        bom_txt = " • ".join(f"{comp_names.get(b['component_id'], b['component_id'])} ×{b['qty']}" for b in a["bom"])

        lines += [
            f'#box(fill: rgb("#0B70B8"), inset: (x: 10pt, y: 6pt), radius: 6pt, width: 100%)[#grid(columns: (1fr, auto), align(left, text(12.5pt, weight: "bold", fill: white)[Activity {a["num"]:02d} — {t_esc(a["name"])}]), align(right, text(9pt, fill: rgb("#FDE047"), weight: "bold")[{t_esc(a["difficulty"].upper())} • {a["minutes"]} MIN]))]',
            '#v(3mm)',
        ]
        if hero_dst.exists():
            lines.append(f'#align(center)[#box(stroke: 1pt + rgb("#CBD5E1"), radius: 8pt, clip: true)[#image("assets/hero_{a["num"]:02d}.png", width: 152mm)]]')
        lines += [
            '#v(3mm)',
            f'#box(fill: rgb("#F0F7FC"), stroke: 0.8pt + rgb("#0B70B8"), inset: 8pt, radius: 6pt, width: 100%)[#text(9pt, weight: "bold", fill: rgb("#0B70B8"))[Power Ring Mounting:]  Red (+) → *{pm}*  |  Black (−) → *{nm}*  |  0 Loose Jumper Wires]',
            '#v(2.0mm)' if a["layout"].get("requires_light") else '',
            ('#box(fill: rgb("#FEF3C7"), stroke: 0.8pt + rgb("#F37E20"), inset: 7pt, radius: 6pt, width: 100%)[#text(8.8pt, weight: "bold", fill: rgb("#92400E"))[Dark-ON Shunt (LDR):]  This circuit turns *ON automatically in Darkness* (50 kΩ) and turns *OFF in bright Sunlight or Torchlight* (~100 Ω shunts current safely past the LED).]'
             if a["layout"].get("ldr_mode") == "dark_on_shunt" else
             '#box(fill: rgb("#FEF3C7"), stroke: 0.8pt + rgb("#F37E20"), inset: 7pt, radius: 6pt, width: 100%)[#text(8.8pt, weight: "bold", fill: rgb("#92400E"))[Light Source Required (LDR):]  Use *Natural Light* (sunlight / window daylight) or *Man-Made Light* (torch / flashlight / desk lamp) aimed at the LDR. In darkness, the LDR stays high-resistance (OFF).]') if a["layout"].get("requires_light") else '',
            '#v(2.5mm)',
            f'*Overview:* {t_esc(a["desc"])} \\',
            f'*Learning Goal:* {t_esc(a["objective"])}',
            '#v(2.5mm)',
            f'#box(fill: rgb("#F8FAFC"), stroke: 0.6pt + rgb("#CBD5E1"), inset: 8pt, radius: 6pt, width: 100%)[#text(8.5pt, weight: "bold", fill: rgb("#505355"))[BILL OF MATERIALS:] #text(8.2pt)[{t_esc(bom_txt)}]]',
            '#v(3mm)',
            '#text(10.5pt, weight: "bold", fill: rgb("#0B70B8"))[Step-by-Step Build]',
        ]
        for st in a["steps"]:
            lines.append(f'- *Step {st["step"]}:* {t_esc(st["title"])}')
        lines += [
            '#v(3mm)',
            '#box(fill: rgb("#F0FDF4"), stroke: 0.8pt + rgb("#6AB42D"), inset: 8pt, radius: 6pt, width: 100%)[#grid(columns: (1fr, auto), align(left, text(9pt, fill: rgb("#166534"))[*Check-off:*  I built it! ☐   Tested! ☐   Explained how it works! ☐]), align(right, text(8.5pt, fill: rgb("#505355"))[Date: #box(width: 24mm, stroke: (bottom: 0.6pt + rgb("#505355")))[]]))]',
        ]
        if i < len(acts) - 1:
            lines.append('#pagebreak()')

    return "\n".join(lines)


def write_html_manual(grade, acts, comp_names, out_path):
    title, ages, intro = GRADE_META[grade]
    logo_b64 = base64.b64encode((BRAND / "Logo Transparent.png").read_bytes()).decode()
    cards = []
    for a in acts:
        hero_src = SC_PROD / a["id"] / "renders" / "hero.png"
        img_tag = f'<img src="data:image/png;base64,{base64.b64encode(hero_src.read_bytes()).decode()}" style="width:100%;border-radius:10px;border:1px solid #cbd5e1;" />' if hero_src.exists() else ""
        bom = " • ".join(f"{comp_names.get(b['component_id'], b['component_id'])} ×{b['qty']}" for b in a["bom"])
        steps = "".join(f"<li><strong>Step {s['step']}:</strong> {html.escape(s['title'])}</li>" for s in a["steps"])
        cards.append(f"""<article class="card">
          <div class="card-hd"><span>Activity {a['num']:02d} — {html.escape(a['name'])}</span><span class="tag">{a['difficulty'].upper()} • {a['minutes']} min</span></div>
          {img_tag}
          <div class="mount">USB (+) → <strong>{a['layout'].get('pos_mount','top').upper()}</strong> &nbsp;|&nbsp; USB (−) → <strong>{a['layout'].get('neg_mount','top').upper()}</strong> &nbsp;|&nbsp; 0 Loose Jumper Wires</div>
          <p><strong>Overview:</strong> {html.escape(a['desc'])}<br/><strong>Goal:</strong> {html.escape(a['objective'])}</p>
          <p class="bom"><strong>BOM:</strong> {html.escape(bom)}</p>
          <ul>{steps}</ul>
        </article>""")
    doc = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
    <title>ENGAGE Smart Circuit Manual — Grade {grade}</title>
    <style>body{{margin:0;font-family:Segoe UI,Arial,sans-serif;background:#f4f7fb;color:#1e293b;}}
    header{{background:#fff;border-bottom:4px solid #f37e20;padding:16px 24px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:12px;}}
    header img{{height:42px;}} main{{max-width:960px;margin:24px auto;padding:0 16px;}}
    .hero{{background:linear-gradient(135deg,#0b70b8,#08548c);color:#fff;border-radius:14px;padding:24px;margin-bottom:20px;}}
    .card{{background:#fff;border:1px solid #cbd5e1;border-radius:14px;padding:18px;margin-bottom:20px;box-shadow:0 4px 12px rgba(15,23,42,.05);}}
    .card-hd{{display:flex;justify-content:space-between;align-items:center;background:#0b70b8;color:#fff;padding:10px 14px;border-radius:9px;font-weight:700;margin-bottom:12px;flex-wrap:wrap;gap:8px;}}
    .tag{{background:#f37e20;padding:3px 10px;border-radius:999px;font-size:12px;}}
    .mount{{background:#f0f7fc;border:1px solid #0b70b8;color:#0b70b8;padding:7px 10px;border-radius:7px;font-size:13px;margin:10px 0;}}
    .bom{{font-size:13px;color:#505355;background:#f8fafc;padding:8px 10px;border-radius:7px;border:1px solid #e2e8f0;}}
    ul{{padding-left:18px;line-height:1.65;}}
    </style></head><body>
    <header><img src="data:image/png;base64,{logo_b64}" alt="ENGAGE"/><strong>Smart Circuit Manual — Grade {grade} ({ages})</strong></header>
    <main><div class="hero"><h1 style="margin:0 0 6px;">Grade {grade}: {html.escape(title)}</h1><p style="margin:0;">{html.escape(intro)} ({len(acts)} direct-snap activities)</p></div>
    {''.join(cards)}</main></body></html>"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")


def write_epub3(grade, acts, comp_names, out_path):
    title, ages, intro = GRADE_META[grade]
    uid = str(uuid.uuid4())
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
        manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>']
        spine = []
        nav_lis = []
        manifest.append('<item id="logo" href="images/logo.png" media-type="image/png"/>')
        z.write(BRAND / "Logo Transparent.png", "OEBPS/images/logo.png")
        for a in acts:
            aid = f"act{a['num']:02d}"
            hero_src = SC_PROD / a["id"] / "renders" / "hero.png"
            img_xhtml = ""
            if hero_src.exists():
                z.write(hero_src, f"OEBPS/images/{aid}.png")
                manifest.append(f'<item id="img_{aid}" href="images/{aid}.png" media-type="image/png"/>')
                img_xhtml = f'<p><img src="images/{aid}.png" alt="{html.escape(a["name"])}" style="max-width:100%;"/></p>'
            bom = ", ".join(f"{comp_names.get(b['component_id'], b['component_id'])} x{b['qty']}" for b in a["bom"])
            steps = "".join(f"<li><b>Step {s['step']}:</b> {html.escape(s['title'])}</li>" for s in a["steps"])
            page = (
                f'<?xml version="1.0" encoding="utf-8"?><!DOCTYPE html><html xmlns="http://www.w3.org/1999/xhtml"><head><title>{html.escape(a["name"])}</title></head>'
                f'<body style="font-family:sans-serif;color:#1e293b;">'
                f'<p><img src="images/logo.png" alt="ENGAGE" style="height:28px;"/></p>'
                f'<h1 style="color:#0b70b8;">Activity {a["num"]:02d}: {html.escape(a["name"])}</h1>'
                f'{img_xhtml}'
                f'<p><b>Power Ring Mounting:</b> Red (+) {a["layout"].get("pos_mount","top").upper()} | Black (-) {a["layout"].get("neg_mount","top").upper()}</p>'
                f'<p><b>Overview:</b> {html.escape(a["desc"])}</p>'
                f'<p><b>Goal:</b> {html.escape(a["objective"])}</p>'
                f'<p><b>BOM:</b> {html.escape(bom)}</p><ul>{steps}</ul></body></html>'
            )
            z.writestr(f"OEBPS/{aid}.xhtml", page)
            manifest.append(f'<item id="{aid}" href="{aid}.xhtml" media-type="application/xhtml+xml"/>')
            spine.append(f'<itemref idref="{aid}"/>')
            nav_lis.append(f'<li><a href="{aid}.xhtml">#{a["num"]:02d} {html.escape(a["name"])}</a></li>')
        nav = f'<?xml version="1.0" encoding="utf-8"?><html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Contents</title></head><body><nav epub:type="toc"><h1>Grade {grade} Contents</h1><ol>{"".join(nav_lis)}</ol></nav></body></html>'
        opf = (
            f'<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">'
            f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">urn:uuid:{uid}</dc:identifier>'
            f'<dc:title>ENGAGE Smart Circuit Manual — Grade {grade} ({title})</dc:title>'
            f'<dc:creator>ENGAGE — THE YOUNGAGE</dc:creator><dc:language>en</dc:language>'
            f'<meta property="dcterms:modified">{now}</meta></metadata>'
            f'<manifest>{"".join(manifest)}</manifest><spine>{"".join(spine)}</spine></package>'
        )
        z.writestr("OEBPS/nav.xhtml", nav)
        z.writestr("OEBPS/content.opf", opf)


def write_docx(grade, acts, comp_names, out_path):
    """Creates a clean, valid Microsoft Word OOXML (.docx) editable manual using stdlib only."""
    title, ages, intro = GRADE_META[grade]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    def p(txt, bold=False, sz=22, color="1E293B", space=100):
        btag = "<w:b/>" if bold else ""
        return f'<w:p><w:pPr><w:spacing w:after="{space}"/></w:pPr><w:r><w:rPr>{btag}<w:color w:val="{color}"/><w:sz w:val="{sz}"/></w:rPr><w:t xml:space="preserve">{xesc(txt)}</w:t></w:r></w:p>'

    body = [
        p("ENGAGE — THE YOUNGAGE", True, 28, "0B70B8", 80),
        p(f"Smart Circuit Activity Manual — Grade {grade} ({title} • {ages})", True, 36, "F37E20", 160),
        p(intro, False, 21, "505355", 160),
        p(f"Total Activities: {len(acts)} | Assembly: Direct Magnetic Ring-to-Ring Snap (0 Loose Jumper Wires) | Power: 9V Battery -> OTG Socket -> USB Cable", True, 20, "0B70B8", 220),
    ]
    for a in acts:
        bom = " • ".join(f"{comp_names.get(b['component_id'], b['component_id'])} x{b['qty']}" for b in a["bom"])
        body.append(p(f"Activity {a['num']:02d} — {a['name']} ({a['difficulty'].upper()}, {a['minutes']} min)", True, 28, "0B70B8", 100))
        body.append(p(f"Power Ring Mounting: Red (+) {a['layout'].get('pos_mount','top').upper()} | Black (-) {a['layout'].get('neg_mount','top').upper()}", True, 19, "F37E20", 60))
        body.append(p(f"Overview: {a['desc']}", False, 20, "1E293B", 60))
        body.append(p(f"Goal: {a['objective']}", False, 20, "1E293B", 60))
        body.append(p(f"BOM: {bom}", False, 19, "505355", 80))
        for st in a["steps"]:
            body.append(p(f"  • Step {st['step']}: {st['title']}", False, 20, "1E293B", 40))
        body.append(p("Check-off:  [ ] Built    [ ] Tested    [ ] Explained    Date: ____________", False, 19, "4D9319", 220))

    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f'<w:body>{"".join(body)}<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1000" w:right="1000" w:bottom="1000" w:left="1000"/></w:sectPr></w:body></w:document>'
    )
    content_types = (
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
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc_xml)


def main():
    acts_by_id, comp_names, curr = load_data()
    for sub in ("pdf", "print", "epub", "html", "docx", "typst_src"):
        (OUT_ROOT / sub).mkdir(parents=True, exist_ok=True)

    total_files = 0
    for gobj in curr["grades"]:
        g = gobj["grade"]
        sc_ids = [pid for pid in gobj["products"] if pid.startswith("sc_act_") and pid in acts_by_id]
        acts = [acts_by_id[pid] for pid in sc_ids]
        if not acts:
            continue
        tsrc = OUT_ROOT / "typst_src" / f"g{g}"
        assets = tsrc / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BRAND / "Logo Transparent.png", assets / "logo.png")
        shutil.copy2(BRAND / "Icon Watermark.png", assets / "icon.png")
        wm_b64 = base64.b64encode((BRAND / "Icon_Watermark_Subtle.png").read_bytes()).decode()
        (assets / "watermark.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1056 1046" width="1056" height="1046">'
            f'<image href="data:image/png;base64,{wm_b64}" width="1056" height="1046" opacity="0.05"/></svg>',
            encoding="utf-8",
        )

        # 1. Digital PDF
        dig_typ = tsrc / f"SC_Grade_{g}_Manual.typ"
        dig_pdf = OUT_ROOT / "pdf" / f"SC_Grade_{g}_Manual.pdf"
        dig_typ.write_text(build_typst_doc(g, acts, comp_names, assets, is_print=False), encoding="utf-8")
        r1 = subprocess.run(["typst", "compile", str(dig_typ), str(dig_pdf)], capture_output=True, text=True)
        if r1.returncode != 0:
            raise RuntimeError(f"Digital PDF G{g} failed: {r1.stderr}")

        # 2. Print Book PDF (216x303mm bleed, PDF/A-2b)
        prn_typ = tsrc / f"SC_Grade_{g}_Manual_Print.typ"
        prn_pdf = OUT_ROOT / "print" / f"SC_Grade_{g}_Manual_Print.pdf"
        prn_typ.write_text(build_typst_doc(g, acts, comp_names, assets, is_print=True), encoding="utf-8")
        r2 = subprocess.run(["typst", "compile", "--pdf-standard", "a-2b", str(prn_typ), str(prn_pdf)], capture_output=True, text=True)
        if r2.returncode != 0:
            raise RuntimeError(f"Print PDF G{g} failed: {r2.stderr}")

        # 3. EPUB 3
        epub_out = OUT_ROOT / "epub" / f"SC_Grade_{g}_Manual.epub"
        write_epub3(g, acts, comp_names, epub_out)

        # 4. Interactive HTML5
        html_out = OUT_ROOT / "html" / f"SC_Grade_{g}_Manual.html"
        write_html_manual(g, acts, comp_names, html_out)

        # 5. Editable DOCX
        docx_out = OUT_ROOT / "docx" / f"SC_Grade_{g}_Manual.docx"
        write_docx(g, acts, comp_names, docx_out)

        total_files += 5
        print(f"  [OK] Grade {g:2d} ({len(acts):2d} acts) -> PDF {dig_pdf.stat().st_size//1024}KB | Print {prn_pdf.stat().st_size//1024}KB | EPUB {epub_out.stat().st_size//1024}KB | HTML {html_out.stat().st_size//1024}KB | DOCX {docx_out.stat().st_size//1024}KB")

    print(f"\nDONE: Generated {total_files} branded ENGAGE Smart Circuit manuals across Grades 1–10!")


if __name__ == "__main__":
    main()
