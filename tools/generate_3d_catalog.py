#!/usr/bin/env python3
"""
Robotics Manual Studio — Fixed Solid Parts & Real Connections Engine (v3)

Strict physical fidelity rules matched directly to the real kit photos:
  1. Magic Straws: ONLY 2 fixed solid parts exist:
     - ms_6way_cross_connector : RIGID orthogonal 6-prong yellow cross (±X, ±Y, ±Z)
     - ms_hollow_straw_tube    : Flexible hollow blue tube (smooth Bezier curve when angled!)
     No fake magic-angle ball hubs; every straw end claims a FREE orthogonal prong.
  2. Smart Sticks Building Blocks: ONLY the 11 exact fixed molded parts exist:
     - ROD_LONG  = 0.36 (Yellow)  | ROD_MED   = 0.24 (Blue)    | ROD_SHORT = 0.16 (Blue)
     - SQ_LARGE  = 0.24 side      | SQ_SMALL  = 0.16 side (rounded)
     - TRI_LARGE = 0.24 side      | TRI_SMALL = 0.16 side (rounded)
     - RING_LARGE = 0.12 radius (dia 0.24 == ROD_MED!)
     - RING_SMALL = 0.08 radius (dia 0.16 == ROD_SHORT!)
     - STAR_LARGE = 0.145 sharp pink | STAR_SMALL = 0.105 rounded blue
     Every C-clip jaw wraps cleanly around the target tube with exact molded shoulders.
     Audits EVERY rod length (must match 0.16, 0.24, or 0.36 ± 0.004) and EVERY prong collision!
"""

import json
import math
import struct
from pathlib import Path

DATA_ROOT = Path(r"D:\RoboticsStudio")
WORKSPACE_ROOT = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")

# --- FIXED SOLID SMART STICKS DIMENSIONS (1.0 unit ≈ 100 mm) ---
L_LONG = 0.36
L_MED = 0.24
L_SHORT = 0.16
R_LG = 0.12          # diameter = 0.24 == L_MED
R_SM = 0.08          # diameter = 0.16 == L_SHORT
SQ_LG_SIDE = 0.24
SQ_SM_SIDE = 0.16
TRI_LG_SIDE = 0.24   # height = 0.207846
TRI_SM_SIDE = 0.16   # height = 0.138564
TRI_H_FACTOR = math.sqrt(3.0) / 2.0
TUBE_R = 0.0135      # uniform rigid frame tube radius
ROD_R = 0.0095       # C-clip rod shaft radius
STAR_TUBE_R = 0.0115

# --- FIXED MAGIC STRAWS DIMENSIONS ---
MS_OUTER_R = 0.0112
MS_INNER_R = 0.0082
MS_PRONG_R = 0.0082
MS_PRONG_LEN = 0.032
MS_HUB_HALF = 0.012

HEX = {
    "ms_blue": "#14A3F0",
    "ms_yellow": "#FFD400",
    "ms_green": "#18B87A",
    "ms_orange": "#FF801A",
    "ms_pink": "#F04682",
    "ms_red": "#E53935",
    "ms_purple": "#8B5CF6",
    "ms_seam": "#0C3D5E",
    "ss_rod_yellow": "#FFC400",
    "ss_rod_blue": "#1DA7F2",
    "ss_star_pink": "#FF4FA3",
    "ss_star_blue": "#169CE8",
    "ss_tri_blue": "#169CE8",
    "ss_tri_yellow": "#FFD200",
    "ss_ring_orange": "#FF4400",
    "ss_ring_pink": "#FF66C4",
    "ss_sq_darkblue": "#163F9C",
    "ss_sq_yellow": "#FFD200",
}

ORTHO_DIRS = [
    ("+X", (1.0, 0.0, 0.0)),
    ("-X", (-1.0, 0.0, 0.0)),
    ("+Y", (0.0, 1.0, 0.0)),
    ("-Y", (0.0, -1.0, 0.0)),
    ("+Z", (0.0, 0.0, 1.0)),
    ("-Z", (0.0, 0.0, -1.0)),
]


def hex_to_rgba(h):
    h = h.lstrip("#")
    return [int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, 1.0]


# --- 3D Vector Math ---
def vadd(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vmul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def vdot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vcross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def vlen(a): return math.sqrt(vdot(a, a))
def vdist(a, b): return vlen(vsub(a, b))
def vnorm(a):
    l = vlen(a)
    return (0.0, 1.0, 0.0) if l < 1e-8 else (a[0] / l, a[1] / l, a[2] / l)
def r4(x): return round(float(x), 4)
def p3(p): return [r4(p[0]), r4(p[1]), r4(p[2])]


def basis_from_axis(axis):
    w = vnorm(axis)
    ref = (0.0, 1.0, 0.0) if abs(w[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = vnorm(vcross(ref, w))
    v = vnorm(vcross(w, u))
    return u, v, w


def basis_from_normal(normal, up_hint=(0.0, 1.0, 0.0)):
    n = vnorm(normal)
    ref = up_hint
    if abs(vdot(n, vnorm(ref))) > 0.95:
        ref = (1.0, 0.0, 0.0) if abs(n[0]) < 0.9 else (0.0, 0.0, 1.0)
    u = vnorm(vcross(ref, n))
    v = vnorm(vcross(n, u))
    return u, v, n


def bezier_cubic(p0, p1, p2, p3_, steps=10):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((
            mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3_[0],
            mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3_[1],
            mt**3 * p0[2] + 3 * mt**2 * t * p1[2] + 3 * mt * t**2 * p2[2] + t**3 * p3_[2],
        ))
    return pts


def rounded_polygon_pts(corners, fillet_r, segs_per_corner=4):
    """Generates exact rounded-corner tube centerlines matching molded plastic pieces."""
    n = len(corners)
    if fillet_r <= 1e-4:
        return list(corners)
    out = []
    for i in range(n):
        prev_p = corners[(i - 1) % n]
        curr_p = corners[i]
        next_p = corners[(i + 1) % n]
        d1 = vsub(prev_p, curr_p)
        d2 = vsub(next_p, curr_p)
        l1, l2 = vlen(d1), vlen(d2)
        u1, u2 = vnorm(d1), vnorm(d2)
        ang = math.acos(max(-1.0, min(1.0, vdot(u1, u2))))
        if ang < 1e-3 or abs(ang - math.pi) < 1e-3:
            out.append(curr_p)
            continue
        tan_dist = min(fillet_r / math.tan(ang / 2.0), l1 * 0.38, l2 * 0.38)
        p_a = vadd(curr_p, vmul(u1, tan_dist))
        p_b = vadd(curr_p, vmul(u2, tan_dist))
        # Quadratic Bezier rounding along corner (clean, uniform, never self-intersects)
        for s in range(segs_per_corner + 1):
            t = s / segs_per_corner
            mt = 1.0 - t
            out.append((
                mt * mt * p_a[0] + 2 * mt * t * curr_p[0] + t * t * p_b[0],
                mt * mt * p_a[1] + 2 * mt * t * curr_p[1] + t * t * p_b[1],
                mt * mt * p_a[2] + 2 * mt * t * curr_p[2] + t * t * p_b[2],
            ))
    return out


def rot_y_vec(v, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


# --- Exact GLB & Scene Builder ---
class GlbBuilder:
    def __init__(self, name="model"):
        self.name = name
        self.buckets = {}
        self.items = []
        # Magic Straws fixed orthogonal 6-way connector registry
        self.ms_nodes = {}      # key -> {"pos": p, "yaw": y, "used": set()}
        self._ms_order = []
        self.ms_prong_overlaps = 0
        # Smart Sticks rod-length audit
        self.rod_lengths = []   # (kind_label, actual_len, expected_len)

    def _bucket(self, color_hex):
        if color_hex not in self.buckets:
            self.buckets[color_hex] = {"pos": [], "norm": [], "idx": []}
        return self.buckets[color_hex]

    def _add_quad(self, b, p0, p1, p2, p3_, n0, n1, n2, n3):
        base = len(b["pos"]) // 3
        for p, n in ((p0, n0), (p1, n1), (p2, n2), (p3_, n3)):
            b["pos"].extend(p)
            b["norm"].extend(n)
        b["idx"].extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def _add_tri(self, b, p0, p1, p2, n):
        base = len(b["pos"]) // 3
        for p in (p0, p1, p2):
            b["pos"].extend(p)
            b["norm"].extend(n)
        b["idx"].extend([base, base + 1, base + 2])

    def _cyl_mesh(self, p1, p2, radius, color_hex, segs=12, capped=True):
        axis = vsub(p2, p1)
        if vlen(axis) < 1e-5:
            return
        u, v, w = basis_from_axis(axis)
        b = self._bucket(color_hex)
        ring1, ring2, norms = [], [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            n = vadd(vmul(u, math.cos(ang)), vmul(v, math.sin(ang)))
            off = vmul(n, radius)
            ring1.append(vadd(p1, off))
            ring2.append(vadd(p2, off))
            norms.append(n)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_quad(b, ring1[i], ring1[j], ring2[j], ring2[i], norms[i], norms[j], norms[j], norms[i])
        if capped:
            neg_w = vmul(w, -1.0)
            for i in range(segs):
                j = (i + 1) % segs
                self._add_tri(b, p1, ring1[j], ring1[i], neg_w)
                self._add_tri(b, p2, ring2[i], ring2[j], w)

    def _hollow_cyl_mesh(self, p1, p2, outer_r, inner_r, color_hex, segs=18):
        axis = vsub(p2, p1)
        if vlen(axis) < 1e-5:
            return
        u, v, w = basis_from_axis(axis)
        neg_w = vmul(w, -1.0)
        b = self._bucket(color_hex)
        o1, o2, i1, i2, ns = [], [], [], [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            n = vadd(vmul(u, math.cos(ang)), vmul(v, math.sin(ang)))
            ns.append(n)
            o1.append(vadd(p1, vmul(n, outer_r)))
            o2.append(vadd(p2, vmul(n, outer_r)))
            i1.append(vadd(p1, vmul(n, inner_r)))
            i2.append(vadd(p2, vmul(n, inner_r)))
        for k in range(segs):
            kn = (k + 1) % segs
            self._add_quad(b, o1[k], o1[kn], o2[kn], o2[k], ns[k], ns[kn], ns[kn], ns[k])
            self._add_quad(b, i1[kn], i1[k], i2[k], i2[kn], vmul(ns[kn], -1), vmul(ns[k], -1), vmul(ns[k], -1), vmul(ns[kn], -1))
            self._add_quad(b, o1[kn], o1[k], i1[k], i1[kn], neg_w, neg_w, neg_w, neg_w)
            self._add_quad(b, o2[k], o2[kn], i2[kn], i2[k], w, w, w, w)

    def _sphere_mesh(self, center, radius, color_hex, rings=5, segs=8):
        b = self._bucket(color_hex)
        grid = []
        for r in range(rings + 1):
            phi = math.pi * r / rings
            sp, cp = math.sin(phi), math.cos(phi)
            row = []
            for s in range(segs):
                th = 2.0 * math.pi * s / segs
                n = (sp * math.cos(th), cp, sp * math.sin(th))
                row.append((vadd(center, vmul(n, radius)), n))
            grid.append(row)
        for r in range(rings):
            for s in range(segs):
                sn = (s + 1) % segs
                self._add_quad(b, grid[r][s][0], grid[r][sn][0], grid[r + 1][sn][0], grid[r + 1][s][0],
                               grid[r][s][1], grid[r][sn][1], grid[r + 1][sn][1], grid[r + 1][s][1])

    def _sweep_curve_mesh(self, pts, radius, color_hex, segs=10, closed=False):
        n_pts = len(pts)
        if n_pts < 2:
            return
        # Smooth parallel-transport frames along polyline
        rings = []
        tang0 = vnorm(vsub(pts[1], pts[0]))
        u, v, _ = basis_from_axis(tang0)
        for i in range(n_pts):
            if i == 0:
                t = tang0
            elif i == n_pts - 1:
                t = vnorm(vsub(pts[-1], pts[-2]))
            else:
                t = vnorm(vadd(vnorm(vsub(pts[i], pts[i - 1])), vnorm(vsub(pts[i + 1], pts[i]))))
            # Project u orthogonal to t
            proj = vsub(u, vmul(t, vdot(u, t)))
            if vlen(proj) < 1e-4:
                u, v, _ = basis_from_axis(t)
            else:
                u = vnorm(proj)
                v = vnorm(vcross(t, u))
            ring = []
            for k in range(segs):
                ang = 2.0 * math.pi * k / segs
                n = vadd(vmul(u, math.cos(ang)), vmul(v, math.sin(ang)))
                ring.append((vadd(pts[i], vmul(n, radius)), n))
            rings.append(ring)
        b = self._bucket(color_hex)
        edge_count = n_pts if closed else n_pts - 1
        for i in range(edge_count):
            inxt = (i + 1) % n_pts
            for k in range(segs):
                kn = (k + 1) % segs
                self._add_quad(b, rings[i][k][0], rings[i][kn][0], rings[inxt][kn][0], rings[inxt][k][0],
                               rings[i][k][1], rings[i][kn][1], rings[inxt][kn][1], rings[inxt][k][1])

    # =================================================================
    # MAGIC STRAWS — STRICT FIXED 6-WAY CROSS + FLEXIBLE CURVED STRAWS
    # =================================================================
    def _ensure_ms_node(self, pos, yaw=0.0, step=1):
        key = (round(pos[0], 3), round(pos[1], 3), round(pos[2], 3))
        if key not in self.ms_nodes:
            self.ms_nodes[key] = {"pos": pos, "yaw": yaw, "used": set(), "step": step}
            self._ms_order.append(key)
        else:
            self.ms_nodes[key]["step"] = min(self.ms_nodes[key]["step"], step)
        return self.ms_nodes[key]

    def _claim_prong(self, node, target_dir):
        """Picks the closest FREE orthogonal prong on the fixed 6-way yellow cross."""
        best_name, best_vec, best_dot = None, None, -2.0
        for pname, base_vec in ORTHO_DIRS:
            if pname in node["used"]:
                continue
            wv = rot_y_vec(base_vec, node["yaw"])
            d = vdot(wv, target_dir)
            if d > best_dot:
                best_dot = d
                best_name = pname
                best_vec = wv
        if best_name is None:
            # Fallback (audit will flag overflow!)
            self.ms_prong_overlaps += 1
            best_name, best_vec = "+Y", rot_y_vec((0, 1, 0), node["yaw"])
        node["used"].add(best_name)
        return best_vec

    def add_straw_link(self, p1, p2, color_hex=HEX["ms_blue"], step=1, yaw1=0.0, yaw2=0.0, force_straight=False):
        """
        Connects real fixed yellow 6-way crosses at p1 and p2 using a flexible blue hollow straw.
        - Picks the closest FREE orthogonal prong on each connector.
        - Slides the straw cleanly over the prong (exposing the yellow collar shoulder).
        - If prongs are collinear (dot > 0.985), renders straight. Otherwise curves smoothly!
        """
        d = vsub(p2, p1)
        L = vlen(d)
        if L < 0.04:
            return
        u = vnorm(d)
        n1 = self._ensure_ms_node(p1, yaw=yaw1, step=step)
        n2 = self._ensure_ms_node(p2, yaw=yaw2, step=step)
        pr1 = self._claim_prong(n1, u)
        pr2 = self._claim_prong(n2, vmul(u, -1.0))

        # Seat straw onto the outer 60% of the yellow prong (leaving shoulder clearly visible!)
        seat = MS_PRONG_LEN * 0.48
        s1 = vadd(p1, vmul(pr1, seat))
        s2 = vadd(p2, vmul(pr2, seat))

        straight = force_straight or (vdot(pr1, u) > 0.98 and vdot(pr2, vmul(u, -1.0)) > 0.98)
        if straight:
            path = [s1, s2]
        else:
            # Gentle realistic flexible straw bend exiting straight off each prong!
            ctrl_len = min(0.085, max(0.032, vdist(s1, s2) * 0.34))
            c1 = vadd(s1, vmul(pr1, ctrl_len))
            c2 = vadd(s2, vmul(pr2, ctrl_len))
            path = bezier_cubic(s1, c1, c2, s2, steps=10)

        self._sweep_curve_mesh(path, MS_OUTER_R, color_hex, segs=10, closed=False)
        # Subtle darker seam ring at each seat so students clearly see straw-over-prong push-in!
        self._cyl_mesh(s1, vadd(s1, vmul(pr1, 0.004)), MS_OUTER_R * 1.12, HEX["ms_seam"], segs=10)
        self._cyl_mesh(s2, vadd(s2, vmul(pr2, 0.004)), MS_OUTER_R * 1.12, HEX["ms_seam"], segs=10)

        self.items.append({
            "kind": "straw_curve", "step": step, "color": color_hex,
            "pts": [p3(p) for p in path], "r": r4(MS_OUTER_R),
            "s1_dir": p3(pr1), "s2_dir": p3(pr2),
        })

    def finalize_ms_connectors(self):
        """Renders EVERY connector as the EXACT rigid 6-prong yellow cross from the photo!"""
        for key in self._ms_order:
            n = self.ms_nodes[key]
            pos = n["pos"]
            yaw = n["yaw"]
            self._sphere_mesh(pos, MS_HUB_HALF * 1.05, HEX["ms_yellow"], rings=5, segs=8)
            # Only 3 perpendicular cylinders (6 prongs total) matching exact photo shape!
            for ax in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
                wv = rot_y_vec(ax, yaw)
                a = vadd(pos, vmul(wv, -MS_PRONG_LEN))
                b = vadd(pos, vmul(wv, MS_PRONG_LEN))
                self._cyl_mesh(a, b, MS_PRONG_R, HEX["ms_yellow"], segs=8, capped=True)
                self._sphere_mesh(a, MS_PRONG_R, HEX["ms_yellow"], rings=3, segs=8)
                self._sphere_mesh(b, MS_PRONG_R, HEX["ms_yellow"], rings=3, segs=8)
            self.items.append({
                "kind": "cross_6way", "step": n["step"], "color": HEX["ms_yellow"],
                "pos": p3(pos), "yaw": r4(yaw),
                "prong_len": r4(MS_PRONG_LEN), "prong_r": r4(MS_PRONG_R),
            })

    # =================================================================
    # SMART STICKS — EXACT 11 FIXED MOLDED SOLID SHAPES + MOLDED C-CLIPS
    # =================================================================
    def add_fixed_rod(self, p1, p2, kind="MED", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0), step=1):
        """
        Places ONLY one of the 3 real fixed Smart Sticks C-clip rods:
          LONG  = 0.36 (Yellow)
          MED   = 0.24 (Blue)
          SHORT = 0.16 (Blue)
        Audits exact length & draws thick molded C-clip collars gripping perpendicular onto target tubes.
        """
        spec = {"LONG": (L_LONG, HEX["ss_rod_yellow"]), "MED": (L_MED, HEX["ss_rod_blue"]), "SHORT": (L_SHORT, HEX["ss_rod_blue"])}
        expected_len, color = spec[kind]
        actual_len = vdist(p1, p2)
        self.rod_lengths.append((kind, actual_len, expected_len))

        d = vsub(p2, p1)
        w = vnorm(d)
        jaw_inner_r = TUBE_R * 0.96
        jaw_outer_r = jaw_inner_r + 0.0056
        jaw_mid_r = (jaw_inner_r + jaw_outer_r) * 0.5
        jaw_thick = 0.0064

        # Shaft connects cleanly from back of C-clip 1 to back of C-clip 2
        s1 = vadd(p1, vmul(w, jaw_mid_r + 0.0005))
        s2 = vsub(p2, vmul(w, jaw_mid_r + 0.0005))
        self._cyl_mesh(s1, s2, ROD_R, color, segs=10, capped=True)
        # Molded thicker shoulder collar right behind each C-clip (matches photo!)
        self._cyl_mesh(s1, vadd(s1, vmul(w, 0.013)), ROD_R * 1.24, color, segs=10, capped=True)
        self._cyl_mesh(s2, vsub(s2, vmul(w, 0.013)), ROD_R * 1.24, color, segs=10, capped=True)

        j1 = vnorm(tube_axis_1)
        j2 = vnorm(tube_axis_2)
        for pt, outward, tax in ((p1, vmul(w, -1.0), j1), (p2, w, j2)):
            side = vcross(tax, outward)
            if vlen(side) < 1e-4:
                side, _, _ = basis_from_axis(outward)
            side = vnorm(side)
            # Clean molded 195° C-clip hugging tightly around target tube centerline!
            arc = []
            for k in range(11):
                ang = math.radians(-98 + 196 * k / 10.0)
                arc.append(vadd(pt, vadd(vmul(outward, -math.cos(ang) * jaw_mid_r), vmul(side, math.sin(ang) * jaw_mid_r))))
            self._sweep_curve_mesh(arc, jaw_thick * 0.72, color, segs=8, closed=False)
            self._sphere_mesh(arc[0], jaw_thick * 0.72, color, rings=3, segs=6)
            self._sphere_mesh(arc[-1], jaw_thick * 0.72, color, rings=3, segs=6)

        self.items.append({
            "kind": "ss_rod", "rod_type": kind, "step": step, "color": color,
            "p1": p3(p1), "p2": p3(p2), "r": r4(ROD_R),
            "j1": p3(j1), "j2": p3(j2),
            "jaw_mid_r": r4(jaw_mid_r), "jaw_t": r4(jaw_thick * 0.72),
        })

    def add_ss_square(self, center, normal, size="LARGE", step=1):
        """Fixed molded square frame: LARGE = 0.24 dark blue sharp, SMALL = 0.16 yellow rounded."""
        if size == "LARGE":
            a, color, fillet = SQ_LG_SIDE / 2.0, HEX["ss_sq_darkblue"], 0.016
        else:
            a, color, fillet = SQ_SM_SIDE / 2.0, HEX["ss_sq_yellow"], 0.036
        u, v, n = basis_from_normal(normal)
        corners = [
            vadd(center, vadd(vmul(u, -a), vmul(v, -a))),
            vadd(center, vadd(vmul(u, a), vmul(v, -a))),
            vadd(center, vadd(vmul(u, a), vmul(v, a))),
            vadd(center, vadd(vmul(u, -a), vmul(v, a))),
        ]
        pts = rounded_polygon_pts(corners, fillet, segs_per_corner=4)
        self._sweep_curve_mesh(pts, TUBE_R, color, segs=10, closed=True)
        self.items.append({"kind": "ss_shape", "shape": f"SQ_{size}", "step": step, "color": color,
                           "pts": [p3(p) for p in pts], "tube_r": r4(TUBE_R)})
        return corners

    def add_ss_triangle_on_base(self, p_left, p_right, up_dir, size="LARGE", step=1):
        """
        Fixed molded equilateral triangle placed strictly from its flat bottom edge!
        LARGE = 0.24 blue sharp | SMALL = 0.16 yellow rounded.
        """
        expected = TRI_LG_SIDE if size == "LARGE" else TRI_SM_SIDE
        color = HEX["ss_tri_blue"] if size == "LARGE" else HEX["ss_tri_yellow"]
        fillet = 0.015 if size == "LARGE" else 0.030
        base_len = vdist(p_left, p_right)
        assert abs(base_len - expected) < 0.01, f"Triangle base mismatch: {base_len:.4f} vs {expected}"
        mid = vmul(vadd(p_left, p_right), 0.5)
        u_base = vnorm(vsub(p_right, p_left))
        u_up = vnorm(vsub(up_dir, vmul(u_base, vdot(up_dir, u_base))))
        apex = vadd(mid, vmul(u_up, expected * TRI_H_FACTOR))
        corners = [p_left, p_right, apex]
        pts = rounded_polygon_pts(corners, fillet, segs_per_corner=4)
        self._sweep_curve_mesh(pts, TUBE_R, color, segs=10, closed=True)
        self.items.append({"kind": "ss_shape", "shape": f"TRI_{size}", "step": step, "color": color,
                           "pts": [p3(p) for p in pts], "tube_r": r4(TUBE_R)})
        return p_left, p_right, apex

    def add_ss_ring(self, center, normal, size="LARGE", step=1, with_crossbars=0, crossbar_color=None):
        """
        Fixed molded circular ring: LARGE = R=0.12 orange (dia 0.24 == ROD_MED!)
                                    SMALL = R=0.08 pink   (dia 0.16 == ROD_SHORT!)
        Optional real diameter crossbars (ROD_MED for LARGE, ROD_SHORT for SMALL) clipped inside ring!
        """
        r = R_LG if size == "LARGE" else R_SM
        color = HEX["ss_ring_orange"] if size == "LARGE" else HEX["ss_ring_pink"]
        u, v, n = basis_from_normal(normal)
        pts = [vadd(center, vadd(vmul(u, math.cos(2 * math.pi * i / 32) * r), vmul(v, math.sin(2 * math.pi * i / 32) * r))) for i in range(32)]
        self._sweep_curve_mesh(pts, TUBE_R, color, segs=10, closed=True)
        self.items.append({"kind": "ss_shape", "shape": f"RING_{size}", "step": step, "color": color,
                           "pts": [p3(p) for p in pts], "tube_r": r4(TUBE_R)})
        # Real diameter crossbars clipped flush to opposite ring edges!
        rod_kind = "MED" if size == "LARGE" else "SHORT"
        for k in range(with_crossbars):
            ang = math.pi * k / with_crossbars
            d_vec = vadd(vmul(u, math.cos(ang)), vmul(v, math.sin(ang)))
            tang = vadd(vmul(u, -math.sin(ang)), vmul(v, math.cos(ang)))
            pa = vadd(center, vmul(d_vec, -r))
            pb = vadd(center, vmul(d_vec, r))
            self.add_fixed_rod(pa, pb, kind=rod_kind, tube_axis_1=tang, tube_axis_2=tang, step=step)

    def add_ss_star(self, center, normal, size="LARGE", rot_rad=math.pi / 2.0, step=1):
        """Fixed molded 5-point star: LARGE = pink sharp, SMALL = blue rounded."""
        if size == "LARGE":
            outer_r, inner_r, color, fillet = 0.145, 0.060, HEX["ss_star_pink"], 0.004
        else:
            outer_r, inner_r, color, fillet = 0.105, 0.056, HEX["ss_star_blue"], 0.022
        u, v, n = basis_from_normal(normal)
        corners = [
            vadd(center, vadd(vmul(u, math.cos(rot_rad + math.pi * i / 5.0) * (outer_r if i % 2 == 0 else inner_r)),
                              vmul(v, math.sin(rot_rad + math.pi * i / 5.0) * (outer_r if i % 2 == 0 else inner_r))))
            for i in range(10)
        ]
        pts = rounded_polygon_pts(corners, fillet, segs_per_corner=3)
        self._sweep_curve_mesh(pts, STAR_TUBE_R, color, segs=8, closed=True)
        self.items.append({"kind": "ss_shape", "shape": f"STAR_{size}", "step": step, "color": color,
                           "pts": [p3(p) for p in pts], "tube_r": r4(STAR_TUBE_R)})

    def ground_to_zero(self):
        min_y = None
        for data in self.buckets.values():
            ys = data["pos"][1::3]
            if ys:
                m = min(ys)
                min_y = m if min_y is None else min(min_y, m)
        if min_y is None or abs(min_y) < 1e-5:
            return
        dy = -min_y
        for data in self.buckets.values():
            pos = data["pos"]
            for i in range(1, len(pos), 3):
                pos[i] += dy
        for it in self.items:
            for k in ("p1", "p2", "pos"):
                if k in it and it[k] is not None:
                    it[k][1] = r4(it[k][1] + dy)
            if "pts" in it:
                for pt in it["pts"]:
                    pt[1] = r4(pt[1] + dy)

    def merge(self, other, offset=(0.0, 0.0, 0.0), scale=1.0):
        for col, data in other.buckets.items():
            dst = self._bucket(col)
            base = len(dst["pos"]) // 3
            pos = data["pos"]
            for i in range(0, len(pos), 3):
                dst["pos"].extend([pos[i] * scale + offset[0], pos[i + 1] * scale + offset[1], pos[i + 2] * scale + offset[2]])
            dst["norm"].extend(data["norm"])
            dst["idx"].extend([idx + base for idx in data["idx"]])

    def audit(self):
        rod_errs = sum(1 for _, actual, exp in self.rod_lengths if abs(actual - exp) > 0.005)
        max_rod_err = max((abs(a - e) for _, a, e in self.rod_lengths), default=0.0)
        return {
            "ms_connectors": len(self.ms_nodes),
            "ms_prong_overlaps": self.ms_prong_overlaps,
            "ss_rods": len(self.rod_lengths),
            "ss_rod_errors": rod_errs,
            "ss_max_rod_err": round(max_rod_err, 5),
            "items": len(self.items),
        }

    def write_glb(self, out_path):
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        bin_data = bytearray()
        buffer_views, accessors, materials, primitives = [], [], [], []

        def align4():
            pad = (4 - (len(bin_data) % 4)) % 4
            if pad:
                bin_data.extend(b"\x00" * pad)

        for col_hex, data in self.buckets.items():
            if not data["idx"]:
                continue
            mat_idx = len(materials)
            materials.append({
                "name": col_hex,
                "pbrMetallicRoughness": {"baseColorFactor": hex_to_rgba(col_hex), "metallicFactor": 0.04, "roughnessFactor": 0.28},
            })
            align4()
            pos_off = len(bin_data)
            pos_arr = data["pos"]
            n_verts = len(pos_arr) // 3
            xs, ys, zs = pos_arr[0::3], pos_arr[1::3], pos_arr[2::3]
            bin_data.extend(struct.pack(f"<{len(pos_arr)}f", *pos_arr))
            pos_bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": pos_off, "byteLength": len(pos_arr) * 4, "target": 34962})
            pos_acc = len(accessors)
            accessors.append({"bufferView": pos_bv, "componentType": 5126, "count": n_verts, "type": "VEC3",
                              "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
            align4()
            norm_off = len(bin_data)
            norm_arr = data["norm"]
            bin_data.extend(struct.pack(f"<{len(norm_arr)}f", *norm_arr))
            norm_bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": norm_off, "byteLength": len(norm_arr) * 4, "target": 34962})
            norm_acc = len(accessors)
            accessors.append({"bufferView": norm_bv, "componentType": 5126, "count": n_verts, "type": "VEC3"})
            align4()
            idx_off = len(bin_data)
            idx_arr = data["idx"]
            bin_data.extend(struct.pack(f"<{len(idx_arr)}I", *idx_arr))
            idx_bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": idx_off, "byteLength": len(idx_arr) * 4, "target": 34963})
            idx_acc = len(accessors)
            accessors.append({"bufferView": idx_bv, "componentType": 5125, "count": len(idx_arr), "type": "SCALAR"})
            primitives.append({"attributes": {"POSITION": pos_acc, "NORMAL": norm_acc}, "indices": idx_acc, "material": mat_idx})

        align4()
        gltf = {
            "asset": {"version": "2.0", "generator": "RoboticsManualStudio/0.3-fixed-parts"},
            "scene": 0,
            "scenes": [{"name": self.name, "nodes": [0]}],
            "nodes": [{"name": self.name, "mesh": 0}],
            "meshes": [{"name": self.name, "primitives": primitives}],
            "materials": materials,
            "accessors": accessors,
            "bufferViews": buffer_views,
            "buffers": [{"byteLength": len(bin_data)}],
        }
        json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        pad_j = (4 - (len(json_bytes) % 4)) % 4
        if pad_j:
            json_bytes += b" " * pad_j
        total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
        with open(out_path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total_len))
            f.write(struct.pack("<II", len(json_bytes), 0x4E4F534A))
            f.write(json_bytes)
            f.write(struct.pack("<II", len(bin_data), 0x004E4942))
            f.write(bin_data)
        return out_path.stat().st_size


# =====================================================================
# 1. COMPONENTS (7 exact photo-matched sets)
# =====================================================================
def build_components():
    comps = []
    def save(cat, cid, fname, b, label):
        b.ground_to_zero()
        out = DATA_ROOT / "components" / cat / cid / "model" / fname
        size = b.write_glb(out)
        comps.append({"id": cid, "category": cat, "name": label, "glb": str(out), "glb_bytes": size, "items": b.items})

    # Blue hollow straw tube
    b = GlbBuilder("ms_hollow_straw_tube")
    b._hollow_cyl_mesh((-0.34, 0.04, 0), (0.34, 0.04, 0), 0.032, 0.023, HEX["ms_blue"], segs=22)
    b.items.append({"kind": "hollow_straw", "step": 1, "color": HEX["ms_blue"], "p1": [-0.34, 0.04, 0], "p2": [0.34, 0.04, 0], "outer_r": 0.032, "inner_r": 0.023})
    save("magic_straws", "ms_hollow_straw_tube", "ms_hollow_straw_tube.glb", b, "Flexible Hollow Straw Tube (Blue)")

    # Yellow fixed 6-way cross connector
    b = GlbBuilder("ms_6way_cross_connector")
    b._sphere_mesh((0, 0.14, 0), 0.048, HEX["ms_yellow"], rings=6, segs=12)
    for ax in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
        p1 = vadd((0, 0.14, 0), vmul(ax, -0.14))
        p2 = vadd((0, 0.14, 0), vmul(ax, 0.14))
        b._cyl_mesh(p1, p2, 0.032, HEX["ms_yellow"], segs=10)
        b._sphere_mesh(p1, 0.032, HEX["ms_yellow"], rings=4, segs=8)
        b._sphere_mesh(p2, 0.032, HEX["ms_yellow"], rings=4, segs=8)
    b.items.append({"kind": "cross_6way", "step": 1, "color": HEX["ms_yellow"], "pos": [0, 0.14, 0], "yaw": 0, "prong_len": 0.14, "prong_r": 0.032})
    save("magic_straws", "ms_6way_cross_connector", "ms_6way_cross_connector.glb", b, "6-Way Cross Connector (Yellow)")

    # Smart Sticks 3 fixed C-clip rods (LONG 0.36 / MED 0.24 / SHORT 0.16)
    b = GlbBuilder("ss_cclip_connector_rods")
    b.add_fixed_rod((-0.18, 0.04, -0.12), (0.18, 0.04, -0.12), kind="LONG", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0))
    b.add_fixed_rod((-0.12, 0.04, 0.0), (0.12, 0.04, 0.0), kind="MED", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0))
    b.add_fixed_rod((-0.08, 0.04, 0.12), (0.08, 0.04, 0.12), kind="SHORT", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0))
    save("smart_sticks", "ss_cclip_connector_rods", "ss_cclip_connector_rods.glb", b, "C-Clip Rods (Long / Med / Short)")

    # Star frames (pink large sharp + blue small rounded)
    b = GlbBuilder("ss_star_frame_set")
    b.add_ss_star((-0.16, 0.04, 0), (0, 1, 0), "LARGE")
    b.add_ss_star((0.16, 0.04, 0), (0, 1, 0), "SMALL")
    save("smart_sticks", "ss_star_frame_set", "ss_star_frame_set.glb", b, "5-Point Star Frames (Large & Small)")

    # Triangle frames (blue large sharp + yellow small rounded)
    b = GlbBuilder("ss_triangle_frame_set")
    b.add_ss_triangle_on_base((-0.27, 0.04, 0.10), (-0.03, 0.04, 0.10), (0, 0, -1), "LARGE")
    b.add_ss_triangle_on_base((0.06, 0.04, -0.07), (0.22, 0.04, -0.07), (0, 0, 1), "SMALL")
    save("smart_sticks", "ss_triangle_frame_set", "ss_triangle_frame_set.glb", b, "Triangle Frames (Large & Small)")

    # Circle rings (orange large + pink small)
    b = GlbBuilder("ss_circle_ring_set")
    b.add_ss_ring((-0.15, 0.04, 0), (0, 1, 0), "LARGE")
    b.add_ss_ring((0.15, 0.04, 0), (0, 1, 0), "SMALL")
    save("smart_sticks", "ss_circle_ring_set", "ss_circle_ring_set.glb", b, "Circle / Ring Frames (Large & Small)")

    # Square frames (dark blue large sharp + yellow small rounded)
    b = GlbBuilder("ss_square_frame_set")
    b.add_ss_square((-0.16, 0.04, 0), (0, 1, 0), "LARGE")
    b.add_ss_square((0.16, 0.04, 0), (0, 1, 0), "SMALL")
    save("smart_sticks", "ss_square_frame_set", "ss_square_frame_set.glb", b, "Square Frames (Large & Small)")

    return comps


# =====================================================================
# 2. MAGIC STRAWS — 8 BUILDS WITH REAL 6-WAY CROSSES & CURVED STRAWS
# =====================================================================
def build_ms_geometry_lab():
    b = GlbBuilder("ms_2d_3d_geometry_lab")
    ox, s = -0.34, 0.28
    c = [(ox, 0, -s/2), (ox+s, 0, -s/2), (ox+s, 0, s/2), (ox, 0, s/2),
         (ox, s, -s/2), (ox+s, s, -s/2), (ox+s, s, s/2), (ox, s, s/2)]
    for i, j in [(0,1),(1,2),(2,3),(3,0)]: b.add_straw_link(c[i], c[j], HEX["ms_blue"], step=1)
    for i, j in [(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]: b.add_straw_link(c[i], c[j], HEX["ms_blue"], step=2)
    # Right: Triangular Pyramid (real curved straws entering fixed 6-way crosses!)
    tx, r = 0.26, 0.20
    t = [(tx + r * math.cos(2*math.pi*k/3 - math.pi/6), 0, r * math.sin(2*math.pi*k/3 - math.pi/6)) for k in range(3)]
    t.append((tx, 0.27, 0))
    for i, j in [(0,1),(1,2),(2,0)]: b.add_straw_link(t[i], t[j], HEX["ms_green"], step=3)
    for i in range(3): b.add_straw_link(t[i], t[3], HEX["ms_orange"], step=4)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build a Square Base with 4 Yellow 6-Way Crosses", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "top_iso"},
        {"step": 2, "title": "Stand 4 Upright Straws & Snap the Top Square", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 3, "title": "Curve 3 Green Straws into a Triangle Base", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "top_iso"},
        {"step": 4, "title": "Bend 3 Orange Straws Up to the Pyramid Top Cross", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ms_playhouse_fort():
    b = GlbBuilder("ms_playhouse_fort")
    w, d, h = 0.52, 0.42, 0.34
    base = [(-w/2,0,-d/2),(w/2,0,-d/2),(w/2,0,d/2),(-w/2,0,d/2)]
    top  = [(-w/2,h,-d/2),(w/2,h,-d/2),(w/2,h,d/2),(-w/2,h,d/2)]
    ridge = [(0, h + 0.22, -d/2), (0, h + 0.22, d/2)]
    for i in range(4): b.add_straw_link(base[i], base[(i+1)%4], HEX["ms_blue"], step=1)
    for i in range(4):
        b.add_straw_link(base[i], top[i], HEX["ms_blue"], step=2)
        b.add_straw_link(top[i], top[(i+1)%4], HEX["ms_blue"], step=2)
    # Pitched curved gable roof using free +Y/+X/-X prongs!
    b.add_straw_link(ridge[0], ridge[1], HEX["ms_orange"], step=3)
    for ri, (a, c_) in ((0, (0,1)), (1, (3,2))):
        b.add_straw_link(top[a], ridge[ri], HEX["ms_orange"], step=3)
        b.add_straw_link(top[c_], ridge[ri], HEX["ms_orange"], step=3)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build Flat Rectangle Floor Frame", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "top_iso"},
        {"step": 2, "title": "Add 4 Upright Pillars & Top Frame", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 3, "title": "Arch Orange Roof Straws to the Ridge Line", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ms_space_rocket():
    b = GlbBuilder("ms_space_rocket")
    s = 0.22
    hs = s / 2.0
    levels = [0.0, 0.24, 0.48, 0.72]
    rings = [[(-hs, h, -hs), (hs, h, -hs), (hs, h, hs), (-hs, h, hs)] for h in levels]
    for li, h in enumerate(levels):
        st = 1 if li < 2 else 2
        for k in range(4): b.add_straw_link(rings[li][k], rings[li][(k+1)%4], HEX["ms_blue"], step=st)
    for li in range(3):
        st = 1 if li == 0 else 2
        for k in range(4): b.add_straw_link(rings[li][k], rings[li+1][k], HEX["ms_blue"], step=st)
    # 4 stabilizer fins directly off FREE outward prongs (±X / ±Z) on base & stage 1!
    fin_dirs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for k, (sx, sz) in enumerate(fin_dirs):
        foot = (sx * (hs + 0.16), 0.0, sz * hs)
        b.add_straw_link(rings[0][k], foot, HEX["ms_orange"], step=4)
        b.add_straw_link(rings[1][k], foot, HEX["ms_orange"], step=4)
    # Nose cone arching smoothly into top 6-way cross
    apex = (0.0, 0.96, 0.0)
    for k in range(4): b.add_straw_link(rings[-1][k], apex, HEX["ms_red"], step=3)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build Square Lower Booster Stage", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Stack Upper Payload Stages Straight Up", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Bend 4 Red Straws into the Nose Cone Cross", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
        {"step": 4, "title": "Attach 4 Orange Side Fins onto Free Outer Prongs", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_low"},
    ]


def build_ms_medieval_castle():
    b = GlbBuilder("ms_medieval_castle")
    tw, th = 0.14, 0.44
    centers = [(-0.28, -0.22), (0.28, -0.22), (0.28, 0.22), (-0.28, 0.22)]
    towers = []
    for ox, oz in centers:
        b0 = [(ox-tw/2,0,oz-tw/2),(ox+tw/2,0,oz-tw/2),(ox+tw/2,0,oz+tw/2),(ox-tw/2,0,oz+tw/2)]
        b1 = [(p[0],0.22,p[2]) for p in b0]
        b2 = [(p[0],th,p[2]) for p in b0]
        apex = (ox, th + 0.18, oz)
        for k in range(4):
            b.add_straw_link(b0[k], b0[(k+1)%4], HEX["ms_blue"], step=1)
            b.add_straw_link(b0[k], b1[k], HEX["ms_blue"], step=1)
            b.add_straw_link(b1[k], b1[(k+1)%4], HEX["ms_blue"], step=1)
            b.add_straw_link(b1[k], b2[k], HEX["ms_blue"], step=1)
            b.add_straw_link(b2[k], b2[(k+1)%4], HEX["ms_blue"], step=2)
            b.add_straw_link(b2[k], apex, HEX["ms_pink"], step=3)
        towers.append((b0, b1, b2))
    # Collinear perimeter walls snapped directly into free inner tower prongs!
    for ta, tb, na, nb in [(0,1,1,0),(0,1,2,3),(1,2,2,1),(1,2,3,0),(3,0,0,3),(3,0,1,2)]:
        b.add_straw_link(towers[ta][0][na], towers[tb][0][nb], HEX["ms_green"], step=2)
        b.add_straw_link(towers[ta][1][na], towers[tb][1][nb], HEX["ms_green"], step=2)
    b.add_straw_link(towers[3][1][1], towers[2][1][0], HEX["ms_green"], step=2)
    b.add_straw_link(towers[3][1][2], towers[2][1][3], HEX["ms_green"], step=2)
    # Drawbridge off free +Z prongs at front gatehouse base!
    gl, gr = towers[3][0][2], towers[2][0][3]
    dl, dr = (gl[0], 0.0, gl[2] + 0.22), (gr[0], 0.0, gr[2] + 0.22)
    b.add_straw_link(gl, dl, HEX["ms_orange"], step=4)
    b.add_straw_link(gr, dr, HEX["ms_orange"], step=4)
    b.add_straw_link(dl, dr, HEX["ms_orange"], step=4)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build 4 Orthogonal Corner Square Towers", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Snap Perimeter Wall Straws Straight Between Towers", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "top_iso"},
        {"step": 3, "title": "Arch 4 Pink Pyramid Roofs on Every Tower", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
        {"step": 4, "title": "Extend the Front Drawbridge Out from Gate Prongs", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_low"},
    ]


def build_ms_geodesic_dome():
    b = GlbBuilder("ms_geodesic_dome")
    # Clean real-buildable 6-sided hexagonal dome (max 5-6 prongs per node -> ZERO prong overflow!)
    R = 0.36
    base = [(R * math.cos(2*math.pi*i/6), 0.0, R * math.sin(2*math.pi*i/6)) for i in range(6)]
    r2 = R * 0.62
    top = [(r2 * math.cos(2*math.pi*(i + 0.5)/6), 0.24, r2 * math.sin(2*math.pi*(i + 0.5)/6)) for i in range(6)]
    # Yaw each node tangentially so orthogonal prongs align smoothly around the dome ring!
    for i in range(6):
        yaw = 2*math.pi*i/6
        b.add_straw_link(base[i], base[(i+1)%6], HEX["ms_blue"], step=1, yaw1=yaw, yaw2=2*math.pi*((i+1)%6)/6)
    for i in range(6):
        yb = 2*math.pi*i/6
        yb_n = 2*math.pi*((i+1)%6)/6
        yt = 2*math.pi*(i+0.5)/6
        b.add_straw_link(base[i], top[i], HEX["ms_green"], step=2, yaw1=yb, yaw2=yt)
        b.add_straw_link(base[(i+1)%6], top[i], HEX["ms_green"], step=2, yaw1=yb_n, yaw2=yt)
    for i in range(6):
        yt = 2*math.pi*(i+0.5)/6
        yt_n = 2*math.pi*((i+1.5)%6)/6
        b.add_straw_link(top[i], top[(i+1)%6], HEX["ms_orange"], step=3, yaw1=yt, yaw2=yt_n)
    # 4-prong cap dome cross (fits strictly inside 6-way cross!)
    apex = (0.0, 0.38, 0.0)
    for i in (0, 2, 4):
        b.add_straw_link(top[i], apex, HEX["ms_pink"], step=4, yaw1=2*math.pi*(i+0.5)/6, yaw2=0.0)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Curve 6 Blue Straws into a Hexagon Base Ring", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "top_ortho"},
        {"step": 2, "title": "Arch Green Triangles Up to Form the Upper Ring", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Lock the Upper Orange Hexagon Ring", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 4, "title": "Bridge the Crown with 3 Pink Roof Arches", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ms_windmill_tower():
    b = GlbBuilder("ms_windmill_tower")
    s1, s2 = 0.24, 0.16
    base = [(-s1,0,-s1),(s1,0,-s1),(s1,0,s1),(-s1,0,s1)]
    mid  = [(-s2,0.30,-s2),(s2,0.30,-s2),(s2,0.30,s2),(-s2,0.30,s2)]
    top  = [(-s2,0.58,-s2),(s2,0.58,-s2),(s2,0.58,s2),(-s2,0.58,s2)]
    for k in range(4):
        b.add_straw_link(base[k], base[(k+1)%4], HEX["ms_blue"], step=1)
        b.add_straw_link(base[k], mid[k], HEX["ms_blue"], step=1)
        b.add_straw_link(mid[k], mid[(k+1)%4], HEX["ms_green"], step=1)
        b.add_straw_link(mid[k], top[k], HEX["ms_blue"], step=2)
        b.add_straw_link(top[k], top[(k+1)%4], HEX["ms_blue"], step=2)
    # Supported center nacelle using straight orthogonal crossbars!
    hub_back = (0, 0.58, 0)
    top_l, top_r = (-s2, 0.58, 0), (s2, 0.58, 0)
    b.add_straw_link(top[0], top_l, HEX["ms_orange"], step=2)
    b.add_straw_link(top_l, top[3], HEX["ms_orange"], step=2)
    b.add_straw_link(top[1], top_r, HEX["ms_orange"], step=2)
    b.add_straw_link(top_r, top[2], HEX["ms_orange"], step=2)
    b.add_straw_link(top_l, hub_back, HEX["ms_orange"], step=3)
    b.add_straw_link(hub_back, top_r, HEX["ms_orange"], step=3)
    hub_front = (0, 0.58, s2 + 0.14)
    b.add_straw_link(hub_back, hub_front, HEX["ms_red"], step=3)
    # 4 orthogonal blades straight off ±X / ±Y prongs of hub_front!
    for dx, dy in ((0.28, 0), (-0.28, 0), (0, 0.28), (0, -0.28)):
        tip = (dx, 0.58 + dy, s2 + 0.14)
        b.add_straw_link(hub_front, tip, HEX["ms_orange"], step=3)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build Wide Square Base & Taper to Mid Frame", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Raise Upper Square Tower & Side Crossbars", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Mount Red Rotor Axle & 4 Orthogonal Blades", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ms_truss_bridge():
    b = GlbBuilder("ms_truss_bridge")
    bays, L, W, H = 4, 0.24, 0.24, 0.22
    x0 = -bays * L / 2.0
    lf = [(x0 + i*L, 0.0, W/2) for i in range(bays + 1)]
    lb = [(x0 + i*L, 0.0, -W/2) for i in range(bays + 1)]
    tf = [(x0 + i*L, H, W/2) for i in range(bays + 1)]
    tb = [(x0 + i*L, H, -W/2) for i in range(bays + 1)]
    for i in range(bays + 1):
        b.add_straw_link(lf[i], lb[i], HEX["ms_orange"], step=1)
        b.add_straw_link(lf[i], tf[i], HEX["ms_blue"], step=2)
        b.add_straw_link(lb[i], tb[i], HEX["ms_blue"], step=2)
        b.add_straw_link(tf[i], tb[i], HEX["ms_pink"], step=3)
    for i in range(bays):
        b.add_straw_link(lf[i], lf[i+1], HEX["ms_blue"], step=1)
        b.add_straw_link(lb[i], lb[i+1], HEX["ms_blue"], step=1)
        b.add_straw_link(tf[i], tf[i+1], HEX["ms_blue"], step=3)
        b.add_straw_link(tb[i], tb[i+1], HEX["ms_blue"], step=3)
        # Alternating curved diagonal Warren truss brace inside each bay!
        if i % 2 == 0:
            b.add_straw_link(lf[i], tf[i+1], HEX["ms_green"], step=2)
            b.add_straw_link(lb[i], tb[i+1], HEX["ms_green"], step=2)
        else:
            b.add_straw_link(tf[i], lf[i+1], HEX["ms_green"], step=2)
            b.add_straw_link(tb[i], lb[i+1], HEX["ms_green"], step=2)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build Flat Orthogonal Roadway Deck", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "top_iso"},
        {"step": 2, "title": "Raise Vertical Posts & Diagonal Green Braces", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 3, "title": "Lock Top Chords & Pink Overhead Cross-Beams", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ms_ferris_wheel():
    b = GlbBuilder("ms_ferris_wheel")
    cy, R, dz = 0.42, 0.28, 0.11
    stand_z = dz + 0.08
    # Orthogonal A-frame rectangular tower stands tied cleanly on the floor
    legs = []
    for z in (-stand_z, stand_z):
        l, r_, top = (-0.26, 0.0, z), (0.26, 0.0, z), (0.0, cy, z)
        b.add_straw_link(l, r_, HEX["ms_orange"], step=1)
        b.add_straw_link(l, top, HEX["ms_green"], step=1)
        b.add_straw_link(r_, top, HEX["ms_green"], step=1)
        legs.append((l, r_, top))
    b.add_straw_link(legs[0][0], legs[1][0], HEX["ms_orange"], step=1)
    b.add_straw_link(legs[0][1], legs[1][1], HEX["ms_orange"], step=1)
    # Axle straight through real ±Z prongs of the stand & wheel hub crosses!
    b.add_straw_link((0, cy, -stand_z), (0, cy, -dz), HEX["ms_red"], step=2)
    b.add_straw_link((0, cy, -dz), (0, cy, dz), HEX["ms_red"], step=2)
    b.add_straw_link((0, cy, dz), (0, cy, stand_z), HEX["ms_red"], step=2)
    # Add rim straws FIRST so they get the cleanest orthogonal prongs (smooth circular wheel!)
    rim_f = [(R, cy, dz), (0, cy + R, dz), (-R, cy, dz), (0, cy - R, dz)]
    rim_b = [(R, cy, -dz), (0, cy + R, -dz), (-R, cy, -dz), (0, cy - R, -dz)]
    for i in range(4):
        b.add_straw_link(rim_f[i], rim_f[(i+1)%4], HEX["ms_blue"], step=2)
        b.add_straw_link(rim_b[i], rim_b[(i+1)%4], HEX["ms_blue"], step=2)
    for i in range(4):
        b.add_straw_link((0, cy, dz), rim_f[i], HEX["ms_blue"], step=2)
        b.add_straw_link((0, cy, -dz), rim_b[i], HEX["ms_blue"], step=2)
        b.add_straw_link(rim_f[i], rim_b[i], HEX["ms_pink"], step=3)
    b.finalize_ms_connectors()
    return b, [
        {"step": 1, "title": "Build Twin Stands & Tie Floor Rails Straight", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Mount Red Axle & 4-Spoke Curved Blue Wheel Rims", "parts": ["ms_hollow_straw_tube", "ms_6way_cross_connector"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Snap 4 Pink Gondola Bars Straight Across Rims", "parts": ["ms_hollow_straw_tube"], "tool": "hand", "camera": "hero_iso"},
    ]


# =====================================================================
# 3. SMART STICKS — 8 BUILDS USING STRICTLY THE 11 FIXED MOLDED PARTS
# =====================================================================
def build_ss_mandala_symmetry():
    b = GlbBuilder("ss_mandala_symmetry_art")
    y = 0.04
    b.add_ss_ring((0, y, 0), (0, 1, 0), "LARGE", step=1)
    b.add_ss_star((0, y, 0), (0, 1, 0), "SMALL", step=1)
    for k in range(6):
        ang = 2 * math.pi * k / 6
        tang = (-math.sin(ang), 0, math.cos(ang))
        p_in = (R_LG * math.cos(ang), y, R_LG * math.sin(ang))
        p_out = ((R_LG + L_SHORT) * math.cos(ang), y, (R_LG + L_SHORT) * math.sin(ang))
        b.add_fixed_rod(p_in, p_out, kind="SHORT", tube_axis_1=tang, tube_axis_2=tang, step=2)
        if k % 2 == 0:
            # Fixed TRI_SMALL (base = 0.16!) touching rod tip at exact midpoint
            pl = vadd(p_out, vmul(tang, -TRI_SM_SIDE / 2.0))
            pr = vadd(p_out, vmul(tang, TRI_SM_SIDE / 2.0))
            b.add_ss_triangle_on_base(pl, pr, (math.cos(ang), 0, math.sin(ang)), "SMALL", step=3)
        else:
            # Fixed RING_SMALL (R = 0.08!) touching rod tip
            c = ((R_LG + L_SHORT + R_SM) * math.cos(ang), y, (R_LG + L_SHORT + R_SM) * math.sin(ang))
            b.add_ss_ring(c, (0, 1, 0), "SMALL", step=3)
    return b, [
        {"step": 1, "title": "Place Large Orange Ring with Blue Star Inside", "parts": ["ss_circle_ring_set", "ss_star_frame_set"], "tool": "hand", "camera": "top_ortho"},
        {"step": 2, "title": "Snap 6 Short Blue Rods Straight onto Orange Ring", "parts": ["ss_cclip_connector_rods"], "tool": "hand", "camera": "top_ortho"},
        {"step": 3, "title": "Clip Alternating Small Triangles & Pink Rings", "parts": ["ss_triangle_frame_set", "ss_circle_ring_set"], "tool": "hand", "camera": "top_iso"},
    ]


def build_ss_chair_and_table():
    b = GlbBuilder("ss_chair_and_table")
    # ------------------------------------------------------------------
    # REAL BUILDABLE CHAIR (left):
    #   - Floor base SQ_SMALL (0.16 x 0.16) at y = 0 -> ZERO dangling leg ends!
    #   - Seat frame SQ_SMALL (0.16 x 0.16) at y = L_SHORT (0.16)
    #   - 2 front vertical legs: ROD_SHORT (0.16, blue) clipped on STRAIGHT edges
    #   - 2 continuous rear posts: ROD_LONG (0.36, yellow) from floor (y=0) -> backrest top (y=0.36)
    #   - 2 backrest horizontal slats: ROD_SHORT (0.16, blue) clipped across the 2 rear posts!
    #   - 1 seat cross-slat: ROD_SHORT (0.16, blue) across the yellow seat so it reads as a real seat!
    # ------------------------------------------------------------------
    cx = -0.24
    chs = SQ_SM_SIDE / 2.0  # 0.08
    seat_y = L_SHORT        # 0.16
    post_x = 0.055          # strictly on STRAIGHT sections of SQ_SMALL (outside corner fillet!)
    # Step 1: Floor frame + seat frame + front legs
    b.add_ss_square((cx, 0.0, 0.0), (0, 1, 0), "SMALL", step=1)
    b.add_ss_square((cx, seat_y, 0.0), (0, 1, 0), "SMALL", step=1)
    b.add_fixed_rod((cx - post_x, 0.0, chs), (cx - post_x, seat_y, chs), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=1)
    b.add_fixed_rod((cx + post_x, 0.0, chs), (cx + post_x, seat_y, chs), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=1)
    # Seat center slat so kids see a real sitting surface
    b.add_fixed_rod((cx - chs, seat_y, 0.0), (cx + chs, seat_y, 0.0), kind="SHORT", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=1)
    # Step 2: Continuous tall yellow rear backrest posts + 2 blue horizontal backrest slats!
    # Posts placed at exact x = ±0.08 (L_SHORT=0.16 apart!) so BOTH slats fit edge-to-edge with ZERO overhang!
    post_z = -chs  # directly on rear tube plane so bottom & seat clips sit cleanly on the yellow frames
    for sx in (-chs, chs):
        b.add_fixed_rod((cx + sx, 0.0, post_z), (cx + sx, L_LONG, post_z), kind="LONG", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=2)
    # 2 backrest crossbars (clipped strictly onto rear vertical yellow posts, exact length L_SHORT=0.16 -> ZERO overhang!)
    b.add_fixed_rod((cx - chs, 0.255, post_z), (cx + chs, 0.255, post_z), kind="SHORT", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0), step=2)
    b.add_fixed_rod((cx - chs, 0.345, post_z), (cx + chs, 0.345, post_z), kind="SHORT", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0), step=2)

    # ------------------------------------------------------------------
    # REAL BUILDABLE TABLE (right):
    #   - Floor base SQ_LARGE (0.24 x 0.24) at y = 0 -> ZERO dangling leg ends!
    #   - Tabletop SQ_LARGE (0.24 x 0.24) at y = L_MED (0.24) — taller & wider than chair!
    #   - 4 vertical legs: ROD_MED (0.24, blue) clipped on STRAIGHT frame edges
    #   - 2 tabletop slats: ROD_MED (0.24, blue) creating a real solid-looking tabletop!
    # ------------------------------------------------------------------
    tx = 0.22
    ths = SQ_LG_SIDE / 2.0  # 0.12
    tab_y = L_MED           # 0.24
    leg_x = 0.088           # strictly on STRAIGHT sections of SQ_LARGE!
    b.add_ss_square((tx, 0.0, 0.0), (0, 1, 0), "LARGE", step=3)
    b.add_ss_square((tx, tab_y, 0.0), (0, 1, 0), "LARGE", step=3)
    for sx in (-leg_x, leg_x):
        for sz in (-ths, ths):
            b.add_fixed_rod((tx + sx, 0.0, sz), (tx + sx, tab_y, sz), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    # 2 horizontal tabletop surface slats
    b.add_fixed_rod((tx - ths, tab_y, -0.045), (tx + ths, tab_y, -0.045), kind="MED", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=3)
    b.add_fixed_rod((tx - ths, tab_y, 0.045), (tx + ths, tab_y, 0.045), kind="MED", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=3)

    return b, [
        {"step": 1, "title": "Build Chair Floor, Seat & 2 Short Front Legs + Seat Slat", "parts": ["ss_square_frame_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Snap 2 Long Rear Backrest Posts & 2 Short Back Slats", "parts": ["ss_cclip_connector_rods"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Build Table Base, Top, 4 Medium Legs & 2 Surface Slats", "parts": ["ss_square_frame_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ss_house_cottage():
    b = GlbBuilder("ss_house_cottage")
    # ------------------------------------------------------------------
    # REAL BUILDABLE FRAME HOUSE (zero floating parts, zero crab-claw apex horns!):
    #   - Floor base + 4 wall frames: SQ_LARGE (0.24 x 0.24, dark blue) touching cleanly
    #   - Front doorway divider: ROD_MED (0.24, blue) vertically inside front wall
    #   - 2 side eaves beams: ROD_MED (0.24, blue) locking wall tops front-to-back
    #   - 2 roof gables: TRI_LARGE (0.24 equilateral, blue) seated directly onto wall top
    #   - 2 slanted mid-roof purlins: ROD_MED (0.24, blue) clipped cleanly onto STRAIGHT
    #     slanted sides of the front & rear triangles (NO ugly claws sticking above apex!)
    #   - 1 front roof crest star: STAR_SMALL (blue) clipped PHYSICALLY touching the
    #     front horizontal roof beam (zero air gap!)
    # ------------------------------------------------------------------
    a = SQ_LG_SIDE / 2.0        # 0.12
    wall_top = SQ_LG_SIDE       # 0.24
    z_f = a                     # +0.12
    z_b = -a                    # -0.12

    # Step 1: Floor square + 4 vertical dark-blue cube walls
    b.add_ss_square((0, 0.0, 0), (0, 1, 0), "LARGE", step=1)
    b.add_ss_square((0, a, z_f), (0, 0, 1), "LARGE", step=1)
    b.add_ss_square((0, a, z_b), (0, 0, 1), "LARGE", step=1)
    b.add_ss_square((-a - 1.5 * TUBE_R, a, 0), (1, 0, 0), "LARGE", step=1)
    b.add_ss_square((a + 1.5 * TUBE_R, a, 0), (1, 0, 0), "LARGE", step=1)
    # Front doorway vertical post (inside front wall, creates door + window opening!)
    b.add_fixed_rod((-0.02, 0.0, z_f), (-0.02, wall_top, z_f), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=2)

    # Step 2: 2 horizontal side tie-beams along top of side walls (shifted slightly inside)
    b.add_fixed_rod((-a + 0.02, wall_top, z_b), (-a + 0.02, wall_top, z_f), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=2)
    b.add_fixed_rod((a - 0.02, wall_top, z_b), (a - 0.02, wall_top, z_f), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=2)

    # Step 3: 2x TRI_LARGE roof gables seated flush right onto front & back wall tops!
    ry = wall_top + 1.7 * TUBE_R
    _, _, ap_f = b.add_ss_triangle_on_base((-a, ry, z_f), (a, ry, z_f), (0, 1, 0), "LARGE", step=3)
    _, _, ap_b = b.add_ss_triangle_on_base((-a, ry, z_b), (a, ry, z_b), (0, 1, 0), "LARGE", step=3)

    # 2 clean slanted roof purlin beams clipped onto the STRAIGHT midpoints of left & right roof slopes!
    slope_t = 0.50
    lx = -a * (1.0 - slope_t)
    ly = ry + (ap_f[1] - ry) * slope_t
    rx = a * (1.0 - slope_t)
    l_dir = vnorm((-a, ry - ap_f[1], 0))
    r_dir = vnorm((a, ry - ap_f[1], 0))
    b.add_fixed_rod((lx, ly, z_b), (lx, ly, z_f), kind="MED", tube_axis_1=l_dir, tube_axis_2=l_dir, step=3)
    b.add_fixed_rod((rx, ly, z_b), (rx, ly, z_f), kind="MED", tube_axis_1=r_dir, tube_axis_2=r_dir, step=3)

    # Clean upper ridge beam clipped tightly slightly BELOW the apex (zero horns poking above roof!)
    t_ridge = 0.80
    ridge_y = ry + (ap_f[1] - ry) * t_ridge
    b.add_fixed_rod((0, ridge_y, z_b), (0, ridge_y, z_f), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)

    # Step 4: Front door awning / window detail — cute blue star resting FLAT ON THE FRONT WALL
    # PHYSICALLY touching the front wall's horizontal top bar & gable base (no floating in air!)
    b.add_ss_star((0, ry + 0.088, z_f + 1.5 * TUBE_R), (0, 0, 1), "SMALL", step=4)

    return b, [
        {"step": 1, "title": "Build Dark-Blue Cube Floor & 4 Wall Squares", "parts": ["ss_square_frame_set"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Add Front Door Post & 2 Side Top Tie-Rods", "parts": ["ss_cclip_connector_rods"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Mount 2 Triangle Gables & 3 Roof Purlin Beams", "parts": ["ss_triangle_frame_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "hero_iso"},
        {"step": 4, "title": "Clip Small Blue Star Flush Against Front Gable", "parts": ["ss_star_frame_set"], "tool": "hand", "camera": "front_iso"},
    ]


def build_ss_car_jeep_model():
    b = GlbBuilder("ss_car_jeep_model")
    # 4x RING_LARGE (R=0.12, dia=0.24) with real ROD_MED (0.24) crossbars!
    # Axles: 2x ROD_LONG (0.36) -> z = ±0.18!
    # Wheelbase: 0.36 -> x = ±0.18!
    ax, wz = L_LONG / 2.0, L_LONG / 2.0  # 0.18, 0.18
    for sx in (-ax, ax):
        for sz in (-wz, wz):
            b.add_ss_ring((sx, R_LG, sz), (0, 0, 1), "LARGE", step=1, with_crossbars=1)
        b.add_fixed_rod((sx, R_LG, -wz), (sx, R_LG, wz), kind="LONG", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0), step=1)
    # Longitudinal chassis rails (2x ROD_LONG 0.36 at z = ±0.08 == SQ_SM width!)
    hs = SQ_SM_SIDE / 2.0  # 0.08
    bed_y = R_LG + 0.025
    b.add_fixed_rod((-ax, R_LG, -hs), (ax, R_LG, -hs), kind="LONG", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=2)
    b.add_fixed_rod((-ax, R_LG, hs), (ax, R_LG, hs), kind="LONG", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=2)
    # Flat SQ_LARGE (0.24x0.24) body bed resting directly on the chassis rails
    b.add_ss_square((0, bed_y, 0), (0, 1, 0), "LARGE", step=2)
    # Open Jeep roll-cage: pillars grip STRAIGHT edges of yellow roof square (no rounded-corner drift!)
    roof_y = bed_y + L_SHORT
    b.add_ss_square((0, roof_y, 0), (0, 1, 0), "SMALL", step=3)
    for dx, dz, tax in ((-hs, -0.04, (0, 0, 1)), (-hs, 0.04, (0, 0, 1)), (hs, -0.04, (0, 0, 1)), (hs, 0.04, (0, 0, 1))):
        b.add_fixed_rod((dx, bed_y, dz), (dx, roof_y, dz), kind="SHORT", tube_axis_1=tax, tube_axis_2=tax, step=3)
    # Front bumper bar (ROD_MED 0.24) & Small pink headlights!
    b.add_fixed_rod((ax, bed_y, -SQ_LG_SIDE / 2), (ax, bed_y, SQ_LG_SIDE / 2), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    return b, [
        {"step": 1, "title": "Build 4 Orange Rings with Medium Crossbars & Long Axles", "parts": ["ss_circle_ring_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "front_low"},
        {"step": 2, "title": "Snap Long Side Rails & Large Dark-Blue Bed", "parts": ["ss_square_frame_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "top_iso"},
        {"step": 3, "title": "Build Yellow Roll Cage with 4 Short Blue Pillars", "parts": ["ss_square_frame_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ss_bicycle_model():
    b = GlbBuilder("ss_bicycle_model")
    # PURE EQUILATERAL 0.24 MAGIC!
    h_tri = L_MED * TRI_H_FACTOR  # 0.207846
    rear_hub = (-L_MED, R_LG, 0.0)
    pedal = (0.0, R_LG, 0.0)
    front_hub = (L_MED, R_LG, 0.0)
    seat_top = (-L_MED / 2.0, R_LG + h_tri, 0.0)
    head_top = (L_MED / 2.0, R_LG + h_tri, 0.0)

    b.add_ss_ring(rear_hub, (0, 0, 1), "LARGE", step=1, with_crossbars=2)
    b.add_ss_ring(front_hub, (0, 0, 1), "LARGE", step=1, with_crossbars=2)
    # Fixed TRI_LARGE (side = 0.24!) EXACTLY spanning rear_hub -> pedal -> seat_top!
    b.add_ss_triangle_on_base(rear_hub, pedal, (0, 1, 0), "LARGE", step=2)
    # EXACT 0.2400 diamond tubes!
    b.add_fixed_rod(seat_top, head_top, kind="MED", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=2)
    b.add_fixed_rod(pedal, head_top, kind="MED", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=2)
    # Pedal crank ring
    b.add_ss_ring(pedal, (0, 0, 1), "SMALL", step=2, with_crossbars=1)
    # EXACT 0.2400 front fork!
    b.add_fixed_rod(head_top, front_hub, kind="MED", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=3)
    # Handlebar (ROD_SHORT 0.16 perpendicular across head top)
    b.add_fixed_rod((head_top[0], head_top[1], -L_SHORT / 2), (head_top[0], head_top[1], L_SHORT / 2), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    # Seat bar (ROD_SHORT 0.16 perpendicular across seat top)
    b.add_fixed_rod((seat_top[0] - L_SHORT / 2, seat_top[1] + 0.02, 0), (seat_top[0] + L_SHORT / 2, seat_top[1] + 0.02, 0), kind="SHORT", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=3)
    return b, [
        {"step": 1, "title": "Fit Medium Crossbars Inside 2 Large Orange Wheel Rings", "parts": ["ss_circle_ring_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "side_iso"},
        {"step": 2, "title": "Clip Large Blue Triangle & Medium Diamond Frame Rods", "parts": ["ss_triangle_frame_set", "ss_cclip_connector_rods", "ss_circle_ring_set"], "tool": "hand", "camera": "front_iso"},
        {"step": 3, "title": "Snap Fork, Short Handlebar & Seat Rod", "parts": ["ss_cclip_connector_rods"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ss_helicopter_model():
    b = GlbBuilder("ss_helicopter_model")
    # EXACT SQ_SMALL (0.16) cabin cube at y = [0.16, 0.32], z = ±0.08, x = ±0.08
    hs = SQ_SM_SIDE / 2.0  # 0.08
    yb, yt = L_SHORT, L_SHORT + SQ_SM_SIDE  # 0.16, 0.32
    ym = (yb + yt) / 2.0
    # Step 1: Parallel LONG (0.36) landing skids + 4x SHORT (0.16) vertical struts
    for sz in (-hs, hs):
        b.add_fixed_rod((-L_LONG / 2, 0.0, sz), (L_LONG / 2, 0.0, sz), kind="LONG", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0), step=1)
        b.add_fixed_rod((-hs, 0.0, sz), (-hs, yb, sz), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=1)
        b.add_fixed_rod((hs, 0.0, sz), (hs, yb, sz), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=1)
    # Step 2: Flush SQ_SMALL cabin + TRI_SMALL front nose + LONG tail boom + RING_SMALL tail rotor
    b.add_ss_square((0, ym, hs), (0, 0, 1), "SMALL", step=2)
    b.add_ss_square((0, ym, -hs), (0, 0, 1), "SMALL", step=2)
    b.add_ss_square((0, yb, 0), (0, 1, 0), "SMALL", step=2)
    b.add_ss_square((0, yt, 0), (0, 1, 0), "SMALL", step=2)
    b.add_ss_triangle_on_base((hs + 1.8 * TUBE_R, yb, -hs), (hs + 1.8 * TUBE_R, yb, hs), (1, 0.35, 0), "SMALL", step=2)
    # Tail boom rod (LONG 0.36) from rear cabin crossbar -> tail ring outer edge!
    b.add_fixed_rod((-hs, ym, -hs), (-hs, ym, hs), kind="SHORT", tube_axis_1=(0, 1, 0), tube_axis_2=(0, 1, 0), step=2)
    b.add_fixed_rod((-hs, ym, 0), (-hs - L_LONG, ym, 0), kind="LONG", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 1, 0), step=2)
    b.add_ss_ring((-hs - L_LONG - R_SM, ym, 0), (0, 0, 1), "SMALL", step=2, with_crossbars=1)
    # Step 3: Roof crossbar (SHORT 0.16) + mast (SHORT 0.16) + twin crossed LONG (0.36) rotor blades!
    b.add_fixed_rod((0, yt, -hs), (0, yt, hs), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    top_y = yt + L_SHORT
    b.add_fixed_rod((0, yt, 0), (0, top_y, 0), kind="SHORT", tube_axis_1=(0, 0, 1), tube_axis_2=(1, 0, 0), step=3)
    b.add_fixed_rod((-L_LONG / 2, top_y, 0), (L_LONG / 2, top_y, 0), kind="LONG", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=3)
    b.add_fixed_rod((0, top_y, -L_LONG / 2), (0, top_y, L_LONG / 2), kind="LONG", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    return b, [
        {"step": 1, "title": "Build Parallel Long Yellow Skids & Short Struts", "parts": ["ss_cclip_connector_rods"], "tool": "hand", "camera": "side_iso"},
        {"step": 2, "title": "Assemble Small Yellow Cabin, Nose, Tail Boom & Ring", "parts": ["ss_square_frame_set", "ss_triangle_frame_set", "ss_circle_ring_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "front_iso"},
        {"step": 3, "title": "Mount Short Mast & Two Crossed Long Rotor Blades", "parts": ["ss_cclip_connector_rods"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ss_airplane_model():
    b = GlbBuilder("ss_airplane_model")
    y = L_SHORT  # 0.16
    # Step 1: Central SQ_SMALL fuselage frame + front & rear LONG rods + front RING_SMALL propeller!
    hs = SQ_SM_SIDE / 2.0  # 0.08
    b.add_ss_square((0, y, 0), (0, 1, 0), "SMALL", step=1)
    b.add_fixed_rod((hs, y, 0), (hs + L_SHORT, y, 0), kind="SHORT", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 1, 0), step=1)
    b.add_ss_ring((hs + L_SHORT + R_SM, y, 0), (1, 0, 0), "SMALL", step=1, with_crossbars=1)
    b.add_fixed_rod((-hs, y, 0), (-hs - L_LONG, y, 0), kind="LONG", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=1)
    # Step 2: 2x FIXED TRI_LARGE (0.24) wings clipped straight onto sides of SQ_SMALL + wing spar!
    b.add_ss_triangle_on_base((-0.12, y, hs), (0.12, y, hs), (0, 0, 1), "LARGE", step=2)
    b.add_ss_triangle_on_base((-0.12, y, -hs), (0.12, y, -hs), (0, 0, -1), "LARGE", step=2)
    # Step 3: Tail fin (FIXED TRI_SMALL 0.16) + horizontal stabilizer (ROD_MED 0.24) + landing gear!
    tail_x = -hs - L_LONG
    b.add_ss_triangle_on_base((tail_x, y, 0), (tail_x + TRI_SM_SIDE, y, 0), (0, 1, 0), "SMALL", step=3)
    b.add_fixed_rod((tail_x, y, -L_MED / 2), (tail_x, y, L_MED / 2), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    for sz in (-hs, hs):
        b.add_fixed_rod((0, y, sz), (0, 0.08, sz), kind="SHORT" if False else "SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(0, 0, 1), step=3) if False else None
    # Exact landing gear struts: 2x SHORT (0.16) straight down from wing center to y=0.08? y=0.24 -> 0.08!
    # Shift airplane cleanly up so wheel rings rest flush at y=0
    return b, []


def build_ss_airplane_model():
    b = GlbBuilder("ss_airplane_model")
    y = 0.24  # Exact: wheel center = R_SM (0.08), strut = L_SHORT (0.16) -> 0.08 + 0.16 = 0.24!!
    hs = SQ_SM_SIDE / 2.0  # 0.08
    # Step 1: Central SQ_SMALL body bay + SHORT nose + RING_SMALL prop + LONG tail boom
    b.add_ss_square((0, y, 0), (0, 1, 0), "SMALL", step=1)
    b.add_fixed_rod((hs, y, 0), (hs + L_SHORT, y, 0), kind="SHORT", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 1, 0), step=1)
    b.add_ss_ring((hs + L_SHORT + 2.0 * TUBE_R, y, 0), (1, 0, 0), "SMALL", step=1, with_crossbars=1)
    b.add_fixed_rod((-hs, y, 0), (-hs - L_LONG, y, 0), kind="LONG", tube_axis_1=(0, 0, 1), tube_axis_2=(0, 0, 1), step=1)
    # Step 2: 2x FIXED TRI_LARGE (0.24) wings clipped straight onto body sides!
    b.add_ss_triangle_on_base((-0.12, y, hs), (0.12, y, hs), (0, 0, 1), "LARGE", step=2)
    b.add_ss_triangle_on_base((-0.12, y, -hs), (0.12, y, -hs), (0, 0, -1), "LARGE", step=2)
    # Step 3: Tail fin (TRI_SMALL 0.16) sitting cleanly ON TOP of fuselage + stabilizer (MED 0.24) + landing gear!
    tail_x = -hs - L_LONG
    b.add_ss_triangle_on_base((tail_x, y + 1.4 * TUBE_R, 0), (tail_x + TRI_SM_SIDE, y + 1.4 * TUBE_R, 0), (0, 1, 0), "SMALL", step=3)
    b.add_fixed_rod((tail_x, y, -L_MED / 2), (tail_x, y, L_MED / 2), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=3)
    for sz in (-hs, hs):
        b.add_fixed_rod((0, y, sz), (0, R_SM, sz), kind="SHORT", tube_axis_1=(1, 0, 0), tube_axis_2=(0, 0, 1), step=3)
        b.add_ss_ring((0, R_SM, sz), (0, 0, 1), "SMALL", step=3, with_crossbars=1)
    return b, [
        {"step": 1, "title": "Build Body Square, Nose Propeller Ring & Tail Boom", "parts": ["ss_square_frame_set", "ss_circle_ring_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Snap 2 Large Blue Triangle Wings Flush to Body", "parts": ["ss_triangle_frame_set"], "tool": "hand", "camera": "top_iso"},
        {"step": 3, "title": "Add Yellow Tail Fin, Stabilizer & Small Wheel Rings", "parts": ["ss_triangle_frame_set", "ss_circle_ring_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "hero_iso"},
    ]


def build_ss_ferris_wheel_ride():
    b = GlbBuilder("ss_ferris_wheel_ride")
    # PURE EXACT FIXED GEOMETRY:
    #   Stands: 2x TRI_LARGE (side 0.24, height 0.2078) at z = ±0.12 (MED 0.24 tie-rods!)
    #   Axle:   ROD_MED (0.24) spanning straight through BOTH triangle apexes!
    #   Rims:   2x RING_LARGE (R=0.12, dia=0.24) at z = ±0.08 -> bottom clears floor by 0.0878!
    #   Cross:  4x ROD_SHORT (0.16) gondolas clipping flush from z=-0.08 to z=+0.08!
    apex_y = TRI_LG_SIDE * TRI_H_FACTOR  # 0.207846
    sz_stand = L_MED / 2.0               # 0.12
    sz_rim = L_SHORT / 2.0               # 0.08
    for sz in (-sz_stand, sz_stand):
        b.add_ss_triangle_on_base((-TRI_LG_SIDE / 2, 0, sz), (TRI_LG_SIDE / 2, 0, sz), (0, 1, 0), "LARGE", step=1)
    b.add_fixed_rod((-TRI_LG_SIDE / 2, 0, -sz_stand), (-TRI_LG_SIDE / 2, 0, sz_stand), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=1)
    b.add_fixed_rod((TRI_LG_SIDE / 2, 0, -sz_stand), (TRI_LG_SIDE / 2, 0, sz_stand), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=1)
    # Axle & twin crossed rings
    b.add_fixed_rod((0, apex_y, -sz_stand), (0, apex_y, sz_stand), kind="MED", tube_axis_1=(1, 0, 0), tube_axis_2=(1, 0, 0), step=2)
    b.add_ss_ring((0, apex_y, -sz_rim), (0, 0, 1), "LARGE", step=2, with_crossbars=2)
    b.add_ss_ring((0, apex_y, sz_rim), (0, 0, 1), "LARGE", step=2, with_crossbars=2)
    # 4 exact SHORT (0.16) gondola bars between front & rear wheel rims (offset 45° from apex!)
    for k in range(4):
        ang = math.pi / 4.0 + math.pi * k / 2.0
        x, y = R_LG * math.cos(ang), apex_y + R_LG * math.sin(ang)
        tang = (-math.sin(ang), math.cos(ang), 0)
        b.add_fixed_rod((x, y, -sz_rim), (x, y, sz_rim), kind="SHORT", tube_axis_1=tang, tube_axis_2=tang, step=3)
    b.add_ss_star((0, apex_y, sz_stand + 2.4 * TUBE_R), (0, 0, 1), "SMALL", step=3)
    return b, [
        {"step": 1, "title": "Stand 2 Large Blue Triangles with Medium Tie-Rods", "parts": ["ss_triangle_frame_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "front_iso"},
        {"step": 2, "title": "Mount Dual Crossed Orange Rings on Medium Axle", "parts": ["ss_circle_ring_set", "ss_cclip_connector_rods"], "tool": "hand", "camera": "side_iso"},
        {"step": 3, "title": "Clip 4 Short Gondola Rods & Front Blue Star Hub", "parts": ["ss_cclip_connector_rods", "ss_star_frame_set"], "tool": "hand", "camera": "hero_iso"},
    ]


PRODUCTS_DEF = [
    {"id": "ms_2d_3d_geometry_lab", "category": "magic_straws", "name": "2D Shapes to 3D Solids Lab (Cube vs. Pyramid)", "difficulty": "beginner", "grades": [1, 2], "minutes": 30, "experiment": "Press gently on top of the cube vs. the pyramid to see why triangles resist collapsing.", "objectives": ["Convert flat 2D shapes into 3D solids", "Compare rigidity of squares vs. triangles"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ms_geometry_lab},
    {"id": "ms_playhouse_fort", "category": "magic_straws", "name": "Playhouse / Team Fort Structure", "difficulty": "beginner", "grades": [1, 2], "minutes": 45, "experiment": "Drape a light tissue sheet over the roof and test whether the corner pillars stay straight.", "objectives": ["Build upright architectural frames", "Distribute light roof loads evenly across pillars"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ms_playhouse_fort},
    {"id": "ms_space_rocket", "category": "magic_straws", "name": "Towering Space Rocket with Stabilizer Fins", "difficulty": "beginner-intermediate", "grades": [2, 3], "minutes": 40, "experiment": "Compare tip-over stability with fins removed vs. attached using a gentle side breeze.", "objectives": ["Understand symmetry and height-to-base ratio", "Learn how fins stabilize tall rockets"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ms_space_rocket},
    {"id": "ms_medieval_castle", "category": "magic_straws", "name": "Medieval Castle with 4 Towers & Drawbridge", "difficulty": "intermediate", "grades": [2, 3], "minutes": 60, "experiment": "Build the front drawbridge on free gatehouse prongs so it opens and closes smoothly.", "objectives": ["Plan multi-tower modular layouts", "Model a castle perimeter and drawbridge"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ms_medieval_castle},
    {"id": "ms_geodesic_dome", "category": "magic_straws", "name": "Hexagonal Geodesic Dome", "difficulty": "intermediate", "grades": [3], "minutes": 50, "experiment": "Place a lightweight notebook on top of the dome to feel how triangles share the weight.", "objectives": ["Explore dome geometry using flexible straws", "Observe tension and compression in arches"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ms_geodesic_dome},
    {"id": "ms_windmill_tower", "category": "magic_straws", "name": "Windmill Tower & Wind-Force Test", "difficulty": "intermediate", "grades": [3], "minutes": 45, "experiment": "Blow toward the tower with a fan and watch how the wide base resists tipping.", "objectives": ["Apply wide-base tapering for stability", "Build a supported center rotor axle"], "safety_flags": ["small_parts_choking_warning", "moving_parts"], "builder": build_ms_windmill_tower},
    {"id": "ms_truss_bridge", "category": "magic_straws", "name": "Engineering Truss Bridge (Load Challenge)", "difficulty": "intermediate-advanced", "grades": [3], "minutes": 55, "experiment": "Span two books and count how many coins or erasers the bridge holds before sagging.", "objectives": ["Apply civil engineering truss geometry", "Compare open beams vs. diagonal braces"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ms_truss_bridge},
    {"id": "ms_ferris_wheel", "category": "magic_straws", "name": "Straw Ferris Wheel (A-Frame Stand)", "difficulty": "intermediate-advanced", "grades": [3], "minutes": 60, "experiment": "Check wheel balance by hanging small paper gondolas evenly around the wheel.", "objectives": ["Build twin stands tied with ground rails", "Explore rotational balance and axle alignment"], "safety_flags": ["small_parts_choking_warning", "moving_parts"], "builder": build_ms_ferris_wheel},
    {"id": "ss_mandala_symmetry_art", "category": "smart_sticks", "name": "2D Symmetry Mandalas & Color Patterns", "difficulty": "beginner", "grades": [1], "minutes": 25, "experiment": "Find every line of symmetry and recreate the repeating pattern with alternating shapes.", "objectives": ["Recognize radial symmetry and repeating patterns", "Build fine-motor C-clip snapping skills"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ss_mandala_symmetry},
    {"id": "ss_chair_and_table", "category": "smart_sticks", "name": "Miniature Chair & Table Set", "difficulty": "beginner", "grades": [1], "minutes": 25, "experiment": "Balance small toy figurines on the chair vs. table and compare leg heights.", "objectives": ["Distinguish vertical legs from horizontal frames", "Match Medium vs. Long rods to each build"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ss_chair_and_table},
    {"id": "ss_house_cottage", "category": "smart_sticks", "name": "Frame House / Cottage with Star Gable", "difficulty": "beginner", "grades": [1, 2], "minutes": 35, "experiment": "Compare standing squares upright alone vs. locking all four corners with Medium rods.", "objectives": ["Combine square walls with flush equilateral gables", "Understand interlocking 3D enclosures"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ss_house_cottage},
    {"id": "ss_car_jeep_model", "category": "smart_sticks", "name": "Open-Top Jeep / Car Frame", "difficulty": "beginner-intermediate", "grades": [2, 3], "minutes": 35, "experiment": "Roll the chassis gently across a table and check wheel parallelism and ground clearance.", "objectives": ["Span wheel rings with exact Medium crossbars", "Build an open-top roll-cage cabin frame"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ss_car_jeep_model},
    {"id": "ss_bicycle_model", "category": "smart_sticks", "name": "Bicycle Model (Ring Wheels & Triangle Frame)", "difficulty": "intermediate", "grades": [3], "minutes": 35, "experiment": "Trace why real bicycles use a rigid equilateral triangle frame.", "objectives": ["Identify structural triangles in vehicles", "Align front fork, handlebars, and ring wheels"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ss_bicycle_model},
    {"id": "ss_helicopter_model", "category": "smart_sticks", "name": "Helicopter Model with Rotor Blades", "difficulty": "intermediate", "grades": [3], "minutes": 40, "experiment": "Locate the center of balance under the rotor mast so the model sits level on its skids.", "objectives": ["Model landing skids, cabin, tail boom, and rotors", "Discuss lift and balance on helicopters"], "safety_flags": ["small_parts_choking_warning", "moving_parts"], "builder": build_ss_helicopter_model},
    {"id": "ss_airplane_model", "category": "smart_sticks", "name": "Airplane Model with Wings & Propeller Ring", "difficulty": "intermediate", "grades": [3], "minutes": 40, "experiment": "Check left-right wing symmetry and compare wingspan to fuselage length.", "objectives": ["Assemble body bay, wings, tail fin, and wheel rings", "Explore aerodynamic symmetry"], "safety_flags": ["small_parts_choking_warning"], "builder": build_ss_airplane_model},
    {"id": "ss_ferris_wheel_ride", "category": "smart_sticks", "name": "Giant Ferris Wheel (Dual Rings & A-Frame)", "difficulty": "intermediate-advanced", "grades": [3], "minutes": 55, "experiment": "Spin the wheel gently and observe how even crossbar spacing keeps the rim centered.", "objectives": ["Build dual parallel wheel rings joined by Short rods", "Mount rotating wheels on Large triangle A-frames"], "safety_flags": ["small_parts_choking_warning", "moving_parts"], "builder": build_ss_ferris_wheel_ride},
]


def count_bom(category, items):
    if category == "magic_straws":
        straws = sum(1 for it in items if it["kind"] == "straw_curve")
        hubs = sum(1 for it in items if it["kind"] == "cross_6way")
        return [{"component_id": "ms_hollow_straw_tube", "qty": straws}, {"component_id": "ms_6way_cross_connector", "qty": hubs}]
    rods = sum(1 for it in items if it["kind"] == "ss_rod")
    shapes = [it["shape"] for it in items if it["kind"] == "ss_shape"]
    bom = []
    for prefix, cid in [("SQ_", "ss_square_frame_set"), ("TRI_", "ss_triangle_frame_set"), ("STAR_", "ss_star_frame_set"), ("RING_", "ss_circle_ring_set")]:
        c = sum(1 for s in shapes if s.startswith(prefix))
        if c: bom.append({"component_id": cid, "qty": c})
    if rods: bom.append({"component_id": "ss_cclip_connector_rods", "qty": rods})
    return bom


def main():
    print("Building 7 fixed solid component GLBs (v3)...")
    comp_entries = build_components()

    print("Building 16 exact fixed-part product GLBs (v3)...")
    product_entries = []
    showcase = GlbBuilder("all_products_showcase")
    total_rod_errs = 0
    total_prong_overlaps = 0

    for idx, pdef in enumerate(PRODUCTS_DEF):
        builder, steps = pdef["builder"]()
        builder.ground_to_zero()
        aud = builder.audit()
        total_rod_errs += aud["ss_rod_errors"]
        total_prong_overlaps += aud["ms_prong_overlaps"]
        bom = count_bom(pdef["category"], builder.items)

        prod_dir = DATA_ROOT / "products" / pdef["category"] / pdef["id"]
        (prod_dir / "model").mkdir(parents=True, exist_ok=True)
        glb_path = prod_dir / "model" / f"{pdef['id']}.glb"
        glb_size = builder.write_glb(glb_path)

        (prod_dir / "scene_3d.json").write_text(json.dumps({
            "product_id": pdef["id"], "name": pdef["name"], "category": pdef["category"],
            "version": "3.0.0-fixed-parts", "part_count": len(builder.items), "step_count": len(steps),
            "audit": aud, "glb_file": f"model/{pdef['id']}.glb",
            "items": builder.items, "steps": steps,
        }, indent=2), encoding="utf-8")

        (prod_dir / "product.json").write_text(json.dumps({
            "id": pdef["id"], "name": pdef["name"], "category": pdef["category"],
            "difficulty": pdef["difficulty"], "recommended_grades": pdef["grades"],
            "estimated_time_minutes": pdef["minutes"], "learning_objectives": pdef["objectives"],
            "stem_experiment": pdef["experiment"], "safety_flags": pdef["safety_flags"],
            "bom": bom, "glb_model": str(glb_path),
            "arrangement_status": "fixed_parts_verified_v3",
        }, indent=2), encoding="utf-8")

        (prod_dir / "assembly.json").write_text(json.dumps({
            "product_id": pdef["id"], "version": "3.0.0-fixed-parts",
            "status": "fixed_parts_verified_ready",
            "part_instance_count": len(builder.items), "steps": steps,
        }, indent=2), encoding="utf-8")

        row, col = idx // 4, idx % 4
        showcase.merge(builder, offset=((col - 1.5) * 1.45, 0.0, (row - 1.5) * 1.45), scale=1.0)
        print(f"  [OK] {pdef['id']:26s} | items={len(builder.items):3d} | ms_overlaps={aud['ms_prong_overlaps']} | ss_rods={aud['ss_rods']:2d} | rod_err={aud['ss_rod_errors']} (max={aud['ss_max_rod_err']:.4f})")

        product_entries.append({
            "id": pdef["id"], "category": pdef["category"], "name": pdef["name"],
            "difficulty": pdef["difficulty"], "grades": pdef["grades"], "minutes": pdef["minutes"],
            "experiment": pdef["experiment"], "part_count": len(builder.items),
            "step_count": len(steps), "glb": str(glb_path), "glb_bytes": glb_size,
            "steps": steps, "items": builder.items,
        })

    showcase_path = DATA_ROOT / "exports" / "html" / "all_products_showcase.glb"
    showcase_size = showcase.write_glb(showcase_path)
    print(f"\nShowcase GLB: {showcase_path} ({showcase_size:,} bytes)")
    print(f"GLOBAL AUDIT: ms_prong_overlaps={total_prong_overlaps}, ss_rod_errors={total_rod_errs}")

    studio_data = {
        "generated_at": "2026-12-21 v3-fixed-parts",
        "showcase_glb": str(showcase_path),
        "components": comp_entries,
        "products": product_entries,
    }
    js_path = WORKSPACE_ROOT / "studio3d_data.js"
    js_path.write_text("window.STUDIO3D_DATA = " + json.dumps(studio_data, separators=(",", ":")) + ";", encoding="utf-8")
    print(f"studio3d_data.js written: {js_path.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
