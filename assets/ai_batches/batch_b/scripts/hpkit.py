"""Procedural modelling kit. All coordinates are in Roblox STUDS; converted to metres on realise.
Every primitive is a closed shell. Front of an asset = Blender -Y, up = +Z."""
import math
from math import cos, sin, pi
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

STUD = 0.28
# key: (hex, roughness, metallic, emission, alpha)
PAL = {
    "Lacquer": ("#8B1E14", .30, 0, 0, 1), "LacquerBright": ("#B82A1C", .28, 0, 0, 1),
    "Velvet": ("#9E1B1B", .80, 0, 0, 1), "Cream": ("#FFF8EE", .55, 0, 0, 1),
    "Marble": ("#EFE4D4", .25, 0, 0, 1), "Gold": ("#F5B841", .30, .85, 0, 1),
    "GoldBright": ("#FFD873", .22, .75, 0, 1), "Green": ("#4EE44E", .45, 0, 0, 1),
    "NeonGreen": ("#4EE44E", .4, 0, 1.6, 1), "Charcoal": ("#1E1514", .28, 0, 0, 1),
    "Wood": ("#8B542E", .50, 0, 0, 1), "DarkWood": ("#4A2B18", .45, 0, 0, 1),
    "Steel": ("#B8C2CC", .34, .80, 0, 1), "Copper": ("#C46E36", .30, .85, 0, 1),
    "Pink": ("#F5B8C8", .45, 0, 0, 1),
    # accents needed by the descriptions, outside the locked palette
    "Jade": ("#4FA882", .14, 0, 0, 1), "Stone": ("#B3AB9B", .80, 0, 0, 1),
    "Glass": ("#D8F3F0", .05, 0, 0, .30), "NeonCyan": ("#35E6FF", .3, 0, 1.8, 1),
    "NeonAmber": ("#FFC352", .4, 0, 1.3, 1), "NeonCoil": ("#FF5A24", .4, 0, 2.0, 1),
    "Lantern": ("#D42A1E", .5, 0, .45, 1), "Chili": ("#C9220F", .35, 0, 0, 1),
    "Garlic": ("#F3E6BC", .6, 0, 0, 1), "Scallion": ("#76C23C", .6, 0, 0, 1),
    "Sesame": ("#B98A52", .55, 0, 0, 1), "Cilantro": ("#2F8F3A", .7, 0, 0, 1),
    "Orange": ("#F58A1F", .55, 0, 0, 1), "Melon": ("#EE4B5C", .5, 0, 0, 1),
    "Popcorn": ("#FFE08A", .75, 0, 0, 1), "Bamboo": ("#CDA75E", .5, 0, 0, 1),
    "Tatami": ("#B7AD6E", .85, 0, 0, 1), "Mirror": ("#C9E2EE", .04, 1.0, 0, 1),
    "Ceramic": ("#4E7F6C", .18, 0, 0, 1), "Violet": ("#8E5BD1", .25, 0, 0, 1),
}
VL_MERGE = {"GoldBright": "Gold", "Marble": "Cream", "LacquerBright": "Lacquer"}


def _shape_r(r, th, shape):
    if shape is None:
        return r
    if isinstance(shape, tuple):            # ('poly', sides, angle_of_first_corner)
        _, k, off = shape
        a = 2 * pi / k
        return r * cos(pi / k) / cos(((th - off) % a) - a / 2)
    c, s = abs(cos(th)), abs(sin(th))       # superellipse exponent
    return r / ((c ** shape + s ** shape) ** (1 / shape))


def bez(p0, p1, p2, p3, steps):
    p0, p1, p2, p3 = map(Vector, (p0, p1, p2, p3))
    out = []
    for i in range(steps + 1):
        t = i / steps; u = 1 - t
        out.append(p0 * u**3 + p1 * 3 * u*u*t + p2 * 3 * u*t*t + p3 * t**3)
    return out


def arc(cx, cy, z, r, a0, a1, steps, ry=None):
    ry = r if ry is None else ry
    return [Vector((cx + r * cos(a0 + (a1 - a0) * i / steps), cy + ry * sin(a0 + (a1 - a0) * i / steps), z))
            for i in range(steps + 1)]


def rrect(hx, hy, cr, z, k):
    """closed rounded-rectangle path, k segments per corner"""
    pts = []
    for (sx, sy, a0) in ((1, 1, 0), (-1, 1, pi/2), (-1, -1, pi), (1, -1, 3*pi/2)):
        pts += arc(sx*(hx-cr), sy*(hy-cr), z, cr, a0, a0 + pi/2, k)
    return pts


class Kit:
    def __init__(self, lod):
        self.L = lod
        self.shells = []

    def pick(self, vl, l, m, h):
        return (vl, l, m, h)[self.L]

    @property
    def n(self):
        return self.pick(8, 10, 16, 28)

    @property
    def ns(self):
        return self.pick(6, 8, 10, 16)

    def add(self, mat, verts, faces, at=(0, 0, 0), rot=(0, 0, 0)):
        M = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4()
        if self.L == 0:
            mat = VL_MERGE.get(mat, mat)
        self.shells.append((mat, [M @ Vector(v) for v in verts], faces))

    # ---- surfaces of revolution -------------------------------------------------
    def lathe(self, mat, prof, n=None, at=(0, 0, 0), rot=(0, 0, 0), shape=None, turn=0.0,
              sx=1.0, sy=1.0, closed=False):
        n = n or self.n
        verts, rings, faces = [], [], []
        for p in prof:
            r, z = p[0], p[1]
            sh = p[2] if len(p) > 2 else shape
            if r <= 1e-6:
                rings.append([len(verts)]); verts.append((0, 0, z))
                continue
            ring = []
            for i in range(n):
                th = 2 * pi * i / n + turn
                rr = _shape_r(r, th, sh)
                ring.append(len(verts)); verts.append((rr * cos(th) * sx, rr * sin(th) * sy, z))
            rings.append(ring)
        pairs = list(zip(rings[:-1], rings[1:]))
        if closed:
            pairs.append((rings[-1], rings[0]))
        for a, b in pairs:
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1:
                    faces.append((a[0], b[j], b[i]))
                elif len(b) == 1:
                    faces.append((a[i], a[j], b[0]))
                else:
                    faces.append((a[i], a[j], b[j], b[i]))
        if not closed:
            if len(rings[0]) > 1:
                faces.append(tuple(reversed(rings[0])))
            if len(rings[-1]) > 1:
                faces.append(tuple(rings[-1]))
        self.add(mat, verts, faces, at, rot)

    def cyl(self, mat, r, z0, z1, at=(0, 0, 0), n=None, r1=None, bev=0.0, rot=(0, 0, 0), **kw):
        r1 = r if r1 is None else r1
        if bev and self.L >= 2 and min(r, r1) >= .1:
            k = 1 if self.L == 2 else 2
            b = min(bev, (z1 - z0) * .45, r * .45, r1 * .45)
            prof = [(0, z0)]
            prof += [(r - b + b * sin(pi/2 * i / k), z0 + b - b * cos(pi/2 * i / k)) for i in range(k + 1)]
            prof += [(r1 - b + b * cos(pi/2 * i / k), z1 - b + b * sin(pi/2 * i / k)) for i in range(k + 1)]
            prof += [(0, z1)]
        else:
            prof = [(0, z0), (r, z0), (r1, z1), (0, z1)]
        self.lathe(mat, prof, n=n, at=at, rot=rot, **kw)

    def ball(self, mat, radii, at, n=None, rings=None, rot=(0, 0, 0)):
        if not isinstance(radii, (tuple, list)):
            radii = (radii,) * 3
        n = n or self.ns
        rings = rings or self.pick(3, 4, 5, 7)
        rx, ry, rz = radii
        prof = [(sin(pi * i / rings) if 0 < i < rings else 0, -cos(pi * i / rings) * rz) for i in range(rings + 1)]
        verts_at = len(self.shells)
        self.lathe(mat, prof, n=n)
        m, vs, fs = self.shells.pop(verts_at)
        self.add(m, [(v.x * rx, v.y * ry, v.z) for v in vs], fs, at, rot)

    def torus(self, mat, R, r, at, n=None, m=None, rot=(0, 0, 0), sx=1.0, sy=1.0, shape=None):
        m = m or self.pick(3, 3, 5, 8)
        prof = [(R + r * cos(2*pi*i/m), r * sin(2*pi*i/m)) for i in range(m)]
        self.lathe(mat, prof, n=n, at=at, rot=rot, sx=sx, sy=sy, closed=True, shape=shape)

    # ---- solids -----------------------------------------------------------------
    def box(self, mat, size, at, bev=0.0, rot=(0, 0, 0), segs=None):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bev and self.L >= 2 and min(size) >= .085:
            segs = segs or (1 if self.L == 2 else 2)
            bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=min(bev, min(size) * .42),
                            segments=segs, profile=0.5, affect='EDGES')
        bm.verts.index_update()
        verts = [v.co.copy() for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        self.add(mat, verts, faces, at, rot)

    def prism(self, mat, pts, depth, at=(0, 0, 0), rot=(0, 0, 0), bev=0.0):
        """2-D outline in local XZ, extruded along Y"""
        bm = bmesh.new()
        a = [bm.verts.new((x, -depth/2, z)) for x, z in pts]
        b = [bm.verts.new((x, depth/2, z)) for x, z in pts]
        bm.faces.new(a); bm.faces.new(list(reversed(b)))
        k = len(pts)
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((a[j], a[i], b[i], b[j]))
        if bev and self.L >= 2:
            rim = [e for e in bm.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6]
            bmesh.ops.bevel(bm, geom=rim, offset=bev, segments=1 if self.L == 2 else 2, profile=0.5,
                            affect='EDGES', clamp_overlap=True)
        bm.verts.index_update()
        verts = [v.co.copy() for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        self.add(mat, verts, faces, at, rot)

    def loft(self, mat, rings, at=(0, 0, 0), rot=(0, 0, 0), closed=False):
        k = len(rings[0])
        verts = [v for ring in rings for v in ring]
        faces = []
        R = len(rings)
        for a in range(R if closed else R - 1):
            b = (a + 1) % R
            for i in range(k):
                j = (i + 1) % k
                faces.append((a*k+i, a*k+j, b*k+j, b*k+i))
        if not closed:
            faces.append(tuple(reversed(range(k))))
            faces.append(tuple(range((R-1)*k, R*k)))
        self.add(mat, verts, faces, at, rot)

    def tube(self, mat, pts, r, sides=None, closed=False, radii=None, at=(0, 0, 0), rot=(0, 0, 0)):
        sides = sides or self.pick(3, 4, 6, 8)
        pts = [Vector(p) for p in pts]
        N = len(pts)
        tans = []
        for i in range(N):
            a = pts[(i-1) % N] if (closed or i > 0) else pts[i]
            b = pts[(i+1) % N] if (closed or i < N-1) else pts[i]
            tans.append((b - a).normalized())
        nrm = tans[0].orthogonal().normalized()
        rings, prev = [], tans[0]
        for i in range(N):
            nrm = prev.rotation_difference(tans[i]) @ nrm
            prev = tans[i]
            bi = tans[i].cross(nrm).normalized()
            rr = radii[i] if radii else r
            rings.append([pts[i] + (nrm * cos(2*pi*k/sides) + bi * sin(2*pi*k/sides)) * rr for k in range(sides)])
        self.loft(mat, rings, at, rot, closed=closed)

    def cushion(self, mat, w, d, h, at, puff=0.12, tufts=(), dimple=0.09, rot=(0, 0, 0), nx=None, ny=None):
        """pillow with a domed, optionally tufted top. at = centre of the underside"""
        nx = nx or self.pick(1, 3, 8, 14)
        ny = ny or self.pick(1, 3, 6, 10)
        e = min(w, d, h) * (0.0 if self.L == 0 else 0.14)
        hw, hd = w/2, d/2
        def top(i, j):
            u, v = i/nx, j/ny
            x, y = -hw + e + u*(w - 2*e), -hd + e + v*(d - 2*e)
            z = h + puff * (1 - (2*u-1)**4) * (1 - (2*v-1)**4) if (nx > 1 and ny > 1) else h
            if (i, j) in tufts:
                z -= dimple
            return (x, y, z)
        verts = [top(i, j) for j in range(ny+1) for i in range(nx+1)]
        idx = lambda i, j: j*(nx+1) + i
        faces = [(idx(i, j), idx(i+1, j), idx(i+1, j+1), idx(i, j+1)) for j in range(ny) for i in range(nx)]
        loop = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + \
               [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
        def ring(inset, z):
            out = []
            for i, j in loop:
                x = -hw + inset + i/nx*(w - 2*inset); y = -hd + inset + j/ny*(d - 2*inset)
                out.append(len(verts)); verts.append((x, y, z))
            return out
        prev = [idx(i, j) for i, j in loop]
        rings = [prev]
        if self.L:
            rings.append(ring(0, h*0.68))
            if self.L >= 2:
                rings.append(ring(0, h*0.30))
        rings.append(ring(e, 0))
        K = len(loop)
        for a, b in zip(rings[:-1], rings[1:]):
            faces += [(a[i], a[(i+1) % K], b[(i+1) % K], b[i]) for i in range(K)]
        c = len(verts); verts.append((0, 0, 0))
        faces += [(c, rings[-1][(i+1) % K], rings[-1][i]) for i in range(K)]
        self.add(mat, verts, faces, at, rot)
        M = Matrix.Translation(at) @ Euler(rot).to_matrix().to_4x4()
        return [M @ Vector(top(i, j)) for i, j in tufts]   # dimple points, asset space

    def holed_slab(self, mat, hx, hy, z0, z1, nx, ny, radius, depth, k=None, at=(0, 0, 0)):
        """rectangular slab with a grid of nx*ny true recessed round wells (one watertight shell)"""
        k = k or self.pick(1, 3, 5, 8)          # segments per cell side -> 4k-gon wells
        verts, look, faces = [], {}, []
        def V(x, y, z):
            key = (round(x, 5), round(y, 5), round(z, 5))
            if key not in look:
                look[key] = len(verts); verts.append((x, y, z))
            return look[key]
        cw, ch = 2*hx/nx, 2*hy/ny
        for ci in range(nx):
            for cj in range(ny):
                x0, y0 = -hx + ci*cw, -hy + cj*ch
                x1, y1 = x0 + cw, y0 + ch
                cx, cy = (x0+x1)/2, (y0+y1)/2
                b = [(x0 + cw*i/k, y0) for i in range(k)] + [(x1, y0 + ch*i/k) for i in range(k)] + \
                    [(x1 - cw*i/k, y1) for i in range(k)] + [(x0, y1 - ch*i/k) for i in range(k)]
                c = []
                for x, y in b:
                    th = math.atan2(y-cy, x-cx)
                    c.append((cx + radius*cos(th), cy + radius*sin(th)))
                K = len(b)
                for i in range(K):
                    j = (i+1) % K
                    faces.append((V(*b[i], z1), V(*b[j], z1), V(*c[j], z1), V(*c[i], z1)))
                    faces.append((V(*c[i], z1), V(*c[j], z1), V(*c[j], z1-depth), V(*c[i], z1-depth)))
                    faces.append((V(cx, cy, z1-depth), V(*c[i], z1-depth), V(*c[j], z1-depth)))
                    faces.append((V(cx, cy, z0), V(*b[j], z0), V(*b[i], z0)))
                    px, py = (b[i][0]+b[j][0])/2, (b[i][1]+b[j][1])/2
                    if min(abs(abs(px)-hx), abs(abs(py)-hy)) < 1e-6:
                        faces.append((V(*b[i], z0), V(*b[j], z0), V(*b[j], z1), V(*b[i], z1)))
        self.add(mat, verts, faces, at)


# ---- realise ------------------------------------------------------------------
def _lin(c):
    return c/12.92 if c <= 0.04045 else ((c+0.055)/1.055) ** 2.4


def material(key):
    name = f"HP_{key}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    hx, rough, metal, emit, alpha = PAL[key]
    rgb = [_lin(int(hx[i:i+2], 16)/255) for i in (1, 3, 5)]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = 'BLEND'
    return m


def realise(kit, name, target):
    """shells -> one mesh object per material, scaled to the exact target studs, base-centred"""
    done = []
    for mat, verts, faces in kit.shells:
        bm = bmesh.new()
        bv = [bm.verts.new(v) for v in verts]
        for f in faces:
            bm.faces.new([bv[i] for i in f])
        bm.normal_update()
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        if bm.calc_volume(signed=True) < 0:
            bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method='BEAUTY', ngon_method='BEAUTY')
        bm.verts.index_update()
        done.append((mat, [v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]))
        bm.free()
    lo = Vector(min(v[i] for _, vs, _ in done for v in vs) for i in range(3))
    hi = Vector(max(v[i] for _, vs, _ in done for v in vs) for i in range(3))
    fit = [target[i] / (hi[i]-lo[i]) for i in range(3)]
    org = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z))
    groups = {}
    for mat, vs, fs in done:
        V, F = groups.setdefault(mat, ([], []))
        off = len(V)
        V.extend(tuple((v[i]-org[i]) * fit[i] * STUD for i in range(3)) for v in vs)
        F.extend([[i+off for i in f] for f in fs])
    objs = []
    for mat, (V, F) in groups.items():
        me = bpy.data.meshes.new(f"{name}_{mat}")
        me.from_pydata(V, [], F)
        me.materials.append(material(mat))
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(38))
        ob = bpy.data.objects.new(f"{name}_{mat}", me)
        bpy.context.scene.collection.objects.link(ob)
        objs.append(ob)
    return objs, fit
