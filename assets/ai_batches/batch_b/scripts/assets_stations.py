import math, random
from math import cos, sin, pi
from mathutils import Vector
from hpkit import arc, rrect, bez
from assets_tables_seats import dish, plate, cup, CORNERS

def pagoda_roof(K, hx, hy, z0, z1, rhx, uplift, thick, mat="Lacquer", trim=True, ribs=False):
    """closed upturned-eave roof: soffit -> eave -> concave slopes -> ridge"""
    k = K.pick(2, 3, 6, 8)
    tr = .075 if hx > 5 else .06
    ex, ey = (hx - tr*.75, hy - tr*.75) if trim else (hx, hy)
    def ring(ax, ay, z, lift):
        pts = []
        for (x0, y0, x1, y1) in ((1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1), (-1, -1, 1, -1)):
            for i in range(k):
                t = i/k
                x, y = x0+(x1-x0)*t, y0+(y1-y0)*t
                u = abs(2*t-1)
                pts.append(Vector((x*ax, y*ay, z + lift*u**3)))
        return pts
    rings = [ring(ex*.7, ey*.7, z0, 0), ring(ex, ey, z0, uplift), ring(ex, ey, z0+thick, uplift)]
    steps = K.pick(1, 2, 4, 8)
    for s in range(1, steps+1):
        t = s/steps
        z = z0+thick + (z1-z0-thick)*t - .28*sin(pi*t)
        rings.append(ring(ex+(rhx-ex)*t, ey+(.18-ey)*t, z, uplift*(1-t)**2))
    K.loft(mat, rings)
    if trim:
        K.tube("Gold", ring(hx-tr, hy-tr, z0+thick*.6, uplift), tr, closed=True)
    if ribs:
        for q, count in ((0, 4), (1, 7), (2, 4), (3, 7)):
            for c in range(1, count):
                i = q*k + c*k/count
                a, b = int(i) % (4*k), (int(i)+1) % (4*k)
                f = i - int(i)
                K.tube("Gold", [r[a].lerp(r[b], f) for r in rings[2:]], .045, sides=4)

def Station_CashierCounter(K):
    L = K.L
    K.box("DarkWood", (7.45, 3.2, .3), (0, 0, .15), bev=.06)
    K.box("Lacquer", (7.3, 3.0, 2.95), (0, 0, 1.75), bev=.1)
    K.box("Marble", (7.6, 3.4, .25), (0, 0, 3.275), bev=.06)
    for x in (-2.4, 0, 2.4):
        if L >= 1:
            K.box("LacquerBright", (2.0, .1, 2.0), (x, -1.52, 1.75), bev=.03)
        K.cyl("Gold", .66, 0, .14, at=(x, -1.49, 1.75), rot=(pi/2, 0, 0), n=K.pick(8, 14, 24, 40), bev=.035)
        K.box("Charcoal", (.3, .08, .3), (x, -1.64, 1.75), bev=.015)
        if L >= 2:
            K.torus("GoldBright", .53, .035, (x, -1.63, 1.75), rot=(pi/2, 0, 0))
            K.torus("GoldBright", .25, .03, (x, -1.63, 1.75), rot=(pi/2, 0, 0), n=4, m=K.pick(0, 0, 6, 8))
        if L >= 1:
            for z in (.75, 2.75):
                K.box("Gold", (2.1, .09, .09), (x, -1.565, z), bev=.02)
            for dx in (-1.0, 1.0):
                K.box("Gold", (.09, .09, 2.05), (x+dx, -1.565, 1.75), bev=.02)
    # point of sale
    K.box("Charcoal", (.9, .7, .12), (-1.1, .2, 3.45), bev=.03)
    K.cyl("Steel", .09, 3.45, 3.9, at=(-1.1, .27, 0))
    K.box("Charcoal", (1.6, .16, .95), (-1.1, .25, 4.125), bev=.05)
    K.box("NeonCyan", (1.38, .06, .75), (-1.1, .34, 4.125))
    # cash
    stacks = K.pick(((2.0, -.2, .42), (3.05, .3, .26)), ((2.0, -.2, .42), (3.05, .3, .26)),
                    ((2.0, -.3, .48), (3.05, .2, .36), (2.15, .85, .24)), ((2.0, -.3, .48), (3.05, .2, .36), (2.15, .85, .24)))
    for x, y, h in stacks:
        if L < 3:
            K.box("Green", (.95, .55, h), (x, y, 3.38+h/2), bev=.02)
        else:
            c = int(h/.06)
            for i in range(c):
                K.box("Green", (.95, .55, h/c+.008), (x+.02*(i % 2), y, 3.39+h/c*(i+.5)))
        if L >= 1:
            K.box("Cream", (.24, .59, h+.04), (x, y, 3.38+h/2), bev=.015)
    K.lathe("Gold", [(0, 3.38), (.34, 3.38), (.31, 3.52), (.18, 3.66), (0, 3.69)], n=K.pick(6, 10, 20, 32), at=(.55, -.8, 0))
    if L >= 1:
        K.ball("GoldBright", .08, (.55, -.8, 3.74))
        K.box("NeonGreen", (.95, .06, .28), (-1.1, .155, 4.2))
        K.box("Charcoal", (1.15, .5, .1), (-1.1, .9, 3.43), bev=.03)
    if L >= 2:
        for i in range(8):
            for j in range(3):
                K.box("Cream", (.1, .09, .05), (-1.55+.13*i, .76+.13*j, 3.49), bev=.012)
        K.box("Charcoal", (.5, .65, .22), (.45, .7, 3.5), bev=.05)
        K.box("NeonGreen", (.34, .28, .05), (.45, .6, 3.62))
        for i, (x, y) in enumerate(((3.0, -.95), (3.3, -.7), (2.7, -1.05))):
            K.cyl("Gold", .17, 3.38, 3.46+.03*i, at=(x, y, 0), bev=.015)
        for s in (-1, 1):
            K.cyl("Gold", .13, .28, 3.2, at=(s*3.6, -1.46, 0), bev=.03)
    if L == 3:
        for k in range(9):
            a, r = 2.4*k, .12*math.sqrt(k)
            K.cyl("GoldBright", .15, 3.385, 3.43+.012*k, at=(-2.8+r*cos(a)*1.6, -.6+r*sin(a)*1.6, 0), n=20)
        for x in (-3.6, -1.2, 1.2, 3.6):
            for z in (.45, 3.02):
                K.ball("GoldBright", .11, (x, -1.52, z), n=14, rings=8)
        K.tube("Gold", rrect(3.68, 1.53, .1, 3.08, 4), .035, closed=True, sides=8)
        K.box("Cream", (.42, .02, .9), (-.35, .6, 3.39), rot=(0, 0, .35))

def Station_KitchenPassRange(K):
    L = K.L
    xs = K.pick((-4.2, 4.2), (-4.2, 4.2), (-4.2, -1.5, 1.5, 4.2), (-4.2, -1.5, 1.5, 4.2))
    for x in xs:
        for y in (-1.5, 1.5):
            if L == 0:
                K.box("Steel", (.28, .28, .45), (x, y, .225))
            else:
                K.cyl("Steel", .15, 0, .45, at=(x, y, 0), n=K.pick(4, 6, 6, 14))
    K.box("Steel", (9.0, 3.6, 2.9), (0, 0, 1.85), bev=.09)
    for x in (-2.93, 0, 2.93):
        K.box("Steel", (2.78, .12, 2.5), (x, -1.83, 1.85), bev=.04)
        if L >= 1:
            K.box("Charcoal", (1.5, .14, .13), (x, -1.93, 2.82), bev=.04)
    K.box("Steel", (9.2, 4.0, .22), (0, 0, 3.36), bev=.05)
    for x in (-2.8, 0, 2.8):
        at = (x, -.45, 0)
        if L >= 1:
            K.cyl("Charcoal", .95, 3.45, 3.58, at=at, n=K.pick(6, 8, 16, 28))
        if L == 1:
            K.cyl("NeonCoil", .9, 3.55, 3.6, at=at, n=8)
        if L >= 2:
            K.torus("NeonCoil", .86, .035, (x, -.45, 3.58), n=K.pick(6, 10, 12, 28), m=K.pick(3, 3, 3, 5))
        if L == 0:
            K.cyl("Copper", .8, 3.44, 4.75, at=at, n=5)
            K.cyl("Chili", .66, 4.72, 4.8, at=at, n=5)
        else:
            K.lathe("Copper", [(0, 3.55), (.7, 3.55), (.82, 3.68), (.82, 4.62), (.9, 4.7), (.9, 4.77), (.74, 4.77),
                               (.72, 4.45), (0, 4.45)] if L >= 2 else
                    [(0, 3.55), (.7, 3.55), (.82, 3.68), (.82, 4.76), (.73, 4.76), (.71, 4.45), (0, 4.45)],
                    at=at, n=K.pick(8, 8, 12, 28))
            K.cyl("Chili" if x else "Garlic", .735, 4.43, 4.58, at=at, n=K.pick(8, 8, 12, 28))
            for s in (-1, 1):
                if L == 1:
                    K.box("Copper", (.3, .36, .1), (x+s*.9, -.45, 4.4))
                else:
                    K.torus("Copper", .2, .055, (x+s*.9, -.45, 4.4), n=K.pick(6, 8, 8, 14), m=K.pick(3, 3, 3, 6), sx=.7)
        if L == 3:
            K.torus("Gold", .84, .03, (x, -.45, 4.1), n=24, m=4)
        if L >= 2:
            for i in range(K.pick(0, 0, 4, 7)):
                a = 2.4*i; r = .17*math.sqrt(i)
                K.ball("Scallion" if i % 2 else "Cilantro", (.11, .08, .05), (x+r*cos(a)*1.3, -.45+r*sin(a)*1.3, 4.59),
                       n=K.pick(0, 0, 6, 8), rings=K.pick(0, 0, 3, 4))
    K.box("Steel", (9.2, .25, 4.8), (0, 1.875, 5.75), bev=.05)
    for s in (-1, 1):
        K.box("Charcoal", (.32, .34, 4.6), (s*4.28, 1.65, 5.7), bev=.04)
    K.box("Steel", (9.0, 1.5, .18), (0, 1.07, 6.15), bev=.04)
    for x in (-2.8, 0, 2.8):
        if L == 0:
            K.box("NeonAmber", (.7, .5, .16), (x, .55, 6.01))
            continue
        K.cyl("Charcoal", .07, 5.55, 6.12, at=(x, .55, 0), n=K.pick(4, 4, 6, 12))
        K.lathe("Steel", [(0, 5.66), (.16, 5.66), (.48, 5.32), (0, 5.36)], at=(x, .55, 0), n=K.pick(6, 6, 8, 24))
        K.cyl("NeonAmber", .32, 5.3, 5.38, at=(x, .55, 0), n=K.pick(6, 6, 8, 24))
    k = K.pick(1, 1, 3, 6)
    def hr(hx, y0, y1, z):
        if L < 2:
            return [Vector((x, y, z)) for x, y in ((hx, y1), (-hx, y1), (-hx, y0), (hx, y0))]
        return [Vector((x, y+(y0+y1)/2, z)) for x, y, _ in rrect(hx, (y1-y0)/2, .12, 0, k)]
    K.loft("Steel", [hr(4.6, -1.25, 2.0, 7.65), hr(4.6, -1.25, 2.0, 7.95), hr(3.2, .25, 2.0, 8.65)])
    K.box("Steel", (2.0, 1.2, .65), (0, 1.3, 8.875), bev=.07)
    if L >= 1:
        K.box("Gold", (9.1, .1, .12), (0, -1.26, 7.8), bev=.03)
        K.box("Lacquer", (8.6, .08, .5), (0, 1.73, 4.0), bev=.02)
    if L >= 2:
        for x, c in K.pick((), (), ((-3.6, 2), (3.4, 2)), ((-3.6, 3), (-2.2, 2), (3.4, 3))):
            for i in range(c):
                plate(K, x, 1.0, 6.245+.034*i, .5)
        K.box("Charcoal", (5.6, .1, .1), (0, 1.74, 5.2), bev=.02)
        for i, x in enumerate((-2.3, -1.4, 1.4, 2.3)):
            K.tube("Steel", [(x, 1.68, 5.22), (x, 1.62, 4.4), (x, 1.55, 4.05)], .045)
            K.ball("Steel", (.17, .12, .14), (x, 1.53, 4.0), n=K.pick(0, 0, 6, 10), rings=K.pick(0, 0, 3, 5))
        for i, x in enumerate((.3, .85, 1.4)):
            col = ("Chili", "Sesame", "Cilantro")[i]
            K.cyl(col, .18, 6.22, 6.8, at=(x, 1.2, 0), bev=.05, n=K.pick(0, 0, 10, 20))
            K.cyl("Gold", .09, 6.77, 6.98, at=(x, 1.2, 0), n=K.pick(0, 0, 8, 14))
    if L == 3:
        for i in range(17):
            K.box("Charcoal", (.09, 1.05, .06), (-3.2+.4*i, -.35, 7.66), bev=.015)
        for x in (-4.2, -3.0, -1.8, -.6, .6, 1.8, 3.0, 4.2):
            K.ball("Steel", .07, (x, -1.27, 7.8), n=8, rings=4)
            K.ball("Charcoal", .14, (x*.95, -1.8, 3.12), n=10, rings=6)

def Station_DIYSauceBar(K):
    L = K.L
    K.box("DarkWood", (7.9, 3.5, .3), (0, 0, .15), bev=.06)
    K.box("Lacquer", (7.7, 3.3, 2.53), (0, 0, 1.515), bev=.1)
    fills = ("Chili", "Garlic", "Scallion", "Sesame", "Cilantro", "Sesame", "Cilantro", "Chili", "Garlic", "Scallion")
    if L < 2:
        K.box("Marble", (8.2, 3.8, .43), (0, 0, 2.935))
    else:
        K.holed_slab("Marble", 4.1, 1.9, 2.72, 3.15, 5, 2, .52, .3, k=K.pick(0, 0, 2, 5))
    rng = random.Random(7)
    for i in range(10):
        x, y = -3.28+1.64*(i % 5), -.95+1.9*(i//5)
        if L == 0:
            K.box(fills[i], (.95, .95, .14), (x, y, 3.19))
            continue
        if L == 1:
            K.lathe("Steel", [(0, 3.1), (.55, 3.1), (.63, 3.23), (0, 3.21)], at=(x, y, 0), n=8)
            K.lathe(fills[i], [(0, 3.18), (.5, 3.2), (0, 3.28)], at=(x, y, 0), n=8)
            continue
        K.lathe("Steel", [(0, 2.86), (.40, 2.86), (.54, 3.15), (.63, 3.19), (.61, 3.25), (.51, 3.24), (.40, 2.98), (0, 2.95)]
                if L == 3 else [(0, 2.86), (.42, 2.86), (.63, 3.2), (.52, 3.25), (0, 2.98)],
                at=(x, y, 0), n=K.pick(8, 8, 10, 14))
        K.lathe(fills[i], [(0, 2.96), (.47, 3.03), (.49, 3.11), (.3, 3.2), (0, 3.22)] if L == 3 else
                [(0, 2.96), (.49, 3.11), (.3, 3.2), (0, 3.22)], at=(x, y, 0), n=K.pick(8, 8, 8, 14))
        if L == 3 and i not in (0, 7):
            for j in range(4):
                a, r = rng.uniform(0, 2*pi), rng.uniform(0, .26)
                K.ball(fills[i], (.09, .07, .06), (x+r*cos(a), y+r*sin(a), 3.2), n=K.pick(0, 0, 6, 8), rings=4)
        if L == 3 or (L == 2 and i % 2 == 0):
            K.tube("Gold", [(x+.1, y+.05, 3.12), (x+.38, y+.2, 3.38), (x+.55, y+.3, 3.7)], .04)
    for s in (-1, 1):
        for y in (-1.66, 1.66):
            K.cyl("Lacquer", .14, 3.1, 6.3, at=(s*3.88, y, 0), n=K.pick(4, 6, 10, 16))
            if L >= 2:
                for z in K.pick((), (), (5.98,), (3.22, 5.98)):
                    K.cyl("Gold", .19, z-.09, z+.09, at=(s*3.88, y, 0), n=K.pick(0, 0, 8, 12))
    for y in (-1.66, 1.66):
        K.box("DarkWood", (8.0, .24, .26), (0, y, 6.18), bev=.04)
        if L >= 2 or y < 0:
            K.box("NeonAmber", (6.6, .14, .08), (0, y, 6.03))
    if L >= 1:
        for s in (-1, 1):
            K.box("DarkWood", (.24, 3.5, .26), (s*3.88, 0, 6.18), bev=.04)
    pagoda_roof(K, 4.1, 1.9, 6.22, 7.35, 2.6, .48, .18, trim=L >= 1, ribs=L == 3)
    K.box("Gold", (5.4, .28, .2 if L else .36), (0, 0, 7.34 if L else 7.42), bev=.05)
    for s in ((-1, 1) if L else ()):
        K.ball("GoldBright", .16, (s*2.62, 0, 7.44), n=K.pick(4, 6, 6, 12), rings=K.pick(2, 2, 3, 8))
    if L >= 1:
        K.tube("Gold", rrect(3.87, 1.67, .06, 2.55, 1), .055, closed=True)
        for x in (-2.55, 0, 2.55):
            K.box("LacquerBright", (2.25, .1, 1.7), (x, -1.66, 1.35), bev=.03 if L == 3 else 0)
    if L >= 2:
        for x in (-2.55, 0, 2.55):
            K.tube("Gold", rrect(.92, .66, .14, 0, K.pick(0, 0, 1, 2)), .035, closed=True, at=(x, -1.71, 1.35), rot=(pi/2, 0, 0))
            K.ball("GoldBright", (.17, .07, .17), (x, -1.72, 1.35), n=K.pick(0, 0, 6, 10), rings=K.pick(0, 0, 3, 5))
        K.box("DarkWood", (2.8, .12, .62), (0, -1.74, 5.82), bev=.04)
        K.box("Cream", (2.5, .08, .4), (0, -1.81, 5.82), bev=.02)
        for x in (-.8, -.27, .27, .8):
            K.ball("Lacquer", (.15, .04, .13), (x, -1.855, 5.82), n=K.pick(0, 0, 6, 10), rings=K.pick(0, 0, 3, 5))
        K.box("Lacquer", (7.8, .12, 1.0), (0, 1.74, 3.6), bev=.03)
        for x in [-3.2+1.6*i for i in range(5)] if L == 2 else [-3.2+.8*i for i in range(9)]:
            K.box("Gold", (.08, .08, .86), (x, 1.66, 3.6), bev=.015)
    if L == 3:
        for x in (-3.9, 3.9):
            for y in (-1.72, 1.72):
                K.tube("Gold", [(x, y, 6.62), (x, y, 5.95)], .025, sides=8)
                K.cyl("Lantern", .14, 5.55, 5.98, at=(x, y, 0), bev=.09)
                K.tube("Gold", [(x, y, 5.6), (x, y, 5.2)], .05, radii=[.04, .09], sides=12)
        for i, x in enumerate((-2.7, -2.15, 2.15, 2.7)):
            K.lathe("Wood", [(0, 3.12), (.2, 3.12), (.22, 3.6), (.08, 3.75), (.08, 3.9), (0, 3.9)], at=(x, 1.5, 0), n=12)

def Station_WaitingLoungeBench(K):
    L = K.L
    for x in ((-3.35, 3.35) if L == 0 else (-3.35, 0, 3.35)):
        for y in (-1.15, 1.15):
            K.cyl("Wood", .13, 0, .6, at=(x, y, 0), r1=.2, n=K.pick(4, 8, 10, 16))
            if L >= 1:
                K.cyl("Gold", .15, 0, .16, at=(x, y, 0), n=K.pick(4, 8, 10, 16))
    K.box("DarkWood", (6.9, 2.6, .36), (0, 0, .67), bev=.09)
    K.box("Lacquer", (6.7, .3, 2.25), (0, 1.2, 1.9), bev=.07)
    if L == 0:
        K.box("Cream", (6.6, 2.3, .72), (0, -.12, 1.18))
        K.box("Velvet", (6.6, .55, 2.05), (0, .94, 2.375))
    else:
        for i in (-1, 0, 1):
            K.cushion("Cream", 2.22, 2.28, .55, (i*2.18, -.17, .82), puff=.16)
            K.cushion("Velvet", 2.22, 2.05, .24, (i*2.18, 1.12, 2.375), puff=.15, rot=(pi/2, 0, 0),
                      tufts={2: [(3, 3), (5, 3)], 3: [(4, 3), (10, 3), (7, 7)]}.get(L, []))
    for s in (-1, 1):
        for y in (-1.15, 1.15):
            K.box("Wood", (.24, .26, 1.62), (s*3.45, y, 1.34), bev=.06)
        K.box("Wood", (.3, 2.8, .24), (s*3.45, 0, 2.2), bev=.09)
        if L >= 1:
            K.box("Cream", (.12, 2.1, 1.0), (s*3.45, 0, 1.35), bev=.03)
            K.tube("Gold", [(s*3.45, -1.3, 2.33), (s*3.45, 1.3, 2.33)], .04)
    if L >= 1:
        K.tube("Gold", [(-3.3, -1.31, 1.22), (3.3, -1.31, 1.22)], .045)
        K.tube("Gold", [(-3.3, -1.3, .66), (3.3, -1.3, .66)], .04)
    if L >= 2:
        for i in (-1, 0, 1):
            K.tube("Gold", rrect(1.04, .9, .2, 0, K.pick(0, 0, 2, 4)), .028, closed=True, at=(i*2.18, .84, 2.375), rot=(pi/2, 0, 0), sides=K.pick(0, 0, 4, 8))
        for s in (-1, 1):
            K.cushion("LacquerBright" if s < 0 else "Cream", 1.05, .95, .24, (s*2.65, .65, 1.92), puff=.14, rot=(pi/2, s*.14, 0))
            K.ball("Gold", .1, (s*3.45, -1.27, 2.32))
    if L == 3:
        for i in range(22):
            K.ball("Gold", .05, (-3.15+.3*i, -1.31, .66), n=8, rings=4)
        for x in (-2.18, 0, 2.18):
            for dx, z in ((-.37, 2.55), (.37, 2.55), (0, 2.1)):
                K.ball("Gold", (.075, .05, .075), (x+dx, .8, z), n=8, rings=6)

def Station_WaitingSnackCart(K):
    L = K.L
    for x in (-1.6, 1.6):
        for y in (-.95, .95):
            if L == 0:
                K.cyl("Charcoal", .35, -.1, .1, at=(x, y, .35), rot=(pi/2, 0, 0), n=6)
            else:
                K.torus("Charcoal", .26, .09, (x, y, .35), rot=(pi/2, 0, 0), n=K.pick(8, 8, 12, 20), m=K.pick(3, 3, 4, 8))
                K.cyl("Gold", .12, -.1, .1, at=(x, y, .35), rot=(pi/2, 0, 0), n=K.pick(4, 6, 8, 16))
            if L >= 2:
                K.box("Steel", (.14, .2, .5), (x, y, .57), bev=.02)
            K.tube("Gold", [(x, y, .72 if L >= 2 else .35), (x, y, 4.32)], .075)
            if L:
                K.ball("Gold", .1, (x, y, 4.3), n=K.pick(4, 6, 8, 12), rings=K.pick(2, 2, 4, 8))
    K.box("Wood", (3.6, 2.2, .14), (-.2+.2, 0, 1.07), bev=.04)
    K.box("DarkWood", (3.8, 2.6, .17), (-.1, 0, 2.475), bev=.06)
    K.tube("Gold", rrect(1.6, .95, .09, 4.24, K.pick(1, 1, 4, 8)) if L else [(1.6, .95, 4.24), (-1.6, .95, 4.24), (-1.6, -.95, 4.24), (1.6, -.95, 4.24)],
           .065, closed=True)
    K.box("Glass", (3.3, .06, .95), (0, -.95, 3.62))
    K.tube("Gold", [(1.6, -.95, 3.0), (2.33, -.95, 3.06), (2.33, .95, 3.06), (1.6, .95, 3.0)], .07)
    z = 2.55
    for x, kind in ((-1.35, "melon"), (-.15, "orange")):
        K.lathe("Cream", [(0, z-.02), (.34, z-.02), (.6, z+.42), (.53, z+.44), (.32, z+.1), (0, z+.09)] if L else
                [(0, z-.02), (.34, z-.02), (.6, z+.42), (0, z+.4)], at=(x, -.25, 0), n=K.pick(6, 8, 14, 32))
        if kind == "melon":
            half = [(.44*cos(pi+pi*i/8), .44*sin(pi+pi*i/8)) for i in range(9)] if L else [(-.42, 0), (0, -.42), (.42, 0)]
            rind = [(u*1.13, v*1.13) for u, v in half]
            for i, (dy, a) in enumerate(((-.2, .15), (.02, -.25), (.24, .35))[:K.pick(1, 2, 3, 3)]):
                K.prism("Melon", half, .14, at=(x, -.25+dy, z+.52), rot=(0, a, 0), bev=.02)
                if L:
                    K.prism("Scallion", rind, .11, at=(x, -.25+dy, z+.52), rot=(0, a, 0))
        else:
            spots = [(0, 0, .25)] if L == 0 else \
                    [(-.18, -.1, .28), (.19, -.08, .28), (0, .2, .28), (.01, 0, .55)]
            for dx, dy, dz in spots:
                K.ball("Orange", .25 if L else .36, (x+dx, -.25+dy, z+dz), n=K.pick(6, 6, 10, 16), rings=K.pick(3, 3, 5, 8))
    jars = K.pick(((1.0, .45),), ((.75, .5), (1.4, .35)), ((.75, .5), (1.4, .35), (1.05, -.5)), ((.75, .5), (1.4, .35), (1.05, -.5)))
    rng = random.Random(3)
    for ji, (x, y) in enumerate(jars):
        K.cyl("Glass", .31, z, z+.82, at=(x, y, 0), n=K.pick(6, 10, 10, 32), bev=.08)
        K.cyl("Gold", .26, z+.8, z+.94, at=(x, y, 0), n=K.pick(6, 10, 10, 32), bev=.03)
        if L >= 1:
            count = K.pick(0, 3, 4, 10)
            for i in range(count):
                a = 2.4*i; lay = i//3
                K.ball(("Popcorn", "Melon", "Violet", "Green")[(i+ji) % 4] if ji else "Popcorn", .11,
                       (x+.12*cos(a), y+.12*sin(a), z+.07+.6*lay/max(1, (count-1)//3)*min(1, count/8)),
                       n=K.pick(0, 4, 6, 8), rings=K.pick(0, 2, 3, 4))
    if L >= 1:
        for i in range(K.pick(0, 0, 4, 6)):
            x = -1.35+.54*i
            cup(K, x, -.45, 1.14, "Cream")
        if L >= 2:
            K.tube("Gold", rrect(1.82, 1.12, .12, 1.14, K.pick(0, 0, 3, 6)), .045, closed=True)
    if L >= 2:
        for s in (-1, 1):
            K.tube("Gold", [(s*1.6, -.95, 1.75), (s*1.6, .95, 1.75)], .04)
            K.box("Lacquer", (.1, 1.85, .7), (s*1.6, 0, 2.08), bev=.02)
        K.box("Glass", (3.3, 2.0, .06), (0, 0, 4.24))
        K.box("Lacquer", (.75, .55, .65), (.0, .65, 2.87), bev=.05)
        for i in range(K.pick(0, 0, 8, 24)):
            a = 2.4*i; r = .08*math.sqrt(i)
            K.ball("Popcorn", .11, (r*cos(a)*1.2, .65+r*sin(a)*.8, 3.2+.06*(i % 3)),
                   n=K.pick(0, 0, 6, 8), rings=K.pick(0, 0, 3, 4))
    if L == 3:
        for x in (-1.6, 1.6):
            for y in (-.95, .95):
                for sp in range(3):
                    K.box("Steel", (.5, .06, .05), (x, y, .35), rot=(0, sp*pi/3, 0))
        for i in range(5):
            K.box("Cream", (.07, .03, .6), (-.28+.14*i, .37, 2.87))
        K.box("Cream", (2.4, 1.3, .08), (-.2, 0, 1.17), bev=.02)
        for i in range(3):
            plate(K, -1.0+.85*i, .35, 1.2, .38)

def Station_NailSalonDesk(K):
    L = K.L
    for s in (-1, 1):
        K.box("Gold", (1.5, 2.8, .18), (s*2.0, .05, .09), bev=.04)
        K.box("Pink", (1.4, 2.7, 2.45), (s*2.0, .05, 1.37), bev=.12)
        if L >= 1:
            for z in (.95, 1.8):
                K.box("Cream", (1.15, .1, .68), (s*2.0, -1.31, z), bev=.03)
                K.ball("Gold", .09, (s*2.0, -1.39, z), n=K.pick(0, 6, 6, 12), rings=K.pick(0, 3, 3, 7))
    K.box("Pink", (2.8, .16, 1.5), (0, 1.15, 1.85), bev=.04)
    K.box("Marble", (5.8, 3.2, .24), (0, 0, 2.67), bev=.07)
    K.cushion("Pink", 2.0, .66, .15, (0, -1.1, 2.77), puff=.1)
    # polish rack
    K.box("Cream", (1.55, .8, .12), (-1.9, .55, 2.84), bev=.03)
    K.box("Cream", (1.55, .36, .27), (-1.9, .77, 3.02), bev=.03)
    cols = ("Melon", "Violet", "Lacquer", "Orange", "Pink", "Jade")
    per_row = K.pick((2, 1), (3, 2), (4, 4), (6, 6))
    for row, count in enumerate(per_row):
        y, z = (.37, 2.89) if row == 0 else (.77, 3.14)
        for i in range(count):
            x = -2.5 + 1.2*(i+.5)/count
            seg = K.pick(4, 6, 10, 14)
            K.cyl(cols[(i+row*3) % 6], .085 if L < 3 else .08, z, z+.27, at=(x, y, 0), n=seg, bev=.03)
            if L >= 1:
                K.cyl("Charcoal", .045, z+.25, z+.42, at=(x, y, 0), n=seg)
    # arched brass lamp
    K.cyl("Gold", .38, 2.77, 2.9, at=(2.25, .75, 0), n=K.pick(6, 10, 20, 32), bev=.04)
    arm = bez((2.25, .75, 2.85), (2.5, .75, 4.7), (1.75, .3, 4.75), (1.45, 0, 4.22), K.pick(4, 7, 14, 28))
    K.tube("Gold", arm, .07, sides=K.pick(3, 6, 8, 16))
    K.lathe("Gold", [(0, .34), (.14, .33), (.45, 0), (.38, -.01), (.11, .24), (0, .26)] if L else [(0, .34), (.45, 0), (0, .06)],
            at=(1.45, 0, 3.93), n=K.pick(6, 10, 16, 32))
    if L:
        K.ball("NeonAmber", .17, (1.45, 0, 4.06))
    # vanity mirror, top = 4.8
    mz = 4.8 - (.65+.09)*1.1
    K.box("Gold", (.95, .5, .12), (-.2, .95, 2.84), bev=.04)
    K.cyl("Gold", .09, 2.86, mz-.55, at=(-.2, .95, 0), n=K.pick(4, 8, 12, 20))
    K.torus("Gold", .65, .09, (-.2, .95, mz), rot=(pi/2, 0, 0), sy=1.1, n=K.pick(8, 12, 24, 48))
    K.cyl("Mirror", .63, -.035, .035, at=(-.2, .95, mz), rot=(pi/2, 0, 0), n=K.pick(8, 12, 24, 48), sy=1.1)
    if L >= 1:
        K.tube("Gold", rrect(2.86, 1.56, .08, 2.56, 1), .045, closed=True)
    if L >= 2:
        for i in range(K.pick(0, 0, 8, 12)):
            a = 2*pi*i/K.pick(1, 1, 8, 12) + pi/12
            K.ball("NeonAmber", .065, (-.2+.65*cos(a), .86, mz+.715*sin(a)), n=K.pick(0, 0, 6, 8), rings=K.pick(0, 0, 3, 4))
        K.cyl("Glass", .26, 2.77, 3.2, at=(1.2, .9, 0), bev=.06)
        for i in range(K.pick(0, 0, 4, 6)):
            K.ball("Cream", .11, (1.2+.1*cos(i*2.1), .9+.1*sin(i*2.1), 2.86+.055*i), n=K.pick(0, 0, 6, 12), rings=K.pick(0, 0, 3, 7))
        K.cyl("Gold", .2, 3.18, 3.28, at=(1.2, .9, 0), bev=.02)
        for i in range(2):          # rolled hand towels
            K.cyl("Cream", .15, -.4, .4, at=(2.1, -.75, 2.92+.2*i), rot=(0, pi/2, 0), bev=.04)
        K.cushion("Cream", 1.0, .65, .08, (-1.6, -.75, 2.77), puff=.05)
    if L == 3:
        K.torus("GoldBright", .74, .022, (-.2, .93, mz), rot=(pi/2, 0, 0), sy=1.06, n=48, m=6)
        for s in (-1, 1):
            K.tube("Gold", rrect(.56, .33, .08, 0, 4), .025, closed=True, at=(s*2.0, -1.36, .95), rot=(pi/2, 0, 0), sides=8)
            K.tube("Gold", rrect(.56, .33, .08, 0, 4), .025, closed=True, at=(s*2.0, -1.36, 1.8), rot=(pi/2, 0, 0), sides=8)
        for i, x in enumerate((.55, .9)):
            K.lathe("Cream", [(0, 2.77), (.15, 2.77), (.17, 3.1), (.07, 3.18), (.07, 3.28), (0, 3.28)], at=(x, .55+.2*i, 0), n=20)
        for i in range(4):
            K.box("Steel", (.05, .6, .035), (-.95+.15*i, -.5, 2.8), rot=(0, 0, .12*i), bev=.01)

def Station_TeaLoungeSet(K):
    L = K.L
    K.box("Tatami", (5.6, 4.0, .14), (0, 0, .07), bev=.03)
    K.box("DarkWood", (4.0, 2.4, .22), (0, 0, 1.01), bev=.06)
    for sx, sy in CORNERS:
        K.box("DarkWood", (.3, .3, .82), (sx*1.75, sy*.95, .52), bev=.07)
    K.box("Bamboo", (3.0, 1.55, .12), (0, 0, 1.17), bev=.03)
    if L >= 1:
        for i in range(K.pick(0, 6, 11, 14)):
            c = K.pick(1, 6, 11, 14)
            K.box("Bamboo", (2.75/c*.72, 1.4, .07), (-1.375+2.75*(i+.5)/c, 0, 1.245), bev=.015)
        for s in (-1, 1):
            K.box("Wood", (3.04, .1, .15), (0, s*.75, 1.25), bev=.025)
            K.box("Wood", (.1, 1.55, .15), (s*1.47, 0, 1.25), bev=.025)
        for s in (-1, 1):
            K.box("Velvet", (5.62, .22, .05), (0, s*1.88, .15), bev=.012)
    # gongfu teapot, knob top = 2.0
    x0 = -.72; n = K.pick(6, 12, 24, 40)
    K.lathe("Ceramic", [(0, 1.215), (.3, 1.215), (.48, 1.45), (.46, 1.6), (.26, 1.77), (0, 1.77)] if L < 2 else
            [(0, 1.215), (.28, 1.215), (.32, 1.28), (.43, 1.34), (.49, 1.46), (.47, 1.6), (.38, 1.7), (.24, 1.77), (0, 1.77)],
            at=(x0, 0, 0), n=n)
    K.lathe("Ceramic", [(0, 1.75), (.24, 1.75), (.18, 1.86), (0, 1.88)], at=(x0, 0, 0), n=n)
    K.ball("Gold", (.085, .085, .085), (x0, 0, 1.915), n=K.pick(6, 8, 14, 24), rings=K.pick(2, 4, 8, 12))
    K.tube("Ceramic", bez((x0+.36, 0, 1.45), (x0+.66, 0, 1.45), (x0+.62, 0, 1.68), (x0+.86, 0, 1.78), K.pick(2, 4, 8, 16)),
           .08, sides=K.pick(3, 6, 10, 16))
    K.tube("Ceramic", bez((x0-.4, 0, 1.68), (x0-.86, 0, 1.78), (x0-.86, 0, 1.32), (x0-.4, 0, 1.4), K.pick(3, 5, 10, 20)),
           .06, sides=K.pick(3, 6, 10, 16))
    for x, y in ((.45, -.35), (.95, -.35), (.45, .3), (.95, .3)):
        if L == 0:
            K.cyl("Cream", .1, 1.21, 1.44, at=(x, y, 0), r1=.17, n=6)
        else:
            cup(K, x, y, 1.27, "Cream")
            K.cyl("Sesame", .11, 1.34, 1.385, at=(x, y, 0), n=K.pick(6, 8, 10, 16))
    if L >= 2:
        for s in (-1, 1):
            K.box("Velvet", (.22, 4.02, .045), (s*2.68, 0, .15), bev=.012)
            K.box("DarkWood", (3.5, .09, .18), (0, s*.95, .87), bev=.02)
            K.cushion("Lacquer", .72, 1.5, .14, (s*2.33, 0, .13), puff=.09)
        for i in range(K.pick(0, 0, 9, 18)):
            c = K.pick(1, 1, 9, 18)
            K.box("Bamboo", (.035, 3.55, .025), (-1.85+3.7*i/(c-1), 0, .147))
        K.lathe("Glass", [(0, 1.1), (.17, 1.1), (.22, 1.42), (.18, 1.43), (.13, 1.17), (0, 1.16)], at=(.12, .6, 0), n=K.pick(0, 0, 16, 28))
    if L == 3:
        for s in (-1, 1):
            K.cushion("Lacquer", 1.6, .55, .12, (0, s*1.55, .13), puff=.08)
            K.tube("Gold", rrect(.3, .69, .1, .29, 5), .022, closed=True, at=(s*2.33, 0, 0), sides=8)
        K.cyl("Jade", .22, 1.11, 1.6, at=(1.75, .7, 0), bev=.08)
        K.cyl("Gold", .15, 1.58, 1.68, at=(1.75, .7, 0), bev=.02)
        K.ball("Gold", (.2, .16, .12), (1.72, -.65, 1.2), n=20, rings=12)
        for s in (-1, 1):
            K.ball("Gold", .055, (1.67, -.65+s*.09, 1.31), n=10, rings=6)
        K.tube("Gold", rrect(1.93, 1.13, .08, 1.07, 3), .025, closed=True, sides=8)
        K.box("Cream", (.55, .8, .05), (-1.73, -.4, 1.14), bev=.015)

def Station_BianLianStage(K):
    L = K.L
    K.box("Lacquer", (13.5, 8.5, .6), (0, 0, .3), bev=.1)
    K.box("LacquerBright", (12.6, 7.6, .6), (0, 0, .85), bev=.1)
    if L >= 1:
        K.tube("Gold", rrect(6.69, 4.19, .06, .57, 1), .065, closed=True)
        if L >= 2:
            K.tube("Gold", rrect(6.27, 3.77, .06, 1.12, 1), .065, closed=True)
        K.box("Gold", (3.0, .45, .32), (0, -4.0, .74), bev=.05)
    if L >= 2:
        K.box("Velvet", (8.6, 5.6, .08), (0, -.3, 1.17), bev=.02)
        K.tube("Gold", rrect(4.1, 2.6, .2, 1.21, 2), .045, closed=True, at=(0, -.3, 0))
    K.box("Lacquer", (11.2, .35, 7.0), (0, 3.3, 4.6), bev=.08)
    sn = K.pick(8, 10, 20, 32)
    K.cyl("NeonAmber", 2.05, 0, .12, at=(0, 3.17, 5.1), rot=(pi/2, 0, 0), n=sn, bev=.035)
    if L >= 1:
        K.torus("Gold", 2.1, .11, (0, 3.06, 5.1), rot=(pi/2, 0, 0), n=sn, m=K.pick(3, 3, 4, 6))
    if L >= 2:
        c = K.pick(0, 0, 14, 20)
        for i in range(c):
            a = 2*pi*i/c
            K.prism("Gold", [(-.17, 2.12), (.17, 2.12), (0, 2.72)], .08, at=(0, 3.11, 5.1), rot=(0, a, 0))
    for sx, sy in CORNERS:
        x, y = sx*5.65, sy*3.22
        K.cyl("Lacquer", .28, 1.1, 8.3, at=(x, y, 0), n=K.pick(4, 6, 8, 16))
        if L >= 1:
            if L >= 2 or sy < 0:
                K.cyl("Gold", .42, 1.1, 1.45, at=(x, y, 0), n=K.pick(6, 6, 10, 16))
            if L >= 2:
                K.cyl("Gold", .4, 7.6, 7.9, at=(x, y, 0), n=K.pick(6, 6, 10, 16))
    for y in (-3.22, 3.22):
        K.box("DarkWood", (11.85, .45, .65), (0, y, 8.13), bev=.08)
    if L >= 1:
        for s in (-1, 1):
            K.box("DarkWood", (.45, 6.8, .65), (s*5.65, 0, 8.13), bev=.08)
    for s in (-1, 1):
        if L == 0:
            K.box("Velvet", (1.7, .25, 6.85), (s*4.55, -2.95, 4.52))
            continue
        m = K.pick(0, 6, 8, 24)
        levels = K.pick((), ((1.1, 1.7), (3.1, 1.0), (8.0, 1.85)),
                        ((1.1, 1.75), (2.4, 1.3), (3.1, .9), (3.8, 1.2), (5.5, 1.65), (8.0, 1.85)),
                        ((1.1, 1.8), (2.4, 1.2), (2.9, .9), (3.1, .85), (3.4, .95), (4.8, 1.55), (6.5, 1.8), (8.0, 1.85)))
        rings = []
        for z, w in levels:
            front = [Vector((s*(5.55 - w*i/m), -2.98 + .14*sin(2*pi*4*i/m), z)) for i in range(m+1)]
            rings.append(front + [v + Vector((0, .16, 0)) for v in reversed(front)])
        K.loft("Velvet", rings)
        K.box("Gold", (1.12, .55, .3), (s*5.12, -2.92, 3.1), bev=.08)
    if L >= 1:
        scal = [(-5.5, 7.95), (-5.5, 7.35)]
        c = K.pick(0, 5, 9, 9); q = K.pick(0, 2, 4, 10)
        for i in range(c):
            x0 = -5.5 + 11*i/c
            scal += [(x0 + 11/c*j/q, 7.35 - .38*sin(pi*j/q)) for j in range(1, q+1)]
        scal += [(5.5, 7.95)]
        K.prism("Velvet", scal, .18, at=(0, -3.2, 0))
    pagoda_roof(K, 6.75, 4.25, 8.4, 10.45, 3.4, .85, .24, trim=L >= 1, ribs=False)
    if L == 3:
        pagoda_ribs(K)
    K.box("Gold", (7.1, .42, .34), (0, 0, 10.46), bev=.1)
    for s in (-1, 1):
        K.ball("GoldBright", (.22, .22, .3), (s*3.45, 0, 10.7), n=K.pick(4, 4, 6, 12), rings=K.pick(2, 2, 3, 8))
    K.ball("GoldBright", (.25, .25, .34), (0, 0, 10.66), n=K.pick(4, 4, 6, 12), rings=K.pick(2, 2, 3, 8))
    lx = K.pick((-2.6, 2.6), (-2.8, 2.8), (-3.0, -1.5, 1.5, 3.0), (-3.0, -1.5, 1.5, 3.0))
    for x in lx:
        y = -3.45
        K.tube("Gold", [(x, -3.3, 8.0), (x, y, 7.1)], .045)
        n = K.pick(6, 6, 8, 16)
        if L == 0:
            K.ball("Lantern", (.62, .62, .55), (x, y, 6.6), n=6, rings=3)
        else:
            K.lathe("Lantern", [(0, -.52), (.3, -.52), (.55, -.32), (.66, 0), (.55, .32), (.3, .52), (0, .52)], at=(x, y, 6.6), n=n)
            for z in ((7.12,) if L == 1 else (6.05, 7.12)):
                K.cyl("Gold", .3, z-.08, z+.08, at=(x, y, 0), n=n)
            if L >= 2:
                K.tube("Gold", [(x, y, 6.02), (x, y, 5.5)], .05, radii=[.04, .11])
        if L == 3:
            for r, z in ((.56, 6.3), (.665, 6.6), (.56, 6.9)):
                K.torus("Gold", r, .018, (x, y, z), n=n, m=4)
    if L == 3:
        for x, col in ((-3.25, "Cream"), (3.25, "Jade")):
            K.ball(col, (.62, .14, .78), (x, 3.11, 5.6), n=20, rings=10)
            for s in (-1, 1):
                K.ball("Charcoal", (.17, .05, .09), (x+s*.24, 2.985, 5.82), n=8, rings=6)
            K.ball("Lacquer", (.24, .06, .08), (x, 2.985, 5.3), n=10, rings=6)
        for i in range(26):
            K.ball("GoldBright", .075, (-6.0+.48*i, -4.25, .3), n=8, rings=4)

def pagoda_ribs(K):
    hx, hy, z0, z1, rhx, up, th = 6.75, 4.25, 8.4, 10.45, 3.4, .85, .24
    def pt(edge, f, t):
        x0, y0, x1, y1 = ((1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1), (-1, -1, 1, -1))[edge]
        x, y = x0+(x1-x0)*f, y0+(y1-y0)*f
        ax, ay = hx+(rhx-hx)*t, hy+(.18-hy)*t
        u = abs(2*f-1)
        return (x*ax, y*ay, z0+th + (z1-z0-th)*t - .28*sin(pi*t) + up*(1-t)**2*u**3)
    for edge, count in ((0, 5), (1, 9), (2, 5), (3, 9)):
        for c in range(1, count):
            K.tube("Gold", [pt(edge, c/count, i/7) for i in range(8)], .05, sides=4)

def Station_IntakeConveyor(K):
    L = K.L
    xs = K.pick((-4.7, 0, 4.7), (-4.7, -1.6, 1.6, 4.7), (-4.7, -1.6, 1.6, 4.7), (-4.7, -1.6, 1.6, 4.7))
    for x in xs:
        for y in (-1.32, 1.32):
            K.box("Steel", (.26, .26, 1.75 if L else 1.8), (x, y, .92 if L else .9), bev=.05)
            if L >= 1:
                K.cyl("Charcoal", .25, 0, .13, at=(x, y, 0), n=K.pick(6, 6, 8, 16))
        if L >= 1:
            K.box("Steel", (.14, 2.65, .14), (x, 0, .7), bev=.02)
    for s in (-1, 1):
        K.box("Steel", (10.5, .24, .52), (0, s*1.39, 1.95), bev=.07)
    K.box("Charcoal", (10.0, 2.66, .24), (0, 0, 1.96), bev=.05)
    for x in (-5.0+.02, 5.0-.02):
        K.cyl("Gold", .25, -1.34, 1.34, at=(x, 0, 1.96), rot=(pi/2, 0, 0), n=K.pick(6, 10, 20, 32), bev=.04)
    ribs = K.pick(0, 8, 18, 32)
    for i in range(ribs):
        K.box("Charcoal", (.09, 2.55, .06), (-4.7+9.4*i/(ribs-1), 0, 2.095), bev=.012)
    chev = [(-.3, -.85), (.2, -.85), (.65, 0), (.2, .85), (-.3, .85), (.15, 0)]
    for x in K.pick((-3.2, 2.0, 3.4), (-3.6, -2.2, 2.0, 3.4), (-3.9, -2.7, -1.5, 1.5, 2.7, 3.9), (-3.9, -2.7, -1.5, 1.5, 2.7, 3.9)):
        K.prism("NeonGreen", chev, .07, at=(x-.15, 0, 2.11), rot=(pi/2, 0, 0))
    for s in (-1, 1):
        K.cyl("Lacquer", .18, 1.8, 3.65, at=(0, s*1.52, 0), n=K.pick(4, 10, 18, 32))
    k = K.pick(4, 8, 18, 36)
    def arch(dx, r_off=0):
        return [(dx, (1.52+r_off)*cos(pi-pi*i/k), 3.58+(1.1+r_off)*sin(pi*i/k)) for i in range(k+1)]
    K.tube("Lacquer", arch(0), .18, sides=K.pick(3, 6, 8, 20))
    K.cyl("Gold", .2, 4.72, 4.93, n=K.pick(5, 8, 16, 28), bev=.04)
    K.ball("NeonGreen", .17, (0, 0, 5.03), n=K.pick(6, 8, 10, 24), rings=K.pick(3, 4, 5, 12))
    if L >= 1:
        K.box("Charcoal", (.5, 1.2, .34), (0, 0, 4.45), bev=.07)
    if L >= 1:
        K.box("NeonGreen", (.2, 1.0, .06), (0, 0, 4.26))
        for s in (-1, 1):
            for z in K.pick((), (3.55,), (2.25, 3.55), (2.25, 3.55)):
                K.torus("Gold", .165, .035, (0, s*1.52, z), n=K.pick(6, 8, 12, 24), m=K.pick(3, 3, 4, 8))
            K.box("Gold", (10.4, .08, .12), (0, s*1.53, 1.95), bev=.02)
    if L >= 2:
        for s in (-1, 1):
            K.tube("Gold", arch(s*.19), .045, sides=K.pick(0, 0, 4, 8))
            K.box("Charcoal", (9.4, .1, .1), (0, s*1.32, .45), bev=.02)
            for i in range(14 if L == 3 else 0):
                K.ball("Charcoal", .07, (-4.85+.746*i, s*1.51, 2.08), n=8, rings=4)
        for x in (-3.0, -1.0, 1.0, 3.0):
            K.cyl("Steel", .16, -1.34, 1.34, at=(x, 0, 1.78), rot=(pi/2, 0, 0))
        K.box("DarkWood", (1.0, 1.1, .85), (-3.3, 0, 2.52), bev=.07)
        K.box("Gold", (.22, 1.14, .89), (-3.3, 0, 2.52), bev=.02)
    if L == 3:
        K.box("Lacquer", (1.3, .7, .7), (3.2, -.9, 1.45), bev=.12)
        for i in range(5):
            K.box("Charcoal", (.1, .06, .45), (2.8+.2*i, -1.26, 1.45), bev=.015)
        K.ball("NeonCyan", .1, (3.7, -1.25, 1.62), n=16, rings=8)
        for s in (-1, 1):
            K.tube("Charcoal", bez((0, s*1.52, 3.5), (.45, s*1.55, 3.0), (.4, s*1.55, 2.4), (.1, s*1.5, 2.1), 16), .04, sides=8)

def Station_RobotChargingDock(K):
    L = K.L
    pn = K.pick(8, 16, 32, 56)
    K.lathe("Charcoal", [(0, 0), (1, 0), (1, .1), (.965, .16), (0, .16)] if L >= 1 else [(0, 0), (1, 0), (1, .16), (0, .16)],
            n=pn, sx=2.1, sy=1.8, shape=4)
    K.torus("NeonCyan", 1.42, .08, (0, -.22, .17), n=pn, m=K.pick(3, 4, 8, 12))
    K.cyl("NeonCyan", .72, .13, .19, at=(0, -.22, 0), n=pn)
    if L >= 2:
        K.torus("NeonCyan", 1.07, .035, (0, -.22, .17), n=pn)
    def sec(w, d, y, z):
        m = K.pick(8, 12, 24, 40)
        out = []
        for i in range(m):
            a = 2*pi*(i+.5)/m
            c, s = cos(a), sin(a)
            r = 1/((abs(c)**4+abs(s)**4)**.25)
            out.append(Vector((r*c*w/2, y+r*s*d/2, z)))
        return out
    body = [(1.6, .85, 1.15, .1), (1.22, .62, 1.18, 1.3), (1.2, .58, 1.15, 2.6), (1.45, .68, 1.05, 3.9), (1.35, .62, 1.03, 4.25)]
    if L >= 2:
        body = [(1.6, .85, 1.15, .1), (1.56, .83, 1.15, .3), (1.34, .7, 1.17, .65), (1.22, .62, 1.18, 1.3), (1.18, .58, 1.17, 2.0),
                (1.2, .58, 1.15, 2.6), (1.3, .62, 1.11, 3.3), (1.45, .68, 1.05, 3.9), (1.42, .66, 1.04, 4.15), (1.35, .62, 1.03, 4.25)]
    K.loft("Cream", [sec(*b) for b in body])
    K.box("LacquerBright", (1.42, .72, .34), (0, 1.02, 4.33), bev=.14)
    K.box("Charcoal", (.86, .2, 1.45), (0, .83, 2.65), bev=.06)
    for i in range(4):
        K.box("NeonGreen", (.62, .08, .22), (0, .72, 2.17+.32*i), bev=.02)
    if L >= 1:
        K.box("LacquerBright", (.3, .18, .95), (0, .84, 1.25), bev=.05)
    for s in (-1, 1):
        x = s*1.83
        rail = [(x, -.8, .1), (x, -.8, .52), (x, -.55, .68), (x, .85, .68), (x, 1.1, .52), (x, 1.1, .1)]
        K.tube("Gold", rail, .1, sides=K.pick(3, 6, 10, 16))
    if L >= 1:
        K.tube("Gold", [(-1.83, .9, .66), (-1.2, 1.55, .66), (1.2, 1.55, .66), (1.83, .9, .66)], .08)
        for s in (-1, 1):
            K.cyl("Gold", .09, .1, .68, at=(s*.9, 1.55, 0))
            K.box("Gold", (.26, .24, .2), (s*.34, .82, .72), bev=.04)
    if L >= 2:
        for s in (-1, 1):
            for y in (-.8, 1.1):
                K.cyl("Gold", .19, .12, .23, at=(s*1.83, y, 0), bev=.025)
            K.box("NeonCyan", (.09, .14, 2.3), (s*.55, .93, 2.35), bev=.02)
            for y in (-.35, .25):
                K.ball("Gold", .12, (s*1.83, y, .7))
        K.torus("Gold", .2, .035, (0, .68, 3.72), rot=(pi/2, 0, 0))
        bolt = [(.02, .2), (-.12, -.02), (0, -.02), (-.05, -.2), (.13, .05), (.01, .05), (.08, .2)]
        K.prism("NeonAmber", bolt, .1, at=(0, .71, 3.72))
        K.cyl("Charcoal", .22, -.06, .06, at=(0, .73, 3.72), rot=(pi/2, 0, 0))
    if L == 3:
        for i in range(12):
            a = 2*pi*i/12
            if sin(a) < .7:       # skip the ones hidden under the pillar
                K.ball("Steel", .08, (1.72*cos(a), -.22+1.42*sin(a), .17), n=12, rings=8)
        for i in range(5):
            K.box("Charcoal", (.7, .1, .07), (0, 1.47, 2.0+.18*i), bev=.02)
        for i, r in enumerate((.42, .34)):
            K.torus("Charcoal", r, .055, (0, 1.62, 1.1+.05*i), rot=(pi/2, 0, 0), n=40, m=8)
        K.box("Charcoal", (.2, .34, .2), (0, 1.5, 1.5), bev=.04)
