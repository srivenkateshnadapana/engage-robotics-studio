#!/usr/bin/env python3
"""
Robotics Manual Studio — Smart Circuit Kit Parametric 3D GLB Generator
Generates 21 textured binary glTF 2.0 (.glb) files with:
  - Embedded crisp PNG circuit line-diagram top-plate textures (UV-mapped!)
  - Realistic white rounded-stadium housings (2-magnet & 3-magnet)
  - Metallic MAGNETIC CONTACT RINGS with center pins (NOT snap buttons!)
  - Accurate 3D electronic components mounted cleanly on top of each module
  - Outputs smart_circuit_data.js for offline Three.js studio3d.html
  - Outputs combined showcase GLB: D:/RoboticsStudio/exports/html/smart_circuit_showcase.glb
"""

import json
import math
import struct
from pathlib import Path

SC_ROOT = Path(r"D:\RoboticsStudio\components\smart_circuit")
DATA_ROOT = Path(r"D:\RoboticsStudio")
WORKSPACE_ROOT = Path(r"C:\Users\WELCOME\Documents\Venkatesh\PD")


def hex_rgba(h, a=1.0):
    h = h.lstrip("#")
    return [int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a]


def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vadd(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vmul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def vdot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vcross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def vlen(a): return math.sqrt(vdot(a, a))
def vnorm(a):
    l = vlen(a)
    return (0.0, 1.0, 0.0) if l < 1e-8 else (a[0] / l, a[1] / l, a[2] / l)


def basis(axis):
    w = vnorm(axis)
    ref = (0, 1, 0) if abs(w[1]) < 0.9 else (1, 0, 0)
    u = vnorm(vcross(ref, w))
    v = vnorm(vcross(w, u))
    return u, v, w


def stadium_outline(half_len, radius, arc_segs=16):
    pts = []
    # Right semicircle (+X)
    for i in range(arc_segs + 1):
        ang = -math.pi / 2 + math.pi * i / arc_segs
        pts.append((half_len + radius * math.cos(ang), radius * math.sin(ang)))
    # Left semicircle (-X)
    for i in range(arc_segs + 1):
        ang = math.pi / 2 + math.pi * i / arc_segs
        pts.append((-half_len + radius * math.cos(ang), radius * math.sin(ang)))
    return pts


class TexturedGlbBuilder:
    def __init__(self, name="sc_model"):
        self.name = name
        self.prims = []  # {"pos":[], "norm":[], "uv":[], "idx":[], "mat":{...}}
        self.images = [] # bytes of PNG files

    def _new_prim(self, name, rgba, metal=0.05, rough=0.35, png_path=None, alpha_mode=None):
        mat = {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": rgba,
                "metallicFactor": metal,
                "roughnessFactor": rough,
            },
        }
        if alpha_mode:
            mat["alphaMode"] = alpha_mode
        tex_idx = None
        if png_path and Path(png_path).exists():
            img_idx = len(self.images)
            self.images.append(Path(png_path).read_bytes())
            tex_idx = img_idx
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": tex_idx}
        p = {"pos": [], "norm": [], "uv": [], "idx": [], "mat": mat}
        self.prims.append(p)
        return p

    def add_quad(self, p, p0, p1, p2, p3, n0, n1, n2, n3, uv0=(0, 0), uv1=(1, 0), uv2=(1, 1), uv3=(0, 1)):
        base = len(p["pos"]) // 3
        for pt, n, uv in ((p0, n0, uv0), (p1, n1, uv1), (p2, n2, uv2), (p3, n3, uv3)):
            p["pos"].extend(pt); p["norm"].extend(n); p["uv"].extend(uv)
        p["idx"].extend([base, base + 1, base + 2, base, base + 2, base + 3])

    def add_tri(self, p, p0, p1, p2, n, uv0=(0, 0), uv1=(1, 0), uv2=(0.5, 1)):
        base = len(p["pos"]) // 3
        for pt, uv in ((p0, uv0), (p1, uv1), (p2, uv2)):
            p["pos"].extend(pt); p["norm"].extend(n); p["uv"].extend(uv)
        p["idx"].extend([base, base + 1, base + 2])

    def add_box(self, p, cx, cy, cz, wx, wy, wz):
        hx, hy, hz = wx / 2, wy / 2, wz / 2
        faces = [
            ((hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (1, 0, 0)),
            ((-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz), (-1, 0, 0)),
            ((-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz), (0, 1, 0)),
            ((-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz), (0, -1, 0)),
            ((-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz), (0, 0, 1)),
            ((hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz), (0, 0, -1)),
        ]
        for a, b, c, d, n in faces:
            self.add_quad(p, (cx+a[0], cy+a[1], cz+a[2]), (cx+b[0], cy+b[1], cz+b[2]),
                          (cx+c[0], cy+c[1], cz+c[2]), (cx+d[0], cy+d[1], cz+d[2]),
                          n, n, n, n, (0, 1), (1, 1), (1, 0), (0, 0))

    def add_cyl(self, p, p1, p2, r, segs=18, capped=True):
        ax = vsub(p2, p1)
        if vlen(ax) < 1e-5:
            return
        u, v, w = basis(ax)
        r1, r2, ns = [], [], []
        for i in range(segs):
            ang = 2 * math.pi * i / segs
            n = vadd(vmul(u, math.cos(ang)), vmul(v, math.sin(ang)))
            ns.append(n)
            r1.append(vadd(p1, vmul(n, r)))
            r2.append(vadd(p2, vmul(n, r)))
        for i in range(segs):
            j = (i + 1) % segs
            self.add_quad(p, r1[i], r1[j], r2[j], r2[i], ns[i], ns[j], ns[j], ns[i])
        if capped:
            nw = vmul(w, -1)
            for i in range(segs):
                j = (i + 1) % segs
                self.add_tri(p, p1, r1[j], r1[i], nw)
                self.add_tri(p, p2, r2[i], r2[j], w)

    def add_dome(self, p, center, r, h, rings=8, segs=18):
        grid = []
        for rr in range(rings + 1):
            phi = (math.pi / 2) * rr / rings
            sp, cp = math.sin(phi), math.cos(phi)
            row = []
            for s in range(segs):
                th = 2 * math.pi * s / segs
                nx, ny, nz = cp * math.cos(th), sp, cp * math.sin(th)
                row.append(((center[0] + r * nx, center[1] + h * ny, center[2] + r * nz), vnorm((nx, ny, nz))))
            grid.append(row)
        for rr in range(rings):
            for s in range(segs):
                sn = (s + 1) % segs
                self.add_quad(p, grid[rr][s][0], grid[rr][sn][0], grid[rr+1][sn][0], grid[rr+1][s][0],
                              grid[rr][s][1], grid[rr][sn][1], grid[rr+1][sn][1], grid[rr+1][s][1])

    def add_tube_curve(self, p, pts, r, segs=10):
        u, v, _ = basis(vsub(pts[1], pts[0]))
        rings = []
        for i, pt in enumerate(pts):
            if i == 0: t = vnorm(vsub(pts[1], pts[0]))
            elif i == len(pts) - 1: t = vnorm(vsub(pts[-1], pts[-2]))
            else: t = vnorm(vadd(vnorm(vsub(pts[i], pts[i-1])), vnorm(vsub(pts[i+1], pts[i]))))
            proj = vsub(u, vmul(t, vdot(u, t)))
            if vlen(proj) < 1e-4: u, v, _ = basis(t)
            else: u = vnorm(proj); v = vnorm(vcross(t, u))
            rings.append([(vadd(pt, vmul(vadd(vmul(u, math.cos(2*math.pi*k/segs)), vmul(v, math.sin(2*math.pi*k/segs))), r)),
                           vadd(vmul(u, math.cos(2*math.pi*k/segs)), vmul(v, math.sin(2*math.pi*k/segs)))) for k in range(segs)])
        for i in range(len(pts) - 1):
            for k in range(segs):
                kn = (k + 1) % segs
                self.add_quad(p, rings[i][k][0], rings[i][kn][0], rings[i+1][kn][0], rings[i+1][k][0],
                              rings[i][k][1], rings[i][kn][1], rings[i+1][kn][1], rings[i+1][k][1])

    def add_stadium_housing(self, half_len, radius, height, plate_png):
        """White pill housing + UV-mapped crisp circuit line-diagram top plate + magnetic contact rings."""
        white = self._new_prim("housing_white", hex_rgba("#F4F6F8"), metal=0.04, rough=0.32)
        outline = stadium_outline(half_len, radius, arc_segs=18)
        n = len(outline)
        # Side wall (CCW outward-facing winding!)
        for i in range(n):
            x0, z0 = outline[i]
            x1, z1 = outline[(i + 1) % n]
            nx, nz = -(z1 - z0), (x1 - x0)
            nl = math.hypot(nx, nz) or 1.0
            nvec = (nx / nl, 0.0, nz / nl)
            self.add_quad(white, (x0, 0, z0), (x0, height, z0), (x1, height, z1), (x1, 0, z1), nvec, nvec, nvec, nvec)
        # Bottom cap (outward normal -Y)
        for i in range(n):
            x0, z0 = outline[i]; x1, z1 = outline[(i + 1) % n]
            self.add_tri(white, (0, 0, 0), (x1, 0, z1), (x0, 0, z0), (0, -1, 0))
        # UV-mapped top circuit line-diagram decal!
        top_r = radius * 0.94
        top_outline = stadium_outline(half_len, top_r, arc_segs=18)
        tw = 2 * (half_len + radius)
        td = 2 * radius
        y_top = height + 0.0018
        plate = self._new_prim("top_plate", [1, 1, 1, 1], metal=0.05, rough=0.36, png_path=plate_png)
        for i in range(len(top_outline)):
            x0, z0 = top_outline[i]
            x1, z1 = top_outline[(i + 1) % len(top_outline)]
            u0 = (x0 + tw / 2) / tw; v0 = (z0 + td / 2) / td
            u1 = (x1 + tw / 2) / tw; v1 = (z1 + td / 2) / td
            self.add_tri(plate, (0, y_top, 0), (x1, y_top, z1), (x0, y_top, z0), (0, 1, 0), (0.5, 0.5), (u1, v1), (u0, v0))
        # Rim lip around plate (outward normal +Y)
        for i in range(n):
            x0, z0 = outline[i]; x1, z1 = outline[(i + 1) % n]
            tx0, tz0 = top_outline[i]; tx1, tz1 = top_outline[(i + 1) % n]
            self.add_quad(white, (x0, height, z0), (tx0, height, tz0), (tx1, height, tz1), (x1, height, z1),
                          (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0))

    def add_magnet_ring(self, x, z, y_base, r_outer=0.068, h=0.012, top=True, color="#CBD5E1"):
        """Metallic circular MAGNET contact ring with central rivet pin."""
        mag = self._new_prim("magnet_metal", hex_rgba(color), metal=0.88, rough=0.24)
        pin = self._new_prim("magnet_pin", hex_rgba("#94A3B8"), metal=0.92, rough=0.18)
        y1 = y_base + h if top else y_base - h
        self.add_cyl(mag, (x, y_base, z), (x, y1, z), r_outer, segs=22)
        y2 = y1 + (0.022 if top else -0.008)
        self.add_cyl(pin, (x, y1, z), (x, y2, z), r_outer * 0.28, segs=16)

    def write_glb(self, out_path):
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        bin_data = bytearray()
        buffer_views, accessors, materials, gltf_images, textures, primitives = [], [], [], [], [], []

        def align4():
            pad = (4 - (len(bin_data) % 4)) % 4
            if pad:
                bin_data.extend(b"\x00" * pad)

        for img_bytes in self.images:
            align4()
            off = len(bin_data)
            bin_data.extend(img_bytes)
            bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(img_bytes)})
            img_idx = len(gltf_images)
            gltf_images.append({"bufferView": bv, "mimeType": "image/png"})
            textures.append({"source": img_idx})

        for p in self.prims:
            if not p["idx"]:
                continue
            mat_idx = len(materials)
            materials.append(p["mat"])
            # POS
            align4()
            off = len(bin_data)
            pos = p["pos"]
            nv = len(pos) // 3
            xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
            bin_data.extend(struct.pack(f"<{len(pos)}f", *pos))
            bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(pos) * 4, "target": 34962})
            acc_pos = len(accessors)
            accessors.append({"bufferView": bv, "componentType": 5126, "count": nv, "type": "VEC3",
                              "min": [min(xs), min(ys), min(zs)], "max": [max(xs), max(ys), max(zs)]})
            # NORM
            align4()
            off = len(bin_data)
            nrm = p["norm"]
            bin_data.extend(struct.pack(f"<{len(nrm)}f", *nrm))
            bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(nrm) * 4, "target": 34962})
            acc_nrm = len(accessors)
            accessors.append({"bufferView": bv, "componentType": 5126, "count": nv, "type": "VEC3"})
            # UV
            align4()
            off = len(bin_data)
            uvs = p["uv"]
            bin_data.extend(struct.pack(f"<{len(uvs)}f", *uvs))
            bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(uvs) * 4, "target": 34962})
            acc_uv = len(accessors)
            accessors.append({"bufferView": bv, "componentType": 5126, "count": nv, "type": "VEC2"})
            # IDX
            align4()
            off = len(bin_data)
            idx = p["idx"]
            bin_data.extend(struct.pack(f"<{len(idx)}I", *idx))
            bv = len(buffer_views)
            buffer_views.append({"buffer": 0, "byteOffset": off, "byteLength": len(idx) * 4, "target": 34963})
            acc_idx = len(accessors)
            accessors.append({"bufferView": bv, "componentType": 5125, "count": len(idx), "type": "SCALAR"})

            primitives.append({
                "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm, "TEXCOORD_0": acc_uv},
                "indices": acc_idx,
                "material": mat_idx,
            })

        align4()
        gltf = {
            "asset": {"version": "2.0", "generator": "RoboticsManualStudio/SmartCircuit-v1"},
            "scene": 0,
            "scenes": [{"name": self.name, "nodes": [0]}],
            "nodes": [{"name": self.name, "mesh": 0}],
            "meshes": [{"name": self.name, "primitives": primitives}],
            "materials": materials,
            "accessors": accessors,
            "bufferViews": buffer_views,
            "buffers": [{"byteLength": len(bin_data)}],
        }
        if gltf_images:
            gltf["images"] = gltf_images
            gltf["textures"] = textures
        jb = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        pad_j = (4 - (len(jb) % 4)) % 4
        if pad_j:
            jb += b" " * pad_j
        total = 12 + 8 + len(jb) + 8 + len(bin_data)
        with open(out_path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, total))
            f.write(struct.pack("<II", len(jb), 0x4E4F534A))
            f.write(jb)
            f.write(struct.pack("<II", len(bin_data), 0x004E4942))
            f.write(bin_data)
        return out_path.stat().st_size


# =====================================================================
# BUILD ALL 21 SMART CIRCUIT 3D MODELS
# =====================================================================
def build_module(cid, stud_count=2, detail_fn=None):
    plate_png = SC_ROOT / cid / "diagrams" / f"{cid}_plate.png"
    b = TexturedGlbBuilder(cid)
    hl = 0.42 if stud_count == 3 else 0.24
    rad = 0.125
    h = 0.082
    b.add_stadium_housing(hl, rad, h, plate_png)
    xs = [-hl, 0.0, hl] if stud_count == 3 else [-hl, hl]
    for x in xs:
        b.add_magnet_ring(x, 0.0, h + 0.002, r_outer=0.068, h=0.011, top=True)
        b.add_magnet_ring(x, 0.0, 0.0, r_outer=0.068, h=0.008, top=False)
    if detail_fn:
        detail_fn(b, h + 0.002)
    return b


def d_led(color):
    def fn(b, y):
        body = b._new_prim("led_body", hex_rgba(color, 0.90), metal=0.08, rough=0.14)
        b.add_cyl(body, (0, y, 0), (0, y + 0.062, 0), 0.036, 18)
        b.add_dome(body, (0, y + 0.062, 0), 0.036, 0.038, 8, 18)
    return fn


def d_capacitor(b, y):
    cap = b._new_prim("cap_orange", hex_rgba("#EA580C"), metal=0.10, rough=0.28)
    top = b._new_prim("cap_metal", hex_rgba("#E2E8F0"), metal=0.88, rough=0.22)
    b.add_cyl(cap, (0, y, 0), (0, y + 0.135, 0), 0.044, 20)
    b.add_cyl(top, (0, y + 0.135, 0), (0, y + 0.142, 0), 0.038, 20)


def d_resistor(body_hex="#38BDF8", bands=("#EA580C", "#EA580C", "#78350F")):
    def fn(b, y):
        lead = b._new_prim("lead", hex_rgba("#CBD5E1"), metal=0.9, rough=0.25)
        body = b._new_prim("res_body", hex_rgba(body_hex), metal=0.05, rough=0.35)
        b.add_cyl(lead, (-0.085, y + 0.018, 0), (0.085, y + 0.018, 0), 0.006, 10)
        b.add_cyl(body, (-0.038, y + 0.018, 0), (0.038, y + 0.018, 0), 0.017, 14)
        for bx, bh in zip((-0.024, -0.008, 0.008), bands):
            bm = b._new_prim(f"band_{bh}", hex_rgba(bh), metal=0.05, rough=0.38)
            b.add_cyl(bm, (bx, y + 0.018, 0), (bx + 0.007, y + 0.018, 0), 0.018, 14)
        gold = b._new_prim("band_gold", hex_rgba("#CA8A04"), metal=0.75, rough=0.28)
        b.add_cyl(gold, (0.024, y + 0.018, 0), (0.030, y + 0.018, 0), 0.018, 14)
    return fn


def d_diode(b, y):
    lead = b._new_prim("lead", hex_rgba("#CBD5E1"), metal=0.9, rough=0.25)
    body = b._new_prim("diode_body", hex_rgba("#1E293B"), metal=0.1, rough=0.25)
    ring = b._new_prim("diode_stripe", hex_rgba("#E2E8F0"), metal=0.5, rough=0.3)
    b.add_cyl(lead, (-0.085, y + 0.018, 0), (0.085, y + 0.018, 0), 0.006, 10)
    b.add_cyl(body, (-0.036, y + 0.018, 0), (0.036, y + 0.018, 0), 0.015, 14)
    b.add_cyl(ring, (0.016, y + 0.018, 0), (0.026, y + 0.018, 0), 0.016, 14)


def d_buzzer(b, y):
    blk = b._new_prim("buzzer_blk", hex_rgba("#18181B"), metal=0.06, rough=0.38)
    hole = b._new_prim("buzzer_hole", hex_rgba("#71717A"), metal=0.5, rough=0.4)
    b.add_cyl(blk, (0, y, 0), (0, y + 0.095, 0), 0.056, 22)
    b.add_cyl(hole, (0, y + 0.095, 0), (0, y + 0.099, 0), 0.013, 14)


def d_motor(b, y):
    shell = b._new_prim("motor_shell", hex_rgba("#475569"), metal=0.65, rough=0.32)
    shaft = b._new_prim("motor_shaft", hex_rgba("#E2E8F0"), metal=0.92, rough=0.18)
    b.add_box(shell, 0, y + 0.095, 0, 0.118, 0.19, 0.095)
    b.add_cyl(shaft, (0, y + 0.19, 0), (0, y + 0.27, 0), 0.010, 14)


def d_ldr(b, y):
    face = b._new_prim("ldr_face", hex_rgba("#D6D3D1"), metal=0.15, rough=0.35)
    zig = b._new_prim("ldr_zig", hex_rgba("#B45309"), metal=0.35, rough=0.4)
    b.add_cyl(face, (0, y, 0), (0, y + 0.024, 0), 0.036, 18)
    b.add_cyl(zig, (0, y + 0.024, 0), (0, y + 0.028, 0), 0.022, 16)


def d_adj(b, y):
    nut = b._new_prim("hex_nut", hex_rgba("#CBD5E1"), metal=0.90, rough=0.22)
    for x in (-0.088, 0.088):
        b.add_cyl(nut, (x, y, 0), (x, y + 0.048, 0), 0.026, 6)
        b.add_cyl(nut, (x, y + 0.048, 0), (x, y + 0.072, 0), 0.014, 14)


def d_pot(b, y):
    knob = b._new_prim("pot_blue", hex_rgba("#1D4ED8"), metal=0.06, rough=0.34)
    b.add_cyl(knob, (0, y, 0), (0, y + 0.125, 0), 0.028, 16)
    b.add_cyl(knob, (0, y + 0.01, 0), (0, y + 0.032, 0), 0.042, 18)


def d_slider(b, y):
    base = b._new_prim("sw_blk", hex_rgba("#18181B"), metal=0.06, rough=0.4)
    b.add_box(base, 0, y + 0.026, 0, 0.095, 0.052, 0.048)
    b.add_box(base, 0.018, y + 0.078, 0, 0.030, 0.058, 0.032)


def d_push(b, y):
    base = b._new_prim("btn_blk", hex_rgba("#18181B"), metal=0.06, rough=0.4)
    b.add_box(base, 0, y + 0.025, 0, 0.082, 0.050, 0.082)
    b.add_cyl(base, (0, y + 0.05, 0), (0, y + 0.135, 0), 0.028, 18)


def build_battery():
    b = TexturedGlbBuilder("sc_16_dc_battery")
    lbl = SC_ROOT / "sc_16_dc_battery" / "diagrams" / "sc_16_dc_battery_label.png"
    body = b._new_prim("bat_blue", hex_rgba("#1D4E9E"), metal=0.18, rough=0.32)
    front = b._new_prim("bat_front", [1, 1, 1, 1], metal=0.12, rough=0.34, png_path=lbl)
    metal = b._new_prim("bat_term", hex_rgba("#E2E8F0"), metal=0.92, rough=0.18)
    w, h, d = 0.26, 0.44, 0.17
    b.add_box(body, 0, h / 2, 0, w, h, d)
    # Front labeled panel
    b.add_quad(front, (-w/2, 0, d/2+0.002), (w/2, 0, d/2+0.002), (w/2, h, d/2+0.002), (-w/2, h, d/2+0.002),
               (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 1), (1, 1), (1, 0), (0, 0))
    # + circular stud (left) & - hexagonal stud (right)
    b.add_cyl(metal, (-0.062, h, 0), (-0.062, h + 0.042, 0), 0.029, 18)
    b.add_cyl(metal, (0.062, h, 0), (0.062, h + 0.042, 0), 0.036, 6)
    return b


def build_fan():
    b = TexturedGlbBuilder("sc_17_fan")
    yel = b._new_prim("fan_yel", hex_rgba("#FACC15", 0.90), metal=0.05, rough=0.22)
    b.add_cyl(yel, (0, 0, 0), (0, 0.055, 0), 0.056, 20)
    for k in range(4):
        ang = k * math.pi / 2
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [
            (ca * 0.05, 0.028, sa * 0.05),
            (ca * 0.16 - sa * 0.055, 0.028, sa * 0.16 + ca * 0.055),
            (ca * 0.25 - sa * 0.035, 0.024, sa * 0.25 + ca * 0.035),
            (ca * 0.26 + sa * 0.050, 0.032, sa * 0.26 - ca * 0.050),
            (ca * 0.14 + sa * 0.045, 0.034, sa * 0.14 - ca * 0.045),
        ]
        # Top & bottom faces + perimeter rim
        for i in range(1, len(pts) - 1):
            b.add_tri(yel, pts[0], pts[i + 1], pts[i], (0, 1, 0))
            b.add_tri(yel, (pts[0][0], pts[0][1]-0.012, pts[0][2]), (pts[i][0], pts[i][1]-0.012, pts[i][2]), (pts[i+1][0], pts[i+1][1]-0.012, pts[i+1][2]), (0, -1, 0))
    return b


def build_usb_cable():
    b = TexturedGlbBuilder("sc_18_usb_cable")
    blk = b._new_prim("usb_blk", hex_rgba("#18181B"), metal=0.05, rough=0.45)
    metal = b._new_prim("usb_metal", hex_rgba("#CBD5E1"), metal=0.92, rough=0.2)
    red_w = b._new_prim("wire_red", hex_rgba("#DC2626"), metal=0.05, rough=0.4)
    blu_c = b._new_prim("mag_blue", hex_rgba("#0284C7"), metal=0.08, rough=0.35)
    # USB-A plug
    b.add_box(blk, -0.32, 0.032, 0.06, 0.13, 0.042, 0.072)
    b.add_box(metal, -0.42, 0.032, 0.06, 0.085, 0.026, 0.058)
    # Main cable curve
    pts = [(-0.25, 0.032, 0.06), (-0.12, 0.032, 0.14), (0.04, 0.032, 0.04), (0.14, 0.032, -0.06)]
    b.add_tube_curve(blk, pts, 0.014, 10)
    # Red (+) branch to blue magnetic ring
    b.add_tube_curve(red_w, [(0.14, 0.032, -0.06), (0.26, 0.032, -0.14), (0.36, 0.032, -0.10)], 0.008, 8)
    b.add_cyl(blu_c, (0.36, 0, -0.10), (0.36, 0.048, -0.10), 0.044, 18)
    b.add_magnet_ring(0.36, -0.10, 0.048, r_outer=0.036, h=0.009, top=True)
    # Black (-) branch to black magnetic ring
    b.add_tube_curve(blk, [(0.14, 0.032, -0.06), (0.24, 0.032, 0.06), (0.34, 0.032, 0.10)], 0.008, 8)
    b.add_cyl(blk, (0.34, 0, 0.10), (0.34, 0.048, 0.10), 0.044, 18)
    b.add_magnet_ring(0.34, 0.10, 0.048, r_outer=0.036, h=0.009, top=True)
    return b


def build_battery_otg():
    b = TexturedGlbBuilder("sc_19_battery_otg_socket")
    wht = b._new_prim("otg_white", hex_rgba("#F1F5F9"), metal=0.06, rough=0.35)
    blu = b._new_prim("snap_blue", hex_rgba("#0284C7"), metal=0.08, rough=0.35)
    red = b._new_prim("wire_red", hex_rgba("#DC2626"), metal=0.05, rough=0.4)
    blk = b._new_prim("wire_blk", hex_rgba("#18181B"), metal=0.05, rough=0.4)
    met = b._new_prim("metal", hex_rgba("#CBD5E1"), metal=0.92, rough=0.2)
    # White USB-A female socket
    b.add_box(wht, -0.24, 0.042, 0, 0.14, 0.068, 0.095)
    b.add_box(met, -0.31, 0.042, 0, 0.014, 0.040, 0.066)
    # Red & Black wires
    b.add_tube_curve(red, [(-0.17, 0.040, -0.018), (0.0, 0.030, -0.048), (0.18, 0.032, -0.018)], 0.009, 8)
    b.add_tube_curve(blk, [(-0.17, 0.040, 0.018), (0.0, 0.030, 0.048), (0.18, 0.032, 0.018)], 0.009, 8)
    # Blue 9V battery clip
    b.add_box(blu, 0.24, 0.026, 0, 0.15, 0.044, 0.092)
    b.add_cyl(met, (0.24, 0.048, -0.024), (0.24, 0.066, -0.024), 0.020, 14)
    b.add_cyl(met, (0.24, 0.048, 0.024), (0.24, 0.066, 0.024), 0.024, 6)
    return b


def build_jumper_wire():
    b = TexturedGlbBuilder("sc_20_jumper_wire")
    blu = b._new_prim("jw_blue", hex_rgba("#0284C7"), metal=0.06, rough=0.35)
    # Flexible curved blue wire connecting two blue magnetic caps!
    pts = [(-0.32, 0.032, 0.0), (-0.18, 0.032, 0.11), (0.0, 0.032, 0.02), (0.18, 0.032, -0.11), (0.32, 0.032, 0.0)]
    b.add_tube_curve(blu, pts, 0.012, 10)
    for x in (-0.32, 0.32):
        b.add_cyl(blu, (x, 0, 0), (x, 0.056, 0), 0.062, 20)
        b.add_magnet_ring(x, 0, 0.056, r_outer=0.048, h=0.010, top=True)
        b.add_magnet_ring(x, 0, 0.0, r_outer=0.048, h=0.008, top=False)
    return b


def build_base_plate():
    b = TexturedGlbBuilder("sc_21_magnet_base_plate")
    top_png = SC_ROOT / "sc_21_magnet_base_plate" / "diagrams" / "sc_21_magnet_base_plate_top.png"
    yel = b._new_prim("bp_yellow", hex_rgba("#EAB308"), metal=0.05, rough=0.38)
    top = b._new_prim("bp_top", [1, 1, 1, 1], metal=0.06, rough=0.36, png_path=top_png)
    w, h, d = 0.88, 0.036, 0.68
    b.add_box(yel, 0, h / 2, 0, w, h, d)
    b.add_quad(top, (-w/2, h+0.002, d/2), (w/2, h+0.002, d/2), (w/2, h+0.002, -d/2), (-w/2, h+0.002, -d/2),
               (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1, 0), (0, 1), (1, 1), (1, 0), (0, 0))
    return b


DEFS = [
    ("sc_01_led", lambda: build_module("sc_01_led", 2, d_led("#2563EB"))),
    ("sc_02_capacitor", lambda: build_module("sc_02_capacitor", 2, d_capacitor)),
    ("sc_03_resistor", lambda: build_module("sc_03_resistor", 2, d_resistor("#38BDF8"))),
    ("sc_04_buzzer", lambda: build_module("sc_04_buzzer", 2, d_buzzer)),
    ("sc_05_diode", lambda: build_module("sc_05_diode", 2, d_diode)),
    ("sc_06_r_led", lambda: build_module("sc_06_r_led", 2, d_led("#F8FAFC"))),
    ("sc_07_motor", lambda: build_module("sc_07_motor", 2, d_motor)),
    ("sc_08_ldr", lambda: build_module("sc_08_ldr", 2, d_ldr)),
    ("sc_09_adj_module", lambda: build_module("sc_09_adj_module", 2, d_adj)),
    ("sc_10_2_jumper", lambda: build_module("sc_10_2_jumper", 2, None)),
    ("sc_11_pot", lambda: build_module("sc_11_pot", 2, d_pot)),
    ("sc_12_slider_switch", lambda: build_module("sc_12_slider_switch", 2, d_slider)),
    ("sc_13_push_switch", lambda: build_module("sc_13_push_switch", 2, d_push)),
    ("sc_14_resistor_10k", lambda: build_module("sc_14_resistor_10k", 2, d_resistor("#0EA5E9", ("#78350F", "#18181B", "#EA580C")))),
    ("sc_15_3_jumper", lambda: build_module("sc_15_3_jumper", 3, None)),
    ("sc_16_dc_battery", build_battery),
    ("sc_17_fan", build_fan),
    ("sc_18_usb_cable", build_usb_cable),
    ("sc_19_battery_otg_socket", build_battery_otg),
    ("sc_20_jumper_wire", build_jumper_wire),
    ("sc_21_magnet_base_plate", build_base_plate),
]


def main():
    entries = []
    # Also copy GLBs & symbol SVGs into workspace folder `sc_assets/` so studio3d.html loads them cleanly offline over HTTP!
    web_assets = WORKSPACE_ROOT / "sc_assets"
    web_assets.mkdir(parents=True, exist_ok=True)
    for cid, fn in DEFS:
        b = fn()
        out = SC_ROOT / cid / "model" / f"{cid}.glb"
        sz = b.write_glb(out)
        # Mirror GLB + symbol SVG to workspace sc_assets/
        (web_assets / f"{cid}.glb").write_bytes(out.read_bytes())
        sym_src = SC_ROOT / cid / "diagrams" / f"{cid}_symbol.svg"
        if sym_src.exists():
            (web_assets / f"{cid}_symbol.svg").write_bytes(sym_src.read_bytes())
        spec = json.loads((SC_ROOT / cid / "spec.json").read_text(encoding="utf-8"))
        entries.append({
            "id": cid,
            "num": spec["item_number"],
            "name": spec["name"],
            "plate_color": spec["plate_color"],
            "magnet_count": spec["magnet_count"],
            "polarity": spec["polarity"],
            "notes": spec["notes"],
            "glb": str(out),
            "glb_web": f"sc_assets/{cid}.glb",
            "symbol_web": f"sc_assets/{cid}_symbol.svg",
            "glb_bytes": sz,
        })
        print(f"  [OK] #{spec['item_number']:02d} {cid:26s} -> {sz:,} bytes")

    js_path = WORKSPACE_ROOT / "smart_circuit_data.js"
    js_path.write_text("window.SMART_CIRCUIT_DATA = " + json.dumps(entries, separators=(",", ":")) + ";", encoding="utf-8")
    print(f"\nDONE: {len(entries)} textured Smart Circuit GLBs + smart_circuit_data.js written.")


if __name__ == "__main__":
    main()
