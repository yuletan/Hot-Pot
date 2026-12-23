"""Lights, decor and rooftop garden."""
from math import cos, sin, pi, sqrt
from random import Random
from mathutils import Vector, Matrix

from hp_lib import *
from hp_motifs import *


def _ball(m, c, r, color, seg=None, rings=None):
    m.add(g_ellipsoid(c, (r, r, r) if not isinstance(r, tuple) else r,
                      seg or m.pick(6, 8, 12, 16), rings or m.pick(3, 4, 6, 8)), color)


# ----------------------------------------------------------------- lights ---
def chandelier(m):
    lod = m.lod
    seg = m.pick(8, 12, 20, 32)
    m.add(g_lathe([(0.72, 4.32), (0.5, 4.45), (0.2, 4.6)], m.pick(5, 8, 14, 24)), "gold")
    m.add(g_cyl(0, 0, 2.0, 4.4, 0.12, m.pick(4, 6, 10, 16)), "gold")
    m.add(g_torus((0, 0, 3.1), 2.75, 0.15, seg, m.pick(3, 4, 6, 8)), "gold")
    if lod == 0:
        for k in range(3):
            a = k * pi / 3
            m.add(g_bar((-2.75 * cos(a), -2.75 * sin(a), 3.06), (2.75 * cos(a), 2.75 * sin(a), 3.06),
                        0.1, 0.09 - 0.008 * k, (0, 0, 1)), "gold")
    else:
        m.add(g_lathe([(0, 2.0), (0.42, 2.35), (0.55, 2.75), (0.3, 3.05), (0.12, 3.3)],
                      m.pick(0, 8, 14, 24)), "gold")
        for k in range(6):
            a = k * pi / 3
            p0, p1 = Vector((0.3 * cos(a), 0.3 * sin(a), 2.95)), Vector((2.75 * cos(a), 2.75 * sin(a), 3.1))
            if lod == 1:
                if k < 3:
                    m.add(g_bar(-p1 + Vector((0, 0, 6.14)), p1, 0.09, 0.09 - 0.008 * k, (0, 0, 1)), "gold")
            else:
                mid = [p0.lerp(p1, t) + Vector((0, 0, -0.28 * sin(pi * t)))
                       for t in [i / m.pick(1, 1, 6, 10) for i in range(m.pick(2, 2, 7, 11))]]
                m.add(g_tube(mid, 0.06, m.pick(0, 0, 4, 6)), "gold")
                m.add(g_rod((0, 0, 4.3), (p1.x, p1.y, 3.14), 0.028, m.pick(0, 0, 3, 5)), "gold")
    for k in range(6):
        a = k * pi / 3
        x, y = 2.22 * cos(a), 2.22 * sin(a)
        if lod >= 2:
            m.add(g_cyl(x, y, 2.38, 3.12, 0.04, m.pick(3, 3, 5, 6)), "gold")
        if lod == 0:
            m.add(g_lathe([(0.26, 1.34), (0.5, 1.9), (0.12, 3.1)], 5, (x, y, 0)), "glow")
        elif lod == 1:
            m.add(g_lathe([(0.3, 1.34), (0.5, 1.68), (0.5, 2.12), (0.12, 3.08)], 8, (x, y, 0)), "glow")
            for z in (1.34, 2.3):
                m.add(g_cyl(x, y, z - 0.08, z + 0.08, 0.36 if z < 2 else 0.44, 6), "gold")
        else:
            lantern(m, x, y, 1.9, 0.52, 1.16, seg=m.pick(0, 0, 12, 20), bands=m.pick(0, 0, 4, 7),
                    ribs=m.pick(0, 0, 0, 6))
        tassel(m, x, y, 1.34, 1.34, 0.16 if lod < 2 else 0.19)
    tassel(m, 0, 0, 2.08, m.pick(1.5, 1.6, 1.7, 1.7), m.pick(0.2, 0.22, 0.28, 0.3))
    if lod >= 2:
        n = m.pick(0, 0, 8, 18)
        for k in range(n):                     # lotus petals on the ring
            a = 2 * pi * k / n
            c, s = cos(a), sin(a)
            path = [(2.72 * c, 2.72 * s, 3.18), (2.76 * c, 2.76 * s, 3.38), (2.66 * c, 2.66 * s, 3.56)]
            m.add(g_tube(path, [0.08, 0.1, 0.015], m.pick(0, 0, 4, 6), flat=0.4,
                         up=(-s, c, 0)), "gold")
    if lod == 3:
        for k in range(24):
            a = 2 * pi * (k + 0.5) / 24
            _ball(m, (2.75 * cos(a), 2.75 * sin(a), 2.93), 0.085, "gold_glow", 6, 4)
        for k in range(12):
            a = 2 * pi * (k + 0.5) / 12
            tassel_z = 2.99
            m.add(g_lathe([(0.02, tassel_z - 0.42), (0.085, tassel_z - 0.3), (0.035, tassel_z - 0.1),
                           (0.02, tassel_z)], 6, (2.75 * cos(a), 2.75 * sin(a), 0)), "red_bright")


def sconce(m):
    lod = m.lod
    seg = m.pick(8, 12, 20, 28)
    shield = m.pick([(-0.5, 1.2), (0.5, 1.2), (0.5, 3.0), (-0.5, 3.0)],
                    [(-0.4, 1.2), (0.4, 1.2), (0.5, 1.6), (0.5, 2.7), (0, 3.1), (-0.5, 2.7), (-0.5, 1.6)],
                    None, None)
    if shield is None:
        n = m.pick(0, 0, 36, 72)
        shield = []
        for i in range(n):
            a = 2 * pi * i / n
            k = 1 + 0.08 * abs(sin(4 * a))
            shield.append((0.47 * cos(a) * k, 2.1 + 0.95 * sin(a) * k))
    m.add(g_prism(shield, 0.93, 1.1, "xz"), "wood")
    if lod:
        inner = [(x * 0.74, 2.1 + (z - 2.1) * 0.8) for x, z in shield]
        m.add(g_prism(inner, 0.88, 0.95, "xz"), "gold")
        if lod >= 2:
            m.add(g_prism([(x * 0.55, 2.1 + (z - 2.1) * 0.64) for x, z in shield], 0.85, 0.9, "xz"), "red_deep")
    # S-shaped dragon bracket
    ctrl = [(0.98, 1.9), (0.7, 2.0), (0.52, 2.42), (0.38, 2.82), (0.1, 3.02), (-0.2, 3.02),
            (-0.46, 2.96), (-0.56, 2.84)]
    path = [(0, y, z) for y, z in ctrl]
    if lod >= 2:
        path = []
        for i in range(len(ctrl) - 1):
            p0, p3 = Vector(ctrl[max(i - 1, 0)]), Vector(ctrl[min(i + 2, len(ctrl) - 1)])
            p1, p2 = Vector(ctrl[i]), Vector(ctrl[i + 1])
            sub = m.pick(0, 0, 3, 5)
            for k in range(sub):
                t = k / sub
                q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                           + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
                path.append((0, q.x, q.y))
        path.append((0, *ctrl[-1]))
    rad = [0.13 - 0.05 * i / (len(path) - 1) for i in range(len(path))]
    m.add(g_tube(path, rad, m.pick(4, 6, 10, 14), up=(1, 0, 0)), "gold")
    # oval lantern
    cy, cz = -0.2, 1.74
    m.add(g_cyl(0, cy, 2.38, 3.04, 0.045, m.pick(3, 5, 8, 10)), "gold")
    if lod == 0:
        m.add(g_lathe([(0.45, 1.02), (0.9, 1.45), (0.9, 2.03), (0.45, 2.46)], 8, (0, cy, 0)), "red_bright")
        for z in (1.02, 2.46):
            m.add(g_cyl(0, cy, z - 0.07, z + 0.07, 0.5, 6), "gold")
    else:
        bands = m.pick(0, 4, 10, 16)
        R0 = m.pick(0.9, 0.9, 0.878, 0.878)
        prof = [(R0 * sqrt(1 - ((-1 + 2 * i / bands) * 0.86) ** 2), 1.0 + 1.48 * i / bands)
                for i in range(bands + 1)]
        V, F = g_lathe(prof, seg, (0, cy, 0))
        cols = []
        for f in F:
            z = sum(V[i][2] for i in f) / len(f)
            cols.append("glow" if 1.38 < z < 2.1 else "red_bright")
        m.add((V, F), cols)
        for z in (1.0, 2.48):
            m.add(g_cyl(0, cy, z - 0.09, z + 0.09, 0.5, seg), "gold")
        if lod >= 2:
            for k in range(m.pick(0, 0, 8, 14)):
                a = 2 * pi * k / m.pick(1, 1, 8, 14)
                rib = [(r * cos(a), cy + r * sin(a), z) for r, z in prof]
                m.add(g_tube(rib, 0.022, m.pick(0, 0, 3, 5), up=(-sin(a), cos(a), 0)), "gold")
            for z in (1.38, 2.1):
                t = (z - 1.0) / 1.48 * 2 - 1
                m.add(g_torus((0, cy, z), 0.9 * sqrt(1 - (t * 0.86) ** 2), 0.03, seg,
                              m.pick(0, 0, 5, 8)), "gold")
    tassel(m, 0, cy, 1.0, 1.0, m.pick(0.2, 0.2, 0.24, 0.24))
    if lod:
        # dragon head on the curled end
        _ball(m, (0, -0.57, 2.93), (0.19, 0.22, 0.17), "gold")
        for s in (-1, 1):
            m.add(g_tube([(s * 0.09, -0.5, 3.03), (s * 0.19, -0.34, 3.19)], [0.055, 0.012],
                         m.pick(0, 4, 6, 8)), "gold_glow")
    else:
        m.box(-0.14, -0.7, 2.82, 0.14, -0.45, 3.2, "gold")
    if lod >= 2:
        m.add(g_cyl(0, cy, 2.5, 2.68, 0.2, m.pick(0, 0, 14, 24), r2=0.09), "gold")
        for s in (-1, 1):
            _ball(m, (s * 0.12, -0.7, 2.97), 0.045, "charcoal", 8, 5)
            wh = [(s * (0.1 + 0.3 * t), -0.7 - 0.06 * sin(pi * t), 2.88 - 0.3 * t * t) for t in
                  [j / 6 for j in range(7)]]
            m.add(g_tube(wh, 0.018, m.pick(0, 0, 4, 6)), "gold")
        for z in (1.4, 2.8):
            for x in (-0.3, 0.3):
                _ball(m, (x * (1 if z == 2.8 else 1), 0.9, z), 0.07, "gold_glow", 8, 5)
    if lod == 3:
        for i in range(14):
            k = int(2 + i * (len(path) - 4) / 14)
            p = Vector(path[k])
            t = (Vector(path[k + 1]) - p).normalized()
            up = Vector((1, 0, 0)).cross(t)
            if up.z < 0:
                up = -up
            m.add(g_tube([p + up * 0.07, p + up * 0.19 - t * 0.07], [0.04, 0.006], 5), "gold_glow")
        scroll = []
        for j in range(25):
            t = j / 24
            ang, rr = 3.2 * pi * t, 0.27 * (1 - 0.7 * t)
            scroll.append((0, 0.66 - rr * cos(ang), 2.55 - rr * sin(ang)))
        m.add(g_tube(scroll, 0.045, 8, up=(1, 0, 0)), "gold")


# ------------------------------------------------------------------ decor ---
def neon_sign(m):
    lod = m.lod
    bev, bs = m.pick(0, .06, .06, .07), m.pick(0, 1, 1, 2)
    m.box(-6.2, -0.35, 0, 6.2, 0.35, 3.2, "wood", bev, bs)
    m.box(-5.7, -0.4, 0.32, 5.7, -0.3, 2.83, "red_deep")
    n = m.pick(1, 3, 6, 12)
    lower = [(-7.0, 4.0), (-6.45, 3.5), (-5.6, 3.14)] if lod == 0 else \
        [(-7.0, 4.0)] + [(-6.6 + 1.4 * i / n, 3.12 + 0.43 * (1 - i / n) ** 2) for i in range(n + 1)]
    upper = [(-6.3, 3.85), (-4.6, 3.66), (0, 3.98)] if lod else [(-6.3, 3.85), (0, 3.98)]
    if lod >= 2:
        upper = [(-6.3, 3.86), (-5.4, 3.72), (-4.2, 3.66), (-2.8, 3.72), (-1.4, 3.85), (0, 3.98)]
    mirror = lambda pts: [(-x, z) for x, z in pts[::-1]]
    roof = lower + mirror(lower) + [(-x, z) for x, z in upper[:-1]] + upper[::-1]
    m.add(g_prism(roof, -0.68, 0.68, "xz"), "charcoal")
    ridge = [(-6.95, 3.96), (-6.3, 3.88)] + upper[1:] + mirror(upper[:-1])[:-1] + [(6.3, 3.88), (6.95, 3.96)]
    for y in m.pick([-0.61], [-0.61, 0.61], [-0.61, 0.61], [-0.61, 0.61]):
        m.add(g_tube([(x, y, z) for x, z in ridge], 0.09, m.pick(4, 5, 8, 10), up=(0, 1, 0)), "gold")
    m.add(g_lathe([(0.3, 3.9), (0.16, 4.05), (0, 4.2)], m.pick(4, 6, 12, 20)), "gold")
    # glowing frame
    for z0, z1 in ((0.1, 0.3), (2.86, 3.06)):
        m.box(-6.0, -0.47, z0, 6.0, -0.3, z1, "gold_glow", m.pick(0, 0, .04, .05), m.pick(0, 0, 1, 2))
    for s in (-1, 1):
        m.box(s * 5.885 - 0.1, -0.46, 0.2, s * 5.885 + 0.1, -0.3, 2.96, "gold_glow",
              m.pick(0, 0, .04, .05), m.pick(0, 0, 1, 2))
        # glowing border bars
        for z, x0, x1 in ((2.25, 2.2, 5.2), (1.55, 2.6, 4.9), (0.85, 2.2, 5.2)):
            if lod == 0 and z == 1.55:
                continue
            a, b = sorted((s * x0, s * x1))
            m.box(a, -0.5, z - 0.09, b, -0.36, z + 0.09, "glow" if z == 1.55 else "gold_glow")
            if lod:
                for x in (a, b):
                    _ball(m, (x, -0.43, z), 0.15, "glow", m.pick(0, 5, 8, 10), m.pick(0, 3, 4, 6))
    # embossed hot-pot cauldron
    seg = m.pick(8, 12, 24, 32)
    bowl = m.pick([(0.6, 0.85), (1.3, 1.55), (1.15, 1.7)],
                  [(0.55, 0.85), (1.05, 1.02), (1.32, 1.4), (1.3, 1.7)],
                  [(0.55, 0.85), (0.9, 0.92), (1.18, 1.12), (1.32, 1.38), (1.34, 1.55), (1.26, 1.7)],
                  [(0.55, 0.85), (0.82, 0.88), (1.03, 0.98), (1.19, 1.13), (1.3, 1.31), (1.34, 1.48),
                   (1.31, 1.62), (1.26, 1.7)])
    m.add(g_lathe(bowl, seg, (0, -0.4, 0), sy=0.21), "gold")
    if lod:
        m.add(g_lathe([(1.42, 1.66), (1.45, 1.76), (1.36, 1.84)], seg, (0, -0.4, 0), sy=0.205), "red_bright")
    m.add(g_lathe([(0.42, 1.8), (0.27, 2.2), (0.2, 2.5), (0.3, 2.62)], m.pick(4, 8, 16, 24),
                  (0, -0.42, 0), sy=0.55), "gold")
    for s in (-1, 1):
        if lod == 0:
            m.box(s * 1.45 - 0.22, -0.62, 1.4, s * 1.45 + 0.22, -0.36, 1.62, "gold")
        else:
            m.add(g_hoop(s * 1.45, -0.54, 1.48, 0.17, 0.32, 0.085, m.pick(0, 8, 16, 24)), "gold")
        if lod:
            m.add(g_rod((s * 0.45, -0.52, 0.93), (s * 0.68, -0.52, 0.36), 0.14, m.pick(0, 6, 10, 14),
                        r2=0.09), "gold")
    for x, h in m.pick([(0, 0.7)], [(-0.3, 0.55), (0, 0.72), (0.3, 0.55)],
                       [(-0.36, 0.5), (-0.14, 0.66), (0.1, 0.74), (0.34, 0.52)],
                       [(-0.4, 0.46), (-0.22, 0.62), (0, 0.76), (0.22, 0.6), (0.4, 0.45)]):
        k = m.pick(1, 2, 5, 8)
        pts = [(x - 0.17, 0.42)] + [(x - 0.17 * (1 - (i / k) ** 1.6), 0.42 + h * i / k) for i in range(1, k)]
        pts += [(x, 0.42 + h)] + [(x + 0.17 * (1 - (i / k) ** 1.6), 0.42 + h * i / k) for i in range(k - 1, 0, -1)]
        pts += [(x + 0.17, 0.42)]
        m.add(g_prism(pts, -0.57 - 0.012 * abs(x), -0.37, "xz"), "glow")
    if lod >= 2:
        for x0 in (-0.55, 0.55):                  # steam curls
            path = [(x0 * (0.95 + 0.0 * j) + 0.2 * sin(j / 12 * 2.6 * pi) * (1 if x0 > 0 else -1),
                     -0.46, 1.8 + 1.02 * j / 12) for j in range(13)]
            m.add(g_tube(path, [0.085 - 0.055 * j / 12 for j in range(13)], m.pick(0, 0, 6, 10),
                         up=(0, 1, 0)), "cream")
        for i in range(m.pick(0, 0, 25, 39)):       # roof tile ribs
            x = -5.9 + 11.8 * i / (m.pick(1, 1, 25, 39) - 1)
            top = 3.66 + 0.32 * max(0, 1 - abs(x) / 4.2) ** 1.3 + (0.12 if abs(x) > 4.6 else 0) * (abs(x) - 4.6)
            for y in (-0.66, 0.66):
                m.add(g_rod((x, 0.93 * y, 3.14), (x, 0.9 * y, top), 0.07, m.pick(0, 0, 4, 8)), "stone_dark")
        for s in (-1, 1):
            m.add(g_hoop(s * 4.05 if False else s * 1.95, -0.42, 1.55, 0.2, 0.3, 0.05, m.pick(0, 0, 20, 32)), "gold")
    if lod == 3:
        for i in range(30):
            x = -5.55 + 11.1 * i / 29
            for z in (0.2, 2.96):
                _ball(m, (x, -0.48, z), 0.085, "cream", 6, 4)
        for i in range(8):
            z = 0.55 + 2.08 * i / 7
            for x in (-5.9, 5.9):
                _ball(m, (x, -0.48, z), 0.085, "cream", 6, 4)
        for s in (-1, 1):
            for y in (-0.66, 0.66):
                curl = []
                for j in range(17):
                    t = j / 16
                    ang, rr = 3.0 * pi * t, 0.26 * (1 - 0.7 * t)
                    curl.append((s * (6.68 - rr * cos(ang) * 0.9), y * 0.95, 3.72 + rr * sin(ang)))
                m.add(g_tube(curl, 0.05, 6, up=(0, 1, 0)), "gold")
            greek_key(m, (min(s * 2.2, s * 5.4), 0.42), (1, 0), (0, 1), 7, 3.2 / 7, 0.24, 0.045,
                      -0.45, -0.38, "gold", KEY_FULL, plane="xz")
            greek_key(m, (min(s * 2.2, s * 5.4), 2.45), (1, 0), (0, 1), 7, 3.2 / 7, 0.24, 0.045,
                      -0.45, -0.38, "gold", KEY_FULL, plane="xz")


def opera_banner(m):
    lod = m.lod
    nx, nz = m.pick(2, 4, 10, 20), m.pick(1, 3, 8, 20)
    wave = lambda x, z: (0.0 if lod < 2 else 0.035 * sin(2 * pi * x / 1.25) * sin(pi * (z - 1.2) / 5.55))

    def sheet(x0, x1, z0, z1, y0, y1, color, cx=None, cz=None):
        kx, kz = max(1, cx or nx), max(1, cz or nz)
        rings = []
        for j in range(kz + 1):
            z = z0 + (z1 - z0) * j / kz
            xs = [x0 + (x1 - x0) * i / kx for i in range(kx + 1)]
            rings.append([(x, y0 + wave(x, z), z) for x in xs]
                         + [(x, y1 + wave(x, z), z) for x in xs[::-1]])
        m.add(g_loft(rings), color)

    sheet(-1.25, 1.25, 1.2, 6.75, -0.035, 0.035, "red")
    seg = m.pick(8, 8, 16, 24)
    for z in (1.2, 6.75):
        m.add(g_rod((-1.5, 0, z), (1.5, 0, z), 0.11, seg), "wood")
        for s in (-1, 1):
            m.add(g_rod((s * 1.42, 0, z), (s * 1.6, 0, z), 0.2, seg), "gold")
    for s in (-1, 1):
        m.add(g_rod((s * 1.3, 0, 6.8), (0, 0, 7.4), 0.028, m.pick(3, 4, 6, 8)), "gold")
    if lod == 0:
        m.box(-0.07, -0.05, 7.33, 0.07, 0.05, 7.5, "gold")
    else:
        m.add(g_hoop(0, 0, 7.4, 0.05, 0.1, 0.04, m.pick(0, 8, 14, 24)), "gold")
    if lod:
        for x in (-1.1, 1.1):
            sheet(x - 0.06, x + 0.06, 1.3, 6.65, -0.065, -0.02, "gold", cx=1)
        for z in (1.45, 6.4):
            sheet(-1.1, 1.1, z, z + 0.1, -0.07, -0.022, "gold", cz=1)
    cn = m.pick(8, 14, 32, 60)
    for x, z, s in m.pick([(0, 5.2, .55), (0, 2.5, .55)], [(0, 5.3, .55), (0, 2.4, .55)],
                          [(-.3, 5.55, .45), (.35, 5.05, .36), (.3, 2.65, .45), (-.35, 2.15, .36)],
                          [(-.3, 5.55, .45), (.35, 5.05, .36), (.3, 2.65, .45), (-.35, 2.15, .36),
                           (.55, 5.95, .2), (-.55, 1.85, .2)]):
        m.add(g_prism(cloud_poly(x, z, s, 0, cn), -0.095, -0.005, "xz"), "gold")
        if lod == 3:
            path = []
            for j in range(21):
                t = j / 20
                ang, rr = 3.4 * pi * t, s * 0.42 * (1 - 0.72 * t)
                path.append((x + rr * cos(ang), -0.1, z + rr * sin(ang) * 0.8))
            m.add(g_tube(path, 0.022, 5, up=(0, 1, 0)), "gold_glow")
    if lod:
        m.add(g_hoop(0, -0.05, 3.92, 0.55, 0.68, 0.045, m.pick(0, 12, 28, 48)), "gold")
        m.add(g_prism([(0, 3.5), (0.42, 3.92), (0, 4.34), (-0.42, 3.92)], -0.1, -0.02, "xz"), "gold")
    if lod >= 2:
        m.add(g_hoop(0, -0.05, 3.92, 0.74, 0.79, 0.035, m.pick(0, 0, 28, 48)), "gold")
        m.add(g_prism([(0, 3.72), (0.2, 3.92), (0, 4.12), (-0.2, 3.92)], -0.13, -0.08, "xz"), "red_bright")
    n = m.pick(3, 5, 5, 5)
    for i in range(n):
        x = -1.0 + 2.0 * i / (n - 1)
        tassel(m, x, 0, 1.16, 1.16, 0.15)
    if lod >= 2:                                  # braided fringe between tassels
        count = m.pick(0, 0, 16, 24)
        for i in range(count):
            x = -1.2 + 2.4 * i / (count - 1)
            if lod == 2:
                m.add(g_rod((x, 0, 1.18), (x, 0, 0.76), 0.022, 4), "gold")
            else:
                for ph in (0, pi):
                    path = [(x + 0.022 * cos(ph + 4 * pi * j / 8), 0.022 * sin(ph + 4 * pi * j / 8),
                             1.18 - 0.46 * j / 8) for j in range(9)]
                    m.add(g_tube(path, 0.018, 4, up=(1, 0, 0)), "gold")
                _ball(m, (x, 0, 0.72), 0.042, "gold", 6, 4)
    if lod == 3:
        for x in (-0.92, 0.92):
            for k in range(16):
                z = 1.75 + 4.5 * k / 15
                sheet(x - 0.07, x + 0.07, z, z + 0.07, -0.062, -0.025, "gold_glow", cx=1, cz=1)


def fu_lion(m):
    lod = m.lod
    bev, bs = m.pick(0, 0, .07, .08), m.pick(0, 0, 1, 2)
    m.box(-1.5, -2.1, 0, 1.5, 2.1, 0.36, "stone_dark", bev, bs)
    m.box(-1.28, -1.88, 0.3, 1.28, 1.88, 1.34, "stone", bev, bs)
    m.box(-1.45, -2.05, 1.28, 1.45, 2.05, 1.62, "stone", bev, bs)
    m.box(-1.47, -2.07, 1.4, 1.47, 2.07, 1.5, "gold")
    if lod:
        m.add(g_prism([(0, 0.44), (0.62, 0.84), (0, 1.24), (-0.62, 0.84)], -1.95, -1.84, "xz"), "gold")
        m.add(g_prism([(-0.66, 1.34), (0.66, 1.34), (0, 0.62)], -2.085, -1.98, "xz"), "red")
    seg = m.pick(6, 8, 12, 20)
    rg = m.pick(3, 4, 7, 11)
    E = lambda c, r, col, s=None, g=None: m.add(g_ellipsoid(c, r, s or seg, g or rg), col)
    E((0, 0.72, 2.38), (1.05, 0.98, 0.86), "stone")             # haunches
    E((0, 0.05, 2.68), (0.84, 0.95, 1.0), "stone")              # torso
    E((0, -0.72, 3.78), (0.84, 0.74, 0.74), "stone")            # head
    if lod:
        E((0, -0.45, 2.85), (0.8, 0.66, 0.86), "stone")         # chest
        E((0, -1.32, 3.55), (0.54, 0.4, 0.32), "marble")        # muzzle
    else:
        m.box(-0.45, -1.68, 3.3, 0.45, -1.2, 3.74, "marble")
        E((0, -0.45, 3.74), (0.98, 0.36, 0.95), "stone_dark")   # mane disc
    for s in (-1, 1):
        m.add(g_rod((s * 0.48, -0.82, 2.8), (s * 0.55, -1.22, 1.68), 0.3, m.pick(6, 8, 14, 22),
                    r2=0.25), "stone")
        m.add(g_cyl(s * 0.6, -0.55 + 0.0, 4.2, 4.62, 0.22, m.pick(4, 6, 12, 18), r2=0.04), "stone")
        if lod:
            ps, pr = m.pick(0, 8, 8, 14), m.pick(0, 4, 5, 8)
            E((s * 0.55, -1.38, 1.76), (0.36, 0.46, 0.22), "stone", ps, pr)
            if lod >= 2:
                E((s * 0.9, 0.1, 1.82), (0.34, 0.56, 0.27), "stone", ps, pr)
            E((s * 0.88, 0.74, 2.15), (0.34, 0.62, 0.55), "stone", ps, pr)
            _ball(m, (s * 0.31, -1.36, 3.98), 0.15, "gold", m.pick(0, 6, 8, 12), m.pick(0, 3, 5, 8))
            _ball(m, (s * 0.31, -1.49, 3.98), 0.065, "charcoal", m.pick(0, 5, 8, 10), m.pick(0, 3, 4, 6))
        else:
            m.box(s * 0.31 - 0.11, -1.47, 3.83, s * 0.31 + 0.11, -0.95, 4.05, "gold")
    # embroidered ball under the right paw
    _ball(m, (0.55, -1.48, 1.95), 0.38, "gold", m.pick(6, 8, 14, 24), m.pick(3, 4, 8, 14))
    if lod:
        _ball(m, (0, -1.68, 3.7), (0.22, 0.12, 0.13), "gold", m.pick(0, 6, 8, 14), m.pick(0, 3, 5, 9))
        m.box(-0.34, -1.71, 3.34, 0.34, -1.55, 3.43, "red_deep", m.pick(0, 0, .025, .025), 1)
        m.add(g_torus((0, -0.62, 3.05), 0.66, 0.09, seg, m.pick(0, 3, 6, 10)), "gold")
    tail = [(0, 1.45, 2.1), (0, 1.82, 2.55), (0, 1.8, 3.15), (0, 1.45, 3.5), (0, 1.3, 3.85)]
    m.add(g_tube(tail, [0.24, 0.22, 0.2, 0.17, 0.08], m.pick(4, 5, 8, 14), up=(1, 0, 0)), "stone")
    E((0, 1.42, 3.66), (0.24, 0.26, 0.4), "gold", m.pick(4, 6, 8, 14), m.pick(2, 3, 5, 8))
    m.add(g_lathe([(0.3, 4.36), (0.16, 4.62), (0, 4.8)], m.pick(4, 8, 14, 22), (0, -0.66, 0)), "gold")
    # mane curls ringing the face
    rows = m.pick([], [(7, 0.3, -0.62)], [(9, 0.27, -0.82), (7, 0.34, -0.38)],
                  [(13, 0.21, -0.97), (11, 0.27, -0.66), (11, 0.29, -0.3)])
    for ri, (n, r, y) in enumerate(rows):
        for i in range(n):
            a = -0.34 * pi + 1.68 * pi * i / (n - 1)
            rad = 0.84 - 0.05 * ri if y > -0.8 else 0.72
            x, z = rad * cos(a), 3.72 + (rad - 0.04) * sin(a)
            col = "gold" if (i + ri) % 3 == 0 else "stone_dark"
            _ball(m, (x, y, z), r * m.pick(1, 1, 0.95, 0.92), col, m.pick(0, 6, 8, 8), m.pick(0, 3, 4, 5))
            if lod == 3 and ri == 0:
                m.add(g_hoop(x, y - r * 0.82, z, r * 0.34, r * 0.52, r * 0.18, 10), "stone")
    if lod >= 2:
        for s in (-1, 1):
            brow = [(s * 0.06, -1.38, 4.16), (s * 0.3, -1.45, 4.27), (s * 0.55, -1.3, 4.22), (s * 0.66, -1.12, 4.34)]
            m.add(g_tube(brow, [0.1, 0.12, 0.09, 0.02], m.pick(0, 0, 6, 10)), "gold")
            for k in (-1, 0, 1) if lod == 3 else ():
                E((s * 0.55 + k * 0.19, -1.74, 1.68), (0.11, 0.16, 0.12), "stone", 8, 5)
                E((s * 0.9 + k * 0.18, -0.38, 1.73), (0.11, 0.16, 0.12), "stone", 8, 5)
            m.add(g_lathe([(0.075, 3.14), (0.0, 3.4)], m.pick(0, 0, 8, 12), (s * 0.24, -1.6, 0)), "cream")
            m.add(g_hoop(s * 0.6, -0.72, 4.38, 0.05, 0.11, 0.05, m.pick(0, 0, 12, 18)), "red")
        _ball(m, (0, -1.25, 2.98), 0.2, "gold", m.pick(0, 0, 8, 14), m.pick(0, 0, 5, 9))
        m.add(g_torus((0.55, -1.48, 1.95), 0.37, 0.04, m.pick(0, 0, 16, 24), m.pick(0, 0, 4, 6)), "red")
        if lod == 3:
            m.add(g_torus((0.55, -1.48, 1.95), 0.37, 0.04, m.pick(0, 0, 16, 24), m.pick(0, 0, 4, 6), axis="x"), "red")
        for y in (-2.08, 2.08):
            m.box(-1.35, y - 0.015, 0.1, 1.35, y + 0.015, 0.22, "gold")
        for s in (-1, 1) if lod == 3 else ():
            greek_key(m, (-1.62, 0.52), (1, 0), (0, 1), 7, 3.24 / 7, 0.62, 0.065,
                      *sorted((s * 1.26, s * 1.335)), "gold", KEY_FULL, plane="yz")
    if lod == 3:
        for k in range(22):
            x = -1.32 + 2.64 * k / 21
            for y in (-2.0, 2.0):
                m.add(g_prism([(x - 0.055, 1.62), (x + 0.055, 1.62), (x, 1.76)], y - 0.04, y + 0.04, "xz"), "gold")
        for i in range(5):
            a = -0.5 + 0.25 * i
            for s in (-1, 1):
                wh = [(s * (0.34 + 0.34 * t), -1.55 + 0.25 * t, 3.55 + a * 0.45 * t - 0.12 * t * t)
                      for t in [j / 5 for j in range(6)]]
                m.add(g_tube(wh, [0.04, 0.038, 0.033, 0.027, 0.02, 0.008], 6), "marble")


# ------------------------------------------------------------- rooftop -------
def koi_pond(m):
    lod = m.lod
    nc = m.pick(1, 3, 4, 8)
    path = rrect(7.0, 5.0, 1.8, nc)
    prof = m.pick([(-1.15, 0), (0, 0), (0, 0.55), (-0.45, 0.55), (-0.45, 1.05), (-1.15, 1.05)],
                  [(-1.15, 0), (0, 0), (0, 0.55), (-0.45, 0.55), (-0.45, 1.05), (-1.15, 1.05)],
                  [(-1.15, 0), (-0.06, 0), (0, 0.08), (0, 0.48), (-0.08, 0.56), (-0.45, 0.56),
                   (-0.45, 0.98), (-0.55, 1.07), (-1.08, 1.07), (-1.15, 0.99)],
                  [(-1.15, 0), (-0.06, 0), (0, 0.08), (0, 0.44), (-0.03, 0.52), (-0.1, 0.56),
                   (-0.4, 0.56), (-0.45, 0.62), (-0.45, 0.94), (-0.49, 1.03), (-0.58, 1.07),
                   (-1.04, 1.07), (-1.12, 1.03), (-1.15, 0.94)])
    V, F = g_ringsweep(path, prof)
    cols = []
    npr = len(prof)
    for f in F:
        z = sum(V[i][2] for i in f) / len(f)
        cols.append("marble" if z > 0.95 else "stone")
    m.add((V, F), cols)
    m.add(g_prism(rrect(6.0, 4.0, 0.9, nc), 0, 0.8), "water")
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 5.9, sy * 3.9
            seg = m.pick(4, 6, 10, 20)
            post = m.pick([(0.42, 0.95), (0.3, 1.8)],
                          [(0.42, 0.95), (0.28, 1.5), (0.34, 1.58), (0, 1.8)],
                          [(0.46, 0.95), (0.34, 1.1), (0.26, 1.45), (0.4, 1.53), (0.3, 1.66), (0, 1.8)],
                          [(0.48, 0.95), (0.46, 1.04), (0.32, 1.1), (0.25, 1.42), (0.33, 1.47),
                           (0.42, 1.53), (0.34, 1.6), (0.18, 1.7), (0, 1.8)])
            m.add(g_lathe(post, seg, (x, y, 0)), "stone_dark")
            if lod >= 2:
                m.add(g_cyl(x, y, 1.45, 1.56, 0.43, seg), "gold")
    # lily pads and lotus
    pads = [(-3.6, 1.9, .85), (3.3, -1.9, .95), (-2.4, -2.4, .65), (2.0, 2.3, .7), (4.1, 0.9, .55),
            (-4.5, -0.7, .6), (0.4, -2.6, .5), (-0.9, 2.7, .55), (4.3, 2.2, .45)]
    for i, (x, y, r) in enumerate(pads[: m.pick(2, 4, 7, 9)]):
        k = m.pick(5, 9, 13, 28)
        a0 = i * 1.7
        poly = [(x, y)] + [(x + r * cos(a0 + 0.35 + (2 * pi - 0.7) * j / k),
                            y + r * sin(a0 + 0.35 + (2 * pi - 0.7) * j / k)) for j in range(k + 1)]
        m.add(g_prism(poly, 0.76, 0.85 + 0.002 * i), "jade" if i % 2 == 0 else "green")
    if lod:
        for x, y in [(-3.6, 1.9), (3.3, -1.9), (2.0, 2.3), (-4.5, -0.7)][: m.pick(0, 2, 3, 4)]:
            layers = m.pick([], [(5, 0.42, 0.34, "red_bright")],
                            [(6, 0.5, 0.3, "red_bright"), (4, 0.32, 0.45, "cream")],
                            [(12, 0.55, 0.24, "red_bright"), (10, 0.4, 0.42, "red_bright"),
                             (8, 0.26, 0.52, "cream")])
            for li, (n, rad, rise, col) in enumerate(layers):
                for k in range(n):
                    a = 2 * pi * (k + 0.5 * li) / n
                    c, s = cos(a), sin(a)
                    pts = [(x + (0.04 + 0.017 * li) * c, y + (0.04 + 0.017 * li) * s, 0.82 + 0.004 * li), (x + rad * 0.65 * c, y + rad * 0.65 * s, 0.86 + rise * 0.45),
                           (x + rad * c, y + rad * s, 0.86 + rise)]
                    m.add(g_tube(pts, [0.06, 0.13, 0.012], m.pick(0, 4, 4, 4), flat=0.4, up=(-s, c, 0)), col)
            _ball(m, (x, y, 0.94), 0.11, "gold_glow", m.pick(0, 6, 8, 14), m.pick(0, 4, 4, 8))
    # five koi
    fish = [(-2.2, 0.4, 0.4, "orange", "cream"), (1.4, -0.5, 2.8, "cream", "orange"),
            (-0.3, 1.4, -0.3, "orange", "orange"), (2.7, 0.9, -1.9, "orange", "cream"),
            (-1.3, -1.3, 1.1, "cream", "orange")]
    for fi, (x, y, head, body, patch) in enumerate(fish):
        M = Matrix.Translation((x, y, 0.8)) @ Matrix.Rotation(head, 4, "Z")
        ns = m.pick(3, 4, 8, 14)
        sides = m.pick(3, 6, 8, 14)
        rings = []
        for i in range(ns):
            s = i / (ns - 1)
            u = 0.8 - 1.5 * s
            w = 0.05 + 0.29 * sin(pi * min(1, s * 0.93 + 0.06)) ** 0.8 * (1 - 0.45 * s)
            bend = 0.12 * sin(2.6 * s) * (-1) ** fi
            rings.append([(u, bend + w * cos(2 * pi * j / sides), w * 0.62 * sin(2 * pi * j / sides))
                          for j in range(sides)])
        V, F = g_loft(rings)
        cols = []
        for f in F:
            u = sum(V[i][0] for i in f) / len(f)
            cols.append(patch if (0.3 < u < 0.62 or -0.3 < u < -0.02) and lod else body)
        m.add(xform((V, F), M), cols)
        tb = 0.12 * sin(2.6) * (-1) ** fi
        tail = [(-0.62, tb), (-1.18, tb + 0.34), (-0.98, tb), (-1.18, tb - 0.34)]
        m.add(xform(g_prism(tail, -0.02, 0.05), M), patch if lod else body)
        if lod >= 2:
            for s in (-1, 1):
                m.add(xform(g_prism([(0.28, s * 0.22), (-0.14, s * 0.52), (-0.08, s * 0.2)], -0.02, 0.02), M), patch)
                m.add(xform(g_ellipsoid((0.6, s * 0.13, 0.1), (0.05, 0.05, 0.05), 6, 3), M), "charcoal")
            m.add(xform(g_prism([(0.3, 0.1), (-0.35, 0.3), (-0.3, 0.1)], -0.02, 0.035), Matrix.Translation((0, 0, 0.16 + 0)) if False else M @ Matrix.Translation((0, 0, 0.1)) @ Matrix.Rotation(pi / 2, 4, "X") @ Matrix.Translation((0, -0.1, 0))), body)
        if lod == 3:
            for i in range(5):
                for s in (-1, 0, 1):
                    u = 0.3 - 0.17 * i
                    q = (0.8 - u) / 1.5
                    w = 0.05 + 0.29 * sin(pi * min(1, q * 0.93 + 0.06)) ** 0.8 * (1 - 0.45 * q)
                    v = s * w * 0.45
                    zz = 0.62 * w * sqrt(1 - (v / w) ** 2) - 0.012
                    bend = 0.12 * sin(2.6 * q) * (-1) ** fi
                    m.add(xform(g_ellipsoid((u, bend + v, zz), (0.09, 0.06, 0.022), 6, 3), M),
                          patch if (i + s) % 2 else body)
    if lod >= 2:
        rng = Random(7)
        spots = [(-6.1, 1.2), (-6.0, -1.6), (6.05, -0.9), (6.1, 1.5), (-3.2, 4.1), (2.6, 4.05),
                 (-1.0, -4.15), (3.9, -4.05), (0.6, 4.15), (-4.3, -4.0), (5.7, 2.9), (-5.7, -2.9),
                 (1.6, -4.2), (-2.0, 4.2)]
        for x, y in spots[: m.pick(0, 0, 6, 14)]:
            rx, ry, rz = rng.uniform(.3, .55), rng.uniform(.28, .46), rng.uniform(.2, .34)
            seg, rg = m.pick(0, 0, 7, 10), m.pick(0, 0, 4, 6)
            V, F = g_ellipsoid((x, y, 1.1), (rx, ry, rz), seg, rg)
            V = [(x + (vx - x) * k, y + (vy - y) * k, 1.1 + (vz - 1.1) * k)
                 for (vx, vy, vz), k in zip(V, [rng.uniform(0.82, 1.16) for _ in V])]
            m.add((V, F), "stone_dark" if rng.random() < 0.5 else "stone")
        # stone lantern on the back-left coping
        lx, ly = -4.6, 4.35
        seg = m.pick(0, 0, 8, 16)
        m.add(g_cyl(lx, ly, 1.0, 1.14, 0.34, seg), "stone")
        m.add(g_cyl(lx, ly, 1.1, 1.3, 0.14, seg), "stone")
        m.add(g_cyl(lx, ly, 1.27, 1.34, 0.3, seg), "stone")
        m.add(g_cyl(lx, ly, 1.32, 1.56, 0.18, 4, phase=pi / 4), "glow")
        for a in (0, 1, 2, 3):
            px, py = lx + 0.17 * cos(a * pi / 2), ly + 0.17 * sin(a * pi / 2)
            m.box(px - 0.035, py - 0.035, 1.3, px + 0.035, py + 0.035, 1.58, "stone")
        m.add(g_lathe([(0.42, 1.54), (0.2, 1.68), (0.08, 1.72), (0, 1.8)], seg, (lx, ly, 0)), "stone_dark")


def koi_bridge(m):
    lod = m.lod
    zt = lambda x: 0.35 + 1.55 * (1 - (x / 6.0) ** 2)
    n = m.pick(6, 10, 18, 30)
    xs = [-6 + 12 * i / n for i in range(n + 1)]
    deck = [(x, zt(x)) for x in xs] + [(x, max(0.0, zt(x) - 0.42)) for x in xs[::-1]]
    m.add(g_prism(deck, -1.9, 1.9, "xz"), "red")
    for s in (-1, 1):                                   # gold fascia lines
        if lod:
            band = [(x, zt(x) - 0.1) for x in xs] + [(x, max(0.0, zt(x) - 0.22)) for x in xs[::-1]]
            y0, y1 = sorted((s * 1.87, s * 1.96))
            band = [(x * 0.999, z) for x, z in band]
            m.add(g_prism(band, y0, y1, "xz"), "gold")
    if lod:
        k = m.pick(0, 14, 24, 36)
        for i in range(k):
            x = -5.45 + 10.9 * i / (k - 1)
            slope = -2 * 1.55 * x / 36
            d = Vector((1, 0, slope)).normalized()
            c = Vector((x, 0, zt(x) + 0.0))
            half = 11.4 / (k - 1) * 0.4
            m.add(g_bar(c - d * half, c + d * half, 0.09, 3.6, (0, 1, 0)), "wood")
    posts = m.pick([-5.75, 0, 5.75], [-5.75, -2.9, 0, 2.9, 5.75],
                   [-5.75, -3.85, -1.93, 0, 1.93, 3.85, 5.75], [-5.75, -3.85, -1.93, 0, 1.93, 3.85, 5.75])
    bev, bs = m.pick(0, 0, 0, .035), m.pick(0, 0, 0, 1)
    for s in (-1, 1):
        y = s * 1.95
        for x in posts:
            ph = m.pick(0.15, 0.15, 0.13, 0.13)
            m.box(x - ph, y - ph, max(0.0, zt(x) - 0.4), x + ph, y + ph, zt(x) + 1.48, "red_bright", bev, bs)
            if lod == 0:
                m.add(g_lathe([(0.15, zt(x) + 1.46), (0, zt(x) + 1.7)], 4, (x, y, 0), phase=pi / 4), "gold")
            elif lod == 1:
                m.add(g_lathe([(0.15, zt(x) + 1.46), (0.15, zt(x) + 1.57), (0, zt(x) + 1.7)], 6, (x, y, 0)), "gold")
            else:
                seg = m.pick(0, 0, 8, 12)
                m.add(g_lathe([(0.15, zt(x) + 1.46), (0.15, zt(x) + 1.52), (0.07, zt(x) + 1.56),
                               (0.15, zt(x) + 1.63), (0.1, zt(x) + 1.68), (0, zt(x) + 1.7)], seg, (x, y, 0)), "gold")
        for h, r, col in ((1.28, 0.11, "red_bright"), (0.62, 0.065, "red_bright"))[: m.pick(1, 2, 2, 2)]:
            path = [(x, y, zt(x) + h) for x in [-5.75 + 11.5 * i / n for i in range(n + 1)]]
            m.add(g_tube(path, r, m.pick(4, 4, 6, 8), up=(0, 1, 0)), col)
        if lod >= 2:
            if lod == 3:
                path = [(x, y, zt(x) + 1.4) for x in [-5.75 + 11.5 * i / n for i in range(n + 1)]]
                m.add(g_tube(path, 0.035, 6, up=(0, 1, 0)), "gold")
            for a, b in zip(posts, posts[1:]):
                cnt = m.pick(0, 0, 2, 4)
                for i in range(cnt):
                    x = a + (b - a) * (i + 1) / (cnt + 1)
                    m.box(x - 0.045, y - 0.045, zt(x) + 0.55, x + 0.045, y + 0.045, zt(x) + 1.3, "gold")
                if lod == 3:
                    m.add(g_hoop((a + b) / 2, y, zt((a + b) / 2) + 0.32, 0.17, 0.25, 0.04, 18), "gold")
        if lod == 3:
            for x in posts:
                for dz in (0.12, 1.12):
                    m.box(x - 0.15, y - 0.15, zt(x) + dz, x + 0.15, y + 0.15, zt(x) + dz + 0.09, "gold", .025, 1)
            for i in range(26):
                x = -5.4 + 10.8 * i / 25
                _ball(m, (x, s * 1.95, zt(x) - 0.16), 0.065, "gold_glow", 6, 3)
    if lod >= 2:                                        # arched rib below deck
        for y in (-1.2, 0, 1.2):
            path = [(x, y, max(0.09, zt(x) - 0.46)) for x in [-5.3 + 10.6 * i / n for i in range(n + 1)]]
            m.add(g_tube(path, 0.09, m.pick(0, 0, 4, 8), up=(0, 1, 0)), "wood")


def pagoda_gazebo(m):
    lod = m.lod
    bev, bs = m.pick(0, .08, .08, .09), m.pick(0, 1, 1, 2)
    m.box(-6.0, -6.0, 0, 6.0, 6.0, 0.55, "stone", bev, bs)
    m.box(-5.55, -5.55, 0.5, 5.55, 5.55, 1.0, "marble", bev, bs)
    m.box(-2.2, -6.5, 0, 2.2, -5.9, 0.33, "stone_dark", bev * 0.6, min(bs, 1))
    P = 4.4
    seg = m.pick(6, 8, 12, 16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * P, sy * P
            m.add(g_cyl(x, y, 1.25 if lod else 0.95, 7.3, 0.36, seg), "red")
            if lod >= 2:
                m.add(g_lathe([(0.62, 0.95), (0.58, 1.18), (0.44, 1.38)], m.pick(0, 0, 8, 16), (x, y, 0)), "stone_dark")
            elif lod:
                m.box(x - 0.55, y - 0.55, 0.95, x + 0.55, y + 0.55, 1.38, "stone_dark")
            if lod:
                for z in (1.45, 6.2)[m.pick(1, 1, 1, 0):]:
                    m.add(g_cyl(x, y, z, z + 0.18, 0.43, seg), "gold")
            else:
                m.box(x - 0.5, y - 0.5, 0.95, x + 0.5, y + 0.5, 1.32, "stone_dark")
    _rect_ring = lambda h, w, z0, z1, col: [
        m.box(-h, -h, z0, h, -h + w, z1, col), m.box(-h, h - w, z0, h, h, z1, col),
        m.box(-h, -h + w * .6, z0 + .004, -h + w, h - w * .6, z1 - .004, col),
        m.box(h - w, -h + w * .6, z0 + .004, h, h - w * .6, z1 - .004, col)]
    if lod:
        _rect_ring(P + 0.24, 0.42, 6.55, 6.95, "red_bright")
    _rect_ring(P + 0.2, 0.4, 7.2 if lod else 6.9, 7.95, "red_deep")
    if lod >= 2:
        _rect_ring(P + 0.28, 0.46, 7.15, 7.34, "gold")
    if lod:
        for M in [Matrix.Rotation(k * pi / 2, 4, "Z") for k in range(4)]:
            sub = Model(lod)
            y = -P
            sub.box(-P, y - 0.08, 5.62, P, y + 0.08, 5.84, "red")
            if lod == 1:
                for x in (-1.5, 1.5):
                    sub.box(x - 0.07, y - 0.06, 5.78, x + 0.07, y + 0.06, 6.62, "gold")
            else:
                for p0, p1, sg in diag_segments(-P + 0.25, 5.8, P - 0.25, 6.6, m.pick(0, 0, 1.3, 0.72)):
                    sub.add(g_bar((p0[0], y, p0[1]), (p1[0], y, p1[1]), 0.07, 0.09 if sg > 0 else 0.075), "gold")
                for x in (-2.2, 0, 2.2):
                    sub.box(x - 0.06, y - 0.07, 5.78, x + 0.06, y + 0.07, 6.62, "red_bright")
                for s in (-1, 1):                     # corner brackets
                    pts = [(s * (P - 0.25), 5.7), (s * (P - 1.35), 5.7), (s * (P - 0.95), 5.45),
                           (s * (P - 0.6), 5.3), (s * (P - 0.45), 4.85), (s * (P - 0.25), 4.6)]
                    sub.add(g_prism(pts, y - 0.07, y + 0.07, "xz"), "gold")
            for V, F, C, g in sub.parts:
                m.parts.append((xform((V, F), M)[0], F, C, g))
    fn = roof_fn(0, 0, 6.75, 0.5, 7.62, 10.45, 0.75, 1.8)
    nu, nv = m.pick(2, 3, 6, 10), m.pick(2, 4, 6, 9)
    pagoda_roof(m, fn, 0.36, nu, nv, "jade", under="red_deep", edge="gold")
    if lod:
        for u in range(4):
            k = m.pick(1, 4, 7, 10)
            pts = [fn(0.975 * j / k, u) for j in range(k + 1)]
            m.add(g_tube([p + Vector((0, 0, 0.04)) for p in pts], 0.15, m.pick(0, 4, 4, 6)), "gold")
    keep = m.lod
    m.lod = m.pick(0, 0, 1, 3)
    finial(m, 0, 0, 10.28, 1.22, 0.55)
    m.lod = keep
    if lod:
        m.add(g_lathe([(0.85, 10.1), (0.55, 10.36), (0.35, 10.5)], m.pick(0, 6, 12, 20)), "gold")
    if lod >= 2:
        for u in range(4):
            tip = fn(0.975, u)
            curl = []
            d = Vector((tip.x, tip.y, 0)).normalized()
            if lod == 3:
                for j in range(10):
                    t = j / 9
                    ang, rr = 2.4 * pi * t, 0.3 * (1 - 0.65 * t)
                    curl.append(tip + d * (-0.28 + rr * sin(ang) * 0.7) + Vector((0, 0, 0.3 - rr * cos(ang))))
                m.add(g_tube(curl, 0.09, 6), "gold")
            hang = fn(0.86, u)
            hx, hy = hang.x * 0.985, hang.y * 0.985
            zt = hang.z - 0.3
            m.add(g_cyl(hx, hy, 6.75, zt, 0.035, m.pick(0, 0, 4, 5)), "gold")
            keep = m.lod
            m.lod = m.pick(0, 0, 1, 3)
            lantern(m, hx, hy, 6.35, 0.48, 0.84, seg=m.pick(0, 0, 10, 12), bands=m.pick(0, 0, 4, 5),
                    ribs=m.pick(0, 0, 0, 6))
            m.lod = keep
            tassel(m, hx, hy, 5.96, 0.85, 0.17, detail=m.pick(0, 0, 1, 2))
        k = m.pick(1, 1, 5, 8)
        path = [fn(0.975, i / k) for i in range(4 * k)]
        m.add(g_tube([p + Vector((0, 0, -0.16)) for p in path], 0.1, m.pick(0, 0, 4, 6), closed=True), "gold")
    if lod == 3:
        for side in range(4):
            for i in range(1, 7):
                u = side + i / 7
                pts = [fn(0.06 + 0.91 * j / 7, u) + Vector((0, 0, 0.03)) for j in range(8)]
                m.add(g_tube(pts, 0.085, 4), "jade")
                if i % 2:
                    _ball(m, tuple(fn(0.975, u) + Vector((0, 0, -0.02))), 0.11, "gold", 6, 3)
    if lod >= 2:                                        # platform railing: sides and back
        for M in [Matrix.Rotation(k * pi / 2, 4, "Z") for k in (1, 2, 3)]:
            sub = Model(lod)
            y = -5.35
            np_ = m.pick(0, 0, 4, 5)
            for i in range(np_):
                x = -4.9 + 9.8 * i / (np_ - 1)
                sub.box(x - 0.09, y - 0.09, 0.95, x + 0.09, y + 0.09, 2.15, "red", m.pick(0, 0, 0, .025), 1)
                if lod == 3:
                    _ball(sub, (x, y, 2.2), 0.12, "gold", 6, 3)
                else:
                    sub.box(x - 0.11, y - 0.11, 2.1, x + 0.11, y + 0.11, 2.3, "gold")
            for z in (1.35, 1.95):
                sub.box(-4.9, y - 0.06, z - 0.06, 4.9, y + 0.06, z + 0.06, "red_bright")
            if lod == 3:
                for i in range(4):
                    x = -3.675 + 2.45 * i
                    sub.add(g_hoop(x, y, 1.65, 0.17, 0.33, 0.035, 8), "gold")
            for V, F, C, g in sub.parts:
                m.parts.append((xform((V, F), M)[0], F, C, g))
