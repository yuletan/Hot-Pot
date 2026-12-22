"""APPROVAL GATE B — BATCH 4: 13 Standalone Supplier Vehicles (Lv 1 Walker -> Lv 13 Cosmic Spaceship).

Run headless via:
    blender --background --python assets/blender_scripts/batch4_vehicles.py -- [--export-only]

Matches GDD §3A 13-Tier Supplier Delivery Vehicle Ladder (10x supply quantity per tier: 10 -> 10T):
  Road (Lv 1-7):  01 Walker Hand-Cart, 02 Delivery Bicycle, 03 Delivery Car, 04 Small Truck,
                  05 Refrigerated Truck, 06 Container Truck, 07 18-Wheeler Rig
  Canal (Lv 8-10): 08 River Boat, 09 Big Cargo Trawler, 10 Ocean Container Ship
  Air (Lv 11-12): 11 Cargo Prop Plane, 12 Heavy Air-Freighter
  Orbital (Lv 13): 13 Cosmic Spaceship

Every vehicle is built centered at origin (resting at Z=0, facing +Y), watertight manifold,
strictly < 20,000 tris, Ctrl+A applied. With --export-only, exports 13 standalone GLBs under
`assets/exports/batch4/Veh_XX_*.glb`.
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


def veh_mats(mats: dict) -> dict:
    mats["tire"] = make_material("M_Tire", "#1E1D1F", roughness=0.88)
    mats["glass_cab"] = make_material("M_GlassCab", "#79D4F5", roughness=0.08, metallic=0.15)
    mats["truck_white"] = make_material("M_TruckWhite", "#F4F1EA", roughness=0.35)
    mats["fridge_cyan"] = make_material("M_FridgeCyan", "#C5F2FF", roughness=0.28)
    mats["ship_navy"] = make_material("M_ShipNavy", "#1F3A52", roughness=0.45)
    mats["ship_orange"] = make_material("M_ShipOrange", "#D9561C", roughness=0.42)
    mats["plane_silver"] = make_material("M_PlaneSilver", "#DCE3EB", roughness=0.24, metallic=0.65)
    mats["cosmic_hull"] = make_material("M_CosmicHull", "#2A1F42", roughness=0.20, metallic=0.75)
    return mats


def add_wheel_pair(parts, prefix, y_pos, track_half, radius, width, mats, col):
    for sx in (-1, 1):
        parts.append(
            add_cylinder(
                f"{prefix}_whl_{sx}_{y_pos:.1f}",
                radius,
                width,
                (sx * track_half, y_pos, radius),
                mats["tire"],
                col,
                vertices=14,
                rotation=(0.0, math.radians(90), 0.0),
            )
        )
        parts.append(
            add_cylinder(
                f"{prefix}_hub_{sx}_{y_pos:.1f}",
                radius * 0.52,
                width * 1.08,
                (sx * track_half, y_pos, radius),
                mats["imperial_gold"],
                col,
                vertices=10,
                rotation=(0.0, math.radians(90), 0.0),
            )
        )


def build_batch4_vehicles(mats: dict, col) -> list[bpy.types.Object]:
    assets: list[bpy.types.Object] = []

    # 1. Veh_01_WalkerCart (Lv 1 — +10 Supplies): Hand-pushed wooden ingredient dolly + stacked spice crate
    p = []
    add_wheel_pair(p, "v1", 0.2 * S, 1.05 * S, 0.42 * S, 0.25 * S, mats, col)
    p.append(add_box("v1_bed", (2.0 * S, 2.6 * S, 0.25 * S), (0, 0.2 * S, 0.6 * S), mats["wood_warm"], col))
    p.append(add_box("v1_crate", (1.6 * S, 1.8 * S, 1.45 * S), (0, 0.35 * S, 1.45 * S), mats["wood_bamboo"], col, bevel=0.04))
    p.append(add_box("v1_strap", (1.68 * S, 0.35 * S, 1.5 * S), (0, 0.35 * S, 1.45 * S), mats["lacquer_red"], col))
    for sx in (-0.8 * S, 0.8 * S):
        p.append(add_cylinder(f"v1_bar_{sx:.1f}", 0.1 * S, 2.1 * S, (sx, -1.2 * S, 1.55 * S), mats["charcoal"], col, vertices=8, rotation=(math.radians(38), 0, 0)))
    p.append(add_cylinder("v1_grip", 0.12 * S, 1.7 * S, (0, -1.85 * S, 2.35 * S), mats["lacquer_red"], col, vertices=8, rotation=(0, math.radians(90), 0)))
    assets.append(join_objects(p, "Veh_01_WalkerCart", col))

    # 2. Veh_02_Bicycle (Lv 2 — +100 Supplies): Red Chinese Cargo Delivery Bike w/ insulated rear box
    p = []
    for wy in (-1.5 * S, 1.5 * S):
        p.append(add_cylinder(f"v2_w_{wy:.1f}", 0.72 * S, 0.26 * S, (0, wy, 0.72 * S), mats["tire"], col, vertices=14, rotation=(0, math.radians(90), 0)))
        p.append(add_cylinder(f"v2_h_{wy:.1f}", 0.35 * S, 0.30 * S, (0, wy, 0.72 * S), mats["steel"], col, vertices=10, rotation=(0, math.radians(90), 0)))
    p.append(add_box("v2_frame", (0.28 * S, 3.0 * S, 0.32 * S), (0, 0, 1.35 * S), mats["lacquer_bright"], col))
    p.append(add_cylinder("v2_fork", 0.14 * S, 1.9 * S, (0, 1.35 * S, 1.75 * S), mats["lacquer_bright"], col, vertices=8, rotation=(math.radians(-14), 0, 0)))
    p.append(add_cylinder("v2_hbar", 0.12 * S, 1.9 * S, (0, 1.15 * S, 2.65 * S), mats["charcoal"], col, vertices=8, rotation=(0, math.radians(90), 0)))
    p.append(add_box("v2_seat", (0.65 * S, 0.9 * S, 0.3 * S), (0, -0.35 * S, 1.95 * S), mats["charcoal"], col))
    p.append(add_box("v2_cargo", (1.65 * S, 1.65 * S, 1.55 * S), (0, -1.45 * S, 2.25 * S), mats["lacquer_red"], col, bevel=0.05))
    p.append(add_box("v2_lid", (1.75 * S, 1.75 * S, 0.25 * S), (0, -1.45 * S, 3.08 * S), mats["imperial_gold"], col))
    assets.append(join_objects(p, "Veh_02_Bicycle", col))

    # 3. Veh_03_Car (Lv 3 — +1K Supplies): Cute Stylized Lacquer Red Hot Pot Delivery Hatchback
    p = []
    add_wheel_pair(p, "v3f", 1.8 * S, 1.9 * S, 0.68 * S, 0.45 * S, mats, col)
    add_wheel_pair(p, "v3r", -1.8 * S, 1.9 * S, 0.68 * S, 0.45 * S, mats, col)
    p.append(add_box("v3_body", (3.8 * S, 6.2 * S, 1.45 * S), (0, 0, 1.35 * S), mats["lacquer_red"], col, bevel=0.08))
    p.append(add_box("v3_cab", (3.3 * S, 3.4 * S, 1.35 * S), (0, -0.35 * S, 2.65 * S), mats["warm_cream"], col, bevel=0.06))
    p.append(add_box("v3_wind", (3.1 * S, 3.52 * S, 0.95 * S), (0, -0.35 * S, 2.68 * S), mats["glass_cab"], col))
    # Roof hot pot delivery sign topper
    p.append(add_cylinder("v3_sign", 0.85 * S, 0.65 * S, (0, -0.35 * S, 3.65 * S), mats["gold_glow"], col, vertices=14))
    for sx in (-1.2 * S, 1.2 * S):
        p.append(add_uv_sphere(f"v3_hl_{sx:.1f}", 0.28 * S, (sx, 3.12 * S, 1.45 * S), mats["lantern_glow"], col, segments=8, ring_count=6))
    assets.append(join_objects(p, "Veh_03_Car", col))

    # 4. Veh_04_SmallTruck (Lv 4 — +10K Supplies, Zone 1B Checkpoint): Kei-style Box Delivery Truck
    p = []
    add_wheel_pair(p, "v4f", 2.2 * S, 2.1 * S, 0.78 * S, 0.52 * S, mats, col)
    add_wheel_pair(p, "v4r", -2.1 * S, 2.1 * S, 0.78 * S, 0.52 * S, mats, col)
    p.append(add_box("v4_chas", (4.0 * S, 7.6 * S, 0.65 * S), (0, 0, 1.05 * S), mats["charcoal"], col))
    p.append(add_box("v4_cab", (3.8 * S, 2.5 * S, 2.7 * S), (0, 2.4 * S, 2.65 * S), mats["lacquer_red"], col, bevel=0.06))
    p.append(add_box("v4_wind", (3.4 * S, 0.35 * S, 1.2 * S), (0, 3.55 * S, 3.05 * S), mats["glass_cab"], col))
    p.append(add_box("v4_cargo", (4.2 * S, 4.9 * S, 3.5 * S), (0, -1.4 * S, 3.1 * S), mats["truck_white"], col, bevel=0.05))
    p.append(add_box("v4_stripe", (4.3 * S, 4.95 * S, 0.7 * S), (0, -1.4 * S, 3.1 * S), mats["imperial_gold"], col))
    assets.append(join_objects(p, "Veh_04_SmallTruck", col))

    # 5. Veh_05_RefrigeratedTruck (Lv 5 — +100K Supplies): Chilled Wagyu & Seafood Reefer Truck w/ Roof Cooling Unit
    p = []
    add_wheel_pair(p, "v5f", 2.8 * S, 2.25 * S, 0.85 * S, 0.55 * S, mats, col)
    add_wheel_pair(p, "v5r", -2.6 * S, 2.25 * S, 0.85 * S, 0.55 * S, mats, col)
    p.append(add_box("v5_chas", (4.3 * S, 9.0 * S, 0.7 * S), (0, 0, 1.15 * S), mats["charcoal"], col))
    p.append(add_box("v5_cab", (4.1 * S, 2.7 * S, 3.0 * S), (0, 3.0 * S, 2.95 * S), mats["truck_white"], col, bevel=0.06))
    p.append(add_box("v5_wind", (3.7 * S, 0.35 * S, 1.3 * S), (0, 4.25 * S, 3.4 * S), mats["glass_cab"], col))
    p.append(add_box("v5_reefer", (4.5 * S, 6.2 * S, 3.9 * S), (0, -1.55 * S, 3.45 * S), mats["fridge_cyan"], col, bevel=0.06))
    p.append(add_box("v5_cooler", (2.6 * S, 1.3 * S, 1.2 * S), (0, 1.65 * S, 4.75 * S), mats["orbital_cyan"], col))
    p.append(add_box("v5_stripe", (4.6 * S, 6.25 * S, 0.65 * S), (0, -1.55 * S, 2.5 * S), mats["lacquer_red"], col))
    assets.append(join_objects(p, "Veh_05_RefrigeratedTruck", col))

    # 6. Veh_06_ContainerTruck (Lv 6 — +1M Supplies): Heavy 6-Wheel Imperial Red Shipping Container Truck
    p = []
    add_wheel_pair(p, "v6f", 3.4 * S, 2.35 * S, 0.92 * S, 0.6 * S, mats, col)
    add_wheel_pair(p, "v6m", -1.4 * S, 2.35 * S, 0.92 * S, 0.6 * S, mats, col)
    add_wheel_pair(p, "v6r", -3.6 * S, 2.35 * S, 0.92 * S, 0.6 * S, mats, col)
    p.append(add_box("v6_chas", (4.5 * S, 10.4 * S, 0.75 * S), (0, 0, 1.25 * S), mats["charcoal"], col))
    p.append(add_box("v6_cab", (4.3 * S, 2.8 * S, 3.4 * S), (0, 3.6 * S, 3.3 * S), mats["imperial_gold"], col, bevel=0.06))
    p.append(add_box("v6_wind", (3.8 * S, 0.35 * S, 1.35 * S), (0, 4.9 * S, 3.8 * S), mats["glass_cab"], col))
    p.append(add_box("v6_cont", (4.7 * S, 7.2 * S, 4.2 * S), (0, -1.6 * S, 3.7 * S), mats["lacquer_red"], col))
    for ry_st in (-4.4, -2.8, -1.2, 0.4):
        p.append(add_box(f"v6_rib_{ry_st}", (4.85 * S, 0.35 * S, 4.0 * S), (0, ry_st * S, 3.7 * S), mats["lacquer_dark"], col))
    assets.append(join_objects(p, "Veh_06_ContainerTruck", col))

    # 7. Veh_07_18WheelerRig (Lv 7 — +10M Supplies): Long-Nose Imperial Gold Semi Tractor + Mega Trailer
    p = []
    for tag, wy in (("f", 4.6), ("d1", 1.2), ("d2", -0.6), ("t1", -4.4), ("t2", -6.2)):
        add_wheel_pair(p, f"v7_{tag}", wy * S, 2.4 * S, 0.95 * S, 0.62 * S, mats, col)
    p.append(add_box("v7_chas", (4.4 * S, 13.6 * S, 0.75 * S), (0, -0.6 * S, 1.3 * S), mats["charcoal"], col))
    p.append(add_box("v7_hood", (3.4 * S, 2.6 * S, 2.1 * S), (0, 4.7 * S, 2.65 * S), mats["lacquer_red"], col, bevel=0.06))
    p.append(add_box("v7_cab", (4.3 * S, 2.8 * S, 3.8 * S), (0, 2.2 * S, 3.55 * S), mats["lacquer_red"], col, bevel=0.06))
    p.append(add_box("v7_wind", (3.8 * S, 0.35 * S, 1.35 * S), (0, 3.55 * S, 4.2 * S), mats["glass_cab"], col))
    for sx in (-2.25 * S, 2.25 * S):
        p.append(add_cylinder(f"v7_pipe_{sx:.1f}", 0.22 * S, 4.4 * S, (sx, 1.2 * S, 4.3 * S), mats["steel"], col, vertices=10))
    p.append(add_box("v7_trailer", (4.8 * S, 8.2 * S, 4.5 * S), (0, -3.4 * S, 3.95 * S), mats["imperial_gold"], col))
    p.append(add_box("v7_stripe", (4.92 * S, 7.6 * S, 1.2 * S), (0, -3.4 * S, 4.0 * S), mats["lacquer_red"], col))
    assets.append(join_objects(p, "Veh_07_18WheelerRig", col))

    # 8. Veh_08_RiverBoat (Lv 8 — +100M Supplies, Zone 2 Checkpoint): Traditional Chinese Wooden Canal Sampan Cargo Boat
    p = []
    p.append(add_box("v8_hull", (4.2 * S, 9.6 * S, 1.6 * S), (0, 0, 0.8 * S), mats["wood_warm"], col, bevel=0.14))
    p.append(add_box("v8_bow", (3.2 * S, 2.2 * S, 1.6 * S), (0, 5.2 * S, 1.05 * S), mats["wood_dark"], col, rotation=(math.radians(-16), 0, 0)))
    p.append(add_box("v8_canopy", (3.4 * S, 4.2 * S, 2.2 * S), (0, -1.4 * S, 2.6 * S), mats["lacquer_red"], col, bevel=0.08))
    p.append(add_box("v8_trim", (3.6 * S, 4.4 * S, 0.35 * S), (0, -1.4 * S, 3.7 * S), mats["imperial_gold"], col))
    # Stacked cargo crates on foredeck + glowing bow lantern
    p.append(add_box("v8_crate1", (2.4 * S, 2.4 * S, 1.8 * S), (0, 2.0 * S, 2.3 * S), mats["wood_bamboo"], col))
    p.append(add_uv_sphere("v8_lantern", 0.55 * S, (0, 5.8 * S, 2.4 * S), mats["lantern_glow"], col, segments=10, ring_count=7))
    assets.append(join_objects(p, "Veh_08_RiverBoat", col))

    # 9. Veh_09_CargoTrawler (Lv 9 — +1B Supplies): Steel Harbor Seafood Trawler w/ Wheelhouse & Deck Crane
    p = []
    p.append(add_box("v9_hull", (5.4 * S, 11.4 * S, 2.4 * S), (0, 0, 1.2 * S), mats["ship_navy"], col, bevel=0.18))
    p.append(add_box("v9_deck", (5.0 * S, 10.6 * S, 0.4 * S), (0, 0, 2.5 * S), mats["ship_orange"], col))
    p.append(add_box("v9_bridge", (3.8 * S, 3.4 * S, 3.4 * S), (0, -2.6 * S, 4.3 * S), mats["truck_white"], col))
    p.append(add_box("v9_glass", (3.95 * S, 1.4 * S, 1.1 * S), (0, -1.4 * S, 5.1 * S), mats["glass_cab"], col))
    p.append(add_cylinder("v9_stack", 0.55 * S, 2.4 * S, (0, -3.5 * S, 7.0 * S), mats["lacquer_red"], col, vertices=12))
    # Stacked blue/gold chilled seafood containers on foredeck
    p.append(add_box("v9_c1", (3.6 * S, 4.0 * S, 2.2 * S), (0, 1.8 * S, 3.7 * S), mats["fridge_cyan"], col))
    p.append(add_box("v9_c2", (3.2 * S, 3.6 * S, 1.6 * S), (0, 1.8 * S, 5.5 * S), mats["imperial_gold"], col))
    assets.append(join_objects(p, "Veh_09_CargoTrawler", col))

    # 10. Veh_10_OceanContainerShip (Lv 10 — +10B Supplies): Massive Multi-Stack Imperial Container Freighter
    p = []
    p.append(add_box("v10_hull", (6.8 * S, 14.5 * S, 2.8 * S), (0, 0, 1.4 * S), mats["lacquer_dark"], col, bevel=0.2))
    p.append(add_box("v10_stripe", (7.0 * S, 14.2 * S, 0.55 * S), (0, 0, 2.4 * S), mats["imperial_gold"], col))
    p.append(add_box("v10_tower", (5.4 * S, 2.8 * S, 5.4 * S), (0, -5.0 * S, 5.4 * S), mats["truck_white"], col))
    p.append(add_box("v10_win", (5.6 * S, 0.5 * S, 1.1 * S), (0, -3.6 * S, 7.2 * S), mats["glass_cab"], col))
    # 3x2 Colorful Shipping Container Stacks
    c_mats = [mats["lacquer_red"], mats["imperial_gold"], mats["vibrant_green"], mats["ship_orange"], mats["orbital_cyan"], mats["lacquer_bright"]]
    ci = 0
    for cy_st in (-1.2, 2.2, 5.2):
        for cz_st in (3.7, 5.5):
            p.append(add_box(f"v10_cnt_{ci}", (5.2 * S, 2.8 * S, 1.65 * S), (0, cy_st * S, cz_st * S), c_mats[ci % len(c_mats)], col))
            ci += 1
    assets.append(join_objects(p, "Veh_10_OceanContainerShip", col))

    # 11. Veh_11_CargoPropPlane (Lv 11 — +100B Supplies, Zone 3 Checkpoint): Twin-Engine Imperial Cargo Prop Plane
    p = []
    p.append(add_cylinder("v11_fuse", 1.55 * S, 10.8 * S, (0, 0, 2.6 * S), mats["plane_silver"], col, vertices=16, rotation=(math.radians(90), 0, 0)))
    p.append(add_uv_sphere("v11_nose", 1.52 * S, (0, 5.4 * S, 2.6 * S), mats["lacquer_red"], col, segments=14, ring_count=8, scale=(1.0, 1.35, 1.0)))
    p.append(add_box("v11_cockpit", (1.8 * S, 1.8 * S, 0.9 * S), (0, 4.0 * S, 3.65 * S), mats["glass_cab"], col))
    p.append(add_box("v11_wing", (13.6 * S, 2.8 * S, 0.45 * S), (0, 0.6 * S, 3.65 * S), mats["lacquer_red"], col, bevel=0.05))
    p.append(add_box("v11_tail_h", (5.2 * S, 1.6 * S, 0.35 * S), (0, -4.8 * S, 3.2 * S), mats["imperial_gold"], col))
    p.append(add_box("v11_tail_v", (0.4 * S, 2.2 * S, 3.2 * S), (0, -4.8 * S, 4.6 * S), mats["lacquer_red"], col))
    # Twin Wing Prop Engines
    for sx in (-3.6 * S, 3.6 * S):
        p.append(add_cylinder(f"v11_eng_{sx:.1f}", 0.62 * S, 2.2 * S, (sx, 1.4 * S, 3.2 * S), mats["imperial_gold"], col, vertices=12, rotation=(math.radians(90), 0, 0)))
        p.append(add_box(f"v11_prop_{sx:.1f}", (2.4 * S, 0.16 * S, 0.32 * S), (sx, 2.65 * S, 3.2 * S), mats["charcoal"], col))
    # Landing Gear with solid struts connecting wheels to fuselage & wings (zero floating gap!)
    add_wheel_pair(p, "v11g", 0.2 * S, 1.8 * S, 0.55 * S, 0.35 * S, mats, col)
    for sx in (-1.8 * S, 1.8 * S):
        p.append(add_cylinder(f"v11_strut_{sx:.1f}", 0.18 * S, 2.1 * S, (sx, 0.2 * S, 1.55 * S), mats["charcoal"], col, vertices=8))
    p.append(add_box("v11_axle_bar", (3.8 * S, 0.28 * S, 0.28 * S), (0, 0.2 * S, 1.85 * S), mats["steel"], col))
    p.append(add_cylinder("v11_nose_strut", 0.16 * S, 1.6 * S, (0, 4.2 * S, 1.15 * S), mats["charcoal"], col, vertices=8))
    p.append(add_cylinder("v11_nose_whl", 0.42 * S, 0.30 * S, (0, 4.2 * S, 0.42 * S), mats["charcoal"], col, vertices=12, rotation=(0, math.radians(90), 0)))
    assets.append(join_objects(p, "Veh_11_CargoPropPlane", col))

    # 12. Veh_12_HeavyAirFreighter (Lv 12 — +1T Supplies): Quad-Jet Jumbo Imperial Gold & Red Air-Freighter
    p = []
    p.append(add_cylinder("v12_fuse", 2.25 * S, 13.4 * S, (0, 0, 3.4 * S), mats["truck_white"], col, vertices=18, rotation=(math.radians(90), 0, 0)))
    p.append(add_uv_sphere("v12_nose", 2.22 * S, (0, 6.7 * S, 3.4 * S), mats["imperial_gold"], col, segments=16, ring_count=10, scale=(1.0, 1.45, 1.0)))
    p.append(add_box("v12_cockpit", (2.4 * S, 2.0 * S, 1.05 * S), (0, 5.2 * S, 4.8 * S), mats["glass_cab"], col))
    p.append(add_box("v12_stripe", (4.58 * S, 12.0 * S, 0.65 * S), (0, 0, 3.4 * S), mats["lacquer_red"], col))
    p.append(add_box("v12_wingL", (7.4 * S, 3.4 * S, 0.5 * S), (-4.4 * S, 0.2 * S, 4.5 * S), mats["plane_silver"], col, rotation=(0, 0, math.radians(16))))
    p.append(add_box("v12_wingR", (7.4 * S, 3.4 * S, 0.5 * S), (4.4 * S, 0.2 * S, 4.5 * S), mats["plane_silver"], col, rotation=(0, 0, math.radians(-16))))
    p.append(add_box("v12_tail_v", (0.5 * S, 2.8 * S, 4.4 * S), (0, -5.8 * S, 6.2 * S), mats["lacquer_red"], col))
    p.append(add_box("v12_tail_h", (6.8 * S, 1.8 * S, 0.4 * S), (0, -6.0 * S, 8.2 * S), mats["imperial_gold"], col))
    for sx in (-5.8 * S, -3.2 * S, 3.2 * S, 5.8 * S):
        p.append(add_cylinder(f"v12_jet_{sx:.1f}", 0.65 * S, 2.4 * S, (sx, 0.8 * S, 3.6 * S), mats["lacquer_red"], col, vertices=12, rotation=(math.radians(90), 0, 0)))
        p.append(add_cylinder(f"v12_glow_{sx:.1f}", 0.5 * S, 0.25 * S, (sx, -0.45 * S, 3.6 * S), mats["orbital_cyan"], col, vertices=12, rotation=(math.radians(90), 0, 0)))
        p.append(add_box(f"v12_pylon_{sx:.1f}", (0.35 * S, 1.4 * S, 0.9 * S), (sx, 0.6 * S, 4.1 * S), mats["steel"], col))
    add_wheel_pair(p, "v12g", 0.0, 2.2 * S, 0.65 * S, 0.45 * S, mats, col)
    for sx in (-2.2 * S, 2.2 * S):
        p.append(add_cylinder(f"v12_strut_{sx:.1f}", 0.22 * S, 2.4 * S, (sx, 0.0, 1.8 * S), mats["charcoal"], col, vertices=8))
    p.append(add_box("v12_axle_bar", (4.6 * S, 0.34 * S, 0.34 * S), (0, 0.0, 2.1 * S), mats["steel"], col))
    p.append(add_cylinder("v12_nose_strut", 0.20 * S, 2.0 * S, (0, 5.0 * S, 1.45 * S), mats["charcoal"], col, vertices=8))
    p.append(add_cylinder("v12_nose_whl", 0.52 * S, 0.36 * S, (0, 5.0 * S, 0.52 * S), mats["charcoal"], col, vertices=12, rotation=(0, math.radians(90), 0)))
    assets.append(join_objects(p, "Veh_12_HeavyAirFreighter", col))

    # 13. Veh_13_CosmicSpaceship (Lv 13 — +10T Supplies, Orbital Beam Pad): Imperial Dragon-Gold Cosmic Freighter Saucer
    p = []
    # Main sleek imperial saucer hull + glowing cyan gravity ring
    p.append(add_cylinder("v13_ring", 6.2 * S, 1.2 * S, (0, 0, 2.6 * S), mats["cosmic_hull"], col, vertices=24, radius_top=5.4 * S))
    p.append(add_cylinder("v13_gold_trim", 6.45 * S, 0.45 * S, (0, 0, 2.6 * S), mats["imperial_gold"], col, vertices=24))
    p.append(add_cylinder("v13_glow_ring", 5.6 * S, 0.35 * S, (0, 0, 2.0 * S), mats["orbital_cyan"], col, vertices=24))
    # Upper glowing crystal bridge dome + imperial gold spire
    p.append(add_uv_sphere("v13_dome", 3.2 * S, (0, 0, 3.4 * S), mats["orbital_purple"], col, segments=18, ring_count=10, scale=(1.0, 1.0, 0.68)))
    p.append(add_cylinder("v13_spire", 0.55 * S, 2.2 * S, (0, 0, 6.2 * S), mats["gold_glow"], col, vertices=12, radius_top=0.12 * S))
    # 4 Swept Imperial Gold Thruster Fins + Landing Struts
    for i in range(4):
        ang = math.radians(45 + 90 * i)
        fx, fy = math.cos(ang) * 5.6 * S, math.sin(ang) * 5.6 * S
        p.append(add_box(f"v13_fin_{i}", (3.2 * S, 0.7 * S, 1.8 * S), (fx, fy, 2.6 * S), mats["lacquer_red"], col, rotation=(0, 0, ang)))
        p.append(add_cylinder(f"v13_pod_{i}", 0.75 * S, 1.6 * S, (math.cos(ang) * 4.2 * S, math.sin(ang) * 4.2 * S, 0.85 * S), mats["imperial_gold"], col, vertices=10, radius_top=0.5 * S))
    # Under-belly orbital cargo beam emitter
    p.append(add_cylinder("v13_beamcore", 2.2 * S, 0.5 * S, (0, 0, 1.65 * S), mats["orbital_cyan"], col, vertices=16))
    assets.append(join_objects(p, "Veh_13_CosmicSpaceship", col))

    return assets


def main() -> int:
    do_export = "--export" in sys.argv or "--export-only" in sys.argv
    export_only = "--export-only" in sys.argv

    reset_scene()
    mats = veh_mats(build_standard_materials())
    col = get_or_create_collection("Batch4_SupplierVehicles")
    assets = build_batch4_vehicles(mats, col)

    audit = audit_scene_meshes(max_tris_per_object=20000)

    if do_export:
        from blender_common import center_origin_to_base
        export_dir = REPO_ROOT / "assets" / "exports" / "batch4"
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
        print(f"Exported {len(assets)} standalone Vehicle GLBs to {export_dir}")

    render_dir = REPO_ROOT / "assets" / "renders" / "batch4"
    render_dir.mkdir(parents=True, exist_ok=True)
    (render_dir / "batch4_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    if not export_only:
        # Arrange all 13 vehicles cleanly in 3 escalating logistics rows:
        # Row 1 (Road Lv 1-7): 7 vehicles along Y = +18 studs
        # Row 2 (Canal Lv 8-10 + Air Lv 11-12): 5 vehicles along Y = 0 studs
        # Row 3 (Orbital Lv 13 Hero Centerpiece): Y = -18 studs
        rig_col = get_or_create_collection("_RenderRig")
        add_box("StudioFloor", (128 * S, 64 * S, 0.5 * S), (0, 0, -0.3 * S), mats["stone_dark"], rig_col)

        placements = [
            # Road row (Lv 1-7)
            (-42, 18), (-31, 18), (-19, 18), (-6, 18), (8, 18), (23, 18), (40, 18),
            # Canal & Air row (Lv 8-12)
            (-38, -2), (-22, -2), (-4, -2), (16, -2), (38, -2),
            # Orbital hero row (Lv 13)
            (0, -20),
        ]
        for idx, (obj, (gx_st, gy_st)) in enumerate(zip(assets, placements)):
            gx, gy = gx_st * S, gy_st * S
            obj.location = Vector((gx, gy, 0.0))
            rad = 8.2 * S if idx >= 9 else (6.0 * S if idx >= 5 else 4.2 * S)
            add_cylinder(f"VehPed_{idx}", rad, 0.16 * S, (gx, gy, -0.04 * S), mats["stone_light"], rig_col, vertices=24)

        cameras = [
            ("front_3q", (0.0, -76 * S, 42 * S), 32.0),
            ("iso", (68 * S, -66 * S, 48 * S), 32.0),
            ("air_orbital", (-46 * S, -58 * S, 36 * S), 34.0),
        ]
        render_multi_angle_views(
            out_dir=render_dir,
            prefix="batch4",
            target=(0.0, 2.0 * S, 4.0 * S),
            cameras=cameras,
            width=1120,
            height=700,
            samples=20,
        )

    print(f"Batch 4 Vehicles complete: {len(audit['objects'])} vehicles, {audit['total_tris']:,} total tris, {len(audit['over_budget'])} over budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
