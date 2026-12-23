"""Imperial Hot Pot Tycoon - shared procedural geometry library.

All modelling is done in Roblox studs (X = width, Y = depth, Z = up, front = -Y)
and converted to metres (1 stud = 0.28 m) at finalize time. Every primitive is a
closed, consistently wound shell, so the joined mesh has no open edges.
"""
import math
import os
from math import cos, sin, pi, sqrt, radians

import bpy
from mathutils import Vector, Matrix

STUD = 0.28
LODS = ["VL", "L", "M", "H"]

# key: (hex, metallic, roughness, emissive factor)
PALETTE = {
    "red": ("#8B1E14", 0.0, 0.34, 0.0),
    "red_bright": ("#B82A1C", 0.0, 0.34, 0.0),
    "red_deep": ("#4E100A", 0.0, 0.45, 0.0),
    "cream": ("#FFF8EE", 0.0, 0.70, 0.0),
    "marble": ("#F2E7D5", 0.0, 0.40, 0.0),
    "gold": ("#F5B841", 0.75, 0.34, 0.0),
    "gold_glow": ("#FFD873", 0.0, 0.45, 0.55),
    "green": ("#4EE44E", 0.0, 0.50, 0.0),
    "jade": ("#2E8B57", 0.0, 0.40, 0.0),
    "charcoal": ("#1E1514", 0.0, 0.50, 0.0),
    "wood": ("#4A2B18", 0.0, 0.50, 0.0),
    "glow": ("#FF8C24", 0.0, 0.50, 0.55),
    "orange": ("#FF8C24", 0.0, 0.40, 0.0),
    "water": ("#1A5F7A", 0.0, 0.12, 0.0),
    "cyan": ("#3FD8F5", 0.0, 0.20, 0.0),
    "paper": ("#F2E7D5", 0.0, 0.80, 0.22),
    "amber": ("#FF8C24", 0.0, 0.30, 0.35),
    # two neutrals for carved stone (not in the locked palette)
    "stone": ("#A89D90", 0.0, 0.75, 0.0),
    "stone_dark": ("#6F655C", 0.0, 0.80, 0.0),
}
PAL_KEYS = list(PALETTE)
PAL_COLS, PAL_ROWS, SWATCH = 8, 4, 16


def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def swatch_uv(key):
    i = PAL_KEYS.index(key)
    col, row = i % PAL_COLS, i // PAL_COLS
    return ((col + 0.5) / PAL_COLS, 1.0 - (row + 0.5) / PAL_ROWS)


# --------------------------------------------------------------------------
# primitives: each returns (verts, faces)
# --------------------------------------------------------------------------
def _orient_convex(V, F, c):
    out = []
    c = Vector(c)
    for f in F:
        pts = [Vector(V[i]) for i in f]
        n = Vector((0, 0, 0))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            n.x += (a.y - b.y) * (a.z + b.z)
            n.y += (a.z - b.z) * (a.x + b.x)
            n.z += (a.x - b.x) * (a.y + b.y)
        cen = sum(pts, Vector((0, 0, 0))) / len(pts)
        out.append(f if n.dot(cen - c) > 0 else f[::-1])
    return out


def signed_volume(V, F):
    vol = 0.0
    for f in F:
        a = Vector(V[f[0]])
        for i in range(1, len(f) - 1):
            vol += a.dot(Vector(V[f[i]]).cross(Vector(V[f[i + 1]])))
    return vol / 6.0


def g_box(x0, y0, z0, x1, y1, z1):
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4],
         [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return V, F


def g_chamfer(x0, y0, z0, x1, y1, z1, b):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    h = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    V, idx = [], {}
    signs = [(sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    for s in signs:
        for axis in range(3):
            p = [c[k] + s[k] * (h[k] - (0 if k == axis else b)) for k in range(3)]
            idx[(s, axis)] = len(V)
            V.append(tuple(p))
    F = []
    for a in range(3):
        o1, o2 = [k for k in range(3) if k != a]
        for sa in (-1, 1):
            face = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                s = [0, 0, 0]
                s[a], s[o1], s[o2] = sa, u, v
                face.append(idx[(tuple(s), a)])
            F.append(face)
    for a, b2 in ((0, 1), (0, 2), (1, 2)):
        cax = 3 - a - b2
        for sa in (-1, 1):
            for sb in (-1, 1):
                lo, hi = [0, 0, 0], [0, 0, 0]
                lo[a] = hi[a] = sa
                lo[b2] = hi[b2] = sb
                lo[cax], hi[cax] = -1, 1
                F.append([idx[(tuple(lo), a)], idx[(tuple(lo), b2)],
                          idx[(tuple(hi), b2)], idx[(tuple(hi), a)]])
    for s in signs:
        F.append([idx[(s, 0)], idx[(s, 1)], idx[(s, 2)]])
    return V, _orient_convex(V, F, c)


def g_round(x0, y0, z0, x1, y1, z1, r, s):
    c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    h = ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    th = [pi / 4 * k / s for k in range(s + 1)]
    V, look, F = [], {}, []

    def vid(p):
        key = tuple(round(q, 6) for q in p)
        if key not in look:
            look[key] = len(V)
            V.append(tuple(p))
        return look[key]

    for a in range(3):
        o1, o2 = [k for k in range(3) if k != a]
        for sa in (-1, 1):
            def samples(ax):
                inner = h[ax] - r
                return [(-inner, -t) for t in th[::-1]] + [(inner, t) for t in th]
            L1, L2 = samples(o1), samples(o2)
            grid = []
            for (i1, t1) in L1:
                row = []
                for (i2, t2) in L2:
                    d = [0, 0, 0]
                    d[a], d[o1], d[o2] = sa, math.tan(t1), math.tan(t2)
                    d = Vector(d).normalized()
                    p = [0, 0, 0]
                    p[a], p[o1], p[o2] = sa * (h[a] - r), i1, i2
                    row.append(vid([c[k] + p[k] + r * d[k] for k in range(3)]))
                grid.append(row)
            for i in range(len(L1) - 1):
                for j in range(len(L2) - 1):
                    F.append([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]])
    return V, _orient_convex(V, F, c)


def g_bbox(x0, y0, z0, x1, y1, z1, bev=0.0, seg=1):
    r = min(bev, 0.42 * min(x1 - x0, y1 - y0, z1 - z0))
    if r <= 1e-4 or seg == 0:
        return g_box(x0, y0, z0, x1, y1, z1)
    if seg == 1:
        return g_chamfer(x0, y0, z0, x1, y1, z1, r)
    return g_round(x0, y0, z0, x1, y1, z1, r, seg)


def g_lathe(profile, seg, center=(0, 0, 0), phase=0.0, sx=1.0, sy=1.0, closed=False):
    cx, cy, cz = center
    V, rings, F = [], [], []
    for (r, z) in profile:
        if r <= 1e-9 and not closed:
            rings.append([len(V)])
            V.append((cx, cy, cz + z))
            continue
        ring = []
        for j in range(seg):
            a = phase + 2 * pi * j / seg
            ring.append(len(V))
            V.append((cx + r * cos(a) * sx, cy + r * sin(a) * sy, cz + z))
        rings.append(ring)
    pairs = [(i, i + 1) for i in range(len(rings) - 1)]
    if closed:
        pairs.append((len(rings) - 1, 0))
    for i, k in pairs:
        A, B = rings[i], rings[k]
        for j in range(seg):
            j2 = (j + 1) % seg
            if len(A) == 1:
                F.append([A[0], B[j2], B[j]])
            elif len(B) == 1:
                F.append([A[j], A[j2], B[0]])
            else:
                F.append([A[j], A[j2], B[j2], B[j]])
    if not closed:
        if len(rings[0]) > 1:
            F.append(rings[0][::-1])
        if len(rings[-1]) > 1:
            F.append(rings[-1][:])
    return V, F


def xform(vf, M):
    V, F = vf
    return [tuple(M @ Vector(v)) for v in V], F


def g_cyl(cx, cy, z0, z1, r, seg, r2=None, phase=0.0):
    return g_lathe([(r, z0), (r if r2 is None else r2, z1)], seg, (cx, cy, 0), phase)


def g_rod(p0, p1, r, seg, r2=None):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    vf = g_lathe([(r, 0), (r if r2 is None else r2, d.length)], seg)
    q = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return xform(vf, Matrix.Translation(p0) @ q.to_matrix().to_4x4())


def g_ellipsoid(c, rad, seg, rings, phase=0.0):
    prof = [(0.0 if i in (0, rings) else sin(pi * i / rings), -cos(pi * i / rings))
            for i in range(rings + 1)]
    V, F = g_lathe(prof, seg, phase=phase)
    return [(c[0] + v[0] * rad[0], c[1] + v[1] * rad[1], c[2] + v[2] * rad[2]) for v in V], F


def g_ring(cx, cy, r_in, r_out, z0, z1, seg, phase=0.0):
    return g_lathe([(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)], seg,
                   (cx, cy, 0), phase, closed=True)


def g_torus(c, R, r, seg, sides, axis="z"):
    prof = [(R + r * cos(2 * pi * i / sides), r * sin(2 * pi * i / sides)) for i in range(sides)]
    V, F = g_lathe(prof, seg, closed=True)
    if axis == "y":
        V = [(x, -z, y) for x, y, z in V]
    elif axis == "x":
        V = [(z, x, y) for x, y, z in V]
    return [(c[0] + x, c[1] + y, c[2] + z) for x, y, z in V], F


def _dedupe(poly):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) > 1e-5:
            out.append(p)
    if abs(out[0][0] - out[-1][0]) + abs(out[0][1] - out[-1][1]) <= 1e-5:
        out.pop()
    return out


def g_prism(poly, t0, t1, plane="xy"):
    """Extrude a simple 2D polygon. xy: along Z, xz: along Y, yz: along X."""
    poly = _dedupe(poly)
    i = 0
    while i < len(poly) and len(poly) > 3:
        (ax, ay), (bx, by), (cx, cy) = poly[i - 1], poly[i], poly[(i + 1) % len(poly)]
        if abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) < 1e-9:
            del poly[i]
            i = max(i - 1, 0)
        else:
            i += 1
    n = len(poly)
    f = {"xy": lambda u, v, w: (u, v, w),
         "xz": lambda u, v, w: (u, w, v),
         "yz": lambda u, v, w: (w, u, v)}[plane]
    V = [f(u, v, t0) for u, v in poly] + [f(u, v, t1) for u, v in poly]
    F = [list(range(n))[::-1], list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        F.append([i, j, j + n, i + n])
    return V, F


def g_loft(rings, cap=True):
    n = len(rings[0])
    V = [tuple(p) for ring in rings for p in ring]
    F = []
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for j in range(n):
            j2 = (j + 1) % n
            F.append([a + j, a + j2, b + j2, b + j])
    if cap:
        F.append(list(range(n))[::-1])
        F.append(list(range((len(rings) - 1) * n, len(rings) * n)))
    return V, F


def g_tube(path, radius, sides, closed=False, flat=1.0, up=(0, 0, 1)):
    P = [Vector(p) for p in path]
    n = len(P)
    R = radius if isinstance(radius, (list, tuple)) else [radius] * n
    T = []
    for i in range(n):
        a = P[(i - 1) % n] if (closed or i > 0) else P[i]
        b = P[(i + 1) % n] if (closed or i < n - 1) else P[i]
        T.append((b - a).normalized())
    N = Vector(up).cross(T[0])
    if N.length < 1e-5:
        N = Vector((1, 0, 0)).cross(T[0])
    N.normalize()
    rings = []
    for i in range(n):
        if i:
            N = T[i - 1].rotation_difference(T[i]) @ N
        N = (N - T[i] * N.dot(T[i])).normalized()
        B = T[i].cross(N)
        rings.append([P[i] + N * (R[i] * cos(2 * pi * j / sides))
                      + B * (R[i] * flat * sin(2 * pi * j / sides)) for j in range(sides)])
    if closed:
        V, F = g_loft(rings, cap=False)
        a = (n - 1) * sides
        for j in range(sides):
            j2 = (j + 1) % sides
            F.append([a + j, a + j2, j2, j])
        return V, F
    return g_loft(rings)


def g_bar(p0, p1, w, d, normal=(0, -1, 0)):
    """Oriented box from p0 to p1; w across (in plane), d along normal."""
    p0, p1, n = Vector(p0), Vector(p1), Vector(normal).normalized()
    u = (p1 - p0).normalized()
    v = n.cross(u).normalized() * (w / 2)
    n = n * (d / 2)
    V = [p0 - v - n, p1 - v - n, p1 + v - n, p0 + v - n,
         p0 - v + n, p1 - v + n, p1 + v + n, p0 + v + n]
    _, F = g_box(0, 0, 0, 1, 1, 1)
    return [tuple(q) for q in V], F


def g_holed(x0, z0, x1, z1, cx, cz, r, y0, y1, n):
    """Rectangle in XZ with a round hole, extruded along Y (watertight)."""
    angs = [2 * pi * i / n for i in range(n)]
    for qx, qz in ((x0, z0), (x1, z0), (x1, z1), (x0, z1)):
        a = math.atan2(qz - cz, qx - cx) % (2 * pi)
        angs = [b for b in angs if abs(b - a) > 0.02] + [a]
    angs.sort()
    m = len(angs)
    inner, outer = [], []
    for a in angs:
        c, s = cos(a), sin(a)
        ts = []
        if c > 1e-9:
            ts.append((x1 - cx) / c)
        if c < -1e-9:
            ts.append((x0 - cx) / c)
        if s > 1e-9:
            ts.append((z1 - cz) / s)
        if s < -1e-9:
            ts.append((z0 - cz) / s)
        t = min(ts)
        inner.append((cx + r * c, cz + r * s))
        outer.append((cx + t * c, cz + t * s))
    V = ([(x, y0, z) for x, z in inner] + [(x, y0, z) for x, z in outer]
         + [(x, y1, z) for x, z in inner] + [(x, y1, z) for x, z in outer])
    F = []
    for i in range(m):
        j = (i + 1) % m
        fi, fj, oi, oj = i, j, m + i, m + j
        bi, bj, pi_, pj = 2 * m + i, 2 * m + j, 3 * m + i, 3 * m + j
        F += [[fi, oi, oj, fj], [bi, bj, pj, pi_], [oi, pi_, pj, oj], [fi, fj, bj, bi]]
    return V, F


def g_ringsweep(path, profile):
    """Sweep a closed (offset, z) profile round a closed, CCW 2D path."""
    n, m = len(path), len(profile)
    V = []
    for i in range(n):
        p = Vector((path[i][0], path[i][1], 0))
        a = (p - Vector((path[i - 1][0], path[i - 1][1], 0))).normalized()
        b = (Vector((path[(i + 1) % n][0], path[(i + 1) % n][1], 0)) - p).normalized()
        n1, n2 = Vector((a.y, -a.x, 0)), Vector((b.y, -b.x, 0))
        miter = (n1 + n2) / (1 + n1.dot(n2))
        V += [(p.x + miter.x * o, p.y + miter.y * o, z) for o, z in profile]
    F = []
    for i in range(n):
        k = (i + 1) % n
        for j in range(m):
            j2 = (j + 1) % m
            F.append([i * m + j, k * m + j, k * m + j2, i * m + j2])
    return V, F


def rrect(hx, hy, r, nc):
    pts = []
    for qx, qy, a0 in ((1, -1, -pi / 2), (1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi)):
        for k in range(nc + 1):
            a = a0 + (pi / 2) * k / max(nc, 1)
            pts.append((qx * (hx - r) + r * cos(a), qy * (hy - r) + r * sin(a)))
    return pts


def thick_line(pts, w, ext=True):
    """Outline polygon of a polyline with mitred joints."""
    P = [Vector((x, y)) for x, y in pts]
    if ext:
        P[0] = P[0] - (P[1] - P[0]).normalized() * (w / 2)
        P[-1] = P[-1] + (P[-1] - P[-2]).normalized() * (w / 2)
    left, right = [], []
    for i in range(len(P)):
        d1 = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized()
        d2 = (P[i + 1] - P[i]).normalized() if i < len(P) - 1 else d1
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        m = (n1 + n2) / max(1 + n1.dot(n2), 0.3) * (w / 2)
        left.append(tuple(P[i] + m))
        right.append(tuple(P[i] - m))
    return left + right[::-1]


# --------------------------------------------------------------------------
# model accumulator
# --------------------------------------------------------------------------
class Model:
    def __init__(self, lod):
        self.lod = lod          # 0 VL, 1 L, 2 M, 3 H
        self.parts = []

    def pick(self, *vals):
        return vals[self.lod]

    def add(self, vf, color, group="main"):
        V, F = vf
        cols = list(color) if isinstance(color, (list, tuple)) else [color] * len(F)
        if signed_volume(V, F) < 0:
            F = [f[::-1] for f in F]
        self.parts.append((V, F, cols, group))

    def box(self, x0, y0, z0, x1, y1, z1, color, bev=0.0, seg=1, group="main"):
        self.add(g_bbox(x0, y0, z0, x1, y1, z1, bev, seg), color, group)

    def cbox(self, c, s, color, bev=0.0, seg=1):
        self.box(c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2,
                 c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2, color, bev, seg)

    def tris(self):
        return sum(len(f) - 2 for p in self.parts for f in p[1])


# --------------------------------------------------------------------------
# materials / objects / export
# --------------------------------------------------------------------------
def write_palette(tex_dir):
    """Write the three shared swatch atlases using Blender only (no Pillow)."""
    os.makedirs(tex_dir, exist_ok=True)
    w, h = PAL_COLS * SWATCH, PAL_ROWS * SWATCH
    buf = {n: [0.0, 0.0, 0.0, 1.0] * (w * h) for n in ("base", "emissive", "orm")}
    for i, key in enumerate(PAL_KEYS):
        hx, metal, rough, em = PALETTE[key]
        col, row = i % PAL_COLS, i // PAL_COLS
        rgb = [c / 255 for c in hex_rgb(hx)]
        vals = {"base": rgb, "emissive": [c * em for c in rgb], "orm": [1.0, rough, metal]}
        for y in range(h - (row + 1) * SWATCH, h - row * SWATCH):
            for x in range(col * SWATCH, (col + 1) * SWATCH):
                o = (y * w + x) * 4
                for n, v in vals.items():
                    buf[n][o:o + 3] = v
    paths = {}
    for n, px in buf.items():
        img = bpy.data.images.new("HP_Palette_%s_src" % n, w, h, alpha=True)
        img.pixels.foreach_set(px)
        paths[n] = os.path.join(tex_dir, "HP_Palette_%s.png" % n)
        img.filepath_raw = paths[n]
        img.file_format = "PNG"
        img.save()
        bpy.data.images.remove(img)
    return paths


def make_materials(tex_dir):
    paths = write_palette(tex_dir)
    mat = bpy.data.materials.new("HP_Palette")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]

    def tex(key, noncolor=False):
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(paths[key])
        node.image.pack()
        node.interpolation = "Closest"
        if noncolor:
            node.image.colorspace_settings.name = "Non-Color"
        return node

    nt.links.new(tex("base").outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex("emissive").outputs["Color"], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex("orm", True).outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])

    glass = bpy.data.materials.new("HP_Glass")
    glass.use_nodes = True
    g = glass.node_tree.nodes["Principled BSDF"]
    lin = [((c / 255) / 12.92 if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4)
           for c in hex_rgb("#3FD8F5")]
    g.inputs["Base Color"].default_value = (*lin, 1.0)
    g.inputs["Alpha"].default_value = 0.22
    g.inputs["Roughness"].default_value = 0.08
    glass.blend_method = "BLEND"
    return {"main": mat, "glass": glass}


def finalize(model, name, target, mats):
    """Fit to target studs, put origin at base centre, create Blender objects."""
    allv = [v for p in model.parts for v in p[0]]
    mn = [min(v[i] for v in allv) for i in range(3)]
    mx = [max(v[i] for v in allv) for i in range(3)]
    dims = [mx[i] - mn[i] for i in range(3)]
    scale = [1.0 if target[i] is None else target[i] / dims[i] for i in range(3)]
    center = [(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]]

    objs = []
    for group in ("main", "glass"):
        parts = [p for p in model.parts if p[3] == group]
        if not parts:
            continue
        verts, faces, cols = [], [], []
        for V, F, C, _ in parts:
            off = len(verts)
            verts += [tuple((v[i] - center[i]) * scale[i] * STUD for i in range(3)) for v in V]
            faces += [[i + off for i in f] for f in F]
            cols += C
        oname = name if group == "main" else name + "_Glass"
        me = bpy.data.meshes.new(oname)
        me.from_pydata(verts, [], faces)
        me.materials.append(mats[group])
        uv = me.uv_layers.new(name="UVMap")
        for poly, col in zip(me.polygons, cols):
            u = swatch_uv(col)
            for li in poly.loop_indices:
                uv.data[li].uv = u
            poly.use_smooth = True
        me.set_sharp_from_angle(angle=radians(38))
        ob = bpy.data.objects.new(oname, me)
        bpy.context.scene.collection.objects.link(ob)
        if objs:
            ob.parent = objs[0]
        objs.append(ob)
    return objs, dims, scale


def export_glb(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_yup=True, export_apply=True,
                              export_materials="EXPORT", export_animations=False)
