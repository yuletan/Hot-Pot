"""Group 1 - the five hot pot vessels. Broth is always recessed and open to the sky."""
import math
import random
import numpy as np
from . import geom as G
from . import garnish as F

PI, TAU = math.pi, math.tau


def loop_handle(L, side, x_in, x_out, hy, z, r, c):
    pts = [(x_in, -hy, z), (x_out - .08, -hy * .9, z), (x_out, -hy * .45, z), (x_out, hy * .45, z),
           (x_out - .08, hy * .9, z), (x_in, hy, z)]
    if L.i == 0:
        pts = [pts[0], pts[2], pts[3], pts[5]]
    else:
        pts = G.spline(pts, L(0, 7, 9, 14))
    out = [G.tube(pts, r, L(4, 5, 6, 10), c)]
    if L.i >= 2:
        for y in (-hy, hy):
            out.append(G.ellipsoid((x_in + .04, y, z), .09, .15, .13, L(6, 6, 7, 10), L(3, 3, 4, 6), "steel_dk"))
    return [p.scale(side, 1, 1) for p in out]


# ------------------------------------------------------------------ 1. single
def pot_single(L):
    P = []
    if L.i == 0:
        prof = [(0, 0), (1.34, 0), (1.55, 1.24), (1.6, 1.42), (1.42, 1.42), (1.35, .6), (0, .6)]
        r_broth = 1.42
    else:
        low = [(0, 0), (1.27, 0), (1.47, .14), (1.53, .5), (1.53, 1.22), (1.6, 1.29), (1.59, 1.39),
               (1.52, 1.44), (1.44, 1.4), (1.39, 1.3), (1.36, .72), (1.26, .58), (0, .54)]
        if L.i == 1:
            low = [(0, 0), (1.3, 0), (1.53, .25), (1.53, 1.22), (1.6, 1.34), (1.52, 1.43), (1.41, 1.34),
                   (1.36, .7), (0, .56)]
        prof = low
        r_broth = 1.405
    Z = 1.6 / (1.42 if L.i == 0 else 1.44 if L.i >= 2 else 1.43)
    prof = [(r, z * Z) for r, z in prof]
    P.append(G.lathe(prof, L.seg, "steel"))
    if L.i >= 1:
        P.append(G.ring(1.49, 1.565, .93 * Z, 1.03 * Z, L.seg, "steel_dk", bevel=.02 if L.i >= 2 else 0))
    if L.i >= 2:
        P.append(G.ring(1.3, 1.525, .2 * Z, .27 * Z, L.seg, "steel_dk", bevel=.015))
    top = 1.17 * Z
    bprof = [(0, .85), (r_broth, .85), (r_broth, top), (0, top)]
    if L.i == 3:
        bprof = [(0, .85), (r_broth, .85), (r_broth, top)] + \
                [(r, top + .007 * math.sin(r * 17)) for r in (1.22, 1.05, .9, .75, .6, .45, .3, .15)] + [(0, top)]
    P.append(G.lathe(bprof, L.seg, "bone"))
    for s in (1, -1):
        P += loop_handle(L, s, 1.27, 1.81, .56, 1.12 * Z, .09, "charcoal")

    inside = lambda x, y: math.hypot(x, y) < 1.15
    pts = F.scatter(11, 40, inside, -1.2, 1.2, -1.2, 1.2, .27)
    ns, nj, ng = L(3, 5, 9, 14), L(1, 3, 4, 6), L(1, 3, 5, 10)
    rng = random.Random(5)
    i = 0
    for _ in range(nj):
        P += F.jujube(L, *pts[i], top + .02, rng.uniform(0, 180)); i += 1
    for _ in range(ns):
        P += F.scallion(L, *pts[i], top + .012, rng.uniform(.85, 1.2), rng.uniform(-8, 8), rng.uniform(0, 180)); i += 1
    for _ in range(ng):
        P += F.goji(L, *pts[i], top + .015, rng.uniform(0, 180)); i += 1
    if L.i >= 2:
        for x, y in pts[i:i + L(0, 0, 2, 5)]:
            P += F.shiitake(L, x, y, top + .03, .85, rng.uniform(0, 90))
    P += F.bubbles(L, F.scatter(3, 20, inside, -1.2, 1.2, -1.2, 1.2, .22), top, "bone")
    return P


# ------------------------------------------------------------------ 2. yin-yang
def pot_yinyang(L):
    P = []
    R_in = 1.53
    if L.i == 0:
        prof = [(0, 0), (1.45, 0), (1.72, 1.45), (1.54, 1.45), (1.49, .6), (0, .6)]
    else:
        prof = [(0, 0), (1.38, 0), (1.6, .14), (1.7, .5), (1.71, 1.42), (1.65, 1.47), (1.57, 1.44),
                (1.53, 1.3), (1.49, .72), (1.38, .58), (0, .54)]
        if L.i == 1:
            prof = [(0, 0), (1.45, 0), (1.7, .4), (1.71, 1.45), (1.55, 1.45), (1.5, .7), (0, .56)]
    P.append(G.lathe(prof, L.seg, "copper"))
    P.append(G.ring(1.555, 1.75, 1.4, 1.55, L.seg, "brass", bevel=L(0, .03, .045, .05)))
    if L.i >= 1:
        P.append(G.ring(1.62, 1.745, .22, .32, L.seg, "brass", bevel=.02 if L.i >= 2 else 0))

    n = L(4, 8, 18, 32)
    A = .52
    ys = [-R_in + 2 * R_in * i / n for i in range(n + 1)]
    xs = [A * math.sin(PI * y / R_in) for y in ys]
    z_top = 1.25
    rb = R_in + .012
    arc_n = L(4, 7, 14, 24)
    for side, col in ((-1, "mala_glow"), (1, "bone")):
        poly = [(x + side * .025, y) for x, y in zip(xs, ys)]
        if side < 0:     # left half: S bottom->top, then arc 90 -> 270 degrees
            arc = [(rb * math.cos(a), rb * math.sin(a)) for a in
                   [PI / 2 + PI * i / arc_n for i in range(1, arc_n)]]
            poly = poly + arc
        else:            # right half: arc -90 -> 90, then S top->bottom
            arc = [(rb * math.cos(a), rb * math.sin(a)) for a in
                   [-PI / 2 + PI * i / arc_n for i in range(1, arc_n)]]
            poly = arc + poly[::-1]
        P.append(G.prism(poly, .9, z_top, col))

    # S divider: a swept wall that runs from floor to above the rim
    ye = L(1.49, 1.56, 1.6, 1.6)
    yy = [-ye + 2 * ye * i / n for i in range(n + 1)]
    path = [(A * math.sin(PI * max(-R_in, min(R_in, y)) / R_in), y) for y in yy]
    hw, z0, z1 = .065, .5, 1.7
    b = L(0, 0, .03, .045)
    rings = []
    for i, (x, y) in enumerate(path):
        a = np.array(path[max(i - 1, 0)])
        c = np.array(path[min(i + 1, n)])
        t = (c - a) / np.linalg.norm(c - a)
        nx, ny = -t[1], t[0]
        sec = [(-hw, z0), (hw, z0), (hw, z1), (-hw, z1)] if b == 0 else \
              [(-hw, z0), (hw, z0), (hw, z1 - b), (hw - b, z1), (-hw + b, z1), (-hw, z1 - b)]
        rings.append([(x + nx * u, y + ny * u, z) for u, z in sec])
    P.append(G.loft(rings, "steel"))
    if L.i >= 2:
        for y in (-1.6, 1.6):
            P.append(G.ellipsoid((0, y, 1.6), .11, .11, .09, L(6, 8, 10, 14), L(3, 4, 6, 8), "brass"))

    for s in (1, -1):
        P += loop_handle(L, s, 1.47, 2.02, .55, 1.2, .08, "brass")

    s_of = lambda y: A * math.sin(PI * y / R_in)
    red = lambda x, y: math.hypot(x, y) < 1.28 and x < s_of(y) - .24
    white = lambda x, y: math.hypot(x, y) < 1.28 and x > s_of(y) + .24
    rng = random.Random(8)
    rp = F.scatter(21, 30, red, -1.4, 1.4, -1.4, 1.4, .3)
    wp = F.scatter(22, 30, white, -1.4, 1.4, -1.4, 1.4, .3)
    for x, y in rp[:L(2, 4, 7, 11)]:
        P += F.chili(L, x, y, z_top + .01, rng.uniform(0, 360), .9)
    P += F.peppercorns(L, F.scatter(23, 30, red, -1.4, 1.4, -1.4, 1.4, .17), z_top)
    i = 0
    for x, y in wp[:L(1, 2, 3, 4)]:
        P += F.shiitake(L, x, y, z_top + .02, 1.0, rng.uniform(0, 90)); i += 1
    for x, y in wp[i:i + L(2, 4, 6, 11)]:
        P += F.scallion(L, x, y, z_top + .012, 1.05, rng.uniform(-8, 8), rng.uniform(0, 180))
    for x, y in wp[15:15 + L(0, 2, 4, 6)]:
        P += F.goji(L, x, y, z_top + .015, rng.uniform(0, 180))
    P += F.bubbles(L, F.scatter(24, 20, red, -1.4, 1.4, -1.4, 1.4, .22), z_top, "mala")
    return P


# ------------------------------------------------------------------ square-pot shared body
def square_body(L, hw, rc, body_c, rim_c):
    if L.i == 0:
        prof = [(.16, 0), (0, 1.5), (.22, 1.5), (.27, .6)]
    elif L.i == 1:
        prof = [(.2, 0), (.03, .25), (.02, 1.45), (.07, 1.53), (.21, 1.53), (.27, .62)]
    else:
        prof = [(.24, 0), (.1, .08), (.03, .22), (.015, 1.38), (.04, 1.5), (.1, 1.54), (.18, 1.53),
                (.24, 1.45), (.26, .66), (.34, .56)]
    P = [G.shell_rr(hw, hw, rc, L.k, prof, body_c)]
    b = L(0, 0, .035, .05)
    if L.i == 0:      # triangular section keeps the VL rim cheap
        P.append(G.shell_rr(hw + .035, hw + .035, rc + .035, L.k, [(0, 1.4), (.315, 1.4), (.12, 1.6)], rim_c,
                            closed=True))
    else:
        P.append(G.frame_rr(hw + .035, hw + .035, rc + .035, L.k, .315, 1.4, 1.6, rim_c, bevel=b))
    if L.i >= 2:
        P.append(G.frame_rr(hw + .02, hw + .02, rc + .02, L.k, .1, .24, .36, rim_c, bevel=.02 if L.i >= 2 else 0))
    return P


def quadrant(L, gap, hi, rc, sx, sy):
    k = max(1, L.k)
    pts = [(gap, gap), (hi, gap)]
    for i in range(k + 1):
        a = (PI / 2) * i / k
        pts.append((hi - rc + rc * math.cos(a), hi - rc + rc * math.sin(a)))
    pts.append((gap, hi))
    pts = [(x * sx, y * sy) for x, y in pts]
    return pts if sx * sy > 0 else pts[::-1]


def medallion(L, x, y, z, ang):
    out = [G.aim(G.lathe([(0, 0), (.24, 0), (.2, .08), (0, .12)], L(6, 8, 10, 16), "gold"), (0, -1, 0))]
    if L.i >= 2:
        out.append(G.ellipsoid((0, -.1, 0), .09, .08, .09, L(6, 6, 6, 10), L(3, 3, 3, 5), "ruby"))
    if L.i >= 2:
        out.append(G.torus((0, 0, 0), .2, .035, L(0, 0, 10, 18), L(0, 0, 3, 5), "gold").rx(90).move(0, -.04, 0))
    return [p.rz(ang).move(x, y, z) for p in out]


# ------------------------------------------------------------------ 3. quad grid
def pot_quad(L):
    hw, rc = 2.08, .62
    P = square_body(L, hw, rc, "bronze", "gold")
    z = 1.3
    hi = hw - .245
    cols = {(-1, -1): "mala", (1, -1): "tomato", (-1, 1): "shroom_broth", (1, 1): "goldbroth"}
    for (sx, sy), col in cols.items():
        P.append(G.prism(quadrant(L, .035, hi, rc - .24, sx, sy), 1.0, z, col))
    b = L(0, .02, .035, .045)
    ln = 2 * (hi + .08)
    P.append(G.rbox(0, 0, 1.16, .12, ln, 1.24, b, L, "steel"))
    P.append(G.rbox(0, 0, 1.155, ln - .004, .124, 1.23, b, L, "steel"))
    if L.i == 0:
        P.append(G.box(0, 0, 1.7, .32, .32, .2, "gold"))
    else:
        P.append(G.lathe([(0, 1.6), (.19, 1.6), (.19, 1.76), (.1, 1.8), (0, 1.8)], L(6, 8, 10, 16), "gold"))
    for s in (1, -1):
        P += loop_handle(L, s, hw - .04, 2.13, .6, 1.15, .075, "gold")
        if L.i >= 1:
            P += medallion(L, 0, s * -(hw - .05), .95, 0 if s > 0 else 180)

    rng = random.Random(31)

    def pts(seed, sx, sy, n, gap=.34):
        return F.scatter(seed, n, lambda x, y: math.hypot(max(abs(x) - (hi - .7), 0), max(abs(y) - (hi - .7), 0)) < .48,
                         *sorted((sx * .3, sx * (hi - .22))), *sorted((sy * .3, sy * (hi - .22))), gap)

    for x, y in pts(41, -1, -1, L(2, 3, 4, 7)):
        P += F.chili(L, x, y, z + .01, rng.uniform(0, 360), .85)
    for x, y in pts(42, 1, -1, L(1, 2, 4, 5), .46):
        P.append(G.disc(.24, z - .03, z + .035, L(6, 8, 10, 16), "crab", (x, y, 0)))
        if L.i >= 1:
            P.append(G.disc(.15, z + .02, z + .048, L(6, 8, 10, 16), "goji", (x, y, 0)))
        if L.i >= 2:
            for a in (0, 120, 240):
                P.append(G.ellipsoid((x + .075, y, z + .048), .045, .022, .012, L(4, 4, 4, 6), L(2, 2, 2, 4), "lemon_lt").rz(a, (x, y, z)))
    for x, y in pts(43, -1, 1, L(1, 3, 4, 5), .44):
        P += F.shiitake(L, x, y, z + .02, .95, rng.uniform(0, 90))
    gp = pts(44, 1, 1, 24, .24)
    for x, y in gp[:L(1, 2, 5, 9)]:
        P += F.scallion(L, x, y, z + .012, 1.0, rng.uniform(-8, 8), rng.uniform(0, 180))
    for x, y in gp[10:10 + L(0, 1, 3, 6)]:
        P += F.goji(L, x, y, z + .015, rng.uniform(0, 180))
    P += F.peppercorns(L, pts(45, -1, -1, 22, .18), z)[:L(0, 0, 4, 18)]
    for seed, sx, sy, c in ((51, -1, -1, "mala"), (52, 1, -1, "tomato"), (53, -1, 1, "shroom_broth")):
        P += F.bubbles(L, pts(seed, sx, sy, 8, .2), z, c)[:L(0, 0, 3, 7)]
    return P


# ------------------------------------------------------------------ 4. nine grid + butter bear
def butter_bear(L, z):
    seg, rg = L(6, 6, 10, 20), L(3, 3, 6, 11)
    c, P = "butter", []
    E = G.ellipsoid
    wav = lambda a: 1 + .09 * math.sin(5 * a) + .05 * math.sin(3 * a + 1)
    pud = [(0, z - .12), (.6, z - .12), (.61, z + .02), (.46, z + .09), (0, z + .11)]
    if L.i == 0:
        pud = [(0, z - .12), (.6, z - .02), (.44, z + .09), (0, z + .11)]
    P.append(G.lathe(pud, L(6, 10, 16, 28), "butter_hi", rf=wav))
    P.append(E((0, .03, z + .43), .44, .37, .46, seg, rg, c))
    hz = z + 1.03
    P.append(E((0, 0, hz), .45, .4, .4, seg, rg, c))
    for s in (-1, 1):
        if L.i == 0:
            P.append(G.lathe([(0, hz + .2), (.17, hz + .34), (0, hz + .52)], 4, c, (s * .33, .01, 0), sy=.65))
        else:
            P.append(E((s * .33, .01, hz + .34), .17, .11, .17, L(4, 5, 7, 14), L(2, 3, 4, 8), c))
        if L.i >= 2:
            P.append(E((s * .33, -.075, hz + .34), .095, .045, .095, L(4, 6, 6, 10), L(2, 3, 3, 5), "butter_hi"))
        if L.i == 0:
            P.append(E((s * .34, -.2, z + .46), .16, .27, .2, 4, 2, c))
        else:
            P.append(G.tube([(s * .3, -.02, z + .66), (s * .45, -.2, z + .42), (s * .36, -.4, z + .34)],
                            [.14, .125, .11], L(4, 4, 6, 10), c))
            P.append(E((s * .36, -.4, z + .34), .125, .12, .12, L(4, 5, 6, 10), L(2, 3, 4, 6), c))
        P.append(E((s * .3, -.3, z + .15), .19, .25, .15, L(4, 5, 7, 14), L(2, 3, 4, 8), c))
    P.append(E((0, -.35, hz - .09), .21, .13, .15, L(4, 5, 8, 14), L(2, 3, 5, 8), "butter_hi"))
    if L.i >= 1:
        P.append(E((0, -.475, hz - .05), .068, .045, .05, L(4, 4, 6, 10), L(2, 2, 4, 6), "eye"))
    for s in (-1, 1):
        if L.i == 0:
            P.append(G.lathe([(0, hz + .01), (.085, hz + .1), (0, hz + .15)], 3, "eye", (s * .14, -.33, 0)))
            continue
        P.append(E((s * .165, -.348, hz + .075), .06, .045, .07, L(4, 4, 6, 10), L(2, 2, 4, 6), "eye"))
        if L.i >= 2:
            P.append(E((s * .145, -.403, hz + .102), .02, .012, .022, L(4, 4, 4, 6), L(2, 2, 3, 4), "white"))
    if L.i >= 2:
        mouth = [(-.09, -.462, hz - .12), (-.045, -.475, hz - .155), (0, -.475, hz - .13),
                 (.045, -.475, hz - .155), (.09, -.462, hz - .12)]
        P.append(G.tube(G.spline(mouth, L(0, 0, 8, 14)), .012, L(0, 0, 4, 6), "eye"))
        for s in (-1, 1):
            P.append(E((s * .28, -.318, hz - .075), .075, .03, .045, L(0, 0, 6, 10), L(0, 0, 3, 4), "goji"))
    # melting tallow drips: fat teardrops hugging head and body
    drips = [(-70, hz + .25, .2), (25, hz + .3, .3), (140, hz + .2, .26), (-150, z + .7, .3), (60, z + .65, .34),
             (-20, hz + .34, .16)]
    for a, top, ln in drips[:L(0, 2, 3, 6)]:
        head = top > z + .8
        rx, ry, cz, rz = (.45, .4, hz, .4) if head else (.44, .37, z + .43, .46)
        pts = []
        for i in range(L(2, 3, 4, 6)):
            h = top - ln * i / (L(2, 3, 4, 6) - 1)
            q = math.sqrt(max(.05, 1 - ((h - cz) / rz) ** 2))
            ar = math.radians(a)
            pts.append((rx * q * math.cos(ar), ry * q * math.sin(ar) + (0 if head else .03), h))
        m = len(pts)
        rad = [.028 + .045 * (i / (m - 1)) ** 2 for i in range(m)]
        P.append(G.tube(pts, rad, L(3, 3, 5, 8), "butter_hi"))
        P.append(E(pts[-1], .075, .075, .085, L(4, 4, 6, 8), L(2, 2, 3, 5), "butter_hi"))
    return P


def pot_nine(L):
    hw, rc = 2.2, .72
    P = square_body(L, hw, rc, "lacquer", "gold")
    z = 1.3
    hi = hw - .245
    P.append(G.shell_rr(hi, hi, rc - .24, L.k, [(0, 1.0), (0, z)], "mala"))
    cell = hi / 3.0
    b = L(0, .02, .035, .045)
    ln = 2 * (hi + .08)
    for i, off in enumerate((-cell, cell)):
        P.append(G.rbox(off, 0, 1.09 + .002 * i, .11, ln, 1.02, b, L, "brass"))
        P.append(G.rbox(0, off, 1.085 + .002 * i, ln - .004, .114, 1.005, b, L, "brass"))
    if L.i >= 2:
        for x in (-cell, cell):
            for y in (-cell, cell):
                P.append(G.ellipsoid((x, y, 1.6), .1, .1, .07, L(0, 0, 7, 10), L(0, 0, 3, 5), "gold"))
    for s in (1, -1):
        if L.i == 0:
            P.append(G.box(s * 2.23, 0, 1.15, .2, 1.2, .16, "gold"))
        else:
            P += loop_handle(L, s, hw - .04, 2.23, .62, 1.15, .08, "gold")
        if L.i >= 2:
            P += medallion(L, 0, s * -(hw - .05), .95, 0 if s > 0 else 180)
    P += butter_bear(L, 1.33)

    rng = random.Random(61)
    step = 2 * cell
    cells = [(i * step, j * step) for j in (-1, 0, 1) for i in (-1, 0, 1) if (i, j) != (0, 0)]
    for n, (cx, cy) in enumerate(cells):
        corner = cx != 0 and cy != 0
        for k in range(L(0, 1 if n % 3 == 0 else 0, 1, 2 if corner else 3)):
            x, y = cx + rng.uniform(-.2, .2), cy + (k - .5) * .3
            P += F.chili(L, x, y, z + .01, rng.uniform(0, 360), .8)
        if L.i >= 2:
            sc = [(cx + rng.uniform(-.36, .36) * (.8 if corner else 1), cy + rng.uniform(-.36, .36) *
                   (.8 if corner else 1)) for _ in range(8)]
            P += F.peppercorns(L, sc, z)[:L(0, 0, 1, 4)]
            P += F.bubbles(L, sc[4:], z, "mala")[:L(0, 0, 1, 3)]
    return P


# ------------------------------------------------------------------ 5. royal dragon banquet
def dragon(L, side):
    """Right-hand (+x) dragon; the left one is its mirror image."""
    E = G.ellipsoid
    ctrl = [(1.2, .7, .32), (2.05, .75, .42), (2.5, -.05, .95), (2.56, -.95, 1.72), (2.52, -.82, 2.62),
            (2.52, .25, 2.98), (2.34, 1.18, 3.22), (1.82, 1.82, 3.55), (1.18, 2.05, 3.72)]
    n = L(3, 10, 18, 32)
    ctrl = [(x * L(1.09, 1.08, 1.0, 1.0), y, z) for x, y, z in ctrl]
    path = G.spline(ctrl, n)
    rad = [float(np.interp(i / n, [0, .12, .45, .8, 1], [.06, .17, .3, .25, .21])) for i in range(n + 1)]
    P = [G.tube(path, rad, L(4, 4, 6, 10), "gold", flat=1.0)]
    # head, built facing +x then turned toward the pearl (-x)
    H = []
    s3, r3 = L(4, 6, 8, 12), L(2, 3, 5, 7)
    if L.i == 0:
        H.append(G.box(.02, 0, .02, .55, .42, .36, "gold"))
        H.append(G.lathe([(0, 0), (.2, 0), (0, .55)], 4, "gold", phase=PI / 4).ry(90).move(.22, 0, -.02))
        for s in (-1, 1):
            H.append(G.lathe([(0, 0), (.09, 0), (0, .46)], 3, "cream").ry(-55).move(-.05, s * .14, .12))
    else:
        H.append(E((0, 0, .03), .34, .29, .27, s3, r3, "gold"))
        H.append(G.superellipsoid((.36, 0, .0), .34, .17, .13, L(0, 6, 8, 14), L(0, 3, 5, 8), .7, "gold"))
        H.append(G.superellipsoid((.31, 0, -.2), .3, .13, .065, L(0, 6, 8, 12), L(0, 3, 4, 6), .7, "brass")
                 .ry(14, (.05, 0, -.14)))
        if L.i >= 2:
            H.append(E((.13, 0, -.13), .17, .11, .1, L(0, 0, 6, 10), L(0, 0, 3, 5), "lacquer_hi"))
    for s in (-1, 1):
        if L.i >= 1:
            H.append(E((.12, s * .235, .12), .085, .06, .08, L(0, 4, 6, 10), L(0, 2, 3, 5), "white"))
            H.append(E((.15, s * .285, .12), .045, .028, .048, L(0, 4, 4, 8), L(0, 2, 2, 4), "ruby"))
            if L.i >= 2:
                H.append(E((.64, s * .085, .09), .07, .065, .055, L(0, 0, 5, 8), L(0, 0, 3, 3), "gold"))
        horn = [(-.05, s * .15, .2), (-.28, s * .23, .42), (-.55, s * .3, .5), (-.74, s * .33, .42),
                (-.74, s * .34, .3), (-.63, s * .34, .29)]
        if L.i <= 1:
            horn = horn[:3]
        m = L(2, 2, 7, 12)
        hp = G.spline(horn, m)
        if L.i >= 1:
            H.append(G.tube(hp, [.085 * (1 - i / m) + .012 for i in range(m)] + [0], L(3, 3, 4, 6), "cream"))
        if L.i >= 2:
            H.append(E((.13, s * .22, .215), .14, .075, .055, L(0, 0, 6, 8), L(0, 0, 3, 4), "brass"))
            wh = [(.6, s * .13, -.02), (.78, s * .34, .06), (.68, s * .52, .26), (.48, s * .58, .3),
                  (.38, s * .57, .2)]
            m2 = L(0, 0, 6, 14)
            H.append(G.tube(G.spline(wh, m2), [.028 * (1 - i / m2) + .008 for i in range(m2 + 1)],
                            L(0, 0, 3, 4), "gold_glow"))
            for x in (.34, .46, .58)[:L(0, 0, 0, 3)]:
                H.append(G.lathe([(0, 0), (.028, 0), (0, -.09)], L(0, 0, 4, 6), "white", (x, s * .11, -.09)))
    manes = [(-.2, 0, .2), (-.26, .18, .07), (-.26, -.18, .07), (-.28, .13, -.14), (-.28, -.13, -.14),
             (-.36, 0, .15)]
    for j, (x, y, z) in enumerate(manes[:L(0, 2, 1, 6)]):
        tip = (x - .34, y * 1.9, z + .1 + .03 * j)
        H.append(G.tube([(x + .1, y * .6, z * .8), (x - .1, y * 1.35, z + .02), tip], [.085, .065, 0],
                        L(3, 3, 4, 6), "lacquer_hi"))
    head_at = path[-1] + np.array([-.14, .03, .06])
    for q in H:
        q.rz(188).scale(1.08, 1.08, 1.08).move(*head_at)
        P.append(q)
    # dorsal spines
    m = L(0, 2, 5, 15)
    for i in range(m):
        t = .1 + .8 * i / max(1, m - 1)
        k = t * n
        a, b = path[int(k)], path[min(int(k) + 1, n)]
        p = a + (b - a) * (k - int(k))
        d = b - a
        d /= np.linalg.norm(d)
        r = float(np.interp(t, [0, .12, .45, .8, 1], [.06, .17, .3, .25, .21]))
        out = p - np.array([0, .1, 2.0])
        out -= d * np.dot(out, d)
        out /= np.linalg.norm(out)
        base = p + out * r * .62
        P.append(G.tube([base, base + out * (r * .55 + .06) - d * .07, base + out * (r * .9 + .12) - d * .16],
                        [r * .36, r * .17, 0], L(3, 3, 3, 4), "lacquer_hi"))
    # overlapping scales (H) / belly bands (M)
    if L.i == 3:
        _, N, B = G.frames(path)
        for i in range(3, n - 3, 2):
            r = rad[i]
            d = path[i + 1] - path[i - 1]
            d /= np.linalg.norm(d)
            out = path[i] - np.array([0, .1, 2.0])
            out -= d * np.dot(out, d)
            out /= np.linalg.norm(out)
            sd = np.cross(d, out)
            for j, ang in enumerate((-100, -55, 55, 100) if (i // 2) % 2 else (-78, 78)):
                a = math.radians(ang)
                nrm = out * math.cos(a) + sd * math.sin(a)
                w = np.cross(d, nrm)
                base = path[i] + nrm * r * .9
                q = [base + d * .12, base + w * r * .38, base - d * .14 + nrm * .075, base - w * r * .38]
                under = base - nrm * .05
                P.append(G.loft([[tuple(under)], [tuple(v) for v in q], [tuple(base + nrm * .055)]], "brass"))
    if False:
        for i in range(4, n - 2, 6):
            d = path[i + 1] - path[i - 1]
            d /= np.linalg.norm(d)
            P.append(G.aim(G.torus((0, 0, 0), rad[i] * .98, .03, 8, 3, "brass"), d, path[i]))
    # claws: one grips the rim, one braces on the pedestal
    paws = [((2.52, -.9, 2.2), (2.18, -.98, 2.58)), ((2.0, .72, .55), (1.55, .1, .42))]
    for a, b in paws[:L(0, 1, 1, 2)]:
        a, b = np.array(a), np.array(b)
        mid = (a + b) / 2 + np.array([.12, -.12, .05])
        P.append(G.tube([a, mid, b], [.15, .11, .085], L(3, 4, 4, 9), "gold"))
        if L.i >= 1:
            P.append(E(tuple(b), .13, .14, .1, L(0, 4, 6, 10), L(0, 2, 3, 5), "gold"))
        if L.i >= 2:
            for dy in (-.11, 0, .11):
                P.append(G.tube([b + (-.03, dy * .6, .02), b + (-.16, dy, .0), b + (-.21, dy * 1.15, -.11)],
                                [.055, .04, 0], L(0, 0, 3, 5), "cream"))
    # tail flame
    for j in range(L(0, 0, 2, 5)):
        a = np.array(ctrl[0])
        P.append(G.tube([a + (.08, 0, 0), a + (-.2, -.1 + .1 * j, .12 + .05 * j), a + (-.34, -.2 + .16 * j, .36)],
                        [.08, .06, 0], L(0, 4, 4, 6), "lacquer_hi"))
    if side < 0:
        for q in P:
            q.scale(-1, 1, 1)
    return P


def pearl(L):
    P = []
    c = (0, 2.2, 3.82)
    P.append(G.ellipsoid(c, .34, .34, .34, L(4, 8, 12, 20), L(2, 4, 7, 12), "gold_glow"))
    post = [(0, 2.27, 2.45), (0, 2.55, 2.85), (0, 2.38, 3.3), (0, 2.21, 3.55)]
    P.append(G.tube(G.spline(post, L(2, 4, 8, 14)), L(.11, .11, .1, .1), L(3, 4, 6, 10), "gold"))
    if L.i >= 2:
        P.append(G.lathe([(0, 3.4), (.1, 3.4), (.3, 3.55), (.22, 3.6), (0, 3.56)], L(0, 8, 12, 20), "gold",
                         (0, 2.2, 0)))
    flames = [(0, 0, .2), (-.26, 0, .14), (.26, 0, .14), (-.14, .16, .2), (.14, .16, .2), (-.34, .02, -.08),
              (.34, .02, -.08), (0, .28, .05)]
    for j, (dx, dy, dz) in enumerate(flames[:L(1, 2, 4, 8)]):
        a = np.array(c) + (dx * .8, dy * .8, dz * .8)
        top = .56 if j == 0 else .3
        P.append(G.tube([a, a + (dx * .35 + .05, dy * .25, top * .5), a + (dx * .2 - .03, dy * .3, top)],
                        [.12 if j == 0 else .085, .07 if j == 0 else .05, 0], L(3, 3, 4, 7), "flame"))
    return P


def pot_dragon(L):
    P = []
    seg = L(8, 12, 18, 32)
    # ruby-jewelled pedestal
    ped = {1: [(0, 0), (1.9, 0), (1.22, .66), (1.45, 1.15), (0, 1.15)],
           2: [(0, 0), (1.86, 0), (1.9, .2), (1.54, .4), (1.2, .68), (1.45, 1.15), (0, 1.15)]}
    prof = ped.get(L.i, [(0, 0), (1.86, 0), (1.93, .07), (1.9, .2), (1.72, .24), (1.66, .36), (1.54, .4),
                         (1.3, .52), (1.2, .68), (1.22, .82), (1.34, .9), (1.42, 1.04), (1.45, 1.15), (0, 1.15)])
    if L.i > 0:
        P.append(G.lathe(prof, seg, "gold"))
    if L.i >= 2:
        if L.i == 3:
            P.append(G.ring(1.6, 1.8, .18, .34, seg, "lacquer"))
    for i in range(L(4, 4, 0, 0)):          # pedestal rubies survive into the low tiers
        a = TAU * (i + .5) / 4
        r = L(1.75, 1.61, 0, 0)
        P.append(G.ellipsoid((r * math.cos(a), r * math.sin(a), .28), .14, .14, .16, 4, 2, "ruby"))
    for i in range(L(0, 0, 4, 8)):
        a = TAU * (i + .5) / L(1, 1, 4, 8)
        P.append(G.ellipsoid((1.79 * math.cos(a), 1.79 * math.sin(a), .28), .13, .13, .15, L(4, 4, 4, 6),
                             L(2, 2, 2, 4), "ruby"))
    # cauldron
    if L.i == 0:
        cp = [(0, 0), (1.9, 0), (1.35, 1.05), (2.45, 2.55), (2.18, 2.55), (1.98, 1.8), (0, 1.8)]
    elif L.i == 1:
        cp = [(0, 1.05), (1.4, 1.05), (2.25, 1.65), (2.45, 2.55), (2.2, 2.56), (2.1, 1.95), (0, 1.8)]
    else:
        cp = [(0, 1.02), (1.35, 1.02), (1.5, 1.14), (1.9, 1.32), (2.2, 1.58), (2.34, 1.9), (2.32, 2.2),
              (2.3, 2.36), (2.43, 2.43), (2.47, 2.53), (2.42, 2.61), (2.3, 2.62), (2.2, 2.55), (2.16, 2.3),
              (2.08, 1.98), (1.9, 1.84), (0, 1.8)]
    if L.i == 2:
        cp = [(0, 1.02), (1.36, 1.02), (1.9, 1.32), (2.3, 1.75), (2.3, 2.34), (2.46, 2.48), (2.41, 2.61),
              (2.22, 2.57), (2.12, 2.1), (1.9, 1.84), (0, 1.8)]
    P.append(G.lathe(cp, seg, "gold"))
    if L.i >= 2:
        P.append(G.ring(2.24, 2.385, 1.82, 2.0, seg, "lacquer"))
    for i in range(L(0, 0, 0, 10)):
        a = TAU * i / L(1, 1, 1, 10)
        P.append(G.ellipsoid((2.36 * math.cos(a), 2.36 * math.sin(a), 1.91), .1, .1, .1, L(0, 0, 6, 8),
                             L(0, 0, 4, 4), "gold_glow" if i % 2 else "ruby"))
    z = 2.36
    # broths in concentric gold rings
    if L.i == 0:
        P.append(G.lathe([(0, 1.75), (2.19, z), (0, z)], seg, "mala"))
    elif L.i == 1:
        P.append(G.disc(2.19, 1.75, z, seg, "mala"))
    else:
        P.append(G.ring(1.04, 2.19, 1.75, z, seg, "mala"))
    if L.i == 0:
        P.append(G.lathe([(0, 1.76), (1.06, z + .012), (0, z + .012)], seg, "goldbroth"))
    else:
        P.append(G.disc(1.06, 1.76, z + .012, seg, "goldbroth"))
    if L.i <= 1:
        P.append(G.lathe([(.99, 1.8), (1.17, 1.8), (1.08, 2.55)], seg, "gold", closed=True))
    else:
        P.append(G.ring(.99, 1.15, 1.77, 2.55, seg, "gold", bevel=L(0, 0, .035, .045)))
    for s in (1, -1):
        P += dragon(L, s)
    P += pearl(L)

    rng = random.Random(71)
    mp = F.scatter(72, 34, lambda x, y: 1.35 < math.hypot(x, y) < 1.9, -2, 2, -2, 2, .42)
    for x, y in mp[:L(0, 2, 4, 8)]:
        chl = F.chili(L, x, y, z + .01, rng.uniform(0, 360), 1.0)
        P += chl[:1] if L.i == 2 else chl
    P += F.peppercorns(L, F.scatter(73, 30, lambda x, y: 1.3 < math.hypot(x, y) < 2.0, -2, 2, -2, 2, .26), z)[:L(0, 0, 0, 9)]
    fp = F.scatter(74, 8, lambda x, y: math.hypot(x, y) < .72, -.8, .8, -.8, .8, .42)
    for x, y in fp[:L(0, 0, 2, 5)]:
        a = rng.uniform(0, 360)
        pts = G.spline([(-.2, -.05, 0), (-.07, .07, .045), (.08, -.04, .045), (.2, .05, 0)], L(0, 4, 6, 8))
        pts = pts + (x, y, z + .03)
        P.append(G.tube(pts, .075, L(0, 4, 5, 6), "butter_hi", flat=.55).rz(a, (x, y, z)))
    for x, y in fp[5:5 + L(0, 0, 1, 3)]:
        P += F.goji(L, x, y, z + .03, rng.uniform(0, 180))
    P += F.bubbles(L, F.scatter(75, 20, lambda x, y: 1.3 < math.hypot(x, y) < 2.0, -2, 2, -2, 2, .25), z, "mala")[:L(0, 0, 0, 5)]
    return P
