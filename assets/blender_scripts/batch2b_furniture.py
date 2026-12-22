"""APPROVAL GATE B — INDIVIDUAL FURNITURE CATALOG (12 Standalone Assets, Centered at Origin).

Run headless via:
    blender --background --python assets/blender_scripts/batch2b_furniture.py -- [--export-only]

Per user directive: every individual piece of furniture/seating/station is authored as its own
standalone, origin-centered (bottom at Z=0) Roblox-ready mesh (< 20K tris each) BEFORE map placement.
With --export / --export-only, exports BOTH:
  - Individual standalone GLBs under `assets/exports/furniture/<AssetName>.glb` (for Studio & Model Viewer)
  - A combined showcase GLB `assets/exports/furniture/furniture_catalog_all.glb`
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))

from blender_common import (
    STUD as S,
    reset_scene,
    get_or_create_collection,
    build_standard_materials,
    make_material,
    add_box,
    add_cylinder,
    add_uv_sphere,
    join_objects,
    audit_scene_meshes,
    render_multi_angle_views,
)
from batch1_world import build_curved_pagoda_roof


def extra_mats(mats: dict) -> dict:
    mats["floor_marble"] = make_material("M_FloorMarble", "#EFE3D0", roughness=0.22)
    mats["booth_velvet"] = make_material("M_BoothVelvet", "#A81E1E", roughness=0.62)
    mats["glass_warm"] = make_material("M_GlassWarm", "#FFE6B8", roughness=0.10, emission_strength=0.9)
    mats["glass_cyan"] = make_material("M_GlassCyan", "#9AE8FF", roughness=0.08, metallic=0.1)
    mats["conveyor_belt"] = make_material("M_ConveyorBelt", "#2D3036", roughness=0.72)
    mats["pink_salon"] = make_material("M_PinkSalon", "#E88296", roughness=0.42)
    mats["stage_curtain"] = make_material("M_StageCurtain", "#7A1111", roughness=0.68)
    return mats


def build_furniture_catalog(mats: dict, col) -> list[bpy.types.Object]:
    """Build 12 standalone furniture pieces centered cleanly at local origin (resting at Z=0)."""
    assets: list[bpy.types.Object] = []

    # 1. Furn_StarterTable — Square Hot Pot Dining Table with inset induction burner & gold trim
    p = []
    p.append(add_box("t_pedestal", (1.8 * S, 1.8 * S, 2.7 * S), (0, 0, 1.45 * S), mats["wood_dark"], col))
    p.append(add_box("t_foot", (3.2 * S, 3.2 * S, 0.3 * S), (0, 0, 0.15 * S), mats["charcoal"], col))
    p.append(add_box("t_top", (5.4 * S, 5.4 * S, 0.5 * S), (0, 0, 3.05 * S), mats["wood_warm"], col, bevel=0.04))
    p.append(add_box("t_trim", (5.55 * S, 5.55 * S, 0.18 * S), (0, 0, 2.85 * S), mats["imperial_gold"], col))
    p.append(add_cylinder("t_burner", 1.3 * S, 0.18 * S, (0, 0, 3.35 * S), mats["charcoal"], col, vertices=16))
    p.append(add_cylinder("t_coil", 0.95 * S, 0.20 * S, (0, 0, 3.36 * S), mats["lacquer_bright"], col, vertices=16))
    assets.append(join_objects(p, "Furn_StarterTable", col))

    # 2. Furn_DiningStool — Traditional Lacquer Red Chinese Drum Stool with Gold Cushion
    p = []
    p.append(add_cylinder("s_base", 1.0 * S, 0.3 * S, (0, 0, 0.15 * S), mats["wood_dark"], col, vertices=14))
    p.append(add_cylinder("s_body", 1.1 * S, 1.7 * S, (0, 0, 1.15 * S), mats["lacquer_red"], col, vertices=14, radius_top=1.05 * S))
    p.append(add_cylinder("s_ring1", 1.15 * S, 0.18 * S, (0, 0, 0.55 * S), mats["imperial_gold"], col, vertices=14))
    p.append(add_cylinder("s_ring2", 1.15 * S, 0.18 * S, (0, 0, 1.75 * S), mats["imperial_gold"], col, vertices=14))
    p.append(add_cylinder("s_cushion", 1.08 * S, 0.42 * S, (0, 0, 2.15 * S), mats["booth_velvet"], col, vertices=16))
    assets.append(join_objects(p, "Furn_DiningStool", col))

    # 3. Furn_RedVelvetBooth — Double-sided Haidilao Red Velvet Booth + Hot Pot Table + Privacy Lattice
    p = []
    for side in (-1, 1):
        p.append(add_box(f"b_back_{side}", (1.1 * S, 7.2 * S, 4.8 * S), (side * 3.8 * S, 0, 2.4 * S), mats["lacquer_red"], col, bevel=0.04))
        p.append(add_box(f"b_cap_{side}", (1.25 * S, 7.4 * S, 0.35 * S), (side * 3.8 * S, 0, 4.95 * S), mats["imperial_gold"], col))
        p.append(add_box(f"b_seat_{side}", (2.1 * S, 6.8 * S, 1.8 * S), (side * 2.35 * S, 0, 0.9 * S), mats["booth_velvet"], col, bevel=0.05))
        p.append(add_box(f"b_cush_{side}", (0.75 * S, 6.6 * S, 2.2 * S), (side * 3.1 * S, 0, 2.8 * S), mats["booth_velvet"], col, bevel=0.05))
    p.append(add_box("b_tleg", (1.2 * S, 4.6 * S, 2.8 * S), (0, 0, 1.4 * S), mats["imperial_gold"], col))
    p.append(add_box("b_ttop", (3.2 * S, 6.8 * S, 0.5 * S), (0, 0, 3.05 * S), mats["wood_dark"], col, bevel=0.04))
    p.append(add_cylinder("b_burner", 1.15 * S, 0.16 * S, (0, 0, 3.35 * S), mats["charcoal"], col, vertices=16))
    assets.append(join_objects(p, "Furn_RedVelvetBooth", col))

    # 4. Furn_CashierCounter — Unified Level 1 Imperial Cashier Counter + Register + Collect Cash Pad
    p = []
    p.append(add_box("c_desk", (3.8 * S, 8.8 * S, 3.4 * S), (-1.2 * S, 0, 1.7 * S), mats["lacquer_red"], col, bevel=0.04))
    p.append(add_box("c_front_panel", (0.3 * S, 7.6 * S, 2.2 * S), (-3.15 * S, 0, 1.7 * S), mats["imperial_gold"], col))
    p.append(add_box("c_top", (4.3 * S, 9.2 * S, 0.45 * S), (-1.2 * S, 0, 3.6 * S), mats["floor_marble"], col))
    p.append(add_box("c_pos", (1.6 * S, 2.2 * S, 1.5 * S), (-1.2 * S, -1.6 * S, 4.55 * S), mats["charcoal"], col))
    p.append(add_box("c_scr", (0.25 * S, 1.7 * S, 1.0 * S), (-1.9 * S, -1.6 * S, 4.7 * S), mats["orbital_cyan"], col))
    # Glowing Collect Cash Pad tucked behind counter + green cash stacks
    p.append(add_box("c_pad", (3.6 * S, 5.2 * S, 0.3 * S), (3.1 * S, 0, 0.15 * S), mats["pad_green"], col))
    for k in range(3):
        p.append(add_box(f"c_bill_{k}", (1.4 * S, 2.2 * S, 0.55 * S), (3.1 * S, (k - 1) * 1.45 * S, 0.58 * S), mats["vibrant_green"], col))
    assets.append(join_objects(p, "Furn_CashierCounter", col))

    # 5. Furn_KitchenPassRange — Commercial Stainless Steel Wok & Hot Pot Prep Pass + Vent Hood (zero floating gap!)
    p = []
    p.append(add_box("k_counter", (4.2 * S, 11.5 * S, 3.4 * S), (0, 0, 1.7 * S), mats["steel"], col))
    p.append(add_box("k_splash", (0.55 * S, 11.5 * S, 5.2 * S), (1.85 * S, 0, 5.9 * S), mats["steel"], col))
    for ry in (-5.2 * S, 5.2 * S):
        p.append(add_box(f"k_riser_{ry:.1f}", (0.7 * S, 0.7 * S, 5.2 * S), (1.75 * S, ry, 5.9 * S), mats["charcoal"], col))
    p.append(add_box("k_hood", (4.6 * S, 11.5 * S, 2.2 * S), (0.2 * S, 0, 9.0 * S), mats["steel"], col))
    p.append(add_cylinder("k_duct", 1.0 * S, 2.6 * S, (0.6 * S, 0, 11.2 * S), mats["steel"], col, vertices=12))
    for py_st in (-3.4, 0.0, 3.4):
        p.append(add_cylinder(f"k_burner_{py_st}", 1.35 * S, 0.35 * S, (-0.3 * S, py_st * S, 3.55 * S), mats["charcoal"], col, vertices=14))
        p.append(add_cylinder(f"k_stockpot_{py_st}", 1.15 * S, 1.45 * S, (-0.3 * S, py_st * S, 4.4 * S), mats["copper"], col, vertices=14))
    assets.append(join_objects(p, "Furn_KitchenPassRange", col))

    # 6. Furn_DIYSauceBar — Center Island Condiment & Sauce Mixing Bar with Canopy & 8 Sauce Wells
    p = []
    p.append(add_box("sb_base", (7.4 * S, 4.2 * S, 3.2 * S), (0, 0, 1.6 * S), mats["lacquer_red"], col, bevel=0.04))
    p.append(add_box("sb_top", (7.9 * S, 4.6 * S, 0.45 * S), (0, 0, 3.4 * S), mats["floor_marble"], col))
    for r in range(2):
        for c in range(4):
            bx = (c - 1.5) * 1.65 * S
            by = (r - 0.5) * 1.45 * S
            p.append(add_cylinder(f"sb_well_{r}_{c}", 0.56 * S, 0.55 * S, (bx, by, 3.85 * S), mats["steel"], col, vertices=12))
            fill_m = mats["lacquer_bright"] if (r + c) % 2 == 0 else mats["imperial_gold"]
            p.append(add_cylinder(f"sb_fill_{r}_{c}", 0.46 * S, 0.12 * S, (bx, by, 4.1 * S), fill_m, col, vertices=12))
    for px in (-3.1 * S, 3.1 * S):
        p.append(add_cylinder(f"sb_post_{px:.0f}", 0.24 * S, 3.8 * S, (px, 0, 5.5 * S), mats["imperial_gold"], col, vertices=10))
    p.extend(build_curved_pagoda_roof("sb_canopy", (0, 0, 7.4 * S), 8.6 * S, 5.4 * S, 2.2 * S, mats, col))
    assets.append(join_objects(p, "Furn_DIYSauceBar", col))

    # 7. Furn_NailSalonStation — Haidilao Waiting Lounge Manicure Table + Mirror + Plush Stools
    p = []
    p.append(add_box("ns_desk", (6.2 * S, 2.5 * S, 3.0 * S), (0, 0, 1.5 * S), mats["pink_salon"], col, bevel=0.05))
    p.append(add_box("ns_top", (6.6 * S, 2.9 * S, 0.35 * S), (0, 0, 3.18 * S), mats["warm_cream"], col))
    p.append(add_box("ns_mirror_f", (4.8 * S, 0.4 * S, 3.4 * S), (0, -1.0 * S, 5.0 * S), mats["imperial_gold"], col))
    p.append(add_box("ns_mirror_g", (4.2 * S, 0.48 * S, 2.8 * S), (0, -1.0 * S, 5.0 * S), mats["glass_cyan"], col))
    for sx in (-1.8 * S, 1.8 * S):
        p.append(add_cylinder(f"ns_stool_{sx:.0f}", 0.85 * S, 1.9 * S, (sx, 2.4 * S, 0.95 * S), mats["pink_salon"], col, vertices=12))
        p.append(add_cylinder(f"ns_cush_{sx:.0f}", 0.9 * S, 0.32 * S, (sx, 2.4 * S, 2.05 * S), mats["warm_cream"], col, vertices=12))
        # Cute mini nail polish bottle on desk
        p.append(add_cylinder(f"ns_polish_{sx:.0f}", 0.22 * S, 0.55 * S, (sx * 0.5, 0.3 * S, 3.62 * S), mats["lacquer_bright"], col, vertices=8))
    assets.append(join_objects(p, "Furn_NailSalonStation", col))

    # 8. Furn_BianLianStage — Raised Sichuan Opera Face-Changing Stage + Proscenium Arch + Golden Sun
    p = []
    p.append(add_box("st_deck", (11.5 * S, 6.2 * S, 1.8 * S), (0, 0, 0.9 * S), mats["lacquer_dark"], col))
    p.append(add_box("st_trim", (11.8 * S, 6.5 * S, 0.35 * S), (0, 0, 1.9 * S), mats["imperial_gold"], col))
    p.append(add_box("st_steps", (4.2 * S, 1.4 * S, 0.9 * S), (0, -3.7 * S, 0.45 * S), mats["lacquer_red"], col))
    for side in (-1, 1):
        p.append(add_cylinder(f"st_col_{side}", 0.6 * S, 8.5 * S, (side * 5.2 * S, -2.4 * S, 6.1 * S), mats["lacquer_red"], col, vertices=12))
        p.append(add_box(f"st_curt_{side}", (1.7 * S, 0.7 * S, 7.6 * S), (side * 4.1 * S, -2.1 * S, 5.8 * S), mats["stage_curtain"], col))
    p.append(add_box("st_back", (10.6 * S, 0.55 * S, 7.8 * S), (0, 2.7 * S, 5.8 * S), mats["lacquer_red"], col))
    p.append(add_cylinder("st_sun", 2.2 * S, 0.35 * S, (0, 2.35 * S, 6.3 * S), mats["gold_glow"], col, vertices=20, rotation=(math.radians(90), 0, 0)))
    p.extend(build_curved_pagoda_roof("st_roof", (0, 0.2 * S, 10.2 * S), 13.4 * S, 7.6 * S, 2.8 * S, mats, col))
    assets.append(join_objects(p, "Furn_BianLianStage", col))

    # 9. Furn_IntakeConveyor — 100% AFK Automated Rear-Dock-to-Kitchen Supply Conveyor + Scanner Arch
    p = []
    p.append(add_box("cv_frame", (11.5 * S, 3.4 * S, 1.2 * S), (0, 0, 1.3 * S), mats["steel"], col))
    for lx in (-4.8 * S, 0.0, 4.8 * S):
        for ly in (-1.3 * S, 1.3 * S):
            p.append(add_box(f"cv_leg_{lx:.0f}_{ly:.0f}", (0.45 * S, 0.45 * S, 0.9 * S), (lx, ly, 0.45 * S), mats["charcoal"], col))
    p.append(add_box("cv_belt", (11.2 * S, 2.6 * S, 0.32 * S), (0, 0, 2.02 * S), mats["conveyor_belt"], col))
    for rx in range(-5, 6):
        p.append(add_cylinder(f"cv_roll_{rx}", 0.22 * S, 2.75 * S, (rx * S, 0, 2.12 * S), mats["imperial_gold"], col, vertices=10, rotation=(math.radians(90), 0, 0)))
    p.append(add_box("cv_archL", (0.8 * S, 0.55 * S, 3.8 * S), (3.8 * S, -1.7 * S, 3.2 * S), mats["imperial_gold"], col))
    p.append(add_box("cv_archR", (0.8 * S, 0.55 * S, 3.8 * S), (3.8 * S, 1.7 * S, 3.2 * S), mats["imperial_gold"], col))
    p.append(add_box("cv_archT", (1.0 * S, 4.0 * S, 0.85 * S), (3.8 * S, 0, 5.2 * S), mats["pad_green"], col))
    assets.append(join_objects(p, "Furn_IntakeConveyor", col))

    # 10. Furn_PrivateVIPTable — Luxury Round VIP Table + 4 Velvet High-Back Chairs + Carved Privacy Screen
    p = []
    p.append(add_cylinder("vip_ped", 1.5 * S, 2.7 * S, (0, 0, 1.35 * S), mats["imperial_gold"], col, vertices=14))
    p.append(add_cylinder("vip_top", 3.6 * S, 0.55 * S, (0, 0, 2.95 * S), mats["lacquer_red"], col, vertices=20))
    p.append(add_cylinder("vip_rim", 3.72 * S, 0.22 * S, (0, 0, 2.82 * S), mats["imperial_gold"], col, vertices=20))
    p.append(add_cylinder("vip_burn", 1.2 * S, 0.16 * S, (0, 0, 3.28 * S), mats["charcoal"], col, vertices=16))
    for i in range(4):
        ang = math.radians(45 + 90 * i)
        cx, cy = math.cos(ang) * 4.6 * S, math.sin(ang) * 4.6 * S
        p.append(add_box(f"vip_ch_seat_{i}", (1.7 * S, 1.7 * S, 1.8 * S), (cx, cy, 0.9 * S), mats["booth_velvet"], col, rotation=(0, 0, ang)))
        p.append(add_box(f"vip_ch_back_{i}", (0.45 * S, 1.7 * S, 2.2 * S), (math.cos(ang) * 5.25 * S, math.sin(ang) * 5.25 * S, 2.7 * S), mats["lacquer_red"], col, rotation=(0, 0, ang)))
    # Carved wooden VIP folding screen behind table
    p.append(add_box("vip_scr_f", (8.4 * S, 0.5 * S, 6.8 * S), (0, 5.8 * S, 3.4 * S), mats["wood_dark"], col))
    p.append(add_box("vip_scr_g", (7.2 * S, 0.58 * S, 5.2 * S), (0, 5.8 * S, 3.7 * S), mats["glass_warm"], col))
    assets.append(join_objects(p, "Furn_PrivateVIPTable", col))

    # 11. Furn_LazySusanBanquet — Grand 8-Seat Family Banquet Table + Spinning Glass Lazy Susan + 8 Chairs
    p = []
    p.append(add_cylinder("bq_base", 2.4 * S, 2.7 * S, (0, 0, 1.35 * S), mats["imperial_gold"], col, vertices=18))
    p.append(add_cylinder("bq_top", 5.6 * S, 0.6 * S, (0, 0, 2.95 * S), mats["warm_cream"], col, vertices=24))
    p.append(add_cylinder("bq_trim", 5.75 * S, 0.25 * S, (0, 0, 2.82 * S), mats["lacquer_red"], col, vertices=24))
    p.append(add_cylinder("bq_lazy", 3.5 * S, 0.32 * S, (0, 0, 3.42 * S), mats["glass_cyan"], col, vertices=24))
    p.append(add_cylinder("bq_goldring", 3.6 * S, 0.14 * S, (0, 0, 3.38 * S), mats["imperial_gold"], col, vertices=24))
    for i in range(8):
        ang = i * (2 * math.pi / 8)
        cx, cy = math.cos(ang) * 6.9 * S, math.sin(ang) * 6.9 * S
        p.append(add_box(f"bq_ch_{i}", (1.6 * S, 1.6 * S, 1.8 * S), (cx, cy, 0.9 * S), mats["lacquer_red"], col, rotation=(0, 0, ang)))
        p.append(add_box(f"bq_bk_{i}", (0.42 * S, 1.6 * S, 2.3 * S), (math.cos(ang) * 7.55 * S, math.sin(ang) * 7.55 * S, 2.8 * S), mats["imperial_gold"], col, rotation=(0, 0, ang)))
    assets.append(join_objects(p, "Furn_LazySusanBanquet", col))

    # 12. Furn_GoldElevatorCab — Standalone Ornate Gold Lantern Express Elevator Cab
    p = []
    p.append(add_cylinder("el_floor", 3.2 * S, 0.6 * S, (0, 0, 0.3 * S), mats["lacquer_red"], col, vertices=16))
    p.append(add_cylinder("el_glass", 2.9 * S, 7.4 * S, (0, 0, 4.3 * S), mats["glass_warm"], col, vertices=16))
    for i in range(6):
        ang = i * (2 * math.pi / 6)
        p.append(add_cylinder(f"el_rib_{i}", 0.25 * S, 7.8 * S, (math.cos(ang) * 3.05 * S, math.sin(ang) * 3.05 * S, 4.3 * S), mats["imperial_gold"], col, vertices=8))
    p.extend(build_curved_pagoda_roof("el_crown", (0, 0, 8.1 * S), 7.8 * S, 7.8 * S, 2.8 * S, mats, col))
    assets.append(join_objects(p, "Furn_GoldElevatorCab", col))

    return assets


def main() -> int:
    do_export = "--export" in sys.argv or "--export-only" in sys.argv
    export_only = "--export-only" in sys.argv

    reset_scene()
    mats = extra_mats(build_standard_materials())
    col = get_or_create_collection("Batch2B_IndividualFurniture")
    assets = build_furniture_catalog(mats, col)

    # Audit every individual furniture asset BEFORE arranging for turntable showcase
    audit = audit_scene_meshes(max_tris_per_object=20000)

    # Export individual standalone centered-at-origin GLBs if approved & requested!
    if do_export:
        from blender_common import center_origin_to_base
        export_dir = REPO_ROOT / "assets" / "exports" / "furniture"
        export_dir.mkdir(parents=True, exist_ok=True)
        for obj in assets:
            center_origin_to_base(obj)
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            out_glb = export_dir / f"{obj.name}.glb"
            bpy.ops.export_scene.gltf(
                filepath=str(out_glb),
                export_format="GLB",
                use_selection=True,
                export_yup=True,
                export_apply=True,
                export_materials="EXPORT",
            )
        print(f"Exported {len(assets)} individual furniture GLBs to {export_dir}")

    render_dir = REPO_ROOT / "assets" / "renders" / "batch2b_furniture"
    render_dir.mkdir(parents=True, exist_ok=True)
    (render_dir / "batch2b_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    if not export_only:
        # Arrange all 12 furniture assets neatly on a 4x3 studio showroom grid for visual inspection
        spacing_x = 18.0 * S
        spacing_y = 18.0 * S
        rig_col = get_or_create_collection("_RenderRig")
        # Studio floor plinths (not exported)
        add_box("StudioFloor", (96 * S, 76 * S, 0.5 * S), (0, 0, -0.35 * S), mats["stone_dark"], rig_col)
        for idx, obj in enumerate(assets):
            r = idx // 4
            c = idx % 4
            gx = (c - 1.5) * spacing_x
            gy = (1.0 - r) * spacing_y
            obj.location = Vector((gx, gy, 0.0))
            add_cylinder(f"Pedestal_{idx}", 7.4 * S, 0.2 * S, (gx, gy, -0.05 * S), mats["stone_light"], rig_col, vertices=24)

        cameras = [
            ("front_3q", (0.0, -76 * S, 42 * S), 34.0),
            ("iso", (56 * S, -64 * S, 48 * S), 34.0),
            ("top_closeup", (-48 * S, -48 * S, 52 * S), 36.0),
        ]
        render_multi_angle_views(
            out_dir=render_dir,
            prefix="batch2b",
            target=(0.0, 0.0, 4.0 * S),
            cameras=cameras,
            width=1120,
            height=700,
            samples=20,
        )

    print(f"Batch 2B Individual Furniture complete: {len(audit['objects'])} assets, {audit['total_tris']:,} total tris, {len(audit['over_budget'])} over budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
