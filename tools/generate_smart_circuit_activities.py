#!/usr/bin/env python3
"""
Robotics Manual Studio — 50 Smart Circuit Activities Generator (Direct Magnetic Ring-to-Ring v2)

Redesign per user specification:
  - NO loose JUMPER WIREs (sc_20_jumper_wire) in any of the 50 activities!
  - All 36 series circuits snap magnetic ring-to-ring directly (0 jumpers, 0 wires).
  - All 13 parallel/OR/capacitor circuits + #50 capstone use minimal 3 JUMPER busbars
    with direct ring-to-ring connections (0 loose jumper wires).
  - Power supply (USB CABLE -> BATTERY OTG SOCKET -> Hi-Watt 9V BATTERY) attaches
    directly to the free (+) and (-) magnetic ring ends of the assembled circuit.
  - Validates: 0 out-of-bounds, 0 same-level body collisions, stack depth <= 3,
    0 accidental short circuits, 100% closed loops.
"""

import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sc_humanized_content import STORY_BANK, build_exact_steps  # noqa: E402

DATA_ROOT = Path(r"D:\RoboticsStudio")
SC_PROD = DATA_ROOT / "products" / "smart_circuit"
WORKSPACE = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")
COLS, ROWS = 9, 7


def mod(cid, c1, r1, c2, r2, level=0, step=2, extra=None):
    """2-magnet or 3-magnet module spanning grid pads (c1,r1) -> (c2,r2).
    pads[0] = + / left terminal; pads[-1] = - / right terminal.
    level = vertical magnetic ring stack tier (0 = sits on yellow baseplate)."""
    d = {"id": cid, "pads": [[c1, r1], [c2, r2]], "level": level, "step": step}
    if cid == "sc_15_3_jumper":
        cm, rm = (c1 + c2) // 2, (r1 + r2) // 2
        d["pads"] = [[c1, r1], [cm, rm], [c2, r2]]
    if extra:
        d.update(extra)
    return d


def _fan_extra(cid, has_fan):
    return {"fan": True} if (has_fan and cid == "sc_07_motor") else None


# =====================================================================
# DIRECT MAGNETIC RING-TO-RING 9x7 LAYOUT TEMPLATES (0 LOOSE WIRES!)
# =====================================================================
def _annotate_power_mounts(layout):
    """Assigns exact physical magnetic-ring seating for USB (+) and (-) power caps:
    - Free end on a base-fixed module (level 0)  -> 'top'     (power ring snaps ON TOP of module ring)
    - Free end on an elevated module (level >=1) -> 'under'   (power ring sits UNDERNEATH, flat on baseplate!)
    - Junction with both L0 & L2 (e.g. #50 neg)  -> 'between' (power ring fills L1 slot cleanly between them)
    This flattens every single module horizontally with ZERO tilt across all 50 activities!
    """
    mods = layout["modules"]
    def calc(pad):
        tp = tuple(pad)
        lvls = sorted({m.get("level", 0) for m in mods if tp in [tuple(p) for p in m["pads"]]})
        if not lvls:
            return "top", 0
        if len(lvls) >= 2 and 0 in lvls and 2 in lvls and 1 not in lvls:
            return "between", 1
        min_l = min(lvls)
        if min_l >= 1:
            return "under", min_l - 1
        return "top", max(lvls) + 1
    pm, pl = calc(layout["pos"])
    nm, nl = calc(layout["neg"])
    layout["pos_mount"] = pm
    layout["pos_level"] = pl
    layout["neg_mount"] = nm
    layout["neg_level"] = nl
    return layout


def tpl_series_chain(mids, has_fan=False):
    """Direct ring-to-ring series chain turning 90° at corners so top diagrams stay readable.
    Alternating level 0 / level 1 + smart top/under power ring seating => 100% flat modules."""
    n = len(mids)
    # Clean left-facing layouts so USB (+) and (-) leads enter naturally from the left side
    slots_by_n = {
        1: [(3, 3, 4, 3, 0)],
        2: [(2, 2, 3, 2, 0), (3, 2, 3, 3, 1)],
        3: [(2, 2, 3, 2, 0), (3, 2, 3, 3, 1), (3, 3, 2, 3, 0)],
        4: [(2, 2, 3, 2, 0), (3, 2, 3, 3, 1), (3, 3, 4, 3, 0), (4, 3, 4, 4, 1)],
        5: [(2, 1, 3, 1, 0), (3, 1, 3, 2, 1), (3, 2, 4, 2, 0), (4, 2, 4, 3, 1), (4, 3, 3, 3, 0)],
        6: [(2, 1, 3, 1, 0), (3, 1, 3, 2, 1), (3, 2, 4, 2, 0), (4, 2, 4, 3, 1), (4, 3, 3, 3, 0), (3, 3, 3, 4, 1)],
    }
    slots = slots_by_n[n]
    mods = []
    for i, mid in enumerate(mids):
        c1, r1, c2, r2, lvl = slots[i]
        step = 2 if i < max(1, (n + 1) // 2) else 3
        mods.append(mod(mid, c1, r1, c2, r2, level=lvl, step=step, extra=_fan_extra(mid, has_fan)))
    pos = list(mods[0]["pads"][0])
    neg = list(mods[-1]["pads"][-1])
    return _annotate_power_mounts({"pos": pos, "neg": neg, "modules": mods, "wires": [], "has_fan": has_fan})


def tpl_or_switches(load_mods, has_fan=False):
    """Two switches in parallel via 2x 3 JUMPER busbars (0 loose wires).
    Power (+) snaps onto left 3J middle ring; (-) snaps onto last load free ring."""
    mods = [
        mod("sc_15_3_jumper", 2, 1, 2, 3, level=0, step=2),   # left (+) bus
        mod("sc_12_slider_switch", 2, 1, 3, 1, level=1, step=2),
        mod("sc_13_push_switch", 2, 3, 3, 3, level=1, step=2),
        mod("sc_15_3_jumper", 3, 1, 3, 3, level=0, step=2),   # right merge bus
    ]
    load_slots = [(3, 2, 4, 2, 1), (4, 2, 4, 3, 0), (4, 3, 5, 3, 1), (5, 3, 5, 4, 0)]
    for i, mid in enumerate(load_mods):
        c1, r1, c2, r2, lvl = load_slots[i]
        mods.append(mod(mid, c1, r1, c2, r2, level=lvl, step=3, extra=_fan_extra(mid, has_fan)))
    return _annotate_power_mounts({
        "pos": [2, 2],
        "neg": list(mods[-1]["pads"][-1]),
        "modules": mods,
        "wires": [],
        "has_fan": has_fan,
    })


def tpl_parallel_pair(ctrl, br_a, br_b, has_fan=False):
    """Two parallel branches across 2x 3 JUMPER busbars (0 loose wires).
    USB (+) attaches directly to ctrl free ring (or left 3J center); (-) to right 3J center."""
    mods = [
        mod("sc_15_3_jumper", 2, 1, 2, 3, level=0, step=2),
    ]
    if ctrl:
        mods.insert(0, mod(ctrl, 1, 2, 2, 2, level=1, step=2))
        pos = [1, 2]
    else:
        pos = [2, 2]

    max_len = max(len(br_a), len(br_b))
    # Branch A (top row r=1)
    if len(br_a) == 1:
        mods.append(mod(br_a[0], 2, 1, 3, 1, level=1, step=3, extra=_fan_extra(br_a[0], has_fan)))
    else:
        mods.append(mod(br_a[0], 2, 1, 3, 1, level=1, step=3, extra=_fan_extra(br_a[0], has_fan)))
        mods.append(mod(br_a[1], 3, 1, 4, 1, level=0, step=3, extra=_fan_extra(br_a[1], has_fan)))

    # Branch B (bottom row r=3)
    if len(br_b) == 1:
        mods.append(mod(br_b[0], 2, 3, 3, 3, level=1, step=3, extra=_fan_extra(br_b[0], has_fan)))
    else:
        mods.append(mod(br_b[0], 2, 3, 3, 3, level=1, step=3, extra=_fan_extra(br_b[0], has_fan)))
        mods.append(mod(br_b[1], 3, 3, 4, 3, level=0, step=3, extra=_fan_extra(br_b[1], has_fan)))

    rx = 2 + max_len
    rlvl = 0 if max_len == 1 else 1
    mods.append(mod("sc_15_3_jumper", rx, 1, rx, 3, level=rlvl, step=2))
    return _annotate_power_mounts({"pos": pos, "neg": [rx, 2], "modules": mods, "wires": [], "has_fan": has_fan})


def tpl_capacitor_demo(with_diode=False, load="sc_01_led", use_res=True):
    """Push switch (+ optional diode) feeds 1000uF capacitor in parallel with load (0 loose wires)."""
    mods = []
    if with_diode:
        mods.append(mod("sc_13_push_switch", 1, 2, 2, 2, level=0, step=2))
        mods.append(mod("sc_05_diode", 2, 2, 3, 2, level=1, step=2))
        lx = 3
        pos = [1, 2]
    else:
        mods.append(mod("sc_13_push_switch", 2, 2, 3, 2, level=1, step=2))
        lx = 3
        pos = [2, 2]

    mods.append(mod("sc_15_3_jumper", lx, 1, lx, 3, level=0, step=2))
    if use_res:
        # Both branches span 2 columns for completely flat level-0 / level-1 symmetry
        mods.append(mod("sc_02_capacitor", lx, 1, lx + 1, 1, level=1, step=3))
        mods.append(mod("sc_10_2_jumper", lx + 1, 1, lx + 2, 1, level=0, step=3))
        mods.append(mod("sc_03_resistor", lx, 3, lx + 1, 3, level=1, step=3))
        mods.append(mod(load, lx + 1, 3, lx + 2, 3, level=0, step=3))
        rx = lx + 2
        rlvl = 1
    else:
        mods.append(mod("sc_02_capacitor", lx, 1, lx + 1, 1, level=1, step=3))
        mods.append(mod(load, lx, 3, lx + 1, 3, level=1, step=3))
        rx = lx + 1
        rlvl = 0

    mods.append(mod("sc_15_3_jumper", rx, 1, rx, 3, level=rlvl, step=2))
    return _annotate_power_mounts({"pos": pos, "neg": [rx, 2], "modules": mods, "wires": [], "has_fan": False})


def tpl_series_then_parallel(series_mods, br_a, br_b, has_fan=False):
    """Series control/sensor chain feeding 2 parallel branches across 3 JUMPER busbars (0 loose wires)."""
    mods = []
    # Chain 1..2 series modules straight into left 3J middle ring [3,2]
    lx = 3
    if len(series_mods) == 1:
        mods.append(mod(series_mods[0], 2, 2, 3, 2, level=1, step=2))
        pos = [2, 2]
    elif len(series_mods) == 2:
        mods.append(mod(series_mods[0], 1, 2, 2, 2, level=0, step=2))
        mods.append(mod(series_mods[1], 2, 2, 3, 2, level=1, step=2))
        pos = [1, 2]
    else:
        raise ValueError("series_then_parallel supports 1 or 2 series modules")

    mods.append(mod("sc_15_3_jumper", lx, 1, lx, 3, level=0, step=2))
    max_len = max(len(br_a), len(br_b))
    # Branch A (row 1)
    if len(br_a) == 1:
        mods.append(mod(br_a[0], lx, 1, lx + 1, 1, level=1, step=3, extra=_fan_extra(br_a[0], has_fan)))
        if max_len == 2:
            mods.append(mod("sc_10_2_jumper", lx + 1, 1, lx + 2, 1, level=0, step=3))
    else:
        mods.append(mod(br_a[0], lx, 1, lx + 1, 1, level=1, step=3, extra=_fan_extra(br_a[0], has_fan)))
        mods.append(mod(br_a[1], lx + 1, 1, lx + 2, 1, level=0, step=3, extra=_fan_extra(br_a[1], has_fan)))
    # Branch B (row 3)
    if len(br_b) == 1:
        mods.append(mod(br_b[0], lx, 3, lx + 1, 3, level=1, step=3, extra=_fan_extra(br_b[0], has_fan)))
        if max_len == 2:
            mods.append(mod("sc_10_2_jumper", lx + 1, 3, lx + 2, 3, level=0, step=3))
    else:
        mods.append(mod(br_b[0], lx, 3, lx + 1, 3, level=1, step=3, extra=_fan_extra(br_b[0], has_fan)))
        mods.append(mod(br_b[1], lx + 1, 3, lx + 2, 3, level=0, step=3, extra=_fan_extra(br_b[1], has_fan)))
    rx = lx + max_len
    rlvl = 0 if max_len == 1 else 1
    mods.append(mod("sc_15_3_jumper", rx, 1, rx, 3, level=rlvl, step=2))
    return _annotate_power_mounts({"pos": pos, "neg": [rx, 2], "modules": mods, "wires": [], "has_fan": has_fan})


def tpl_or_then_parallel(br_a, br_b, has_fan=False):
    """Dual OR switches (SLIDER || PUSH) feeding 2 parallel output branches across 3 JUMPER busbars."""
    mods = [
        mod("sc_15_3_jumper", 1, 1, 1, 3, level=0, step=2),
        mod("sc_12_slider_switch", 1, 1, 2, 1, level=1, step=2),
        mod("sc_13_push_switch", 1, 3, 2, 3, level=1, step=2),
        mod("sc_15_3_jumper", 2, 1, 2, 3, level=0, step=2),
        mod("sc_10_2_jumper", 2, 2, 3, 2, level=1, step=2),
        mod("sc_15_3_jumper", 3, 1, 3, 3, level=0, step=2),
    ]
    max_len = max(len(br_a), len(br_b))
    for row, br in ((1, br_a), (3, br_b)):
        if len(br) == 1:
            mods.append(mod(br[0], 3, row, 4, row, level=1, step=3, extra=_fan_extra(br[0], has_fan)))
            if max_len == 2:
                mods.append(mod("sc_10_2_jumper", 4, row, 5, row, level=0, step=3))
        else:
            mods.append(mod(br[0], 3, row, 4, row, level=1, step=3, extra=_fan_extra(br[0], has_fan)))
            mods.append(mod(br[1], 4, row, 5, row, level=0, step=3, extra=_fan_extra(br[1], has_fan)))
    rx = 3 + max_len
    rlvl = 0 if max_len == 1 else 1
    mods.append(mod("sc_15_3_jumper", rx, 1, rx, 3, level=rlvl, step=2))
    return _annotate_power_mounts({"pos": [1, 2], "neg": [rx, 2], "modules": mods, "wires": [], "has_fan": has_fan})


def tpl_dark_on_shunt(led_id="sc_01_led"):
    """Real passive Dark-ON Street Light / Sunset Indicator!
    + -> 330Ω -> 3J -> [ LED || LDR ] -> 3J -> -
    In BRIGHT light, low-R LDR (~100Ω) shunts current away -> LED turns OFF!
    In DARKNESS, high-R LDR (50kΩ) forces current through LED -> LED turns ON!"""
    return tpl_series_then_parallel(["sc_03_resistor"], [led_id], ["sc_08_ldr"])


def tpl_nor_shunt():
    """Real truth-table-exact passive NOR gate!
    + -> 330Ω -> 3J -> [ LED || SLIDER || PUSH ] -> 3J -> -
    (0,0) -> LED ON (1) | (1,0), (0,1), (1,1) -> shunted safely through 330Ω -> LED OFF (0)!
    Zero-gap physical stack: 330Ω/SLIDER/PUSH at L0, both 3J busbars at L1, LED at L2,
    pos(1,2)=TOP(L1) and neg(3,2)=UNDER(L0) flat on baseplate."""
    mods = [
        mod("sc_03_resistor", 1, 2, 2, 2, level=0, step=2),
        mod("sc_15_3_jumper", 2, 1, 2, 3, level=1, step=2),
        mod("sc_12_slider_switch", 2, 1, 3, 1, level=0, step=2),
        mod("sc_01_led", 2, 2, 3, 2, level=2, step=3),
        mod("sc_13_push_switch", 2, 3, 3, 3, level=0, step=2),
        mod("sc_15_3_jumper", 3, 1, 3, 3, level=1, step=2),
    ]
    return _annotate_power_mounts({"pos": [1, 2], "neg": [3, 2], "modules": mods, "wires": [], "has_fan": False})


def tpl_capstone():
    """Full Smart Home Mini Control Board using 3 JUMPER busbars — 0 loose jumper wires!
    Zone A: DIODE -> 330Ω -> LED (protected lighting)
    Zone B: POT -> MOTOR+FAN -> 2J (speed-regulated fan)
    Zone C: PUSH -> LDR -> BUZZER (daylight/torch alarm)
    Zone D: 330Ω -> RGB LED with CAPACITOR in parallel across the RGB bus!"""
    mods = [
        # Main input switch -> left vertical 5-pad bus (two chained 3 JUMPERs)
        mod("sc_12_slider_switch", 1, 3, 2, 3, level=1, step=2),
        mod("sc_15_3_jumper", 2, 1, 2, 3, level=0, step=2),
        mod("sc_15_3_jumper", 2, 3, 2, 5, level=2, step=2),
        # Zone A (Row 1): Diode -> 330ohm -> Blue LED
        mod("sc_05_diode", 2, 1, 3, 1, level=1, step=2),
        mod("sc_03_resistor", 3, 1, 4, 1, level=0, step=3),
        mod("sc_01_led", 4, 1, 5, 1, level=1, step=3),
        # Zone B (Row 2): POT -> Motor + Fan -> 2 JUMPER
        mod("sc_11_pot", 2, 2, 3, 2, level=1, step=3),
        mod("sc_07_motor", 3, 2, 4, 2, level=0, step=3, extra={"fan": True}),
        mod("sc_10_2_jumper", 4, 2, 5, 2, level=1, step=3),
        # Zone C (Row 4): Push Switch -> LDR -> Buzzer
        mod("sc_13_push_switch", 2, 4, 3, 4, level=1, step=3),
        mod("sc_08_ldr", 3, 4, 4, 4, level=0, step=3),
        mod("sc_04_buzzer", 4, 4, 5, 4, level=1, step=3),
        # Zone D (Row 5): 10K -> RGB LED (steady DC path!) + Capacitor parallel backup across row 5->6->5!
        mod("sc_14_resistor_10k", 2, 5, 3, 5, level=1, step=3),
        mod("sc_06_r_led", 3, 5, 4, 5, level=0, step=4),
        mod("sc_10_2_jumper", 4, 5, 5, 5, level=1, step=4),
        mod("sc_02_capacitor", 3, 5, 3, 6, level=2, step=4),
        mod("sc_10_2_jumper", 3, 6, 4, 6, level=1, step=4),
        mod("sc_10_2_jumper", 4, 6, 4, 5, level=2, step=4),
        # Right vertical 5-pad ground return bus (two chained 3 JUMPERs)
        mod("sc_15_3_jumper", 5, 1, 5, 3, level=0, step=2),
        mod("sc_15_3_jumper", 5, 3, 5, 5, level=2, step=2),
    ]
    return _annotate_power_mounts({"pos": [1, 3], "neg": [5, 3], "modules": mods, "wires": [], "has_fan": True})


# =====================================================================
# ALL 50 APPROVED ACTIVITIES (01-37 exact user list + 38-50 planned)
# =====================================================================
ACTIVITIES = [
    # 01 - 10
    (1,  "LED BULB CIRCUIT",                     [1,2],     "beginner",     15, "Protect the blue LED with a 330 ohm resistor snapped directly ring-to-ring.", "Learn how resistors limit current through LEDs.", tpl_series_chain(["sc_03_resistor", "sc_01_led"])),
    (2,  "USB FAN CIRCUIT",                      [1,2],     "beginner",     15, "Snap the power supply magnetic rings straight onto the motor to spin the 4-blade yellow fan.", "Convert electrical energy into spinning airflow.", tpl_series_chain(["sc_07_motor"], has_fan=True)),
    (3,  "TORCH LIGHT CIRCUIT",                  [1,2,3],   "beginner",     15, "Snap push switch, 330 ohm resistor, and blue LED ring-to-ring to build a torch.", "Use a momentary switch to control a lamp.", tpl_series_chain(["sc_13_push_switch", "sc_03_resistor", "sc_01_led"])),
    (4,  "TABLE FAN CIRCUIT",                    [1,2,3],   "beginner",     15, "Attach slider switch directly to the motor magnetic ring to run the desk fan.", "Compare toggle vs. momentary switching.", tpl_series_chain(["sc_12_slider_switch", "sc_07_motor"], has_fan=True)),
    (5,  "LASER BEAM LIGHT CIRCUIT",             [1,2,3],   "beginner",     15, "Press the button to pulse a focused steady blue LED beam (using steady LED rather than flashing RGB LED).", "Explore momentary switching of a steady light beam.", tpl_series_chain(["sc_13_push_switch", "sc_03_resistor", "sc_01_led"])),
    (6,  "HAND TRIMMER CIRCUIT",                 [2,3],     "beginner",     15, "Snap push switch directly onto the motor (no fan blade) to feel vibration.", "Observe vibration and mechanical motion.", tpl_series_chain(["sc_13_push_switch", "sc_07_motor"], has_fan=False)),
    (7,  "RGB LED LIGHT CIRCUIT",                [2,3],     "beginner",     20, "Switch on the single 3-color RGB LED (Red, Green, Blue) protected by a 330 ohm resistor.", "Observe R-G-B color cycling from a single LED.", tpl_series_chain(["sc_12_slider_switch", "sc_03_resistor", "sc_06_r_led"])),
    (8,  "STREET LIGHT CIRCUIT",                 [2,3],     "beginner",     20, "Real passive Dark-ON street light: LDR in parallel across the LED (after 330 ohm) turns the LED ON in darkness and OFF automatically in bright sunlight/torch.", "Understand automatic night-ON light shunting.", tpl_dark_on_shunt("sc_01_led")),
    (9,  "VOLUME CONTROL CIRCUIT",               [2,3],     "beginner",     20, "Attach the blue POT knob straight to the buzzer ring to control volume.", "Control voltage/current with a potentiometer.", tpl_series_chain(["sc_11_pot", "sc_04_buzzer"])),
    (10, "REFRIGERATOR LIGHT CIRCUIT",           [1,2,3],   "beginner",     15, "Simulate a fridge door switch snapped directly to resistor and LED.", "See how everyday appliances automate lights.", tpl_series_chain(["sc_13_push_switch", "sc_03_resistor", "sc_01_led"])),
    # 11 - 20
    (11, "FLOUR MILL SAFETY CIRCUIT",            [4,5],     "intermediate", 25, "Both the main slider switch and lid push switch must close before the motor spins.", "Learn real machine safety interlocks (AND logic).", tpl_series_chain(["sc_12_slider_switch", "sc_13_push_switch", "sc_07_motor"], has_fan=True)),
    (12, "ELEVATOR DOOR SAFETY CIRCUIT",         [4,5],     "intermediate", 25, "Slider and push switches power the RGB LED warning (330Ω) and buzzer alarm IN PARALLEL so neither starves the other.", "Combine parallel visual and sound alerts safely.", tpl_series_then_parallel(["sc_12_slider_switch", "sc_13_push_switch"], ["sc_03_resistor", "sc_06_r_led"], ["sc_04_buzzer"])),
    (13, "DOOR BELL CIRCUIT",                    [1,2,3],   "beginner",     15, "Snap push switch directly onto the active buzzer for an instant doorbell.", "Build a real momentary buzzer alert.", tpl_series_chain(["sc_13_push_switch", "sc_04_buzzer"])),
    (14, "FAN REGULATOR CIRCUIT",                [4,5],     "intermediate", 25, "Snap slider switch -> POT -> motor with yellow fan to regulate speed smoothly.", "Combine ON/OFF switching with variable speed.", tpl_series_chain(["sc_12_slider_switch", "sc_11_pot", "sc_07_motor"], has_fan=True)),
    (15, "2 WAY STAIRCASE LIGHT CIRCUIT",        [4,5,6],   "intermediate", 25, "Mount slider and push switches across two 3 JUMPER busbars to control the LED (dual-control OR adaptation).", "Compare alternate switching paths.", tpl_or_switches(["sc_03_resistor", "sc_01_led"])),
    (16, "CAR POWER WINDOW CIRCUIT",             [4,5,6],   "intermediate", 25, "Run the motor with a switch, then flip magnetic power rings to reverse up/down direction.", "Understand DC motor polarity reversal.", tpl_series_chain(["sc_12_slider_switch", "sc_07_motor"], has_fan=True)),
    (17, "2 WAY BELL CIRCUIT",                   [4,5],     "intermediate", 25, "Ring the buzzer from either a push switch or slider switch across 3 JUMPER busbars.", "Parallel OR control for bells.", tpl_or_switches(["sc_04_buzzer"])),
    (18, "TABLE LAMP CIRCUIT",                   [4,5],     "intermediate", 20, "Snap slider switch -> POT -> 330 ohm -> LED for a dimmable study lamp.", "Everyday dimmer switch lamp.", tpl_series_chain(["sc_12_slider_switch", "sc_11_pot", "sc_03_resistor", "sc_01_led"])),
    (19, "PIANO MAIN CIRCUIT",                   [4,5],     "intermediate", 25, "Tap the push switch while turning the POT knob attached directly to the buzzer.", "Explore interactive sound circuits.", tpl_series_chain(["sc_13_push_switch", "sc_11_pot", "sc_04_buzzer"])),
    (20, "JUICER POWER CIRCUIT",                 [4,5,6],   "intermediate", 25, "Lock the jar safety push switch and flip main power to run the spinning blades.", "Safety interlock in kitchen appliances.", tpl_series_chain(["sc_12_slider_switch", "sc_13_push_switch", "sc_07_motor"], has_fan=True)),
    # 21 - 30
    (21, "WATER LEVEL INDICATION CIRCUIT",       [7,8],     "intermediate", 25, "Test water across ADJ MODULE posts snapped directly with resistor and LED.", "Detect liquid level via conductivity.", tpl_series_chain(["sc_09_adj_module", "sc_03_resistor", "sc_01_led"])),
    (22, "WATER LEAK ALARM CIRCUIT",             [7,8],     "intermediate", 25, "Place damp paper across ADJ MODULE snapped straight to the buzzer alarm.", "Build a real leak-warning sensor.", tpl_series_chain(["sc_09_adj_module", "sc_04_buzzer"])),
    (23, "CONDUCTIVITY TEST CIRCUIT",            [4,5,6],   "intermediate", 30, "Test coins, foil, graphite, eraser, and plastic on ADJ MODULE driving LED (330Ω) and buzzer IN PARALLEL.", "Classify conductors vs. insulators with audio + visual output.", tpl_series_then_parallel(["sc_09_adj_module"], ["sc_03_resistor", "sc_01_led"], ["sc_04_buzzer"])),
    (24, "SUNSHINE INDICATION CIRCUIT",          [7,8],     "intermediate", 20, "Place the LDR in natural sunlight (or shine a man-made torch/lamp) to lower resistance and turn the indicator LED ON; shade it to turn OFF.", "Sense natural daylight vs. darkness using a photoresistor.", tpl_series_chain(["sc_08_ldr", "sc_03_resistor", "sc_01_led"])),
    (25, "SUNSET INDICATION CIRCUIT",            [7,8,9],   "intermediate", 25, "Real passive Sunset Indicator: LDR shunts current away from the RGB LED in bright sun (OFF), and turns the RGB LED ON automatically as darkness falls!", "Use LDR voltage division for dusk/night sensing.", tpl_dark_on_shunt("sc_06_r_led")),
    (26, "WASHING MACHINE SAFETY CIRCUIT",       [7,8],     "intermediate", 30, "Both door-lock switches power the spin motor+fan AND RGB LED indicator (330Ω) IN PARALLEL so the motor gets full current.", "Proper parallel motor + indicator safety circuit.", tpl_series_then_parallel(["sc_12_slider_switch", "sc_13_push_switch"], ["sc_07_motor"], ["sc_03_resistor", "sc_06_r_led"], has_fan=True)),
    (27, "SUNRISE ALARM CIRCUIT",                [7,8],     "intermediate", 20, "Shine natural sunlight or a man-made torch/phone flash onto the LDR to trigger the buzzer alarm; in darkness the buzzer stays OFF.", "Convert natural or man-made light into an audible alert.", tpl_series_chain(["sc_08_ldr", "sc_04_buzzer"])),
    (28, "DIMMER LIGHT CIRCUIT",                 [4,5],     "intermediate", 20, "Turn the POT shaft smoothly from minimum dim to bright LED glow.", "Variable resistance lighting control.", tpl_series_chain(["sc_11_pot", "sc_03_resistor", "sc_01_led"])),
    (29, "CAR SEAT BELT & DOOR WARNING DISPLAY", [5,6],     "intermediate", 25, "Either warning switch lights both blue LED and RGB LED IN PARALLEL (each protected by its own 330Ω resistor).", "Parallel dual dashboard warning indicators.", tpl_or_then_parallel(["sc_03_resistor", "sc_01_led"], ["sc_03_resistor", "sc_06_r_led"])),
    (30, "CAR SEAT BELT & DOOR WARNING ALARM",   [5,6],     "intermediate", 25, "Either warning switch activates RGB LED (330Ω) and buzzer alarm IN PARALLEL so both run at full strength.", "Parallel visual & audio vehicle safety alert.", tpl_or_then_parallel(["sc_03_resistor", "sc_06_r_led"], ["sc_04_buzzer"])),
    # 31 - 37
    (31, "PARALLEL CONNECTION OF LEDs",          [4,5,6],   "intermediate", 25, "Snap blue LED and 3-color RGB LED branches directly across two 3 JUMPER busbars (0 loose wires).", "Compare parallel brightness vs. series.", tpl_parallel_pair(None, ["sc_03_resistor", "sc_01_led"], ["sc_03_resistor", "sc_06_r_led"])),
    (32, "SERIES CONNECTION OF LEDs",            [4,5,6],   "intermediate", 25, "Snap blue LED and 3-color RGB LED end-to-end in series (works on 9V battery since Vf1+Vf2 ≈ 6V > 5V USB).", "Understand series forward-voltage drop & open-loop breaks.", tpl_series_chain(["sc_12_slider_switch", "sc_03_resistor", "sc_01_led", "sc_06_r_led"])),
    (33, "NOR GATE APPLICATION CIRCUIT",         [7,8,9,10],"advanced",     30, "Real truth-table-exact passive NOR gate! LED stays ON (1) ONLY when BOTH Slider and Push switches are OFF (0,0); pressing either shunts safely through 330Ω -> LED OFF (0).", "Verify the complete NOR truth table physically.", tpl_nor_shunt()),
    (34, "DEMONSTRATION OF CAPACITOR",           [7,8,9,10],"advanced",     25, "Hold button to charge 1000uF capacitor across 3 JUMPER rails, release and watch LED fade.", "Store and release electrical energy.", tpl_capacitor_demo(with_diode=False, load="sc_01_led", use_res=True)),
    (35, "DEMONSTRATION OF DIODE",               [7,8,9,10],"advanced",     25, "Test diode forward vs. flipped ring polarity to prove one-way current flow.", "Understand diode anode (+) and cathode (-).", tpl_series_chain(["sc_05_diode", "sc_03_resistor", "sc_01_led"])),
    (36, "SERIES CONNECTION OF RESISTORS",       [7,8,9,10],"advanced",     25, "Snap 330 ohm + 10K directly in series (10.33 kOhm) and observe the dim LED.", "Verify R_total = R1 + R2.", tpl_series_chain(["sc_12_slider_switch", "sc_03_resistor", "sc_14_resistor_10k", "sc_01_led"])),
    (37, "PARALLEL CONNECTION OF RESISTORS",     [7,8,9,10],"advanced",     25, "Place 330 ohm and 10K in parallel (~319 ohm) across 3 JUMPER busbars and compare LED brightness.", "Verify 1/R_total = 1/R1 + 1/R2.", tpl_parallel_pair("sc_01_led", ["sc_03_resistor"], ["sc_14_resistor_10k"])),
    # 38 - 50
    (38, "STUDY LAMP WITH ON/OFF SWITCH",        [1,2,3],   "beginner",     15, "Build a simple switched blue study lamp with 330 ohm protection and direct magnetic snap.", "Toggle switch lighting circuit.", tpl_series_chain(["sc_12_slider_switch", "sc_03_resistor", "sc_01_led"])),
    (39, "EMERGENCY BACKUP NIGHT LIGHT",         [7,8,9,10],"advanced",     25, "Charge capacitor via push switch & diode so the 3-color RGB LED stays glowing after power cuts.", "Energy backup in emergency lighting.", tpl_capacitor_demo(with_diode=True, load="sc_06_r_led", use_res=True)),
    (40, "SIMPLE SECURITY ALARM CIRCUIT",        [1,2,3],   "beginner",     15, "Snap slider switch straight to buzzer to arm a continuous alarm.", "Simple latching sound alert.", tpl_series_chain(["sc_12_slider_switch", "sc_04_buzzer"])),
    (41, "SMART RAIN ALARM CIRCUIT",             [7,8,9],   "intermediate", 25, "A drop of water across ADJ MODULE triggers RGB LED (330Ω) and buzzer IN PARALLEL so both alert clearly.", "Parallel weather-sensing safety alarm.", tpl_series_then_parallel(["sc_09_adj_module"], ["sc_03_resistor", "sc_06_r_led"], ["sc_04_buzzer"])),
    (42, "SOIL MOISTURE INDICATOR CIRCUIT",      [7,8,9],   "intermediate", 25, "Touch ADJ MODULE probes to dry vs. damp soil to test plant watering needs.", "Practical agriculture sensor demo.", tpl_series_chain(["sc_09_adj_module", "sc_03_resistor", "sc_01_led"])),
    (43, "CEILING FAN & LIGHT COMBO CIRCUIT",    [4,5,6],   "intermediate", 30, "Run a speed-controlled fan and an LED lamp in parallel across 3 JUMPER busbars.", "Home parallel distribution board.", tpl_parallel_pair("sc_12_slider_switch", ["sc_11_pot", "sc_07_motor"], ["sc_03_resistor", "sc_01_led"], has_fan=True)),
    (44, "AND GATE APPLICATION CIRCUIT",         [4,5,6],   "intermediate", 20, "LED turns ON only when BOTH slider and push switches are closed (A AND B).", "Digital logic AND gate with switches.", tpl_series_chain(["sc_12_slider_switch", "sc_13_push_switch", "sc_03_resistor", "sc_01_led"])),
    (45, "OR GATE APPLICATION CIRCUIT",          [4,5,6],   "intermediate", 20, "Buzzer sounds when EITHER switch closes across 3 JUMPER busbars (A OR B).", "Digital logic OR gate with switches.", tpl_or_switches(["sc_04_buzzer"])),
    (46, "MOTOR DIRECTION REVERSAL CIRCUIT",     [1,2,3],   "beginner",     15, "Swap the red and black magnetic power rings directly on the motor to reverse spin.", "DC polarity controls motor direction.", tpl_series_chain(["sc_07_motor"], has_fan=True)),
    (47, "CAPACITOR DELAYED BUZZER TIMER",       [7,8,9,10],"advanced",     30, "Diode blocks backflow while capacitor delivers a brief trailing beep after release.", "RC timing and diode blocking.", tpl_capacitor_demo(with_diode=True, load="sc_04_buzzer", use_res=False)),
    (48, "LIGHT-CONTROLLED SOLAR FAN DEMO",      [7,8,9],   "intermediate", 20, "Shine natural sunlight or a strong man-made torch onto the LDR to drive the DC fan motor; block the light to stop the fan.", "Simulate solar-powered ventilation using light.", tpl_series_chain(["sc_08_ldr", "sc_07_motor"], has_fan=True)),
    (49, "RESISTOR VALUE COMPARISON LAB",        [4,5,6],   "intermediate", 25, "Compare blue LED vs. RGB LED brightness across 330 ohm (bright) vs. 10K (dim) on 3 JUMPER branches.", "Ohm's Law I = V / R visually.", tpl_parallel_pair("sc_12_slider_switch", ["sc_03_resistor", "sc_01_led"], ["sc_14_resistor_10k", "sc_06_r_led"])),
    (50, "SMART HOME MINI CONTROL BOARD",        [8,9,10],  "advanced",     45, "Direct-snap 4-zone board integrating switches, diode, capacitor, POT, LDR, LEDs, buzzer, and fan with zero loose wires.", "Multi-zone smart home capstone circuit.", tpl_capstone()),
]


def slug_id(num, name):
    s = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return f"sc_act_{num:02d}_{s[:28].rstrip('_')}"


def validate_layout(layout):
    """Validates direct magnetic ring-to-ring stacking layouts."""
    errors = []
    pos = tuple(layout["pos"])
    neg = tuple(layout["neg"])
    for p in (pos, neg):
        if not (0 <= p[0] < COLS and 0 <= p[1] < ROWS):
            errors.append(f"Power pad out of bounds: {p}")

    # Check bounds, stack depth <= 3, and NO duplicate same-level body segments
    seg_by_level = set()
    pad_levels = defaultdict(list)
    for m in layout["modules"]:
        lvl = m.get("level", 0)
        pads = [tuple(p) for p in m["pads"]]
        for pad in pads:
            c, r = pad
            if not (0 <= c < COLS and 0 <= r < ROWS):
                errors.append(f"{m['id']} pad out of bounds: {pad}")
            if lvl in pad_levels[pad]:
                errors.append(f"Same-level ring collision at {pad} level {lvl} ({m['id']})")
            pad_levels[pad].append(lvl)
            if len(pad_levels[pad]) > 3:
                errors.append(f"Stack too tall (>3) at {pad}: {pad_levels[pad]}")
        for a, b in zip(pads, pads[1:]):
            seg = (min(a, b), max(a, b), lvl)
            if seg in seg_by_level:
                errors.append(f"Overlapping body segment {seg} ({m['id']})")
            seg_by_level.add(seg)

    # Power terminals must land on actual component magnetic rings (no floating power!)
    if pos not in pad_levels:
        errors.append(f"POS {pos} is not attached to any module magnetic ring!")
    if neg not in pad_levels:
        errors.append(f"NEG {neg} is not attached to any module magnetic ring!")
    if pos == neg:
        errors.append("POS and NEG on the same pad!")

    # Zero-load short circuit check + full loop connectivity check (Union-Find on pads)
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for w in layout.get("wires", []):
        p1, p2 = tuple(w["pads"][0]), tuple(w["pads"][1])
        union(p1, p2)
    for m in layout["modules"]:
        if m["id"] in ("sc_10_2_jumper", "sc_15_3_jumper"):
            p0 = tuple(m["pads"][0])
            for pk in m["pads"][1:]:
                union(p0, tuple(pk))
    if find(pos) == find(neg):
        errors.append("SHORT CIRCUIT: direct zero-load path between + and -!")

    for m in layout["modules"]:
        p0 = tuple(m["pads"][0])
        for pk in m["pads"][1:]:
            union(p0, tuple(pk))
    if find(pos) != find(neg):
        errors.append("OPEN LOOP: + and - not connected through any component path!")
    return errors


def make_schematic_svg(num, name, layout):
    """Generates crisp top-down 9x7 direct-snap magnetic board + external USB->OTG->9V Battery schematic."""
    W, H = 920, 560
    mx, my = 210, 96
    px, py = 72, 64
    els = []
    # External power chain on the left: 9V Battery -> OTG -> USB Cable -> POS/NEG free rings!
    els.append('<rect x="24" y="218" width="66" height="106" rx="8" fill="#1D4E9E" stroke="#0F172A" stroke-width="2"/>')
    els.append('<rect x="24" y="218" width="66" height="36" rx="6" fill="#F8FAFC" stroke="#0F172A" stroke-width="1.5"/>')
    els.append('<text x="57" y="242" text-anchor="middle" font-family="Segoe UI,Arial" font-size="14" font-weight="900" fill="#1D4E9E">HW</text>')
    els.append('<text x="57" y="286" text-anchor="middle" font-family="Segoe UI,Arial" font-size="12" font-weight="800" fill="#FFFFFF">9V</text>')
    els.append('<text x="57" y="302" text-anchor="middle" font-family="Segoe UI,Arial" font-size="9" font-weight="700" fill="#E2E8F0">BATTERY</text>')
    # OTG Socket + USB-A plug
    els.append('<rect x="42" y="198" width="30" height="20" rx="4" fill="#0284C7" stroke="#0F172A" stroke-width="1.5"/>')
    els.append('<path d="M 57 198 L 57 170 L 98 170" fill="none" stroke="#DC2626" stroke-width="3.5"/>')
    els.append('<path d="M 65 198 L 65 178 L 98 178" fill="none" stroke="#18181B" stroke-width="3.5"/>')
    els.append('<rect x="98" y="158" width="38" height="30" rx="4" fill="#F1F5F9" stroke="#334155" stroke-width="2"/>')
    els.append('<text x="117" y="150" text-anchor="middle" font-family="Segoe UI,Arial" font-size="9" font-weight="800" fill="#334155">OTG</text>')
    els.append('<rect x="136" y="162" width="24" height="22" rx="3" fill="#18181B"/>')

    # Baseplate
    els.append(f'<rect x="{mx-34}" y="{my-32}" width="{8*px+68}" height="{6*py+64}" rx="18" fill="#FEF08A" stroke="#CA8A04" stroke-width="4"/>')
    for r in range(ROWS):
        for c in range(COLS):
            cx, cy = mx + c * px, my + r * py
            els.append(f'<circle cx="{cx}" cy="{cy}" r="11" fill="#FDE047" stroke="#A16207" stroke-width="1.5"/>')

    # USB Red (+) and Black (-) power cable leads straight to free ends!
    pc, pr = layout["pos"]
    nc, nr = layout["neg"]
    ppx, ppy = mx + pc * px, my + pr * py
    npx, npy = mx + nc * px, my + nr * py
    els.append(f'<path d="M 160 168 C 175 168, {mx-42} {ppy}, {ppx} {ppy}" fill="none" stroke="#DC2626" stroke-width="4.5" stroke-linecap="round"/>')
    els.append(f'<path d="M 160 178 C 172 178, {mx-48} {npy+24}, {npx} {npy}" fill="none" stroke="#18181B" stroke-width="4.5" stroke-linecap="round"/>')

    colors = {
        "sc_01_led": "#0D2B45", "sc_02_capacitor": "#0C4A59", "sc_03_resistor": "#0B9A48",
        "sc_04_buzzer": "#0B9A48", "sc_05_diode": "#1352B8", "sc_06_r_led": "#1352B8",
        "sc_07_motor": "#C81E24", "sc_08_ldr": "#C81E24", "sc_09_adj_module": "#1352B8",
        "sc_10_2_jumper": "#1352B8", "sc_11_pot": "#F27405", "sc_12_slider_switch": "#F27405",
        "sc_13_push_switch": "#F27405", "sc_14_resistor_10k": "#1352B8", "sc_15_3_jumper": "#1352B8",
    }
    labels = {
        "sc_01_led": "LED", "sc_02_capacitor": "CAP", "sc_03_resistor": "330Ω",
        "sc_04_buzzer": "BUZZ", "sc_05_diode": "DIODE", "sc_06_r_led": "RGB",
        "sc_07_motor": "MOTOR", "sc_08_ldr": "LDR", "sc_09_adj_module": "ADJ",
        "sc_10_2_jumper": "2J", "sc_11_pot": "POT", "sc_12_slider_switch": "SLIDE",
        "sc_13_push_switch": "PUSH", "sc_14_resistor_10k": "10K", "sc_15_3_jumper": "3J",
    }
    # Sort by level so higher-stacked rings render on top!
    for m in sorted(layout["modules"], key=lambda x: x.get("level", 0)):
        (c1, r1), (c2, r2) = m["pads"][0], m["pads"][-1]
        x1, y1 = mx + c1 * px, my + r1 * py
        x2, y2 = mx + c2 * px, my + r2 * py
        col = colors.get(m["id"], "#334155")
        lbl = labels.get(m["id"], m["id"])
        els.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#FFFFFF" stroke-width="34" stroke-linecap="round"/>')
        els.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="26" stroke-linecap="round"/>')
        for pr_c, pr_r in m["pads"]:
            els.append(f'<circle cx="{mx+pr_c*px}" cy="{my+pr_r*py}" r="10" fill="#CBD5E1" stroke="#475569" stroke-width="2"/>')
        cx_m, cy_m = (x1 + x2) / 2, (y1 + y2) / 2
        pw = max(28, len(lbl) * 7 + 10)
        els.append(f'<rect x="{cx_m-pw/2}" y="{cy_m-9}" width="{pw}" height="18" rx="4" fill="{col}"/>')
        els.append(f'<text x="{cx_m}" y="{cy_m+4}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="11" font-weight="800" fill="#FFFFFF">{html.escape(lbl)}</text>')

    # Power ring indicators on free ends with exact TOP / UNDER seating badges
    pm = layout.get("pos_mount", "top").upper()
    nm = layout.get("neg_mount", "top").upper()
    els.append(f'<circle cx="{ppx}" cy="{ppy}" r="13" fill="#0B70B8" stroke="#FFFFFF" stroke-width="2.5"/>')
    els.append(f'<text x="{ppx}" y="{ppy+5}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="16" font-weight="900" fill="#FFFFFF">+</text>')
    els.append(f'<rect x="{ppx-20}" y="{ppy-29}" width="40" height="13" rx="6" fill="#0B70B8"/><text x="{ppx}" y="{ppy-19}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="7.5" font-weight="800" fill="#FFFFFF">{pm}</text>')
    els.append(f'<circle cx="{npx}" cy="{npy}" r="13" fill="#18181B" stroke="#FFFFFF" stroke-width="2.5"/>')
    els.append(f'<text x="{npx}" y="{npy+6}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="19" font-weight="900" fill="#FFFFFF">−</text>')
    els.append(f'<rect x="{npx-22}" y="{npy+17}" width="44" height="13" rx="6" fill="#18181B"/><text x="{npx}" y="{npy+26}" text-anchor="middle" font-family="Segoe UI,Arial" font-size="7.5" font-weight="800" fill="#FFFFFF">{nm}</text>')

    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
        f'<rect width="{W}" height="{H}" rx="16" fill="#FFFFFF" stroke="#0B70B8" stroke-width="3"/>'
        f'<rect x="0" y="0" width="{W}" height="56" rx="14" fill="#F0F7FC"/>'
        f'<rect x="0" y="42" width="{W}" height="14" fill="#F0F7FC"/>'
        f'<rect x="0" y="55" width="{W}" height="3" fill="#F37E20"/>'
        f'<text x="24" y="36" font-family="Segoe UI,Arial" font-size="11" font-weight="900" fill="#0B70B8">ENGAGE <tspan fill="#F37E20">THE YOUNGAGE</tspan></text>'
        f'<text x="{W/2+40}" y="36" text-anchor="middle" font-family="Segoe UI,Arial" font-size="18" font-weight="800" fill="#0F172A">#{num:02d} {html.escape(name)}</text>'
        f'<text x="{W-20}" y="{H-14}" text-anchor="end" font-family="Segoe UI,Arial" font-size="9" font-weight="700" fill="#505355">Direct Magnetic Ring Snap • 0 Loose Wires</text>'
        + "".join(els)
        + '</svg>'
    )


def build_bom(layout):
    counts = defaultdict(int)
    for m in layout["modules"]:
        counts[m["id"]] += 1
    if layout.get("has_fan"):
        counts["sc_17_fan"] += 1
    counts["sc_18_usb_cable"] = 1
    counts["sc_19_battery_otg_socket"] = 1
    counts["sc_16_dc_battery"] = 1
    counts["sc_21_magnet_base_plate"] = 1
    if layout.get("wires"):
        counts["sc_20_jumper_wire"] = len(layout["wires"])
    return [{"component_id": k, "qty": v} for k, v in counts.items()]


def main():
    SC_PROD.mkdir(parents=True, exist_ok=True)
    export_list = []
    total_errs = 0
    total_wires = 0
    grade_buckets = defaultdict(list)

    for num, name, grades, diff, mins, desc, obj, layout in ACTIVITIES:
        aid = slug_id(num, name)
        errs = validate_layout(layout)
        if errs:
            print(f"  [ERROR] #{num:02d} {name}: {errs}")
            total_errs += len(errs)
        total_wires += len(layout.get("wires", []))

        adir = SC_PROD / aid
        (adir / "renders").mkdir(parents=True, exist_ok=True)
        (adir / "reference_photos").mkdir(parents=True, exist_ok=True)

        bom = build_bom(layout)
        has_ldr = any(m["id"] == "sc_08_ldr" for m in layout["modules"])
        is_dark_on = num in (8, 25)
        layout["requires_light"] = has_ldr
        if has_ldr:
            layout["ldr_mode"] = "dark_on_shunt" if is_dark_on else "light_on_series"
            layout["light_sources"] = ["natural_sunlight", "manmade_torch_or_lamp"]
        steps = build_exact_steps(num, layout, has_ldr, is_dark_on)
        analogy, what_happens, why_it_works, try_this, safety_tip = STORY_BANK[num]
        story = {
            "analogy": analogy,
            "what_happens": what_happens,
            "why_it_works": why_it_works,
            "try_this": try_this,
            "safety_tip": safety_tip,
        }

        (adir / "circuit_layout.json").write_text(json.dumps(layout, indent=2), encoding="utf-8")
        (adir / "product.json").write_text(json.dumps({
            "id": aid, "activity_number": num, "name": name, "category": "smart_circuit",
            "difficulty": diff, "recommended_grades": grades, "estimated_time_minutes": mins,
            "learning_objectives": [obj], "stem_experiment": desc,
            "story": story,
            "safety_flags": ["small_magnets_warning"], "bom": bom,
            "assembly_style": "direct_magnetic_ring_snap",
            "loose_jumper_wires": len(layout.get("wires", [])),
            "arrangement_status": "grid_9x7_direct_snap_validated" if not errs else "needs_fix",
        }, indent=2), encoding="utf-8")
        (adir / "assembly.json").write_text(json.dumps({
            "product_id": aid, "version": "3.0.0", "status": "validated_direct_snap_9x7",
            "steps": steps,
        }, indent=2), encoding="utf-8")
        (adir / "schematic.svg").write_text(make_schematic_svg(num, name, layout), encoding="utf-8")

        for g in grades:
            grade_buckets[g].append(aid)

        export_list.append({
            "id": aid, "num": num, "name": name, "grades": grades,
            "difficulty": diff, "minutes": mins, "desc": desc, "objective": obj,
            "story": story,
            "layout": layout, "bom": bom, "steps": steps,
        })

    js_path = WORKSPACE / "sc_activities_data.js"
    js_path.write_text("window.SC_ACTIVITIES = " + json.dumps(export_list, separators=(",", ":")) + ";", encoding="utf-8")

    curr_path = DATA_ROOT / "curriculum" / "grades_1_to_10.json"
    curr = json.loads(curr_path.read_text(encoding="utf-8"))
    for gobj in curr["grades"]:
        g = gobj["grade"]
        if "smart_circuit" not in gobj["categories"]:
            gobj["categories"].append("smart_circuit")
        gobj["products"] = [p for p in gobj["products"] if not p.startswith("sc_act_")]
        gobj["products"].extend(grade_buckets[g])
    curr_path.write_text(json.dumps(curr, indent=2), encoding="utf-8")

    j_counts = sum(1 for a in export_list if any(m["id"] in ("sc_10_2_jumper", "sc_15_3_jumper") for m in a["layout"]["modules"]))
    print(f"Generated {len(export_list)} direct-snap Smart Circuit activities -> {total_errs} errors, {total_wires} loose wires, {j_counts} activities using 3J/2J busbars.")
    print(f"sc_activities_data.js: {js_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
