#!/usr/bin/env python3
"""
Generates crisp vector Circuit Line Diagrams (SVG) AND high-res top-plate
textures (PNG via headless Chrome) for all 21 Smart Circuit Kit components.

Outputs per component in D:/RoboticsStudio/components/smart_circuit/<id>/diagrams/:
  - <id>_symbol.svg   (standalone 2D schematic symbol for manuals & inspector)
  - <id>_plate.svg    (restored upright top-plate artwork matching real color)
  - <id>_plate.png    (crisp anti-aliased texture for 3D GLB / Three.js UV map)
"""

import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

SC_ROOT = Path(r"D:\RoboticsStudio\components\smart_circuit")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def sym_markup(sym, stroke="#FFFFFF", accent="#FFFFFF"):
    """Standard IEEE/IEC circuit line-diagram symbol centered around (0,0), spanning x=-180..+180."""
    s = stroke
    if sym == "r_led":
        return f"""
        <line x1="-260" y1="0" x2="-46" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="46" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <polygon points="-42,-42 -42,42 36,0" fill="{s}"/>
        <line x1="40" y1="-42" x2="40" y2="42" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="-22" y1="-54" x2="6" y2="-92" stroke="#EF4444" stroke-width="10" stroke-linecap="round"/>
        <polygon points="12,-100 -8,-90 8,-76" fill="#EF4444"/>
        <line x1="12" y1="-54" x2="40" y2="-92" stroke="#22C55E" stroke-width="10" stroke-linecap="round"/>
        <polygon points="46,-100 26,-90 42,-76" fill="#22C55E"/>
        <line x1="46" y1="-54" x2="74" y2="-92" stroke="#3B82F6" stroke-width="10" stroke-linecap="round"/>
        <polygon points="80,-100 60,-90 76,-76" fill="#3B82F6"/>
        """
    if sym == "led":
        return f"""
        <line x1="-260" y1="0" x2="-46" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="46" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <polygon points="-42,-42 -42,42 36,0" fill="{s}"/>
        <line x1="40" y1="-42" x2="40" y2="42" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="-8" y1="-54" x2="28" y2="-92" stroke="{s}" stroke-width="10" stroke-linecap="round"/>
        <polygon points="34,-98 12,-90 26,-76" fill="{s}"/>
        <line x1="28" y1="-46" x2="64" y2="-84" stroke="{s}" stroke-width="10" stroke-linecap="round"/>
        <polygon points="70,-90 48,-82 62,-68" fill="{s}"/>
        """
    if sym == "diode":
        return f"""
        <line x1="-260" y1="0" x2="-46" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="46" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <polygon points="-42,-44 -42,44 36,0" fill="{s}"/>
        <line x1="40" y1="-44" x2="40" y2="44" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        """
    if sym == "capacitor":
        return f"""
        <line x1="-260" y1="0" x2="-22" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="22" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="-20" y1="-50" x2="-20" y2="50" stroke="{s}" stroke-width="16" stroke-linecap="round"/>
        <path d="M 28 -50 Q 6 0 28 50" fill="none" stroke="{s}" stroke-width="16" stroke-linecap="round"/>
        """
    if sym in ("resistor", "resistor_10k"):
        return f"""
        <line x1="-260" y1="0" x2="-112" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <polyline points="-112,0 -92,-38 -56,38 -20,-38 16,38 52,-38 88,38 108,0"
                  fill="none" stroke="{s}" stroke-width="14" stroke-linejoin="round" stroke-linecap="round"/>
        <line x1="108" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        """
    if sym == "pot":
        return f"""
        <line x1="-260" y1="16" x2="-100" y2="16" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <polyline points="-100,16 -82,-20 -50,48 -18,-20 14,48 46,-20 78,48 96,16"
                  fill="none" stroke="{s}" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"/>
        <line x1="96" y1="16" x2="260" y2="16" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="0" y1="-82" x2="0" y2="-28" stroke="{s}" stroke-width="12" stroke-linecap="round"/>
        <polygon points="0,-16 -18,-44 18,-44" fill="{s}"/>
        <line x1="0" y1="-82" x2="88" y2="-82" stroke="{s}" stroke-width="12" stroke-linecap="round"/>
        """
    if sym == "buzzer":
        return f"""
        <line x1="-260" y1="0" x2="-60" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="60" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="56" fill="none" stroke="{s}" stroke-width="13"/>
        <circle cx="0" cy="0" r="14" fill="{s}"/>
        <path d="M -26 -72 Q 0 -98 26 -72" fill="none" stroke="{s}" stroke-width="9" stroke-linecap="round"/>
        <path d="M -42 -88 Q 0 -122 42 -88" fill="none" stroke="{s}" stroke-width="8" stroke-linecap="round"/>
        """
    if sym == "motor":
        return f"""
        <line x1="-260" y1="0" x2="-62" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="62" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <circle cx="0" cy="0" r="60" fill="none" stroke="{s}" stroke-width="14"/>
        <text x="0" y="24" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="70" font-weight="800" fill="{s}">M</text>
        """
    if sym == "ldr":
        return f"""
        <line x1="-260" y1="12" x2="-92" y2="12" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="92" y1="12" x2="260" y2="12" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <circle cx="0" cy="12" r="76" fill="none" stroke="{s}" stroke-width="12"/>
        <polyline points="-54,12 -38,-14 -16,38 6,-14 28,38 48,12"
                  fill="none" stroke="{s}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>
        <line x1="-74" y1="-92" x2="-34" y2="-56" stroke="{s}" stroke-width="10" stroke-linecap="round"/>
        <polygon points="-26,-49 -48,-55 -35,-70" fill="{s}"/>
        <line x1="-42" y1="-102" x2="-2" y2="-66" stroke="{s}" stroke-width="10" stroke-linecap="round"/>
        <polygon points="6,-59 -16,-65 -3,-80" fill="{s}"/>
        """
    if sym == "adj_module":
        return f"""
        <line x1="-260" y1="0" x2="-88" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="88" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <circle cx="-72" cy="0" r="22" fill="none" stroke="{s}" stroke-width="12"/>
        <circle cx="72" cy="0" r="22" fill="none" stroke="{s}" stroke-width="12"/>
        <line x1="-46" y1="0" x2="46" y2="0" stroke="{s}" stroke-width="10" stroke-dasharray="14,12" stroke-linecap="round"/>
        """
    if sym in ("jumper_2", "jumper_3", "jumper_wire"):
        if sym == "jumper_3":
            return f"""
            <line x1="-300" y1="0" x2="300" y2="0" stroke="{s}" stroke-width="16" stroke-linecap="round"/>
            <circle cx="-240" cy="0" r="18" fill="{s}"/>
            <circle cx="0" cy="0" r="18" fill="{s}"/>
            <circle cx="240" cy="0" r="18" fill="{s}"/>
            """
        if sym == "jumper_wire":
            return f"""
            <path d="M -180 0 C -110 -80, -30 80, 40 0 S 130 -60, 180 0" fill="none" stroke="{s}" stroke-width="15" stroke-linecap="round"/>
            <circle cx="-185" cy="0" r="24" fill="none" stroke="{s}" stroke-width="12"/>
            <circle cx="185" cy="0" r="24" fill="none" stroke="{s}" stroke-width="12"/>
            """
        return f"""
        <line x1="-260" y1="0" x2="260" y2="0" stroke="{s}" stroke-width="16" stroke-linecap="round"/>
        <circle cx="-210" cy="0" r="16" fill="{s}"/>
        <circle cx="210" cy="0" r="16" fill="{s}"/>
        """
    if sym == "slider_switch":
        return f"""
        <line x1="-260" y1="12" x2="-68" y2="12" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="68" y1="12" x2="260" y2="12" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <circle cx="-68" cy="12" r="16" fill="none" stroke="{s}" stroke-width="12"/>
        <circle cx="68" cy="12" r="16" fill="none" stroke="{s}" stroke-width="12"/>
        <line x1="-58" y1="4" x2="54" y2="-46" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="-12" y1="-22" x2="-12" y2="-66" stroke="{s}" stroke-width="10" stroke-linecap="round"/>
        <rect x="-32" y="-76" width="40" height="16" rx="5" fill="{s}"/>
        """
    if sym == "push_switch":
        return f"""
        <line x1="-260" y1="24" x2="-68" y2="24" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="68" y1="24" x2="260" y2="24" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <circle cx="-68" cy="24" r="16" fill="none" stroke="{s}" stroke-width="12"/>
        <circle cx="68" cy="24" r="16" fill="none" stroke="{s}" stroke-width="12"/>
        <line x1="-84" y1="-20" x2="84" y2="-20" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="0" y1="-20" x2="0" y2="-68" stroke="{s}" stroke-width="13" stroke-linecap="round"/>
        <line x1="-30" y1="-68" x2="30" y2="-68" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        """
    if sym == "dc_battery":
        return f"""
        <line x1="-200" y1="0" x2="-34" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="34" y1="0" x2="200" y2="0" stroke="{s}" stroke-width="14" stroke-linecap="round"/>
        <line x1="-34" y1="-62" x2="-34" y2="62" stroke="{s}" stroke-width="16" stroke-linecap="round"/>
        <line x1="-8" y1="-32" x2="-8" y2="32" stroke="{s}" stroke-width="18" stroke-linecap="round"/>
        <line x1="16" y1="-62" x2="16" y2="62" stroke="{s}" stroke-width="16" stroke-linecap="round"/>
        <line x1="38" y1="-32" x2="38" y2="32" stroke="{s}" stroke-width="18" stroke-linecap="round"/>
        <text x="-82" y="-34" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="48" font-weight="800" fill="{s}">+</text>
        <text x="82" y="-34" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="56" font-weight="800" fill="{s}">−</text>
        """
    if sym == "fan":
        return f"""
        <circle cx="0" cy="0" r="24" fill="{s}"/>
        <path d="M 0 -20 C -40 -90, 40 -100, 12 -20 Z" fill="none" stroke="{s}" stroke-width="11"/>
        <path d="M 20 0 C 90 -40, 100 40, 20 12 Z" fill="none" stroke="{s}" stroke-width="11"/>
        <path d="M 0 20 C 40 90, -40 100, -12 20 Z" fill="none" stroke="{s}" stroke-width="11"/>
        <path d="M -20 0 C -90 40, -100 -40, -20 -12 Z" fill="none" stroke="{s}" stroke-width="11"/>
        """
    if sym == "usb_cable":
        return f"""
        <rect x="-210" y="-42" width="110" height="84" rx="10" fill="none" stroke="{s}" stroke-width="12"/>
        <line x1="-182" y1="-16" x2="-156" y2="-16" stroke="{s}" stroke-width="10"/>
        <line x1="-182" y1="16" x2="-156" y2="16" stroke="{s}" stroke-width="10"/>
        <path d="M -100 -18 L 130 -36" fill="none" stroke="#EF4444" stroke-width="12" stroke-linecap="round"/>
        <path d="M -100 18 L 130 36" fill="none" stroke="{s}" stroke-width="12" stroke-linecap="round"/>
        <circle cx="156" cy="-36" r="26" fill="none" stroke="#EF4444" stroke-width="11"/>
        <text x="206" y="-22" font-family="Segoe UI,Arial" font-size="40" font-weight="800" fill="#EF4444">+</text>
        <circle cx="156" cy="36" r="26" fill="none" stroke="{s}" stroke-width="11"/>
        <text x="206" y="52" font-family="Segoe UI,Arial" font-size="46" font-weight="800" fill="{s}">−</text>
        """
    if sym == "battery_otg":
        return f"""
        <rect x="-210" y="-44" width="100" height="88" rx="12" fill="none" stroke="{s}" stroke-width="12"/>
        <text x="-160" y="14" text-anchor="middle" font-family="Segoe UI,Arial" font-size="34" font-weight="800" fill="{s}">9V</text>
        <line x1="-110" y1="-18" x2="90" y2="-18" stroke="#EF4444" stroke-width="12"/>
        <line x1="-110" y1="18" x2="90" y2="18" stroke="{s}" stroke-width="12"/>
        <rect x="90" y="-46" width="115" height="92" rx="10" fill="none" stroke="{s}" stroke-width="12"/>
        <text x="148" y="12" text-anchor="middle" font-family="Segoe UI,Arial" font-size="28" font-weight="800" fill="{s}">USB</text>
        """
    # base_plate
    dots = "".join(
        f'<circle cx="{-160 + c*40}" cy="{-100 + r*33}" r="11" fill="none" stroke="{s}" stroke-width="5"/>'
        for r in range(7) for c in range(9)
    )
    return f'<rect x="-190" y="-128" width="380" height="256" rx="14" fill="none" stroke="{s}" stroke-width="10"/>{dots}'


MODULES = [
    ("sc_01_led", "LED", "#0D2B45", "led", "+", "−", "BLUE LED"),
    ("sc_02_capacitor", "CAPACITOR", "#0C4A59", "capacitor", "+", "−", "1000µF 25V"),
    ("sc_03_resistor", "RESISTOR (330Ω)", "#0B9A48", "resistor", "", "", "330 Ω"),
    ("sc_04_buzzer", "BUZZER", "#0B9A48", "buzzer", "+", "−", "ACTIVE BUZZER"),
    ("sc_05_diode", "DIODE", "#1352B8", "diode", "+", "−", ""),
    ("sc_06_r_led", "R LED (RGB)", "#1352B8", "r_led", "+", "−", "3-COLOR R·G·B"),
    ("sc_07_motor", "MOTOR", "#C81E24", "motor", "+", "−", "DC MOTOR"),
    ("sc_08_ldr", "LDR", "#C81E24", "ldr", "", "", "LIGHT SENSOR"),
    ("sc_09_adj_module", "ADJ. MODULE", "#1352B8", "adj_module", "", "", ""),
    ("sc_10_2_jumper", "2 JUMPER", "#1352B8", "jumper_2", "", "", "CONDUCTOR"),
    ("sc_11_pot", "POT", "#F27405", "pot", "", "", "POTENTIOMETER"),
    ("sc_12_slider_switch", "SLIDER SWITCH", "#F27405", "slider_switch", "", "", "ON / OFF"),
    ("sc_13_push_switch", "PUSH SWITCH", "#F27405", "push_switch", "", "", "MOMENTARY"),
    ("sc_14_resistor_10k", "RESISTOR (10K)", "#1352B8", "resistor_10k", "", "", "10K Ω"),
    ("sc_15_3_jumper", "3 JUMPER", "#1352B8", "jumper_3", "", "", "3-MAGNET BAR"),
    ("sc_16_dc_battery", "DC BATTERY", "#1D4E9E", "dc_battery", "+", "−", "9V 6F22"),
    ("sc_17_fan", "FAN", "#F59E0B", "fan", "", "", "4-BLADE"),
    ("sc_18_usb_cable", "USB CABLE", "#1E293B", "usb_cable", "", "", "5V USB POWER"),
    ("sc_19_battery_otg_socket", "BATTERY OTG SOCKET", "#334155", "battery_otg", "", "", "9V TO USB-A"),
    ("sc_20_jumper_wire", "JUMPER WIRE", "#0284C7", "jumper_wire", "", "", "MAGNETIC WIRE"),
    ("sc_21_magnet_base_plate", "MAGNET BASE PLATE", "#EAB308", "base_plate", "", "", "9×7 GRID (63)"),
]


def make_symbol_svg(label, sym, sub):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <rect x="0" y="0" width="640" height="360" rx="18" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="4"/>
  <rect x="18" y="16" width="604" height="44" rx="10" fill="#F1F5F9"/>
  <text x="320" y="45" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="22" font-weight="800" fill="#0F172A">{label}{(" • " + sub) if sub else ""}</text>
  <g transform="translate(320,206) scale(0.86)">{sym_markup(sym, stroke="#0F172A")}</g>
</svg>"""


def make_plate_svg(cid, label, bg_hex, sym, pol_l, pol_r, sub):
    is_3 = cid == "sc_15_3_jumper"
    W, H = (1280, 320) if is_3 else (1024, 340)
    cx, cy = W / 2, H / 2
    pol_svg = ""
    if pol_l:
        pol_svg += f'<text x="302" y="116" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="68" font-weight="900" fill="#FFFFFF">{pol_l}</text>'
    if pol_r:
        pol_svg += f'<text x="{W - 302}" y="122" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="78" font-weight="900" fill="#FFFFFF">{pol_r}</text>'
    # Crisp pill border matching real module top decal!
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <rect x="0" y="0" width="{W}" height="{H}" fill="{bg_hex}"/>
  <rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="{(H - 24) // 2}" fill="{bg_hex}" stroke="#FFFFFF" stroke-width="10"/>
  <g transform="translate({cx},{cy - 12}) scale({1.22 if is_3 else 0.96})">{sym_markup(sym, stroke="#FFFFFF")}</g>
  {pol_svg}
  <text x="{cx}" y="{H - 44}" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="44" font-weight="800" letter-spacing="3" fill="#FFFFFF">{label}</text>
  {f'<text x="{cx}" y="66" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif" font-size="24" font-weight="700" letter-spacing="2" fill="rgba(255,255,255,0.85)">{sub}</text>' if sub and not is_3 else ''}
</svg>"""


def make_battery_label_svg():
    return """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 768" width="512" height="768">
  <rect x="0" y="0" width="512" height="768" fill="#1D4E9E"/>
  <rect x="0" y="0" width="512" height="310" fill="#F8FAFC"/>
  <rect x="0" y="310" width="512" height="34" fill="#DC2626"/>
  <text x="165" y="195" text-anchor="middle" font-family="Segoe UI,Arial" font-size="165" font-weight="900" fill="#1D4E9E">H</text>
  <text x="342" y="195" text-anchor="middle" font-family="Segoe UI,Arial" font-size="165" font-weight="900" fill="#DC2626">W</text>
  <text x="256" y="274" text-anchor="middle" font-family="Segoe UI,Arial" font-size="56" font-weight="800" fill="#1D4E9E">Hi-Watt</text>
  <ellipse cx="256" cy="500" rx="170" ry="118" fill="#E2E8F0"/>
  <text x="256" y="458" text-anchor="middle" font-family="Segoe UI,Arial" font-size="38" font-weight="800" fill="#0F172A">6F22 9V</text>
  <text x="256" y="502" text-anchor="middle" font-family="Segoe UI,Arial" font-size="32" font-weight="700" fill="#0F172A">BATTERY</text>
  <text x="256" y="544" text-anchor="middle" font-family="Segoe UI,Arial" font-size="24" font-weight="600" fill="#334155">SMART CIRCUIT</text>
  <text x="256" y="706" text-anchor="middle" font-family="Segoe UI,Arial" font-size="34" font-weight="700" fill="#F8FAFC">GENERAL PURPOSE</text>
</svg>"""


def make_baseplate_svg():
    W, H = 1024, 796
    pads = []
    mx, my = 86, 78
    sx = (W - 2 * mx) / 8
    sy = (H - 2 * my) / 6
    for r in range(7):
        for c in range(9):
            cx, cy = mx + c * sx, my + r * sy
            pads.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="26" fill="#FDE047" stroke="#CA8A04" stroke-width="4"/>')
            pads.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="14" fill="#EAB308" opacity="0.65"/>')
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
  <rect x="0" y="0" width="{W}" height="{H}" fill="#FACC15"/>
  <rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="28" fill="#FACC15" stroke="#EAB308" stroke-width="8"/>
  {"".join(pads)}
</svg>"""


def render_svg_to_png(job):
    svg_path, png_path, w, h = job
    url = svg_path.resolve().as_uri()
    cmd = [
        CHROME, "--headless=new", "--no-sandbox", "--disable-gpu",
        f"--window-size={w},{h}", "--default-background-color=00000000",
        f"--screenshot={png_path}", url,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30, check=False)
    return png_path.name, png_path.stat().st_size if png_path.exists() else 0


def main():
    jobs = []
    for cid, label, bg, sym, pl, pr, sub in MODULES:
        ddir = SC_ROOT / cid / "diagrams"
        ddir.mkdir(parents=True, exist_ok=True)
        # 1. Standalone 2D Schematic Symbol SVG
        sym_svg = ddir / f"{cid}_symbol.svg"
        sym_svg.write_text(make_symbol_svg(label, sym, sub), encoding="utf-8")
        # 2. Restored Top-Plate Line Diagram SVG
        is_3 = cid == "sc_15_3_jumper"
        pw, ph = (1280, 320) if is_3 else (1024, 340)
        plate_svg = ddir / f"{cid}_plate.svg"
        plate_svg.write_text(make_plate_svg(cid, label, bg, sym, pl, pr, sub), encoding="utf-8")
        jobs.append((plate_svg, ddir / f"{cid}_plate.png", pw, ph))

    # Special textures: HW 9V battery front label + Yellow 9x7 magnet base plate grid
    bat_dir = SC_ROOT / "sc_16_dc_battery" / "diagrams"
    bat_svg = bat_dir / "sc_16_dc_battery_label.svg"
    bat_svg.write_text(make_battery_label_svg(), encoding="utf-8")
    jobs.append((bat_svg, bat_dir / "sc_16_dc_battery_label.png", 512, 768))

    bp_dir = SC_ROOT / "sc_21_magnet_base_plate" / "diagrams"
    bp_svg = bp_dir / "sc_21_magnet_base_plate_top.svg"
    bp_svg.write_text(make_baseplate_svg(), encoding="utf-8")
    jobs.append((bp_svg, bp_dir / "sc_21_magnet_base_plate_top.png", 1024, 796))

    print(f"Rendering {len(jobs)} crisp SVG->PNG textures via headless Chrome...")
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(render_svg_to_png, j) for j in jobs]
        ok = 0
        for f in as_completed(futs):
            nm, sz = f.result()
            if sz > 1000:
                ok += 1
            else:
                print(f"  [WARN] Small/failed: {nm} ({sz}B)")
    print(f"Done: {ok}/{len(jobs)} PNG textures + 21 SVG symbol cards generated.")


if __name__ == "__main__":
    main()
