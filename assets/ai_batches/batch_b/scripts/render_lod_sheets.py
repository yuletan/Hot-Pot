"""One sheet per asset: VL | L | M | H, lit 3/4 view above, wireframe below. Default 854x480.
  python scripts/render_lod_sheets.py [--height 1080] [AssetID ...]   (run audit_batch_b.py first; needs Pillow)"""
import sys, json, math, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from build_batch_b import ASSETS, LODS
from hpkit import STUD

GLB = HERE.parent / "exports" / "batch_b"
OUT = HERE.parent / "renders" / "batch_b"
HEIGHT = 480
if "--height" in sys.argv:
    k = sys.argv.index("--height"); HEIGHT = int(sys.argv[k+1]); del sys.argv[k:k+2]
S = HEIGHT / 1080
WIDTH = round(HEIGHT * 16 / 9 / 2) * 2                  # 854 at 480p, 1920 at 1080p
COLS = [round(i * WIDTH / 4) for i in range(5)]
TILE_W = max(b - a for a, b in zip(COLS, COLS[1:]))
HEAD, ROW = round(110 * S), round(480 * S)
px = lambda v: max(1, round(v * S))
RED, GOLD, CREAM = (139, 30, 20), (245, 184, 65), (255, 248, 238)

def font(size, bold=True):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/{name}", size)
    except OSError:
        return ImageFont.load_default(size)

def wire_material(src):
    base = src.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value
    m = bpy.data.materials.new(src.name + "_wire"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    wire = nt.nodes.new("ShaderNodeWireframe"); wire.use_pixel_size = True; wire.inputs["Size"].default_value = 0.85 if HEIGHT >= 1080 else 0.6
    mix = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = Vector((.15, -.5, .85)).normalized()
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = -0.2; ramp.inputs["From Max"].default_value = 1.0
    ramp.inputs["To Min"].default_value = 0.45; ramp.inputs["To Max"].default_value = 1.0
    tint = nt.nodes.new("ShaderNodeVectorMath"); tint.operation = 'SCALE'
    tint.inputs[0].default_value = [base[i]*.45 + .42 for i in range(3)]
    fill = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(geo.outputs["Normal"], dot.inputs[0])
    nt.links.new(dot.outputs["Value"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], tint.inputs["Scale"])
    nt.links.new(tint.outputs["Vector"], fill.inputs["Color"])
    line = nt.nodes.new("ShaderNodeEmission"); line.inputs["Color"].default_value = (.012, .008, .007, 1)
    nt.links.new(wire.outputs[0], mix.inputs[0])
    nt.links.new(fill.outputs[0], mix.inputs[1])
    nt.links.new(line.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m

VIEWS = {"Station_BianLianStage": (20, 13)}   # azimuth, elevation; lower so the roof doesn't hide the sun

def setup(target, points, angles=(34, 29)):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.08
    sc.render.resolution_x, sc.render.resolution_y = TILE_W, ROW
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (.80, .80, .84, 1); bg.inputs["Strength"].default_value = .34
    for name, rot, power, soft in (("key", (48, 0, -15), 1.75, 25), ("fill", (62, 0, 72), .6, 40), ("rim", (-50, 0, 25), .7, 20)):
        light = bpy.data.lights.new(name, 'SUN'); light.energy = power; light.angle = math.radians(soft)
        ob = bpy.data.objects.new(name, light); sc.collection.objects.link(ob)
        ob.rotation_euler = [math.radians(a) for a in rot]
    W, D, H = (v * STUD for v in target)
    bpy.ops.mesh.primitive_plane_add(size=max(W, D, H) * 8, location=(0, 0, -0.0005))
    bpy.context.object.is_shadow_catcher = True
    bpy.context.object.name = "catcher"
    az, el = (math.radians(a) for a in angles)
    view = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))   # model -> camera
    right = Vector((0, 0, 1)).cross(view).normalized(); up = view.cross(right).normalized()
    xs, ys = [c.dot(right) for c in points], [c.dot(up) for c in points]     # tight fit to the H mesh
    scale = max(max(xs)-min(xs), max(ys)-min(ys)) * 1.13
    centre = right * (max(xs)+min(xs))/2 + up * ((max(ys)+min(ys))/2 + scale*.035)
    cam = bpy.data.cameras.new("cam"); cam.type = 'ORTHO'; cam.ortho_scale = scale
    ob = bpy.data.objects.new("cam", cam); sc.collection.objects.link(ob); sc.camera = ob
    ob.location = centre + view * scale * 4
    ob.rotation_euler = view.to_track_quat('Z', 'Y').to_euler()

def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    return Image.open(path).convert("RGBA")

def backdrop():
    col = Image.new("RGB", (1, ROW))
    for y in range(ROW):
        t = y / (ROW-1)
        col.putpixel((0, y), tuple(int(a + (b-a)*t) for a, b in zip((222, 216, 206), (188, 179, 167))))
    return col.resize((TILE_W, ROW)).convert("RGBA")

def badge(draw, x, y, text):
    f = font(max(11, px(24)))
    w = draw.textlength(text, font=f)
    draw.rounded_rectangle((x, y, x+w+px(28), y+max(16, px(38))), radius=px(10), fill=RED, outline=GOLD, width=max(1, px(2)))
    draw.text((x+px(14), y+max(16, px(38))/2), text, font=f, fill=CREAM, anchor="lm")

def sheet(asset, rows):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    groups = []
    for lod in LODS:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(GLB / f"{asset}_{lod}.glb"))
        groups.append([o for o in bpy.data.objects if o not in before and o.type == 'MESH'])
    for m in bpy.data.materials:        # preview only: less glare, so palette colours read true
        b = m.node_tree.nodes.get("Principled BSDF")
        if b and b.inputs["Metallic"].default_value < .5:
            b.inputs["Specular IOR Level"].default_value = 0.18
    bpy.context.view_layer.update()
    setup(ASSETS[asset], [o.matrix_world @ v.co for o in groups[-1] for v in o.data.vertices], VIEWS.get(asset, (34, 29)))
    for g in groups:
        for o in g:
            o.hide_render = True
    img = Image.new("RGBA", (WIDTH, HEIGHT), (*RED, 255))
    top2 = HEAD + ROW
    cycles = bpy.context.scene.cycles
    with tempfile.TemporaryDirectory() as tmp:
        for i, (lod, objs) in enumerate(zip(LODS, groups)):
            for o in objs:
                o.hide_render = False
            cycles.use_denoising, cycles.samples = True, 8
            solid = render(Path(tmp) / f"s{i}.png")
            for o in objs:
                for slot in o.material_slots:
                    slot.material = wire_material(slot.material)
            cycles.use_denoising, cycles.samples = False, 8          # keeps the lines crisp
            bpy.data.objects["catcher"].hide_render = True
            wire = render(Path(tmp) / f"w{i}.png")
            bpy.data.objects["catcher"].hide_render = False
            for o in objs:
                o.hide_render = True
            img.alpha_composite(Image.alpha_composite(backdrop(), solid), (COLS[i], HEAD))
            img.alpha_composite(Image.alpha_composite(backdrop(), wire), (COLS[i], top2))
    d = ImageDraw.Draw(img)
    d.rectangle((0, HEAD-px(6), WIDTH, HEAD-1), fill=GOLD)
    d.rectangle((0, top2+ROW, WIDTH, HEIGHT), fill=RED); d.line((0, top2+ROW, WIDTH, top2+ROW), fill=GOLD)
    d.line((0, top2, WIDTH, top2), fill=GOLD, width=max(1, px(3)))
    for x in COLS[1:4]:
        d.line((x, HEAD, x, top2+ROW), fill=GOLD, width=max(1, px(3)))
    mid = (HEAD - px(6)) / 2
    d.text((px(32), mid), asset, font=font(px(48)), fill=GOLD, anchor="lm")
    w, dp, h = ASSETS[asset]
    d.text((WIDTH - px(32), mid), f"{w} × {dp} × {h} studs (W × D × H)", font=font(px(34)), fill=CREAM, anchor="rm")
    for i, lod in enumerate(LODS):
        r = rows[(asset, lod)]
        badge(d, COLS[i]+px(14), HEAD+px(12), f"{lod} · {r['triangles']:,} tris")
        badge(d, COLS[i]+px(14), top2+px(12), f"{lod} wire · {r['mesh_count']} meshes")
    img.convert("RGB").save(OUT / f"{asset}_4LOD_{HEIGHT}p.png", optimize=True)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads((GLB / "manifest.json").read_text())
    rows = {(r["asset_id"], r["lod"]): r for r in data["assets"]}
    for asset in (sys.argv[1:] or ASSETS):
        sheet(asset, rows)
        print("SHEET", asset, flush=True)
