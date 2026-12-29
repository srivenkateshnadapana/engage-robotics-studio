#!/usr/bin/env python3
"""
ENGAGE — THE YOUNGAGE | Exports DEVELOPMENT_GUIDE.md -> .docx & .pdf

Reads the single-source-of-truth Markdown file at workspace root:
  C:\\Users\\WELCOME\\Documents\\Venkatesh\\PD\\DEVELOPMENT_GUIDE.md

Outputs internal copies outside GitHub Pages into:
  D:\\RoboticsStudio\\docs_internal\\DEVELOPMENT_GUIDE.docx
  D:\\RoboticsStudio\\docs_internal\\DEVELOPMENT_GUIDE.pdf
"""

import re
import subprocess
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

WS = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
MD_PATH = WS / "DEVELOPMENT_GUIDE.md"
OUT_DIR = Path(r"D:\RoboticsStudio\docs_internal")
DOCX_OUT = OUT_DIR / "DEVELOPMENT_GUIDE.docx"
PDF_OUT = OUT_DIR / "DEVELOPMENT_GUIDE.pdf"

BRAND_BLUE = RGBColor(0x0B, 0x70, 0xB8)
BRAND_DARK = RGBColor(0x0F, 0x17, 0x2A)
BRAND_MUTED = RGBColor(0x5B, 0x64, 0x70)


def strip_md_inline(s: str) -> str:
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    return s.strip()


def add_rich_runs(p, text: str, base_size=10, base_color=BRAND_DARK):
    """Render bold (**...**), italic (*...*), and inline code (`...`) cleanly."""
    tokens = re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            r = p.add_run(tok[2:-2])
            r.bold = True
            r.font.size = Pt(base_size)
            r.font.color.rgb = base_color
        elif tok.startswith("`") and tok.endswith("`"):
            r = p.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(max(8.5, base_size - 0.8))
            r.font.color.rgb = BRAND_BLUE
        elif tok.startswith("*") and tok.endswith("*"):
            r = p.add_run(tok[1:-1])
            r.italic = True
            r.font.size = Pt(base_size)
            r.font.color.rgb = base_color
        else:
            r = p.add_run(tok)
            r.font.size = Pt(base_size)
            r.font.color.rgb = base_color


def set_cell_shading(cell, fill_hex: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_bottom_border(paragraph, color_hex="F37E20", sz="18"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def build_docx(md_text: str):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.75)
        sec.bottom_margin = Inches(0.7)
        sec.left_margin = Inches(0.75)
        sec.right_margin = Inches(0.75)

    style = doc.styles["Normal"]
    style.font.name = "Segoe UI"
    style.font.size = Pt(10)
    style.font.color.rgb = BRAND_DARK

    # Clean brand logo header (approved transparent logo only)
    logo = WS / "brand" / "Logo Transparent.png"
    if logo.exists():
        lp = doc.add_paragraph()
        lp.paragraph_format.space_after = Pt(4)
        lp.add_run().add_picture(str(logo), width=Inches(1.8))

    lines = md_text.splitlines()
    i = 0
    in_code = False
    code_buf = []

    while i < len(lines):
        raw = lines[i]
        if raw.strip().startswith("```"):
            if in_code:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.2)
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(6)
                r = p.add_run("\n".join(code_buf))
                r.font.name = "Consolas"
                r.font.size = Pt(8.5)
                r.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>')
                p._p.get_or_add_pPr().append(shd)
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_buf.append(raw)
            i += 1
            continue

        s = raw.strip()
        if not s or s == "---":
            i += 1
            continue

        # Markdown Table
        if s.startswith("|") and s.endswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.fullmatch(r":?-+:?", c) for c in cells):
                    continue
                rows.append(cells)
            if rows:
                ncols = max(len(r) for r in rows)
                tbl = doc.add_table(rows=len(rows), cols=ncols)
                tbl.style = "Table Grid"
                for ri, rdata in enumerate(rows):
                    for ci in range(ncols):
                        val = rdata[ci] if ci < len(rdata) else ""
                        cell = tbl.cell(ri, ci)
                        cell.text = ""
                        cp = cell.paragraphs[0]
                        cp.paragraph_format.space_before = Pt(2)
                        cp.paragraph_format.space_after = Pt(2)
                        if ri == 0:
                            set_cell_shading(cell, "0B70B8")
                            rr = cp.add_run(strip_md_inline(val))
                            rr.bold = True
                            rr.font.size = Pt(9)
                            rr.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                        else:
                            if ri % 2 == 0:
                                set_cell_shading(cell, "F8FAFC")
                            add_rich_runs(cp, val, base_size=9)
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue

        if s.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(8)
            r = p.add_run(strip_md_inline(s[2:]))
            r.bold = True
            r.font.size = Pt(18)
            r.font.color.rgb = BRAND_DARK
            add_bottom_border(p, "F37E20", "18")
        elif s.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(strip_md_inline(s[3:]))
            r.bold = True
            r.font.size = Pt(13)
            r.font.color.rgb = BRAND_BLUE
            add_bottom_border(p, "DFE3E8", "6")
        elif s.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(strip_md_inline(s[4:]))
            r.bold = True
            r.font.size = Pt(10.8)
            r.font.color.rgb = BRAND_DARK
        elif s.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(3)
            add_rich_runs(p, s[2:], base_size=9.5, base_color=BRAND_MUTED)
        elif re.match(r"^- \[[ x]\] ", s):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.22)
            p.paragraph_format.space_after = Pt(2)
            add_rich_runs(p, "☐ " + s[6:], base_size=9.5)
        elif s.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            add_rich_runs(p, s[2:], base_size=9.5)
        elif re.match(r"^\d+\.\s+", s):
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.space_after = Pt(2)
            add_rich_runs(p, re.sub(r"^\d+\.\s+", "", s), base_size=9.5)
        else:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(4)
            add_rich_runs(p, s, base_size=9.8)
        i += 1

    # Footer
    fp = doc.sections[0].footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr = fp.add_run("ENGAGE — THE YOUNGAGE  |  Internal Robotics Studio Development & Operations Guide")
    fr.font.size = Pt(8)
    fr.font.color.rgb = BRAND_MUTED

    doc.save(str(DOCX_OUT))
    print(f"Saved DOCX: {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} bytes)")


def typ_escape(s: str) -> str:
    # Escape Typst special chars while preserving inline code/bold
    parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", s)
    out = []
    for pt in parts:
        if not pt:
            continue
        if pt.startswith("**") and pt.endswith("**"):
            inner = pt[2:-2].replace("\\", "\\\\").replace("#", "\\#").replace("$", "\\$").replace("@", "\\@")
            out.append(f"*{inner}*")
        elif pt.startswith("`") and pt.endswith("`"):
            inner = pt[1:-1].replace("\\", "\\\\").replace('"', '\\"')
            out.append(f'#raw("{inner}")')
        elif pt.startswith("*") and pt.endswith("*"):
            inner = pt[1:-1].replace("\\", "\\\\").replace("#", "\\#").replace("$", "\\$").replace("@", "\\@")
            out.append(f"_{inner}_")
        else:
            esc = (
                pt.replace("\\", "\\\\")
                .replace("#", "\\#")
                .replace("$", "\\$")
                .replace("@", "\\@")
                .replace("<", "\\<")
                .replace(">", "\\>")
            )
            out.append(esc)
    return "".join(out)


def build_pdf(md_text: str):
    logo_rel = ""
    typ_tmp = OUT_DIR / "_dev_guide_src.typ"
    body = []
    lines = md_text.splitlines()
    i = 0
    in_code = False
    code_buf = []

    while i < len(lines):
        raw = lines[i]
        if raw.strip().startswith("```"):
            if in_code:
                lang = ""
                joined = "\n".join(code_buf)
                body.append(f"```text\n{joined}\n```\n")
                code_buf = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue
        if in_code:
            code_buf.append(raw)
            i += 1
            continue

        s = raw.strip()
        if not s or s == "---":
            i += 1
            continue

        if s.startswith("|") and s.endswith("|"):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(re.fullmatch(r":?-+:?", c) for c in cells):
                    continue
                rows.append(cells)
            if rows:
                ncols = max(len(r) for r in rows)
                cols_spec = ", ".join(["1fr"] * ncols)
                body.append(f"#table(columns: ({cols_spec}), inset: 6pt, stroke: 0.5pt + rgb(\"#cbd5e1\"), fill: (x, y) => if y == 0 {{ rgb(\"#0b70b8\") }} else if calc.even(y) {{ rgb(\"#f8fafc\") }} else {{ white }},")
                for ri, rdata in enumerate(rows):
                    for ci in range(ncols):
                        val = rdata[ci] if ci < len(rdata) else ""
                        if ri == 0:
                            body.append(f'  [#text(fill: white, weight: "bold", size: 8.5pt)[{typ_escape(strip_md_inline(val))}]],')
                        else:
                            body.append(f"  [#text(size: 8.5pt)[{typ_escape(val)}]],")
                body.append(")\n")
            continue

        if s.startswith("# "):
            body.append(f'#text(size: 16pt, weight: "bold", fill: rgb("#0f172a"))[{typ_escape(strip_md_inline(s[2:]))}]\n#line(length: 100%, stroke: 2pt + rgb("#f37e20"))\n')
        elif s.startswith("## "):
            body.append(f'#v(6pt)\n#text(size: 12pt, weight: "bold", fill: rgb("#0b70b8"))[{typ_escape(strip_md_inline(s[3:]))}]\n#line(length: 100%, stroke: 0.6pt + rgb("#dfe3e8"))\n')
        elif s.startswith("### "):
            body.append(f'#v(3pt)\n#text(size: 10pt, weight: "bold", fill: rgb("#0f172a"))[{typ_escape(strip_md_inline(s[4:]))}]\n')
        elif s.startswith("> "):
            body.append(f'#block(inset: (left: 8pt, y: 2pt), stroke: (left: 2pt + rgb("#0b70b8")))[#text(size: 9pt, fill: rgb("#5b6470"))[{typ_escape(s[2:])}]]\n')
        elif re.match(r"^- \[[ x]\] ", s):
            body.append(f"- ☐ {typ_escape(s[6:])}")
        elif s.startswith("- "):
            body.append(f"- {typ_escape(s[2:])}")
        elif re.match(r"^\d+\.\s+", s):
            body.append(f"+ {typ_escape(re.sub(r'^\\d+\\.\\s+', '', s))}")
        else:
            body.append(f"{typ_escape(s)}\n")
        i += 1

    typ_doc = f"""#set page(
  paper: "a4",
  margin: (top: 20mm, bottom: 18mm, left: 16mm, right: 16mm),
  header: align(right)[#text(size: 7.5pt, fill: rgb("#64748b"))[ENGAGE — THE YOUNGAGE  |  Internal Development & Operations Guide]],
  footer: context align(center)[#text(size: 7.5pt, fill: rgb("#64748b"))[Internal Reference — Not for Public Distribution  •  Page #counter(page).display("1 / 1", both: true)]],
)
#set text(font: ("Segoe UI", "Arial", "DejaVu Sans"), size: 9.2pt, fill: rgb("#1e293b"))
#set par(leading: 0.58em)
#show raw.where(block: true): block.with(fill: rgb("#f1f5f9"), inset: 7pt, radius: 3pt, width: 100%, stroke: 0.5pt + rgb("#cbd5e1"))

{chr(10).join(body)}
"""
    typ_tmp.write_text(typ_doc, encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_tmp), str(PDF_OUT)], check=True)
    typ_tmp.unlink(missing_ok=True)
    print(f"Saved PDF:  {PDF_OUT} ({PDF_OUT.stat().st_size:,} bytes)")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    md_text = MD_PATH.read_text(encoding="utf-8")
    build_docx(md_text)
    build_pdf(md_text)


if __name__ == "__main__":
    main()
