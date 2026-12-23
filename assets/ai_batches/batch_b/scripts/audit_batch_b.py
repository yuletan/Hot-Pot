"""Re-import every exported GLB into an empty scene, measure it, and write exports/batch_b/manifest.json.
  python scripts/audit_batch_b.py      exit code 0 = every check passed"""
import sys, json, struct
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from build_batch_b import ASSETS, LODS, BANDS
from hpkit import STUD

OUT = HERE.parent / "exports" / "batch_b"
RENDERS = HERE.parent / "renders" / "batch_b"
WELD = 1e-5      # metres
TOUCH = 0.002    # metres (0.007 stud)

def islands(bm):
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, part = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop(); part.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        out.append(part)
    return out

def shell_data(faces):
    idx, verts, tris = {}, [], []
    for f in faces:
        t = []
        for v in f.verts:
            if v.index not in idx:
                idx[v.index] = len(verts); verts.append(v.co.copy())
            t.append(idx[v.index])
        tris.append(t)
    lo = Vector(min(v[i] for v in verts) for i in range(3))
    hi = Vector(max(v[i] for v in verts) for i in range(3))
    return dict(v=verts, t=tris, lo=lo, hi=hi, bvh=BVHTree.FromPolygons(verts, tris))

def inside(point, shell):
    d = Vector((0.5773, 0.5771, 0.5775)).normalized()
    hits, origin = 0, point.copy()
    while hits < 64:
        loc = shell["bvh"].ray_cast(origin, d)[0]
        if loc is None:
            break
        hits += 1; origin = loc + d * 1e-5
    return hits % 2 == 1

def touching(a, b):
    if any(a["lo"][i] > b["hi"][i] + TOUCH or b["lo"][i] > a["hi"][i] + TOUCH for i in range(3)):
        return False
    if a["bvh"].overlap(b["bvh"]):
        return True
    for x, y in ((a, b), (b, a)):
        for v in x["v"]:
            hit = y["bvh"].find_nearest(v, TOUCH)
            if hit[0] is not None:
                return True
    return inside(a["v"][0], b) or inside(b["v"][0], a)

def components(shells):
    parent = list(range(len(shells)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(shells)):
        for j in range(i+1, len(shells)):
            if find(i) != find(j) and touching(shells[i], shells[j]):
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(shells)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())

def audit(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    bpy.context.view_layer.update()
    r = dict(triangles=0, vertices=0, mesh_count=0, max_mesh_triangles=0, open_edges=0, nonmanifold_edges=0,
             inverted_shells=0, inconsistent_edges=0, degenerate_triangles=0)
    shells, pts = [], []
    for ob in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        me = ob.data
        me.calc_loop_triangles()
        r["mesh_count"] += 1
        r["vertices"] += len(me.vertices)
        r["triangles"] += len(me.loop_triangles)
        r["max_mesh_triangles"] = max(r["max_mesh_triangles"], len(me.loop_triangles))
        bm = bmesh.new(); bm.from_mesh(me); bm.transform(ob.matrix_world)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=WELD)
        bm.verts.index_update(); bm.faces.index_update(); bm.normal_update()
        pts += [v.co.copy() for v in bm.verts]
        for e in bm.edges:
            n = len(e.link_faces)
            if n == 1: r["open_edges"] += 1
            elif n != 2: r["nonmanifold_edges"] += 1
            elif not e.is_contiguous: r["inconsistent_edges"] += 1
        r["degenerate_triangles"] += sum(1 for f in bm.faces if f.calc_area() < 1e-9)
        for part in islands(bm):
            vol = 0.0
            for f in part:
                a, b, c = (l.vert.co for l in f.loops)
                vol += a.dot(b.cross(c)) / 6
            r["inverted_shells"] += vol <= 0
            shells.append(shell_data(part))
        bm.free()
    lo = Vector(min(p[i] for p in pts) for i in range(3))
    hi = Vector(max(p[i] for p in pts) for i in range(3))
    r["size_studs"] = [round((hi[i]-lo[i]) / STUD, 4) for i in range(3)]      # Blender X, Y, Z = W, D, H
    off = Vector(((lo.x+hi.x)/2, (lo.y+hi.y)/2, lo.z)) / STUD
    r["origin_offset_studs"] = round(off.length, 5)
    comps = sorted(components(shells), key=len, reverse=True)
    r["shell_count"], r["connected_groups"] = len(shells), len(comps)
    r["floating"] = [[round(c / STUD, 2) for c in (shells[g[0]]["lo"] + shells[g[0]]["hi"]) / 2] + [len(g)] for g in comps[1:]][:8]
    return r

def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return list(struct.unpack(">II", head[16:24]))

if __name__ == "__main__":
    rows, fails = [], []
    for asset, target in ASSETS.items():
        prev = 0
        for lod in LODS:
            p = OUT / f"{asset}_{lod}.glb"
            r = audit(p)
            bad = [k for k in ("open_edges", "nonmanifold_edges", "inverted_shells", "inconsistent_edges", "degenerate_triangles") if r[k]]
            if r["connected_groups"] != 1: bad.append(f"floating{r['floating']}")
            if r["max_mesh_triangles"] >= 20000: bad.append("cap")
            if r["origin_offset_studs"] > 0.01: bad.append("origin")
            if any(abs(a-b) > 0.01 for a, b in zip(r["size_studs"], target)): bad.append(f"size{r['size_studs']}")
            if not prev < r["triangles"]: bad.append("not_monotonic")
            if not BANDS[lod][0] <= r["triangles"] <= BANDS[lod][1]: bad.append("outside_band")
            prev = r["triangles"]
            if bad:
                fails.append((p.name, bad, {k: r[k] for k in bad if k in r}))
            r.pop("floating")
            rows.append(dict(asset_id=asset, lod=lod, file=f"exports/batch_b/{p.name}", target_size_studs=list(target),
                             passes_roblox_20k_cap=r["max_mesh_triangles"] < 20000, **r))
        print("AUDITED", asset, flush=True)
    pngs = {p.name: png_size(p) for p in sorted(RENDERS.glob("*_4LOD_*p.png"))}
    summary = dict(glb_count=len(rows), failures=len(fails), render_count=len(pngs),
                   render_sizes=sorted({"x".join(map(str, v)) for v in pngs.values()}))
    (OUT / "manifest.json").write_text(json.dumps(dict(stud_in_metres=STUD, summary=summary, assets=rows), indent=1))
    for f in fails:
        print("FAIL", f)
    print("SUMMARY", summary)
    sys.exit(1 if fails else 0)
