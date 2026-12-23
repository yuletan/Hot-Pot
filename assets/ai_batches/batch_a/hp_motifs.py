"""Reusable, LOD-aware motifs."""
from math import cos, sin, pi, sqrt
from mathutils import Vector, Matrix

from hp_lib import (Model, g_box, g_lathe, g_cyl, g_rod, g_ellipsoid, g_ring,
                    g_torus, g_prism, g_loft, g_tube, g_bar, g_holed, thick_line, xform)


# ---- rings / discs standing in the XZ plane (facing -Y) -------------------
def g_hoop(cx, cy, cz, r_in, r_out, depth, seg):
    V, F = g_ring(0, 0, r_in, r_out, -depth, depth, seg)
    return [(cx + x, cy - z, cz + y) for x, y, z in V], F


def g_disc_y(cx, cy, cz, r, depth, seg):
    V, F = g_cyl(0, 0, -depth, depth, r, seg)
    return [(cx + x, cy - z, cz + y) for x, y, z in V], F


# ---- hanging tassel ---------------------------------------------------------
def tassel(m, x, y, z_top, length, r, color="red_bright", knot="gold", detail=None):
    zb, L = z_top - length, length
    d = m.lod if detail is None else detail
    if d == 0:
        m.add(g_lathe([(r, zb), (0, z_top)], 4, (x, y, 0)), color)
    elif d == 1:
        m.add(g_lathe([(r, zb), (r * 0.3, z_top - 0.3 * L), (r * 0.55, z_top - 0.18 * L),
                       (0, z_top)], 6, (x, y, 0)), color)
    else:
        seg = 8 if d == 2 else 14
        star = []
        for z, rad in ((zb, r * 0.82), (zb + 0.1 * L, r), (zb + 0.36 * L, r * 0.66),
                       (zb + 0.6 * L, r * 0.36)):
            ring = []
            for j in range(seg):
                a = 2 * pi * j / seg
                k = 1.0 if (d == 2 or j % 2 == 0) else 0.72
                ring.append((x + rad * k * cos(a), y + rad * k * sin(a), z))
            star.append(ring)
        m.add(g_loft(star), color)                                   # skirt
        m.add(g_ring(x, y, r * 0.2, r * 0.46, zb + 0.56 * L, zb + 0.63 * L, seg), knot)
        m.add(g_cyl(x, y, zb + 0.57 * L, zb + 0.7 * L, r * 0.26, 6 if d == 2 else 8), knot)
        m.add(g_ellipsoid((x, y, zb + 0.73 * L), (r * 0.52, r * 0.52, 0.1 * L),
                          8 if d == 2 else 12, 4 if d == 2 else 6), color)
        if d == 2:
            m.add(g_cyl(x, y, zb + 0.76 * L, z_top, r * 0.14, 6), color)
        else:
            for phase in (0, pi):
                path = [(x + r * 0.09 * cos(phase + 5 * pi * i / 10),
                         y + r * 0.09 * sin(phase + 5 * pi * i / 10),
                         zb + 0.76 * L + (z_top - zb - 0.76 * L) * i / 10) for i in range(11)]
                m.add(g_tube(path, r * 0.11, 4, up=(1, 0, 0)), color)


# ---- paper lantern ------------------------------------------------------------
def lantern(m, x, y, zc, r, h, body="glow", trim="gold", seg=None, bands=None, ribs=None):
    seg = seg or m.pick(5, 8, 16, 24)
    bands = bands or m.pick(2, 3, 6, 8)
    ribs = m.pick(0, 0, 0, 8) if ribs is None else ribs

    def rad(t):                      # t in [-1, 1]
        return r * sqrt(1 - (t * 0.84) ** 2)

    prof = [(rad(-1 + 2 * i / bands), zc - h / 2 + h * i / bands) for i in range(bands + 1)]
    m.add(g_lathe(prof, seg, (x, y, 0)), body)
    if m.lod >= 1:
        for s in (-1, 1):
            z = zc + s * h / 2
            m.add(g_cyl(x, y, z - 0.07 * h, z + 0.07 * h, rad(1) * 1.12,
                        m.pick(0, 8, 12, 20)), trim)
    for k in range(ribs):
        a = 2 * pi * k / ribs
        path = [(x + p[0] * cos(a), y + p[0] * sin(a), p[1]) for p in prof]
        m.add(g_tube(path, r * 0.028, 3, up=(-sin(a), cos(a), 0)), trim)
    if m.lod == 3:
        for s in (-1, 1):
            m.add(g_torus((x, y, zc + s * h * 0.36), rad(0.72), r * 0.03, seg, 3), trim)


# ---- gold lotus-bud finial ----------------------------------------------------
def finial(m, x, y, z0, h, r, color="gold"):
    if m.lod == 0:
        m.add(g_lathe([(r * 0.6, z0), (r, z0 + 0.45 * h), (0, z0 + h)], 6, (x, y, 0)), color)
        return
    seg = m.pick(0, 8, 14, 20)
    prof = [(r * 0.72, 0), (r * 0.78, 0.12), (r * 0.34, 0.2), (r, 0.45),
            (r * 0.7, 0.68), (r * 0.17, 0.85), (0, 1.0)]
    m.add(g_lathe([(a, z0 + b * h) for a, b in prof], seg, (x, y, 0)), color)
    if m.lod == 3:
        for k in range(8):
            a = 2 * pi * k / 8
            path = [(x + cos(a) * r * s, y + sin(a) * r * s, z0 + h * t)
                    for s, t in ((0.55, 0.2), (1.02, 0.36), (1.02, 0.52), (0.72, 0.7))]
            m.add(g_tube(path, [r * 0.14, r * 0.2, r * 0.14, r * 0.03], 4,
                         up=(-sin(a), cos(a), 0)), color)


# ---- flat shapes (rugs, walls) ----------------------------------------------
def petal_poly(cx, cy, ang, r0, r1, w, n):
    """Pointed petal between radii r0 and r1; n interior points per side."""
    pts_r, pts_l = [], []
    for i in range(1, n + 1):
        s = i / (n + 1)
        u = r0 + (r1 - r0) * s
        hw = w / 2 * sin(pi * s ** 0.85) ** 0.8
        pts_r.append((u, -hw))
        pts_l.append((u, hw))
    loc = [(r0, 0)] + pts_r + [(r1, 0)] + pts_l[::-1]
    c, s = cos(ang), sin(ang)
    return [(cx + u * c - v * s, cy + u * s + v * c) for u, v in loc]


def cloud_poly(cx, cy, size, ang, n):
    """Scalloped ruyi cloud outline."""
    pts = []
    c, s = cos(ang), sin(ang)
    for i in range(n):
        t = 2 * pi * i / n
        k = 1 + 0.26 * abs(sin(3 * t))
        u = size * 1.35 * cos(t) * k
        v = size * 0.7 * sin(t) * k * (1.0 if sin(t) >= 0 else 0.55)
        pts.append((cx + u * c - v * s, cy + u * s + v * c))
    return pts


KEY_SIMPLE = [(0, 0), (0, 1), (0.7, 1), (0.7, 0.42)]
KEY_FULL = [(0, 0), (0, 1), (0.74, 1), (0.74, 0.34), (0.37, 0.34), (0.37, 0.66)]
KEY_DEEP = [(0, 0), (0, 1), (0.8, 1), (0.8, 0.26), (0.26, 0.26), (0.26, 0.72),
            (0.54, 0.72), (0.54, 0.52)]


def greek_key(m, start, along, inward, count, unit, band, width, t0, t1, color,
              style=KEY_FULL, plane="xy"):
    sx, sy = start
    for i in range(count):
        pts = [(sx + along[0] * unit * (i + a) + inward[0] * band * b,
                sy + along[1] * unit * (i + a) + inward[1] * band * b) for a, b in style]
        m.add(g_prism(thick_line(pts, width), t0, t1, plane), color)


# ---- lattice bars --------------------------------------------------------------
def diag_segments(x0, z0, x1, z1, spacing):
    out = []
    step = spacing * sqrt(2)
    for sgn in (1, -1):
        lo = z0 - x1 if sgn > 0 else z0 + x0
        hi = z1 - x0 if sgn > 0 else z1 + x1
        cnt = max(1, int(round((hi - lo) / step)))
        for k in range(1, cnt):
            c = lo + (hi - lo) * k / cnt            # z = sgn * x + c
            if sgn > 0:
                a, b = max(x0, z0 - c), min(x1, z1 - c)
            else:
                a, b = max(x0, c - z1), min(x1, c - z0)
            if b - a > 0.12:
                out.append(((a, sgn * a + c), (b, sgn * b + c), sgn))
    return out


def lattice_diag(m, rect, spacing, y, width, depth, color):
    for p0, p1, sgn in diag_segments(*rect, spacing):
        d = depth if sgn > 0 else depth * 0.86      # avoid coplanar crossings
        m.add(g_bar((p0[0], y, p0[1]), (p1[0], y, p1[1]), width, d), color)


def circle_chords(cx, cz, r, offsets, vertical):
    for o in offsets:
        h = sqrt(max(r * r - o * o, 0))
        if h < 0.12:
            continue
        if vertical:
            yield (cx + o, cz - h), (cx + o, cz + h)
        else:
            yield (cx - h, cz + o), (cx + h, cz + o)


# ---- sweeping pagoda roof --------------------------------------------------------
def roof_fn(cx, cy, half_eave, half_top, z_eave, z_apex, lift, curve=1.8):
    def point(t, u):
        side = int(u) % 4
        f = u - int(u)
        g = -1 + 2 * f
        ux, uy = ((g, -1), (1, g), (-g, 1), (-1, -g))[side]
        corner = abs(g)
        he = half_eave * (1 - 0.06 * (1 - corner ** 2))
        half = half_top + (he - half_top) * t
        z = z_eave + (z_apex - z_eave) * (1 - t) ** curve + lift * t ** 3 * corner ** 3
        return Vector((cx + ux * half, cy + uy * half, z))
    return point


def pagoda_roof(m, fn, thick, nu, nv, color, under="red_deep", edge="gold"):
    cols = 4 * nu
    top = [[fn(j / nv, k / nu) for k in range(cols)] for j in range(nv + 1)]
    V, F, C = [], [], []
    for row in top:
        V += [tuple(p) for p in row]
    base = len(V)
    for row in top:
        V += [(p.x, p.y, p.z - thick) for p in row]
    T = lambda j, k: j * cols + k % cols
    B = lambda j, k: base + j * cols + k % cols
    for j in range(nv):
        for k in range(cols):
            F.append([T(j, k), T(j + 1, k), T(j + 1, k + 1), T(j, k + 1)])
            C.append(color)
            F.append([B(j, k), B(j, k + 1), B(j + 1, k + 1), B(j + 1, k)])
            C.append(under)
    for k in range(cols):
        F.append([T(nv, k), B(nv, k), B(nv, k + 1), T(nv, k + 1)])
        C.append(edge)
    apex = fn(0, 0).z
    cx = sum(p.x for p in top[0]) / cols
    cy = sum(p.y for p in top[0]) / cols
    ct, cb = len(V), len(V) + 1
    V += [(cx, cy, apex), (cx, cy, apex - thick)]
    for k in range(cols):
        F.append([ct, T(0, k), T(0, k + 1)])
        C.append(color)
        F.append([cb, B(0, k + 1), B(0, k)])
        C.append(under)
    m.add((V, F), C)
