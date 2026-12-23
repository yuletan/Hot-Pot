"""Group 3 - table perks, service props, crates and tycoon pads. Front = -Y."""
import math
import random
import numpy as np
from . import geom as G
from . import garnish as F

PI, TAU = math.pi, math.tau


def cyl(L, p0, p1, r, c, sides=None):
    return G.tube([p0, p1], r, sides or L(4, 6, 8, 12), c)


def bar(p0, p1, w, d, c):
    """Square beam between two points (12 tris)."""
    return G.tube([p0, p1], w / math.sqrt(2), 4, c, flat=1.0, phase=PI / 4)


def food_plate(L, x, y, z, kind, r=.3):
    seg = L(6, 8, 12, 18)
    prof = [(0, z - .01), (r * .72, z - .01), (r, z + .07), (0, z + .045)]
    if L.i == 3:
        prof = [(0, z - .01), (r * .66, z - .01), (r * .95, z + .045), (r, z + .075), (r * .93, z + .08),
                (r * .8, z + .045), (0, z + .042)]
    P = [G.lathe(prof, seg, "ceramic", (x, y, 0))]
    if kind == "pot" and L.i == 1:
        P = []          # the little pot sits straight on the tray at L
        z -= .03
    if L.i == 0:
        return P
    if kind == "rolls":
        for i in range(L(0, 2, 3, 5)):
            a = TAU * i / L(1, 2, 3, 5) + .4
            cx, cy = x + r * .38 * math.cos(a), y + r * .38 * math.sin(a)
            P.append(cyl(L, (cx - .06, cy, z + .1), (cx + .06, cy, z + .1), r * .2, "beef", L(3, 6, 8, 12)))
            if L.i >= 2:
                P.append(cyl(L, (cx - .068, cy, z + .1), (cx + .068, cy, z + .1), r * .09, "fat", 6))
    elif kind == "dumpling":
        for i in range(L(0, 2, 3, 4)):
            a = TAU * i / L(1, 2, 3, 4)
            cx, cy = x + r * .4 * math.cos(a), y + r * .4 * math.sin(a)
            P.append(G.ellipsoid((cx, cy, z + .1), r * .3, r * .24, r * .24, L(0, 6, 8, 12), L(0, 3, 4, 7), "dumpling"))
            if L.i == 3:
                P.append(G.ellipsoid((cx, cy, z + .1 + r * .22), r * .09, r * .05, r * .07, 6, 4, "dumpling"))
    elif kind == "greens":
        for i in range(L(0, 3, 5, 8)):
            a = TAU * i / L(1, 3, 5, 8) + 1
            cx, cy = x + r * .35 * math.cos(a), y + r * .35 * math.sin(a)
            P.append(G.ellipsoid((cx, cy, z + .09 + .015 * (i % 2)), r * .34, r * .2, r * .17, L(0, 4, 6, 10),
                                 L(0, 2, 4, 6), "scallion" if i % 2 else "green_dk"))
    elif kind == "pot":
        P.append(G.lathe([(0, z + .03), (r * .62, z + .03), (r * .82, z + .26), (r * .68, z + .26), (0, z + .2)],
                         seg, "steel", (x, y, 0)))
        P.append(G.lathe([(0, z + .17), (r * .7, z + .235), (0, z + .235)], seg, "mala", (x, y, 0)))
        if L.i == 3:
            P += F.scallion(L, x + .05, y, z + .245, .55)
            P += F.goji(L, x - .08, y + .04, z + .245)
    return P


# ------------------------------------------------------------------ 9. condiment set
def bottle(L, x, y, z, h, r, liquid):
    seg = L(6, 8, 14, 24)
    if L.i == 0:
        prof = [(0, z), (r, z), (r * .36, z + h * .82), (0, z + h * .82)]
    elif L.i == 1:
        prof = [(0, z), (r, z), (r, z + h * .58), (r * .35, z + h * .78), (r * .32, z + h * .9), (0, z + h * .9)]
    elif L.i == 2:
        prof = [(0, z), (r, z), (r, z + h * .58), (r * .34, z + h * .77), (r * .32, z + h * .9), (0, z + h * .9)]
    else:
        prof = [(0, z), (r * .86, z), (r, z + h * .05), (r, z + h * .55), (r * .9, z + h * .66),
                (r * .42, z + h * .76), (r * .32, z + h * .8), (r * .32, z + h * .9), (0, z + h * .9)]
    P = [G.lathe(prof, seg, liquid, (x, y, 0))]
    cap_top = z + h
    cap0 = z + (h * .78 if L.i == 0 else h * .87)
    if L.i == 0:
        P.append(G.lathe([(0, cap0), (r * .5, (cap0 + cap_top) / 2), (0, cap_top)], 4, "lacquer_hi", (x, y, 0)))
    else:
        P.append(G.disc(r * .42, cap0, cap_top, L(4, 8, 12, 20), "lacquer_hi", (x, y, 0), bevel=L(0, 0, .02, .03)))
    if L.i >= 1:
        P.append(G.ring(r * .9, r * 1.04, z + h * .2, z + h * .45, seg, "cream", (x, y, 0)))
    if L.i == 3:
        for dz in (.215, .435):
            P.append(G.ring(r * .95, r * 1.065, z + h * dz - .012, z + h * dz + .012, seg, "gold", (x, y, 0)))
        P.append(G.torus((x, y, z + h * .87), r * .42, .022, seg, L(0, 0, 5, 6), "gold"))
    return P


def condiments(L):
    P = []
    b = L(0, .015, .03, .045)
    P.append(G.slab(1.9, 1.2, 0, .14, .32, L.k, "wood", bevel=b, bs=L.bs) if L.i else G.box(0, 0, .07, 3.7, 2.3, .14, "wood"))
    if L.i == 0:
        P.append(G.shell_rr(1.9, 1.2, .32, L.k, [(0, .1), (.13, .1), (.05, .32)], "wood_dk", closed=True))
    else:
        P.append(G.frame_rr(1.9, 1.2, .32, L.k, .13, .1, .32, "wood_dk", bevel=b))
    if L.i >= 2:          # brass corner grips and side handles
        for s in (-1, 1):
            P.append(G.tube([(s * 1.82, -.35, .25), (s * 1.86, -.25, .43), (s * 1.86, .25, .43), (s * 1.82, .35, .25)],
                            .035, L(0, 0, 6, 10), "brass"))
        for i in range(-3, 4):
            P.append(G.box(i * .48, 0, .141, .018, 2.14, .012, "wood_dk"))
    z = .135
    P += bottle(L, -1.45, .55, z, 1.42, .28, "soy")
    P += bottle(L, -.78, .66, z, 1.25, .25, "vinegar")
    # three sauce bowls along the front
    seg = L(6, 8, 14, 24)
    for k, (x, sauce) in enumerate(((-1.25, "sesame"), (-.45, "chili"), (.35, "green_dk"))):
        y = -.55
        prof = [(0, z), (.2, z), (.36, z + .3), (.29, z + .31), (0, z + .18)]
        if L.i == 0:
            prof = [(0, z), (.2, z), (.36, z + .3), (0, z + .3)]
        if L.i == 3:
            prof = [(0, z), (.17, z), (.19, z + .035), (.3, z + .13), (.37, z + .29), (.355, z + .325),
                    (.32, z + .32), (.28, z + .25), (.2, z + .17), (0, z + .15)]
        P.append(G.lathe(prof, seg, "ceramic" if k != 1 else "lacquer_hi", (x, y, 0)))
        sz = .04 if L.i == 0 else 0
        P.append(G.lathe([(0, z + .16 + sz * 2), (.3 - sz, z + .27 + sz), (0, z + .27 + sz)], seg, sauce, (x, y, 0)))
        if L.i >= 2:
            if k == 0:
                for dx, dy in ((0, 0), (.1, .07), (-.09, .05), (.04, -.1), (-.05, -.07)):
                    P.append(G.ellipsoid((x + dx, y + dy, z + .272), .025, .015, .012, 6, 4, "cream"))
            elif k == 1:
                P += F.chili(L, x, y, z + .285, 40, .5)
            else:
                for dx, dy in ((-.08, .03), (.09, -.02), (0, -.1)):
                    P += F.scallion(L, x + dx, y + dy, z + .28, .7)
    # chopstick holder
    hx, hy = .02, .55
    holder = [(0, z), (.25, z), (.27, z + .82), (.21, z + .82), (0, z + .7)]
    if L.i == 0:
        holder = [(0, z), (.25, z), (.27, z + .82), (0, z + .82)]
    P.append(G.lathe(holder, L(6, 8, 14, 24), "lacquer", (hx, hy, 0)))
    if L.i >= 2:
        P.append(G.ring(.245, .285, z + .5, z + .62, L(6, 8, 14, 24), "gold", (hx, hy, 0)))
    rng = random.Random(4)
    spots = [(-.11, -.03), (.1, .04), (-.02, .12), (.03, -.11), (-.08, .08), (.11, -.07)]
    for i, (dx, dy) in enumerate(spots[:L(2, 3, 5, 6)]):
        p0 = (hx + dx * .5, hy + dy * .5, z + .55)
        p1 = (hx + dx * 1.8, hy + dy * 1.8, 1.9 - rng.uniform(0, .12) * (i > 0))
        if L.i == 0:
            P.append(bar(p0, p1, .06, .06, "wood_lt"))
        else:
            P.append(G.tube([p0, p1], [.028, .04], L(4, 4, 6, 8), "wood_lt"))
            if L.i >= 2:
                a, bb = np.array(p0), np.array(p1)
                P.append(cyl(L, a + (bb - a) * .84, a + (bb - a) * .89, .044, "lacquer_hi", 6))
    # brass refill teapot
    tx, ty = 1.2, .2
    body = [(0, z), (.42, z), (.58, z + .34), (.36, z + .74), (0, z + .78)]
    if L.i >= 2:
        body = [(0, z), (.36, z), (.39, z + .06), (.52, z + .14), (.595, z + .32), (.57, z + .5), (.46, z + .66),
                (.3, z + .73), (.27, z + .78), (0, z + .78)]
    P.append(G.lathe(body, L(8, 10, 20, 32), "brass", (tx, ty, 0)))
    if L.i >= 1:
        P.append(G.lathe([(0, z + .74), (.27, z + .75), (.2, z + .86), (.06, z + .9), (.1, z + .98), (0, z + 1.02)],
                         L(8, 8, 16, 24), "gold", (tx, ty, 0)))
    spout = [(tx - .45, ty - .1, z + .3), (tx - .72, ty - .24, z + .46), (tx - .83, ty - .33, z + .76),
             (tx - .92, ty - .39, z + .88)]
    if L.i == 0:
        P.append(G.tube([spout[0], spout[3]], [.11, .06], 3, "brass"))
    else:
        P.append(G.tube(G.spline(spout, L(0, 3, 8, 18)), [.13, .09, .065, .048], L(0, 5, 8, 12), "brass"))
    hd = [(tx - .34, ty + .02, z + .68), (tx - .28, ty + .02, z + 1.3), (tx, ty + .02, z + 1.48),
          (tx + .28, ty + .02, z + 1.3), (tx + .34, ty + .02, z + .68)]
    if L.i == 0:
        hd = [hd[0], hd[2], hd[4]]
    else:
        hd = G.spline(hd, L(0, 6, 12, 28))
    P.append(G.tube(hd, .045, L(3, 5, 8, 12), "brass"))
    if L.i >= 2:
        P.append(G.tube(G.spline([(tx - .17, ty + .02, z + 1.42), (tx, ty + .02, z + 1.485),
                                  (tx + .17, ty + .02, z + 1.42)], L(0, 0, 6, 12)), .07, L(0, 0, 8, 12), "wood_dk"))
        P.append(G.torus((tx, ty, z + .5), .575, .024, L(0, 0, 20, 32), L(0, 0, 5, 6), "gold"))
    return P


# ------------------------------------------------------------------ 10. rolling cart
def cart(L):
    P = []
    px, py = 1.45, .99
    levels = (.78, 1.82, 2.82)
    for i, z in enumerate(levels):
        P.append(G.slab(1.64, 1.17, z - .13, z, .22, L.k, "lacquer", bevel=L(0, .015, .03, .04), bs=L.bs)
                 if L.i else G.box(0, 0, z - .065, 3.28, 2.34, .13, "lacquer"))
        if L.i == 1 and i == 2 or L.i >= 2:          # brass gallery rail
            path = [(x, y, z + .2) for x, y in G.rrect(1.58, 1.11, .2, L(0, 2, 2, 6))]
            P.append(G.tube(path, .032, L(0, 3, 4, 8), "brass", closed=True))
            stanchions = [(x, y) for x in (-.55, .55) for y in (-1.11, 1.11)]
            stanchions += [(x, y) for x in (-1.58, 1.58) for y in (-.45, .45)]
            if L.i == 1:
                stanchions = [(-1.58, 0), (1.58, 0), (0, -1.11), (0, 1.11)]
            for x, y in stanchions:
                P.append(cyl(L, (x, y, z - .05), (x, y, z + .2), .026, "brass", L(0, 3, 3, 8)))
        if L.i == 3 or (L.i == 2 and i == 2):
            P.append(G.frame_rr(1.66, 1.19, .23, L.k, .07, z - .1, z - .04, "gold"))
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * px, sy * py
            if L.i == 0:
                P.append(G.box(x, y, 1.7, .14, .14, 2.76, "brass"))
            else:
                P.append(cyl(L, (x, y, .42), (x, y, 3.04), .072, "brass", L(0, 6, 8, 14)))
                if L.i >= 2:
                    P.append(G.ellipsoid((x, y, 3.04), .1, .1, .1, L(0, 6, 8, 14), L(0, 3, 4, 8), "gold"))
            # caster
            seg = L(8, 8, 12, 28)
            wheel = G.disc(.23, -.08, .08, seg, "charcoal", bevel=L(0, 0, 0, .05)).rx(90).move(x, y, .23)
            P.append(wheel)
            if L.i >= 2:
                for s in (-1, 1):
                    P.append(G.box(x, y + s * .11, .36, .13, .05, .3, "steel_dk"))
            elif L.i == 1:
                P.append(G.box(x, y, .36, .13, .24, .3, "steel_dk"))
                P.append(G.box(x, y, .49, .2, .3, .08, "steel_dk"))
            if L.i == 3:
                P.append(cyl(L, (x, y - .16, .23), (x, y + .16, .23), .08, "gold", L(0, 0, 8, 14)))
    # push handle, fixed to both rear (+X) posts
    hp = [(px, -py, 2.86), (1.82, -py, 3.1), (1.95, -.7, 3.14), (1.95, .7, 3.14), (1.82, py, 3.1), (px, py, 2.86)]
    if L.i == 0:
        for a, b in zip((hp[0], hp[2], hp[3]), (hp[2], hp[3], hp[5])):
            P.append(bar(a, b, .13, .13, "brass"))
    else:
        P.append(G.tube(G.spline(hp, L(0, 10, 15, 30)), .07, L(0, 4, 6, 12), "brass"))
        P.append(cyl(L, (1.95, -.45, 3.14), (1.95, .45, 3.14), .1, "black_lq", L(0, 6, 10, 14)))
    # silver cloche on the top deck
    z = levels[2]
    cx, cr = -.3, .7
    if L.i >= 1:
        P.append(G.disc(cr + .12, z - .02, z + .08, L(8, 12, 20, 32), "ceramic", (cx, 0, 0), bevel=L(0, 0, 0, .03)))
    n = L(1, 2, 4, 9)
    dome = [(0, z - .01), (cr, z - .01)] if L.i == 0 else [(0, z + .05), (cr, z + .05)]
    if L.i >= 2:
        dome += [(cr + .035, z + .09), (cr, z + .13)]
    for i in range(1, n + 1):
        a = PI / 2 * i / (n + 1)
        dome.append((cr * math.cos(a), z + .08 + .86 * math.sin(a)))
    dome.append((0, z + .96))
    P.append(G.lathe(dome, L(8, 12, 20, 32), "steel", (cx, 0, 0)))
    P.append(G.ellipsoid((cx, 0, z + 1.05), .14, .14, .13, L(4, 6, 10, 20), L(2, 3, 5, 10), "gold"))
    P += food_plate(L, .98, -.35, z, "rolls", .42)
    if L.i >= 2:
        P += food_plate(L, .98, .5, z, "dumpling", .36)
    spots = [(-.8, -.2, levels[1], "dumpling"), (.6, .1, levels[1], "greens"), (-.3, .2, levels[0], "pot"),
             (.95, -.25, levels[0], "rolls"), (-1.05, -.35, levels[0], "greens")]
    for x, y, zz, kind in spots[:L(1, 1, 3, 5)]:
        P += food_plate(L, x, y, zz, kind, .46)
    return P


# ------------------------------------------------------------------ 11. delivery robot
def robot(L):
    P = []
    E = G.ellipsoid
    seg = L(8, 12, 18, 32)
    base = [(0, 0), (1.18, 0), (1.4, .55), (1.0, 1.45), (0, 1.6)]
    if L.i in (1, 2):
        base = [(0, .08), (1.1, .08), (1.35, .25), (1.4, .65), (1.22, 1.2), (.8, 1.52), (0, 1.62)]
    elif L.i == 3:
        base = [(0, .08), (1.04, .08), (1.2, .12), (1.33, .25), (1.4, .5), (1.39, .75), (1.3, 1.03), (1.14, 1.27),
                (.92, 1.45), (.62, 1.57), (.3, 1.62), (0, 1.63)]
    P.append(G.lathe(base, seg, "white"))
    if L.i:
        P.append(G.disc(1.14, 0, .14, seg, "charcoal"))
    if L.i == 0:
        P.append(G.lathe([(1.26, .34), (1.42, .42), (1.3, .52)], seg, "cyan_glow", closed=True))
    else:
        P.append(G.ring(1.22, 1.4, .34, .5, seg, "cyan_glow", bevel=L(0, 0, 0, .05)))
    if L.i == 3:
        for z, r in ((1.02, 1.31), (.19, 1.28)):
            P.append(G.torus((0, 0, z), r, .028, seg, L(0, 0, 5, 8), "steel"))
    if L.i >= 2:
        for a in (-118, -90, -62):          # front sensor lenses
            t = math.radians(a)
            P.append(E((1.34 * math.cos(t), 1.34 * math.sin(t), .76), .09, .09, .09, L(0, 0, 6, 14), L(0, 0, 3, 8), "screen"))
    # spine and side rails
    for s in (-1, 1):
        if L.i <= 1:
            P.append(G.box(s * .86, .66, 2.9, .24, .3, 3.3, "white"))
        else:
            P.append(G.superellipsoid((s * .86, .66, 2.9), .14, .19, 1.7, L(0, 8, 8, 20), L(0, 6, 6, 14), .45, "white"))
    P.append(G.box(0, .74, 2.9, 1.66, .12, 3.2, "steel") if L.i == 0 else
             G.slab(.84, .07, 1.3, 4.5, .05, max(1, L.k // 2), "steel", (0, .74, 0), .03, L.bs))
    # three lit trays, each carrying hot-pot plates
    for j, z in enumerate((2.0, 2.94, 3.88)):
        P.append(G.box(0, -.04, z - .065, 1.72, 1.5, .13, "white") if L.i == 0 else
                 G.slab(.86, .75, z - .13, z, .24, max(1, L.k - 1), "white", (0, -.04, 0), .04, L.bs))
        if L.i == 0:
            P.append(G.lathe([(0, z - .02), (.38, z + .3), (0, z + .3)], 6, ["mala", "tomato", "mala"][j], (0, -.18, 0)))
            continue
        P.append(G.box(0, -.77, z - .075, 1.2, .08, .05, "cyan_glow"))
        if L.i == 3:
            P.append(G.frame_rr(.89, .78, .26, L.k, .09, z - .03, z + .05, "steel", (0, -.04, 0), .015))
        if L.i == 1:
            P += food_plate(L, -.05 if j != 1 else .28, -.18, z, "pot", .42)

        else:
            P += food_plate(L, -.34 if j != 1 else .34, -.2, z, "pot", .4)
            P += food_plate(L, .42 if j != 1 else -.42, -.1, z, ["rolls", "greens", "dumpling"][j], .32)
    # neck and head with screen face
    hz = 5.02
    if L.i >= 1:
        P.append(G.disc(.42, 4.25, 4.55, L(6, 8, 14, 24), "steel", (0, .3, 0)))
        P.append(G.slab(.98, .3, 4.34, 4.52, .15, max(1, L.k - 1), "white", (0, .55, 0), .04, L.bs) if L.i >= 2 else
                 G.box(0, .55, 4.43, 1.96, .6, .18, "white"))
    P.append(G.superellipsoid((0, .16, hz), 1.12, .8, .68, L(8, 12, 18, 32), L(4, 6, 10, 14), .62, "white"))
    if L.i == 0:
        P.append(G.box(0, -.62, hz - .02, 1.6, .14, .86, "screen"))
    else:
        P.append(G.superellipsoid((0, -.56, hz - .02), .88, .14, .47, L(0, 8, 14, 26), L(0, 4, 8, 11), .5, "screen"))
    fy = -.72
    for s in (-1, 1):
        if L.i == 0:
            P.append(G.box(s * .36, fy + .02, hz + .05, .26, .08, .16, "eye_glow"))
        else:
            arc = [(s * .37 + .19 * math.cos(a), fy + .015, hz - .04 + .17 * math.sin(a))
                   for a in np.linspace(.25, PI - .25, L(0, 4, 9, 16))]
            P.append(G.tube(arc, .052, L(0, 4, 6, 10), "eye_glow"))
    if L.i >= 1:
        smile = [(.14 * math.cos(a), fy + .015, hz - .13 + .09 * math.sin(a))
                 for a in np.linspace(PI + .4, TAU - .4, L(0, 4, 7, 14))]
        P.append(G.tube(smile, .025, L(0, 3, 5, 8), "eye_glow"))
    if L.i >= 2:
        for s in (-1, 1):
            P.append(E((s * .64, fy + .03, hz - .14), .1, .03, .05, L(0, 0, 10, 16), L(0, 0, 4, 6), "goji"))
            P.append(G.aim(G.disc(.24, 0, .16, L(0, 0, 10, 24), "steel", bevel=L(0, 0, 0, .04)), (s, 0, 0), (s * 1.06, .16, hz)))
            P.append(G.aim(G.torus((0, 0, 0), .15, .035, L(0, 0, 10, 24), L(0, 0, 4, 8), "cyan_glow"), (s, 0, 0),
                           (s * 1.22, .16, hz)))
    # golden cat ears
    for s in (-1, 1):
        n = L(4, 4, 8, 14)
        tip = (s * .82, .14, 6.2)
        P.append(G.tube([(s * .58, .16, 5.52), (s * .68, .15, 5.88), tip], [.37, .2, 0] if L.i else [.37, .19, 0],
                        n, "gold", flat=1.0, up=(1, 0, 0)))
        if L.i >= 1:
            P.append(G.tube([(s * .6, -.04, 5.6), (s * .7, -.01, 5.86), (s * .77, .06, 6.04)], [.17, .1, 0],
                            L(0, 3, 6, 10), "lacquer_hi"))
    return P


# ------------------------------------------------------------------ 12. companion bear plushie
def plushie(L):
    P = []
    seg, rg = L(6, 8, 14, 32), L(4, 4, 8, 13)
    ss, sr = L(4, 6, 10, 20), L(2, 3, 6, 10)

    def E(c, rx, ry, rz, col="bear", small=False):
        return G.ellipsoid(c, rx, ry, rz, ss if small else seg, sr if small else rg, col)

    P.append(E((0, .12, 1.28), .86, .72, 1.0))
    P.append(E((0, -.02, 2.8), .9, .76, .8))
    P.append(E((0, -.47, 1.25), .54, .2, .66, "bear_cream"))
    P.append(E((0, -.66, 2.58), .42, .28, .3, "bear_cream", True))
    P.append(E((0, -.91, 2.68), .15, .1, .11, "eye", True))
    for s in (-1, 1):
        P.append(E((s * .66, .02, 3.45), .35, .2, .34, "bear", L.i == 0))
        if L.i >= 1:
            P.append(E((s * .66, -.14, 3.45), .2, .09, .19, "bear_cream", True))
        if L.i == 0:
            P.append(G.ellipsoid((s * .32, -.69, 2.98), .12, .1, .13, 4, 2, "eye"))
        else:
            P.append(E((s * .31, -.7, 2.98), .11, .085, .125, "eye", True))
        if L.i >= 2:
            P.append(G.ellipsoid((s * .275, -.775, 3.03), .032, .02, .034, L(0, 0, 8, 12), L(0, 0, 4, 6), "white"))
        # arm + paw
        arm = [(s * .55, .02, 2.0), (s * .98, -.15, 1.66), (s * 1.1, -.48, 1.22)]
        P.append(G.tube(arm if L.i == 0 else G.spline(arm, L(0, 4, 6, 12)), [.27, .3, .27], L(4, 6, 10, 15), "bear"))
        P.append(E((s * 1.1, -.5, 1.18), .31, .3, .31, "bear", True))
        # leg + foot
        leg = [(s * .42, .02, .58), (s * .66, -.5, .47), (s * .84, -1.0, .45)]
        P.append(G.tube(leg if L.i == 0 else G.spline(leg, L(0, 3, 6, 10)), [.42, .38, .34], L(4, 6, 10, 15), "bear"))
        P.append(E((s * .86, -1.1, .46), .42, .28, .46, "bear", L.i == 0))
        if L.i >= 1:
            P.append(E((s * .86, -1.37, .4), .24, .08, .24, "bear_cream", True))
        if L.i == 3:
            for dx, dz in ((-.2, .3), (0, .37), (.2, .3)):
                P.append(G.ellipsoid((s * .86 + dx, -1.33, .4 + dz - .02), .085, .06, .085, L(0, 0, 10, 10),
                                     L(0, 0, 5, 6), "bear_cream"))
    # big lacquer-red bow tie with gold knot
    for s in (-1, 1):
        if L.i == 0:
            P.append(G.tube([(0, -.45, 2.02), (s * .64, -.54, 2.02)], [.11, .3], 4, "lacquer_hi", flat=.45, up=(0, 1, 0)))
        else:
            wing = [(0, -.49, 2.02), (s * .22, -.53, 2.03), (s * .48, -.56, 2.04), (s * .66, -.55, 2.04),
                    (s * .7, -.53, 2.04)]
            P.append(G.tube(wing, [.1, .2, .31, .27, 0], L(0, 6, 10, 20), "lacquer_hi", flat=.5, up=(0, 1, 0)))
        if L.i >= 2:
            tail = [(s * .08, -.57, 1.95), (s * .24, -.65, 1.7), (s * .36, -.66, 1.45)]
            P.append(G.tube(tail, [.08, .11, .13], L(0, 0, 8, 12), "lacquer", flat=.45))
    P.append(G.torus((0, .1, 2.04), 1.0, .09, L(6, 10, 14, 32), L(3, 3, 5, 6), "lacquer", sx=.6, sy=.55))
    P.append(G.ellipsoid((0, -.45 if L.i == 0 else -.55, 2.02), .17, .13, .17, L(4, 6, 10, 20), L(2, 3, 6, 11), "gold"))
    if L.i >= 2:
        m = [(-.16, -.86, 2.48), (-.07, -.91, 2.42), (0, -.93, 2.49), (.07, -.91, 2.42), (.16, -.86, 2.48)]
        P.append(G.tube(G.spline(m, L(0, 0, 10, 20)), .022, L(0, 0, 5, 8), "eye"))
        P.append(G.tube([(0, -.955, 2.62), (0, -.93, 2.49)], .018, 5, "eye"))
        for s in (-1, 1):
            P.append(G.ellipsoid((s * .55, -.6, 2.68), .13, .06, .08, L(0, 0, 10, 16), L(0, 0, 4, 8), "lacquer_hi"))
    P.append(G.ellipsoid((0, .84, .72), .28, .25, .28, L(4, 6, 8, 14), L(2, 3, 4, 8), "bear"))   # tail
    if L.i == 3:          # hand-sewn seams
        head_seam = [(0, -.02 + .76 * math.sin(a), 2.8 + .8 * math.cos(a)) for a in np.linspace(-1.05, 1.4, 29)]
        belly_seam = [(0, -.47 - .2 * math.sqrt(1 - ((z - 1.25) / .66) ** 2), z) for z in np.linspace(.75, 1.75, 29)]
        for sp in (head_seam, belly_seam):
            for i in range(0, 28, 3):
                P.append(G.tube([sp[i], sp[i + 1]], .022, 6, "bear_dk"))
        pass
    return P


# ------------------------------------------------------------------ 13. birthday cake
def drip_band(L, R, top, drop, c, phase):
    """Frosting cap with smooth drips: a closed ring whose lower edge waves."""
    seg = L(8, 16, 24, 56)
    r_in, r_out = R - .06, R + .075

    def low(a):
        if L.i == 0:
            return top - drop * (.75 if int(round(a / TAU * seg)) % 2 else .3)
        w = .5 + .5 * math.cos(a * L(0, 5, 8, 9) + phase)
        w2 = .5 + .5 * math.cos(a * 3 + phase * 2.3)
        return top - .11 - drop * (w ** L(1, 1.5, 2, 3)) * (.55 + .45 * w2)

    def circ(r, zf):
        return [(r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), zf(TAU * j / seg)) for j in range(seg)]

    top_z = lambda a: top + .05
    rings = [circ(r_in, top_z), circ(r_out - .04, lambda a: top + .045), circ(r_out, lambda a: top - .01),
             circ(r_out, lambda a: low(a) + .045), circ(r_out - .035, low), circ(r_in, lambda a: low(a) + .03)]
    if L.i == 1:
        rings = [circ(r_in, top_z), circ(r_out, lambda a: top + .02), circ(r_out, low), circ(r_in, low)]
    if L.i == 0:
        rings = [circ(r_in, top_z), circ(r_out, lambda a: top + .02), circ(r_out - .02, low)]
    return G.loft(rings, c, closed=True)


def cake(L):
    P = []
    seg = L(8, 12, 24, 32)
    stand = [(0, 0), (1.0, 0), (.32, .2), (.3, .55), (1.8, .62), (1.8, .76), (0, .76)]
    if L.i == 0:
        stand = [(0, 0), (1.0, 0), (.3, .55), (1.8, .66), (0, .76)]
    if L.i == 3:
        stand = [(0, 0), (1.0, 0), (1.05, .08), (.9, .14), (.4, .24), (.28, .4), (.42, .52), (.55, .58),
                 (1.68, .62), (1.79, .66), (1.8, .76), (1.7, .79), (1.62, .73), (0, .73)]
    P.append(G.lathe(stand, seg, "gold"))
    tiers = ((1.48, .7, 1.62), (1.1, 1.56, 2.38), (.74, 2.32, 3.04))
    for i, (R, z0, z1) in enumerate(tiers):
        b = L(0, 0, .05, .07)
        P.append(G.disc(R, z0, z1, seg, "cream", bevel=b))
        P.append(drip_band(L, R, z1, L(.3, .34, .36, .38), "berry", i * 1.3))
        if L.i >= 1:
            n = int(L(0, 10, 14, 28) * R / 1.48)
            for k in range(n):
                a = TAU * k / n + i * .2
                r = .065 if L.i < 3 else .058
                P.append(G.ellipsoid(((R + .012) * math.cos(a), (R + .012) * math.sin(a), z0 + .11 + (.02 if i == 0 else 0)),
                                     r, r, r, L(0, 4, 4, 6), L(0, 2, 3, 4), "gold"))
        if L.i >= 2:          # berries around each ledge
            upper = tiers[i + 1][0] if i < 2 else 0
            n = (10, 8, 5)[i]
            rr = (R + upper) / 2 if i < 2 else .5
            for k in range(n):
                a = TAU * k / n + .3 + i
                P.append(G.ellipsoid((rr * math.cos(a), rr * math.sin(a), z1 + .095), .115, .115, .12,
                                     L(0, 0, 6, 12), L(0, 0, 4, 8), "berry" if k % 2 else "jujube"))
                if L.i == 3:
                    P.append(G.ellipsoid((rr * math.cos(a), rr * math.sin(a), z1 + .215), .06, .03, .018, 8, 5,
                                         "scallion").rz(k * 67, (rr * math.cos(a), rr * math.sin(a), z1 + .215)))
    # sparkler candles
    spots = [(0, 0), (-.34, -.18), (.34, -.18), (0, .36), (-.25, .28), (.25, .28)]
    z1 = tiers[2][2]
    for i, (x, y) in enumerate(spots[:L(3, 3, 4, 5)]):
        h = .48 if i == 0 else .36
        P.append(cyl(L, (x, y, z1 - .02), (x, y, z1 + h), .048, ["lacquer_hi", "cyan_glow", "gold", "cyan_glow",
                                                                  "lacquer_hi"][i], L(4, 5, 8, 12)))
        fz = z1 + h + .09
        P.append(G.ellipsoid((x, y, fz), .075, .075, .14, L(4, 6, 8, 14), L(2, 3, 5, 8), "flame"))
        if L.i >= 2:
            for k in range(L(0, 0, 4, 7)):
                a = TAU * k / L(1, 1, 4, 7) + i
                d = np.array([math.cos(a), math.sin(a), .35 * ((k % 3) - 1)])
                P.append(G.tube([np.array([x, y, fz]) + d * .025, np.array([x, y, fz]) + d * .12, np.array([x, y, fz]) + d * .24],
                                [.022, .016, 0], L(0, 0, 3, 4), "gold_glow"))
    return P


# ------------------------------------------------------------------ 14 / 15. crates
def beam(L, cx, cy, cz, sx, sy, sz, c):
    if L.i < 3:
        return G.box(cx, cy, cz, sx, sy, sz, c)
    r = min(.045, sx * .4, sy * .4, sz * .4)
    return G.slab(sx / 2, sy / 2, cz - sz / 2, cz + sz / 2, r, 1, c, (cx, cy, 0), r, 1)


def pallet(L, c_top, c_run):
    P = []
    if L.i == 0:
        for x in (-1.45, 0, 1.45):
            P.append(G.box(x, 0, .15, .42, 3.3, .3, c_run))
        P.append(G.box(0, 0, .36, 3.4, 3.4, .14, c_top))
        return P
    n = L(0, 5, 6, 7)
    w = 3.4 / n
    for i in range(n):
        P.append(beam(L, -1.7 + w * (i + .5), 0, .37, w - .06, 3.4, .14, c_top))
    for x in (-1.46, 0, 1.46):
        P.append(beam(L, x, 0, .045, .46, 3.36, .09, c_top))
        for y in (-1.42, 0, 1.42) if L.i >= 2 else (0,):
            P.append(beam(L, x, y, .19, .44, .44 if L.i >= 2 else 3.2, .23, c_run))
    return P


def face_xform(parts, k):
    """Parts authored on the front face (-Y); rotate onto face k (0 front, 1 right, 2 back, 3 left)."""
    for p in parts:
        p.rz(90 * k)
    return parts


def crate_shell(L, z0, z1, half, panel, frame, brace):
    P = []
    zc, h = (z0 + z1) / 2, z1 - z0
    inner = half - .12
    P.append(beam(L, 0, 0, zc, inner * 2, inner * 2, h - .1, panel))
    t = .24
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(beam(L, sx * (half - t / 2), sy * (half - t / 2), zc, t, t, h, frame))
    for z in (z0 + t / 2, z1 - t / 2):
        for s in (-1, 1):
            P.append(beam(L, 0, s * (half - t / 2), z, 2 * half - .1, t - .012, t - .014, frame))
            P.append(beam(L, s * (half - t / 2), 0, z, t - .024, 2 * half - .1, t - .028, frame))
    for k in range(4):
        face = []
        if L.i >= 1 and not (L.i == 1 and panel == "gold"):          # plank boards
            n = L(0, 3, 5, 6)
            bh = (h - 2 * t) / n
            for i in range(n):
                face.append(beam(L, 0, -inner - .012, z0 + t + bh * (i + .5), 2 * half - 2 * t + .04, .06, bh - .035, panel))
        w = 2 * half - 2 * t
        ang = math.degrees(math.atan2(h - 2 * t, w))
        ln = math.hypot(w, h - 2 * t)
        br = G.box(0, 0, 0, ln, .11, .21, brace) if L.i < 3 else G.rbox(0, 0, 0, ln, .11, .21, .03, L, brace)
        face.append(br.ry(-ang if k % 2 == 0 else ang).move(0, -inner - .06, zc))
        P += face_xform(face, k)
    return P


def nails(L, half, z0, z1, c):
    P = []
    if L.i < 2:
        return P
    zs = (z0 + .12, z1 - .12) if L.i == 2 else (z0 + .12, z1 - .12, (z0 + z1) / 2)
    for k in range(4):
        face = []
        for x in (-half + .12, half - .12):
            for z in zs:
                face.append(G.ellipsoid((x, -half - .005, z), .055, .04, .055, L(0, 0, 8, 12), L(0, 0, 4, 7), c))
        if L.i == 3:
            for x in (-.75, 0, .75):
                for z in (z0 + .12, z1 - .12):
                    face.append(G.ellipsoid((x, -half + .005, z), .045, .032, .045, 10, 6, c))
        P += face_xform(face, k)
    return P


def crate_std(L):
    P = pallet(L, "wood", "wood_dk")
    half, z0, z1 = 1.56, .43, 3.11
    P += crate_shell(L, z0, z1, half, "wood_lt", "wood_dk", "wood")
    for x in (-.86, .86):          # imperial cargo straps over front, top and back
        w = .24
        P.append(G.box(x, -half - .035, (z0 + z1) / 2, w, .09, z1 - z0 + .02, "satin"))
        P.append(G.box(x, half + .035, (z0 + z1) / 2, w, .09, z1 - z0 + .02, "satin"))
        P.append(G.box(x, 0, z1 + .038, w - .006, 2 * half + .16, .085, "satin"))
        if L.i >= 2:
            P.append(G.rbox(x, -half - .09, z0 + .55, .34, .08, .27, .03, L, "gold"))
            P.append(G.box(x, -half - .13, z0 + .55, .16, .03, .1, "charcoal"))
    # shipping manifest plaque
    y = -half - .02
    P.append(G.box(0, y, 1.9, 1.14, .1, .84, "gold"))
    P.append(G.box(0, y - .045, 1.9, 1.0, .05, .7, "paper"))
    if L.i >= 1:
        for i, (w, z) in enumerate(((.72, 2.12), (.56, 1.95), (.66, 1.8), (.42, 1.65))[:L(0, 3, 4, 4)]):
            P.append(G.box(-.44 + w / 2, y - .072 - i * .001, z, w, .03, .065, "charcoal"))
        P.append(G.disc(.14, 0, .06, L(0, 8, 14, 24), "lacquer_hi").rx(90).move(.3, y - .065, 1.69))
    P += nails(L, half, z0, z1, "steel_dk")
    if L.i >= 2:          # stencilled "up" arrows on the side faces
        for k in (1, 3):
            ar = []
            for x in (-.5, .5):
                ar.append(G.prism([(x - .07, -.2), (x + .07, -.2), (x + .07, .06), (x + .18, .06), (x, .3),
                                   (x - .18, .06), (x - .07, .06)], 0, .09, "lacquer").rx(90).move(0, -half + .12, 2.2))
            P += face_xform(ar, k)
    return P


def bow(L, z):
    P = []
    for s in (-1, 1):
        pts = [(0, 0, z + .1), (s * .42, 0, z + .5), (s * .9, 0, z + .56), (s * 1.02, 0, z + .28),
               (s * .7, 0, z + .08), (0, 0, z + .08)]
        if L.i == 0:
            P.append(G.tube([pts[0], pts[2], pts[4]], .12, 3, "satin", closed=True, up=(0, 1, 0)))
        else:
            sp = G.spline(pts + [pts[0]], L(0, 9, 18, 32))[:-1]
            P.append(G.tube(sp, .09, L(0, 4, 6, 10), "satin", closed=True, up=(0, 1, 0), flat=2.3))
        tail = [(s * .08, -.05, z + .14), (s * .5, -.42, z + .09), (s * .72, -.95, z + .07)]
        if L.i >= 1:
            P.append(G.tube(G.spline(tail, L(0, 3, 8, 14)), .14, L(0, 4, 6, 10), "satin", flat=.32))
    if L.i:
        P.append(G.ellipsoid((0, 0, z + .2), .26, .24, .22, L(4, 8, 14, 24), L(2, 4, 8, 14), "satin"))
    if L.i >= 2:
        P.append(G.torus((0, 0, z + .2), .25, .035, L(0, 0, 16, 28), L(0, 0, 5, 8), "gold").ry(90, (0, 0, z + .2)))
    return P


def crate_gold(L):
    P = pallet(L, "charcoal", "black_lq")
    if L.i == 0:      # two blocks are enough for the pallet at VL
        P = [G.box(0, 0, .215, 3.4, 3.4, .43, "charcoal")]
    half, z0, z1 = 1.38, .43, 3.08
    zc = (z0 + z1) / 2
    if L.i == 0:
        P.append(G.box(0, 0, zc, 2 * half - .18, 2 * half - .18, z1 - z0 - .04, "gold"))
        for sx in (-1, 1):
            for sy in (-1, 1):
                P.append(G.box(sx * (half - .11), sy * (half - .11), zc, .26, .26, z1 - z0, "charcoal"))
    else:
        P += crate_shell(L, z0, z1, half, "gold", "charcoal", "brass")
    if L.i <= 1:     # one block per direction reads as a wrap around four faces
        P.append(G.box(0, 0, zc + .03, .34, 2 * half + .12, z1 - z0 + .07, "satin"))
        P.append(G.box(0, 0, zc + .032, 2 * half + .12, .338, z1 - z0 + .08, "satin"))
    else:
        for k in (0, 1, 2, 3):          # satin ribbon down every face
            face = [G.box(0, -half - .03, zc, .34, .1, z1 - z0 + .02, "satin")]
            P += face_xform(face, k)
        P.append(G.box(0, 0, z1 + .032, .34, 2 * half + .14, .08, "satin"))
        P.append(G.box(0, 0, z1 + .036, 2 * half + .14, .338, .085, "satin"))
    P += bow(L, z1 + .02)
    # "2X" medallions, front and back (rotated, so both read correctly)
    h = .9
    two = G.GLYPH_2
    if L.i == 0:
        two = [(0, 0), (.7, 0), (.7, .22), (.3, .22), (.7, .6), (.7, .84), (.52, 1), (.16, 1), (0, .84), (0, .62),
               (.25, .62), (.25, .76), (.46, .76), (0, .2)]
    for k in (0, 2):
        face = []
        if L.i == 0:
            face.append(G.box(0, -half - .1, 1.72, 2.0, .12, 1.34, "black_lq"))
        else:
            face.append(G.slab(1.05, .72, 0, .14, .34, L.k, "gold", bevel=L(0, .02, .03, .04), bs=L.bs)
                        .rx(90).move(0, -half - .05, 1.72))
            face.append(G.slab(.95, .62, 0, .07, .27, L.k, "black_lq", bevel=L(0, 0, .02, .025), bs=L.bs)
                        .rx(90).move(0, -half - .17, 1.72))
        y = -half - (.14 if L.i == 0 else .22)
        face.append(G.glyph_solid(two, -.76, 1.72 - h / 2, h, y, .13, "gold_glow"))
        face.append(G.glyph_solid(G.GLYPH_X, .08, 1.72 - h / 2, h, y, .135, "gold_glow"))
        if L.i >= 2:
            for x in (-.85, .85):
                for z in (1.25, 2.19):
                    face.append(G.ellipsoid((x, -half - .2, z), .055, .04, .055, L(0, 0, 8, 12), L(0, 0, 4, 7), "gold"))
        P += face_xform(face, k)
    if L.i >= 2:
        for k in (1, 3):
            face = []
            for z in (z0 + .12, z1 - .12):
                for x in (-half + .12, half - .12):
                    face.append(G.rbox(x, -half - .02, z, .3, .08, .3, .03, L, "brass"))
                    face.append(G.ellipsoid((x, -half - .065, z), .06, .04, .06, L(0, 0, 8, 12), L(0, 0, 4, 7), "gold_glow"))
            P += face_xform(face, k)
    return P


# ------------------------------------------------------------------ 16. cash stack
def cash(L):
    P = []
    n = L(3, 6, 8, 10)
    t = .78 / n
    rng = random.Random(12)
    k, bs = L(0, 1, 3, 5), L(0, 1, 1, 2)
    for i in range(n):
        dx, dy, a = rng.uniform(-.04, .04), rng.uniform(-.025, .025), rng.uniform(-2.2, 2.2)
        if i in (0, n - 1):
            dx = dy = a = 0
        col = "green" if i % 2 == 0 else "green_dk"
        if i == n - 1:
            col = "green"
        z0, z1 = i * t, (i + 1) * t + .006
        bill = G.box(0, 0, (z0 + z1) / 2, 2.14, 1.36, z1 - z0, col) if L.i == 0 else \
            G.slab(1.08, .68, z0, z1, .09, k, col, bevel=min(.022, t * .3), bs=bs)
        P.append(bill.rz(a).move(dx, dy, 0))
    top = n * t + .006
    # gold paper band wrapped around the middle
    outer = [(-.72, -.035), (.72, -.035), (.72, top + .045), (-.72, top + .045)]
    inner = [(-.67, .012), (.67, .012), (.67, top - .012), (-.67, top - .012)]
    bx = .27
    rings = [[(-bx, y, max(z, 0)) for y, z in outer], [(bx, y, max(z, 0)) for y, z in outer],
             [(bx, y, max(z, 0)) for y, z in inner], [(-bx, y, max(z, 0)) for y, z in inner]]
    P.append(G.loft(rings, "gold", closed=True))
    zt = top + .045
    P.append(G.disc(.19, zt - .02, zt + .045, L(8, 10, 20, 32), "gold_glow" if L.i == 0 else "brass",
                    bevel=L(0, 0, .012, .015)))
    if L.i >= 1:
        for s in G.text("$", 0, 0, -.135, .27, "cream", depth=.035, weight=.13):
            s.rx(-90)          # lay the letter flat on the seal
            s.move(0, 0, zt + .035)
            P.append(s)
        for x in (-.74, .74):
            P.append(G.disc(.17, top - .02, top + .014, L(0, 8, 18, 28), "cream", (x, 0, 0), sy=1.25))
            P.append(G.disc(.1, top - .01, top + .026, L(0, 8, 18, 28), "green_dk", (x, 0, 0), sy=1.25))
    if L.i >= 2:          # printed borders
        P.append(G.frame_rr(1.0, .6, .06, L.k, .045, top - .015, top + .012, "cream"))
        for x in (-.9, .9):
            for y in (-.5, .5):
                P.append(G.disc(.07, top - .012, top + .018, L(0, 0, 10, 16), "gold", (x, y, 0)))
        for s in (-1, 1):
            P.append(G.box(s * bx * .78, 0, zt - .002, .045, 1.444, .022, "lacquer"))
    if L.i == 3:
        for x in (-.74, .74):
            P.append(G.torus((x, 0, top + .016), .215, .012, 36, 8, "gold", sy=1.2))
            for st in G.text("$", x, 0, -.065, .13, "cream", depth=.026, weight=.14):
                st.rx(-90)
                st.move(0, 0, top + .022)
                P.append(st)
        for i in range(n):          # edge print lines on each bill
            z = (i + .5) * t
            for y in (-.652, .652):
                P.append(G.box(.62, y, z, .46, .055, t * .22, "cream"))
                P.append(G.box(-.62, y, z, .46, .055, t * .22, "cream"))
    return P


# ------------------------------------------------------------------ 17. green tycoon pad
def chevron(x, y, w, h, t, z0, z1, c):
    poly = [(x - w, y - h), (x, y), (x + w, y - h), (x + w, y - h + t), (x, y + t), (x - w, y - h + t)]
    return G.prism(poly, z0, z1, c)


def pad_green(L):
    P = []
    b = L(0, .03, .05, .07)
    P.append(G.slab(2.3, 2.3, 0, .14, .48, L.k, "charcoal"))
    P.append(G.frame_rr(2.4, 2.4, .55, L.k, .52, 0, .37, "charcoal", bevel=b))
    P.append(G.frame_rr(2.0, 2.0, .36, L.k, .13, .25, .405, "gold", bevel=L(0, 0, .025, .035)))
    P.append(G.slab(1.9, 1.9, .1, .41, .28, L.k, "neon_green", bevel=L(0, .02, .045, .06), bs=L.bs))
    P.append(G.prism([(-.95, -.05), (0, .95), (.95, -.05), (.4, -.05), (.4, -.95), (-.4, -.95), (-.4, -.05)],
                     .39, .45, "white"))
    if L.i >= 1:
        for x in (-2.13, 2.13):
            for y in (-2.13, 2.13):
                P.append(G.disc(.13, .34, .43, L(0, 8, 16, 28), "gold", (x, y, 0), bevel=L(0, 0, .03, .035)))
        for y in (-1.25, -1.55):
            P.append(chevron(0, y + .14, .42, .2, .11, .39, .443, "gold"))
    if L.i >= 2:
        n = L(0, 0, 7, 13)
        for i in range(n):
            u = -1.55 + 3.1 * i / (n - 1)
            for x, y in ((u, -2.14), (u, 2.14), (-2.14, u), (2.14, u)):
                P.append(G.ellipsoid((x, y, .37), .06, .06, .038, L(0, 0, 8, 12), L(0, 0, 4, 6), "neon_green"))
        for x in (-1.35, 1.35):
            for s in G.text("$", x, 0, -.3, .6, "white", depth=.04, weight=.16):
                s.rx(-90)
                s.move(0, 0, .404)
                P.append(s)
    if L.i == 3:
        for x in (-1.45, 1.45):
            for y in (-1.45, 1.45):
                P.append(G.torus((x, y, .41), .22, .022, 40, 10, "gold"))
                P.append(G.disc(.11, .39, .436, 32, "gold", (x, y, 0), bevel=.012))
        for k in range(4):
            seg = []
            for i in range(-6, 7):
                seg.append(G.box(i * .24, -2.29, .371, .1, .09, .016, "brass"))
            P += face_xform(seg, k)
    return P


# ------------------------------------------------------------------ 18. dine-here pedestal
def lantern(L, x, y, z_top):
    seg = L(6, 8, 10, 28)
    P = [cyl(L, (x, y, z_top - .5), (x, y, z_top + .12), .022, "charcoal", L(3, 3, 5, 8))]
    zc = z_top - .72
    body = [(0, zc - .3), (.17, zc - .28), (.29, zc), (.17, zc + .28), (0, zc + .3)]
    if L.i == 0:
        body = [(0, zc - .3), (.3, zc), (0, zc + .3)]
    if L.i >= 2:
        body = [(0, zc - .3)] + [(.14 + .16 * math.cos(a), zc + .29 * math.sin(a)) for a in np.linspace(-1.35, 1.35, L(0, 0, 5, 11))] + [(0, zc + .3)]
    P.append(G.lathe(body, seg, "lacquer_hi", (x, y, 0)))
    if L.i >= 2:
        for dz in (-.3, .3):
            P.append(G.disc(.14, zc + dz - .05, zc + dz + .05, seg, "gold", (x, y, 0)))
    if L.i >= 1:
        P.append(G.tube([(x, y, zc - .27), (x, y, zc - .6)], [.035, .09], L(0, 5, 6, 12), "gold"))
    return P


def pad_dine(L):
    P = []
    b = L(0, .025, .045, .06)
    # glowing cyan step plate at the front
    P.append(G.slab(1.7, 1.62, 0, .14, .38, L.k, "charcoal", (0, -.9, 0)))
    if L.i == 1:
        P.append(G.shell_rr(1.8, 1.7, .45, L.k, [(0, 0), (.36, 0), (.08, .32)], "charcoal", (0, -.9, 0), closed=True))
    else:
        P.append(G.frame_rr(1.8, 1.7, .45, L.k, .36, 0, .32, "charcoal", (0, -.9, 0), L(0, 0, .045, .06)))
    P.append(G.slab(1.47, 1.37, .1, .35, .22, L.k, "cyan_glow", (0, -.9, 0), L(0, 0, .035, .05), L.bs))
    for i, y in enumerate((-1.75, -1.05, -.35)[:L(1, 2, 3, 3)]):
        P.append(chevron(0, y + .25, .62, .42, .2, .33, .39 + .002 * i, "white"))
    # plinth: joins the step plate to the podium and sign posts
    P.append(G.slab(1.62, .95, 0, .14, .3, L.k, "charcoal", (0, 1.65, 0)) if L.i >= 2 else
             G.box(0, 1.65, .07, 3.24, 1.9, .14, "charcoal"))
    if L.i >= 2:
        P.append(G.frame_rr(1.66, .99, .34, L.k, .08, .05, .12, "gold", (0, 1.65, 0)))
    # menu podium
    py = 1.55
    body = [(0, .0), (0, 1.55)]
    if L.i >= 2:
        body = [(.04, 0), (0, .06), (.04, 1.5), (.02, 1.55)]
    P.append(G.shell_rr(.86, .46, .14, L.k, body, "lacquer", (0, py, 0)) if L.i else
             G.box(0, py, .775, 1.72, .92, 1.55, "lacquer"))
    if L.i >= 1:
        for z, hgt in ((0, .18), (1.42, .16)):
            if L.i == 1:
                P.append(G.box(0, py, z + hgt / 2, 1.82, 1.02, hgt, "gold"))
            else:
                P.append(G.frame_rr(.91, .51, .17, L.k, .12, z, z + hgt, "gold", (0, py, 0), L(0, 0, .025, .035)))
        P.append(G.slab(.52, .035, .34, 1.26, .03, 1, "gold", (0, py - .46, 0)))
        P.append(G.box(0, py - .49, .8, .86, .06, .74, "lacquer_hi"))
    if L.i >= 2:
        P.append(G.disc(.24, 0, .08, L(0, 0, 20, 32), "gold", bevel=.02).rx(90).move(0, py - .515, .8))
        P.append(G.disc(.13, 0, .1, L(0, 0, 20, 32), "cream", bevel=.02).rx(90).move(0, py - .52, .8))
    # open menu on a tilted stand
    top = []
    top.append(G.box(0, 0, 0, 1.62, .86, .09, "wood_dk"))
    for s in (-1, 1) if L.i else ():
        top.append(G.box(s * .38, 0, .075, .7, .7, .08, "cream"))
        if L.i >= 2:
            for i in range(L(0, 0, 4, 6)):
                top.append(G.box(s * .38, -.24 + i * .48 / L(1, 1, 3, 5), .122, .46 - .06 * (i % 2), .035, .018,
                                 "lacquer" if i == L(0, 0, 3, 5) else "charcoal"))
    for q in top:
        q.rx(20).move(0, py - .04, 1.72)
        P.append(q)
    # posts, sign board and curved imperial roof
    sy = 2.22
    for s in (-1, 1):
        if L.i == 0:
            P.append(G.box(s * 1.24, sy, 2.5, .2, .2, 5.0, "lacquer"))
        else:
            P.append(cyl(L, (s * 1.24, sy, 0), (s * 1.24, sy, 5.0), .11, "lacquer", L(0, 6, 12, 20)))
            if L.i >= 2:
                P.append(G.disc(.2, 0, .24, L(0, 8, 14, 24), "gold", (s * 1.24, sy, 0), bevel=L(0, 0, .05, .06)))
        if L.i >= 2:
            for z in (1.9, 3.05, 4.85)[L(0, 0, 1, 0):]:
                P.append(G.torus((s * 1.24, sy, z), .12, .035, L(0, 0, 10, 24), L(0, 0, 4, 8), "gold"))
    bz0, bz1 = 3.12, 4.72
    P.append(G.box(0, sy, (bz0 + bz1) / 2, 2.42, .18, bz1 - bz0, "lacquer"))
    if L.i == 0:
        P.append(G.box(0, sy - .12, 4.28, 1.6, .08, .34, "gold_glow"))
        P.append(G.box(0, sy - .12, 3.58, 2.0, .08, .34, "gold_glow"))
    else:
        for z, hgt in ((bz0 - .04, .13), (bz1 - .09, .13)):
            P.append(beam(L, 0, sy - .04, z + hgt / 2, 2.44, .24, hgt, "gold"))
        for line, z in (("DINE", 4.03), ("HERE!", 3.36)):
            strokes = G.text(line, 0, sy - .075, z, .46, "gold_glow", depth=.09, weight=.155, gap=.22)
            P += strokes
        if L.i == 3:
            for line, z in (("DINE", 4.03), ("HERE!", 3.36)):
                for st in G.text(line, 0, sy - .07, z, .46, "lacquer_hi", depth=.04, weight=.255, gap=.22):
                    st.c = "satin"
                    P.append(st)
    eave = [(-1.78, 5.22), (-1.55, 4.98), (-1.2, 4.9), (1.2, 4.9), (1.55, 4.98), (1.78, 5.22), (1.42, 5.14),
            (.72, 5.44), (-.72, 5.44), (-1.42, 5.14)]
    roof = G.prism(eave, -.36, .36, "lacquer_hi")
    roof.xform([[1, 0, 0], [0, 0, -1], [0, 1, 0]]).move(0, sy - .04, 0)
    P.append(roof)
    P.append(G.box(0, sy - .04, 5.47, 1.62, .26, .14, "gold"))
    if L.i >= 1:
        for s in (-1, 1):
            P.append(G.ellipsoid((s * .82, sy - .04, 5.52), .1, .13, .08, L(0, 4, 8, 16), L(0, 2, 4, 9), "gold"))
        P.append(G.ellipsoid((0, sy - .04, 5.55), .1, .1, .05, L(0, 4, 8, 20), L(0, 2, 4, 10), "gold_glow"))
    if L.i >= 2:          # roof tile ridges and eave trim
        for i in range(-4, 5, L(1, 1, 2, 1)):
            x = i * .27
            top_z = 5.44 if abs(x) <= .72 else 5.44 - (abs(x) - .72) * (.3 / .7)
            for yy in (-.4, .32):
                P.append(G.tube([(x, sy + yy, 4.94), (x, sy + yy * .7, (top_z + 4.94) / 2 + .05), (x, sy + yy * .25, top_z)],
                                .045, L(0, 0, 5, 8), "lacquer"))
        for yy in (-.4, .32):
            P.append(G.tube([(e[0], sy + yy, e[1]) for e in eave[:6]], .048, L(0, 0, 6, 10), "gold"))
    for s in (-1, 1):
        P += lantern(L, s * 1.5, sy - .04, 4.98)
    return P
