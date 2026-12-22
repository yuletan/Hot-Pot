"""Headless Blender side-by-side studio renderer: Primary (Ours) vs. Audit AI Comparison Models.

Renders crisp 3/4 isometric studio portraits of all 12 Individual Furniture pieces and all 12 Hot Pot
Vessels & Props from BOTH `assets/exports/{furniture,batch3}/` (Primary) and `assets/exports/audit_comparison/`
(Audit AI), then stitches 4 labeled side-by-side comparison PNG sheets via Pillow.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "assets" / "renders" / "comparison"
TMP_DIR = OUT_DIR / "tiles"

FURNITURE_IDS = [
    "Furn_StarterTable",
    "Furn_DiningStool",
    "Furn_RedVelvetBooth",
    "Furn_CashierCounter",
    "Furn_KitchenPassRange",
    "Furn_DIYSauceBar",
    "Furn_NailSalonStation",
    "Furn_BianLianStage",
    "Furn_IntakeConveyor",
    "Furn_PrivateVIPTable",
    "Furn_LazySusanBanquet",
    "Furn_GoldElevatorCab",
]

POTS_PROPS_IDS = [
    "Pot_01_Single",
    "Pot_02_YinYang",
    "Pot_03_QuadGrid",
    "Pot_04_NineGridButterBear",
    "Pot_05_RoyalDragonBanquet",
    "Prop_SupplyCrate_Std",
    "Prop_SupplyCrate_Gold2x",
    "Prop_DeliveryRobot",
    "Prop_RollingCart",
    "Prop_CompanionBearPlushie",
    "Prop_BirthdayCake",
    "Prop_CondimentSet",
]


def setup_studio_scene() -> tuple[bpy.types.Object, bpy.types.Object]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.render.resolution_x = 460
    scene.render.resolution_y = 340
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.15

    # Clean neutral warm-charcoal studio world
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.06, 0.05, 0.055, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    # 3-point bright studio sun rig
    for name, energy, col, rot in [
        ("KeySun", 3.6, (1.0, 0.94, 0.86), (48, 12, 36)),
        ("FillSun", 1.7, (0.80, 0.88, 1.0), (54, -18, -130)),
        ("RimSun", 1.1, (1.0, 0.84, 0.62), (34, 0, 165)),
    ]:
        ldata = bpy.data.lights.new(name, type="SUN")
        ldata.energy = energy
        ldata.color = col
        lobj = bpy.data.objects.new(name, ldata)
        lobj.rotation_euler = tuple(math.radians(a) for a in rot)
        scene.collection.objects.link(lobj)

    # Camera + Track Target
    target = bpy.data.objects.new("CamTarget", None)
    scene.collection.objects.link(target)
    cam_data = bpy.data.cameras.new("StudioCam")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("StudioCam", cam_data)
    scene.collection.objects.link(cam_obj)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    scene.camera = cam_obj

    # Subtle matte dark studio pedestal plane at Z = -0.005
    bpy.ops.mesh.primitive_plane_add(size=80.0, location=(0, 0, -0.004))
    floor = bpy.context.active_object
    floor.name = "_StudioFloor"
    fmat = bpy.data.materials.new("M_StudioFloor")
    fmat.use_nodes = True
    fmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.04, 0.035, 0.038, 1.0)
    fmat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
    floor.data.materials.append(fmat)

    return cam_obj, target


def render_glb_tile(glb_path: Path, out_png: Path, cam_obj: bpy.types.Object, target: bpy.types.Object) -> tuple[int, tuple[float, float, float]]:
    # Remove any previously imported objects (keep lights, camera, target, _StudioFloor)
    keep = {"KeySun", "FillSun", "RimSun", "StudioCam", "CamTarget", "_StudioFloor"}
    for obj in list(bpy.data.objects):
        if obj.name not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    bpy.ops.import_scene.gltf(filepath=str(glb_path))

    meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "_StudioFloor"]
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    total_tris = 0
    for m in meshes:
        m.data.calc_loop_triangles()
        total_tris += len(m.data.loop_triangles)
        for corner in m.bound_box:
            wc = m.matrix_world @ Vector(corner)
            mins.x = min(mins.x, wc.x); maxs.x = max(maxs.x, wc.x)
            mins.y = min(mins.y, wc.y); maxs.y = max(maxs.y, wc.y)
            mins.z = min(mins.z, wc.z); maxs.z = max(maxs.z, wc.z)

    center = (mins + maxs) * 0.5
    size = maxs - mins
    diag = max(size.length, 0.25)

    # Crisp 3/4 isometric framing
    target.location = center
    dist = diag * 1.45
    cam_obj.location = center + Vector((dist * 0.68, -dist * 0.78, dist * 0.56))
    cam_obj.data.clip_start = max(0.01, dist * 0.01)
    cam_obj.data.clip_end = max(100.0, dist * 20.0)

    bpy.context.scene.render.filepath = str(out_png)
    bpy.ops.render.render(write_still=True)

    studs = (round(size.x / 0.28, 1), round(size.y / 0.28, 1), round(size.z / 0.28, 1))
    return total_tris, studs


def stitch_sheet(
    title: str,
    subtitle: str,
    rows_data: list[tuple[str, Path, int, tuple[float, float, float], Path, int, tuple[float, float, float]]],
    out_path: Path,
) -> None:
    from PIL import Image, ImageDraw, ImageFont

    def load_font(size: int, bold: bool = False):
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
        for c in candidates:
            if os.path.exists(c):
                return ImageFont.truetype(c, size)
        return ImageFont.load_default()

    f_title = load_font(30, bold=True)
    f_sub = load_font(17, bold=False)
    f_hdr = load_font(20, bold=True)
    f_label = load_font(16, bold=True)
    f_meta = load_font(13, bold=False)

    # Layout: 2 asset pairs per row (4 image tiles across x 3 rows = 6 asset pairs per sheet)
    tile_w, tile_h = 460, 340
    pair_gap = 10
    card_pad = 14
    card_w = tile_w * 2 + pair_gap + card_pad * 2
    card_h = tile_h + 68 + card_pad * 2
    margin = 26
    col_gap = 24
    row_gap = 22
    header_h = 98

    cols = 2
    nrows = math.ceil(len(rows_data) / cols)
    W = margin * 2 + cols * card_w + (cols - 1) * col_gap
    H = header_h + margin + nrows * card_h + (nrows - 1) * row_gap + margin

    canvas = Image.new("RGB", (W, H), (24, 17, 16))
    draw = ImageDraw.Draw(canvas)

    # Imperial Red header band
    draw.rectangle([0, 0, W, header_h], fill=(139, 30, 20))
    draw.rectangle([0, header_h - 4, W, header_h], fill=(245, 184, 65))
    draw.text((margin, 16), title, fill=(255, 248, 238), font=f_title)
    draw.text((margin, 56), subtitle, fill=(245, 212, 140), font=f_sub)

    for idx, (asset_id, p_img, p_tris, p_st, a_img, a_tris, a_st) in enumerate(rows_data):
        r = idx // cols
        c = idx % cols
        x0 = margin + c * (card_w + col_gap)
        y0 = header_h + margin + r * (card_h + row_gap)

        # Card container
        draw.rounded_rectangle([x0, y0, x0 + card_w, y0 + card_h], radius=14, fill=(38, 27, 26), outline=(245, 184, 65), width=2)
        draw.text((x0 + card_pad, y0 + 10), asset_id, fill=(245, 184, 65), font=f_hdr)

        # Left = OURS (Primary)
        lx = x0 + card_pad
        ty = y0 + 42
        im_p = Image.open(p_img).convert("RGB")
        canvas.paste(im_p, (lx, ty))
        draw.rectangle([lx, ty, lx + tile_w, ty + 28], fill=(139, 30, 20))
        draw.text((lx + 8, ty + 5), f"OURS (Primary) — {p_tris:,} tris", fill=(255, 248, 238), font=f_label)
        draw.text((lx + 6, ty + tile_h + 6), f"Size: {p_st[0]}x{p_st[2]}x{p_st[1]} studs", fill=(205, 190, 180), font=f_meta)

        # Right = AUDIT AI
        rx = lx + tile_w + pair_gap
        im_a = Image.open(a_img).convert("RGB")
        canvas.paste(im_a, (rx, ty))
        draw.rectangle([rx, ty, rx + tile_w, ty + 28], fill=(38, 112, 148))
        draw.text((rx + 8, ty + 5), f"AUDIT AI — {a_tris:,} tris", fill=(255, 248, 238), font=f_label)
        draw.text((rx + 6, ty + tile_h + 6), f"Size: {a_st[0]}x{a_st[2]}x{a_st[1]} studs", fill=(180, 215, 235), font=f_meta)

    canvas.save(out_path, "PNG")
    print(f"Saved comparison sheet: {out_path} ({W}x{H})")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    cam_obj, target = setup_studio_scene()

    def build_rows(asset_ids: list[str], primary_subdir: str):
        rows = []
        for aid in asset_ids:
            p_glb = REPO_ROOT / "assets" / "exports" / primary_subdir / f"{aid}.glb"
            a_glb = REPO_ROOT / "assets" / "exports" / "audit_comparison" / f"{aid}.glb"
            p_png = TMP_DIR / f"{aid}_primary.png"
            a_png = TMP_DIR / f"{aid}_audit.png"
            p_tris, p_st = render_glb_tile(p_glb, p_png, cam_obj, target)
            a_tris, a_st = render_glb_tile(a_glb, a_png, cam_obj, target)
            rows.append((aid, p_png, p_tris, p_st, a_png, a_tris, a_st))
        return rows

    furn_rows = build_rows(FURNITURE_IDS, "furniture")
    pot_rows = build_rows(POTS_PROPS_IDS, "batch3")

    stitch_sheet(
        "INDIVIDUAL FURNITURE COMPARISON (1–6): OURS vs. AUDIT AI",
        "All 12 standalone origin-centered Roblox furniture models rendered in identical 3/4 Cycles lighting (1 stud = 0.28m)",
        furn_rows[:6],
        OUT_DIR / "comparison_01_furniture_1_to_6.png",
    )
    stitch_sheet(
        "INDIVIDUAL FURNITURE COMPARISON (7–12): OURS vs. AUDIT AI",
        "Zone 1B Salon/Stage/Conveyor + Zone 2 VIP/Lazy Susan Banquet + Gold Lantern Express Elevator",
        furn_rows[6:],
        OUT_DIR / "comparison_02_furniture_7_to_12.png",
    )
    stitch_sheet(
        "HOT POT VESSELS & CRATES COMPARISON (1–6): OURS vs. AUDIT AI",
        "All 5 Hot Pot Vessels (incl. upgraded Yin-Yang dual broth & Royal Dragon open-broth twin dragons) + Standard Crate",
        pot_rows[:6],
        OUT_DIR / "comparison_03_pots_and_crate.png",
    )
    stitch_sheet(
        "TABLE PROPS & ROBOT COMPARISON (7–12): OURS vs. AUDIT AI",
        "Gold 2X Crate (3D embossed 2X), Delivery Robot, Rolling Cart, Companion Bear Plushie, Birthday Cake & Condiment Set",
        pot_rows[6:],
        OUT_DIR / "comparison_04_props_and_robot.png",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
