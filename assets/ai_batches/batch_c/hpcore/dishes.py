"""Group 2 - hero plated dishes."""
import math
import random
import numpy as np
from . import geom as G
from . import garnish as F

PI, TAU = math.pi, math.tau


def leaf_poly(length, width, teeth):
    """Serrated shiso leaf outline, base at origin, pointing +x."""
    top = []
    for i in range(1, teeth + 1):
        t = i / (teeth + 1)
        w = width * math.sin(PI * t ** .8)
        top.append((length * t, w * (1.0 if i % 2 else .78)))
    return [(0, 0)] + [(x, -y) for x, y in top] + [(length, 0)] + top[::-1]


# ------------------------------------------------------------------ 6. wagyu beef rose
def petal(L, ang, r0, r1, z0, z1, spread, c, t=.055, streak_seed=0):
    nu, nv = L(2, 3, 4, 7), L(2, 3, 5, 8)
    a0 = math.radians(ang)

    def pt(u, v, off):
        vv = .06 + .94 * v
        r = r0 + (r1 - r0) * vv ** 1.5 + off
        r += .05 * math.sin(vv * PI) - (.035 * u * u)
        width = spread * (.45 + .55 * math.sin(min(1.0, v * 1.15) * PI / 2)) * (1 - .12 * v ** 4)
        a = a0 + u * width
        z = z0 + (z1 - z0) * math.sin(vv * PI * .5) - (z1 - z0) * .2 * v ** 2 * u * u
        return (r * math.cos(a), r * math.sin(a), z)

    us = [-1 + 2 * i / (nu - 1) for i in range(nu)]
    rings = []
    for j in range(nv):
        v = j / (nv - 1)
        rings.append([pt(u, v, t / 2) for u in us] + [pt(u, v, -t / 2) for u in us[::-1]])
    out = [G.loft(rings, c)]
    if L.i >= 1:          # fat cap along the petal lip
        edge = [pt(u, 1.0, 0) for u in np.linspace(-.98, .98, L(0, 3, 5, 9))]
        out.append(G.tube(edge, .034, L(0, 3, 4, 6), "fat"))
    rng = random.Random(streak_seed)
    for k in range(L(0, 0, 1, 2)):
        u0 = rng.uniform(-.6, .6) if L.i == 2 else (-.45 + .9 * k + rng.uniform(-.15, .15))
        m = L(0, 0, 5, 9)
        line = [pt(u0 + .22 * math.sin(3.5 * s + streak_seed) * s, s, t / 2) for s in np.linspace(.18, .95, m)]
        out.append(G.tube(line, [.008] + [.022] * (m - 2) + [.006], L(0, 0, 4, 5), "fat"))
    return out


def wagyu(L):
    P = []
    b = L(0, .02, .035, .045)
    P.append(G.slab(1.3, 1.3, 0, .2, .42, L.k, "black_lq", bevel=b, bs=L.bs))
    if L.i >= 1:
        P.append(G.frame_rr(1.21, 1.21, .36, L.k, .06, .18, .225, "gold", bevel=.012 if L.i >= 2 else 0))
    if L.i >= 2:
        P.append(G.frame_rr(1.3, 1.3, .42, L.k, .06, .16, .25, "black_lq", bevel=.02))
    # serrated shiso leaves tucked under the rose
    for j, a in enumerate((215, 325, 95, 35)[:L(2, 3, 4, 4)]):
        poly = leaf_poly(1.18, .4, L(1, 3, 5, 11))
        lf = G.prism(poly, .19 + .004 * j, .245 + .004 * j, "shiso").rz(a)
        P.append(lf)
        if L.i >= 2:
            P.append(G.tube([(0, 0, .248), (.55, 0, .262), (1.05, 0, .248)], [.022, .016, .005], L(0, 0, 3, 5),
                            "scallion_lt").rz(a))
    # rose: rings of cupped petals
    rings = [  # count per LOD, base r, lip r, base z, lip z, half-angle, phase, colour
        ((5, 6, 7, 7), .42, 1.0, .15, .56, .50, 0, "beef"),
        ((4, 5, 6, 7), .30, .72, .2, .84, .60, 33, "beef_dk"),
        ((3, 3, 4, 5), .16, .46, .28, 1.04, .84, 75, "beef"),
        ((0, 2, 2, 3), .06, .22, .33, 1.17, 1.45, 10, "beef_dk"),
    ]
    k = 0
    for counts, r0, r1, z0, z1, spread, phase, col in rings:
        n = counts[L.i]
        for i in range(n):
            P += petal(L, phase + 360 * i / n, r0, r1, z0 + .003 * i, z1 - .012 * (i % 3), spread * 5.6 / max(n, 2) if n > 5
                       else spread * (1.15 if L.i == 0 else 1.0), col, t=L(.09, .07, .058, .055), streak_seed=k)
            k += 1
    P.append(G.lathe([(0, .15), (.47, .25), (.2, .66), (0, 1.2 if L.i == 0 else .99)], L(6, 8, 12, 20), "beef"))
    # gold leaf flakes riding on petal lips and the plate
    rng = random.Random(9)
    spots = [(0, .02, 1.17 if L.i == 0 else 1.0), (.95, -.72, .215), (-.45, -.58, .82), (.1, -.99, .545),
             (-.98, .1, .545), (.66, .25, .82), (-.9, -.85, .215), (.5, .86, .545)]
    for x, y, z in spots[:L(2, 3, 6, 8)]:
        m = L(3, 4, 6, 7)
        poly = [(x + rng.uniform(.06, .11) * math.cos(TAU * i / m), y + rng.uniform(.06, .11) * math.sin(TAU * i / m))
                for i in range(m)]
        P.append(G.prism(poly, z - .03, z + .025, "gold"))
    return P


# ------------------------------------------------------------------ 7. king crab platter
def ice_chunk(L, rng, x, y, z, s):
    p = G.ellipsoid((0, 0, 0), s, s * rng.uniform(.75, 1.1), s * rng.uniform(.6, .9), L(4, 4, 4, 6), L(2, 2, 2, 4), "ice")
    jit = np.array([[rng.uniform(.82, 1.18) for _ in range(3)] for _ in range(len(p.v))])
    p.v = p.v * jit
    return p.rz(rng.uniform(0, 90)).rx(rng.uniform(-25, 25)).move(x, y, z)


def crab_leg(L, pts, r, seed):
    """Three jointed segments through 4 control points, red shell over a pale underside."""
    P = []
    sides = L(3, 5, 6, 10)
    n = L(2, 2, 3, 7)
    profs = [[.7, 1.08, 1.0, .66], [.635, .9, .82, .58], [.545, .5, .3, 0]]
    for k in range(3):
        a, b = np.array(pts[k], float), np.array(pts[k + 1], float)
        mid = (a + b) / 2 + (0, 0, .055 if k < 2 else .03)
        path = G.spline([a, mid, b], n)
        rad = list(np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, 4), profs[k]) * r)
        if L.i == 0:
            path, rad = np.array([a, mid, b]), [r * .7, r * .95, r * .45 if k < 2 else 0]
        P.append(G.tube(path, rad, sides, "crab"))
        if L.i >= 2 or (L.i == 1 and k < 1):
            low = path + np.array([0, 0, -.001]) - np.array([[0, 0, q * .42] for q in rad])
            P.append(G.tube(low, [q * .72 for q in rad], L(0, 4, 4, 7), "crab_white"))
        if L.i >= 2 and k < 2:
            P.append(G.ellipsoid(tuple(b), r * .62, r * .62, r * .6, L(0, 0, 5, 10), L(0, 0, 3, 6), "crab_white"))
        if L.i == 3 and k < 2:
            rng = random.Random(seed * 7 + k)
            for i in range(2, n - 1, 2):
                for side in (-1, 1):
                    base = path[i] + (rng.uniform(-.02, .02), side * rad[i] * .45, rad[i] * .72)
                    P.append(G.tube([base - (0, 0, .03), base + (.015, side * .035, .07)], [.03, 0], 5, "crab"))
    if L.i >= 1:          # exposed meat at the cut end
        a, b = np.array(pts[0], float), np.array(pts[1], float)
        d = (b - a) / np.linalg.norm(b - a)
        P.append(G.tube([a - d * .05, a + d * .03], r * .63, L(0, 6, 10, 16), "crab_white"))
    return P


def crab(L):
    P = []
    seg = L(8, 12, 22, 32)
    if L.i == 0:
        prof = [(0, 0), (.78, 0), (1.0, .34), (.84, .18), (0, .15)]
    elif L.i <= 2:
        prof = [(0, 0), (.78, 0), (.93, .12), (1.0, .34), (.93, .34), (.84, .18), (0, .15)]
    else:
        prof = [(0, 0), (.74, 0), (.79, .035), (.9, .09), (.975, .22), (1.0, .32), (.975, .35), (.94, .34),
                (.9, .26), (.84, .19), (.7, .16), (0, .15)]
    P.append(G.lathe(prof, seg, "ceramic", sx=1.6, sy=1.2))
    if L.i >= 1:
        P.append(G.lathe([(.93, .315), (1.006, .315), (.988, .372), (.945, .37)], seg, "gold", sx=1.6, sy=1.2, closed=True))
    rng = random.Random(17)
    pts = F.scatter(18, 90, lambda x, y: (x / 1.3) ** 2 + (y / .95) ** 2 < 1, -1.4, 1.4, -1.05, 1.05, .2)
    for i, (x, y) in enumerate(pts[:L(2, 12, 34, 56)]):
        P.append(ice_chunk(L, rng, x, y, .19 + (.045 if i % 3 == 0 else 0), L(.34, .24, .19, .15)))
    # fanned legs
    legs = [  # hip, knee, ankle, tip
        [(-.12, .3, .52), (-.66, .55, .72), (-1.06, .38, .66), (-1.45, -.02, .46)],
        [(-.16, .02, .55), (-.62, -.08, .78), (-.98, -.38, .66), (-1.2, -.82, .42)],
        [(.12, .28, .53), (.64, .55, .74), (1.08, .36, .68), (1.46, -.04, .46)],
        [(.16, .02, .56), (.6, -.04, .8), (.94, -.3, .7), (1.32, -.56, .46)],
        [(-.06, -.12, .66), (-.34, -.38, .86), (-.42, -.68, .68), (-.3, -.98, .42)],
        [(.04, .12, .68), (.3, .46, .92), (.66, .72, .76), (.98, .78, .46)],
    ]
    for i, leg in enumerate(legs[:L(4, 4, 6, 6)]):
        P += crab_leg(L, leg, L(.15, .14, .135, .135), i)
    # body hub and raised claw
    P.append(G.ellipsoid((0, .18, .55), .42, .36, .26, L(4, 8, 12, 22), L(2, 4, 7, 12), "crab"))
    P.append(G.tube([(0, .3, .6), (-.08, .52, .92), (-.12, .48, 1.0)], [.12, .11, .09], L(3, 5, 8, 12), "crab"))
    P.append(G.ellipsoid((-.14, .44, 1.06), .26, .17, .2, L(4, 8, 12, 20), L(2, 4, 7, 11), "crab").ry(-18, (-.14, .44, 1.06)))
    for up in (1, -1):
        pin = [(.02, .44, 1.06 + up * .08), (.24, .42, 1.08 + up * .15), (.44, .38, 1.1 + up * .045)]
        P.append(G.tube(pin if L.i == 0 else G.spline(pin, L(0, 3, 6, 10)), [.09, .065, 0], L(3, 4, 7, 10),
                        "crab" if up > 0 else "crab_white"))
    # lemon wedges
    for x, y, a in ((-.78, -.66, 18), (-.42, -.82, -28), (1.02, .62, 140))[:L(1, 2, 3, 3)]:
        m = L(3, 4, 6, 16)
        r = .27
        arc = [(r * math.cos(PI * i / (m - 1)), r * math.sin(PI * i / (m - 1))) for i in range(m)]
        w = [G.prism(arc, -.075, .075, "lemon_lt")]
        if L.i >= 1:
            w.append(G.tube([(px, py, 0) for px, py in arc], [.035] + [.055] * (m - 2) + [.035], L(0, 4, 6, 10), "lemon"))
        if L.i >= 2:
            for ang in (45, 90, 135):
                t = math.radians(ang)
                w.append(G.tube([(0, .015, 0), (r * .85 * math.cos(t), r * .85 * math.sin(t), 0)], .012,
                                L(0, 0, 3, 5), "cream").scale(1, 1, 6.4))
        if L.i == 0:
            for q in w:
                q.c = "lemon"
        for q in w:
            q.rx(72).rz(a).move(x, y, .43)
        P += w
        P.append(ice_chunk(L, rng, x, y, .29, .2))
    # dipping bowl, front right
    bx, by = .82, -.66
    bowl = [(0, .13), (.24, .13), (.38, .56), (.32, .57), (0, .34)]
    if L.i >= 2:
        bowl = [(0, .135), (.2, .135), (.22, .23), (.32, .34), (.38, .54), (.365, .575), (.33, .57), (.3, .5),
                (.22, .36), (0, .32)]
    P.append(G.lathe(bowl, L(8, 10, 14, 32), "lacquer", (bx, by, 0)))
    P.append(G.lathe([(0, .34), (.3, .51), (0, .51)], L(8, 10, 14, 32), "soy", (bx, by, 0)))
    if L.i >= 2:
        for dx, dy in ((-.08, .04), (.1, -.03), (0, -.12))[:L(0, 0, 3, 3)]:
            P += F.scallion(L, bx + dx, by + dy, .52, .7, spin=dx * 300)
    return P


# ------------------------------------------------------------------ 8. imperial dragon tower
def plate_tier(L, R, z, c="gold"):
    seg = L(8, 12, 16, 32)
    if L.i <= 1:
        prof = [(0, z - .14), (R * .82, z - .14), (R, z + .06), (0, z)]
    elif L.i == 2:
        prof = [(0, z - .16), (R * .8, z - .13), (R, z + .02), (R * .985, z + .085), (R * .92, z + .07), (R * .83, z), (0, z)]
    else:
        prof = [(0, z - .17), (R * .5, z - .15), (R * .82, z - .12), (R * .96, z - .04), (R, z + .03),
                (R * .985, z + .08), (R * .94, z + .085), (R * .9, z + .02), (R * .82, z), (0, z)]
    out = [G.lathe(prof, seg, c)]
    if L.i == 3:
        out.append(G.ring(R * .84, R * .97, z - .1, z - .055, seg, "lacquer"))
    if L.i == 3:
        n = int(R * 14)
        for i in range(n):
            a = TAU * i / n
            out.append(G.ellipsoid((R * .985 * math.cos(a), R * .985 * math.sin(a), z + .065), .05, .05, .05,
                                   4, 3, "gold"))
    return out


def scallop(L, x, y, z, s=1.0):
    seg = L(6, 6, 8, 14)
    if L.i == 0:
        return [G.lathe([(0, z - .02), (.2 * s, z - .02), (.17 * s, z + .2 * s), (0, z + .2 * s)], seg, "scallop",
                        (x, y, 0))]
    prof = [(0, z - .02), (.17 * s, z - .02), (.21 * s, z + .07 * s), (.19 * s, z + .17 * s), (0, z + .2 * s)]
    if L.i >= 2:
        prof = [(0, z - .02), (.15 * s, z - .02), (.195 * s, z + .025 * s), (.215 * s, z + .09 * s),
                (.2 * s, z + .165 * s), (.14 * s, z + .2 * s), (0, z + .205 * s)]
    out = [G.lathe(prof, seg, "scallop", (x, y, 0))]
    out.append(G.lathe([(0, z + .17 * s), (.15 * s, z + .175 * s), (.11 * s, z + .225 * s), (0, z + .232 * s)], seg,
                       "sear", (x, y, 0)))
    if L.i == 3:
        for k in (-.06, .06):
            out.append(G.box(x + k * s, y, z + .228 * s, .025, .22 * s, .022 + k * .01, "soy").rz(35, (x, y, z)))
    return out


def wagyu_slice(L, x, y, z, ang, seed):
    n = L(2, 4, 5, 8)
    path = [(-.27 + .54 * i / n, .035 * math.sin(3 * PI * i / n + seed), .06 + .035 * math.sin(2 * PI * i / n))
            for i in range(n + 1)]
    out = [G.tube(path, .075, L(4, 4, 6, 10), "beef", flat=.75, up=(0, 0, 1))]
    for k in range(L(0, 1, 2, 3)):
        o = (-.035, 0, .035)[(k + 1) % 3]
        line = [(px, py + o + .012 * math.sin(9 * px + k), pz + .048) for px, py, pz in path]
        out.append(G.tube(line, [.008] + [.022] * (n - 1) + [.008], L(0, 3, 3, 4), "fat"))
    return [q.rz(ang).move(x, y, z) for q in out]


def lobster(L, z):
    """Curled lobster lying along the front of the bottom tier."""
    E = G.ellipsoid
    P = []
    ctrl = [(-.62, -.62, z + .17), (-.27, -.93, z + .25), (.17, -.98, z + .25), (.55, -.79, z + .2),
            (.8, -.52, z + .1)]
    n = L(3, 5, 8, 22)
    path = G.spline(ctrl, n)
    base = [float(np.interp(i / n, [0, .18, .5, .85, 1], [.17, .22, .17, .11, .075])) for i in range(n + 1)]
    if L.i >= 2:          # segmented shell
        base = [r * (1 + (.07 if i % 2 else -.04)) for i, r in enumerate(base)]
    P.append(G.tube(path, base, L(4, 5, 6, 10), "lobster"))
    end = path[-1]
    for k, a in enumerate((-45, -15, 15, 45)[:L(1, 3, 4, 4)]):
        fan = [(0, 0), (.3, -.11), (.34, 0), (.3, .11)] if L.i else [(0, 0), (.32, -.24), (.32, .24)]
        P.append(G.prism(fan, -.028 - .002 * k, .028 + .002 * k, "lobster").rz(48 + a * (L.i > 0)).move(*(end + (-.02, 0, 0))))
    head = path[0]
    for s in (-1, 1):
        arm_end = head + ((-.3, .08, .05) if s > 0 else (-.02, -.3, .05))
        P.append(G.tube([head, (head + arm_end) / 2 + (0, 0, .09), arm_end], [.075, .065, .055], L(3, 4, 6, 8), "lobster"))
        c = arm_end + ((-.13, .1, .02) if s > 0 else (-.13, -.07, .02))
        P.append(E(tuple(c), .2, .12, .095, L(4, 6, 10, 18), L(2, 3, 6, 10), "lobster")
                 .rz(-35 if s > 0 else 35, tuple(c)))
        if L.i >= 2:
            d = (c - arm_end) / np.linalg.norm(c - arm_end)
            for side in (-1, 1):
                nrm = np.array([-d[1], d[0], 0]) * side
                P.append(G.tube([c + d * .08 + nrm * .05, c + d * .24 + nrm * .075, c + d * .33 + nrm * .012],
                                [.052, .036, 0], L(0, 0, 5, 8), "lobster"))
        if L.i >= 2:
            ant = [head + (-.04, s * .05, .1), head + (-.2, .26 + s * .1, .34), head + (.06, .46 + s * .14, .36)]
            P.append(G.tube(G.spline(ant, L(0, 3, 8, 14)), .016, L(0, 3, 4, 5), "lobster"))
            P.append(E(tuple(head + (-.1, s * .09 - .05, .13)), .04, .04, .04, L(0, 4, 8, 10), L(0, 2, 4, 6), "eye"))
    if L.i >= 2:
        for i in range(2, n - 2, L(1, 1, 3, 5)):
            p = path[i]
            out_dir = np.array([p[0], p[1], 0])
            out_dir /= np.linalg.norm(out_dir)
            P.append(G.tube([p + (0, 0, -.05), p + out_dir * .24 + (0, 0, -.05), p + out_dir * .3 + (0, 0, -.19)],
                            [.035, .026, 0], L(0, 0, 4, 6), "lobster"))
    return P


def tower(L):
    P = []
    E = G.ellipsoid
    # dry-ice cloud base
    rng = random.Random(23)
    n = L(4, 6, 9, 14)
    cbase = [(0, 0), (1.18, 0), (0, .42)] if L.i == 0 else [(0, 0), (1.18, 0), (1.05, .34), (0, .42)]
    P.append(G.lathe(cbase, L(8, 10, 14, 24), "cloud"))
    for i in range(n):
        a = TAU * i / n + .25
        r = rng.uniform(.33, .46) if L.i else .52
        P.append(E((L(1.04, 1.16, 1.11, 1.08) * math.cos(a), L(1.04, 1.16, 1.11, 1.08) * math.sin(a), r * .5), r, r, r * .62, L(4, 6, 7, 10), L(2, 3, 4, 6),
                   "cloud"))
    for i in range(L(0, 0, 0, 10)):
        a = TAU * i / L(1, 1, 1, 10) + .6
        r = rng.uniform(.2, .3)
        P.append(E((1.28 * math.cos(a), 1.28 * math.sin(a), r * .55), r, r, r * .6, L(0, 0, 6, 8), L(0, 0, 3, 4), "cloud"))
    # central column and three tiers
    col = [(0, .3), (.24, .3), (.13, .6), (.13, 3.18), (0, 3.23)]
    if L.i >= 2:
        col = [(0, .3), (.3, .3), (.14, .52), (.13, 1.1), (.22, 1.25), (.13, 1.4), (.12, 2.2), (.19, 2.34),
               (.11, 2.48), (.1, 3.0), (0, 3.1)]
    P.append(G.lathe(col, L(6, 8, 10, 24), "gold"))
    z1, z2, z3 = .72, 1.82, 2.8
    for R_, z in ((1.34, z1), (1.0, z2), (.66, z3)):
        P += plate_tier(L, R_, z)
    P += lobster(L, z1)
    for k, a in enumerate((20, 75, 130, 180, 210)[:L(1, 2, 3, 4)]):
        t = math.radians(a)
        P += scallop(L, .94 * math.cos(t), .94 * math.sin(t), z1, 1.15)
    for k, a in enumerate((270, 30, 150, 90)[:L(1, 2, 3, 4)]):
        t = math.radians(a)
        P += wagyu_slice(L, .62 * math.cos(t), .62 * math.sin(t), z2, a + 90, k)
    for a in (330, 210, 90, 30, 150)[:L(1, 1, 3, 4)]:
        t = math.radians(a)
        P += scallop(L, .6 * math.cos(t), .6 * math.sin(t), z2 + (.07 if L.i == 3 and a in (30, 150) else 0), .95)
    for a in (270, 30, 150)[:L(0, 2, 2, 3)]:
        t = math.radians(a)
        P += scallop(L, .37 * math.cos(t), .37 * math.sin(t), z3, .85)
    if L.i >= 2:
        for R_, z, m in ((1.34, z1, 7), (1.0, z2, 6)):
            for i in range(m - 1 if L.i == 3 else 2):
                a = TAU * i / m + .15
                P.append(E((.35 * math.cos(a) * R_, .35 * math.sin(a) * R_, z + .03), .2, .09, .045, L(0, 0, 4, 8),
                           L(0, 0, 3, 4), "shiso").rz(math.degrees(a), (.35 * math.cos(a) * R_, .35 * math.sin(a) * R_, z)))
    # crown: flaming pearl with a little dragon coiled round the spire
    pz = 3.38
    P.append(E((0, 0, pz), .23, .23, .23, L(4, 8, 14, 22), L(2, 4, 8, 14), "gold_glow"))
    if L.i >= 1:
        P.append(G.lathe([(0, 2.98), (.09, 2.98), (.2, 3.16), (0, 3.2)], L(4, 6, 10, 18), "gold"))
    for j, (dx, dy) in enumerate(((0, 0), (-.13, 0), (.13, 0), (0, .13), (0, -.13))[:L(1, 1, 3, 5)]):
        a = np.array([dx, dy, pz + (.14 if j == 0 else .02)])
        top = 3.8 if j == 0 else pz + .27
        P.append(G.tube([a, a + (.05, 0, (top - a[2]) * .55), (dx * 1.3 - .02, dy * 1.3, top)],
                        [.1 if j == 0 else .065, .06 if j == 0 else .04, 0], L(3, 4, 6, 9), "flame"))
    if L.i >= 2:
        m = L(0, 10, 16, 32)
        turns = 1.6
        coil = []
        for i in range(m + 1):
            s = i / m
            a = -PI / 2 + turns * TAU * (s - 1)
            r = .13 + .16 * math.sin(PI * min(1, s * 1.1)) + .02
            coil.append((r * math.cos(a), r * math.sin(a), z3 - .02 + .46 * s))
        P.append(G.tube(coil, [.02] + [.072] * (m - 1) + [.085], L(0, 4, 4, 7), "gold"))
        h = np.array(coil[-1])
        P.append(E(tuple(h + (.08, -.03, .04)), .14, .1, .1, L(0, 6, 10, 16), L(0, 3, 6, 9), "gold"))
        for s in (-1, 1):
            P.append(G.tube([h + (.05, -.03 + s * .05, .1), h + (-.07, -.03 + s * .1, .24)], [.03, 0], L(0, 3, 4, 6),
                            "cream"))
            if L.i >= 2:
                P.append(E(tuple(h + (.15, -.03 + s * .07, .09)), .025, .025, .025, L(0, 0, 6, 8), L(0, 0, 3, 5), "ruby"))
    return P
