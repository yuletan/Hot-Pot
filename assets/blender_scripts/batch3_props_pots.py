"""APPROVAL GATE B — BATCH 3: Individual 5 Hot Pot Vessels, Supply Crates, Delivery Robot, Carts, Bear Plushie & Table Props.

Run headless via:
    blender --background --python assets/blender_scripts/batch3_props_pots.py -- [--export-only]

Every single vessel and prop (12 standalone assets) is built centered at origin (resting at Z=0),
strictly < 20,000 tris, watertight manifold with outward normals and Ctrl+A applied.
With --export / --export-only, exports individual GLBs under `assets/exports/batch3/<AssetName>.glb`.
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


def prop_mats(mats: dict) -> dict:
    mats["broth_bone"] = make_material("M_BrothBone", "#F6E4BE", roughness=0.18)
    mats["broth_mala"] = make_material("M_BrothMala", "#C82012", roughness=0.16, emission_strength=0.4)
    mats["broth_tomato"] = make_material("M_BrothTomato", "#EB5B24", roughness=0.18)
    mats["broth_mushroom"] = make_material("M_BrothMushroom", "#7A4C2A", roughness=0.22)
    mats["butter_bear"] = make_material("M_ButterBear", "#FFD55A", roughness=0.28)
    mats["bear_fur"] = make_material("M_BearFur", "#9B6238", roughness=0.82)
    mats["robot_white"] = make_material("M_RobotWhite", "#F2F5F8", roughness=0.22)
    mats["cake_icing"] = make_material("M_CakeIcing", "#FFF4E6", roughness=0.45)
    mats["crate_wood"] = make_material("M_CrateWood", "#B88148", roughness=0.72)
    return mats


def build_batch3_props(mats: dict, col) -> list[bpy.types.Object]:
    """Build 12 standalone vessels & props centered at (0,0,0), scaled cleanly for inspection."""
    assets: list[bpy.types.Object] = []

    # 1. Pot_01_Single — Tier 1 Common: Stainless Single Pot (Clear Bone Broth, 1.0x)
    p = []
    p.append(add_cylinder("p1_body", 2.0 * S, 1.45 * S, (0, 0, 0.72 * S), mats["steel"], col, vertices=20, radius_top=2.25 * S))
    p.append(add_cylinder("p1_rim", 2.38 * S, 0.20 * S, (0, 0, 1.42 * S), mats["steel"], col, vertices=20))
    p.append(add_cylinder("p1_broth", 2.08 * S, 0.16 * S, (0, 0, 1.54 * S), mats["broth_bone"], col, vertices=20))
    for side in (-1, 1):
        p.append(add_box(f"p1_hdl_{side}", (0.7 * S, 1.1 * S, 0.35 * S), (side * 2.5 * S, 0, 1.15 * S), mats["charcoal"], col))
    p.append(add_cylinder("p1_sc1", 0.34 * S, 0.14 * S, (-0.65 * S, 0.4 * S, 1.66 * S), mats["vibrant_green"], col, vertices=10))
    p.append(add_cylinder("p1_sc2", 0.30 * S, 0.14 * S, (0.7 * S, -0.35 * S, 1.66 * S), mats["vibrant_green"], col, vertices=10))
    p.append(add_uv_sphere("p1_jujube", 0.32 * S, (0.15 * S, 0.68 * S, 1.68 * S), mats["lacquer_red"], col, segments=10, ring_count=7))
    assets.append(join_objects(p, "Pot_01_Single", col))

    # 2. Pot_02_YinYang — Tier 2 Rare: Copper Yin-Yang Dual Pot (Mala Red & Creamy Bone Broth, 2.5x)
    p = []
    p.append(add_cylinder("p2_body", 2.1 * S, 1.55 * S, (0, 0, 0.78 * S), mats["copper"], col, vertices=24, radius_top=2.35 * S))
    p.append(add_cylinder("p2_rim", 2.50 * S, 0.22 * S, (0, 0, 1.52 * S), mats["imperial_gold"], col, vertices=24))
    # True half-and-half contrasting broths (Creamy Bone right half, Spicy Red Mala left half)
    p.append(add_cylinder("p2_broth_bone", 2.18 * S, 0.16 * S, (0, 0, 1.65 * S), mats["broth_bone"], col, vertices=24))
    for k in range(5):
        ang = math.radians(110 + k * 35)
        lx, ly = math.cos(ang) * 1.05 * S, math.sin(ang) * 1.05 * S
        p.append(add_cylinder(f"p2_mala_seg_{k}", 0.92 * S, 0.19 * S, (lx, ly, 1.67 * S), mats["broth_mala"], col, vertices=14))
    p.append(add_cylinder("p2_mala_centerL", 1.02 * S, 0.19 * S, (-0.75 * S, 0.35 * S, 1.67 * S), mats["broth_mala"], col, vertices=16))
    p.append(add_cylinder("p2_bone_lobe", 0.96 * S, 0.21 * S, (0.45 * S, -0.55 * S, 1.68 * S), mats["broth_bone"], col, vertices=16))
    # Distinct S-curve stainless steel Yin-Yang divider wall rising cleanly above both broths
    p.append(add_box("p2_div1", (0.24 * S, 1.55 * S, 0.44 * S), (-0.28 * S, -1.15 * S, 1.82 * S), mats["steel"], col, rotation=(0, 0, math.radians(-26))))
    p.append(add_box("p2_div2", (0.24 * S, 1.45 * S, 0.44 * S), (0.0, 0.0, 1.82 * S), mats["steel"], col, rotation=(0, 0, math.radians(38))))
    p.append(add_box("p2_div3", (0.24 * S, 1.55 * S, 0.44 * S), (0.28 * S, 1.15 * S, 1.82 * S), mats["steel"], col, rotation=(0, 0, math.radians(-26))))
    # Chili garnish in Mala side, scallions in Bone side
    p.append(add_uv_sphere("p2_chili", 0.28 * S, (-1.15 * S, 0.55 * S, 1.84 * S), mats["lacquer_bright"], col, segments=8, ring_count=6, scale=(1.6, 0.7, 0.6)))
    p.append(add_cylinder("p2_scallion", 0.30 * S, 0.14 * S, (1.15 * S, -0.45 * S, 1.84 * S), mats["vibrant_green"], col, vertices=10))
    for side in (-1, 1):
        p.append(add_box(f"p2_hdl_{side}", (0.75 * S, 1.2 * S, 0.4 * S), (side * 2.68 * S, 0, 1.2 * S), mats["imperial_gold"], col))
    assets.append(join_objects(p, "Pot_02_YinYang", col))

    # 3. Pot_03_QuadGrid — Tier 3 Epic: Square Bronze 4-Flavor Quad-Grid Pot (6.0x)
    p = []
    p.append(add_box("p3_body", (4.4 * S, 4.4 * S, 1.55 * S), (0, 0, 0.78 * S), mats["copper"], col, bevel=0.08))
    p.append(add_box("p3_rim", (4.72 * S, 4.72 * S, 0.22 * S), (0, 0, 1.55 * S), mats["imperial_gold"], col))
    # 4 Vivid Broth Quadrants clearly above the rim cap + steel + divider
    p.append(add_box("p3_q1", (1.92 * S, 1.92 * S, 0.18 * S), (-1.04 * S, 1.04 * S, 1.70 * S), mats["broth_mala"], col))
    p.append(add_box("p3_q2", (1.92 * S, 1.92 * S, 0.18 * S), (1.04 * S, 1.04 * S, 1.70 * S), mats["broth_tomato"], col))
    p.append(add_box("p3_q3", (1.92 * S, 1.92 * S, 0.18 * S), (-1.04 * S, -1.04 * S, 1.70 * S), mats["broth_mushroom"], col))
    p.append(add_box("p3_q4", (1.92 * S, 1.92 * S, 0.18 * S), (1.04 * S, -1.04 * S, 1.70 * S), mats["broth_bone"], col))
    p.append(add_box("p3_crossX", (4.35 * S, 0.24 * S, 0.36 * S), (0, 0, 1.80 * S), mats["steel"], col))
    p.append(add_box("p3_crossY", (0.24 * S, 4.35 * S, 0.36 * S), (0, 0, 1.80 * S), mats["steel"], col))
    for side in (-1, 1):
        p.append(add_box(f"p3_hdl_{side}", (0.7 * S, 1.6 * S, 0.38 * S), (side * 2.6 * S, 0, 1.25 * S), mats["imperial_gold"], col))
    assets.append(join_objects(p, "Pot_03_QuadGrid", col))

    # 4. Pot_04_NineGridButterBear — Tier 4 Legendary: 9-Grid Chongqing Copper Pot w/ Melting Butter Bear (18.0x)
    p = []
    p.append(add_cylinder("p4_body", 2.35 * S, 1.65 * S, (0, 0, 0.82 * S), mats["lacquer_red"], col, vertices=24, radius_top=2.6 * S))
    p.append(add_cylinder("p4_rim", 2.82 * S, 0.22 * S, (0, 0, 1.65 * S), mats["imperial_gold"], col, vertices=24))
    p.append(add_cylinder("p4_mala", 2.50 * S, 0.18 * S, (0, 0, 1.78 * S), mats["broth_mala"], col, vertices=24))
    # 9-Grid brass lattice bars (#) rising cleanly above red Mala broth
    for off in (-0.82 * S, 0.82 * S):
        p.append(add_box(f"p4_gx_{off:.1f}", (4.65 * S, 0.18 * S, 0.34 * S), (0, off, 1.92 * S), mats["imperial_gold"], col))
        p.append(add_box(f"p4_gy_{off:.1f}", (0.18 * S, 4.65 * S, 0.34 * S), (off, 0, 1.92 * S), mats["imperial_gold"], col))
    # Cute Melting Golden Butter Bear sitting in center grid!
    p.append(add_uv_sphere("p4_bear_body", 0.65 * S, (0, 0, 2.12 * S), mats["butter_bear"], col, segments=12, ring_count=8, scale=(1.0, 0.9, 1.05)))
    p.append(add_uv_sphere("p4_bear_head", 0.56 * S, (0, 0, 2.92 * S), mats["butter_bear"], col, segments=12, ring_count=8))
    p.append(add_uv_sphere("p4_bear_earL", 0.22 * S, (-0.42 * S, 0, 3.34 * S), mats["butter_bear"], col, segments=8, ring_count=6))
    p.append(add_uv_sphere("p4_bear_earR", 0.22 * S, (0.42 * S, 0, 3.34 * S), mats["butter_bear"], col, segments=8, ring_count=6))
    p.append(add_uv_sphere("p4_bear_eyeL", 0.08 * S, (-0.2 * S, -0.48 * S, 3.02 * S), mats["charcoal"], col, segments=8, ring_count=6))
    p.append(add_uv_sphere("p4_bear_eyeR", 0.08 * S, (0.2 * S, -0.48 * S, 3.02 * S), mats["charcoal"], col, segments=8, ring_count=6))
    assets.append(join_objects(p, "Pot_04_NineGridButterBear", col))

    # 5. Pot_05_RoyalDragonBanquet — Tier 5 Mythic: Open Imperial Broth Bowl + Sculpted Twin Gold Dragons & Pearl Arch (50.0x)
    p = []
    p.append(add_cylinder("p5_ped", 2.0 * S, 0.7 * S, (0, 0, 0.35 * S), mats["imperial_gold"], col, vertices=20, radius_top=1.6 * S))
    p.append(add_cylinder("p5_body", 2.55 * S, 1.85 * S, (0, 0, 1.52 * S), mats["imperial_gold"], col, vertices=24, radius_top=2.95 * S))
    p.append(add_cylinder("p5_gem_band", 2.84 * S, 0.48 * S, (0, 0, 1.52 * S), mats["lacquer_red"], col, vertices=24))
    p.append(add_cylinder("p5_rim", 3.12 * S, 0.24 * S, (0, 0, 2.46 * S), mats["gold_glow"], col, vertices=24))
    # Wide unobstructed simmering Mala + Golden Fish Maw broth cleanly visible from top and 3/4!
    p.append(add_cylinder("p5_broth", 2.82 * S, 0.20 * S, (0, 0, 2.60 * S), mats["broth_mala"], col, vertices=24))
    p.append(add_cylinder("p5_broth_gold", 1.35 * S, 0.24 * S, (0, 0, 2.64 * S), mats["broth_bone"], col, vertices=20))
    p.append(add_cylinder("p5_inner_ring", 1.44 * S, 0.34 * S, (0, 0, 2.74 * S), mats["imperial_gold"], col, vertices=20))
    # Sculpted Twin Imperial Dragons arching over the rim toward a central flaming Dragon Pearl!
    for side in (-1, 1):
        p.append(add_cylinder(f"p5_drg_tail_{side}", 0.42 * S, 1.6 * S, (side * 2.95 * S, 0, 1.85 * S), mats["imperial_gold"], col, vertices=10, rotation=(0, side * math.radians(-18), 0)))
        p.append(add_cylinder(f"p5_drg_neck_{side}", 0.44 * S, 1.8 * S, (side * 2.75 * S, 0, 3.25 * S), mats["gold_glow"], col, vertices=10, rotation=(0, side * math.radians(28), 0)))
        p.append(add_uv_sphere(f"p5_drg_head_{side}", 0.62 * S, (side * 2.15 * S, 0, 4.15 * S), mats["gold_glow"], col, segments=12, ring_count=8, scale=(1.35, 0.82, 0.85)))
        p.append(add_box(f"p5_drg_snout_{side}", (0.75 * S, 0.55 * S, 0.42 * S), (side * 1.45 * S, 0, 4.10 * S), mats["imperial_gold"], col))
        p.append(add_cylinder(f"p5_drg_horn1_{side}", 0.12 * S, 0.75 * S, (side * 2.45 * S, 0.28 * S, 4.72 * S), mats["lacquer_bright"], col, vertices=8, radius_top=0.03 * S, rotation=(0, side * math.radians(-25), 0)))
        p.append(add_cylinder(f"p5_drg_horn2_{side}", 0.12 * S, 0.75 * S, (side * 2.45 * S, -0.28 * S, 4.72 * S), mats["lacquer_bright"], col, vertices=8, radius_top=0.03 * S, rotation=(0, side * math.radians(-25), 0)))
        p.append(add_uv_sphere(f"p5_drg_gem_{side}", 0.35 * S, (0, side * 2.78 * S, 1.55 * S), mats["lacquer_bright"], col, segments=10, ring_count=7))
    # Central Imperial Dragon Pearl suspended between the twin dragon snouts
    p.append(add_box("p5_arch_bar", (2.6 * S, 0.22 * S, 0.22 * S), (0, 0, 4.12 * S), mats["imperial_gold"], col))
    p.append(add_uv_sphere("p5_pearl", 0.52 * S, (0, 0, 4.25 * S), mats["lantern_glow"], col, segments=12, ring_count=8))
    assets.append(join_objects(p, "Pot_05_RoyalDragonBanquet", col))

    # 6. Prop_SupplyCrate_Std — Rear Dock Wooden Ingredient Crate on Pallet (+10..+10T counter sits above)
    p = []
    p.append(add_box("sc_pallet", (3.8 * S, 3.8 * S, 0.45 * S), (0, 0, 0.22 * S), mats["wood_dark"], col))
    p.append(add_box("sc_box", (3.2 * S, 3.2 * S, 2.8 * S), (0, 0, 1.85 * S), mats["crate_wood"], col, bevel=0.05))
    # Red corner framing slats & imperial cargo seal
    p.append(add_box("sc_band1", (3.32 * S, 0.45 * S, 2.9 * S), (0, 0, 1.85 * S), mats["lacquer_red"], col))
    p.append(add_box("sc_band2", (0.45 * S, 3.32 * S, 2.9 * S), (0, 0, 1.85 * S), mats["lacquer_red"], col))
    p.append(add_box("sc_tag", (1.2 * S, 3.36 * S, 0.9 * S), (0, 0, 1.85 * S), mats["warm_cream"], col))
    assets.append(join_objects(p, "Prop_SupplyCrate_Std", col))

    # 7. Prop_SupplyCrate_Gold2x — Periodic Glowing Golden Parcel with bold embossed 3D "2X" badge!
    p = []
    p.append(add_box("gc_box", (3.4 * S, 3.4 * S, 3.1 * S), (0, 0, 1.55 * S), mats["gold_glow"], col, bevel=0.08))
    p.append(add_box("gc_rib1", (3.55 * S, 0.55 * S, 3.22 * S), (0, 0, 1.55 * S), mats["lacquer_bright"], col))
    p.append(add_box("gc_rib2", (0.55 * S, 3.55 * S, 3.22 * S), (0, 0, 1.55 * S), mats["lacquer_bright"], col))
    # Bold embossed 3D "2X" plaque on Front (-Y) and Back (+Y) faces
    for face_y in (-1.74 * S, 1.74 * S):
        p.append(add_box(f"gc_plaque_{face_y:.1f}", (2.4 * S, 0.24 * S, 1.55 * S), (0, face_y, 1.55 * S), mats["lacquer_dark"], col))
        # Numeral "2" (left side)
        p.append(add_box(f"gc_2t_{face_y:.1f}", (0.78 * S, 0.34 * S, 0.20 * S), (-0.52 * S, face_y, 2.02 * S), mats["pad_green"], col))
        p.append(add_box(f"gc_2m_{face_y:.1f}", (0.78 * S, 0.34 * S, 0.20 * S), (-0.52 * S, face_y, 1.55 * S), mats["pad_green"], col))
        p.append(add_box(f"gc_2b_{face_y:.1f}", (0.78 * S, 0.34 * S, 0.20 * S), (-0.52 * S, face_y, 1.08 * S), mats["pad_green"], col))
        p.append(add_box(f"gc_2r_{face_y:.1f}", (0.20 * S, 0.34 * S, 0.52 * S), (-0.22 * S, face_y, 1.78 * S), mats["pad_green"], col))
        p.append(add_box(f"gc_2l_{face_y:.1f}", (0.20 * S, 0.34 * S, 0.52 * S), (-0.82 * S, face_y, 1.32 * S), mats["pad_green"], col))
        # Letter "X" (right side)
        p.append(add_box(f"gc_x1_{face_y:.1f}", (0.22 * S, 0.34 * S, 1.12 * S), (0.55 * S, face_y, 1.55 * S), mats["pad_green"], col, rotation=(0, math.radians(34), 0)))
        p.append(add_box(f"gc_x2_{face_y:.1f}", (0.22 * S, 0.34 * S, 1.12 * S), (0.55 * S, face_y, 1.55 * S), mats["pad_green"], col, rotation=(0, math.radians(-34), 0)))
    # Festive bow on top
    for side in (-1, 1):
        p.append(add_uv_sphere(f"gc_bow_{side}", 0.65 * S, (side * 0.75 * S, 0, 3.45 * S), mats["lacquer_bright"], col, segments=10, ring_count=7, scale=(1.2, 0.75, 0.85)))
    p.append(add_uv_sphere("gc_knot", 0.42 * S, (0, 0, 3.45 * S), mats["pad_green"], col, segments=10, ring_count=7))
    assets.append(join_objects(p, "Prop_SupplyCrate_Gold2x", col))

    # 8. Prop_DeliveryRobot — Autonomous Haidilao-Style Multi-Tier Cat/Panda Delivery Robot
    p = []
    p.append(add_cylinder("rb_base", 1.8 * S, 0.9 * S, (0, 0, 0.45 * S), mats["charcoal"], col, vertices=18))
    p.append(add_cylinder("rb_ring", 1.86 * S, 0.22 * S, (0, 0, 0.75 * S), mats["orbital_cyan"], col, vertices=18))
    p.append(add_box("rb_spine", (0.9 * S, 1.8 * S, 4.8 * S), (0.9 * S, 0, 3.1 * S), mats["robot_white"], col, bevel=0.06))
    # 3 Illuminated Food Serving Trays
    for tz in (1.7 * S, 3.0 * S, 4.3 * S):
        p.append(add_box(f"rb_tray_{tz:.1f}", (2.6 * S, 2.2 * S, 0.25 * S), (-0.1 * S, 0, tz), mats["lacquer_red"], col, bevel=0.03))
    # Cute Robot Head with glowing cyan screen face & golden cat ears
    p.append(add_box("rb_head", (1.6 * S, 2.2 * S, 1.5 * S), (0.2 * S, 0, 5.8 * S), mats["robot_white"], col, bevel=0.08))
    p.append(add_box("rb_face", (0.25 * S, 1.75 * S, 1.05 * S), (-0.58 * S, 0, 5.8 * S), mats["orbital_cyan"], col))
    for side in (-1, 1):
        p.append(add_cylinder(f"rb_ear_{side}", 0.35 * S, 0.65 * S, (0.2 * S, side * 0.75 * S, 6.7 * S), mats["imperial_gold"], col, vertices=8, radius_top=0.05 * S))
    assets.append(join_objects(p, "Prop_DeliveryRobot", col))

    # 9. Prop_RollingCart — 3-Tier Luxury Lacquer & Gold Dim Sum / Hot Pot Rolling Trolley (zero gaps!)
    p = []
    for sx in (-1.7 * S, 1.7 * S):
        for sy in (-1.1 * S, 1.1 * S):
            p.append(add_cylinder(f"rc_whl_{sx:.1f}_{sy:.1f}", 0.32 * S, 0.28 * S, (sx, sy, 0.32 * S), mats["charcoal"], col, vertices=10, rotation=(math.radians(90), 0, 0)))
            p.append(add_cylinder(f"rc_post_{sx:.1f}_{sy:.1f}", 0.16 * S, 3.95 * S, (sx, sy, 2.25 * S), mats["imperial_gold"], col, vertices=8))
    for tz in (0.95 * S, 2.35 * S, 3.75 * S):
        p.append(add_box(f"rc_shelf_{tz:.1f}", (3.8 * S, 2.5 * S, 0.25 * S), (0, 0, tz), mats["lacquer_red"], col))
    # Connect push handle solidly to both rear corner posts
    for sy in (-1.1 * S, 1.1 * S):
        p.append(add_box(f"rc_hstrut_{sy:.1f}", (0.55 * S, 0.20 * S, 0.20 * S), (-1.9 * S, sy, 4.15 * S), mats["imperial_gold"], col))
    p.append(add_cylinder("rc_handle", 0.14 * S, 2.4 * S, (-2.12 * S, 0, 4.15 * S), mats["imperial_gold"], col, vertices=8, rotation=(math.radians(90), 0, 0)))
    # Stacked luxury platter dome on top shelf
    p.append(add_uv_sphere("rc_dome", 0.95 * S, (0.2 * S, 0, 4.1 * S), mats["steel"], col, segments=14, ring_count=8, scale=(1.0, 1.0, 0.65)))
    assets.append(join_objects(p, "Prop_RollingCart", col))

    # 10. Prop_CompanionBearPlushie — Adorable Seated Haidilao Companion Bear Plushie w/ Red Bowtie
    p = []
    p.append(add_uv_sphere("bp_torso", 1.15 * S, (0, 0, 1.25 * S), mats["bear_fur"], col, segments=14, ring_count=10, scale=(1.0, 0.88, 1.1)))
    p.append(add_uv_sphere("bp_belly", 0.78 * S, (0, -0.58 * S, 1.2 * S), mats["warm_cream"], col, segments=12, ring_count=8, scale=(0.95, 0.6, 1.0)))
    p.append(add_uv_sphere("bp_head", 1.05 * S, (0, 0, 2.85 * S), mats["bear_fur"], col, segments=14, ring_count=10))
    p.append(add_uv_sphere("bp_snout", 0.45 * S, (0, -0.88 * S, 2.62 * S), mats["warm_cream"], col, segments=10, ring_count=8, scale=(1.1, 0.8, 0.85)))
    p.append(add_uv_sphere("bp_nose", 0.16 * S, (0, -1.22 * S, 2.72 * S), mats["charcoal"], col, segments=8, ring_count=6))
    for side in (-1, 1):
        p.append(add_uv_sphere(f"bp_ear_{side}", 0.42 * S, (side * 0.82 * S, 0, 3.68 * S), mats["bear_fur"], col, segments=10, ring_count=8))
        p.append(add_uv_sphere(f"bp_eye_{side}", 0.14 * S, (side * 0.36 * S, -0.92 * S, 3.05 * S), mats["charcoal"], col, segments=8, ring_count=6))
        p.append(add_uv_sphere(f"bp_arm_{side}", 0.48 * S, (side * 1.15 * S, -0.2 * S, 1.75 * S), mats["bear_fur"], col, segments=10, ring_count=8, scale=(0.8, 1.0, 1.3)))
        p.append(add_uv_sphere(f"bp_leg_{side}", 0.56 * S, (side * 0.72 * S, -0.82 * S, 0.52 * S), mats["bear_fur"], col, segments=10, ring_count=8, scale=(0.9, 1.3, 0.85)))
        # Lacquer red bowtie
        p.append(add_box(f"bp_bow_{side}", (0.52 * S, 0.25 * S, 0.42 * S), (side * 0.34 * S, -0.96 * S, 2.08 * S), mats["lacquer_bright"], col, rotation=(0, side * math.radians(15), 0)))
    p.append(add_uv_sphere("bp_knot", 0.18 * S, (0, -1.04 * S, 2.08 * S), mats["imperial_gold"], col, segments=8, ring_count=6))
    assets.append(join_objects(p, "Prop_CompanionBearPlushie", col))

    # 11. Prop_BirthdayCake — Festive 2-Tier Birthday Swarm Cake w/ Glowing Sparkler Candle (1.5x Hype!)
    p = []
    p.append(add_cylinder("ck_plate", 2.1 * S, 0.25 * S, (0, 0, 0.12 * S), mats["imperial_gold"], col, vertices=20))
    p.append(add_cylinder("ck_tier1", 1.75 * S, 1.2 * S, (0, 0, 0.85 * S), mats["cake_icing"], col, vertices=20))
    p.append(add_cylinder("ck_drip1", 1.8 * S, 0.35 * S, (0, 0, 1.3 * S), mats["lacquer_bright"], col, vertices=20))
    p.append(add_cylinder("ck_tier2", 1.2 * S, 1.0 * S, (0, 0, 1.95 * S), mats["cake_icing"], col, vertices=18))
    p.append(add_cylinder("ck_candle", 0.18 * S, 0.95 * S, (0, 0, 2.9 * S), mats["imperial_gold"], col, vertices=10))
    p.append(add_uv_sphere("ck_flame", 0.32 * S, (0, 0, 3.65 * S), mats["lantern_glow"], col, segments=10, ring_count=8, scale=(0.75, 0.75, 1.4)))
    assets.append(join_objects(p, "Prop_BirthdayCake", col))

    # 12. Prop_CondimentSet — Table Props Cluster (Sauce Bowls, Chopsticks, Brass Broth Teapot & Slotted Ladle)
    p = []
    p.append(add_box("cs_tray", (4.2 * S, 2.8 * S, 0.22 * S), (0, 0, 0.11 * S), mats["wood_dark"], col, bevel=0.03))
    # Brass broth refill teapot on left
    p.append(add_uv_sphere("cs_pot", 0.92 * S, (-1.05 * S, 0.15 * S, 1.05 * S), mats["copper"], col, segments=14, ring_count=10, scale=(1.0, 1.0, 0.88)))
    p.append(add_cylinder("cs_spout", 0.18 * S, 1.15 * S, (-1.9 * S, 0.15 * S, 1.35 * S), mats["imperial_gold"], col, vertices=8, rotation=(0, math.radians(-52), 0)))
    # Two red lacquer dipping sauce bowls on right
    for by in (-0.65 * S, 0.65 * S):
        p.append(add_cylinder(f"cs_bowl_{by:.1f}", 0.58 * S, 0.55 * S, (0.95 * S, by, 0.5 * S), mats["lacquer_red"], col, vertices=14, radius_top=0.68 * S))
        p.append(add_cylinder(f"cs_sauce_{by:.1f}", 0.56 * S, 0.1 * S, (0.95 * S, by, 0.74 * S), mats["broth_mala"], col, vertices=14))
    # Pair of golden chopsticks resting beside bowls
    p.append(add_cylinder("cs_ch1", 0.06 * S, 2.2 * S, (0.05 * S, -0.85 * S, 0.32 * S), mats["imperial_gold"], col, vertices=6, rotation=(0, math.radians(90), 0)))
    p.append(add_cylinder("cs_ch2", 0.06 * S, 2.2 * S, (0.05 * S, -0.62 * S, 0.32 * S), mats["imperial_gold"], col, vertices=6, rotation=(0, math.radians(90), 0)))
    assets.append(join_objects(p, "Prop_CondimentSet", col))

    return assets


def main() -> int:
    do_export = "--export" in sys.argv or "--export-only" in sys.argv
    export_only = "--export-only" in sys.argv

    reset_scene()
    mats = prop_mats(build_standard_materials())
    col = get_or_create_collection("Batch3_PotsAndProps")
    assets = build_batch3_props(mats, col)

    audit = audit_scene_meshes(max_tris_per_object=20000)

    if do_export:
        from blender_common import center_origin_to_base
        export_dir = REPO_ROOT / "assets" / "exports" / "batch3"
        export_dir.mkdir(parents=True, exist_ok=True)
        for obj in assets:
            center_origin_to_base(obj)
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            bpy.ops.export_scene.gltf(
                filepath=str(export_dir / f"{obj.name}.glb"),
                export_format="GLB",
                use_selection=True,
                export_yup=True,
                export_apply=True,
                export_materials="EXPORT",
            )
        print(f"Exported {len(assets)} individual Batch 3 GLBs to {export_dir}")

    render_dir = REPO_ROOT / "assets" / "renders" / "batch3"
    render_dir.mkdir(parents=True, exist_ok=True)
    (render_dir / "batch3_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    if not export_only:
        # Arrange all 12 vessels & props neatly on a 4x3 studio showroom grid
        spacing_x = 9.0 * S
        spacing_y = 9.0 * S
        rig_col = get_or_create_collection("_RenderRig")
        add_box("StudioFloor", (50 * S, 38 * S, 0.4 * S), (0, 0, -0.25 * S), mats["stone_dark"], rig_col)
        for idx, obj in enumerate(assets):
            r = idx // 4
            c = idx % 4
            gx = (c - 1.5) * spacing_x
            gy = (1.0 - r) * spacing_y
            obj.location = Vector((gx, gy, 0.0))
            add_cylinder(f"Pedestal_{idx}", 3.7 * S, 0.16 * S, (gx, gy, -0.04 * S), mats["stone_light"], rig_col, vertices=24)

        cameras = [
            ("front_3q", (0.0, -34 * S, 20 * S), 36.0),
            ("iso", (26 * S, -28 * S, 22 * S), 36.0),
            ("closeup_pots", (-6 * S, -16 * S, 18 * S), 36.0),
        ]
        render_multi_angle_views(
            out_dir=render_dir,
            prefix="batch3",
            target=(0.0, 0.0, 1.8 * S),
            cameras=cameras,
            width=1120,
            height=700,
            samples=20,
        )

    print(f"Batch 3 Pots & Props complete: {len(audit['objects'])} assets, {audit['total_tris']:,} total tris, {len(audit['over_budget'])} over budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
