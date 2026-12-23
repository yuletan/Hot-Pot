"""Render one 1920x1080 four-LOD comparison sheet per asset from the exported GLBs.

Run:  python render_lod_sheets.py [out_dir] [AssetID ...]   (needs bpy + Pillow)
Existing sheets are skipped, so an interrupted run can simply be started again
(delete renders/batch_a to redo everything).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from hp_registry import ASSETS

LODS = ["VL", "L", "M", "H"]
NAMES = {"VL": "Very Low", "L": "Low", "M": "Medium", "H": "High"}
W, H, HEAD, TOP, BOT, COL = 1920, 1080, 108, 648, 324, 480
SOLID = (COL, 592)
WIRE = (COL, 300)
BG, RED, GOLD, CREAM = (26, 19, 18), (139, 30, 20), (245, 184, 65), (255, 248, 238)


def font(size, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else ""),
              "C:/Windows/Fonts/%s.ttf" % ("arialbd" if bold else "arial")):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def lin(c):
    return tuple(((v / 255) / 12.92 if v <= 10 else (((v / 255) + 0.055) / 1.055) ** 2.4) for v in c) + (1.0,)


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    cy = sc.cycles
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 3, 2, 2
    cy.transmission_bounces, cy.transparent_max_bounces = 2, 6
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.use_light_tree = False
    world = bpy.data.worlds.new("studio")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.82, 0.76, 0.74, 1)
    bg.inputs[1].default_value = 0.5
    for name, energy, colour, az, el in (("key", 2.5, (1.0, 0.94, 0.86), -30, 48),
                                         ("fill", 0.7, (0.85, 0.9, 1.0), 65, 20),
                                         ("rim", 1.4, (1.0, 0.82, 0.62), 160, 40)):
        light = bpy.data.lights.new(name, "SUN")
        light.energy, light.color, light.angle = energy, colour, 0.25
        ob = bpy.data.objects.new(name, light)
        sc.collection.objects.link(ob)
        ob.rotation_euler = direction(az, el).to_track_quat("Z", "Y").to_euler()
    cam = bpy.data.cameras.new("cam")
    cam.type, cam.sensor_fit = "ORTHO", "HORIZONTAL"
    cam_ob = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(cam_ob)
    sc.camera = cam_ob
    mesh = bpy.data.meshes.new("floor")
    s = 40.0
    mesh.from_pydata([(-s, -s, -0.002), (s, -s, -0.002), (s, s, -0.002), (-s, s, -0.002)], [], [(0, 1, 2, 3)])
    floor = bpy.data.objects.new("floor", mesh)
    floor.is_shadow_catcher = True
    sc.collection.objects.link(floor)
    wire = bpy.data.materials.new("wire")
    wire.use_nodes = True
    nt = wire.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    fill, line = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeEmission")
    fill.inputs[0].default_value = lin((58, 38, 34))
    line.inputs[0].default_value = lin((255, 216, 115))
    wf = nt.nodes.new("ShaderNodeWireframe")
    wf.use_pixel_size = True
    wf.inputs["Size"].default_value = 1.15
    nt.links.new(wf.outputs[0], mix.inputs[0])
    nt.links.new(fill.outputs[0], mix.inputs[1])
    nt.links.new(line.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return sc, cam_ob, floor, wire


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def frame(cam, points, view, size, margin=1.1):
    d = direction(*view)
    rot = d.to_track_quat("Z", "Y")
    right, up = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
    xs, ys = [p.dot(right) for p in points], [p.dot(up) for p in points]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    centre = sum(points, Vector()) / len(points)
    target = centre + right * (cx - centre.dot(right)) + up * (cy - centre.dot(up))
    cam.location = target + d * 60
    cam.rotation_euler = rot.to_euler()
    cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * size[0] / size[1]) * margin
    cam.data.clip_end = 400


def shoot(sc, path, size, samples, denoise, scale=1):
    sc.render.resolution_x, sc.render.resolution_y = size[0] * scale, size[1] * scale
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.cycles.use_denoising = denoise
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    im = Image.open(path).convert("RGBA")
    return im.resize(size, Image.LANCZOS) if scale != 1 else im


def sheet(asset_id, target, view, out):
    exp = os.path.join(out, "exports", "batch_a")
    sc, cam, floor, wire = setup()
    groups, tris, pts = {}, {}, []
    for lod in LODS:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(exp, "%s_%s.glb" % (asset_id, lod)))
        obs = [o for o in bpy.data.objects if o not in before]
        groups[lod] = obs
        tris[lod] = 0
        for o in obs:
            if o.type == "MESH":
                o.data.calc_loop_triangles()
                tris[lod] += len(o.data.loop_triangles)
    bpy.context.view_layer.update()
    for obs in groups.values():
        for o in obs:
            if o.type == "MESH":
                pts += [o.matrix_world @ v.co for v in o.data.vertices]
    dims = [(max(p[i] for p in pts) - min(p[i] for p in pts)) / 0.28 for i in range(3)]
    tmp = os.path.join(out, "_tmp")
    os.makedirs(tmp, exist_ok=True)
    solid, wires = {}, {}
    for lod in LODS:
        for k, obs in groups.items():
            for o in obs:
                o.hide_render = k != lod
        floor.hide_render = False
        bpy.context.view_layer.material_override = None
        frame(cam, pts, view, SOLID)
        solid[lod] = shoot(sc, os.path.join(tmp, "s.png"), SOLID, 8, True)
        floor.hide_render = True
        bpy.context.view_layer.material_override = wire
        frame(cam, pts, view, WIRE, 1.08)
        wires[lod] = shoot(sc, os.path.join(tmp, "w.png"), WIRE, 6, False, scale=2)

    im = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, HEAD), fill=RED)
    d.rectangle((0, HEAD - 6, W, HEAD), fill=GOLD)
    d.text((36, 51), asset_id, font=font(46), fill=CREAM, anchor="lm")
    shown = [t if t is not None else round(dims[i], 2) for i, t in enumerate(target)]
    label = "W %s  ×  D %s  ×  H %s studs" % tuple("%g" % v for v in shown)
    d.text((W - 36, 40 if target[2] is None else 51), label, font=font(30), fill=GOLD, anchor="rm")
    if target[2] is None:
        d.text((W - 36, 76), "14-stud rise; banisters stand above the landing", font=font(19, False),
               fill=CREAM, anchor="rm")
    for i, lod in enumerate(LODS):
        x = i * COL
        im.alpha_composite(solid[lod], (x, HEAD + TOP - SOLID[1]))
        im.alpha_composite(wires[lod], (x, H - WIRE[1]))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((x + 24, HEAD + 12, x + COL - 24, HEAD + 56), radius=10, fill=RED,
                            outline=GOLD, width=2)
        d.text((x + 44, HEAD + 34), lod, font=font(28), fill=GOLD, anchor="lm")
        d.text((x + 108, HEAD + 35), NAMES[lod], font=font(17, False), fill=CREAM, anchor="lm")
        d.text((x + COL - 44, HEAD + 34), "{:,} tris".format(tris[lod]), font=font(26), fill=CREAM,
               anchor="rm")
        d.text((x + 14, HEAD + TOP + 16), "%s wireframe" % lod, font=font(15), fill=(190, 160, 120),
               anchor="lm")
    for i in range(1, 4):
        d.line((i * COL, HEAD + 4, i * COL, H), fill=(78, 56, 50), width=2)
    d.line((0, HEAD + TOP, W, HEAD + TOP), fill=GOLD, width=2)
    dest = os.path.join(out, "renders", "batch_a", asset_id + "_4LOD_1080p.png")
    im.convert("RGB").save(dest, optimize=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = argv[0] if argv else os.path.dirname(os.path.abspath(__file__))
    only = set(argv[1:])
    os.makedirs(os.path.join(out, "renders", "batch_a"), exist_ok=True)
    for asset_id, target, _builder, view in ASSETS:
        if only and asset_id not in only:
            continue
        if not only and os.path.exists(os.path.join(out, "renders", "batch_a", asset_id + "_4LOD_1080p.png")):
            continue
        sheet(asset_id, target, view, out)
        print("RENDERED", asset_id, flush=True)
