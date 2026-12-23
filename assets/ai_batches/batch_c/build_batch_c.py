"""Blender 4.0+ build: 18 assets x 4 LODs -> exports/batch_c/*.glb + manifest.json

    blender -b -P build_batch_c.py                  # everything
    blender -b -P build_batch_c.py -- Pot_ Pad_     # only ids starting with these
"""
import json
import math
import os
import sys

import bpy
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from hpcore import registry as R, palette as PL, glb, audit  # noqa: E402
from hpcore.lod import NAMES, BUDGET  # noqa: E402

OUT = os.path.join(ROOT, "exports", "batch_c")
SHARP_DEG = 40.0


def bsdf_of(mat):
    mat.use_nodes = True
    return next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def palette_material():
    tex_dir = os.path.join(OUT, "_palette")
    os.makedirs(tex_dir, exist_ok=True)
    images = []
    for name, data, space in zip(("HP_Palette_Color", "HP_Palette_MR"), PL.atlases(), ("sRGB", "Non-Color")):
        path = os.path.join(tex_dir, name + ".png")
        with open(path, "wb") as fh:
            fh.write(data)
        img = bpy.data.images.load(path)
        img.colorspace_settings.name = space
        img.pack()
        images.append(img)
    mat = bpy.data.materials.new("HP_Palette")
    bsdf = bsdf_of(mat)
    nt = mat.node_tree
    nodes = []
    for img in images:
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image, n.interpolation = img, "Closest"
        nodes.append(n)
    nt.links.new(nodes[0].outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")        # glTF layout: G = roughness, B = metallic
    nt.links.new(nodes[1].outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    return mat


def glow_material(cache, mesh):
    key = mesh["colors"][0]
    if key not in cache:
        hexs, strength = PL.GLOW[key]
        lin = glb.srgb_to_lin(PL.rgb(hexs)) + (1.0,)
        mat = bpy.data.materials.new("HP_" + mesh["key"])
        bsdf = bsdf_of(mat)
        bsdf.inputs["Base Color"].default_value = lin
        bsdf.inputs["Roughness"].default_value = 0.15 if key == "mala_glow" else 0.4
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = strength
        cache[key] = mat
    return cache[key]


def make_object(mesh, mat):
    V = mesh["verts"] * R.STUD
    T = mesh["tris"]
    me = bpy.data.meshes.new(mesh["name"])
    me.from_pydata(V.tolist(), [], T.tolist())
    me.update()
    # smooth shading with hard edges above SHARP_DEG (4.0 needs auto-smooth for this; 4.1+ does not)
    for poly in me.polygons:
        poly.use_smooth = True
    normals = {}
    for poly in me.polygons:
        for key in poly.edge_keys:
            normals.setdefault(key, []).append(poly.normal.copy())
    limit = math.cos(math.radians(SHARP_DEG))
    for edge in me.edges:
        ns = normals.get(edge.key, [])
        edge.use_edge_sharp = len(ns) == 2 and ns[0].dot(ns[1]) < limit
    if hasattr(me, "use_auto_smooth"):
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.pi
    if mesh["key"] == "Body":
        uvl = me.uv_layers.new(name="UVMap")
        uvs = {c: PL.uv_of(c) for c in set(mesh["colors"])}
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = uvs[mesh["colors"][poly.index]]
    me.materials.append(mat)
    obj = bpy.data.objects.new(mesh["name"], me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def export(objs, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_materials="EXPORT")


def main():
    want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    body, glows = palette_material(), {}
    mpath = os.path.join(OUT, "manifest.json")
    entries = {}
    if os.path.exists(mpath):
        with open(mpath) as fh:
            entries = {(e["asset_id"], e["lod"]): e for e in json.load(fh)["assets"]}
    for asset in R.ASSETS:
        aid = asset[0]
        if want and not any(aid.startswith(s) for s in want):
            continue
        for lod in NAMES:
            meshes, info = R.build(aid, lod)
            objs = [make_object(m, body if m["key"] == "Body" else glow_material(glows, m)) for m in meshes]
            path = os.path.join(OUT, f"{aid}_{lod}.glb")
            export(objs, path)
            for o in objs:
                me = o.data
                bpy.data.objects.remove(o)
                bpy.data.meshes.remove(me)
            rep = audit.audit_meshes(glb.read_glb(path), info["target"])
            entries[(aid, lod)] = dict(asset_id=aid, lod=lod, file=os.path.basename(path), **rep,
                                       fit_scale=info["fit_scale"])
            lo, hi = BUDGET[lod]
            print(f"[build] {aid} {lod} tris={rep['triangles']} in_budget={lo <= rep['triangles'] <= hi}", flush=True)
    order = [(a[0], n) for a in R.ASSETS for n in NAMES]
    with open(mpath, "w") as fh:
        json.dump(dict(batch="C", stud_m=R.STUD, generator="build_batch_c.py (Blender " + bpy.app.version_string + ")",
                       assets=[entries[k] for k in order if k in entries]), fh, indent=1)


if __name__ == "__main__":
    main()
