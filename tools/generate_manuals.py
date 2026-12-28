#!/usr/bin/env python3
"""
Robotics Manual Studio — Multi-Format Activity Manual Publisher (Grades 1, 2 & 3)

Single-source generator producing 4 publishing formats for each grade:
  1. Digital Interactive PDF    -> D:/RoboticsStudio/exports/pdf/Grade_<G>_Activity_Manual.pdf
  2. Print-Ready Book PDF       -> D:/RoboticsStudio/exports/print/Grade_<G>_Activity_Manual_Print.pdf
     (A4 + 3mm bleed + mirror margins + copyright/ISBN page)
  3. E-Reader / E-Book (EPUB 3) -> D:/RoboticsStudio/exports/epub/Grade_<G>_Activity_Manual.epub
  4. Interactive HTML5 Manual   -> D:/RoboticsStudio/exports/html/Grade_<G>_Activity_Manual.html

Uses Typst (0.15.1) for PDFs + pure Python stdlib for valid EPUB 3 & standalone HTML5.
"""

import html
import json
import os
import re
import shutil
import subprocess
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

DATA_ROOT = Path(r"D:\RoboticsStudio")
WORKSPACE_ROOT = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
EXPORTS = DATA_ROOT / "exports"
TYPST_SRC_DIR = EXPORTS / "typst_src"

GRADE_PROFILES = {
    1: {
        "title": "Early Builder",
        "subtitle": "Shapes, Patterns & Simple Builds",
        "ages": "Ages 6–7",
        "accent": "#0284C7",
        "accent_light": "#E0F2FE",
        "accent_dark": "#075985",
        "tone": "visual_first",
        "intro": "Welcome, young builder! Every project in this book uses colorful Magic Straws or Smart Sticks. Look at the pictures, count your pieces, and ask a grown-up to help snap tricky pieces together.",
        "safety": [
            "Keep small yellow connectors and rods away from mouths.",
            "Always build on a flat table or clean floor mat.",
            "Ask a teacher or parent for help if a piece feels tight.",
            "Put every piece back inside the kit box when finished.",
        ],
        "prompt_heading": "Fun Try-It Question!",
        "check_label": "I built it! ☐",
        "teacher_note": "Focus on color recognition, counting parts, fine-motor snapping, and celebrating curiosity. Keep each session to 25–35 minutes.",
    },
    2: {
        "title": "Junior Builder",
        "subtitle": "Stability, Wheels & Creative Structures",
        "ages": "Ages 7–8",
        "accent": "#059669",
        "accent_light": "#D1FAE5",
        "accent_dark": "#065F46",
        "tone": "guided_why",
        "intro": "Ready to build bigger? In Grade 2, you will discover why houses need locked walls, why rockets use fins, and how wheels roll on axles. Follow each numbered step, then test your model!",
        "safety": [
            "Small parts warning: keep connectors away from younger siblings.",
            "Snap pieces gently — never bend rigid plastic frames until they crack.",
            "Keep moving models (rockets, wheels) clear of faces and eyes.",
            "Sort parts back by color and shape after every activity.",
        ],
        "prompt_heading": "Why Does It Work? (Test & Observe)",
        "check_label": "Built ☐   Tested ☐",
        "teacher_note": "Encourage students to predict what will happen before pushing, rolling, or blowing on their structure. Use the observation boxes for quick 1-sentence notes.",
    },
    3: {
        "title": "Explorer Builder",
        "subtitle": "Engineering, Forces, Bridges & Machines",
        "ages": "Ages 8–9",
        "accent": "#4F46E5",
        "accent_light": "#E0E7FF",
        "accent_dark": "#3730A3",
        "tone": "engineering_challenge",
        "intro": "Think like an engineer! Grade 3 challenges you to build geodesic domes, truss bridges, windmills, bicycles, helicopters, airplanes, and Ferris wheels. Predict, build, test, and improve your design.",
        "safety": [
            "Use safety precautions when testing spinning rotors or windmill blades near fans.",
            "Never overload a bridge with heavy glass or sharp objects — use coins, erasers, or small books.",
            "Inspect connectors for cracks before group load-testing challenges.",
            "Verify your Bill of Materials (BOM) before and after class.",
        ],
        "prompt_heading": "Engineering Challenge & Load Test",
        "check_label": "Built ☐   Tested ☐   Improved ☐",
        "teacher_note": "Run builds in teams of 2–3 students. Have teams record predictions vs. actual test results and explain why triangles resist collapse better than squares.",
    },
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


def typst_esc(s):
    s = str(s or "")
    # Escape Typst special characters cleanly
    for ch in ("\\", "#", "$", "*", "_", "`", "<", ">", "@", "[", "]", "~"):
        s = s.replace(ch, "\\" + ch)
    return s


def typst_path(p: Path):
    return str(p.resolve()).replace("\\", "/")


def rewrite_step_text(grade, title, category):
    """Age-appropriate micro-rewriting for Grade 1, 2 & 3."""
    t = title.strip()
    if grade == 1:
        # Short, friendly, active 1-sentence instruction
        return f"{t}."
    if grade == 2:
        kit_tip = "Press the blue straw snugly onto the yellow prong." if category == "magic_straws" else "Snap the C-clip straight onto the tube until it clicks."
        return f"{t}. {kit_tip}"
    kit_tip = "Check alignment so the structure stays square and balanced." if category == "magic_straws" else "Verify every C-clip grips tightly with even spacing before moving on."
    return f"{t}. {kit_tip}"


def load_grade_bundle(grade, curriculum, products_by_id):
    g_entry = next(g for g in curriculum["grades"] if g["grade"] == grade)
    prods = []
    for pid in g_entry["products"]:
        if pid in products_by_id:
            prods.append(products_by_id[pid])
    return g_entry, prods


# =====================================================================
# 1. TYPST GENERATOR (Digital PDF + Print-Ready Book PDF w/ Bleed)
# =====================================================================
def generate_typst_source(grade, profile, prods, print_mode=False):
    acc = profile["accent"]
    acc_l = profile["accent_light"]
    acc_d = profile["accent_dark"]

    # Also stage `bleed` safely for Typst 0.15 (omit bleed param if unsupported)
    assets_dir = TYPST_SRC_DIR / f"assets_g{grade}"
    assets_dir.mkdir(parents=True, exist_ok=True)

    def stage_img(src: Path, dest_name: str):
        if src.exists() and src.stat().st_size > 1000:
            dst = assets_dir / dest_name
            shutil.copy2(src, dst)
            return f"assets_g{grade}/{dest_name}"
        return None

    comp_grid = stage_img(DATA_ROOT / "cache" / "manual_assets" / "components_flatlay.png", "components_flatlay.png")
    ms_grid = stage_img(DATA_ROOT / "cache" / "manual_assets" / "magic_straws_showcase.png", "magic_straws_showcase.png")
    ss_grid = stage_img(DATA_ROOT / "cache" / "manual_assets" / "smart_sticks_showcase.png", "smart_sticks_showcase.png")

    page_setup = (
        """
#set page(
  width: 216mm,
  height: 303mm,
  margin: (inside: 25mm, outside: 19mm, top: 23mm, bottom: 23mm),
  header: context {
    if counter(page).get().first() > 2 [
      #set text(size: 8pt, fill: rgb("#64748B"))
      #if calc.even(counter(page).get().first()) [
        #text(weight: "bold")[GRADE """ + str(grade) + """ ACTIVITY MANUAL] #h(1fr) Robotics Manual Studio
      ] else [
        """ + typst_esc(profile["title"]) + """ Edition #h(1fr) #text(weight: "bold")[PRINT EDITION]
      ]
      #v(-4pt)
      #line(length: 100%, stroke: 0.5pt + rgb("#CBD5E1"))
    ]
  },
  footer: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: rgb("#64748B"))
      #line(length: 100%, stroke: 0.4pt + rgb("#E2E8F0"))
      #v(2pt)
      #h(1fr) Page #counter(page).display() #h(1fr)
    ]
  }
)
"""
        if print_mode
        else """
#set page(
  paper: "a4",
  margin: (x: 16mm, top: 18mm, bottom: 18mm),
  header: context {
    if counter(page).get().first() > 2 [
      #set text(size: 8pt, fill: rgb("#64748B"))
      #text(weight: "bold", fill: rgb(""" + f'"{acc_d}"' + """))[GRADE """ + str(grade) + """ • """ + typst_esc(profile["title"].upper()) + """]
      #h(1fr)
      Magic Straws & Smart Sticks Activity Manual
      #v(-4pt)
      #line(length: 100%, stroke: 0.6pt + rgb("#CBD5E1"))
    ]
  },
  footer: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: rgb("#64748B"))
      #line(length: 100%, stroke: 0.4pt + rgb("#E2E8F0"))
      #v(2pt)
      Robotics Manual Studio — 2026–2027 Edition #h(1fr) Page #counter(page).display()
    ]
  }
)
"""
    )

    lines = [
        page_setup,
        '#set text(font: ("Segoe UI", "Arial"), size: 10pt, fill: rgb("#0F172A"))',
        "#set par(leading: 0.62em)",
        "",
        "// --- COVER PAGE ---",
        f"#rect(width: 100%, height: 100%, fill: rgb(\"{acc_l}\"), stroke: none, inset: 14mm)[",
        f"  #rect(width: 100%, fill: rgb(\"{acc}\"), radius: 8pt, inset: (x: 10pt, y: 8pt))[",
        f"    #text(size: 11pt, weight: \"bold\", fill: white, tracking: 1.5pt)[ROBOTICS MANUAL STUDIO  •  STEM ACTIVITY SERIES]",
        "  ]",
        "  #v(20mm)",
        f"  #text(size: 46pt, weight: \"bold\", fill: rgb(\"{acc_d}\"))[Grade {grade}]",
        "  #v(-4mm)",
        "  #text(size: 26pt, weight: \"bold\", fill: rgb(\"#0F172A\"))[Activity Manual]",
        "  #v(4mm)",
        f"  #text(size: 15pt, weight: \"medium\", fill: rgb(\"{acc_d}\"))[{typst_esc(profile['title'])} — {typst_esc(profile['subtitle'])}]",
        "  #v(2mm)",
        f"  #text(size: 11pt, fill: rgb(\"#334155\"))[{typst_esc(profile['ages'])}  •  {len(prods)} Hands-On Builds  •  Magic Straws & Smart Sticks]",
        "  #v(10mm)",
    ]

    # Put hero showcase collage on the cover!
    if ms_grid and ss_grid:
        lines += [
            "  #grid(columns: (1fr, 1fr), gutter: 6mm,",
            f"    box(radius: 8pt, clip: true, stroke: 1.5pt + white)[#image(\"{ms_grid}\", width: 100%)],",
            f"    box(radius: 8pt, clip: true, stroke: 1.5pt + white)[#image(\"{ss_grid}\", width: 100%)],",
            "  )",
        ]
    lines += [
        "  #v(1fr)",
        f"  #rect(width: 100%, fill: white, radius: 6pt, stroke: 1pt + rgb(\"{acc}\"), inset: 6mm)[",
        "    #grid(columns: (1fr, auto), gutter: 4mm,",
        f"      [#text(weight: \"bold\", fill: rgb(\"{acc_d}\"))[2026–2027 Student Edition]" + (" — Print-Ready Book Format (A4 + 3mm Bleed)" if print_mode else " — Digital Interactive Edition") + "\\\n       #text(size: 8.5pt, fill: rgb(\"#64748B\"))[Includes 3D step-by-step assembly guides, BOM checklists & STEM experiments.]],",
        f"      [#rect(fill: rgb(\"{acc_d}\"), radius: 4pt, inset: (x: 8pt, y: 5pt))[#text(fill: white, size: 9pt, weight: \"bold\")[{len(prods)} PROJECTS]]]",
        "    )",
        "  ]",
        "]",
        "#pagebreak()",
        "",
        "// --- COPYRIGHT & WELCOME PAGE ---",
        f"#text(size: 18pt, weight: \"bold\", fill: rgb(\"{acc_d}\"))[Welcome & How to Use This Manual]",
        "#v(3mm)",
        f"#rect(width: 100%, fill: rgb(\"{acc_l}\"), radius: 6pt, inset: 5mm)[{typst_esc(profile['intro'])}]",
        "#v(5mm)",
        "#text(size: 13pt, weight: \"bold\")[Safety First!]",
        "#v(1mm)",
        *[f"- #text(size: 9.5pt)[{typst_esc(s)}]" for s in profile["safety"]],
        "#v(5mm)",
        f"#rect(width: 100%, fill: rgb(\"#FEF3C7\"), stroke: 0.8pt + rgb(\"#F59E0B\"), radius: 6pt, inset: 4mm)[",
        "  #text(weight: \"bold\", fill: rgb(\"#92400E\"))[Teacher / Parent Tip:] ",
        f"  #text(size: 9pt, fill: rgb(\"#78350F\"))[{typst_esc(profile['teacher_note'])}]",
        "]",
        "#v(5mm)",
    ]
    if comp_grid:
        lines += [
            "#text(size: 13pt, weight: \"bold\")[Meet Your Kit Components]",
            "#v(2mm)",
            f"#align(center)[#box(radius: 6pt, clip: true, stroke: 0.7pt + rgb(\"#CBD5E1\"))[#image(\"{comp_grid}\", width: 88%)]]",
            "#v(2mm)",
        ]
    lines += [
        "#v(1fr)",
        "#line(length: 100%, stroke: 0.5pt + rgb(\"#CBD5E1\"))",
        "#text(size: 7.8pt, fill: rgb(\"#64748B\"))[",
        f"  *Robotics Manual Studio — Grade {grade} Activity Manual*  |  Edition: 2026–2027  |  Generated: {datetime.now().strftime('%Y-%m-%d')}  |  ISBN: `[TBD-PUBLISHER-ISBN]`\\\n",
        "  Note: 3D step illustrations are generated from parametric digital kit models; re-compile after updating ruler-calibrated kit dimensions in `D:\\RoboticsStudio`.",
        "]",
        "#pagebreak()",
        "",
        "// --- TABLE OF CONTENTS ---",
        f"#text(size: 20pt, weight: \"bold\", fill: rgb(\"{acc_d}\"))[Contents]",
        "#v(3mm)",
        "#outline(title: none, indent: auto, depth: 1)",
        "#pagebreak()",
    ]

    # --- PROJECT CHAPTERS ---
    for idx, prod in enumerate(prods, 1):
        pid = prod["id"]
        cat = prod["category"]
        kit_label = "Magic Straws" if cat == "magic_straws" else "Smart Sticks Building Blocks"
        ren_dir = DATA_ROOT / "products" / cat / pid / "renders"
        hero_img = stage_img(ren_dir / "hero.png", f"{pid}_hero.png")

        lines += [
            f"= Project {idx}: {typst_esc(prod['name'])}",
            f"#rect(width: 100%, fill: rgb(\"{acc_l}\"), stroke: (left: 4pt + rgb(\"{acc}\")), radius: 4pt, inset: 4mm)[",
            "  #grid(columns: (1fr, auto), gutter: 4mm,",
            f"    [#text(size: 8.5pt, weight: \"bold\", fill: rgb(\"{acc_d}\"))[{kit_label.upper()}  •  {typst_esc(prod['difficulty'].upper())}  •  {prod['minutes']} MIN]\\\n     #text(size: 9pt)[{typst_esc(prod['experiment'])}]],",
            f"    [#text(size: 8.5pt, weight: \"bold\", fill: rgb(\"{acc_d}\"))[{typst_esc(profile['check_label'])}]]",
            "  )",
            "]",
            "#v(3mm)",
            "#grid(columns: (1.15fr, 0.85fr), gutter: 5mm,",
        ]
        if hero_img:
            lines.append(f"  [#box(radius: 6pt, clip: true, stroke: 0.7pt + rgb(\"#CBD5E1\"))[#image(\"{hero_img}\", width: 100%)]],")
        else:
            lines.append("  [#rect(width: 100%, height: 48mm, fill: rgb(\"#F1F5F9\"))[3D Hero Render]],")

        # BOM & Learning Objectives column
        bom_rows = []
        for b in prod.get("bom", []):
            cname = COMP_DISPLAY.get(b["component_id"], b["component_id"])
            bom_rows.append(f"[{typst_esc(cname)}], [*{b['qty']}*],")
        obj_bullets = "\n".join(f"    - {typst_esc(o)}" for o in prod.get("objectives", []))
        lines += [
            "  [",
            "    #text(size: 9.5pt, weight: \"bold\")[Parts You Need (BOM)]",
            "    #table(columns: (1fr, auto), inset: 4pt, stroke: 0.4pt + rgb(\"#CBD5E1\"),",
            f"      fill: (_, y) => if y == 0 {{ rgb(\"{acc_l}\") }},",
            "      [*Component*], [*Qty*],",
            *[f"      {row}" for row in bom_rows],
            "    )",
            "    #v(2mm)",
            "    #text(size: 9.5pt, weight: \"bold\")[What You Will Learn]",
            "    #set text(size: 8.8pt)",
            obj_bullets,
            "  ]",
            ")",
            "#v(4mm)",
            "#text(size: 12pt, weight: \"bold\")[Step-by-Step Build Guide]",
            "#v(2mm)",
        ]

        # 2-column visual step cards!
        step_cells = []
        for s in prod["steps"]:
            sn = s["step"]
            s_img = stage_img(ren_dir / f"step_{sn}.png", f"{pid}_step_{sn}.png")
            st_text = rewrite_step_text(grade, s["title"], cat)
            img_block = (
                f"#box(radius: 4pt, clip: true, stroke: 0.5pt + rgb(\"#CBD5E1\"))[#image(\"{s_img}\", width: 100%)]"
                if s_img
                else "#rect(width: 100%, height: 32mm, fill: rgb(\"#F1F5F9\"))[Step Render]"
            )
            step_cells.append(
                f"  rect(width: 100%, fill: white, stroke: 0.6pt + rgb(\"#CBD5E1\"), radius: 5pt, inset: 3mm)[\n"
                f"    #rect(fill: rgb(\"{acc}\"), radius: 3pt, inset: (x: 6pt, y: 2pt))[#text(fill: white, size: 8pt, weight: \"bold\")[STEP {sn}]]\n"
                f"    #v(1.5mm)\n"
                f"    {img_block}\n"
                f"    #v(1.5mm)\n"
                f"    #text(size: 8.5pt)[{typst_esc(st_text)}]\n"
                f"  ]"
            )
        lines += [
            "#grid(columns: (1fr, 1fr), gutter: 4mm,",
            ",\n".join(step_cells),
            ")",
            "#v(4mm)",
            f"#rect(width: 100%, fill: rgb(\"#F0FDF4\"), stroke: 0.7pt + rgb(\"#10B981\"), radius: 5pt, inset: 4mm)[",
            f"  #text(weight: \"bold\", fill: rgb(\"#065F46\"), size: 9.5pt)[{typst_esc(profile['prompt_heading'])}]",
            "  #v(1.5mm)",
            f"  #text(size: 9pt)[{typst_esc(prod['experiment'])}]",
        ]
        if grade == 1:
            lines.append("  #v(2mm) #text(size: 8.5pt, fill: rgb(\"#065F46\"))[Circle one:  😊 Easy    🤔 Medium    🤩 Super Fun!]")
        elif grade == 2:
            lines.append("  #v(3mm) #text(size: 8.5pt, fill: rgb(\"#475569\"))[What I saw happen:] #v(2mm) #line(length: 100%, stroke: 0.4pt + rgb(\"#94A3B8\"))")
        else:
            lines += [
                "  #v(2mm)",
                "  #table(columns: (1fr, 1fr, 1fr), inset: 5pt, stroke: 0.4pt + rgb(\"#86EFAC\"),",
                "    [*My Prediction*], [*Test Result*], [*How I Would Improve It*],",
                "    [#v(8mm)], [#v(8mm)], [#v(8mm)],",
                "  )",
            ]
        lines.append("]")
        if idx < len(prods):
            lines.append("#pagebreak()")

    # Certificate page at the back!
    lines += [
        "#pagebreak()",
        f"#align(center + horizon)[#rect(width: 92%, fill: rgb(\"{acc_l}\"), stroke: 3pt + rgb(\"{acc}\"), radius: 10pt, inset: 14mm)[",
        f"  #text(size: 11pt, weight: \"bold\", fill: rgb(\"{acc_d}\"), tracking: 2pt)[CERTIFICATE OF ACHIEVEMENT]",
        "  #v(6mm)",
        "  #text(size: 12pt)[This certifies that]",
        "  #v(10mm)",
        "  #line(length: 75%, stroke: 1pt + rgb(\"#334155\"))",
        "  #v(3mm)",
        f"  #text(size: 11pt)[completed the *Grade {grade} {typst_esc(profile['title'])}* Robotics Activity Manual!]",
        "  #v(10mm)",
        f"  #grid(columns: (1fr, 1fr), gutter: 14mm, [#line(length: 100%, stroke: 0.6pt)\\ Date], [#line(length: 100%, stroke: 0.6pt)\\ Teacher / Mentor])",
        "]]",
    ]

    suffix = "_Print" if print_mode else ""
    typ_file = TYPST_SRC_DIR / f"Grade_{grade}_Activity_Manual{suffix}.typ"
    typ_file.write_text("\n".join(lines), encoding="utf-8")
    return typ_file


def compile_typst(typ_file: Path, pdf_out: Path, pdf_standard=None):
    pdf_out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["typst", "compile", str(typ_file), str(pdf_out)]
    if pdf_standard:
        cmd.extend(["--pdf-standard", pdf_standard])
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        print(f"  [TYPST ERROR] {typ_file.name}: {res.stderr.strip()[:400]}")
        return False
    return True


# =====================================================================
# 2. EPUB 3 E-BOOK BUILDER (Pure Python, Standard Valid ZIP)
# =====================================================================
def generate_epub3(grade, profile, prods, out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    book_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_DNS, f'robotics-studio-grade-{grade}-2026')}"
    acc = profile["accent"]
    acc_l = profile["accent_light"]
    acc_d = profile["accent_dark"]

    css = f"""
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; line-height: 1.5; color: #0f172a; margin: 1em; }}
h1 {{ color: {acc_d}; border-bottom: 3px solid {acc}; padding-bottom: 0.25em; }}
h2 {{ color: {acc_d}; margin-top: 1.2em; }}
.cover {{ background: {acc_l}; border: 3px solid {acc}; border-radius: 12px; padding: 2em; text-align: center; }}
.banner {{ background: {acc_l}; border-left: 5px solid {acc}; padding: 0.8em 1em; margin: 1em 0; }}
.exp {{ background: #f0fdf4; border: 1px solid #10b981; border-radius: 8px; padding: 0.9em; margin: 1em 0; }}
.step {{ border: 1px solid #cbd5e1; border-radius: 8px; padding: 0.8em; margin: 0.8em 0; page-break-inside: avoid; }}
.pill {{ display: inline-block; background: {acc}; color: #fff; font-weight: bold; font-size: 0.8em; padding: 0.2em 0.6em; border-radius: 4px; }}
img {{ max-width: 100%; height: auto; border-radius: 6px; border: 1px solid #cbd5e1; display: block; margin: 0.5em 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 0.6em 0; font-size: 0.92em; }}
th, td {{ border: 1px solid #cbd5e1; padding: 0.4em 0.6em; text-align: left; }}
th {{ background: {acc_l}; }}
""".strip()

    def xhtml_wrap(title, body):
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en">\n'
            f'<head><meta charset="utf-8"/><title>{html.escape(title)}</title>'
            '<link rel="stylesheet" type="text/css" href="style.css"/></head>\n'
            f'<body>{body}</body></html>'
        )

    manifest = [
        ('style', 'style.css', 'text/css'),
        ('nav', 'nav.xhtml', 'application/xhtml+xml', 'nav'),
        ('cover', 'cover.xhtml', 'application/xhtml+xml'),
    ]
    spine = ['cover']
    files = {}

    # Cover
    cover_body = (
        f'<div class="cover"><p class="pill">ROBOTICS MANUAL STUDIO</p>'
        f'<h1>Grade {grade} Activity Manual</h1>'
        f'<h2>{html.escape(profile["title"])} — {html.escape(profile["subtitle"])}</h2>'
        f'<p><strong>{html.escape(profile["ages"])}</strong> • {len(prods)} Hands-On Builds • Magic Straws &amp; Smart Sticks</p>'
        f'<p>{html.escape(profile["intro"])}</p>'
        '<h3>Safety First</h3><ul>'
        + ''.join(f'<li>{html.escape(s)}</li>' for s in profile["safety"])
        + '</ul></div>'
    )
    files['OEBPS/cover.xhtml'] = xhtml_wrap(f'Grade {grade} Cover', cover_body)

    nav_links = ['<li><a href="cover.xhtml">Cover &amp; Safety</a></li>']

    for idx, prod in enumerate(prods, 1):
        pid = prod["id"]
        cat = prod["category"]
        kit_label = "Magic Straws" if cat == "magic_straws" else "Smart Sticks Building Blocks"
        ren_dir = DATA_ROOT / "products" / cat / pid / "renders"

        parts_html = []
        # Hero image
        hero_src = ren_dir / "hero.png"
        if hero_src.exists():
            img_name = f"images/{pid}_hero.png"
            files[f"OEBPS/{img_name}"] = hero_src.read_bytes()
            manifest.append((f"img_{pid}_hero", img_name, "image/png"))
            parts_html.append(f'<img src="{img_name}" alt="{html.escape(prod["name"])}"/>')

        bom_rows = ''.join(
            f'<tr><td>{html.escape(COMP_DISPLAY.get(b["component_id"], b["component_id"]))}</td><td><strong>{b["qty"]}</strong></td></tr>'
            for b in prod.get("bom", [])
        )
        objs = ''.join(f'<li>{html.escape(o)}</li>' for o in prod.get("objectives", []))
        parts_html.append(f'<div class="banner"><strong>{kit_label}</strong> • {html.escape(prod["difficulty"])} • {prod["minutes"]} min • {html.escape(profile["check_label"])}</div>')
        parts_html.append(f'<h2>Parts You Need (BOM)</h2><table><tr><th>Component</th><th>Qty</th></tr>{bom_rows}</table>')
        parts_html.append(f'<h2>What You Will Learn</h2><ul>{objs}</ul>')
        parts_html.append('<h2>Step-by-Step Build Guide</h2>')

        for s in prod["steps"]:
            sn = s["step"]
            s_src = ren_dir / f"step_{sn}.png"
            img_tag = ''
            if s_src.exists():
                sname = f"images/{pid}_step_{sn}.png"
                files[f"OEBPS/{sname}"] = s_src.read_bytes()
                manifest.append((f"img_{pid}_s{sn}", sname, "image/png"))
                img_tag = f'<img src="{sname}" alt="Step {sn}"/>'
            parts_html.append(
                f'<div class="step"><span class="pill">STEP {sn}</span>{img_tag}'
                f'<p>{html.escape(rewrite_step_text(grade, s["title"], cat))}</p></div>'
            )

        parts_html.append(f'<div class="exp"><strong>{html.escape(profile["prompt_heading"])}</strong><p>{html.escape(prod["experiment"])}</p></div>')
        chap_file = f"ch_{idx:02d}_{pid}.xhtml"
        chap_id = f"ch_{idx:02d}"
        chap_title = f"Project {idx}: {prod['name']}"
        files[f"OEBPS/{chap_file}"] = xhtml_wrap(chap_title, f"<h1>{html.escape(chap_title)}</h1>" + ''.join(parts_html))
        manifest.append((chap_id, chap_file, "application/xhtml+xml"))
        spine.append(chap_id)
        nav_links.append(f'<li><a href="{chap_file}">{html.escape(chap_title)}</a></li>')

    files['OEBPS/style.css'] = css
    files['OEBPS/nav.xhtml'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en">\n'
        f'<head><meta charset="utf-8"/><title>Contents</title><link rel="stylesheet" type="text/css" href="style.css"/></head>\n'
        f'<body><nav epub:type="toc"><h1>Grade {grade} Contents</h1><ol>{"".join(nav_links)}</ol></nav></body></html>'
    )

    m_xml = []
    for item in manifest:
        iid, href, mtype = item[0], item[1], item[2]
        props = f' properties="{item[3]}"' if len(item) > 3 else ''
        m_xml.append(f'    <item id="{iid}" href="{href}" media-type="{mtype}"{props}/>')
    s_xml = [f'    <itemref idref="{iid}"/>' for iid in spine]

    files['OEBPS/content.opf'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">\n'
        '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'    <dc:identifier id="uid">{book_id}</dc:identifier>\n'
        f'    <dc:title>Grade {grade} Robotics Activity Manual — {html.escape(profile["title"])}</dc:title>\n'
        '    <dc:creator>Robotics Manual Studio</dc:creator>\n'
        '    <dc:language>en</dc:language>\n'
        f'    <meta property="dcterms:modified">{datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}</meta>\n'
        '  </metadata>\n'
        '  <manifest>\n' + '\n'.join(m_xml) + '\n  </manifest>\n'
        '  <spine>\n' + '\n'.join(s_xml) + '\n  </spine>\n'
        '</package>'
    )
    files['META-INF/container.xml'] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>\n'
        '</container>'
    )

    with zipfile.ZipFile(out_path, 'w') as zf:
        # EPUB spec: mimetype MUST be first & uncompressed
        zf.writestr('mimetype', 'application/epub+zip', compress_type=zipfile.ZIP_STORED)
        for path_in_zip, content in files.items():
            zf.writestr(path_in_zip, content, compress_type=zipfile.ZIP_DEFLATED)


# =====================================================================
# 3. INTERACTIVE HTML5 ACTIVITY MANUAL
# =====================================================================
def generate_html5(grade, profile, prods, out_path: Path):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    acc = profile["accent"]
    acc_l = profile["accent_light"]
    acc_d = profile["accent_dark"]

    cards = []
    nav_items = []
    for idx, prod in enumerate(prods, 1):
        pid = prod["id"]
        cat = prod["category"]
        kit_label = "Magic Straws" if cat == "magic_straws" else "Smart Sticks"
        hero_rel = f"../../products/{cat}/{pid}/renders/hero.png"
        nav_items.append(f'<a href="#proj-{idx}">{idx}. {html.escape(prod["name"])}</a>')
        bom_rows = ''.join(
            f'<tr><td>{html.escape(COMP_DISPLAY.get(b["component_id"], b["component_id"]))}</td><td><strong>{b["qty"]}</strong></td></tr>'
            for b in prod.get("bom", [])
        )
        steps_html = ''.join(
            f'<div class="step-box"><div class="step-pill">STEP {s["step"]}</div>'
            f'<img src="../../products/{cat}/{pid}/renders/step_{s["step"]}.png" alt="Step {s["step"]}"/>'
            f'<p>{html.escape(rewrite_step_text(grade, s["title"], cat))}</p></div>'
            for s in prod["steps"]
        )
        cards.append(f'''
        <section id="proj-{idx}" class="proj-card">
          <div class="proj-head">
            <div>
              <span class="tag">{kit_label}</span>
              <span class="tag">{html.escape(prod["difficulty"])}</span>
              <span class="tag">{prod["minutes"]} min</span>
              <h2>Project {idx}: {html.escape(prod["name"])}</h2>
            </div>
            <label class="done-chk"><input type="checkbox" data-key="g{grade}_{pid}"/> Completed</label>
          </div>
          <div class="hero-grid">
            <img class="hero-img" src="{hero_rel}" alt="{html.escape(prod["name"])}"/>
            <div>
              <h3>Parts Needed (BOM)</h3>
              <table><tr><th>Component</th><th>Qty</th></tr>{bom_rows}</table>
              <h3>What You Will Learn</h3>
              <ul>{"".join(f"<li>{html.escape(o)}</li>" for o in prod.get("objectives", []))}</ul>
            </div>
          </div>
          <h3>Step-by-Step Build Guide</h3>
          <div class="steps-grid">{steps_html}</div>
          <div class="exp-box"><strong>{html.escape(profile["prompt_heading"])}</strong><p>{html.escape(prod["experiment"])}</p></div>
        </section>''')

    grade_links = ' | '.join(
        f'<a href="Grade_{g}_Activity_Manual.html" class="{"active-g" if g == grade else ""}">Grade {g}</a>'
        for g in (1, 2, 3)
    )

    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/><meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>Grade {grade} Robotics Activity Manual — {html.escape(profile["title"])}</title>
<style>
  *{{box-sizing:border-box}}
  body{{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#f8fafc;color:#0f172a;line-height:1.5}}
  header{{background:{acc_d};color:#fff;padding:18px 24px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}}
  header h1{{margin:0;font-size:1.35rem}} header small{{opacity:.85}}
  header a{{color:#fff;text-decoration:none;font-weight:600;padding:5px 10px;border-radius:6px;background:rgba(255,255,255,.16)}}
  header a.active-g{{background:#fff;color:{acc_d}}}
  .wrap{{max-width:1180px;margin:0 auto;padding:20px;display:grid;grid-template-columns:240px 1fr;gap:20px}}
  nav{{position:sticky;top:16px;align-self:start;background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:14px}}
  nav h3{{margin:0 0 8px;font-size:.82rem;text-transform:uppercase;color:#64748b}}
  nav a{{display:block;font-size:.82rem;color:#334155;text-decoration:none;padding:5px 6px;border-radius:6px}}
  nav a:hover{{background:{acc_l};color:{acc_d}}}
  .proj-card{{background:#fff;border:1px solid #cbd5e1;border-radius:12px;padding:20px;margin-bottom:20px}}
  .proj-head{{display:flex;justify-content:space-between;align-items:flex-start;gap:12px;border-bottom:2px solid {acc_l};padding-bottom:10px;margin-bottom:14px}}
  .proj-head h2{{margin:6px 0 0;color:{acc_d};font-size:1.22rem}}
  .tag{{display:inline-block;background:{acc_l};color:{acc_d};font-size:.72rem;font-weight:700;padding:3px 8px;border-radius:999px;margin-right:5px}}
  .done-chk{{font-size:.84rem;font-weight:600;display:flex;align-items:center;gap:6px;cursor:pointer;white-space:nowrap}}
  .hero-grid{{display:grid;grid-template-columns:1.1fr .9fr;gap:16px;align-items:start}}
  .hero-img{{width:100%;border-radius:8px;border:1px solid #cbd5e1}}
  table{{width:100%;border-collapse:collapse;font-size:.84rem}}
  th,td{{border:1px solid #cbd5e1;padding:6px 8px;text-align:left}}
  th{{background:{acc_l}}}
  .steps-grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px}}
  .step-box{{border:1px solid #cbd5e1;border-radius:8px;padding:10px;background:#fff}}
  .step-box img{{width:100%;border-radius:6px;border:1px solid #e2e8f0;margin:6px 0}}
  .step-box p{{font-size:.84rem;margin:4px 0 0}}
  .step-pill{{display:inline-block;background:{acc};color:#fff;font-size:.72rem;font-weight:700;padding:2px 8px;border-radius:4px}}
  .exp-box{{background:#f0fdf4;border:1px solid #10b981;border-radius:8px;padding:12px;margin-top:14px}}
  @media(max-width:860px){{.wrap,.hero-grid{{grid-template-columns:1fr}} nav{{position:static}}}}
</style>
</head>
<body>
<header>
  <div><h1>Grade {grade} Robotics Activity Manual — {html.escape(profile["title"])}</h1>
  <small>{html.escape(profile["ages"])} • {len(prods)} Projects • Magic Straws &amp; Smart Sticks</small></div>
  <div>{grade_links}</div>
</header>
<div class="wrap">
  <nav>
    <h3>Projects ({len(prods)})</h3>
    {"".join(nav_items)}
    <hr style="border:none;border-top:1px solid #e2e8f0;margin:12px 0"/>
    <small style="color:#64748b">Progress checkboxes save automatically in your browser.</small>
  </nav>
  <main>
    <div class="proj-card" style="background:{acc_l};border-color:{acc}">
      <h2 style="margin-top:0;color:{acc_d}">Welcome!</h2>
      <p>{html.escape(profile["intro"])}</p>
      <strong>Safety First:</strong>
      <ul>{"".join(f"<li>{html.escape(s)}</li>" for s in profile["safety"])}</ul>
    </div>
    {"".join(cards)}
  </main>
</div>
<script>
document.querySelectorAll('input[data-key]').forEach(cb => {{
  const k = 'rms_' + cb.dataset.key;
  cb.checked = localStorage.getItem(k) === '1';
  cb.addEventListener('change', () => localStorage.setItem(k, cb.checked ? '1' : '0'));
}});
</script>
</body></html>'''
    out_path.write_text(page, encoding="utf-8")


def main():
    TYPST_SRC_DIR.mkdir(parents=True, exist_ok=True)
    curriculum = json.loads((DATA_ROOT / "curriculum" / "grades_1_to_10.json").read_text(encoding="utf-8"))

    # Load all product.json + assembly.json from D:\RoboticsStudio\products
    products_by_id = {}
    for pjson in (DATA_ROOT / "products").rglob("product.json"):
        p = json.loads(pjson.read_text(encoding="utf-8"))
        ajson = pjson.parent / "assembly.json"
        if ajson.exists():
            a = json.loads(ajson.read_text(encoding="utf-8"))
            p["steps"] = a.get("steps", [])
        else:
            p["steps"] = []
        p["objectives"] = p.get("learning_objectives", [])
        p["experiment"] = p.get("stem_experiment", "")
        p["minutes"] = p.get("estimated_time_minutes", 30)
        products_by_id[p["id"]] = p

    print("Generating Grade 1, 2 & 3 Activity Manuals (PDF + Print PDF + EPUB 3 + HTML5)...")
    for grade in (1, 2, 3):
        profile = GRADE_PROFILES[grade]
        _, prods = load_grade_bundle(grade, curriculum, products_by_id)
        print(f"\n=== GRADE {grade} ({profile['title']}) — {len(prods)} projects ===")

        # 1. Digital PDF
        typ_dig = generate_typst_source(grade, profile, prods, print_mode=False)
        pdf_dig = EXPORTS / "pdf" / f"Grade_{grade}_Activity_Manual.pdf"
        ok_d = compile_typst(typ_dig, pdf_dig)
        print(f"  [Digital PDF] {'OK' if ok_d else 'FAIL'} -> {pdf_dig} ({pdf_dig.stat().st_size if pdf_dig.exists() else 0:,} bytes)")

        # 2. Print-Ready Book PDF (A4 + 3mm bleed + mirror margins + PDF/X-4 ready fallback)
        typ_prt = generate_typst_source(grade, profile, prods, print_mode=True)
        pdf_prt = EXPORTS / "print" / f"Grade_{grade}_Activity_Manual_Print.pdf"
        ok_p = compile_typst(typ_prt, pdf_prt, pdf_standard="a-2b")
        if not ok_p:
            ok_p = compile_typst(typ_prt, pdf_prt)
        print(f"  [Print PDF]   {'OK' if ok_p else 'FAIL'} -> {pdf_prt} ({pdf_prt.stat().st_size if pdf_prt.exists() else 0:,} bytes)")

        # 3. EPUB 3 E-Book
        epub_out = EXPORTS / "epub" / f"Grade_{grade}_Activity_Manual.epub"
        generate_epub3(grade, profile, prods, epub_out)
        print(f"  [EPUB 3]      OK -> {epub_out} ({epub_out.stat().st_size:,} bytes)")

        # 4. Interactive HTML5 Manual
        html_out = EXPORTS / "html" / f"Grade_{grade}_Activity_Manual.html"
        generate_html5(grade, profile, prods, html_out)
        print(f"  [HTML5]       OK -> {html_out} ({html_out.stat().st_size:,} bytes)")

    print("\nALL MANUALS GENERATED.")


if __name__ == "__main__":
    main()
