"""Cycles 1920x1080 comparison sheets (VL | L | M | H, solid over wireframe) rendered from the exported GLBs.

    blender -b -P render_lod_sheets.py                 # all 18 (overwrites renders/batch_c/*.png)
    blender -b -P render_lod_sheets.py -- Pot_05       # a subset
"""
import math
import os
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from hpcore import registry as R, glb  # noqa: E402
from hpcore.lod import NAMES  # noqa: E402

W, H, HEAD = 1920, 1080, 140
TW, TH = 480, (H - HEAD) // 2
SAMPLES = 64
OUT = os.path.join(ROOT, "renders", "batch_c")
TMP = tempfile.mkdtemp(prefix="hp_tiles_")


def rgb(hexs):
    return np.array([int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def lin(hexs):
    return glb.srgb_to_lin(tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))) + (1.0,)


def new_scene(w, h, samples, denoise):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = denoise
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.render.dither_intensity = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"       # keep the brand hex colours true
    return sc


def link(sc, name, data):
    ob = bpy.data.objects.new(name, data)
    sc.collection.objects.link(ob)
    return ob


def studio(sc, asset):
    _, _, _, target, el, az = asset
    el, az = math.radians(el), math.radians(az)
    d = -Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    r = d.cross(Vector((0, 0, 1))).normalized()
    u = r.cross(d)
    w, dp, h = (v * R.STUD for v in target)
    pts = [Vector((x, y, z)) for x in (-w / 2, w / 2) for y in (-dp / 2, dp / 2) for z in (0, h)]
    px, py = [p.dot(r) for p in pts], [p.dot(u) for p in pts]
    centre = r * (max(px) + min(px)) / 2 + u * (max(py) + min(py)) / 2
    half_h = max((max(py) - min(py)) / 2, (max(px) - min(px)) / 2 * TH / TW) * 1.06
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = 2 * half_h * TW / TH              # tile is wider than tall: scale = frame width
    ob = link(sc, "cam", cam)
    rot = Matrix((r, u, -d)).transposed()
    ob.matrix_world = Matrix.Translation(centre - d * 30) @ rot.to_4x4()
    sc.camera = ob

    back = -d
    for name, vec, energy, colour, angle in (
            ("key", back * .45 - r * .65 + Vector((0, 0, .95)), 2.6, (1.0, .95, .88), 18),
            ("fill", back * .8 + r * .75 + Vector((0, 0, .2)), 0.8, (.85, .9, 1.0), 40),
            ("rim", -back * .7 + r * .35 + Vector((0, 0, .6)), 1.4, (1.0, .97, .93), 10)):
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.angle = energy, colour, math.radians(angle)
        link(sc, name, light).rotation_euler = vec.normalized().to_track_quat("Z", "Y").to_euler()
    world = bpy.data.worlds.new("studio")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (.72, .68, .64, 1)
    bg.inputs["Strength"].default_value = .55

    me = bpy.data.meshes.new("floor")
    s = 20.0
    me.from_pydata([(-s, -s, -.0005), (s, -s, -.0005), (s, s, -.0005), (-s, s, -.0005)], [], [(0, 1, 2, 3)])
    link(sc, "floor", me).is_shadow_catcher = True


def wire_material(src):
    mat = src.copy()
    nt = mat.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    surf = out.inputs["Surface"].links[0].from_socket
    wire = nt.nodes.new("ShaderNodeWireframe")
    wire.use_pixel_size = True
    wire.inputs["Size"].default_value = 1.1
    clay = nt.nodes.new("ShaderNodeBsdfDiffuse")
    clay.inputs["Color"].default_value = (.55, .52, .5, 1)
    soften = nt.nodes.new("ShaderNodeMixShader")
    soften.inputs["Fac"].default_value = .42
    nt.links.new(surf, soften.inputs[1])
    nt.links.new(clay.outputs[0], soften.inputs[2])
    ink = nt.nodes.new("ShaderNodeEmission")
    ink.inputs["Color"].default_value = (.012, .008, .008, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(wire.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(soften.outputs[0], mix.inputs[1])
    nt.links.new(ink.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def read_pixels(path):
    img = bpy.data.images.load(path)
    w, h = img.size
    buf = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(buf)
    bpy.data.images.remove(img)
    return buf.reshape(h, w, 4)[::-1].copy()            # top-down


def render_tiles(asset):
    """Returns (tiles[(lod_index, row)] -> RGBA, triangle counts)."""
    sc = new_scene(TW, TH, SAMPLES, True)
    sc.render.film_transparent = True
    studio(sc, asset)
    groups, counts = [], []
    for lod in NAMES:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "exports", "batch_c", f"{asset[0]}_{lod}.glb"))
        objs = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
        for o in objs:
            o.data.calc_loop_triangles()
            o.hide_render = True
        groups.append(objs)
        counts.append(sum(len(o.data.loop_triangles) for o in objs))
    tiles, wired = {}, {}
    for row in (0, 1):
        for i, objs in enumerate(groups):
            for o in objs:
                o.hide_render = False
                if row:
                    for slot in o.material_slots:
                        src = slot.material
                        if src.name not in wired:
                            wired[src.name] = wire_material(src)
                        slot.material = wired[src.name]
            sc.render.filepath = os.path.join(TMP, f"{asset[0]}_{i}_{row}.png")
            bpy.ops.render.render(write_still=True)
            tiles[(i, row)] = read_pixels(sc.render.filepath)
            for o in objs:
                o.hide_render = True
    return tiles, counts


def rect(canvas, x0, y0, x1, y1, hexs):
    canvas[y0:y1, x0:x1, :3] = rgb(hexs)


def compose(asset, tiles, counts):
    aid, _, _, target, _, _ = asset
    canvas = np.ones((H, W, 4), np.float32)
    rect(canvas, 0, 0, W, H, "1E1514")
    for (i, row), t in tiles.items():
        top, bot = (("EFE5D6", "D6C9B8"), ("CDC3B6", "BBB0A3"))[row]
        g = np.linspace(0, 1, TH, dtype=np.float32)[:, None, None]
        bg = rgb(top) * (1 - g) + rgb(bot) * g
        a = t[..., 3:4]
        x, y = i * TW, HEAD + row * TH
        canvas[y:y + TH, x:x + TW, :3] = t[..., :3] * a + bg * (1 - a)
    rect(canvas, 0, 0, W, 86, "8B1E14")
    rect(canvas, 0, 86, W, 91, "F5B841")
    for i in range(4):
        rect(canvas, i * TW + 50, 98, i * TW + TW - 50, 133, "F5B841")
    for i in range(1, 4):
        rect(canvas, i * TW - 1, HEAD, i * TW + 1, H, "F5B841")
    rect(canvas, 0, HEAD + TH - 1, W, HEAD + TH + 2, "F5B841")

    base = os.path.join(TMP, f"{aid}_canvas.png")
    new_scene(W, H, 8, False)                           # fresh scene for the 2D overlay
    img = bpy.data.images.new("canvas", W, H, alpha=True)
    img.pixels.foreach_set(canvas[::-1].ravel())
    img.filepath_raw, img.file_format = base, "PNG"
    img.save()
    sc = bpy.context.scene
    sc.cycles.pixel_filter_type = "BOX"                 # 1:1 texel to pixel
    sc.cycles.filter_width = 1.0

    def emission(name, colour=None, image=None):
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        if image:
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image, tex.interpolation = image, "Closest"
            nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        else:
            em.inputs["Color"].default_value = lin(colour)
        return mat

    me = bpy.data.meshes.new("sheet")                   # 1 scene unit = 100 px
    me.from_pydata([(-9.6, -5.4, 0), (9.6, -5.4, 0), (9.6, 5.4, 0), (-9.6, 5.4, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[k].uv = c
    me.materials.append(emission("sheet", image=bpy.data.images.load(base)))
    link(sc, "sheet", me)

    def text(body, x, y, size, colour, align="CENTER"):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = body, size / 100, align, "CENTER"
        cu.materials.append(emission("ink", colour=colour))
        link(sc, "t", cu).location = (x / 100 - 9.6, 5.4 - y / 100, .02)

    text(aid, 28, 44, 50, "FFF8EE", "LEFT")
    text(f"{target[0]} × {target[1]} × {target[2]} studs  (W × D × H)", W - 28, 30, 30, "F5B841", "RIGHT")
    text("Cycles · Batch C", W - 28, 64, 20, "FFD9CC", "RIGHT")
    names = dict(VL="Very Low", L="Low", M="Medium", H="High")
    for i, lod in enumerate(NAMES):
        text(f"{lod}  ·  {names[lod]}  ·  {counts[i]:,} tris", i * TW + TW / 2, 115, 22, "1E1514")
    text("SOLID", 12, HEAD + 18, 17, "8B1E14", "LEFT")
    text("WIREFRAME", 12, HEAD + TH + 18, 17, "8B1E14", "LEFT")
    cam = bpy.data.cameras.new("cam")
    cam.type, cam.ortho_scale = "ORTHO", W / 100
    ob = link(sc, "cam", cam)
    ob.location = (0, 0, 10)
    sc.camera = ob
    sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = os.path.join(OUT, f"{aid}_4LOD_1080p.png")
    bpy.ops.render.render(write_still=True)


def main():
    want = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    for asset in R.ASSETS:
        if want and not any(asset[0].startswith(s) for s in want):
            continue
        tiles, counts = render_tiles(asset)
        compose(asset, tiles, counts)
        print("[sheet]", asset[0], counts, flush=True)


if __name__ == "__main__":
    main()
