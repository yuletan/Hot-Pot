"""Watertight primitive kit. Units = Roblox studs, Z up, front = -Y.
Every primitive is ONE closed, outward-facing triangle shell."""
import math
import numpy as np

PI, TAU = math.pi, math.tau


class Part:
    __slots__ = ("v", "t", "c")

    def __init__(self, v, t, c):
        self.v = np.asarray(v, float).reshape(-1, 3)
        self.t = np.asarray(t, int).reshape(-1, 3)
        self.c = c

    def copy(self):
        return Part(self.v.copy(), self.t.copy(), self.c)

    def move(self, x=0.0, y=0.0, z=0.0):
        self.v = self.v + np.array([x, y, z], float)
        return self

    def xform(self, m, about=(0, 0, 0)):
        a = np.array(about, float)
        m = np.asarray(m, float)
        self.v = (self.v - a) @ m.T + a
        if np.linalg.det(m) < 0:
            self.t = self.t[:, ::-1].copy()
        return self

    def scale(self, sx, sy, sz, about=(0, 0, 0)):
        return self.xform(np.diag([sx, sy, sz]), about)

    def rx(self, deg, about=(0, 0, 0)):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return self.xform([[1, 0, 0], [0, c, -s], [0, s, c]], about)

    def ry(self, deg, about=(0, 0, 0)):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return self.xform([[c, 0, s], [0, 1, 0], [-s, 0, c]], about)

    def rz(self, deg, about=(0, 0, 0)):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        return self.xform([[c, -s, 0], [s, c, 0], [0, 0, 1]], about)

    def volume(self):
        p = self.v[self.t]
        return float(np.einsum("ij,ij->i", p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() / 6.0)


def _earclip(pts):
    """Triangulate a simple (possibly concave) planar 3D polygon, keeping winding."""
    p = np.asarray(pts, float)
    n = len(p)
    q = np.roll(p, -1, axis=0)
    nrm = np.array([((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])).sum(),
                    ((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])).sum(),
                    ((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])).sum()])
    nrm /= np.linalg.norm(nrm) + 1e-12
    ref = np.array([1.0, 0, 0]) if abs(nrm[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, nrm)
    u /= np.linalg.norm(u)
    w = np.cross(nrm, u)
    P = [(float(x), float(y)) for x, y in zip(p @ u, p @ w)]

    def cr(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    idx = list(range(n))
    out = []
    while len(idx) > 3:
        best, bq = None, -1.0
        m = len(idx)
        for k in range(m):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = P[i], P[j], P[l]
            area = cr(a, b, c)
            if area <= 1e-10:
                continue
            per = sum((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2 for x, y in ((a, b), (b, c), (c, a)))
            qual = area / per
            if qual <= bq:
                continue
            inside = False
            for o in idx:
                if o in (i, j, l):
                    continue
                z = P[o]
                if cr(a, b, z) >= -1e-10 and cr(b, c, z) >= -1e-10 and cr(c, a, z) >= -1e-10:
                    inside = True
                    break
            if not inside:
                best, bq = k, qual
        if best is None:
            best = 0
        m = len(idx)
        out.append((idx[best - 1], idx[best], idx[(best + 1) % m]))
        idx.pop(best)
    out.append(tuple(idx))
    return out


def loft(rings, c, closed=False):
    """Skin a list of rings (equal length, or length-1 poles) into one closed shell."""
    V, ids = [], []
    for r in rings:
        ids.append(list(range(len(V), len(V) + len(r))))
        V.extend(r)
    V = np.asarray(V, float)
    T = []
    pairs = [(ids[i], ids[i + 1]) for i in range(len(ids) - 1)]
    if closed:
        pairs.append((ids[-1], ids[0]))
    for A, B in pairs:
        n = max(len(A), len(B))
        for j in range(n):
            k = (j + 1) % n
            if len(A) == 1:
                T.append((A[0], B[k], B[j]))
            elif len(B) == 1:
                T.append((A[j], A[k], B[0]))
            else:
                a0, a1, b1, b0 = A[j], A[k], B[k], B[j]
                if np.sum((V[a0] - V[b1]) ** 2) <= np.sum((V[a1] - V[b0]) ** 2):
                    T += [(a0, a1, b1), (a0, b1, b0)]
                else:
                    T += [(a0, a1, b0), (a1, b1, b0)]
    if not closed:
        if len(ids[0]) > 2:
            ring = ids[0][::-1]
            T += [tuple(ring[i] for i in f) for f in _earclip(V[ring])]
        if len(ids[-1]) > 2:
            ring = ids[-1]
            T += [tuple(ring[i] for i in f) for f in _earclip(V[ring])]
    part = Part(V, T, c)
    if part.volume() < 0:
        part.t = part.t[:, ::-1].copy()
    return part


def lathe(profile, seg, c, center=(0, 0, 0), sx=1.0, sy=1.0, closed=False, phase=0.0, rf=None):
    assert seg >= 3, "lathe needs >= 3 segments"
    cx, cy, cz = center
    rings = []
    for r, z in profile:
        if r <= 1e-9:
            rings.append([(cx, cy, cz + z)])
            continue
        ring = []
        for j in range(seg):
            a = phase + TAU * j / seg
            k = rf(a) if rf else 1.0
            ring.append((cx + sx * r * k * math.cos(a), cy + sy * r * k * math.sin(a), cz + z))
        rings.append(ring)
    return loft(rings, c, closed)


def disc(r, z0, z1, seg, c, center=(0, 0, 0), sx=1.0, sy=1.0, bevel=0.0, rf=None):
    if bevel > 0:
        prof = [(0, z0), (r - bevel, z0), (r, z0 + bevel), (r, z1 - bevel), (r - bevel, z1), (0, z1)]
    else:
        prof = [(0, z0), (r, z0), (r, z1), (0, z1)]
    return lathe(prof, seg, c, center, sx, sy, rf=rf)


def ring(r_in, r_out, z0, z1, seg, c, center=(0, 0, 0), bevel=0.0, sx=1.0, sy=1.0):
    if bevel > 0:
        b = bevel
        prof = [(r_in, z0 + b), (r_in + b, z0), (r_out - b, z0), (r_out, z0 + b),
                (r_out, z1 - b), (r_out - b, z1), (r_in + b, z1), (r_in, z1 - b)]
    else:
        prof = [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)]
    return lathe(prof, seg, c, center, sx, sy, closed=True)


def rrect(hw, hd, r, k):
    """CCW rounded-rectangle outline, k segments per corner (k=0 -> sharp)."""
    if k <= 0 or r <= 0:
        return [(hw, -hd), (hw, hd), (-hw, hd), (-hw, -hd)]
    r = min(r, hw * 0.88, hd * 0.88)
    out = []
    for cx, cy, a0 in ((hw - r, -hd + r, -PI / 2), (hw - r, hd - r, 0.0),
                       (-hw + r, hd - r, PI / 2), (-hw + r, -hd + r, PI)):
        for i in range(k + 1):
            a = a0 + (PI / 2) * i / k
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def shell_rr(hw, hd, rc, k, profile, c, center=(0, 0, 0), closed=False):
    """Loft a rounded rectangle through (inset, z) profile points."""
    cx, cy, cz = center
    rings = []
    for inset, z in profile:
        pts = rrect(hw - inset, hd - inset, max(rc - inset, 0.03) if k else 0, k)
        rings.append([(cx + x, cy + y, cz + z) for x, y in pts])
    return loft(rings, c, closed)


def slab(hw, hd, z0, z1, rc, k, c, center=(0, 0, 0), bevel=0.0, bs=1):
    b = min(bevel, (z1 - z0) * 0.45, hw * 0.45, hd * 0.45)
    if b <= 0 or bs <= 0:
        prof = [(0, z0), (0, z1)]
    else:
        prof = []
        for i in range(bs + 1):
            a = (PI / 2) * i / bs
            prof.append((b * (1 - math.sin(a)), z0 + b * (1 - math.cos(a))))
        for i in range(bs + 1):
            a = (PI / 2) * i / bs
            prof.append((b * (1 - math.cos(a)), z1 - b + b * math.sin(a)))
    return shell_rr(hw, hd, rc, k, prof, c, center)


def frame_rr(hw, hd, rc, k, width, z0, z1, c, center=(0, 0, 0), bevel=0.0):
    """Rounded-rectangle picture frame (closed loop solid)."""
    b = bevel
    if b > 0:
        prof = [(0, z0), (0, z1 - b), (b, z1), (width - b, z1), (width, z1 - b), (width, z0)]
    else:
        prof = [(0, z0), (0, z1), (width, z1), (width, z0)]
    return shell_rr(hw, hd, rc, k, prof, c, center, closed=True)


def box(cx, cy, cz, sx, sy, sz, c):
    x, y, z = sx / 2, sy / 2, sz / 2
    lo = [(cx - x, cy - y, cz - z), (cx + x, cy - y, cz - z), (cx + x, cy + y, cz - z), (cx - x, cy + y, cz - z)]
    hi = [(p[0], p[1], cz + z) for p in lo]
    return loft([lo, hi], c)


def rbox(cx, cy, cz, sx, sy, sz, r, L, c):
    """Rounded box; collapses to a 12-tri box at VL."""
    if L.i == 0 or r <= 0:
        return box(cx, cy, cz, sx, sy, sz, c)
    r = min(r, sx * 0.45, sy * 0.45, sz * 0.45)
    return slab(sx / 2, sy / 2, cz - sz / 2, cz + sz / 2, r, max(1, L.k // 2), c, (cx, cy, 0), r, L.bs)


def prism(poly, z0, z1, c):
    return loft([[(x, y, z0) for x, y in poly], [(x, y, z1) for x, y in poly]], c)


def ellipsoid(center, rx, ry, rz, seg, rings, c):
    cx, cy, cz = center
    prof = [(0, -1)]
    for i in range(1, rings):
        a = -PI / 2 + PI * i / rings
        prof.append((math.cos(a), math.sin(a)))
    prof.append((0, 1))
    p = lathe(prof, seg, c)
    return p.scale(rx, ry, rz).move(cx, cy, cz)


def superellipsoid(center, rx, ry, rz, seg, rings, e, c):
    cx, cy, cz = center

    def sp(v):
        return math.copysign(abs(v) ** e, v)

    out = [[(cx, cy, cz - rz)]]
    for i in range(1, rings):
        a = -PI / 2 + PI * i / rings
        ca, sa = sp(math.cos(a)), sp(math.sin(a))
        out.append([(cx + rx * ca * sp(math.cos(TAU * j / seg)), cy + ry * ca * sp(math.sin(TAU * j / seg)),
                     cz + rz * sa) for j in range(seg)])
    out.append([(cx, cy, cz + rz)])
    return loft(out, c)


def spline(pts, n):
    """Catmull-Rom through control points, n samples+1."""
    P = np.asarray(pts, float)
    if len(P) == 2:
        return np.array([P[0] + (P[1] - P[0]) * i / n for i in range(n + 1)])
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    m = len(P) - 1
    for i in range(n + 1):
        u = m * i / n
        s = min(int(u), m - 1)
        t = u - s
        p0, p1, p2, p3 = ext[s], ext[s + 1], ext[s + 2], ext[s + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.array(out)


def frames(path, up=(0, 0, 1), closed=False):
    P = np.asarray(path, float)
    n = len(P)
    T = []
    for i in range(n):
        if closed:
            d = P[(i + 1) % n] - P[i - 1]
        else:
            d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        T.append(d / (np.linalg.norm(d) + 1e-12))
    up = np.array(up, float)
    if abs(np.dot(up, T[0])) > 0.95:
        up = np.array([1.0, 0, 0]) if abs(T[0][0]) < 0.9 else np.array([0, 1.0, 0])
    N, B = [], []
    nv = up - T[0] * np.dot(up, T[0])
    nv /= np.linalg.norm(nv)
    for i in range(n):
        nv = nv - T[i] * np.dot(nv, T[i])
        nv /= np.linalg.norm(nv) + 1e-12
        N.append(nv.copy())
        B.append(np.cross(T[i], nv))
    return T, N, B


def tube(path, radius, sides, c, closed=False, flat=1.0, up=(0, 0, 1), phase=0.0):
    """Sweep an ellipse along a path. radius may be a list; 0 at an end makes a point tip."""
    assert sides >= 3, "tube needs >= 3 sides"
    P = np.asarray(path, float)
    n = len(P)
    R = [radius] * n if np.isscalar(radius) else list(radius)
    if len(R) != n:
        R = list(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R))
    _, N, B = frames(P, up, closed)
    rings = []
    for i in range(n):
        if R[i] <= 1e-9:
            rings.append([tuple(P[i])])
        else:
            rings.append([tuple(P[i] + R[i] * (math.cos(phase + TAU * j / sides) * N[i] * flat
                                               + math.sin(phase + TAU * j / sides) * B[i])) for j in range(sides)])
    return loft(rings, c, closed)


def cyl(p0, p1, r0, r1, sides, c):
    return tube([p0, p1], [r0, r1], sides, c)


def torus(center, R, r, seg, sides, c, sx=1.0, sy=1.0):
    prof = [(R + r * math.cos(TAU * i / sides), r * math.sin(TAU * i / sides)) for i in range(sides)]
    return lathe(prof, seg, c, center, sx, sy, closed=True)


def aim(part, direction, origin=(0, 0, 0)):
    """Rotate a part built along +Z so that +Z points along direction, then move to origin."""
    d = np.array(direction, float)
    d /= np.linalg.norm(d)
    ref = np.array([0, 0, 1.0]) if abs(d[2]) < 0.99 else np.array([1.0, 0, 0])
    x = np.cross(ref, d)
    x /= np.linalg.norm(x)
    y = np.cross(d, x)
    part.xform(np.column_stack([x, y, d]))
    return part.move(*origin)


# ---------------------------------------------------------------- lettering (XZ plane, faces -Y)
GLYPH_2 = [(0, 0), (.7, 0), (.7, .22), (.3, .22), (.7, .55), (.7, .82), (.54, 1), (.16, 1), (0, .82), (0, .65),
           (.23, .65), (.23, .75), (.29, .79), (.42, .79), (.47, .74), (.47, .62), (0, .23)]
GLYPH_X = [(0, 0), (.27, 0), (.4, .29), (.53, 0), (.8, 0), (.56, .5), (.8, 1), (.53, 1), (.4, .71), (.27, 1),
           (0, 1), (.24, .5)]


def glyph_solid(poly, x0, z0, h, y_back, depth, c):
    p = prism([(x0 + px * h, z0 + pz * h) for px, pz in poly], 0.0, depth, c)
    p.xform([[1, 0, 0], [0, 0, -1], [0, 1, 0]])  # (x, z, extrude) -> (x, -extrude, z)
    return p.move(0, y_back, 0)


STROKES = {
    "D": [(0, 0, 0, 1), (0, 1, .36, 1), (.36, 1, .6, .74), (.6, .74, .6, .26), (.6, .26, .36, 0), (.36, 0, 0, 0)],
    "I": [(.3, 0, .3, 1), (.12, 1, .48, 1), (.12, 0, .48, 0)],
    "N": [(0, 0, 0, 1), (0, 1, .6, 0), (.6, 0, .6, 1)],
    "E": [(0, 0, 0, 1), (0, 1, .56, 1), (0, .5, .44, .5), (0, 0, .56, 0)],
    "H": [(0, 0, 0, 1), (.6, 0, .6, 1), (0, .5, .6, .5)],
    "R": [(0, 0, 0, 1), (0, 1, .48, 1), (.48, 1, .6, .84), (.6, .84, .6, .64), (.6, .64, .46, .5),
          (.46, .5, 0, .5), (.26, .5, .6, 0)],
    "!": [(.3, .36, .3, 1), (.3, 0, .3, .1)],
    "$": [(.56, .8, .16, .8), (.16, .8, .04, .66), (.04, .66, .14, .52), (.14, .52, .48, .46), (.48, .46, .58, .32),
          (.58, .32, .46, .18), (.46, .18, .04, .18), (.31, -.02, .31, 1.02)],
}


def text(s, cx, y_back, z0, h, c, depth=0.08, weight=0.15, gap=0.24):
    adv = 0.6 + gap
    total = (len(s) * adv - gap) * h
    x = cx - total / 2
    out, n = [], 0
    for ch in s:
        for ax, az, bx, bz in STROKES.get(ch, []):
            a = np.array([x + ax * h, z0 + az * h])
            b = np.array([x + bx * h, z0 + bz * h])
            d = b - a
            ln = float(np.linalg.norm(d))
            u = d / ln
            w = weight * h
            jit = 0.0017 * (n % 7)
            p = box(0, 0, 0, ln + w * 0.9, depth + jit, w - jit, c)
            p.ry(-math.degrees(math.atan2(u[1], u[0])))
            p.move(float((a[0] + b[0]) / 2), y_back - (depth + jit) / 2, float((a[1] + b[1]) / 2))
            out.append(p)
            n += 1
        x += adv * h
    return out
