"""Backend-agnostic geometry core. Units: Roblox studs, Y-up (X east, Z south).
Every primitive is a closed, consistently wound solid; winding is forced outward."""
import math
import numpy as np

STUD = 0.28
ATLAS = 1024

PALETTE = [
    ('lacquer_dark', '#8B1E14'), ('lacquer', '#B82A1C'), ('gold', '#F5B841'), ('gold_light', '#FFD873'),
    ('cream', '#FFF8EE'), ('cobble_dark', '#5A524D'), ('cobble', '#8A8178'), ('cobble_light', '#9C938A'),
    ('lantern', '#FF8C24'), ('lantern_red', '#F0452A'), ('bamboo', '#2E8B57'), ('foliage', '#4A7C44'),
    ('water', '#1A5F7A'), ('cyan', '#3FD8F5'), ('purple', '#7E3AF2'), ('asphalt', '#34353C'),
    ('asphalt_light', '#44464F'), ('stone', '#ADA59A'), ('stone_dark', '#6E6760'), ('rock', '#7A6A58'),
    ('rock_dark', '#5E5146'), ('rock_light', '#93826C'), ('grass', '#5E8C46'), ('grass_dark', '#47703A'),
    ('wood', '#7A4A2A'), ('wood_dark', '#55321C'), ('wood_light', '#9C6A3F'), ('terracotta', '#B0624A'),
    ('terracotta_light', '#C47A5C'), ('pad_stone', '#C9BBA1'), ('pad_stone2', '#B9AA90'), ('roof_gold', '#D99A26'),
    ('roof_gold_dark', '#A86F17'), ('sakura', '#F6B3C4'), ('sakura_dark', '#E27D99'), ('moss', '#566F40'),
    ('gravel', '#A39884'), ('white', '#EFEBE3'), ('black', '#211D1B'), ('orange', '#E8702A'),
    ('glass', '#8FD3E8'), ('metal', '#8C9096'), ('metal_dark', '#474B54'), ('soil', '#4B3A2A'),
    ('paver', '#94877A'), ('paver_light', '#A89B8C'),
]
HEX = dict(PALETTE)
INDEX = {n: i for i, (n, _) in enumerate(PALETTE)}

# image-space rectangles (x0, y0, x1, y1) of the textured decals in the atlas
REGIONS = {
    'plaque_north': (0, 256, 1024, 512), 'plaque_south': (0, 512, 1024, 768),
    'sign_market': (0, 768, 512, 896), 'sign_hotpot': (512, 768, 1024, 896),
    'kiosk_tea': (768, 896, 896, 1024), 'kiosk_tang': (896, 896, 1024, 1024),
}
for _i in range(6):
    REGIONS['num%d' % (_i + 1)] = (_i * 128, 896, (_i + 1) * 128, 1024)


def swatch_uv(name):
    i = INDEX[name]
    return ((i % 16 * 64 + 32) / ATLAS, (i // 16 * 64 + 32) / ATLAS)


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
    return ry @ rx @ rz


# box faces as BL, BR, TR, TL seen from outside; corner index = ix*4 + iy*2 + iz
_BOXF = {'-x': (0, 1, 3, 2), '+x': (5, 4, 6, 7), '-y': (0, 4, 5, 1),
         '+y': (3, 7, 6, 2), '-z': (4, 0, 2, 6), '+z': (1, 5, 7, 3)}


class Mesh:
    def __init__(self, name, material='atlas', glow=None):
        self.name, self.material, self.glow = name, material, glow
        self.V, self.F, self.UV, self.n = [], [], [], 0

    @property
    def tris(self):
        return sum(len(f) for f in self.F)

    def arrays(self):
        return np.vstack(self.V), np.vstack(self.F), np.vstack(self.UV)

    def add(self, verts, faces, color, uvs=None):
        V = np.asarray(verts, float)
        F = np.asarray(faces, int)
        if isinstance(color, str):
            uv = np.tile(np.array(swatch_uv(color)), (len(F), 3, 1))
        else:
            uv = np.array([np.tile(np.array(swatch_uv(c)), (3, 1)) for c in color])
        if uvs:
            for fi, tri_uv in uvs.items():
                uv[fi] = tri_uv
        c = V - V.mean(0)
        vol = np.einsum('ij,ij->i', c[F[:, 0]], np.cross(c[F[:, 1]], c[F[:, 2]])).sum()
        if vol < 0:
            F, uv = F[:, ::-1].copy(), uv[:, ::-1].copy()
        self.V.append(V)
        self.F.append(F + self.n)
        self.UV.append(uv)
        self.n += len(V)

    # ---------- primitives ----------
    def obox(self, center, size, color, yaw=0.0, pitch=0.0, roll=0.0, tex=None):
        sx, sy, sz = (s / 2 for s in size)
        local = np.array([[x, y, z] for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)])
        V = local @ rot(yaw, pitch, roll).T + np.asarray(center, float)
        F, uvs = [], {}
        for key, (a, b, c, d) in _BOXF.items():
            k = len(F)
            F += [(a, b, c), (a, c, d)]
            if tex and key in tex:
                x0, y0, x1, y1 = REGIONS[tex[key]]
                u0, v0, u1, v1 = (x0 + 2) / ATLAS, (y0 + 2) / ATLAS, (x1 - 2) / ATLAS, (y1 - 2) / ATLAS
                uvs[k] = [(u0, v1), (u1, v1), (u1, v0)]
                uvs[k + 1] = [(u0, v1), (u1, v0), (u0, v0)]
        self.add(V, F, color, uvs)

    def box(self, x0, x1, y0, y1, z0, z1, color, tex=None):
        x0, x1 = sorted((x0, x1))
        z0, z1 = sorted((z0, z1))
        self.obox(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), color, tex=tex)

    def loft(self, rings, color, cap_centers=None, edge_colors=None):
        rings = [np.asarray(r, float) for r in rings]
        m, n = len(rings), len(rings[0])
        V = list(np.vstack(rings))
        F, C = [], []
        for i in range(m - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                c, d = a + n, b + n
                F += [(a, b, d), (a, d, c)]
                C += [edge_colors[j] if edge_colors else color] * 2
        for end, ri in ((0, 0), (1, m - 1)):
            ci = len(V)
            V.append(cap_centers[end] if cap_centers else rings[ri].mean(0))
            for j in range(n):
                a, b = ri * n + j, ri * n + (j + 1) % n
                F.append((b, a, ci) if end == 0 else (a, b, ci))
                C.append(color)
        self.add(V, F, C)

    def cyl(self, p0, p1, r0, r1, seg, color, phase=0.0):
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
        d = p1 - p0
        d /= np.linalg.norm(d)
        ref = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 0, 1.0])
        u = ref - d * ref.dot(d)
        u /= np.linalg.norm(u)
        w = np.cross(d, u)
        ang = phase + np.arange(seg) * 2 * math.pi / seg
        circ = np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * w
        V = list(p0 + circ * r0) + [p0]
        F = [((j + 1) % seg, j, seg) for j in range(seg)]
        if r1 <= 1e-6:
            V.append(p1)
            F += [(j, (j + 1) % seg, seg + 1) for j in range(seg)]
        else:
            o = len(V)
            V += list(p1 + circ * r1) + [p1]
            for j in range(seg):
                k = (j + 1) % seg
                F += [(j, k, o + k), (j, o + k, o + j), (o + j, o + k, o + seg)]
        self.add(V, F, color)

    def post(self, x, z, y0, y1, r, seg, color, r1=None, phase=None):
        self.cyl((x, y0, z), (x, y1, z), r, r if r1 is None else r1, seg, color,
                 math.pi / seg if phase is None else phase)

    def ell(self, center, rx, ry, rz, seg, rings, color, yaw=0.0, pitch=0.0, roll=0.0):
        V = [(0, -ry, 0)]
        for i in range(1, rings):
            t = -math.pi / 2 + math.pi * i / rings
            for j in range(seg):
                a = 2 * math.pi * j / seg
                V.append((rx * math.cos(t) * math.cos(a), ry * math.sin(t), rz * math.cos(t) * math.sin(a)))
        V.append((0, ry, 0))
        top = len(V) - 1
        F = []
        for j in range(seg):
            k = (j + 1) % seg
            F.append((0, 1 + j, 1 + k))
            for i in range(rings - 2):
                a, b = 1 + i * seg + j, 1 + i * seg + k
                F += [(a, a + seg, b + seg), (a, b + seg, b)]
            last = 1 + (rings - 2) * seg
            F.append((last + j, top, last + k))
        V = np.array(V) @ rot(yaw, pitch, roll).T + np.asarray(center, float)
        self.add(V, F, color)

    def prism(self, poly_xz, y0, y1, color):
        n = len(poly_xz)
        V = [(x, y0, z) for x, z in poly_xz] + [(x, y1, z) for x, z in poly_xz]
        F = []
        for j in range(n):
            k = (j + 1) % n
            F += [(j, k, n + k), (j, n + k, n + j)]
        for j in range(1, n - 1):
            F += [(0, j + 1, j), (n, n + j, n + j + 1)]
        self.add(V, F, color)

    def disc(self, x, z, r, y0, y1, seg, color, phase=0.0):
        self.prism([(x + r * math.cos(phase + 2 * math.pi * j / seg), z + r * math.sin(phase + 2 * math.pi * j / seg))
                    for j in range(seg)], y0, y1, color)

    def annulus(self, x, z, ri, ro, y0, y1, seg, color, phase=0.0):
        V, F = [], []
        for r, y in ((ri, y0), (ro, y0), (ro, y1), (ri, y1)):
            for j in range(seg):
                a = phase + 2 * math.pi * j / seg
                V.append((x + r * math.cos(a), y, z + r * math.sin(a)))
        for i in range(4):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                c, d = (i + 1) % 4 * seg + j, (i + 1) % 4 * seg + (j + 1) % seg
                F += [(a, b, d), (a, d, c)]
        self.add(V, F, color)

    def tube(self, pts, radii, seg, color):
        P = np.asarray(pts, float)
        if np.isscalar(radii):
            radii = [radii] * len(P)
        rings, u = [], None
        for i in range(len(P)):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            t /= np.linalg.norm(t)
            if u is None:
                u = np.array([0, 1.0, 0]) if abs(t[1]) < 0.9 else np.array([1.0, 0, 0])
            u = u - t * u.dot(t)
            u /= np.linalg.norm(u)
            w = np.cross(t, u)
            rings.append([P[i] + radii[i] * (math.cos(2 * math.pi * j / seg) * u + math.sin(2 * math.pi * j / seg) * w)
                          for j in range(seg)])
        self.loft(rings, color)


def pagoda_roof(m, x, y, z, hw, hd, ridge, height, lift, thick, n, levels, color, under='wood_dark', yaw=0.0):
    """Concave hip roof with upturned corners as one closed shell."""
    R = rot(yaw)

    def ring(s, dy):
        a = hw + (ridge - hw) * s
        b = hd + (0.22 - hd) * s
        corners = [(-a, b), (a, b), (a, -b), (-a, -b)]
        out = []
        for e in range(4):
            p, q = np.array(corners[e]), np.array(corners[(e + 1) % 4])
            for k in range(n):
                t = k / n
                c = abs(2 * t - 1) ** 3
                px, pz = (p + (q - p) * t) * (1 + 0.05 * c * (1 - s) ** 2)
                py = height * s ** 1.7 + lift * c * (1 - s) ** 2 + dy
                out.append(R @ np.array([px, py, pz]) + np.array([x, y, z]))
        return out

    rings = [ring(0, -thick)] + [ring(i / (levels - 1), 0) for i in range(levels)]
    m.loft(rings, color, cap_centers=[np.array([x, y - thick, z]), np.array([x, y + height, z])],
           edge_colors=None)

    def surf(e, t, s):
        r = ring(s, 0)
        return r[(e * n + int(round(t * n))) % (4 * n)]
    return surf
