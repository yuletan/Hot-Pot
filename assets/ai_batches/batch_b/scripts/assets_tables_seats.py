import math
from math import cos, sin, pi
from hpkit import arc, rrect, bez

CORNERS = ((1, 1), (1, -1), (-1, 1), (-1, -1))

# ---- tableware -------------------------------------------------------------
def dish(K, x, y, z, fill="Chili", r=0.17):
    n = K.pick(6, 6, 6, 10)
    K.lathe("Cream", [(0, z-.01), (r*.7, z-.01), (r, z+.13), (r*.85, z+.14), (r*.6, z+.05), (0, z+.045)], n=n, at=(x, y, 0))
    K.cyl(fill, r*.76, z+.07, z+.11, at=(x, y, 0), n=n)

def plate(K, x, y, z, r=0.36):
    K.lathe("Cream", [(0, z-.01), (r*.7, z-.01), (r, z+.055), (r*.93, z+.075), (r*.7, z+.03), (0, z+.03)],
            n=K.pick(6, 8, 10, 16), at=(x, y, 0))
    if K.L == 3:
        K.torus("Gold", r*.95, .014, (x, y, z+.062), n=16, m=3)

def chopsticks(K, x, y, z, ang):
    dx, dy = cos(ang)*.05, sin(ang)*.05
    for s in (-1, 1):
        K.box("DarkWood", (.035, .8, .035), (x+s*dx, y+s*dy, z+.014), rot=(0, 0, ang))

def cup(K, x, y, z, mat="Ceramic"):
    K.lathe(mat, [(0, z-.01), (.09, z-.01), (.13, z+.15), (.11, z+.16), (.075, z+.05), (0, z+.045)],
            n=K.pick(6, 8, 8, 10), at=(x, y, 0))

def burner(K, cx, cy, surf, floor, rw, top):
    """black induction plate + glowing coils inside a true recess, brass collar up to `top`"""
    K.cyl("Charcoal", rw*.93, floor-.03, floor+.08, at=(cx, cy, 0), n=K.pick(6, 10, 16, 24))
    if K.L == 0:
        K.cyl("NeonCoil", rw*.55, floor+.05, floor+.11, at=(cx, cy, 0), n=6)
    else:
        for f in K.pick((), (.35, .68), (.3, .66), (.2, .38, .56, .74)):
            K.torus("NeonCoil", rw*f, .035, (cx, cy, floor+.085), n=K.pick(8, 8, 16, 24), m=K.pick(3, 3, 4, 4))
    a, b = rw-.02, rw+.13
    prof = [(a, surf-.04), (b, surf-.04), (b, top), (a, top)] if K.L < 2 else \
           [(a, surf-.04), (b, surf-.04), (b, top-.05), (b-.04, top), (a+.04, top), (a, top-.04)]
    K.lathe("Gold", prof, at=(cx, cy, 0), closed=True)

def settings(K, count, radius, z, turn=0.0, cups=False):
    for i in range(count):
        a = turn + 2*pi*i/count
        x, y = radius*cos(a), radius*sin(a)
        tx, ty = -sin(a), cos(a)
        plate(K, x, y, z)
        dish(K, x+tx*.55, y+ty*.55, z, ("Chili", "Sesame", "Scallion")[i % 3], .15)
        chopsticks(K, x-tx*.5, y-ty*.5, z, a + pi/2)
        if cups:
            cup(K, (radius-.5)*cos(a+.11), (radius-.5)*sin(a+.11), z)

# ---- tables ------------------------------------------------------------------
def Table_StarterSquare(K):
    L = K.L
    n = K.pick(8, 16, 24, 40); e = K.pick(100, 14, 14, 14)
    surf, floor, rw = 2.82, 2.54, 1.0
    if L == 0:
        prof = [(0, 2.45, e), (2.56, 2.45, e), (2.6, surf, e)]
    elif L == 1:
        prof = [(0, 2.45, e), (2.52, 2.45, e), (2.555, surf, e)]
    elif L == 2:
        prof = [(0, 2.45, e), (2.52, 2.45, e), (2.6, 2.53, e), (2.6, surf-.07, e), (2.53, surf, e)]
    else:
        prof = [(0, 2.45, e), (2.46, 2.45, e), (2.53, 2.48, e), (2.53, 2.54, e), (2.6, 2.6, e),
                (2.6, surf-.08, e), (2.57, surf-.03, e), (2.5, surf, e), (2.2, surf, e)]
    prof += [(rw, surf, 2), (rw, floor, 2), (0, floor, 2)]
    if L >= 2:
        prof = [(p[0]*(2.555/2.6) if p[0] > 2.3 else p[0],) + tuple(p[1:]) for p in prof]
    K.lathe("Wood", prof, n=n, shape=None)
    burner(K, 0, 0, surf, floor, rw, 3.0)
    K.box("DarkWood", (4.5, 4.5, .32), (0, 0, 2.32), bev=.05)
    for sx, sy in CORNERS:
        x, y = sx*2.0, sy*2.0
        if L == 0:
            K.box("DarkWood", (.45, .45, 2.5), (x, y, 1.25))
            continue
        legprof = [(0, 0), (.22, 0), (.25, .35), (.19, .55), (.30, 1.9), (.31, 2.47), (0, 2.47)]
        if L == 3:
            legprof = [(0, 0), (.22, 0), (.26, .25), (.26, .36), (.18, .5), (.17, .62), (.23, .9), (.29, 1.6),
                       (.25, 1.8), (.32, 1.92), (.32, 2.47), (0, 2.47)]
        K.lathe("DarkWood", legprof, n=K.pick(8, 8, 16, 24), at=(x, y, 0), shape=5)
        K.cyl("Gold", .29, 0, .3, at=(x, y, 0), n=K.pick(6, 8, 16, 24), r1=.27, bev=.04, shape=5)
    if L >= 1:
        K.tube("Gold", rrect(2.535, 2.535, .32, 2.66, K.pick(1, 3, 5, 8)), .065, closed=True)
    if L >= 2:
        for s in (-1, 1):
            K.box("DarkWood", (4.0, .16, .18), (0, s*2.0, .6), bev=.03)
            K.box("DarkWood", (.16, 4.0, .18), (s*2.0, 0, .6), bev=.03)
        br = [(0, 0), (.62, 0), (.5, -.12), (.28, -.16), (.16, -.34), (0, -.56)]
        for sx, sy in CORNERS:       # carved corner brackets under the apron
            K.prism("Gold", [(-sx*u, v) for u, v in br], .09, at=(sx*1.8, sy*2.0, 2.18), bev=.015)
        for i, (sx, sy) in enumerate(CORNERS):
            dish(K, sx*1.85, sy*1.45, surf, ("Chili", "Sesame", "Scallion", "Garlic")[i])
            chopsticks(K, sx*1.2, sy*2.05, surf, pi/2)
    if L == 3:
        for i, (sx, sy) in enumerate(CORNERS):
            plate(K, sx*1.45, sy*1.55, surf)
            cup(K, sx*2.15, sy*.75, surf)
        for s in (-1, 1):
            for t in [-1.5 + .5*i for i in range(7)]:
                K.ball("Gold", .07, (t, s*2.26, 2.32), n=10, rings=6)
                K.ball("Gold", .07, (s*2.26, t, 2.32), n=10, rings=6)

def Table_BoothRect(K):
    L = K.L
    surf, floor, rw = 2.82, 2.54, .82
    if L == 0:                  # far LOD: flat top, plates sit on it
        K.box("Marble", (4.0, 5.6, surf-2.45), (0, 0, (surf+2.45)/2))
        floor = surf
    else:
        K.holed_slab("Marble", 2.0, 2.8, 2.45, surf, 1, 2, rw, surf-floor)
    K.box("Lacquer", (4.2, 5.8, .25) if L == 0 else (4.02, 5.62, .25), (0, 0, 2.375), bev=.05)
    for s in (-1, 1):
        burner(K, 0, s*1.4, surf, floor, rw, 3.0)
    K.box("DarkWood", (2.2, 4.2, .26), (0, 0, .13), bev=.07)
    if L == 0:
        K.box("Lacquer", (.9, 3.0, 2.1), (0, 0, 1.29))
    else:
        K.box("Lacquer", (.62, 2.6, 2.1), (0, 0, 1.29), bev=.06)
        for s in (-1, 1):
            K.lathe("Lacquer", [(0, .22), (.62, .22), (.42, .5), (.36, 1.8), (.55, 2.3), (0, 2.3)] if L < 3 else
                    [(0, .22), (.66, .22), (.66, .34), (.5, .42), (.42, .62), (.34, 1.0), (.33, 1.6), (.4, 1.9),
                     (.56, 2.1), (.6, 2.3), (0, 2.3)], at=(0, s*1.45, 0), n=K.pick(8, 8, 18, 32))
            for z, r in ((.5, .43), (1.85, .40)):
                K.torus("Gold", r, .05, (0, s*1.45, z), n=K.pick(8, 8, 12, 20), m=K.pick(3, 3, 4, 6))
        K.tube("Gold", rrect(2.03, 2.83, .1, 2.62, K.pick(1, 2, 4, 8)), .07, closed=True)
    if L >= 2:
        for sx, sy in CORNERS:
            K.box("Gold", (.32, .32, .08), (sx*1.84, sy*2.64, surf+.01), bev=.02)
            K.cyl("Gold", .12, 0, .3, at=(sx*.95, sy*1.95, 0), bev=.03)
        for i, (x, y) in enumerate(((1.5, .25), (-1.5, .25), (1.5, -.25), (-1.5, -.25))):
            dish(K, x, y, surf, ("Chili", "Sesame", "Scallion", "Garlic")[i])
        for s in (-1, 1):
            for t in (-.5, .5):
                K.cyl("Steel", .11, 0, .1, at=(s*2.0, t, 2.37), rot=(0, s*pi/2, 0))
    if L == 3:
        for sx, sy in CORNERS:
            plate(K, sx*1.45, sy*2.3, surf, .34)
            chopsticks(K, sx*1.5, sy*.95, surf, 0)
            cup(K, sx*1.55, sy*1.75, surf)
        for s in (-1, 1):
            K.tube("Gold", rrect(1.9, 2.7, .08, 2.27, 6), .028, closed=True) if s > 0 else \
            K.tube("Gold", rrect(1.12, 2.12, .1, .25, 6), .035, closed=True)

def Table_VIPRound(K):
    L = K.L
    surf, floor, rw = 2.9, 2.62, 1.2
    prof = [(0, 2.45), (3.48, 2.45), (3.6, 2.58), (3.6, surf-.08), (3.52, surf)]
    if L == 0:
        prof = [(0, 2.45), (3.6, 2.45), (3.6, surf)]
    if L == 3:
        prof = [(0, 2.45), (3.3, 2.45), (3.42, 2.48), (3.44, 2.55), (3.57, 2.59), (3.6, 2.66),
                (3.6, surf-.1), (3.57, surf-.04), (3.5, surf), (2.9, surf)]
    K.lathe("Lacquer", prof + [(rw, surf), (rw, floor), (0, floor)], n=K.pick(12, 12, 24, 40))
    K.lathe("Marble", [(1.7, surf-.02), (2.6, surf-.02), (2.6, surf+.025), (1.7, surf+.025)], closed=True,
            n=K.pick(8, 10, 20, 32))
    burner(K, 0, 0, surf, floor, rw, 3.1)
    ped = [(0, 0), (1.95, 0), (.62, .55), (.62, 1.9), (1.5, 2.5), (0, 2.5)]
    if L >= 1:
        ped = [(0, 0), (2.0, 0), (2.0, .18), (1.65, .3), (1.0, .45), (.64, .9), (.6, 1.5), (.85, 2.0),
               (1.5, 2.35), (1.5, 2.5), (0, 2.5)]
    if L == 3:
        ped = [(0, 0), (2.0, 0), (2.04, .08), (2.0, .18), (1.82, .2), (1.78, .3), (1.4, .34), (1.0, .46),
               (.76, .66), (.64, .9), (.56, 1.2), (.6, 1.5), (.7, 1.75), (.85, 2.0), (1.15, 2.2), (1.5, 2.35),
               (1.55, 2.42), (1.5, 2.5), (0, 2.5)]
    K.lathe("Lacquer", ped, n=K.pick(8, 8, 16, 28))
    if L >= 1:
        for z, r in ((.19, 1.97), (.92, .66), (2.0, .87)):
            K.torus("Gold", r, .055, (0, 0, z), n=K.pick(8, 8, 16, 28), m=K.pick(3, 3, 4, 6))
        for r in (1.7, 2.6):
            K.torus("Gold", r, .03, (0, 0, surf+.012), n=K.pick(8, 10, 20, 32), m=K.pick(3, 3, 3, 4))
        K.torus("Gold", 3.56, .06, (0, 0, 2.68), n=K.pick(10, 12, 24, 40), m=K.pick(3, 3, 4, 6))
    if L == 2:
        settings(K, 6, 3.08, surf, turn=pi/6)
    if L == 3:
        settings(K, 8, 3.08, surf, turn=pi/8, cups=True)
        for i in range(8):
            a = 2*pi*i/8
            K.tube("Gold", [(r*cos(a), r*sin(a), z) for r, z in ((1.7, .28), (1.0, .47), (.66, .92), (.6, 1.5), (.85, 2.0), (1.45, 2.34))],
                   .045, sides=8)
        for i in range(16):
            a = 2*pi*i/16
            K.ball("GoldBright", (.09, .09, .05), (2.15*cos(a), 2.15*sin(a), surf+.035), n=8, rings=4)

def Table_LazySusanBanquet(K):
    L = K.L
    surf, floor, rw = 2.85, 2.6, 1.25
    prof = [(0, 2.5), (5.6, 2.5), (5.72, 2.6), (5.72, 2.78), (5.65, surf)]
    if L == 0:
        prof = [(0, 2.25), (5.7, 2.25), (5.7, surf)]
    K.lathe("Marble", prof + [(rw, surf), (rw, floor), (0, floor)], n=K.pick(8, 12, 20, 40))
    K.torus("Gold", 5.66, .09, (0, 0, 2.66), n=K.pick(8, 14, 20, 40), m=K.pick(3, 3, 4, 6))
    if L >= 1:
        K.cyl("Lacquer", 5.4, 2.22, 2.53, n=K.pick(8, 12, 20, 32), bev=.06)
    ped = [(0, 0), (3.0, 0), (1.85, .9), (2.7, 2.3), (0, 2.3)]
    if L >= 1:
        ped = [(0, 0), (3.0, 0), (3.0, .25), (2.35, .45), (1.85, 1.1), (1.9, 1.8), (2.7, 2.18), (2.7, 2.3), (0, 2.3)]
    K.lathe("Lacquer", ped, n=K.pick(8, 10, 16, 28))
    if L >= 1:
        K.lathe("Gold", [(2.2, surf-.02), (2.6, surf-.02), (2.6, 3.06), (2.2, 3.06)], closed=True, n=K.pick(8, 10, 18, 28))
    top = [(1.6, surf-.02 if L == 0 else 3.03), (3.7, surf-.02 if L == 0 else 3.03), (3.7, 3.18), (1.6, 3.18)] if L < 2 else \
          [(1.6, 3.03), (3.65, 3.03), (3.7, 3.08), (3.7, 3.13), (3.65, 3.18), (1.65, 3.18), (1.6, 3.14)]
    K.lathe("Jade", top, closed=True, n=K.pick(8, 12, 20, 40))
    burner(K, 0, 0, surf, floor, rw, 3.4)
    if L >= 1:
        K.torus("Gold", 3.7, .045, (0, 0, 3.105), n=K.pick(8, 12, 20, 40), m=K.pick(3, 3, 3, 4))
        for z, r in ((.26, 2.95), (1.1, 1.87), (2.18, 2.68)):
            K.torus("Gold", r, .07, (0, 0, z), n=K.pick(8, 10, 16, 28), m=K.pick(3, 3, 3, 6))
    if L >= 2:
        settings(K, K.pick(0, 0, 8, 10), 4.8, surf, turn=pi/10, cups=(L == 3))
    if L == 3:
        food = ("Chili", "Scallion", "Melon", "Garlic", "Orange", "Cilantro", "Sesame", "Popcorn")
        for i in range(6):
            a = 2*pi*i/6 + pi/6
            x, y = 2.72*cos(a), 2.72*sin(a)
            plate(K, x, y, 3.18, .46)
            K.ball(food[i], (.28, .28, .13), (x, y, 3.24), n=12, rings=6)
        for i in range(12):
            a = 2*pi*i/12
            K.prism("Gold", [(-.28, 0), (.28, 0), (.36, .35), (0, .85), (-.36, .35)], .12,
                    at=(2.5*cos(a), 2.5*sin(a), .22), rot=(.35, 0, a+pi/2), bev=.025)

def Table_RooftopGardenStone(K):
    L = K.L
    surf, floor, rw = 2.82, 2.54, 1.15
    P = ('poly', 8, pi/8)
    R = 3.4 / cos(pi/8)
    n = K.pick(8, 16, 32, 48); t = pi/8
    prof = [(0, 2.3, P), (R-.2, 2.3, P), (R, 2.5, P), (R, surf, P)]
    if L >= 2:
        prof = [(0, 2.3, P), (R-.28, 2.3, P), (R, 2.5, P), (R, surf-.08, P), (R-.08, surf, P)]
    if L == 3:
        prof = [(0, 2.3, P), (R-.42, 2.3, P), (R-.36, 2.36, P), (R-.2, 2.38, P), (R, 2.52, P), (R, 2.6, P),
                (R-.07, 2.64, P), (R, 2.68, P), (R, surf-.08, P), (R-.03, surf-.03, P), (R-.1, surf, P), (3.0, surf, P)]
    K.lathe("Stone", prof + [(rw, surf, 2), (rw, floor, 2), (0, floor, 2)], n=n, turn=t)
    K.lathe("Jade", [(1.6, surf-.02, 2), (2.75, surf-.02, P), (2.75, surf+.025, P), (1.6, surf+.025, 2)],
            closed=True, n=n, turn=t)
    burner(K, 0, 0, surf, floor, rw, 3.0)
    base = [(0, 0, P), (2.5, 0, P), (2.5, .3, P), (1.2, .8, P), (1.15, 1.7, P), (1.9, 2.35, P), (0, 2.35, P)]
    if L == 3:
        base = [(0, 0, P), (2.5, 0, P), (2.55, .08, P), (2.5, .3, P), (2.15, .34, P), (2.05, .44, P), (1.35, .6, P),
                (1.18, .85, P), (1.08, 1.25, P), (1.15, 1.7, P), (1.4, 2.0, P), (1.9, 2.2, P), (1.95, 2.35, P), (0, 2.35, P)]
    K.lathe("Stone", base, n=n, turn=t)
    petal = [(-.26, 0), (.26, 0), (.44, .4), (.3, .78), (0, 1.1), (-.3, .78), (-.44, .4)]
    if L >= 1:
        for i in range(8):
            a = 2*pi*i/8
            K.prism("Stone", petal, .18, at=(1.75*cos(a), 1.75*sin(a), .26), rot=(.36, 0, a+pi/2), bev=.04)
        K.tube("Gold", [(3.05*cos(t+2*pi*i/8), 3.05*sin(t+2*pi*i/8), surf+.01) for i in range(8)], .045, closed=True)
    if L >= 2:
        for i in range(8):
            a = 2*pi*(i+.5)/8
            K.prism("Jade", [(x*.72, z*.8) for x, z in petal], .14,
                    at=(1.72*cos(a), 1.72*sin(a), .26), rot=(.5, 0, a+pi/2), bev=.03)
        K.torus("Gold", 1.6, .03, (0, 0, surf+.012))
        for i in range(8):
            a = 2*pi*i/8
            K.ball("Gold", (.14, .14, .06), (3.2*cos(a+t), 3.2*sin(a+t), surf+.01))
        for i in range(4):
            a = 2*pi*i/4 + pi/4
            dish(K, 2.95*cos(a), 2.95*sin(a), surf+.02, ("Chili", "Sesame", "Scallion", "Garlic")[i], .2)
    if L == 3:
        for i in range(8):
            a = 2*pi*i/8
            plate(K, 2.2*cos(a+t), 2.2*sin(a+t), surf+.025, .34)
            chopsticks(K, 2.2*cos(a+t+.24), 2.2*sin(a+t+.24), surf+.025, a+t+pi/2)
        for i in range(16):
            a = 2*pi*(i+.5)/16
            K.prism("Stone", [(x*.5, z*.55) for x, z in petal], .1,
                    at=(2.22*cos(a), 2.22*sin(a), .26), rot=(.62, 0, a+pi/2), bev=.02)

# ---- seats ---------------------------------------------------------------------
def Seat_StarterStool(K):
    L = K.L
    if L < 3:
        K.cyl("DarkWood", .95, 1.6, 1.82, n=K.pick(8, 12, 20, 32), bev=.05)
        cush = [(0, 1.78), (.86, 1.78), (.72, 2.0), (0, 2.0)]
        if L >= 1:
            cush = [(0, 1.78), (.85, 1.78), (.87, 1.86), (.74, 1.96), (.4, 2.0), (0, 2.0)]
    else:
        K.lathe("DarkWood", [(0, 1.6), (.84, 1.6), (.9, 1.62), (.92, 1.66), (.89, 1.69), (.95, 1.72), (.95, 1.77),
                             (.92, 1.82), (.86, 1.83), (0, 1.83)], n=32)
        cush = [(0, 1.78), (.82, 1.78), (.86, 1.81), (.875, 1.86), (.84, 1.92), (.74, 1.96), (.55, 1.99), (.3, 2.0),
                (.14, 1.985), (.07, 1.96), (0, 1.96)]
    K.lathe("Velvet", cush, n=K.pick(8, 12, 20, 32))
    for sx, sy in CORNERS:
        steps = K.pick(1, 2, 4, 10)
        pts = [(sx*(.57-.13*i/steps), sy*(.57-.13*i/steps), .06+1.6*i/steps) for i in range(steps+1)]
        radii = [.095+.02*i/steps + (.035*max(0, sin(3*pi*i/steps)) if L == 3 else 0) for i in range(steps+1)]
        K.tube("DarkWood", pts, .1, radii=radii, sides=K.pick(4, 8, 12, 20))
        K.cyl("Gold", .13, 0, .2, at=(sx*.57, sy*.57, 0), n=K.pick(4, 8, 12, 24), r1=.12, bev=.03)
    K.torus("Gold", .745, .045, (0, 0, .6), n=K.pick(8, 12, 24, 40), m=K.pick(3, 4, 8, 12))
    if L >= 1:
        K.torus("Gold", .94, .025, (0, 0, 1.73), n=K.pick(8, 12, 24, 32), m=K.pick(3, 4, 6, 8))
    if L >= 2:
        K.torus("Gold", .855, .028, (0, 0, 1.835), n=K.pick(8, 12, 20, 32), m=K.pick(3, 4, 6, 8))
        for s in (-1, 1):
            K.box("DarkWood", (1.0, .08, .1), (0, s*.47, 1.3), bev=.02)
            K.box("DarkWood", (.08, 1.0, .1), (s*.47, 0, 1.3), bev=.02)
    if L == 3:
        K.ball("Gold", (.09, .09, .045), (0, 0, 1.965), n=16, rings=8)
        for i in range(20):
            a = 2*pi*i/20
            K.ball("Gold", .038, (.912*cos(a), .912*sin(a), 1.69), n=8, rings=6)

def Seat_LacquerDiningChair(K):
    L = K.L
    K.box("Lacquer", (2.2, 2.15, .28), (0, -.075, 1.79), bev=.07)
    if L == 0:
        K.box("Velvet", (1.8, 1.7, .2), (0, -.12, 2.0))
    else:
        K.cushion("Velvet", 1.82, 1.72, .14, (0, -.12, 1.91), puff=.1)
    for s in (-1, 1):
        x = s*.93
        K.cyl("Lacquer", .12, 0, 1.7, at=(x, -.98, 0), n=K.pick(6, 8, 14, 24))
        pts = [(x, .85, 0), (x, .86, 1.8), (x, .93, 2.8), (x, 1.02, 3.62)]
        if L >= 2:
            pts = bez((x, .85, 0), (x, .84, 1.6), (x, .84, 2.4), (x, 1.02, 3.62), K.pick(0, 0, 8, 16))
        K.tube("Lacquer", pts, .12, sides=K.pick(4, 8, 12, 20))
    crest = bez((-.99, 1.0, 3.56), (-.42, 1.06, 3.69), (.42, 1.06, 3.69), (.99, 1.0, 3.56), K.pick(3, 6, 14, 28))
    K.tube("Lacquer", crest, .13, sides=K.pick(4, 8, 12, 20))
    splat = [(-.26, 1.85), (.26, 1.85), (.4, 2.3), (.24, 2.85), (.42, 3.3), (.32, 3.66), (-.32, 3.66),
             (-.42, 3.3), (-.24, 2.85), (-.4, 2.3)]
    K.prism("LacquerBright", splat, .14, at=(0, .97, 0), bev=.025)
    K.cyl("Gold", .25, 0, .09, at=(0, .93, 2.95), rot=(pi/2, 0, 0), n=K.pick(6, 10, 20, 32), bev=.02)
    if L >= 1:
        K.box("DarkWood", (1.9, .09, .12), (0, -.98, .55), bev=.02)
        K.box("DarkWood", (1.9, .09, .12), (0, .85, .55), bev=.02)
        for s in (-1, 1):
            K.box("DarkWood", (.09, 1.85, .12), (s*.93, -.06, .38), bev=.02)
    if L >= 2:
        K.torus("Gold", .29, .025, (0, .875, 2.95), rot=(pi/2, 0, 0))
        apron = [(-.82, 0), (.82, 0), (.62, -.12), (.3, -.14), (.14, -.3), (0, -.34), (-.14, -.3), (-.3, -.14), (-.62, -.12)]
        K.prism("DarkWood", apron, .09, at=(0, -1.02, 1.68), bev=.015)
        for sx in (-1, 1):
            K.cyl("Gold", .145, 0, .22, at=(sx*.93, -.98, 0), bev=.03)
            K.cyl("Gold", .145, 0, .22, at=(sx*.93, .85, 0), bev=.03)
            K.ball("Gold", .125, (sx*.975, 1.0, 3.565))
    if L == 3:
        for i in range(8):
            a = 2*pi*i/8
            K.ball("GoldBright", (.06, .03, .06), (.14*cos(a), .84, 2.95+.14*sin(a)), n=10, rings=6)
        K.ball("GoldBright", (.07, .045, .07), (0, .84, 2.95), n=16, rings=8)
        K.tube("Gold", [(x, y-.02, z-.14) for x, y, z in crest][2:-2], .028, sides=8)
        K.tube("Gold", rrect(.93, .9, .12, 1.93, 6), .025, closed=True, at=(0, -.12, 0), sides=8)
        for i in range(9):
            K.ball("Gold", .045, (-.96+.24*i, -1.128, 1.79), n=8, rings=6)

def Seat_RedVelvetBoothBench(K):
    L = K.L
    K.box("DarkWood", (6.2, 2.8, .45), (0, 0, .225), bev=.07)
    K.box("Lacquer", (6.0, 2.25, 1.0), (0, -.14, .9), bev=.08)
    K.box("Lacquer", (6.2, .6, 3.95), (0, 1.1, 2.405), bev=.09)
    K.box("Gold", (6.2, .75, .25), (0, 1.025, 4.475), bev=.07)
    if L == 0:
        K.box("Velvet", (5.9, 2.15, .55), (0, -.24, 1.63))
        K.box("Velvet", (5.8, .36, 2.4), (0, .66, 3.1))
    else:
        seats = K.pick(1, 3, 3, 3)
        w = 5.94/seats
        for i in range(seats):
            K.cushion("Velvet", w+.02, 2.15, .42, (-2.97+w*(i+.5), -.24, 1.35), puff=.17)
        tufts = {2: [(i, 2) for i in (2, 4, 6, 8, 10)] + [(i, 4) for i in (3, 5, 7, 9)],
                 3: [(i, 3) for i in (4, 8, 12, 16, 20)] + [(i, 6) for i in (2, 6, 10, 14, 18, 22)] +
                    [(i, 9) for i in (4, 8, 12, 16, 20)]}.get(L, [])
        pts = K.cushion("Velvet", 5.8, 2.4, .24, (0, .86, 3.1), puff=.16, rot=(pi/2, 0, 0), tufts=tufts,
                        nx=K.pick(1, 7, 12, 24), ny=K.pick(1, 4, 6, 12))
        for p in pts:
            K.ball("Gold", (.085, .06, .085), p, n=K.pick(6, 6, 10, 14), rings=K.pick(3, 3, 5, 8))
        K.tube("Gold", [(-2.98, -1.25, 1.38), (2.98, -1.25, 1.38)], .045)
    if L == 0:
        for s in (-1, 1):
            K.box("Gold", (.1, .34, 3.3), (s*3.08, 1.1, 2.55))
    if L >= 1:
        for s in (-1, 1):
            K.box("Gold", (.08, 1.55, .6), (s*3.0, -.14, .92), bev=.025)
            K.box("Gold", (.1, .34, 3.3), (s*3.08, 1.1, 2.55), bev=.025)
    if L == 3:
        for i in range(25):
            K.ball("Gold", .055, (-2.88+.24*i, -1.385, .24), n=10, rings=6)
        for z in (1.88, 4.32):
            K.tube("Gold", [(-2.93, .78, z), (2.93, .78, z)], .04)
        for x in (-2.93, 2.93):
            K.tube("Gold", [(x, .78, 1.86), (x, .78, 4.36)], .04)

def Seat_VIPVelvetChair(K):
    L = K.L
    K.box("DarkWood", (2.15, 2.15, .32), (0, -.12, 1.49), bev=.08)
    if L == 0:
        K.box("Velvet", (2.05, 2.0, .45), (0, -.14, 1.86))
    else:
        K.cushion("Velvet", 2.08, 2.05, .36, (0, -.13, 1.6), puff=.2)
    st = K.pick(3, 4, 8, 20)
    for s in (-1, 1):
        front = bez((s*.92, -.95, 1.45), (s*1.1, -1.22, 1.05), (s*.78, -.82, .5), (s*1.0, -1.17, .1), st)
        back = bez((s*.92, .8, 1.5), (s*.9, .88, 1.0), (s*.9, .9, .55), (s*.96, 1.17, .1), st)
        for path in (front, back):
            radii = [.17 - .075*sin(min(1, i/st*1.25)*pi/2) for i in range(st+1)]
            K.tube("Gold" if L == 0 else "DarkWood", path, .12, radii=radii, sides=K.pick(4, 8, 12, 24))
            if L:
                K.ball("Gold", (.13, .13, .11), (path[-1].x, path[-1].y, .11), n=K.pick(4, 6, 12, 20))
    k = K.pick(2, 4, 8, 18)
    arch = [(-.9, 1.85), (.9, 1.85), (.98, 3.55)] + \
           [(.98*cos(a), 3.55+.8*sin(a)) for a in [pi*i/(2*k) for i in range(1, 2*k)]] + [(-.98, 3.55)]
    K.prism("Velvet", arch, .35, at=(0, .98, 0), bev=.07)
    K.tube("Gold", [(x, .81, z) for x, z in arch[1:] + arch[:1]], .06, closed=False, sides=K.pick(3, 6, 8, 12))
    for s in (-1, 1):
        K.cyl("Gold", .09, 1.45, 2.8, at=(s*1.12, -.68, 0), n=K.pick(4, 8, 14, 24))
        K.tube("Gold", [(s*1.14, -.9, 2.75), (s*1.14, -.5, 2.8), (s*1.13, .25, 2.84), (s*1.02, .7, 2.9), (s*.9, .98, 2.98)],
               .11, sides=K.pick(4, 6, 10, 20))
        if L >= 1:
            K.box("Velvet", (.24, 1.05, .14), (s*1.12, -.2, 2.93), bev=.06)
    K.cyl("Gold", .34, 0, .08, at=(0, .83, 3.55), rot=(pi/2, 0, 0), n=K.pick(6, 10, 20, 36), bev=.02)
    if L >= 2:
        star = [((.27 if i % 2 == 0 else .12)*cos(pi*i/8 + pi/2), (.27 if i % 2 == 0 else .12)*sin(pi*i/8 + pi/2))
                for i in range(16)]
        K.prism("GoldBright", star, .07, at=(0, .74, 3.55), bev=.012)
        for x, z in ((-.45, 2.45), (0, 2.45), (.45, 2.45), (-.23, 2.9), (.23, 2.9), (-.6, 3.0), (.6, 3.0)):
            K.ball("Gold", (.07, .05, .07), (x, .8, z))
    if L == 3:
        K.torus("Gold", .39, .025, (0, .80, 3.55), rot=(pi/2, 0, 0), n=40, m=8)
        for i in range(10):
            K.ball("Gold", .042, (-.93+.207*i, -1.205, 1.49), n=10, rings=6)
        K.tube("Gold", rrect(1.0, .98, .2, 1.67, 8), .028, closed=True, at=(0, -.13, 0), sides=8)

def Seat_BanquetDragonChair(K):
    L = K.L
    K.box("DarkWood", (2.35, 2.3, .36), (0, 0, 1.55), bev=.1)
    if L == 0:
        K.box("Velvet", (2.1, 2.05, .4), (0, -.05, 1.9))
    else:
        K.cushion("Velvet", 2.14, 2.08, .32, (0, -.05, 1.7), puff=.2,
                  tufts={2: [(4, 3)], 3: [(5, 3), (9, 3), (7, 5), (5, 7), (9, 7)]}.get(L, []))
    k = K.pick(4, 6, 14, 32)
    yf = -1.39 if L == 0 else -1.25
    rail = [(-1.21, yf, 2.66), (-1.21, -.55, 2.8)] + \
           [(1.21*cos(a), .1+1.16*sin(a), 3.0+.34*sin(a)) for a in [pi - pi*i/k for i in range(k+1)]] + \
           [(1.21, -.55, 2.8), (1.21, yf, 2.66)]
    K.tube("Gold" if L == 0 else "Lacquer", rail, .14, sides=K.pick(4, 6, 8, 16))
    posts = [(1.18, -.95, 2.74), (1.18, .1, 3.02)] + ([(.66, 1.06, 3.3)] if L >= 1 else [])
    for x, y, z in posts:
        for s in (-1, 1):
            K.cyl("Lacquer", .09, 1.6, z, at=(s*x, y, 0), n=K.pick(4, 6, 10, 20))
    for sx, sy in CORNERS:
        x, y = sx*1.0, sy*1.02
        if L == 0:
            K.box("DarkWood", (.32, .32, 1.35), (x, y, .78))
            K.box("Gold", (.42, .42, .22), (x, y, .11))
            continue
        K.lathe("DarkWood", [(0, .28), (.15, .28), (.14, .5), (.19, 1.1), (.21, 1.45), (0, 1.45)] if L < 3 else
                [(0, .28), (.17, .28), (.17, .36), (.13, .45), (.14, .65), (.19, .95), (.2, 1.1), (.17, 1.2),
                 (.22, 1.3), (.22, 1.45), (0, 1.45)], at=(x, y, 0), n=K.pick(6, 6, 10, 28))
        K.ball("Gold", .2, (x, y, .2), n=K.pick(6, 6, 12, 24))
        if L >= 2:
            K.torus("Gold", .17, .045, (x, y, .38), n=K.pick(8, 8, 10, 20), m=K.pick(3, 3, 3, 8))
            base = math.atan2(sy, sx)
            for da in (-.75, 0, .75):
                a = base + da
                K.tube("Gold", [(x+r*cos(a), y+r*sin(a), z) for r, z in ((.08, .38), (.22, .3), (.27, .14), (.25, .05))],
                       .05, radii=[.065, .06, .045, .025], sides=K.pick(0, 0, 5, 10))
    splat = [(-.55, 1.65), (.55, 1.65), (.7, 2.5), (.52, 3.2), (.74, 4.2), (-.74, 4.2), (-.52, 3.2), (-.7, 2.5)]
    K.prism("Lacquer", splat, .22, at=(0, 1.12, 0), bev=.04)
    crest = [(-.95, 4.1), (.95, 4.1), (1.0, 4.34), (.72, 4.44), (.5, 4.32), (.32, 4.52), (0, 4.58),
             (-.32, 4.52), (-.5, 4.32), (-.72, 4.44), (-1.0, 4.34)]
    K.prism("Gold", crest, .2, at=(0, 1.12, 0), bev=.04)
    K.ball("GoldBright", .14, (0, 1.12, 4.66), n=K.pick(6, 8, 14, 24), rings=K.pick(3, 5, 8, 14))
    if L:
        K.cyl("Gold", .32, 0, .1, at=(0, 1.05, 3.1), rot=(pi/2, 0, 0), n=K.pick(6, 10, 20, 32), bev=.025)
    for s in ((-1, 1) if L else ()):
        K.ball("Gold", .17, (s*1.18, -1.23, 2.66), n=K.pick(4, 8, 14, 24))
    if L == 1:
        for s in (-1, 1):
            K.torus("Gold", .2, .06, (s*.74, 1.0, 4.34), rot=(pi/2, 0, 0))
    if L >= 2:
        steps = K.pick(0, 0, 12, 28)
        for s in (-1, 1):
            spiral = [(s*(.74 + (.27-.2*i/steps)*cos(-pi/2 + 3.3*pi*i/steps)), .99,
                       4.3 + (.27-.2*i/steps)*sin(-pi/2 + 3.3*pi*i/steps)) for i in range(steps+1)]
            K.tube("GoldBright", spiral, .055, radii=[.07-.045*i/steps for i in range(steps+1)], sides=K.pick(0, 0, 6, 10))
        K.torus("GoldBright", .2, .03, (0, .95, 3.1), rot=(pi/2, 0, 0))
        K.tube("Gold", rrect(1.14, 1.11, .2, 1.73, K.pick(0, 0, 3, 8)), .03, closed=True)
    if L == 3:
        for i in range(8):
            a = 2*pi*i/8
            K.ball("GoldBright", (.07, .035, .07), (.13*cos(a), .945, 3.1+.13*sin(a)), n=10, rings=6)
        for s in (-1, 1):
            K.tube("Gold", bez((s*.46, 1.0, 1.95), (s*.8, 1.0, 2.6), (s*.25, 1.0, 3.4), (s*.62, 1.0, 4.05), 20), .032, sides=8)
