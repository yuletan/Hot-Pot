import math
import random
from . import geom as G


def scallion(L, x, y, z, s=1.0, tilt=0, spin=0):
    if L.i == 0:
        return [G.box(x, y, z, .2 * s, .12 * s, .07, "scallion").rz(spin, (x, y, z))]
    p = G.torus((x, y, z), .095 * s, .036 * s, L(0, 6, 8, 11), L(0, 3, 3, 5), "scallion")
    return [p.rx(tilt, (x, y, z)).rz(spin, (x, y, z))]


def berry(L, x, y, z, rx, ry, rz, c, spin=0):
    p = G.ellipsoid((x, y, z), rx, ry, rz, L(4, 6, 7, 10), L(2, 3, 4, 6), c)
    return [p.rz(spin, (x, y, z))]


def jujube(L, x, y, z, spin=0):
    return berry(L, x, y, z, .17, .12, .09, "jujube", spin)


def goji(L, x, y, z, spin=0):
    return berry(L, x, y, z, .095, .052, .05, "goji", spin)


def chili(L, x, y, z, spin=0, s=1.0):
    n = L(2, 3, 4, 6)
    pts = G.spline([(-.24, 0, 0), (-.06, .02, .03), (.12, .05, .015), (.27, .13, 0)], n)
    pts = pts * s + (x, y, z)
    rad = [.075 * s * (1 - (i / n) ** 2 * .9) for i in range(n)] + [0]
    out = [G.tube(pts, rad, L(3, 4, 5, 7), "chili")]
    if L.i >= 2:
        a = pts[0]
        out.append(G.tube([a + (.03, 0, 0), a + (-.05, -.01, .02), a + (-.11, -.04, .045)],
                          [.045 * s, .022 * s, .016 * s], L(3, 3, 4, 5), "green_dk"))
    return [p.rz(spin, (x, y, z)) for p in out]


def shiitake(L, x, y, z, s=1.0, spin=0):
    if L.i == 0:
        return [G.lathe([(0, -.04), (.22 * s, -.04), (0, .12 * s)], 6, "shroom", (x, y, z))]
    seg = L(6, 8, 10, 16)
    prof = [(0, -.05), (.17, -.05), (.235, .01), (.215, .065), (.15, .115), (0, .135)]
    if L.i == 1:
        prof = [(0, -.05), (.23, -.02), (.17, .09), (0, .13)]
    out = [G.lathe([(r * s, h * s) for r, h in prof], seg, "shroom", (x, y, z))]
    if L.i >= 2:
        for a in (spin, spin + 90):
            out.append(G.rbox(x, y, z + .122 * s, .25 * s, .05 * s, .04 * s + (a % 180) * .00002, .012, L,
                              "shroom_lt").rz(a, (x, y, z)))
    return out


def peppercorns(L, pts, z):
    n = L(0, 0, 7, 18)
    out = []
    for i, (x, y) in enumerate(pts[:n]):
        out.append(G.ellipsoid((x, y, z), .045, .045, .04, L(4, 4, 5, 6), L(2, 2, 3, 4), "jujube"))
    return out


def bubbles(L, pts, z, c):
    n = L(0, 0, 5, 14)
    out = []
    for i, (x, y) in enumerate(pts[:n]):
        r = .045 + .025 * ((i * 7) % 5) / 4
        out.append(G.ellipsoid((x, y, z - .004), r, r, r * .6, L(4, 4, 6, 8), L(2, 2, 3, 4), c))
    return out


def scatter(seed, n, ok, x0, x1, y0, y1, gap=.2):
    """Deterministic rejection sampling of n points satisfying ok(x, y)."""
    rng = random.Random(seed)
    pts = []
    for _ in range(6000):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if ok(x, y) and all(math.hypot(x - a, y - b) > gap for a, b in pts):
            pts.append((x, y))
            if len(pts) == n:
                break
    return pts
