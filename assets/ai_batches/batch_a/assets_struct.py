"""Elevator set and architecture modules."""
from math import cos, sin, pi, sqrt, asin
from mathutils import Vector, Matrix

from hp_lib import *
from hp_motifs import *


def _rect_ring(m, hx, hy, w, z0, z1, color, bev=0.0, seg=1):
    m.box(-hx, -hy, z0, hx, -hy + w, z1, color, bev, seg)
    m.box(-hx, hy - w, z0, hx, hy, z1, color, bev, seg)
    m.box(-hx, -hy + w * 0.6, z0 + 0.004, -hx + w, hy - w * 0.6, z1 - 0.004, color, bev, seg)
    m.box(hx - w, -hy + w * 0.6, z0 + 0.004, hx, hy - w * 0.6, z1 - 0.004, color, bev, seg)


def _rivet(m, x, y, z, r, color="gold"):
    m.add(g_ellipsoid((x, y, z), (r, r, r), m.pick(4, 6, 6, 8), m.pick(2, 3, 3, 4)), color)


# ------------------------------------------------------------------ elevator
def elev_shaft(m):
    lod = m.lod
    bev, bs = m.pick(0, 0, .05, .06), m.pick(0, 0, 1, 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box(sx * 3.51 - 0.23, sy * 3.51 - 0.23, 0, sx * 3.51 + 0.23, sy * 3.51 + 0.23,
                  29.0, "red", bev, bs)
    # base frame, two glowing floor rings, top frame
    _rect_ring(m, 3.75, 3.75, 0.4, 0, 0.42, "gold")
    for z in (14.0, 28.0):
        _rect_ring(m, 3.72, 3.72, 0.4, z - 0.17, z + 0.17, "gold_glow")
        if lod:
            for dz in (-0.27, 0.27):
                _rect_ring(m, 3.75, 3.75, 0.46, z + dz - 0.09, z + dz + 0.09, "gold")
    _rect_ring(m, 3.75, 3.75, 0.46, 28.45, 28.85 if lod == 3 else 29.0, "gold")
    # glass: back and two sides (separate mesh so Studio can set Transparency)
    spans = m.pick([(0.3, 28.7)], [(0.3, 13.9), (14.1, 27.9)],
                   [(0.3, 13.9), (14.1, 27.9), (28.1, 28.6)],
                   [(0.3, 6.9), (7.1, 13.9), (14.1, 20.9), (21.1, 27.9), (28.1, 28.6)])
    for z0, z1 in spans:
        m.box(-3.56, -3.32, z0, -3.48, 3.32, z1, "cyan", group="glass")
        m.box(3.48, -3.32, z0, 3.56, 3.32, z1, "cyan", group="glass")
        m.box(-3.32, 3.48, z0, 3.32, 3.56, z1, "cyan", group="glass")
    if lod:
        for z in (7.0, 21.0):
            m.box(-3.64, -3.32, z - 0.09, -3.44, 3.32, z + 0.09, "gold")
            m.box(3.44, -3.32, z - 0.09, 3.64, 3.32, z + 0.09, "gold")
            m.box(-3.32, 3.44, z - 0.09, 3.32, 3.64, z + 0.09, "gold")
        for z in (0.75, 7.0, 13.3, 14.7, 21.0, 27.3):
            for sx in (-1, 1):
                for sy in (-1, 1):
                    if lod == 1 and z not in (0.75, 13.3, 27.3):
                        continue
                    m.box(sx * 3.5 - 0.25, sy * 3.5 - 0.25, z - 0.16, sx * 3.5 + 0.25,
                          sy * 3.5 + 0.25, z + 0.16, "gold", m.pick(0, 0, .04, .04), m.pick(0, 0, 1, 1))
    if lod >= 2:
        for x in (-1.5, 1.5):                         # cab guide rails
            m.box(x - 0.07, 3.3, 0.2, x + 0.07, 3.5, 28.7, "gold")
        for z0 in (11.9, 25.9):                        # lattice transoms per floor
            z1 = z0 + 1.6
            sp = m.pick(0, 0, 1.0, 0.72)
            for z in (z0, z1):
                m.box(-3.32, 3.42, z - 0.07, 3.32, 3.6, z + 0.07, "red_bright")
                for s in (-1, 1):
                    m.box(s * 3.51 - 0.09, -3.32, z - 0.07, s * 3.51 + 0.09, 3.32, z + 0.07,
                          "red_bright")
            for p0, p1, sg in diag_segments(-3.34, z0, 3.34, z1, sp):
                d = 0.07 if sg > 0 else 0.058
                m.add(g_bar((p0[0], 3.46, p0[1]), (p1[0], 3.46, p1[1]), 0.07, d), "gold")
                for s in (-1, 1):
                    m.add(g_bar((s * 3.5, p0[0], p0[1]), (s * 3.5, p1[0], p1[1]), 0.07, d,
                                (1, 0, 0)), "gold")
        seg = m.pick(0, 0, 16, 28)
        for x in (-3.51, 3.51):                        # medallions on front columns
            for z in (3.5, 10.0, 17.5, 24.0):
                m.add(g_disc_y(x, -3.73, z, 0.21, 0.02, seg), "gold")
                _rivet(m, x, -3.72, z, 0.07, "gold_glow")
    if lod == 3:
        for sx in (-1, 1):
            for sy in (-1, 1):
                for dx in (-0.1, 0.1):                 # fluting strips
                    m.box(sx * 3.51 + dx - 0.025, sy * 3.745 - 0.012, 0.9,
                          sx * 3.51 + dx + 0.025, sy * 3.745 + 0.0 if sy < 0 else 3.75, 28.2, "gold")
                m.add(g_lathe([(0.2, 28.84), (0.12, 28.9), (0.2, 28.94), (0, 29.0)], 20,
                              (sx * 3.51, sy * 3.51, 0)), "gold_glow")
        for z in (14.0, 28.0):
            for i in range(11):
                v = -3.0 + 0.6 * i
                _rivet(m, v, -3.70, z - 0.27, 0.05)
                _rivet(m, v, 3.70, z - 0.27, 0.05)
                _rivet(m, -3.70, v, z - 0.27, 0.05)
                _rivet(m, 3.70, v, z - 0.27, 0.05)
        for z in (13.62, 27.62):                        # corner fretwork brackets
            for sx in (-1, 1):
                for y in (-3.51, 3.51):
                    for k, (w, h) in enumerate(((0.9, 0.0), (0.0, 0.9), (0.55, 0.55))):
                        m.add(g_bar((sx * 3.32, y, z - 0.9 + h * (k == 1)),
                                    (sx * (3.32 - w), y, z - h * (k == 0)), 0.08,
                                    0.08 - 0.008 * k) if k == 2 else
                              g_bar((sx * 3.32, y, z - 0.02 - (0.85 if k == 1 else 0)),
                                    (sx * (3.32 - (0.85 if k == 0 else 0.02)), y, z - 0.02),
                                    0.08, 0.08 - 0.008 * k), "gold")


def elev_doors(m):
    lod = m.lod
    bev, bs = m.pick(0, .03, .03, .03), m.pick(0, 1, 1, 2)
    for s in (-1, 1):
        m.box(s * 2.34 - 0.23, -0.33, 0, s * 2.34 + 0.23, 0.33, 6.3, "red_deep", bev, bs)
        m.box(s * 2.34 - 0.09, -0.37, 0.1, s * 2.34 + 0.09, 0.37, 6.1, "gold")
    m.box(-2.6, -0.4, 6.0, 2.6, 0.4, 6.48, "red", bev, bs)
    m.box(-2.6, -0.4, 0, 2.6, 0.4, 0.14, "charcoal")
    for y in (-0.38, 0.38):
        m.box(-2.5, y - 0.02, 6.14, 2.5, y + 0.02, 6.32, "gold")
    # indicator arch
    n = m.pick(8, 12, 24, 40)

    def arch(a, b, z0):
        return [(a * cos(pi * i / n), z0 + b * sin(pi * i / n)) for i in range(n + 1)]

    m.add(g_prism(arch(1.7, 1.15, 6.45), -0.24, 0.24, "xz"), "red")
    outer, inner = arch(1.72, 1.15, 6.45), arch(1.5, 0.95, 6.45)
    m.add(g_prism(outer + inner[::-1], -0.32, 0.32, "xz"), "gold")
    for i, a in enumerate((pi * 0.74, pi * 0.5, pi * 0.26)):
        x, z = 1.05 * cos(a), 6.55 + 0.62 * sin(a)
        m.add(g_disc_y(x, -0.25, z, 0.13, 0.05, m.pick(6, 8, 14, 24)), "gold_glow")
        if lod >= 2:
            m.add(g_hoop(x, -0.27, z, 0.13, 0.18, 0.04, m.pick(0, 0, 14, 24)), "gold")
    if lod:
        m.add(g_prism([(-0.07, 6.55), (0.07, 6.55), (0.33, 6.98)], -0.34, -0.22, "xz"), "gold")
    # twin doors with split medallion
    for s in (-1, 1):
        x0, x1 = sorted((s * 0.02, s * 2.16))
        m.box(x0, -0.15, 0.1, x1, 0.15, 6.05, "red", bev, bs)
        k = m.pick(5, 9, 18, 32)
        half = lambda r, cz=3.3: [(s * (0.02 + r * sin(pi * i / k)), cz - r * cos(pi * i / k))
                                  for i in range(k + 1)]
        m.add(g_prism(half(1.2), -0.22, -0.13, "xz"), "gold")
        if lod:
            m.add(g_prism(half(0.82), -0.25, -0.2, "xz"), "red_bright")
            m.add(g_prism(half(0.38), -0.28, -0.23, "xz"), "gold")
            for z in (0.45, 5.7):
                m.box(min(s * .18, s * 1.98), -0.2, z - .06, max(s * .18, s * 1.98), -0.12, z + .06, "gold")
            for x in (0.2, 1.96):
                m.box(s * x - 0.05, -0.19, 0.42, s * x + 0.05, -0.12, 5.73, "gold")
            m.add(g_hoop(s * 0.33, -0.33, 2.45, 0.13, 0.2, 0.035, m.pick(0, 8, 16, 28)), "gold")
            m.add(g_rod((s * 0.33, -0.33, 2.66), (s * 0.33, -0.12, 2.66), 0.07, m.pick(0, 6, 10, 16)), "gold")
        if lod >= 2:
            outer = half(1.34)
            m.add(g_prism(outer + half(1.26)[::-1], -0.21, -0.12, "xz"), "gold")
            for y in (0.17,):
                m.add(g_prism(half(1.2), 0.13, y, "xz"), "gold")
            for z0, z1 in ((0.75, 1.75), (4.95, 5.45)):
                m.box(min(s * .42, s * 1.74), -0.19, z0, max(s * .42, s * 1.74), -0.13, z1,
                      "red_deep", .025, 1)
            for i in range(8):
                a = pi * (i + 0.5) / 8
                m.add(g_prism(petal_poly(s * 0.02 if False else 0, 3.3, -pi / 2 + a * s, 0.42, 0.79, 0.27,
                                         m.pick(0, 0, 3, 6)), -0.27, -0.22, "xz"), "gold")
        if lod == 3:
            for col in (0.45, 0.9, 1.35, 1.8):
                for z in (0.95, 1.55, 2.15, 4.45, 5.05, 5.55):
                    _rivet(m, s * col, -0.19, z, 0.085)
            for i in range(14):
                a = pi * (i + 0.5) / 14
                _rivet(m, s * (0.02 + 1.04 * sin(a)), -0.22, 3.3 - 1.04 * cos(a), 0.07, "gold_glow")
            greek_key(m, (min(s * .42, s * 1.74), 5.02), (1, 0), (0, 1), 3, 0.44, 0.3, 0.04,
                      -0.22, -0.17, "gold", KEY_FULL, plane="xz")
    if lod == 3:
        for i in range(17):
            x = -2.4 + 0.3 * i
            _rivet(m, x, -0.36, 6.4, 0.04)
        for i in range(9):
            a = pi * (i + 0.5) / 9
            m.add(g_prism(cloud_poly(1.26 * cos(a), 6.5 + 0.8 * sin(a), 0.11, a - pi / 2, 24),
                          -0.28, -0.22, "xz"), "gold")


def elev_cab(m):
    lod = m.lod
    bev, bs = m.pick(0, 0, .04, .05), m.pick(0, 0, 1, 1)
    m.box(-3.14 if lod else -3.2, -3.14 if lod else -3.2, 0, 3.14 if lod else 3.2, 3.14 if lod else 3.2, 0.45, "red", bev, bs)
    if lod:
        _rect_ring(m, 3.2, 3.2, 0.3, 0.3, 0.52, "gold")
        m.box(-2.9, -2.9, 0.42, 2.9, 2.9, 0.49, "wood")
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box(sx * 2.93 - 0.18, sy * 2.93 - 0.18, 0.3, sx * 2.93 + 0.18, sy * 2.93 + 0.18,
                  6.9, "red", bev, bs)
    walls = [Matrix.Identity(4), Matrix.Rotation(pi / 2, 4, "Z"), Matrix.Rotation(-pi / 2, 4, "Z")]
    for M in walls:                       # back wall template at y = +2.93
        sub = Model(lod)
        sub.box(-2.8, 2.86, 0.45, 2.8, 3.0, 2.2, "red", bev * 0.6, min(bs, 1))
        if lod:
            sub.box(-2.8, 2.82, 2.12, 2.8, 3.04, 2.36, "gold")
        y = 2.93
        if lod == 0:
            sub.add(g_bar((-2.8, y, 2.3), (2.8, y, 6.25), 0.12, 0.1), "gold")
            sub.add(g_bar((-2.8, y, 6.25), (2.8, y, 2.3), 0.12, 0.085), "gold")
        elif lod == 1:
            for x in (-1.4, 0, 1.4):
                sub.box(x - 0.055, y - 0.05, 2.3, x + 0.055, y + 0.05, 6.25, "gold")
            for z in (3.6, 4.95):
                sub.box(-2.8, y - 0.042, z - 0.055, 2.8, y + 0.042, z + 0.055, "gold")
        else:
            for p0, p1, sg in diag_segments(-2.8, 2.3, 2.8, 6.25, m.pick(0, 0, 1.05, 0.74)):
                sub.add(g_bar((p0[0], y, p0[1]), (p1[0], y, p1[1]), 0.08,
                              0.1 if sg > 0 else 0.084), "gold")
            for x in (-2.55, 2.55):
                sub.box(x - 0.07, y - 0.08, 2.3, x + 0.07, y + 0.08, 6.25, "red_bright")
            for z in (2.55, 6.0):
                sub.box(-2.8, y - 0.072, z - 0.07, 2.8, y + 0.072, z + 0.07, "red_bright")
            for x in (0,) if lod == 2 else (-1.5, 0, 1.5):
                sub.box(x - 0.5, 2.83, 0.78, x + 0.5, 2.9, 1.82, "gold")
                sub.box(x - 0.4, 2.8, 0.9, x + 0.4, 2.86, 1.7, "red_deep")
        if lod == 3:
            sub.add(g_hoop(0, y, 4.3, 0.75, 0.92, 0.09, 28), "gold")
            sub.add(g_disc_y(0, y, 4.3, 0.77, 0.04, 28), "amber")
            greek_key(sub, (-2.7, 2.32), (1, 0), (0, 1), 6, 0.9, 0.22, 0.035,
                      y - 0.11, y - 0.06, "gold", KEY_FULL, plane="xz")
            for i in range(12):
                _rivet(sub, -2.62 + 0.476 * i, 2.82, 2.24, 0.06, "gold_glow")
        if lod:
            sub.add(g_rod((-2.8, 2.55 if lod > 1 else 2.85, 2.62), (2.8, 2.55 if lod > 1 else 2.85, 2.62), 0.085, m.pick(0, 4, 8, 12)), "gold")
        if lod > 1:
            for x in (-2.0, 0, 2.0):
                sub.add(g_rod((x, 2.55, 2.62), (x, 2.9, 2.3), 0.05, m.pick(0, 4, 8, 12)), "gold")
        for V, F, C, g in sub.parts:
            m.parts.append((xform((V, F), M)[0], F, C, g))
    # head beam, ceiling and lantern dome
    if lod:
        _rect_ring(m, 3.13, 3.13, 0.4, 6.2, 6.925, "red", bev, min(bs, 1))
        if lod > 1:
            _rect_ring(m, 3.16, 3.16, 0.34, 6.28, 6.42, "gold")
        m.box(-2.85, -2.85, 6.68, 2.85, 2.85, 6.96, "red_deep")
    else:
        m.box(-3.135, -3.135, 6.2, 3.135, 3.135, 6.96, "red_deep")
    seg = m.pick(8, 12, 20, 32)
    nz = m.pick(2, 3, 5, 9)
    dome = [(0, 5.9)] + [(1.35 * sin(pi / 2 * i / nz), 6.75 - 0.85 * cos(pi / 2 * i / nz))
                         for i in range(1, nz + 1)]
    m.add(g_lathe(dome, seg), "gold_glow")
    if lod:
        m.add(g_ring(0, 0, 1.28, 1.52, 6.58, 6.78, seg), "gold")
    if lod >= 2:
        for k in range(m.pick(0, 0, 4, 8)):
            a = 2 * pi * k / m.pick(1, 1, 4, 8)
            path = [(r * cos(a), r * sin(a), z) for r, z in dome[1:]]
            path.insert(0, (0.02 * cos(a), 0.02 * sin(a), 5.9))
            m.add(g_tube(path, 0.035, m.pick(0, 0, 4, 6), up=(-sin(a), cos(a), 0)), "gold")
        m.add(g_cyl(0, 0, 5.72, 5.95, 0.13, m.pick(0, 0, 12, 20)), "gold")
        for sx in (-1, 1):
            for sy in (-1, 1):
                tassel(m, sx * 2.5, sy * 2.5, 6.74, 1.2, 0.2, detail=m.pick(0, 1, 1, 2))
    # upturned pagoda cap and finial
    fn = roof_fn(0, 0, 3.2, 0.45, 6.98, 8.6, 0.42, 1.7)
    nu, nv = m.pick(2, 3, 6, 10), m.pick(2, 3, 5, 9)
    pagoda_roof(m, fn, 0.22, nu, nv, "red_bright")
    if lod:
        for u in range(4):
            k = m.pick(0, 4, 8, 8)
            path = [fn(0.985 * j / k, u) for j in range(k + 1)]
            m.add(g_tube([(p.x * 0.985, p.y * 0.985, p.z) for p in path], 0.075,
                         m.pick(0, 4, 6, 8)), "gold")
    if lod == 3:
        for side in range(4):
            for i in range(1, 7):
                path = [fn(0.08 + 0.9 * j / 9, side + i / 7) for j in range(10)]
                m.add(g_tube(path, 0.045, 5), "red")
    finial(m, 0, 0, 8.45, 1.05, 0.45)


# ---------------------------------------------------------------- wall panels
def _stone_blocks(m, x0, x1, rows, per_row, z0, z1, bev, seg, sides=(-1, 1)):
    h = (z1 - z0) / rows
    for side in sides:
        for r in range(rows):
            w = (x1 - x0) / per_row
            edges = [x0] + [x0 + w * i - (w / 2 if r % 2 else 0) for i in range(1, per_row + (r % 2))] + [x1]
            for a, b in zip(edges, edges[1:]):
                ya, yb = sorted((side * 0.34, side * (0.455 - 0.004 * (r % 2))))
                m.box(a + 0.04, ya, z0 + r * h + 0.04, b - 0.04, yb, z0 + (r + 1) * h - 0.04,
                      "stone", bev, seg)


def _wainscot(m):
    lod = m.lod
    m.box(-6, -0.38, 0, 6, 0.38, 3.2, "stone_dark")
    m.box(-6, -0.5, 0, 6, 0.5, 0.45, "stone_dark", m.pick(0, 0, .06, .06), m.pick(0, 0, 1, 1))
    m.box(-6, -0.5, 3.1, 6, 0.5, 3.48, "marble", m.pick(0, 0, .06, .08), m.pick(0, 0, 1, 2))
    m.box(-6, -0.46, 3.46, 6, 0.46, 3.62, "gold")
    if lod:
        rows, per = m.pick(0, (2, 4), (3, 5), (4, 6))
        _stone_blocks(m, -6, 6, rows, per, 0.46, 3.08, m.pick(0, 0, .07, .06), m.pick(0, 0, 1, 1))


def _frieze(m):
    lod = m.lod
    m.box(-6, -0.44, 11.3, 6, 0.44, 13.5, "red")
    m.box(-6, -0.5, 11.22, 6, 0.5, 11.5, "gold")
    m.box(-6, -0.5, 13.08, 6, 0.5, 13.34, "gold")
    if lod == 0:
        m.box(-6, -0.46, 12.2, 6, 0.46, 12.36, "gold")
        return
    n = m.pick(0, 12, 18, 24)
    for side in (-1, 1):
        for i in range(n):
            x = -6 + 12 / n * (i + 0.5)
            ya, yb = sorted((side * 0.42, side * 0.485))
            m.box(x - 2.6 / n, ya, 11.48, x + 2.6 / n, yb, 11.74, "gold" if lod == 1 else "wood")
    if lod == 2:
        for side in (-1, 1):
            y0, y1 = sorted((side * 0.43, side * 0.475))
            for cx in (-4, 0, 4):
                for z in (12.02, 12.84):
                    m.box(cx - 1.7, y0, z - 0.05, cx + 1.7, y1, z + 0.05, "gold")
                for x in (cx - 1.7, cx + 1.7):
                    m.box(x - 0.05, y0 + 0.003, 12.02, x + 0.05, y1 - 0.003, 12.84, "gold")
                m.add(g_prism([(cx - .4, 12.43), (cx, 12.14), (cx + .4, 12.43), (cx, 12.72)],
                              y0, y1, "xz"), "gold")
    if lod == 3:
        for side in (-1, 1):
            y0, y1 = sorted((side * 0.43, side * 0.485))
            greek_key(m, (-5.9, 11.92), (1, 0), (0, 1), 16, 11.8 / 16, 0.92, 0.09,
                      y0, y1, "gold", KEY_DEEP, plane="xz")
            m.box(-6, y0 + .002, 11.86, 6, y1 - .002, 11.95, "gold")
            for i in range(20):
                _rivet(m, -5.7 + 0.6 * i, side * 0.44, 13.21, 0.06, "gold_glow")


def wall_solid(m):
    lod = m.lod
    _wainscot(m)
    _frieze(m)
    m.box(-6, -0.33, 3.4, 6, 0.33, 11.35, "cream")
    if lod >= 2:
        for side in (-1, 1):
            y0, y1 = sorted((side * 0.31, side * 0.37))
            for cx in (-3, 3):
                for z in (4.3, 10.45):
                    m.box(cx - 2.3, y0, z - 0.07, cx + 2.3, y1, z + 0.07, "wood", .02, 1)
                for x in (cx - 2.3, cx + 2.3):
                    m.box(x - 0.07, y0 + .003, 4.3, x + 0.07, y1 - .003, 10.45, "wood", .02, 1)
                if lod == 3:
                    for sx in (-1, 1):
                        for z in (4.75, 10.0):
                            m.add(g_prism(cloud_poly(cx + sx * 1.78, z, 0.27, 0, 24), y0, y1, "xz"), "gold")
                    m.add(g_hoop(cx, side * 0.34, 7.4, 1.0, 1.14, 0.035, 40), "gold")
                    m.add(g_hoop(cx, side * 0.34, 7.4, 0.62, 0.7, 0.03, 32), "gold")
                    for k in range(8):
                        m.add(g_prism(petal_poly(cx, 7.4, k * pi / 4, 0.14, 1.02, 0.4, 6),
                                      y0 + .006, y1 - .006, "xz"), "gold")
                    for dz in (-2.0, 2.0):
                        m.add(g_prism([(cx - .3, 7.4 + dz), (cx, 7.4 + dz - .45), (cx + .3, 7.4 + dz),
                                       (cx, 7.4 + dz + .45)], y0, y1, "xz"), "red")


def wall_window(m):
    lod = m.lod
    _wainscot(m)
    _frieze(m)
    seg = m.pick(8, 12, 24, 40)
    cz, R = 7.4, 2.9
    m.add(g_holed(-6, 3.4, 6, 11.35, 0, cz, R, -0.33, 0.33, seg), "cream")
    m.add(g_disc_y(0, 0, cz, R + 0.12, 0.08, seg), "amber")
    m.add(g_hoop(0, 0, cz, R - 0.08, R + 0.38, 0.47, seg), "wood")
    vx = m.pick([0], [-1.0, 1.0], [-1.8, -0.9, 0, 0.9, 1.8], [-2.25, -1.5, -0.75, 0, 0.75, 1.5, 2.25])
    for p0, p1 in circle_chords(0, cz, R - 0.04, vx, True):
        m.add(g_bar((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), 0.14 if lod < 2 else 0.1, 0.34), "wood")
    for p0, p1 in circle_chords(0, cz, R - 0.04, vx, False):
        m.add(g_bar((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), 0.14 if lod < 2 else 0.1, 0.31), "wood")
    if lod:
        m.add(g_hoop(0, 0, cz, R - 0.1, R + 0.02, 0.495, seg), "gold")
    if lod >= 2:
        m.add(g_hoop(0, 0, cz, R + 0.36, R + 0.5, 0.45, seg), "gold")
        m.add(g_hoop(0, 0, cz, 1.0, 1.16, 0.2, seg), "gold")
        for a in (0, pi / 2, pi, 1.5 * pi):
            c, s = cos(a), sin(a)
            pts = [(c * u - s * v, cz + s * u + c * v) for u, v in
                   ((R - 0.02, -0.2), (R + 0.62, -0.34), (R + 0.62, 0.34), (R - 0.02, 0.2))]
            m.add(g_prism(pts, -0.5, 0.5, "xz"), "gold")
        for sx in (-1, 1):
            for side in (-1, 1):
                y0, y1 = sorted((side * 0.31, side * 0.37))
                for z0, z1 in ((4.2, 10.55),):
                    for x in (sx * 4.2, sx * 5.4):
                        m.box(x - 0.07, y0, z0, x + 0.07, y1, z1, "wood", m.pick(0, 0, 0, .02), 1)
                    for z in (z0, z1):
                        m.box(sx * 4.8 - 0.66, y0 + .003, z - 0.07, sx * 4.8 + 0.66, y1 - .003,
                              z + 0.07, "wood", m.pick(0, 0, 0, .02), 1)
    if lod == 3:
        for p0, p1, sg in diag_segments(-1.9, cz - 1.9, 1.9, cz + 1.9, 0.85):
            m.add(g_bar((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), 0.06,
                        0.27 if sg > 0 else 0.245), "gold")
        for k in range(24):
            a = 2 * pi * (k + 0.5) / 24
            for y in (-0.455, 0.455):
                _rivet(m, (R + 0.2) * cos(a), y, cz + (R + 0.2) * sin(a), 0.045)
        for sx in (-1, 1):
            for side in (-1, 1):
                y0, y1 = sorted((side * 0.31, side * 0.38))
                for z in (4.9, 7.4, 9.85):
                    m.add(g_prism(cloud_poly(sx * 4.8, z, 0.36, 0, 24), y0, y1, "xz"), "gold")


def _moon_zone(x0, x1, za, zb, cz, R, n):
    """Wall zone minus the moon-gate disc (disc reaches below za)."""
    top = cz + R
    if za >= top:
        return [[(x0, za), (x1, za), (x1, zb), (x0, zb)]]
    right = lambda z: asin((z - cz) / R)
    if zb > top:
        a0, a1 = pi - right(za), right(za)
        arc = [(R * cos(a0 + (a1 - a0) * i / n), cz + R * sin(a0 + (a1 - a0) * i / n))
               for i in range(n + 1)]
        return [[(x0, za)] + arc + [(x1, za), (x1, zb), (x0, zb)]]
    k = max(2, n // 4)
    zs = [za + (zb - za) * i / k for i in range(k + 1)]
    left = [(x0, za)] + [(R * cos(pi - right(z)), z) for z in zs] + [(x0, zb)]
    return [left, [(-x, z) for x, z in left]]


def wall_moongate(m):
    lod = m.lod
    cz, Ri, Ro = 4.3, 4.9, 5.55
    Rw = Ri + 0.3
    n = m.pick(8, 14, 24, 44)

    def horseshoe(r0, r1):
        def arc(r):
            a = asin(cz / r)
            return [(r * cos(-a + (pi + 2 * a) * i / n), cz + r * sin(-a + (pi + 2 * a) * i / n))
                    for i in range(n + 1)]
        o, i = arc(r1), arc(r0)
        o[0], o[-1] = (o[0][0], 0.0), (o[-1][0], 0.0)
        i[0], i[-1] = (i[0][0], 0.0), (i[-1][0], 0.0)
        return o + i[::-1]

    def zone(za, zb, hy, color, bev=None):
        for poly in _moon_zone(-6, 6, za, zb, cz, Rw, n):
            m.add(g_prism(poly, -hy, hy, "xz"), color)

    if lod:
        zone(0, 0.45, 0.5, "stone_dark")
        zone(0.43, 3.14, 0.38, "stone")
    else:
        zone(0, 3.14, 0.38, "stone")
    zone(3.1, 3.48, 0.5, "marble")
    if lod:
        zone(3.46, 3.62, 0.46, "gold")
    zone(3.6, 11.35, 0.33, "cream")
    _frieze(m)
    m.add(g_prism(horseshoe(Ri, Ro), -0.66, 0.66, "xz"), "red")
    m.add(g_prism(horseshoe(Ri - 0.02, Ri + 0.17), -0.7, 0.7, "xz"), "gold")
    for a in (pi / 2, pi, 0):
        c, s = cos(a), sin(a)
        pts = [(c * u - s * v, cz + s * u + c * v) for u, v in
               ((Ri - 0.04, -0.25), (Ro + 0.2, -0.45), (Ro + 0.2, 0.45), (Ri - 0.04, 0.25))]
        m.add(g_prism(pts, -0.695, 0.695, "xz"), "gold")
    if lod:
        m.add(g_prism(horseshoe(Ro - 0.14, Ro + 0.02), -0.685, 0.685, "xz"), "gold")
        for s in (-1, 1):                               # feet plinths
            m.box(min(s * 2.0, s * 3.9), -0.69, 0, max(s * 2.0, s * 3.9), 0.69, 0.3, "stone_dark",
                  m.pick(0, 0, .05, .05), m.pick(0, 0, 1, 2))
    if lod:
        rows = m.pick(0, 2, 3, 4)
        h = 2.62 / rows
        for s in (-1, 1):
            for r in range(rows):
                z0, z1 = 0.48 + r * h, 0.48 + (r + 1) * h
                xin = sqrt(Rw ** 2 - (z0 - cz) ** 2) if abs(z0 - cz) < Rw else 0
                xin = max(xin, sqrt(Rw ** 2 - (z1 - cz) ** 2)) + 0.02
                count = m.pick(0, 1, 2, 3)
                w = (6 - xin) / count
                for i in range(count):
                    for side in (-1, 1):
                        a, b = sorted((s * (xin + w * i), s * (xin + w * (i + 1))))
                        y0, y1 = sorted((side * 0.34, side * 0.455))
                        m.box(a + 0.03, y0, z0 + 0.03, b - 0.03, y1, z1 - 0.03, "stone",
                              m.pick(0, 0, .07, .06), m.pick(0, 0, 1, 1))
    if lod >= 2:
        count = m.pick(0, 0, 14, 30)
        for i in range(count):
            a = -0.62 + (pi + 1.24) * i / (count - 1)
            if min(abs(a - pi / 2), abs(a), abs(a - pi)) < 0.12:
                continue
            x, z = (Ri + 0.4) * cos(a), cz + (Ri + 0.4) * sin(a)
            for y in (-0.665, 0.665):
                _rivet(m, x, 0.63 if y > 0 else -0.63, z, 0.068, "gold_glow")
        for sx in (-1, 1):                              # spandrel fretwork
            for side in (-1, 1):
                y0, y1 = sorted((side * 0.31, side * 0.39))
                zz = m.pick(0, 0, KEY_FULL, KEY_DEEP)
                pts = [(sx * (5.85 - 1.5 * a), 11.15 - 1.5 * b) for a, b in zz]
                m.add(g_prism(thick_line(pts, 0.12), y0, y1, "xz"), "gold")
                if lod == 3:
                    m.add(g_prism(cloud_poly(sx * 5.4, 8.4, 0.28, 0, 28), y0, y1, "xz"), "gold")
    if lod == 3:
        m.add(g_prism(horseshoe(Ri + 0.62, Ri + 0.82), -0.42, 0.42, "xz"), "wood")
        for sx in (-1, 1):
            for side in (-1, 1):
                y = side * 0.35
                for dz, sc in ((5.3, 1.0), (6.6, 0.8)):
                    y0, y1 = sorted((side * 0.31, side * 0.385))
                    m.add(g_prism(cloud_poly(sx * 5.55, dz, 0.24 * sc, 0, 24), y0, y1, "xz"), "gold")


# ------------------------------------------------------------- railing, column
def mezz_railing(m):
    lod = m.lod
    bev, bs = m.pick(0, .03, .03, .035), m.pick(0, 1, 1, 2)
    m.box(-5.0, -0.14, 0.34, 5.0, 0.14, 0.6, "red", bev, bs)
    m.box(-5.0, -0.21, 2.44, 5.0, 0.21, 2.72, "red", bev, bs)
    if lod:
        m.box(-5.0, -0.17, 2.7, 5.0, 0.17, 2.78, "gold")
    for x in (-4.75, 0, 4.75):
        m.box(x - 0.25, -0.4, 0, x + 0.25, 0.4, 0.3, "wood", bev, bs)
        m.box(x - 0.18, -0.24, 0.2, x + 0.18, 0.24, 2.94, "wood", bev, bs)
        m.box(x - 0.23, -0.29, 2.88, x + 0.23, 0.29, 3.02, "gold", bev * 0.5, min(bs, 1))
        finial(m, x, 0, 2.99, 0.41, 0.22)
        if lod >= 2:
            m.box(x - 0.21, -0.27, 0.62, x + 0.21, 0.27, 0.72, "gold")
            m.box(x - 0.21, -0.27, 2.32, x + 0.21, 0.27, 2.42, "gold")
            for y in (-0.25, 0.25):
                m.box(x - 0.09, y - 0.02, 0.9, x + 0.09, y + 0.02, 2.14, "gold", .015, 1)
        if lod == 3:
            for y in (-0.27, 0.27):
                _rivet(m, x, y, 1.52, 0.09, "gold_glow")
                for z in (0.99, 2.05):
                    _rivet(m, x, y, z, 0.05)
    for a, b in ((-4.58, -0.17), (0.17, 4.58)):
        w = b - a
        cx = (a + b) / 2
        if lod <= 1:
            n = m.pick(3, 5, 0, 0)
            for i in range(n):
                x = a + w * (i + 1) / (n + 1)
                m.box(x - 0.08, -0.08, 0.55, x + 0.08, 0.08, 2.48, "wood")
            if lod == 1:
                m.box(a, -0.07, 1.44, b, 0.07, 1.58, "gold", .02, 1)
            continue

        def bar(x0, z0, x1, z1, d=0.11, t=0.09, color="wood"):
            m.add(g_bar((x0, 0, z0), (x1, 0, z1), t, d), color)

        def rect(hw, z0, z1, d, color):
            bar(cx - hw, z0, cx + hw, z0, d, 0.09, color)
            bar(cx - hw, z1, cx + hw, z1, d, 0.09, color)
            bar(cx - hw, z0 - 0.03, cx - hw, z1 + 0.03, d - 0.014, 0.09, color)
            bar(cx + hw, z0 - 0.03, cx + hw, z1 + 0.03, d - 0.014, 0.09, color)

        rect(w / 2 - 0.3, 0.86, 2.18, 0.12, "wood")
        rect(w / 4, 1.16, 1.88, 0.1, "gold")
        for sx in (-1, 1):
            bar(cx + sx * w / 4, 1.52, cx + sx * (w / 2), 1.52, 0.08)
            for z in (0.56, 2.48):
                bar(cx + sx * w / 8, z, cx + sx * w / 8, 1.16 if z < 1 else 1.88, 0.076)
        if lod == 3:
            rect(w / 8, 1.34, 1.70, 0.085, "wood")
            bar(cx, 1.16, cx, 1.36, 0.07)
            bar(cx, 1.68, cx, 1.88, 0.07)
            for sx in (-1, 1):
                for sz, z in ((1, 0.86), (-1, 2.18)):
                    x = cx + sx * (w / 2 - 0.3)
                    pts = [(0, 0.3), (0.3, 0.3), (0.3, 0)]
                    for p, q in zip(pts, pts[1:]):
                        bar(x - sx * p[0], z + sz * p[1], x - sx * q[0], z + sz * q[1], 0.09, 0.07, "gold")
            for x in (cx - w / 8, cx + w / 8, cx - w / 4, cx + w / 4):
                for z in (1.16, 1.88):
                    _rivet(m, x, -0.06, z, 0.075, "gold_glow")
                    _rivet(m, x, 0.06, z, 0.075, "gold_glow")
            m.add(g_hoop(cx, 0, 1.52, 0.08, 0.17, 0.05, 24), "gold")
    if lod == 3:
        for x in [-4.45 + 0.47 * i for i in range(20)]:
            _rivet(m, x, -0.21, 2.58, 0.045)
            _rivet(m, x, 0.21, 2.58, 0.045)


def imperial_column(m):
    lod = m.lod
    seg = m.pick(8, 12, 20, 32)
    bev, bs = m.pick(0, .05, .05, .06), m.pick(0, 1, 1, 2)
    m.box(-1, -1, 0, 1, 1, 0.45, "stone", bev, bs)
    drum = m.pick([(0.92, 0.4), (0.78, 1.65)],
                  [(0.9, 0.4), (0.97, 0.8), (0.78, 1.2), (0.74, 1.65)],
                  [(0.84, 0.4), (0.96, 0.6), (0.98, 0.85), (0.86, 1.1), (0.76, 1.3), (0.8, 1.65)],
                  [(0.84, 0.4), (0.92, 0.5), (0.98, 0.68), (0.99, 0.85), (0.93, 1.02),
                   (0.82, 1.15), (0.74, 1.28), (0.76, 1.4), (0.84, 1.5), (0.8, 1.65)])
    m.add(g_lathe(drum, seg), "stone")
    m.add(g_cyl(0, 0, 1.55, 11.45, 0.62, seg), "red")
    for z0 in (1.6, 11.15):
        m.add(g_cyl(0, 0, z0, z0 + 0.24, 0.72, seg), "gold")
        if lod >= 2:
            for dz in (-0.14, 0.34):
                m.add(g_torus((0, 0, z0 + dz), 0.64, 0.05, seg, m.pick(0, 0, 6, 10)), "gold")
    m.box(-0.72, -0.72, 11.38, 0.72, 0.72, 11.95, "red_deep", bev, bs)
    for axis in (0, 1):
        for half, z0, col in ((0.88, 11.9, "red"), (0.96, 12.45, "red")):
            hx, hy = (half, 0.24) if axis == 0 else (0.24, half)
            off = 0.004 * axis
            m.box(-hx, -hy, z0 + off, hx, hy, z0 + 0.42 + off, col, bev, bs)
            for s in (-1, 1):
                p = [0, 0]
                p[axis] = s * (half - 0.14)
                m.box(p[0] - 0.18, p[1] - 0.18, z0 + 0.38, p[0] + 0.18, p[1] + 0.18, z0 + 0.62,
                      "gold", bev * 0.8, min(bs, 1))
    m.box(-0.3, -0.3, 11.9, 0.3, 0.3, 13.1, "gold", bev, bs)
    m.box(-1.0, -1.0, 13.02, 1.0, 1.0, 13.5, "red", bev, bs)
    if lod:
        _rect_ring(m, 1.0, 1.0, 0.1, 13.2, 13.34, "gold")
    if lod >= 2:
        for k in range(m.pick(0, 0, 10, 16)):
            a = 2 * pi * k / m.pick(1, 1, 10, 16)
            pts = [(0.76, 1.58), (0.9, 1.22), (0.91, 0.95)]
            path = [(r * cos(a), r * sin(a), z) for r, z in pts]
            m.add(g_tube(path, [0.06, 0.09, 0.02], m.pick(0, 0, 4, 6), flat=0.45,
                         up=(-sin(a), cos(a), 0)), "gold")
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.box(sx * 0.8 - 0.17, sy * 0.8 - 0.17, 12.78, sx * 0.8 + 0.17, sy * 0.8 + 0.17,
                      13.06, "gold", bev * 0.8, min(bs, 1))
    if lod == 3:
        # dragon coiling up the shaft
        def helix(s):
            a = 7 * pi * s
            return Vector((0.67 * cos(a), 0.67 * sin(a), 2.5 + 8.1 * s))
        n = 124
        path = [helix(i / (n - 1)) for i in range(n)]
        m.add(g_tube(path, [0.05 + 0.08 * (i / (n - 1)) ** 0.5 for i in range(n)], 10), "gold")
        for i in range(56):
            s = 0.04 + 0.92 * i / 56
            p = helix(s)
            o = Vector((p.x, p.y, 0)).normalized()
            m.add(g_tube([p + o * 0.08, p + o * 0.2 + Vector((0, 0, 0.1))], [0.06, 0.008], 4), "gold_glow")
        head = helix(1.0)
        o = Vector((head.x, head.y, 0)).normalized()
        c = head + o * 0.06
        m.add(g_ellipsoid((c.x, c.y, c.z + 0.08), (0.24, 0.24, 0.2), 16, 10), "gold")
        for s in (-1, 1):
            side = Vector((-o.y, o.x, 0)) * s
            m.add(g_tube([c + side * 0.14 + Vector((0, 0, .2)), c + side * 0.3 + Vector((0, 0, .5))],
                         [0.06, 0.01], 6), "gold_glow")
            _rivet(m, *(c + o * 0.19 + side * 0.1 + Vector((0, 0, 0.14))), 0.055, "charcoal")
        for k in range(32):
            a = 2 * pi * k / 32
            _rivet(m, 0.72 * cos(a), 0.72 * sin(a), 11.27, 0.06, "gold_glow")
            _rivet(m, 0.72 * cos(a), 0.72 * sin(a), 1.72, 0.06, "gold_glow")


# -------------------------------------------------------------------- staircase
def grand_staircase(m):
    lod = m.lod
    N = m.pick(14, 20, 28, 28)
    Y0, Y1, H = -7.9, 8.0, 14.0
    rise, run = H / N, (Y1 - Y0) / N
    hw = lambda y: 3.0 + 0.5 * max(0.0, 1 - (y - Y0) / 7.0) ** 2
    slope = lambda y: (y - Y0) * H / (Y1 - Y0) + rise          # nosing line

    prof = [(Y0, 0.0)]
    for i in range(N):
        prof += [(Y0 + i * run, (i + 1) * rise - 0.07), (Y0 + (i + 1) * run, (i + 1) * rise - 0.07)]
    prof += [(Y1, H - 1.3), (Y0 + 1.3 * (Y1 - Y0) / H, 0.0)]
    n = len(prof)
    V = [(-hw(y), y, z) for y, z in prof] + [(hw(y), y, z) for y, z in prof]
    F, C = [], []
    for i in range(n):
        j = (i + 1) % n
        F.append([i, i + n, j + n, j])
        riser_or_tread = i < 2 * N
        C.append(("red" if lod == 0 else "wood") if riser_or_tread else "red_deep")
    from mathutils.geometry import tessellate_polygon
    for tri in tessellate_polygon([[Vector((y, z, 0)) for y, z in prof]]):
        (ay, az), (by, bz), (cy_, cz_) = (prof[i] for i in tri)
        ccw = (by - ay) * (cz_ - az) - (bz - az) * (cy_ - ay) > 0
        t = list(tri) if ccw else list(tri)[::-1]
        F.append(t[::-1])                      # left cap faces -X
        C.append("red_deep")
        F.append([i + n for i in t])           # right cap faces +X
        C.append("red_deep")
    m.add((V, F), C)

    steps = [(Y0 + 0.02, 0.02)]
    for i in range(N):
        steps += [(Y0 + i * run + 0.02, (i + 1) * rise - 0.06),
                  (Y0 + (i + 1) * run + (0.02 if i < N - 1 else -0.0), (i + 1) * rise - 0.06)]

    def strip(xa, xb, w, color):
        V2, F2 = g_prism(thick_line(steps, w, ext=False), -1, 1, "yz")
        V2 = [((xa(y) if x < 0 else xb(y)), y, z) for x, y, z in V2]
        m.add((V2, F2), color)

    if lod:
        strip(lambda y: -(hw(y) - 0.85), lambda y: hw(y) - 0.85, 0.12, "red_bright")
    if lod == 3:
        for s in (-1, 1):
            a = lambda y, s=s: min(s * (hw(y) - 1.05), s * (hw(y) - 0.9))
            b = lambda y, s=s: max(s * (hw(y) - 1.05), s * (hw(y) - 0.9))
            strip(a, b, 0.14, "gold")
    if lod:
        for i in range(1, N, 1 if lod >= 2 else 3):
            y, z = Y0 + i * run - 0.05, i * rise + 0.03
            w = hw(y) - 0.7
            if lod == 1:
                m.box(-w, y - 0.05, z - 0.05, w, y + 0.05, z + 0.05, "gold")
            else:
                seg = m.pick(0, 0, 6, 10)
                m.add(g_rod((-w, y, z), (w, y, z), 0.065, seg), "gold")
                if lod == 3:
                    for s in (-1, 1):
                        m.add(g_ellipsoid((s * w, y, z), (0.12, 0.11, 0.11), 6, 3), "gold_glow")

    ns = m.pick(4, 8, 16, 28)
    ys = [Y0 + (Y1 - Y0) * i / ns for i in range(ns + 1)]
    for s in (-1, 1):
        def stringer(dz_lo, dz_hi, th, inset, color):
            poly = [(y, min(slope(y) + dz_hi, H + 0.6)) for y in ys]
            poly += [(y, min(max(0.0, slope(y) + dz_lo), H + 0.45)) for y in ys[::-1]]
            V2, F2 = g_prism(poly, -th / 2, th / 2, "yz")
            m.add(([(s * (hw(y) - inset) + x, y, z) for x, y, z in V2], F2), color)

        stringer(-1.55, 0.3, 0.34, 0.17, "red")
        if lod >= 2:
            stringer(0.22, 0.4, 0.44, 0.23, "gold")
        # handrail on turned balusters
        ya, yb = -7.6, 7.62
        rail = lambda y: (s * (hw(y) - 0.32), y, slope(y) + 2.55)
        nr = m.pick(3, 6, 18, 28)
        m.add(g_tube([rail(ya + (yb - ya) * i / nr) for i in range(nr + 1)],
                     m.pick(0.17, 0.17, 0.18, 0.18), m.pick(4, 5, 6, 10)), "wood")
        if lod >= 2:
            m.add(g_tube([(x, y, z + 0.15) for x, y, z in (rail(ya + (yb - ya) * i / nr) for i in range(nr + 1))],
                         0.06, m.pick(0, 0, 3, 6)), "gold")
        for y in (-7.68, 7.66):
            z0 = 0.0 if y < 0 else slope(y) - 1.4
            z1 = slope(y) + 3.05
            x = s * (hw(y) - 0.32)
            m.box(x - 0.25, y - 0.25, z0, x + 0.25, y + 0.25, z1, "red_deep",
                  m.pick(0, 0, .05, .06), m.pick(0, 0, 1, 1))
            if lod >= 2:
                m.box(x - 0.3, y - 0.3, z1 - 0.12, x + 0.3, y + 0.3, z1 + 0.06, "gold", .04, 1)
            if lod:
                keep = m.lod
                m.lod = m.pick(0, 0, 1, 3)
                finial(m, x, y, z1 - 0.02, 0.6, 0.27)
                m.lod = keep
        if lod:
            every = m.pick(0, 5, 2, 1)
            for i in range(1, N - 1, every):
                y = Y0 + (i + 0.5) * run
                x = s * (hw(y) - 0.32)
                z0, z1 = (i + 1) * rise - 0.15, slope(y) + 2.52
                if lod < 3:
                    m.box(x - 0.08, y - 0.08, z0, x + 0.08, y + 0.08, z1, "gold")
                else:
                    d = z1 - z0
                    prof_b = [(0.11, 0), (0.06, .16), (0.14, .4), (0.05, .78), (0.08, 1)]
                    m.add(g_lathe([(r, z0 + d * t) for r, t in prof_b], 7,
                                  (x, y, 0)), "gold")
        if lod == 3:
            y = -7.45
            x0 = s * (hw(y) - 0.32)
            path = []
            for j in range(25):
                t = j / 24
                ang, rr = 2.6 * pi * t, 0.42 * (1 - 0.7 * t)
                path.append((x0, -7.4 - rr * sin(ang) * 0.9, slope(-7.4) + 2.55 - 0.42 + rr * cos(ang)))
            m.add(g_tube(path, 0.09, 6, up=(1, 0, 0)), "gold")
