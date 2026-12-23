"""Carpets and privacy screens."""
from math import cos, sin, pi, sqrt, atan
from mathutils import Vector, Matrix

from hp_lib import *
from hp_motifs import *


def _frame(m, hx, hy, w, z0, z1, color):
    m.box(-hx, -hy, z0, hx, -hy + w, z1, color)
    m.box(-hx, hy - w, z0, hx, hy, z1, color)
    m.box(-hx, -hy + w * 0.5, z0, -hx + w, hy - w * 0.5, z1 - 0.002, color)
    m.box(hx - w, -hy + w * 0.5, z0, hx, hy - w * 0.5, z1 - 0.002, color)


def _floor_tassel(m, x, d):
    """Flat corner tassel lying past the rug end; d = -1 front, +1 back."""
    P = lambda pts, z0, z1, c: m.add(g_prism([(x + a, d * b) for a, b in pts], z0, z1), c)
    if m.lod == 0:
        P([(-0.07, 6.42), (0.07, 6.42), (0.18, 7.0), (-0.18, 7.0)], 0, 0.085, "gold")
        return
    if m.lod == 1:
        P([(-0.1, 6.4), (0.1, 6.4), (0.1, 6.62), (-0.1, 6.62)], 0, 0.112, "gold")
        P([(-0.07, 6.58), (0.07, 6.58), (0.18, 7.0), (-0.18, 7.0)], 0, 0.08, "gold")
        return
    seg = m.pick(0, 0, 8, 14)
    m.add(g_ellipsoid((x, d * 6.53, 0.062), (0.13, 0.14, 0.062), seg, seg // 2), "gold")
    m.box(x - 0.09, d * 6.62 - 0.035, 0, x + 0.09, d * 6.62 + 0.035, 0.1, "red_bright")
    n = m.pick(0, 0, 5, 7)
    for i in range(n):
        f = i / (n - 1) - 0.5
        end = 7.0
        m.add(g_tube([(x + f * 0.1, d * 6.6, 0.045), (x + f * 0.22, d * 6.8, 0.04),
                      (x + f * 0.31, d * end, 0.03)], 0.024, m.pick(0, 0, 3, 5)), "gold")


def carpet_hall_runner(m):
    lod = m.lod
    m.box(-3, -6.5, 0, 3, 6.5, 0.09, "red", m.pick(0, .03, .03, .03), m.pick(0, 1, 1, 2))
    if lod:
        m.box(-2.0, -5.5, 0.05, 2.0, 5.5, 0.10, "red_bright")
    _frame(m, 2.84, 6.36, 0.12, 0.06, 0.128, "gold")
    _frame(m, 2.05, 5.57, 0.10, 0.06, 0.124, "gold")
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.box(sx * 2.45 - 0.27, sy * 5.97 - 0.27, 0.07, sx * 2.45 + 0.27,
                  sy * 5.97 + 0.27, 0.15, "gold", m.pick(0, 0, .03, .03))
        for d in (-1, 1):
            _floor_tassel(m, sx * 2.82, d)
    if lod == 0:
        m.add(g_prism([(0, -0.8), (0.55, 0), (0, 0.8), (-0.55, 0)], 0.05, 0.13), "gold")
    # Greek-key band between the two rails
    if lod:
        style = m.pick(None, KEY_SIMPLE, KEY_FULL, KEY_DEEP)
        units = m.pick(0, 12, 12, 16)
        L = 10.9
        for sx in (-1, 1):
            greek_key(m, (sx * 2.76, -L / 2), (0, 1), (-sx, 0), units, L / units,
                      0.6, 0.085, 0.06, 0.122, "gold", style)
        if lod >= 2:
            for sy in (-1, 1):
                greek_key(m, (-1.95, sy * 6.28), (1, 0), (0, -sy), m.pick(0, 0, 4, 5), m.pick(1, 1, 0.975, 0.78),
                          0.6, 0.085, 0.06, 0.120, "gold", style)
    if lod == 1:
        m.add(g_prism([(0, -0.9), (0.65, 0), (0, 0.9), (-0.65, 0)], 0.07, 0.135), "gold")
    if lod >= 2:
        if lod == 3:
            _frame(m, 1.86, 5.38, 0.05, 0.07, 0.118, "gold")
            _frame(m, 1.70, 5.22, 0.035, 0.07, 0.116, "gold_glow")
        for cy, sc in ((0, 1.0), (-3.4, 0.62), (3.4, 0.62))[:m.pick(0, 0, 1, 3)]:
            seg = m.pick(0, 0, 16, 28)
            m.add(g_ring(0, cy, 0.95 * sc, 1.07 * sc, 0.07, 0.130, seg), "gold")
            for k in range(8):
                m.add(g_prism(petal_poly(0, cy, k * pi / 4, 0.18 * sc, 0.98 * sc, 0.42 * sc,
                                         m.pick(0, 0, 3, 7)), 0.07, 0.126 + 0.003 * (k % 2)), "gold")
            m.add(g_lathe([(0.3 * sc, 0.08), (0.24 * sc, 0.13), (0, 0.142)], seg, (0, cy, 0)),
                  "gold_glow")
        # braided fringe along both ends
        n = m.pick(0, 0, 14, 18)
        for d in (-1, 1):
            for i in range(n):
                x = -2.52 + 5.04 * i / (n - 1)
                if lod == 2:
                    m.box(x - 0.025, d * 6.69 - 0.27, 0.01, x + 0.025, d * 6.69 + 0.27,
                          0.055, "gold")
                    m.box(x - 0.055, d * 6.62 - 0.04, 0, x + 0.055, d * 6.62 + 0.04,
                          0.075, "gold")
                else:
                    for ph in (0, pi):
                        path = [(x + 0.035 * sin(ph + 3.5 * pi * j / 8), d * (6.44 + 0.53 * j / 8),
                                 0.055 + 0.018 * cos(ph + 3.5 * pi * j / 8)) for j in range(9)]
                        m.add(g_tube(path, 0.027, 4), "gold")
                    m.add(g_ellipsoid((x, d * 6.57, 0.055), (0.06, 0.05, 0.05), 6, 4), "gold")


def carpet_vip_round(m):
    lod = m.lod
    seg = m.pick(8, 12, 20, 32)
    R = 4.79 if lod == 3 else 5.0
    m.add(g_lathe([(R, 0), (R, 0.085)], seg), "red_deep")
    if lod:
        m.add(g_cyl(0, 0, 0.05, 0.096, 3.82, seg), "red")
    rings = m.pick([(4.3, 4.65), (2.35, 2.55)],
                   [(4.35, 4.65), (3.75, 3.9), (2.35, 2.55)],
                   [(4.76, 4.98), (4.3, 4.55), (3.75, 3.9), (2.35, 2.52)],
                   [(4.55, 4.74), (4.3, 4.4), (3.75, 3.9), (2.35, 2.52), (2.05, 2.12)])
    for i, (a, b) in enumerate(rings):
        m.add(g_ring(0, 0, a, b, 0.06, 0.122 - 0.002 * i, seg), "gold")
    # lotus medallion
    layers = m.pick([(8, 0.3, 1.9, 0.9, 0)], [(8, 0.3, 2.0, 0.95, 0)],
                    [(8, 0.3, 2.1, 0.95, 0), (8, 0.25, 1.4, 0.7, pi / 8)],
                    [(8, 0.3, 2.12, 0.95, 0), (8, 0.25, 1.55, 0.75, pi / 8),
                     (8, 0.15, 0.95, 0.55, 0)])
    cols = ["gold", "gold_glow" if lod == 2 else "cream", "gold_glow"]
    for i, (n, r0, r1, w, off) in enumerate(layers):
        for k in range(n):
            poly = petal_poly(0, 0, off + k * 2 * pi / n, r0, r1, w, m.pick(1, 2, 4, 8))
            m.add(g_prism(poly, 0.07, 0.118 + 0.007 * i + 0.001 * (k % 2)), cols[i])
    m.add(g_lathe([(0.5, 0.08), (0.42, 0.132), (0, 0.15)], seg), "gold")
    if lod:
        n = m.pick(0, 4, 8, 8)
        for k in range(n):
            a = k * 2 * pi / n + pi / n
            cx, cy = 3.12 * cos(a), 3.12 * sin(a)
            m.add(g_prism(cloud_poly(cx, cy, 0.4, a + pi / 2, m.pick(0, 12, 24, 40)),
                          0.07, 0.124), "gold")
            if lod == 3:
                for s in (-1, 1):
                    path = []
                    for j in range(17):
                        t = j / 16
                        ang, rr = 3.6 * pi * t, 0.19 * (1 - 0.75 * t)
                        u, v = s * (0.24 + rr * cos(ang)), rr * sin(ang)
                        aa = a + pi / 2
                        path.append((cx + u * cos(aa) - v * sin(aa),
                                     cy + u * sin(aa) + v * cos(aa), 0.124))
                    m.add(g_tube(path, 0.022, 4, flat=0.6), "gold_glow")
    if lod == 3:
        for k in range(24):
            a = k * 2 * pi / 24
            x, y = 4.08 * cos(a), 4.08 * sin(a)
            m.add(g_lathe([(0.16, 0.06), (0.13, 0.12), (0, 0.135)], 10, (x, y, 0)), "gold")
        for k in range(96):
            a = k * 2 * pi / 96
            c, s = cos(a), sin(a)
            w = 0.055
            pts = [(c * 4.72 + s * w * 0.6, s * 4.72 - c * w * 0.6),
                   (c * 5.0 + s * w, s * 5.0 - c * w),
                   (c * 5.0 - s * w, s * 5.0 + c * w),
                   (c * 4.72 - s * w * 0.6, s * 4.72 + c * w * 0.6)]
            m.add(g_prism(pts, 0, 0.055), "gold")


def carpet_dragon(m):
    lod = m.lod
    seg = m.pick(8, 12, 20, 32)
    m.add(g_lathe([(7.75, 0), (7.75, 0.10)], seg), "red")
    m.add(g_cyl(0, 0, 0.06, 0.112, 4.65, seg), "red_bright")
    m.add(g_ring(0, 0, 7.52, 7.75, 0.07, 0.130, seg), "gold")
    m.add(g_ring(0, 0, 4.55, 4.8, 0.07, 0.134, seg), "gold")
    for i, (a, b) in enumerate(m.pick([(6.85, 7.15)], [(6.95, 7.2), (5.55, 5.72)],
                                      [(7.0, 7.22), (5.45, 5.64)],
                                      [(7.04, 7.24), (6.86, 6.93), (5.42, 5.62)])):
        m.add(g_ring(0, 0, a, b, 0.07, 0.140 - 0.003 * i, 8, pi / 8), "gold")

    # filigree between the octagons
    ap = cos(pi / 8)
    if lod:
        for k in range(8):
            a = k * pi / 4
            c, s = cos(a), sin(a)
            L = lambda u, v: (c * u - s * v, s * u + c * v)
            mid = 6.28 * ap
            m.add(g_prism([L(mid - 0.42, 0), L(mid, 0.42), L(mid + 0.42, 0), L(mid, -0.42)],
                          0.07, 0.136), "gold")
            if lod >= 2:
                for sg in (-1, 1):
                    zz = [(0.5 + (0.3 if lod == 3 else 0.375) * i, (-1) ** i * 0.28) for i in range(m.pick(0, 0, 5, 6))]
                    m.add(g_prism(thick_line([L(mid + v, sg * u) for u, v in zz], 0.09),
                                  0.07, 0.130), "gold")
            if lod == 3:
                for sg in (-1, 1):
                    path = []
                    for j in range(23):
                        t = j / 22
                        ang, rr = -pi / 2 + 3.4 * pi * t, 0.34 * (1 - 0.72 * t)
                        u = sg * (1.05 + rr * cos(ang))
                        v = rr * sin(ang) * 1.0
                        px, py = L(mid + v, u)
                        path.append((px, py, 0.112))
                    m.add(g_tube(path, 0.045, 5, flat=0.6), "gold")

    # dragon coil
    def body(s):
        th = 0.55 * pi + 1.72 * pi * s
        r = 3.15 + 0.45 * sin(7.5 * pi * s) * min(1, s * 4)
        return Vector((r * cos(th), r * sin(th), 0.112))

    def width(s):
        return 0.46 * (1 - s) ** 0.6 + 0.05

    n = m.pick(9, 28, 46, 110)
    path = [body(i / (n - 1)) for i in range(n)]
    if lod == 0:
        m.add(g_prism(thick_line([(p.x, p.y) for p in path], 0.55), 0.08, 0.150), "gold")
    else:
        ws = [width(i / (n - 1)) for i in range(n)]
        # flatten so the relief stays inside the 0.18 stud height
        rings = []
        sides = m.pick(0, 4, 8, 12)
        for i, p in enumerate(path):
            t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            side = Vector((0, 0, 1)).cross(t)
            h = 0.02 + 0.035 * ws[i] / 0.51
            rings.append([p + side * ws[i] * cos(2 * pi * j / sides)
                          + Vector((0, 0, h * sin(2 * pi * j / sides))) for j in range(sides)])
        m.add(g_loft(rings), "gold")

    # head
    hp = body(0)
    fw = (body(0) - body(0.02)).normalized()
    sd = Vector((-fw.y, fw.x, 0))
    Q = lambda u, v: (hp.x + fw.x * u + sd.x * v, hp.y + fw.y * u + sd.y * v)
    m.add(g_prism([Q(-0.3, -0.45), Q(0.45, -0.62), Q(1.25, -0.22), Q(1.25, 0.22),
                   Q(0.45, 0.62), Q(-0.3, 0.45)] if lod else
                  [Q(-0.3, -0.5), Q(1.2, 0), Q(-0.3, 0.5)], 0.08, 0.158), "gold")
    if lod:
        for sg in (-1, 1):
            m.add(g_prism([Q(0.05, sg * 0.3), Q(-0.95, sg * 0.95), Q(-0.2, sg * 0.56)],
                          0.08, 0.150), "gold_glow")
            m.add(g_ellipsoid((*Q(0.55, sg * 0.3), 0.155), (0.11, 0.11, 0.022),
                              m.pick(0, 6, 10, 14), 4), "charcoal")
            wh = [(*Q(1.05 + 0.5 * t, sg * (0.18 + 0.9 * t * t)), 0.115) for t in
                  [j / 7 for j in range(8)]]
            m.add(g_tube(wh, 0.035, m.pick(0, 3, 5, 6), flat=0.7), "gold")

    if lod >= 2:
        for i in range(m.pick(0, 0, 30, 48)):
            s = 0.04 + 0.9 * i / m.pick(1, 1, 30, 48)
            p, t = body(s), (body(s + 0.01) - body(s)).normalized()
            o = Vector((t.y, -t.x, 0))
            if o.dot(p) < 0:
                o = -o
            w = width(s)
            a, b = p + t * 0.14 + o * w * 0.8, p - t * 0.14 + o * w * 0.8
            c = p + o * (w + 0.24) - t * 0.08
            m.add(g_prism([(a.x, a.y), (c.x, c.y), (b.x, b.y)], 0.08, 0.128), "gold_glow")
        for s in (0.16, 0.38, 0.6, 0.78):            # claws
            p, t = body(s), (body(s + 0.01) - body(s)).normalized()
            o = Vector((-t.y, t.x, 0))
            if o.dot(p) > 0:
                o = -o
            elbow = p + o * 0.75 + t * 0.18
            m.add(g_tube([p + o * 0.2, elbow, elbow + o * 0.3 - t * 0.2], 0.09,
                         m.pick(0, 0, 5, 8), flat=0.55), "gold")
            foot = elbow + o * 0.3 - t * 0.2
            for k in (-1, 0, 1):
                d = (o - t * 0.6 + Vector((-o.y, o.x, 0)) * 0.7 * k).normalized()
                m.add(g_tube([foot + d * 0.04, foot + d * 0.3], [0.06, 0.015], m.pick(0, 0, 4, 6),
                             flat=0.6), "gold_glow")
    if lod == 3:
        for i in range(84):
            s = 0.02 + 0.82 * i / 84
            p, t = body(s), (body(s + 0.008) - body(s)).normalized()
            o = Vector((-t.y, t.x, 0))
            w = width(s)
            top = 0.112 + 0.02 + 0.035 * w / 0.51
            off = o * w * 0.35 * (-1) ** i
            c = p + off
            pts = [c + t * 0.13, c + o * w * 0.3, c - t * 0.06, c - o * w * 0.3]
            m.add(g_prism([(q.x, q.y) for q in pts], 0.112, top + 0.006), "gold_glow")

    # flaming pearl and inner emblem ring
    m.add(g_lathe([(0.85, 0.09), (0.66, 0.155), (0, 0.18)] if lod else [(0.85, 0.09), (0, 0.18)], seg), "gold_glow")
    if lod:
        m.add(g_ring(0, 0, 1.55, 1.78, 0.07, 0.134, seg), "gold")
    if lod >= 2:
        for k in range(8):
            m.add(g_prism(petal_poly(0, 0, k * pi / 4 + pi / 8, 0.7, 1.6, 0.55,
                                     m.pick(0, 2, 4, 8)), 0.07, 0.128), "gold")
    if lod >= 2:
        for k in range(8):
            a = k * pi / 4
            m.add(g_prism(cloud_poly(5.1 * cos(a), 5.1 * sin(a), 0.22, a + pi / 2,
                                     m.pick(0, 0, 12, 32)), 0.06, 0.122), "gold")


# ---------------------------------------------------------------- screens ---
def screen_privacy(m):
    lod = m.lod
    L, alpha, t = 2.287, atan(0.947 / 2.082), 0.28
    bev, bs = m.pick(0, 0, .04, .035), m.pick(0, 0, 1, 2)
    px, py = -4.165, 0.0
    joints = []
    for k in range(4):
        ang = alpha if k % 2 == 0 else -alpha
        M = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(ang, 4, "Z")
        sub = Model(lod)
        dz = 0.006 * (k % 2)
        for u in (0.0, L - 0.2):
            sub.box(u, -t / 2, 0, u + 0.2, t / 2, 6.45 + dz, "wood", bev, bs)
        if lod:
            for z0, z1 in ((0.4, 0.72), (1.9, 2.1), (6.12, 6.38 + dz)):
                sub.box(0.15, -t * 0.4, z0, L - 0.15, t * 0.4, z1, "wood", bev * 0.7, min(bs, 1))
            sub.box(0.15, -0.07, 0.68, L - 0.15, 0.07, 1.95, "red_deep")
        else:
            sub.box(0.15, -0.1, 0.4, L - 0.15, 0.1, 2.1, "red_deep")
        sub.box(0.15, -0.04, 2.02, L - 0.15, 0.04, 6.2, "paper")
        if lod == 0:
            sub.add(g_prism([(0.1, 6.36), (L - 0.1, 6.36), (L * 0.68, 6.8), (L * 0.32, 6.8)],
                            -0.07, 0.07, "xz"), "wood")
        else:
            n = m.pick(0, 8, 16, 28)
            crest = [(0.1, 6.36), (L - 0.1, 6.36)]
            for i in range(n + 1):
                s = 1 - i / n
                z = 6.46 + 0.34 * sin(pi * s) ** 1.6 + (0.045 * abs(sin(5 * pi * s))
                                                        * (1 - sin(pi * s)) if lod > 1 else 0)
                crest.append((0.1 + (L - 0.2) * s, z))
            sub.add(g_prism(crest, -0.07, 0.07, "xz"), "wood")
        rect = (0.17, 2.07, L - 0.17, 6.15)
        faces = [-0.06] if lod < 2 else [-0.06, 0.06]
        for y in faces:
            if lod == 0:
                sub.add(g_bar((0.17, y, 2.07), (L - 0.17, y, 6.15), 0.07, 0.06), "gold")
                sub.add(g_bar((0.17, y, 6.15), (L - 0.17, y, 2.07), 0.07, 0.05), "gold")
            else:
                lattice_diag(sub, rect, m.pick(0, 0.95, 0.76, 0.54), y, 0.045, 0.06, "gold")
        if lod:
            for y in faces[:1] if lod == 2 else faces:
                for z in (2.12, 6.1):
                    sub.box(0.18, y - 0.04, z - 0.03, L - 0.18, y + 0.04, z + 0.03, "gold")
                for u in (0.22, L - 0.22):
                    sub.box(u - 0.028, y - 0.036, 2.1, u + 0.028, y + 0.036, 6.12, "gold")
        if lod == 1:
            sub.add(g_prism([(L / 2 - .38, 1.32), (L / 2, .95), (L / 2 + .38, 1.32),
                             (L / 2, 1.69)], -0.1, -0.06, "xz"), "gold")
        if lod >= 2:
            for y in (-0.085,) if lod == 2 else (-0.085, 0.085):
                for a0, a1, b0, b1, w in ((0.3, L - 0.3, 0.82, 1.8, 0.05),
                                          (0.55, L - 0.55, 1.05, 1.57, 0.045)):
                    for z in (b0, b1):
                        sub.box(a0, y - 0.02, z - w / 2, a1, y + 0.02, z + w / 2, "gold")
                    for u in (a0, a1):
                        sub.box(u - w / 2, y - 0.018, b0, u + w / 2, y + 0.018, b1, "gold")
                for u, z in ((0.42, 0.93), (L - 0.42, 0.93), (0.42, 1.69), (L - 0.42, 1.69)):
                    sub.add(g_bar((u - .17 * (1 if u < 1 else -1), y, z), (u + .17 * (1 if u < 1 else -1), y, z),
                                  0.04, 0.036), "gold")
                sub.add(g_hoop(L / 2, y, 1.31, 0.16, 0.23, 0.022, m.pick(0, 0, 12, 20)), "gold")
        if lod == 3:
            for y in (-0.085, 0.085):
                for u in (0.1, L - 0.1):
                    for z in (0.6, 2.0, 6.25):
                        sub.add(g_ellipsoid((u, 0.11 if y > 0 else -0.11, z), (0.06, 0.035, 0.06), 8, 4), "gold")
                if y < 0:
                    greek_key(sub, (0.28, 0.42), (1, 0), (0, 1), 5, (L - 0.56) / 5, 0.26,
                              0.03, -0.135, -0.06, "gold", KEY_FULL, plane="xz")
                    sub.add(g_hoop(L / 2, y, 6.52, 0.09, 0.16, 0.02, 16), "gold")
        for V, F, C, g in sub.parts:
            V2, _ = xform((V, F), M)
            m.parts.append((V2, F, C, g))
        px += L * cos(ang)
        py += L * sin(ang)
        joints.append((px, py))
    if lod >= 2:
        seg = m.pick(0, 0, 10, 16)
        for jx, jy in joints[:3]:
            for z in (0.9, 3.5, 5.7):
                m.add(g_cyl(jx, jy, z - 0.22, z + 0.22, 0.145, seg), "gold")
                if lod == 3:
                    for dz in (-0.27, 0.27):
                        m.add(g_ellipsoid((jx, jy, z + dz), (0.11, 0.11, 0.09), 10, 6), "gold_glow")


def screen_lattice(m):
    lod = m.lod
    seg = m.pick(8, 12, 20, 32)
    bev, bs = m.pick(0, .04, .04, .05), m.pick(0, 1, 1, 2)
    m.box(-3.75, -0.45, 0, 3.75, 0.45, 0.7, "red", bev, bs)
    if lod:
        m.box(-3.6, -0.36, 0.66, 3.6, 0.36, 0.9, "red_bright", bev, min(bs, 1))
        m.box(-3.68, -0.41, 0.56, 3.68, 0.41, 0.66, "gold")
    for s in (-1, 1):
        m.box(s * 3.475 - 0.175, -0.25, 0.55, s * 3.475 + 0.175, 0.25, 6.2, "red", bev, bs)
        if lod == 0:
            m.box(s * 3.475 - 0.14, -0.2, 6.2, s * 3.475 + 0.14, 0.2, 6.5, "gold")
        else:
            finial(m, s * 3.475, 0, 6.18, 0.32, 0.2)
    m.box(-3.66, -0.3, 5.95, 3.66, 0.3, 6.24, "red", bev, bs)
    cz, R = 3.45, 2.3
    m.add(g_holed(-3.38, 0.65, 3.38, 6.02, 0, cz, R, -0.13, 0.13, seg), "red")
    m.add(g_disc_y(0, 0, cz, R + 0.1, 0.05, seg), "amber")
    m.add(g_hoop(0, 0, cz, R - 0.07, R + 0.14, 0.18, seg), "gold")
    vx = m.pick([0], [-1.1, 0, 1.1], [-1.5, -0.75, 0, 0.75, 1.5],
                [-1.8, -1.2, -0.6, 0, 0.6, 1.2, 1.8])
    for p0, p1 in circle_chords(0, cz, R - 0.04, vx, True):
        m.add(g_bar((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), 0.07, 0.18), "gold")
    for p0, p1 in circle_chords(0, cz, R - 0.04, vx, False):
        m.add(g_bar((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), 0.07, 0.164), "gold")
    if lod >= 2:
        m.add(g_hoop(0, 0, cz, R + 0.24, R + 0.32, 0.165, seg), "gold")
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.add(g_prism(cloud_poly(sx * 2.62, cz + sz * 2.02, 0.34, 0,
                                         m.pick(0, 0, 24, 48)), -0.19, 0.19, "xz"), "gold")
        m.box(-3.55, -0.33, 6.03, 3.55, 0.33, 6.13, "gold")
        for y in (-0.437, 0.437):
            for x0 in (-3.3, -1.0, 1.3):
                _w = 2.0
                for z in (0.16, 0.45):
                    m.box(x0, y - 0.012, z - 0.022, x0 + _w, y + 0.012, z + 0.022, "gold")
                for x in (x0, x0 + _w):
                    m.box(x - 0.022, y - 0.01, 0.16, x + 0.022, y + 0.01, 0.45, "gold")
    if lod == 3:
        for p0, p1, sgn in diag_segments(-1.63, cz - 1.63, 1.63, cz + 1.63, 0.95):
            m.add(g_bar((p0[0], 0, p0[1]), (p1[0], 0, p1[1]), 0.035,
                        0.13 if sgn > 0 else 0.118), "gold_glow")
        m.add(g_hoop(0, 0, cz, 0.78, 0.9, 0.11, 32), "gold")
        m.add(g_hoop(0, 0, cz, R - 0.25, R - 0.18, 0.11, 32), "gold")
        for k in range(32):
            a = 2 * pi * k / 32
            x, z = (R + 0.035) * cos(a), cz + (R + 0.035) * sin(a)
            for y in (-0.18, 0.18):
                m.add(g_ellipsoid((x, y, z), (0.055, 0.045, 0.055), 8, 4), "gold_glow")
        for y in (-0.135, 0.135):
            greek_key(m, (-3.0, 5.66), (1, 0), (0, 1), 10, 0.6, 0.24, 0.035,
                      y - 0.02, y + 0.02, "gold", KEY_FULL, plane="xz")
            greek_key(m, (-3.0, 0.93), (1, 0), (0, 1), 10, 0.6, 0.2, 0.035,
                      y - 0.02, y + 0.02, "gold", KEY_FULL, plane="xz")
