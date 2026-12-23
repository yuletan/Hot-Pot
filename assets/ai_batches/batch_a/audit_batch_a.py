"""Re-import every exported GLB, measure it, write manifest.json and audit_report.txt.

Run:  python audit_batch_a.py [out_dir]      (bpy module)
  or: blender --background --python audit_batch_a.py -- [out_dir]
"""
import json
import os
import struct
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from hp_registry import ASSETS

STUD = 0.28
LODS = ["VL", "L", "M", "H"]
BUDGET = {"VL": (80, 350), "L": (350, 1100), "M": (1100, 3800), "H": (3800, 14000)}
TOUCH = 0.003 * STUD          # parts closer than 0.003 stud count as joined


class Union:
    def __init__(self, n):
        self.p = list(range(n))

    def find(self, i):
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def join(self, a, b):
        self.p[self.find(a)] = self.find(b)


class Shell:
    def __init__(self, verts, tris):
        self.verts, self.tris = verts, tris
        self.bvh = BVHTree.FromPolygons(verts, tris)
        self.lo = [min(v[i] for v in verts) - TOUCH for i in range(3)]
        self.hi = [max(v[i] for v in verts) + TOUCH for i in range(3)]

    def volume(self):
        o = self.verts[0]
        return sum((self.verts[a] - o).dot((self.verts[b] - o).cross(self.verts[c] - o))
                   for a, b, c in self.tris) / 6

    def inside(self, p):
        d, hits, origin = Vector((0.5531, 0.5912, 0.5866)).normalized(), 0, p.copy()
        while hits < 64:
            loc = self.bvh.ray_cast(origin, d)[0]
            if loc is None:
                break
            hits, origin = hits + 1, loc + d * 1e-5
        return hits % 2 == 1


def touching(a, b):
    if a.bvh.overlap(b.bvh):
        return True
    for s, t in ((a, b), (b, a)):
        for v in s.verts:
            if all(t.lo[i] <= v[i] <= t.hi[i] for i in range(3)) and \
                    t.bvh.find_nearest(v, TOUCH)[0] is not None:
                return True
    return a.inside(b.verts[0]) or b.inside(a.verts[0])


def groups_of(shells):
    u = Union(len(shells))
    order = sorted(range(len(shells)), key=lambda i: shells[i].lo[0])
    for n, i in enumerate(order):
        a = shells[i]
        for j in order[n + 1:]:
            b = shells[j]
            if b.lo[0] > a.hi[0]:
                break
            if any(a.lo[k] > b.hi[k] or b.lo[k] > a.hi[k] for k in (1, 2)):
                continue
            if u.find(i) != u.find(j) and touching(a, b):
                u.join(i, j)
    roots = Counter(u.find(i) for i in range(len(shells)))
    return roots, u


def measure(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    r = Counter()
    pts, shells, per_mesh = [], [], []
    for o in meshes:
        me = o.data
        me.calc_loop_triangles()
        co = [o.matrix_world @ v.co for v in me.vertices]
        pts += co
        r["vertices"] += len(co)
        per_mesh.append(len(me.loop_triangles))
        weld, welded, remap = {}, [], []
        for p in co:
            key = (round(p.x, 6), round(p.y, 6), round(p.z, 6))
            if key not in weld:
                weld[key] = len(welded)
                welded.append(p)
            remap.append(weld[key])
        tris, und, dirn = [], Counter(), Counter()
        for t in me.loop_triangles:
            a, b, c = (remap[i] for i in t.vertices)
            if len({a, b, c}) < 3 or (welded[b] - welded[a]).cross(welded[c] - welded[a]).length < 2e-11:
                r["degenerate"] += 1
            if len({a, b, c}) < 3:
                continue
            tris.append((a, b, c))
            for x, y in ((a, b), (b, c), (c, a)):
                und[(min(x, y), max(x, y))] += 1
                dirn[(x, y)] += 1
        r["open_edges"] += sum(1 for n in und.values() if n == 1)
        r["non_manifold_edges"] += sum(1 for n in und.values() if n > 2)
        r["winding_errors"] += sum(1 for n in dirn.values() if n > 1)
        u = Union(len(welded))
        for a, b, c in tris:
            u.join(a, b)
            u.join(b, c)
        byroot = {}
        for t in tris:
            byroot.setdefault(u.find(t[0]), []).append(t)
        for ts in byroot.values():
            used = sorted({i for t in ts for i in t})
            local = {i: n for n, i in enumerate(used)}
            shells.append(Shell([welded[i] for i in used],
                                [tuple(local[i] for i in t) for t in ts]))
    r["inverted_shells"] = sum(1 for s in shells if s.volume() <= 0)
    roots, uni = groups_of(shells)
    floating = []
    if len(roots) > 1:
        main = roots.most_common(1)[0][0]
        for i, s in enumerate(shells):
            if uni.find(i) != main:
                c = sum(s.verts, Vector()) / len(s.verts)
                floating.append([round(v / STUD, 2) for v in c])
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    off = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])).length / STUD
    return dict(
        triangles=sum(per_mesh), max_mesh_triangles=max(per_mesh), vertices=r["vertices"],
        mesh_count=len(meshes), size_studs=[round((hi[i] - lo[i]) / STUD, 3) for i in range(3)],
        origin_offset_studs=round(off, 5), open_edges=r["open_edges"],
        non_manifold_edges=r["non_manifold_edges"], winding_errors=r["winding_errors"],
        inverted_shells=r["inverted_shells"], degenerate_triangles=r["degenerate"],
        shells=len(shells), floating_parts=len(floating), floating_at=floating[:8],
        passes_roblox_20k_cap=max(per_mesh) < 20000)


def cab_clearance(path):
    """Triangles of the shaft that enter the 6.4 x 6.4 cab envelope."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    h = 3.2 * STUD
    cube = [Vector((x, y, z)) for z in (0.0, 29 * STUD) for x, y in ((-h, -h), (h, -h), (h, h), (-h, h))]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    box = BVHTree.FromPolygons(cube, faces)
    n = 0
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        me = o.data
        verts = [o.matrix_world @ v.co for v in me.vertices]
        tree = BVHTree.FromPolygons(verts, [tuple(p.vertices) for p in me.polygons])
        n += len(tree.overlap(box))
        n += sum(1 for v in verts if abs(v.x) < h and abs(v.y) < h)
    return n


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def main(out, only=()):
    exp = os.path.join(out, "exports", "batch_a")
    cache_path = os.path.join(out, "audit_cache.json")
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    entries, fails, notes = [], [], []
    for asset_id, target, _b, _v in ASSETS:
        counts = []
        for lod in LODS:
            name = "%s_%s" % (asset_id, lod)
            path = os.path.join(exp, name + ".glb")
            if not os.path.exists(path):
                fails.append(name + ": file missing")
                continue
            stamp = os.path.getmtime(path)
            if cache.get(name, {}).get("stamp") != stamp:
                cache[name] = {"stamp": stamp, "data": measure(path)}
                json.dump(cache, open(cache_path, "w"))
            d = cache[name]["data"]
            counts.append(d["triangles"])
            entries.append(dict(asset_id=asset_id, lod=lod, file=name + ".glb",
                                target_size_studs=list(target), **d))
            lo, hi = BUDGET[lod]
            if not lo <= d["triangles"] <= hi:
                fails.append("%s: %d tris outside %d-%d" % (name, d["triangles"], lo, hi))
            for key in ("open_edges", "non_manifold_edges", "winding_errors", "inverted_shells",
                        "floating_parts"):
                if d[key]:
                    fails.append("%s: %s = %d %s" % (name, key, d[key],
                                 d["floating_at"] if key == "floating_parts" else ""))
            if d["degenerate_triangles"]:
                notes.append("%s: %d zero-area triangles" % (name, d["degenerate_triangles"]))
            if d["origin_offset_studs"] > 0.01:
                fails.append("%s: origin off by %s studs" % (name, d["origin_offset_studs"]))
            if not d["passes_roblox_20k_cap"]:
                fails.append(name + ": over 20,000 triangles")
            for axis, want, got in zip("WDH", target, d["size_studs"]):
                if want is not None and abs(want - got) > 0.01:
                    fails.append("%s: %s is %s, target %s" % (name, axis, got, want))
        if len(counts) == 4 and not counts[0] < counts[1] < counts[2] < counts[3]:
            fails.append("%s: LOD counts not strictly increasing %s" % (asset_id, counts))

    shaft = os.path.join(exp, "Elev_ShaftTower_H.glb")
    if os.path.exists(shaft):
        n = cab_clearance(shaft)
        (fails if n else notes).append("Elev cab envelope (6.4 x 6.4) intrusions in shaft H: %d" % n)

    renders = os.path.join(out, "renders", "batch_a")
    pngs = 0
    for asset_id, *_ in ASSETS:
        p = os.path.join(renders, asset_id + "_4LOD_1080p.png")
        if os.path.exists(p):
            pngs += 1
            if png_size(p) != (1920, 1080):
                fails.append("%s: render is %sx%s" % ((asset_id,) + png_size(p)))
    if pngs != len(ASSETS):
        fails.append("renders: %d of %d present" % (pngs, len(ASSETS)))

    json.dump({"stud_meters": STUD, "assets": entries},
              open(os.path.join(exp, "manifest.json"), "w"), indent=1)
    report = ["GLB files measured: %d / %d" % (len(entries), 4 * len(ASSETS)),
              "1920x1080 renders: %d / %d" % (pngs, len(ASSETS)),
              "max triangles in one mesh: %d" % max(e["max_mesh_triangles"] for e in entries),
              "open edges (all files): %d" % sum(e["open_edges"] for e in entries),
              "floating parts (all files): %d" % sum(e["floating_parts"] for e in entries),
              "max origin offset (studs): %s" % max(e["origin_offset_studs"] for e in entries),
              "", "FAILURES: %d" % len(fails)] + fails + ["", "NOTES:"] + notes
    open(os.path.join(out, "audit_report.txt"), "w").write("\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(argv[0] if argv else os.path.dirname(os.path.abspath(__file__)))
