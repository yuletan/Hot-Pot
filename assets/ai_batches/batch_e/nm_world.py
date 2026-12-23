"""World content. build(L) with L = 0..3 (VL, L, M, H) returns a list of Mesh objects."""
import math
import random
import numpy as np
from nm_core import Mesh, pagoda_roof, rot

SIDES = (('W', -1), ('E', 1))
PLOT_X = 41.0
PLOT_Z = (-64.0, 0.0, 64.0)
ALLEY_Z = ((-38.0, -26.0), (26.0, 38.0))
PLOTS = [(1, -1, -64.0), (2, -1, 0.0), (3, -1, 64.0), (4, 1, -64.0), (5, 1, 0.0), (6, 1, 64.0)]
SPAWN = (0.0, 0.0, -18.0)
POST_Z = (-92, -36, -28, 28, 36, 92)
GLOW = {'Orange': 'lantern', 'Red': 'lantern_red', 'Cyan': 'cyan', 'Purple': 'purple'}


class World:
    def __init__(self):
        self.meshes = {}

    def m(self, name, material='atlas'):
        if name not in self.meshes:
            self.meshes[name] = Mesh(name, material)
        return self.meshes[name]

    def g(self, base, colour):
        name = '%s_Glow_%s' % (base, colour)
        if name not in self.meshes:
            self.meshes[name] = Mesh(name, 'glow', GLOW[colour])
        return self.meshes[name]


def frange(a, b, step):
    n = max(1, int(math.ceil((b - a) / step - 1e-9)))
    return [a + (b - a) * i / n for i in range(n + 1)]


# ---------------------------------------------------------------- street
def outside_circle(poly, centre, r):
    """Clip a convex polygon to the half-plane tangent to the circle (stays convex)."""
    c = np.array(centre)
    pts = [np.array(p) for p in poly]
    n = sum(pts) / len(pts) - c
    n = n / max(np.linalg.norm(n), 1e-9)
    out = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        da, db = (a - c) @ n - r, (b - c) @ n - r
        if da >= 0:
            out.append(a)
        if (da >= 0) != (db >= 0):
            out.append(a + (b - a) * da / (da - db))
    clean = []
    for p in out:
        if not clean or np.linalg.norm(p - clean[-1]) > .05:
            clean.append(p)
    if len(clean) > 2 and np.linalg.norm(clean[0] - clean[-1]) <= .05:
        clean.pop()
    if len(clean) < 3:
        return None
    area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(clean, clean[1:] + clean[:1]))) / 2
    return [tuple(p) for p in clean] if area > .4 else None


def street(w, L):
    rng = random.Random(1)
    for half, z0, z1 in (('N', -110.0, 0.0), ('S', 0.0, 110.0)):
        m = w.m('Street_CobblestoneBase_' + half)
        m.box(-17, 17, -3, 0, z0, z1, 'cobble_dark' if L >= 2 else 'cobble')
        m.box(-17, 17, -3, 0, *((-115, -110) if half == 'N' else (110, 115)), 'paver')
        for s in (-1, 1):
            m.box(s * 12.5, s * 17, -0.2, 0.40, z0, z1, 'stone')
            if L < 3:
                m.box(s * 12, s * 12.5, -0.2, 0.46, z0, z1, 'cream' if L else 'stone_dark')
            else:
                zs = frange(z0, z1, 4.4)
                for i, (a, b) in enumerate(zip(zs, zs[1:])):
                    m.box(s * 12, s * 12.5, -0.2, 0.50, a + .08, b - .08, 'cream' if i % 2 else 'stone')
                    m.box(s * 11.55, s * 11.95, -0.1, 0.10, a + .05, b - .05, 'stone_dark')
                    for k in range(2):
                        x0 = 12.65 + k * 2.15
                        m.box(s * x0, s * (x0 + 2.0), 0.35, 0.44, a + .09, b - .09, 'cobble_light' if (i + k) % 3 else 'stone')
        if L == 1:
            for z in frange(z0, z1, 10)[1:-1]:
                if abs(z - SPAWN[2]) > 11:
                    m.box(-12, 12, -0.1, 0.03, z - .2, z + .2, 'cobble_light')
        if L >= 2:
            dz, wmin, wmax = (4.8, 4.4, 6.4) if L == 2 else (3.05, 3.5, 4.6)
            zs = frange(z0, z1, dz)
            for i, (a, b) in enumerate(zip(zs, zs[1:])):
                x = -11.5 - (rng.random() * wmin * .5)
                while x < 11.5:
                    xa, xb = max(x, -11.5), min(x + rng.uniform(wmin, wmax), 11.5)
                    x = xb + 0.14
                    if xb - xa < 0.5:
                        continue
                    colour = rng.choice(['cobble', 'cobble', 'cobble_light', 'paver'])
                    nx = min(max(SPAWN[0], xa), xb)
                    nz = min(max(SPAWN[2], a), b)
                    if math.hypot(nx - SPAWN[0], nz - SPAWN[2]) >= 10.95:
                        m.box(xa, xb, -0.1, 0.045, a + .07, b - .07, colour)
                        continue
                    poly = outside_circle([(xa, a + .07), (xb, a + .07), (xb, b - .07), (xa, b - .07)],
                                          (SPAWN[0], SPAWN[2]), 10.95)
                    if poly:
                        m.prism(poly, -0.1, 0.045, colour)


def plaza(w, L):
    m = w.m('Street_SpawnPlaza')
    x, _, z = SPAWN
    seg = (8, 24, 32, 48)[L]
    m.disc(x, z, 2.6, -0.1, 0.062, seg, 'gold')
    m.annulus(x, z, 2.6, 3.4, -0.1, 0.070, seg, 'lacquer')
    m.annulus(x, z, 3.4, 8.2, -0.1, 0.055, seg, 'cream')
    m.annulus(x, z, 8.2, 9.4, -0.1, 0.070, seg, 'lacquer')
    m.annulus(x, z, 9.4, 10.0, -0.1, 0.080, seg, 'gold')
    m.annulus(x, z, 10.0, 10.9, -0.1, 0.044, seg, 'paver_light')
    if L >= 1:
        for k in range(8):
            a = k * math.pi / 4
            d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
            o = np.array([x, z])
            tip = 7.9 if k % 2 == 0 else 6.2
            m.prism([tuple(o + d * 3.5 + n * 1.0), tuple(o + d * tip), tuple(o + d * 3.5 - n * 1.0)],
                    0.0, 0.075, 'lacquer' if k % 2 == 0 else 'gold')
    if L >= 2:
        for k in range(12 if L == 2 else 24):
            a = 2 * math.pi * k / (12 if L == 2 else 24)
            m.disc(x + 8.8 * math.cos(a), z + 8.8 * math.sin(a), 0.32, 0.0, 0.095, 6 if L == 2 else 8, 'gold_light')
    if L >= 3:
        m.annulus(x, z, 1.5, 1.8, 0.0, 0.085, 32, 'lacquer_dark')
        for k in range(8):
            a = k * math.pi / 4 + math.pi / 8
            m.annulus(x + 7.0 * math.cos(a), z + 7.0 * math.sin(a), .35, .6, 0.0, 0.085, 10, 'gold')


def corner_plazas(w, L):
    m = w.m('Street_CornerPlazas')
    for s in (-1, 1):
        for zs in (-1, 1):
            m.box(s * 17, s * 65, -3, 0, zs * 90, zs * 115, 'paver')
            if L >= 2:
                step = 12 if L == 2 else 7
                for i, x in enumerate(frange(17.3, 64.7, step)[:-1]):
                    for j, z in enumerate(frange(90.3, 112.0, step)[:-1]):
                        if (i + j) % 2 == 0:
                            xs, zz = frange(17.3, 64.7, step), frange(90.3, 112.0, step)
                            m.box(s * (xs[i] + .08), s * (xs[i + 1] - .08), -0.1, 0.035, zs * (zz[j] + .08),
                                  zs * (zz[j + 1] - .08), 'paver_light')
            m.box(s * 19, s * 63, 0, 0.9, zs * 112.8, zs * 114.4, 'stone_dark')
            m.box(s * 19.3, s * 62.7, 0.8, 1.05, zs * 113.0, zs * 114.2, 'soil')
            n = (3, 6, 10, 18)[L]
            for k in range(n):
                x = s * (20.5 + 41 * k / (n - 1))
                m.ell((x, 1.8 + .3 * (k % 3), zs * 113.6), 1.0, 1.0 + .25 * (k % 2), .75,
                      (4, 4, 5, 7)[L], (2, 2, 3, 4)[L], 'foliage' if k % 3 else 'bamboo')


# ---------------------------------------------------------------- empty plot pads
def plots(w, L):
    """Nothing here rises above y = 0.045."""
    m = w.m('Plots_EmptyPads_1to6')
    for num, s, cz in PLOTS:
        cx = s * PLOT_X
        x0, x1, z0, z1 = cx - 24, cx + 24, cz - 26, cz + 26
        m.box(x0, x1, -3, 0, z0, z1, 'stone_dark' if L else 'pad_stone')
        for a, b, c, d in ((x0, x1, z0, z0 + 2), (x0, x1, z1 - 2, z1), (x0, x0 + 2, z0 + 2, z1 - 2), (x1 - 2, x1, z0 + 2, z1 - 2)):
            m.box(a, b, -0.1, 0.025, c, d, 'terracotta')
        if L == 0:
            m.box(x0 + 2, x1 - 2, -0.1, 0.02, z0 + 2, z1 - 2, 'pad_stone')
        else:
            nx, nz = [(None, None), (2, 3), (5, 6), (8, 9)][L]
            xs = [x0 + 2 + 44 * i / nx for i in range(nx + 1)]
            zs = [z0 + 2 + 48 * i / nz for i in range(nz + 1)]
            for i in range(nx):
                for j in range(nz):
                    m.box(xs[i] + .08, xs[i + 1] - .08, -0.1, 0.02, zs[j] + .08, zs[j + 1] - .08,
                          'pad_stone' if (i + j) % 2 else 'pad_stone2')
        for ex in (-1, 1):
            for ez in (-1, 1):
                px, pz = cx + ex * 24, cz + ez * 26
                m.box(px, px - ex * 5, 0, 0.042, pz, pz - ez * 1.0, 'lacquer')
                if L:
                    m.box(px, px - ex * 1.0, 0, 0.040, pz - ez * 1.0, pz - ez * 5, 'lacquer')
                if L >= 1:
                    m.box(px - ex * 1.2, px - ex * 2.6, 0, 0.045, pz - ez * 1.2, pz - ez * 2.6, 'gold')
        m.box(cx - 4, cx + 4, 0, 0.045, cz - 4, cz + 4, 'gold', tex={'+y': 'num%d' % num})


# ---------------------------------------------------------------- bamboo alleys
def bamboo(m, rng, x, z, L):
    h = rng.uniform(6.0, 10.5)
    lean = rng.uniform(-.35, .35), rng.uniform(-.25, .25)
    def at(t):
        return (x + lean[0] * t, h * t, z + lean[1] * t)
    col = rng.choice(['bamboo', 'bamboo', 'foliage', 'moss'])
    if L < 3:
        m.cyl(at(0), at(1), .17, .12, (3, 3, 4)[L], 'bamboo')
    else:
        for i in range(2):
            m.cyl(at(i / 2), at((i + 1) / 2), .18 - .03 * i, .15 - .03 * i, 5, 'bamboo')
        m.cyl(at(.494), at(.506), .23, .23, 5, 'moss')
    if L == 0:
        m.ell(at(.95), .9, 1.0, .9, 4, 2, col)
        return
    for _ in range((0, 2, 3, 5)[L]):
        t = rng.uniform(.52, 1.02)
        a = rng.uniform(0, 2 * math.pi)
        p = np.array(at(t)) + [math.cos(a) * .7, 0, math.sin(a) * .7]
        size = (0, 1.7, 1.75, 1.65)[L]
        m.ell(p, size, .09, size * .3, 4, 2, col, yaw=-a, roll=-.35)


def stone_lantern(w, base, m, x, z, L):
    seg = (4, 4, 5, 8)[L]
    m.box(x - .8, x + .8, 0, .4, z - .8, z + .8, 'stone_dark')
    m.post(x, z, .4, 1.8, .32, seg, 'stone')
    m.box(x - .7, x + .7, 1.8, 2.05, z - .7, z + .7, 'stone')
    w.g(base, 'Orange').box(x - .42, x + .42, 2.05, 2.85, z - .42, z + .42, 'lantern')
    if L >= 3:
        for dx in (-.48, .48):
            for dz in (-.48, .48):
                m.box(x + dx - .08, x + dx + .08, 2.05, 2.85, z + dz - .08, z + dz + .08, 'stone')
    m.cyl((x, 2.85, z), (x, 3.55, z), 1.1, .2, 4, 'stone_dark', phase=math.pi / 4)
    if L >= 2:
        m.ell((x, 3.7, z), .22, .24, .22, seg, 4, 'stone')


def alleys(w, L):
    for side, s in SIDES:
        rng = random.Random(10 + s)
        m = w.m('Alleys_BambooGardens_' + side)
        base = 'Alleys_BambooGardens'
        for z0, z1 in ALLEY_Z:
            zc = (z0 + z1) / 2
            m.box(s * 17, s * 65, -3, 0, z0, z1, 'moss')
            m.box(s * 17, s * 65, -0.1, 0.035, zc - 2, zc + 2, 'gravel')
            if L >= 1:
                for k, x in enumerate(frange(19.0, 63.0, (0, 8.0, 5.0, 3.4)[L])):
                    m.disc(s * x, zc + (.35 if k % 2 else -.35), 1.15, 0, 0.10, (0, 5, 6, 8)[L], 'stone')
            for wz in (z0 + .55, z1 - .55):
                m.box(s * 22, s * 60, 0, 1.8, wz - .3, wz + .3, 'lacquer')
                m.box(s * 21.7, s * 60.3, 1.8, 2.1, wz - .45, wz + .45, 'metal_dark')
                if L >= 2:
                    for x in frange(22, 60, 9.5):
                        m.box(s * (x - .3), s * (x + .3), 0, 2.3, wz - .38, wz + .38, 'gold')
                if L >= 3:
                    for x in frange(22, 60, 3.0):
                        m.cyl((s * x, 2.12, wz - .5), (s * x, 2.12, wz + .5), .15, .15, 5, 'roof_gold_dark')
            count = (4, 9, 13, 14)[L]
            for k in range(count):
                x = 20 + 42 * (k + rng.random() * .8) / count
                z = (z0 + rng.uniform(2.8, 3.8)) if (k // 3) % 2 else (z1 - rng.uniform(2.8, 3.8))
                bamboo(m, rng, s * x, z, L)
            for k, x in enumerate((24.0, 41.0, 58.0) if L else (41.0,)):
                stone_lantern(w, base, m, s * x, zc + (3.0 if k % 2 else -3.0), L)
            if L >= 2:
                for _ in range(4 if L == 2 else 9):
                    x = rng.uniform(19, 63)
                    z = zc + rng.choice([-1, 1]) * rng.uniform(2.4, 4.6)
                    r = rng.uniform(.3, .8)
                    m.ell((s * x, r * .35, z), r, r * .6, r * .8, 5, 3, rng.choice(['stone', 'stone_dark', 'grass']),
                          yaw=rng.random() * 3)


# ---------------------------------------------------------------- lane 1: service road
def roads(w, L):
    for side, s in SIDES:
        m = w.m('Logistics_ServiceRoads_' + side)
        m.box(s * 65, s * 83, -6, 0, -115, 115, 'asphalt')
        step, dash = ((26, 12), (10, 5), (7, 4), (6, 3.5))[L]
        z = -113.0
        while z + dash < 114:
            m.box(s * 73.75, s * 74.25, -0.1, 0.03, z, z + dash, 'gold')
            z += step
        for x in (68.6, 80.6):
            m.box(s * x, s * (x + .35), -0.1, 0.03, -115, 115, 'cream')
        for pz in PLOT_Z:
            m.box(s * 65, s * 68.3, -0.1, 0.035, pz - 9, pz + 9, 'paver_light')
            if L >= 3:
                for k in range(12):
                    m.box(s * 68.0, s * 68.3, 0, 0.05, pz - 9 + k * 1.5, pz - 9 + k * 1.5 + .75, 'gold' if L > 1 else 'black')
        cuts = [-115] + [v for pz in PLOT_Z for v in (pz - 5, pz + 5)] + [115]
        for a, b in zip(cuts[::2], cuts[1::2]):
            if L < 3:
                m.box(s * 82.4, s * 83, -0.1, 0.45, a, b, 'stone')
            else:
                zs = frange(a, b, 5.5)
                for i, (p, q) in enumerate(zip(zs, zs[1:])):
                    m.box(s * 82.4, s * 83, -0.1, 0.45, p + .05, q - .05, 'lacquer' if i % 2 else 'cream')
        for z in (-96, -32, 32, 96):
            x = s * 81.6
            seg = (3, 4, 5, 8)[L]
            m.post(x, z, 0, 7.5, .22, seg, 'metal_dark')
            if L:
                m.box(x, x - s * 2.0, 7.2, 7.45, z - .12, z + .12, 'metal_dark')
            w.g('Logistics_ServiceRoads', 'Orange').box(x - s * 2.4, x - s * 1.4, 6.8, 7.2, z - .4, z + .4, 'lantern')
        if L >= 2:
            for z in frange(-108, 108, 12.0 if L == 3 else 18.0):
                m.box(s * 70.9, s * 71.2, 0, 0.07, z - .15, z + .15, 'gold_light')
                m.box(s * 77.6, s * 77.9, 0, 0.07, z - .15, z + .15, 'cream')
        if L >= 3:
            for z in frange(-104, 104, 16):
                m.box(s * 81.0, s * 82.3, -0.1, 0.05, z - 1.0, z + 1.0, 'metal_dark')
                for k in range(5):
                    m.box(s * 81.1, s * 82.2, 0, 0.08, z - .85 + k * .4, z - .68 + k * .4, 'metal')


# ---------------------------------------------------------------- lane 2: canal and piers
def crate(m, x, y, z, a, L, yaw=0.0):
    m.obox((x, y + a / 2, z), (a, a, a), 'wood_light', yaw=yaw)
    if L >= 2:
        for dy in (.08, a - .05):
            m.obox((x, y + dy, z), (a + .12, .16, a + .12), 'wood_dark', yaw=yaw)


def water_surface(w, L):
    m = w.m('Logistics_CanalWater', 'water')
    for s in (-1, 1):
        if L < 2:
            m.box(s * 84.5, s * 109.5, -2.6, -2.2, -114, 114, 'water')
            continue
        nx, nz = (3, 22) if L == 2 else (6, 48)
        xs = sorted(s * (84.5 + 25 * i / nx) for i in range(nx + 1))
        rings = []
        for j in range(nz + 1):
            z = -114 + 228 * j / nz
            top = [(x, -2.2 + .035 * math.sin(x * .9 + z * .45) + .02 * math.sin(z * 1.3 - x * .4), z) for x in xs]
            rings.append(top + [(xs[-1], -2.7, z), (xs[0], -2.7, z)])
        cols = ['water'] * (nx + 3)
        m.loft(rings, 'water', edge_colors=cols)


def pier(w, m, s, pz, L):
    seg = (4, 4, 5, 8)[L]
    if L < 2:
        m.box(s * 84.5, s * 102, -0.7, 0, pz - 5, pz + 5, 'wood')
    else:
        m.box(s * 84.5, s * 102, -0.7, -0.12, pz - 5, pz + 5, 'wood_dark')
        xs = frange(84.5, 102, 3.5 if L == 2 else 2.0)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            m.box(s * (a + .04), s * (b - .04), -0.2, 0.0, pz - 5.1, pz + 5.1, 'wood' if i % 2 else 'wood_light')
    m.box(s * 83, s * 84.5, -0.2, 0.01, pz - 5, pz + 5, 'stone')
    for x in ((88, 100) if L == 0 else (87.5, 94, 100.5)):
        for dz in (-4.3, 4.3):
            if L:
                m.post(s * x, pz + dz, -4.3, -0.4, .55, seg, 'wood_dark')
    if L >= 1:
        for x in (90, 101):
            for dz in (-4.5, 4.5):
                m.post(s * x, pz + dz, 0, .9, .35, seg, 'metal_dark')
                if L >= 2:
                    m.post(s * x, pz + dz, .9, 1.15, .52, seg, 'metal_dark')
    # crane
    bx, bz = s * 99.0, pz + 3.3
    tip = s * 106.5
    m.box(bx - 1.1, bx + 1.1, 0, .8, bz - 1.1, bz + 1.1, 'metal_dark')
    if L < 3:
        m.box(bx - .35, bx + .35, .8, 9.6, bz - .35, bz + .35, 'gold')
        m.box(bx - s * 2.0, tip, 9.0, 9.66, bz - .28, bz + .28, 'lacquer')
    else:
        for dx in (-.55, .55):
            for dz in (-.55, .55):
                m.box(bx + dx - .1, bx + dx + .1, .8, 9.4, bz + dz - .1, bz + dz + .1, 'gold')
        for k in range(6):
            y0, y1 = .9 + k * 1.4, .9 + (k + 1) * 1.4
            for dz in (-.55, .55):
                m.tube([(bx - .55, y0 if k % 2 else y1, bz + dz), (bx + .55, y1 if k % 2 else y0, bz + dz)], .08, 4, 'gold')
            for dx in (-.55, .55):
                m.tube([(bx + dx, y0, bz - .55), (bx + dx, y1, bz + .55)], .08, 4, 'gold')
        for dy in (9.0, 9.9):
            m.box(bx - s * 2.2, tip, dy, dy + .18, bz - .3, bz + .3, 'lacquer')
        xs = frange(0, 9.3, 1.3)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            m.tube([(bx - s * 2.2 + s * a, 9.1 if i % 2 else 9.95, bz), (bx - s * 2.2 + s * b, 9.95 if i % 2 else 9.1, bz)],
                   .08, 4, 'lacquer')
        m.box(bx - s * 2.6, bx - s * 1.6, 8.4, 9.4, bz - .6, bz + .6, 'metal_dark')
    if L >= 1:
        m.tube([(tip - s * .3, 9.1, bz), (tip - s * .3, 3.6, bz)], .07, 3 if L < 3 else 6, 'metal_dark')
        crate(m, tip - s * .3, 1.6, bz, 2.0, L, .3)
    if L >= 1:
        crate(m, s * 89.5, 0, pz - 3.0, 1.9, L, .2)
        crate(m, s * 91.8, 0, pz - 2.7, 1.5, L, -.25)
    if L >= 2:
        crate(m, s * 90.0, 1.9, pz - 3.0, 1.3, L, .5)
        for k, (x, dz) in enumerate(((94.5, -3.4), (96.2, -3.0), (95.4, -1.6))):
            m.post(s * x, pz + dz, 0, 1.6, .65, seg, 'wood')
            for y in (.3, 1.3):
                m.post(s * x, pz + dz, y - .08, y + .08, .70, seg, 'metal_dark')


def sampan(m, s, x, z, L, sail):
    n = 5 if L < 3 else 9
    rings = []
    for i in range(n):
        t = i / (n - 1)
        wid = 2.1 * math.sin(math.pi * (.06 + .88 * t)) ** .7
        lift = 1.1 * abs(2 * t - 1) ** 3
        zz = z - 7 + 14 * t
        rings.append([(s * x - wid, -1.3 + lift, zz), (s * x - wid * .6, -2.7 + lift * .6, zz),
                      (s * x + wid * .6, -2.7 + lift * .6, zz), (s * x + wid, -1.3 + lift, zz)])
    m.loft(rings, 'wood', edge_colors=['wood_dark', 'wood_dark', 'wood_dark', 'wood_light'])
    hut = [[(s * x + 1.6 * math.cos(a), -1.3 + 1.9 * math.sin(a), zz) for a in [math.pi * k / 6 for k in range(7)]]
           for zz in (z - 2.5, z + 1.5)]
    m.loft(hut, sail)
    if L >= 2:
        m.post(s * x, z + 3.5, -1.5, 5.0, .14, 6, 'wood_dark')
        m.box(s * x - .06, s * x + .06, 1.2, 4.6, z + 1.9, z + 5.0, sail)


def canal(w, L):
    water_surface(w, L)
    for side, s in SIDES:
        m = w.m('Logistics_CanalAndPiers_' + side)
        m.box(s * 83, s * 84.5, -6, 0, -115, 115, 'stone')
        m.box(s * 84.5, s * 109.5, -6, -4.2, -114, 114, 'soil')
        m.box(s * 109.5, s * 112.6, -6, -1.2, -114, 114, 'stone_dark')
        for zs in (-1, 1):
            m.box(s * 84.5, s * 112.6, -6, 0, zs * 114, zs * 115, 'stone')
        if L >= 2:
            zs = frange(-114, 114, 14.0 if L == 2 else 6.0)
            for i, (a, b) in enumerate(zip(zs, zs[1:])):
                m.box(s * 84.45, s * 84.75, -2.0, -1.0 if i % 2 else -.7, a + .2, b - .2, 'stone_dark')
                if L == 3:
                    m.box(s * 84.45, s * 84.7, -.6, -.15, a + 1.4, min(b + 1.2, 114), 'cobble_light')
        for pz in PLOT_Z:
            pier(w, m, s, pz, L)
            if L >= 2:
                sampan(m, s, 90.0 if pz else 96.0, pz + 15 if pz < 1 else pz - 15, L, 'terracotta' if pz else 'cream')
            if L >= 1:
                for x in (101.6,):
                    w.g('Logistics_CanalAndPiers', 'Orange').ell((s * x, 1.75, pz - 4.5), .4, .5, .4, (4, 4, 6, 8)[L], (2, 2, 3, 4)[L], 'lantern')


# ---------------------------------------------------------------- lane 3: cliffs and airfield
def rock_tier(m, s, rng, xf, xin, top, L, amp):
    zs = frange(-115, 115, (80, 30, 11, 6.5)[L])
    bands = (1, 2, 3, 5)[L]
    ys = [-6 + (top + 6) * i / bands for i in range(bands + 1)]
    rings = []
    for k, z in enumerate(zs):
        face = [xf + rng.random() * (amp if L else 0) for _ in ys]
        rings.append([(s * xin, -6, z)] + [(s * x, y, z) for x, y in zip(face, ys)] + [(s * xin, top, z)])
    pal = ['rock_dark', 'rock', 'rock_light', 'rock', 'rock_dark', 'rock_light']
    cols = ['rock_dark'] + [pal[i % 6] for i in range(bands)] + ['rock', 'rock_dark']
    m.loft(rings, 'rock', edge_colors=cols)


def pine(m, x, y, z, h, L):
    seg = (4, 4, 5, 7)[L]
    m.post(x, z, y, y + h * .3, .2, seg, 'wood_dark')
    tiers = (1, 2, 3, 3)[L]
    for i in range(tiers):
        yy = y + h * (.22 + .24 * i)
        m.cyl((x, yy, z), (x, yy + h * .42, z), h * (.27 - .05 * i), 0, seg, 'grass_dark' if i % 2 else 'foliage')


def airfields(w, L):
    base = 'Logistics_CliffAirfields'
    for side, s in SIDES:
        rng = random.Random(30 + s)
        m = w.m(base + '_' + side)
        rock_tier(m, s, rng, 111.0, 114.8, 1.5, L, 1.0)
        rock_tier(m, s, rng, 113.4, 117.2, 5.6, L, 1.0)
        rock_tier(m, s, rng, 115.6, 119.6, 10.0, L, 1.0)
        m.box(s * 112.2, s * 113.5, 1.4, 1.75, -115, 115, 'grass')
        m.box(s * 114.6, s * 115.7, 5.5, 5.85, -115, 115, 'grass_dark')
        m.box(s * 119.0, s * 141.0, -6, 9.6, -115, 115, 'rock_dark')
        m.box(s * 119.6, s * 120.5, 9.6, 10.0, -115, 115, 'grass')
        m.box(s * 120.5, s * 137.0, 9.6, 10.0, -115, 115, 'asphalt')
        m.box(s * 137.0, s * 141.0, 9.6, 10.0, -115, 115, 'grass')
        step, dash = ((40, 20), (18, 9), (11, 6), (10, 5.5))[L]
        z = -96.0
        while z + dash < 98:
            m.box(s * 128.45, s * 129.05, 9.9, 10.04, z, z + dash, 'cream')
            z += step
        for x in (121.6, 135.6):
            m.box(s * x, s * (x + .4), 9.9, 10.04, -112, 112, 'gold')
        if L >= 1:
            for zs in (-1, 1):
                for k in range(6):
                    x = 123.0 + k * 2.1
                    m.box(s * x, s * (x + 1.1), 9.9, 10.035, zs * 101, zs * 110, 'cream')
            bz = frange(-105, 105, (0, 70, 35, 30)[L])
            for z in bz:
                for x in (121.0, 136.6):
                    m.post(s * x, z, 10, 10.8, .15, (0, 3, 4, 6)[L], 'metal_dark')
                    w.g(base, 'Orange').ell((s * x, 11.05, z), .32, .32, .32, (0, 4, 4, 6)[L], (0, 2, 2, 4)[L], 'lantern')
        # windsock
        wz = s * 34.0
        m.post(s * 138.8, wz, 10, 16, .18, (3, 4, 6, 10)[L], 'metal')
        nseg = (1, 2, 4, 5)[L]
        for i in range(nseg):
            a, b = i * 3.6 / nseg, (i + 1) * 3.6 / nseg
            m.cyl((s * 138.8, 15.5 - a * .12, wz + .15 + a), (s * 138.8, 15.5 - b * .12, wz + .15 + b),
                  .85 - a * .13, .85 - b * .13, (4, 6, 8, 12)[L], 'white' if i % 2 else 'orange')
        # control tower
        tx, tz = s * 138.3, s * 100.0
        seg = (4, 6, 8, 12)[L]
        m.box(tx - 2.2, tx + 2.2, 10, 11.2, tz - 2.2, tz + 2.2, 'stone_dark')
        m.post(tx, tz, 11.2, 20.5, 1.6, seg, 'cream', r1=1.2)
        m.post(tx, tz, 20.5, 21.1, 2.5, seg, 'lacquer')
        m.post(tx, tz, 21.1, 23.5, 2.0, seg, 'glass', r1=2.45)
        m.cyl((tx, 23.5, tz), (tx, 25.8, tz), 3.1, .2, seg, 'roof_gold')
        m.post(tx, tz, 25.6, 28.0, .12, 4, 'metal_dark')
        w.g(base, 'Red').ell((tx, 28.2, tz), .35, .35, .35, 4 if L < 2 else 8, 2 if L < 2 else 4, 'lantern_red')
        if L >= 2:
            for k in range(8 if L == 2 else 16):
                a = 2 * math.pi * k / (8 if L == 2 else 16)
                m.tube([(tx + 2.05 * math.cos(a), 21.1, tz + 2.05 * math.sin(a)),
                        (tx + 2.5 * math.cos(a), 23.5, tz + 2.5 * math.sin(a))], .09, 4, 'metal_dark')
        if L >= 1:
            for k in range((0, 6, 12, 18)[L]):
                tier = k % 2
                x = rng.uniform(112.6, 113.2) if tier == 0 else rng.uniform(114.9, 115.4)
                pine(m, s * x, 1.7 if tier == 0 else 5.8, rng.uniform(-108, 108), rng.uniform(2.6, 4.4), L)
        if L >= 3:
            for k in range(18):
                r = rng.uniform(.4, 1.1)
                m.ell((s * rng.uniform(137.8, 138.6), 10 + r * .3, rng.uniform(-90, 90)), r, r * .6, r,
                      6, 3, 'rock_light' if k % 3 else 'grass_dark', yaw=rng.random() * 3)


# ---------------------------------------------------------------- lane 4: orbital pads
def pylon(w, m, x, z, L, glow):
    seg = (4, 4, 5, 8)[L]
    base = 'Logistics_OrbitalPads'
    m.post(x, z, 13.5, 14.7, .95, seg, 'stone_dark')
    m.post(x, z, 14.7, 21.6, .55, seg, 'metal_dark', r1=.3)
    if L >= 2:
        for y in (15.0, 21.4):
            m.post(x, z, y, y + .35, .75 if y < 18 else .5, seg, 'gold')
    if L >= 2:
        n = 12 if L == 2 else 13
        pts, rad = [], []
        for i in range(n + 1):
            t = i / n
            a = t * math.pi * 5
            r = .85 - .25 * t
            pts.append((x + r * math.cos(a), 15.2 + 6.2 * t, z + r * math.sin(a)))
            rad.append(.08 + .17 * math.sin(math.pi * min(1, t * .9 + .1)))
        m.tube(pts, rad, 3 if L == 2 else 4, 'gold')
        hx, hy, hz = pts[-1]
        m.ell((hx, hy + .25, hz), .5, .38, .42, 5 if L == 2 else 7, 3 if L == 2 else 4, 'gold_light')
        for d in (-.22, .22):
            m.cyl((hx + d, hy + .5, hz), (hx + d * 2.2, hy + 1.2, hz), .11, 0, 4, 'gold')
    w.g(base, glow).ell((x, 22.7, z), .65, .8, .65, (4, 4, 6, 6)[L], (2, 2, 3, 4)[L], 'cyan' if glow == 'Cyan' else 'purple')


def orbital(w, L):
    base = 'Logistics_OrbitalPads'
    for side, s in SIDES:
        rng = random.Random(50 + s)
        m = w.m(base + '_' + side)
        rock_tier(m, s, rng, 139.3, 144.5, 13.6, L, .9)
        m.box(s * 144.5, s * 159, -6, 13.6, -115, 115, 'metal_dark')
        m.box(s * 159, s * 160, -6, 15.2, -115, 115, 'rock_dark')
        m.box(s * 158.8, s * 160, 15.2, 15.6, -115, 115, 'gold')
        if L >= 2:
            zs = frange(-114, 114, 19 if L == 2 else 9.5)
            for a, b in zip(zs, zs[1:]):
                m.box(s * 145.2, s * 158.7, 13.5, 13.66, a + .15, b - .15, 'stone_dark')
        seg = (6, 10, 16, 24)[L]
        for pz in PLOT_Z:
            x = s * 149.6
            m.disc(x, pz, 9.2, 13.4, 14.0, seg, 'stone_dark')
            if L:
                m.annulus(x, pz, 9.2, 9.75, 13.4, 14.25, seg, 'gold')
            w.g(base, 'Cyan').annulus(x, pz, 7.4, 8.1, 13.9, 14.07, seg, 'cyan')
            w.g(base, 'Purple').annulus(x, pz, 4.8, 5.5, 13.9, 14.07, seg, 'purple')
            if L:
                w.g(base, 'Cyan').disc(x, pz, 1.6, 13.9, 14.09, max(8, seg // 3), 'cyan')
            if L >= 2:
                for k in range(8):
                    a = k * math.pi / 4
                    m.obox((x + 3.2 * math.cos(a), 14.02, pz + 3.2 * math.sin(a)), (2.7, .09, .35), 'gold', yaw=-a)
            if L >= 2:
                for k in range(12 if L == 2 else 16):
                    a = 2 * math.pi * k / (12 if L == 2 else 16)
                    m.obox((x + 6.45 * math.cos(a), 14.02, pz + 6.45 * math.sin(a)), (1.0, .08, .22),
                           'gold_light' if k % 3 else 'gold', yaw=-a)
            for k in (range(4) if L else (0, 1)):
                a = math.pi / 4 + k * math.pi / 2
                pylon(w, m, x + 10.1 * math.cos(a), pz + 10.1 * math.sin(a), L, 'Cyan' if k % 2 else 'Purple')
        for a, b in ((-115, -76), (-52, -12), (12, 52), (76, 115)):
            w.g(base, 'Purple').box(s * 156.4, s * 156.9, 13.55, 13.72, a, b, 'purple')


# ---------------------------------------------------------------- paifang gates
def arch(w, L, name, zc, plaque):
    m = w.m(name)
    seg = (6, 7, 9, 14)[L]
    front = 1 if zc < 0 else -1
    for x, h, r in ((-15.4, 13.6, .85), (-6.8, 17.8, 1.0), (6.8, 17.8, 1.0), (15.4, 13.6, .85)):
        m.post(x, zc, 1.3, h, r, seg, 'lacquer')
        m.post(x, zc, 0, 1.3, r + .6, seg, 'stone', r1=r + .35)
        if L >= 1:
            for y in (1.3, h - 1.2):
                m.post(x, zc, y, y + .45, r + .18, seg, 'gold')
        if L >= 2:
            for dz in (-1.6, 1.6):
                m.box(x - .45, x + .45, 0, .8, zc + dz - .65, zc + dz + .65, 'stone_dark')
                m.cyl((x - .4, 1.65, zc + dz), (x + .4, 1.65, zc + dz), 1.0, 1.0, seg, 'stone')
                m.cyl((x - .5, 1.65, zc + dz), (x + .5, 1.65, zc + dz), .42, .42, seg, 'gold')
    m.box(-7.6, 7.6, 12.6, 13.8, zc - .65, zc + .65, 'lacquer_dark')
    m.box(-7.8, 7.8, 16.3, 17.5, zc - .7, zc + .7, 'lacquer')
    m.box(-4.7, 4.7, 13.82, 16.28, zc - .5, zc + .5, 'gold', tex={'+z': plaque, '-z': plaque})
    for s in (-1, 1):
        m.box(s * 4.9, s * 6.2, 13.8, 16.3, zc - .3, zc + .3, 'lacquer')
        for y in (9.8, 12.2):
            m.box(s * 6.8, s * 16.5, y, y + 1.0, zc - .5, zc + .5, 'lacquer_dark' if y < 11 else 'lacquer')
        m.box(s * 8.4, s * 14.0, 10.85, 12.15, zc - .25, zc + .25, 'gold')
        if L >= 1:
            for y in (10.3, 12.7):
                m.box(s * 7.9, s * 14.4, y - .12, y + .12, zc - .58, zc + .58, 'gold')
        if L >= 2:
            for x in (9.2, 11.2, 13.2):
                m.box(s * (x - .45), s * (x + .45), 11.0, 12.0, zc - .34, zc + .34, 'lacquer')
    if L >= 1:
        for y in (13.2, 16.9):
            m.box(-6.6, 6.6, y - .13, y + .13, zc - .76, zc + .76, 'gold')
    # dougong bracket sets
    def dougong(x, y0, y1, d):
        if L < 2:
            return
        hh = (y1 - y0) / 3
        for i, (wx, wz) in enumerate(((.45, d * .55), (.85, d * .8), (1.25, d))):
            m.box(x - wx / 2, x + wx / 2, y0 + i * hh, y0 + (i + .72) * hh, zc - wz, zc + wz, 'gold' if i == 1 else 'bamboo')
            m.box(x - wx * .3, x + wx * .3, y0 + (i + .72) * hh, y0 + (i + 1) * hh, zc - wz * .8, zc + wz * .8, 'lacquer_dark')
    for k in range(7 if L == 3 else 5):
        x = -7.0 + 14.0 * k / ((7 if L == 3 else 5) - 1)
        dougong(x, 17.5, 18.9, 1.9)
    for s in (-1, 1):
        for k in range(3):
            dougong(s * (8.2 + 6.8 * k / 2), 13.2, 14.4, 1.5)
    m.box(-7.8, 7.8, 18.8, 19.1, zc - 2.0, zc + 2.0, 'wood_dark')
    for s in (-1, 1):
        m.box(s * 7.4, s * 15.9, 14.3, 14.55, zc - 1.6, zc + 1.6, 'wood_dark')
    # roofs
    n, lv = ((3, 3), (4, 4), (5, 5), (9, 8))[L]
    for x, y, hw, hd, rh, ht, lift in ((0, 19.3, 9.8, 3.6, 5.6, 3.5, 1.5), (-11.7, 14.75, 5.6, 3.0, 2.8, 2.5, 1.1),
                                       (11.7, 14.75, 5.6, 3.0, 2.8, 2.5, 1.1)):
        surf = pagoda_roof(m, x, y, zc, hw, hd, rh, ht, lift, .35, n, lv, 'roof_gold')
        top = y + ht
        m.box(x - rh - .2, x + rh + .2, top - .15, top + .55, zc - .3, zc + .3, 'lacquer')
        if L >= 1:
            for s in (-1, 1):
                ex = x + s * (rh + .2)
                m.tube([(ex - s * .2, top + .3, zc), (ex + s * .35, top + 1.0, zc), (ex, top + 1.7, zc)],
                       [.36, .26, .08], (0, 4, 4, 7)[L], 'gold')
        if L >= 2:
            m.ell((x, top + 1.0, zc), .45, .55, .45, seg, 4, 'gold_light')
            for e in range(4):
                pts = [surf(e, 0, i / 4) + np.array([0, .1, 0]) for i in range(5)]
                m.tube(pts, .2 if L == 3 else .18, 3 if L == 2 else 5, 'roof_gold_dark')
        if L >= 3:
            for e, cnt in ((0, 6), (2, 6), (1, 4), (3, 4)):
                for k in range(1, cnt):
                    pts = [surf(e, k / cnt, i / 3) + np.array([0, .07, 0]) for i in range(4)]
                    m.tube(pts, .12, 3, 'roof_gold_dark')
                    m.ell(pts[0], .18, .18, .18, 4, 2, 'gold_light')
    lan = w.g(name, 'Red')
    for x, y in ((-4.6, 11.0), (4.6, 11.0), (-11.2, 8.2), (11.2, 8.2)):
        lantern(m, lan, (x, y, zc), 1.0, L, 'lantern_red')
        m.box(x - .05, x + .05, y + 1.0, y + (1.65 if abs(x) < 7 else 1.65), zc - .05, zc + .05, 'metal_dark')


# ---------------------------------------------------------------- lanterns
def lantern(solid, glow, p, r, L, colour):
    x, y, z = p
    seg, rings = ((4, 2), (5, 2), (6, 3), (6, 4))[L]
    glow.ell(p, r, r * (1.0 if L == 0 else .86), r, seg, rings, colour)
    if L == 0:
        return
    cs = (0, 3, 4, 6)[L]
    solid.post(x, z, y + r * .72, y + r * 1.04, r * .5, cs, 'gold')
    if L >= 2:
        solid.post(x, z, y - r * 1.04, y - r * .72, r * .5, cs, 'gold')
    if L == 2:
        solid.cyl((x, y - r * 1.0, z), (x, y - r * 2.1, z), .11 * r, .26 * r, 4, 'gold')
    if L == 3:
        solid.post(x, z, y - r * 1.3, y - r * 1.0, r * .14, 4, 'lacquer')
        for k in range(2):
            pts = []
            for i in range(3):
                t = i / 2
                a = 2 * math.pi * (k / 2 + t * .7)
                pts.append((x + r * .11 * math.cos(a), y - r * (1.28 + 1.05 * t), z + r * .11 * math.sin(a)))
            solid.tube(pts, [.09 * r, .09 * r, .03 * r], 3, 'gold' if k else 'lacquer')


def garlands(w, L):
    spans = []
    for z in POST_Z:
        spans.append(((-16.0, z), (16.0, z)))
    for a, b in ((-92, -36), (-28, 28), (36, 92)):
        spans += [((-16.0, a), (16.0, b)), ((16.0, a), (-16.0, b))]
    for zs in (-1, 1):
        spans += [((-15.4, zs * 102.9), (16.0, zs * 92)), ((15.4, zs * 102.9), (-16.0, zs * 92))]
    half = lambda z: 'N' if z < 0 else 'S'
    base = 'Street_LanternGarlands'
    for (x0, z0), (x1, z1) in spans:
        length = math.hypot(x1 - x0, z1 - z0)
        y0 = 16.6 if abs(z0) > 100 else 18.0
        sag = .9
        def at(t):
            return (x0 + (x1 - x0) * t, y0 + (18.0 - y0) * t - sag * 4 * t * (1 - t), z0 + (z1 - z0) * t)
        ns = (2, 6, 8, 12)[L]
        cut = ns // 2
        for a, b in ((0, cut), (cut, ns)):
            pts = [at(i / ns) for i in range(a, b + 1)]
            mid = at((a + b) / 2 / ns)
            w.m(base + '_' + half(mid[2] + .001 * (a - .5))).tube(pts, .07, (3, 3, 3, 4)[L], 'metal_dark' if L < 2 else 'lacquer_dark')
        count = max(2, int(length / (14.0, 9.6, 8.6, 9.4)[L]))
        for i in range(count):
            t = (i + .5) / count
            px, py, pz = at(t)
            red = i % 2 == 0
            p = (px, py - .86, pz)
            solid = w.m(base + '_' + half(pz))
            lantern(solid, w.g(base + '_' + half(pz), 'Red' if red else 'Orange'), p, .62, L, 'lantern_red' if red else 'lantern')
            if L >= 2:
                solid.box(px - .035, px + .035, py - .35, py + .02, pz - .035, pz + .035, 'gold')
    for z in POST_Z:
        for s in (-1, 1):
            m = w.m(base + '_' + half(z))
            x = s * 16.2
            seg = (4, 5, 6, 10)[L]
            if L:
                m.post(x, z, .4, 1.5, .62, seg, 'stone_dark', r1=.45)
            m.post(x, z, 1.5, 18.5, .3, seg, 'lacquer', r1=.22)
            m.cyl((x, 18.5, z), (x, 19.4, z), .42, 0, seg, 'gold')
            if L >= 1:
                for y in (4.0, 17.6):
                    m.post(x, z, y, y + .35, .44, seg, 'gold')
            if L >= 3:
                m.tube([(x, 11.8, z), (x - s * .9, 12.3, z), (x - s * 1.7, 12.0, z)], .11, 3 if L == 2 else 5, 'gold')
                m.box(x - s * 1.7 - .04, x - s * 1.7 + .04, 11.0, 12.0, z - .04, z + .04, 'metal_dark')
                lantern(m, w.g(base + '_' + half(z), 'Orange'), (x - s * 1.7, 10.4, z), .6, L, 'lantern')


# ---------------------------------------------------------------- sidewalk props
def bollard(m, x, z, L):
    seg = (4, 4, 6, 8)[L]
    m.post(x, z, .4, 1.55, .36, seg, 'stone', r1=.3)
    if L >= 1:
        m.ell((x, 1.8, z), .36, .32, .36, seg, (0, 2, 3, 4)[L], 'stone')
    if L >= 3:
        m.post(x, z, 1.34, 1.5, .39, seg, 'gold')


def planter(m, rng, x, z, L, cherry):
    m.box(x - .9, x + .9, .4, 1.7, z - .9, z + .9, 'lacquer')
    if L:
        m.box(x - 1.02, x + 1.02, 1.55, 1.85, z - 1.02, z + 1.02, 'gold')
    m.box(x - .72, x + .72, 1.7, 1.92, z - .72, z + .72, 'soil')
    if cherry:
        m.tube([(x, 1.8, z), (x + .3, 3.0, z + .1), (x - .15, 4.0, z)], [.24, .16, .09], (3, 3, 4, 6)[L], 'wood_dark')
        for _ in range((1, 2, 5, 9)[L]):
            p = (x + rng.uniform(-.9, .9), 4.1 + rng.uniform(-.6, .9), z + rng.uniform(-.9, .9))
            r = rng.uniform(.45, .8) if L else 1.2
            m.ell(p, r, r * .75, r, (4, 4, 5, 6)[L], (2, 2, 3, 4)[L], rng.choice(['sakura', 'sakura', 'sakura_dark']))
    else:
        for k in range((1, 3, 4, 6)[L]):
            px, pz = x + rng.uniform(-.55, .55), z + rng.uniform(-.55, .55)
            h = rng.uniform(3.2, 5.0)
            m.post(px, pz, 1.8, h, .11, (3, 3, 4, 5)[L], 'bamboo')
            for _ in range((1, 1, 2, 3)[L]):
                a = rng.random() * 6.28
                m.ell((px + .4 * math.cos(a), h - rng.random() * .9, pz + .4 * math.sin(a)), .6, .07, .2, 4, 2,
                      'foliage', yaw=-a, roll=-.3)


def signpost(w, m, x, z, L, tex):
    seg = (4, 5, 8, 12)[L]
    m.post(x, z, .4, 6.6, .18, seg, 'wood_dark')
    m.box(x - 1.7, x + 1.7, 5.1, 6.0, z - .24, z + .24, 'lacquer', tex={'+z': tex, '-z': tex})
    if L >= 1:
        m.box(x - .24, x + .24, 4.0, 4.9, z - 1.5, z + 1.5, 'wood', tex={'+x': 'sign_hotpot', '-x': 'sign_hotpot'})
    if L >= 2:
        m.box(x - 1.85, x + 1.85, 6.0, 6.16, z - .34, z + .34, 'gold')
    w.g('Street_SidewalkProps', 'Orange').ell((x, 7.0, z), .42, .45, .42, (4, 4, 6, 8)[L], (2, 2, 3, 4)[L], 'lantern')


def sidewalk_props(w, L):
    rng = random.Random(7)
    m = w.m('Street_SidewalkProps')
    for s in (-1, 1):
        x = s * 12.95
        zs = [-108, -104.0, -95, -91.5, 91.5, 95, 104.0, 108]
        zs = [z for z in zs if abs(abs(z) - 104) > 2] + [-37, -34.5, -29.5, -27, 27, 29.5, 34.5, 37]
        for z in (zs if L else zs[::3]):
            bollard(m, x, z, L)
        for i, z in enumerate((-87, -42, -22, 22, 42, 87)):
            planter(m, rng, s * 14.9, z, L, i % 2 == 0)
        for z in (-24.6, 24.6):
            signpost(w, m, s * 14.9, z, L, 'sign_market')


def fu_lion(m, x, z, face, L, cub):
    """face = +1 looks toward +z, -1 toward -z."""
    seg, rg = ((4, 2), (5, 3), (7, 4), (10, 6))[L]
    def P(dx, y, dz):
        return (x + dx, y + .4, z + dz * face)
    def E(dx, y, dz, rx, ry, rz, col, s=1.0, **kw):
        m.ell(P(dx, y, dz), rx, ry, rz, max(4, int(seg * s)), max(2, int(rg * s)), col, **kw)
    m.box(x - 1.45, x + 1.45, .4, 1.0, z - 1.9, z + 1.9, 'stone_dark')
    m.box(x - 1.2, x + 1.2, 1.0, 2.0, z - 1.6, z + 1.6, 'stone')
    if L >= 2:
        m.box(x - 1.38, x + 1.38, 1.85, 2.1, z - 1.78, z + 1.78, 'gold')
        m.box(x - .8, x + .8, 1.2, 1.7, z - 1.68, z + 1.68, 'lacquer')
    if L == 0:
        m.box(x - .8, x + .8, 2.4, 4.0, z - 1.0, z + 1.0, 'stone')
        m.box(x - .75, x + .75, 4.0, 5.4, *sorted((z + .1 * face, z + 1.6 * face)), 'stone')
        return
    E(0, 3.05, -.2, .98, 1.0, 1.35, 'stone', pitch=-.35 * face)
    E(0, 3.55, .5, .82, .95, .72, 'stone')
    E(0, 4.75, .8, .82, .78, .72, 'stone')
    E(0, 4.5, 1.4, .55, .34, .42, 'cobble_light', .7)
    E(0, 4.72, 1.75, .2, .15, .15, 'stone_dark', .5)
    for d in (-1, 1):
        m.cyl(P(d * .55, 2.1, 1.05), P(d * .5, 3.55, .75), .27, .36, max(5, seg - 4), 'stone')
        E(d * .56, 2.3, 1.3, .36, .24, .45, 'stone', .6)
        E(d * .72, 2.75, -.75, .52, .72, .72, 'stone', .7)
        E(d * .75, 2.25, .0, .3, .2, .5, 'stone', .6)
        E(d * .65, 5.35, .65, .24, .32, .18, 'stone', .6)
        E(d * .32, 4.98, 1.42, .15, .15, .12, 'black', .5)
    curls = (0, 6, 10, 18)[L]
    for k in range(curls):
        a = 2 * math.pi * k / curls
        E(.92 * math.cos(a), 4.7 + .86 * math.sin(a), .55, .29, .29, .3, 'cobble_light' if k % 2 else 'stone', .55)
    if L >= 2:
        for k in range(7 if L == 2 else 12):
            a = math.pi * (.0 + k / (6 if L == 2 else 11))
            E(.78 * math.cos(a), 4.55 + .72 * math.sin(a), .12, .28, .28, .26, 'stone', .55)
        m.tube([P(0, 3.0, -1.35), P(0, 3.9, -1.75), P(.15, 4.6, -1.45), P(0, 4.5, -1.05)], [.3, .26, .2, .1], seg // 2 + 2, 'stone')
        E(0, 4.0, 1.2, .24, .24, .2, 'gold', .6)
        m.annulus(x, z + .55 * face, .5, .85, 4.0, 4.2, seg, 'gold')
    if cub:
        E(.62, 2.45, 1.5, .34, .34, .46, 'cobble_light', .7)
        E(.62, 2.72, 1.85, .25, .25, .25, 'cobble_light', .6)
    else:
        E(-.6, 2.55, 1.45, .48, .48, .48, 'gold')


def fu_lions(w, L):
    m = w.m('Street_FuLions')
    for zc, face in ((-99.3, 1), (99.3, -1)):
        for s in (-1, 1):
            fu_lion(m, s * 14.3, zc, face, L, s > 0)


# ---------------------------------------------------------------- corner kiosks
def kiosk(w, L, x, z, face, sign, roofcol):
    """Booth open toward the avenue; face = +1 opens to +x, -1 to -x."""
    rng = random.Random(int(z))
    m = w.m('Street_CornerKiosks')
    seg = (4, 6, 8, 12)[L]
    m.box(x - 3.2, x + 3.2, 0, .5, z - 3.8, z + 3.8, 'stone')
    m.box(x + face * 1.4, x + face * 2.7, .5, 3.0, z - 3.3, z + 3.3, 'wood')
    m.box(x + face * 1.2, x + face * 3.0, 3.0, 3.3, z - 3.5, z + 3.5, 'gold')
    m.box(x - face * 2.9, x - face * 2.4, .5, 6.6, z - 3.4, z + 3.4, 'wood_dark')
    for dx in (-2.7, 2.6):
        for dz in (-3.5, 3.5):
            m.post(x + face * dx, z + dz, .5, 6.8, .25, seg, 'lacquer')
    m.box(x + face * 2.65, x + face * 3.0, 5.2, 7.0, z - 1.1, z + 1.1, 'gold', tex={'+x': sign, '-x': sign})
    n, lv = ((3, 3), (4, 4), (6, 5), (8, 7))[L]
    pagoda_roof(m, x, 7.0, z, 4.4, 5.0, 1.2, 2.6, 1.0, .25, n, lv, roofcol)
    m.ell((x, 9.9, z), .45, .5, .45, seg, (2, 3, 4, 6)[L], 'gold')
    g = w.g('Street_CornerKiosks', 'Red')
    for dz in (-2.6, 2.6):
        lantern(m, g, (x + face * 3.5, 5.6, z + dz), .7, L, 'lantern_red')
    if L >= 2:
        for k in range(5 if L == 2 else 7):
            dz = -2.8 + 5.6 * k / ((5 if L == 2 else 7) - 1)
            if sign == 'kiosk_tea':
                m.post(x + face * 2.1, z + dz, 3.3, 3.9, .24, seg, 'white', r1=.3)
                if L == 3:
                    m.post(x + face * 2.1, z + dz, 3.9, 3.96, .2, seg, 'wood_light')
                    m.tube([(x + face * 2.1, 3.9, z + dz), (x + face * 2.25, 4.5, z + dz)], .04, 4, 'lacquer')
            else:
                m.post(x + face * 2.1, z + dz, 3.3, 5.0, .05, 4, 'wood_light')
                for i in range(3 if L == 2 else 4):
                    m.ell((x + face * 2.1, 4.0 + .34 * i, z + dz), .2, .19, .2, 6, 4, 'lacquer')
        for y in (2.9, 4.4):
            m.box(x - face * 2.4, x - face * 1.7, y, y + .16, z - 3.1, z + 3.1, 'wood_light')
            for k in range(6 if L == 2 else 10):
                zz = z - 2.7 + 5.4 * k / ((6 if L == 2 else 10) - 1)
                m.post(x - face * 2.05, zz, y + .16, y + rng.uniform(.6, 1.1), .22, seg,
                       rng.choice(['lacquer', 'gold', 'bamboo', 'cream']))


def kiosks(w, L):
    kiosk(w, L, -24.0, -96.0, 1, 'kiosk_tea', 'roof_gold')
    kiosk(w, L, 24.0, 96.0, -1, 'kiosk_tang', 'lacquer')


def build(L):
    w = World()
    street(w, L)
    plaza(w, L)
    corner_plazas(w, L)
    plots(w, L)
    alleys(w, L)
    roads(w, L)
    canal(w, L)
    airfields(w, L)
    orbital(w, L)
    arch(w, L, 'Arch_PaifangNorth', -104.0, 'plaque_north')
    arch(w, L, 'Arch_PaifangSouth', 104.0, 'plaque_south')
    garlands(w, L)
    sidewalk_props(w, L)
    fu_lions(w, L)
    kiosks(w, L)
    return [w.meshes[k] for k in sorted(w.meshes) if w.meshes[k].V]
