"""APPROVAL GATE B — BATCH 2: Modular 3-Floor Restaurant Architecture (Zones 1A, 1B, 2, 3).

Run headless via:
    blender --background --python assets/blender_scripts/batch2_architecture.py -- [--export]

Matches Batch 1 PlotBase footprint (46 studs wide X = [-23..+23], 52 studs deep Y = [-26..+26]).
Front entrance faces -X (Street Promenade); Rear Dock & Kitchen face +X (Rear Service Road).
Each zone/furniture assembly is joined as a clean modular Roblox-ready mesh (< 20K tris each)
so green tycoon pads unlock rooms cleanly without rebuilding the plot.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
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


def build_extra_materials(mats: dict) -> dict:
    mats["floor_wood"] = make_material("M_FloorWood", "#C48A52", roughness=0.42)
    mats["floor_marble"] = make_material("M_FloorMarble", "#EFE3D0", roughness=0.22)
    mats["booth_velvet"] = make_material("M_BoothVelvet", "#A81E1E", roughness=0.65)
    mats["glass_warm"] = make_material("M_GlassWarm", "#FFE6B8", roughness=0.10, emission_strength=0.9)
    mats["glass_cyan"] = make_material("M_GlassCyan", "#9AE8FF", roughness=0.08, metallic=0.1)
    mats["conveyor_belt"] = make_material("M_ConveyorBelt", "#2D3036", roughness=0.72)
    mats["pink_salon"] = make_material("M_PinkSalon", "#E88296", roughness=0.45)
    mats["koi_orange"] = make_material("M_KoiOrange", "#FF6B1A", roughness=0.25, emission_strength=0.6)
    mats["stage_curtain"] = make_material("M_StageCurtain", "#7A1111", roughness=0.68)
    return mats


def build_zone1a_starter_hall(mats: dict, col) -> list[bpy.types.Object]:
    """Zone 1A: Ground floor base, iconic red-gold storefront archway, Cashier + Collect Pad, 4 Starter Tables, Starter Kitchen Pass."""
    created: list[bpy.types.Object] = []
    # Floor 1 deck (44 x 50 studs), Z = 0..0.8
    shell: list[bpy.types.Object] = []
    shell.append(add_box("Z1A_Floor", (44 * S, 50 * S, 0.8 * S), (0.0, 0.0, 0.4 * S), mats["floor_wood"], col))
    # Rear structural wall (+X = +21.5) & side half-cutaway walls so interior stays clearly visible
    shell.append(add_box("Z1A_RearWall", (1.2 * S, 50 * S, 13 * S), (21.4 * S, 0.0, 7.3 * S), mats["warm_cream"], col))
    shell.append(add_box("Z1A_NorthWall", (44 * S, 1.2 * S, 13 * S), (0.0, 24.4 * S, 7.3 * S), mats["warm_cream"], col))
    # Decorative red timber pilasters along North & Rear walls
    for x_st in (-20, -10, 0, 10, 20):
        shell.append(add_box(f"Z1A_ColN_{x_st}", (1.5 * S, 1.6 * S, 13 * S), (x_st * S, 24.2 * S, 7.3 * S), mats["lacquer_red"], col))
    # Front Storefront Facade (-X = -21.5) with wide welcoming double doorway & imperial signboard
    for y_st in (-22, -10, 10, 22):
        shell.append(add_cylinder(f"Z1A_FrontCol_{y_st}", 0.9 * S, 13 * S, (-21.2 * S, y_st * S, 7.3 * S), mats["lacquer_red"], col, vertices=10))
        shell.append(add_cylinder(f"Z1A_FrontColGold_{y_st}", 1.05 * S, 0.8 * S, (-21.2 * S, y_st * S, 1.5 * S), mats["imperial_gold"], col, vertices=10))
    # Low decorative lattice wall left/right of entrance
    shell.append(add_box("Z1A_FrontLowL", (1.0 * S, 12 * S, 4.2 * S), (-21.2 * S, -16 * S, 2.9 * S), mats["lacquer_red"], col))
    shell.append(add_box("Z1A_FrontLowR", (1.0 * S, 12 * S, 4.2 * S), (-21.2 * S, 16 * S, 2.9 * S), mats["lacquer_red"], col))
    # Upper front lintel + glowing Imperial Hot Pot sign plaque + hanging lanterns
    shell.append(add_box("Z1A_FrontLintel", (1.8 * S, 48 * S, 2.4 * S), (-21.2 * S, 0.0, 13.0 * S), mats["lacquer_red"], col))
    shell.append(add_box("Z1A_SignFrame", (1.6 * S, 16 * S, 4.2 * S), (-22.0 * S, 0.0, 13.5 * S), mats["imperial_gold"], col, bevel=0.05))
    shell.append(add_box("Z1A_SignFace", (1.8 * S, 14.4 * S, 3.0 * S), (-22.1 * S, 0.0, 13.5 * S), mats["lacquer_dark"], col))
    for ly in (-16 * S, -7 * S, 7 * S, 16 * S):
        shell.append(add_uv_sphere(f"Z1A_FrontLantern_{ly:.0f}", 1.15 * S, (-22.4 * S, ly, 10.6 * S), mats["lantern_glow"], col, segments=10, ring_count=7, scale=(1.0, 1.0, 1.2)))
    # Curved front entry awning roof
    shell.extend(build_curved_pagoda_roof("Z1A_EntryAwning", (-22.0 * S, 0.0, 14.8 * S), 5.6 * S, 22 * S, 3.2 * S, mats, col))
    created.append(join_objects(shell, "Zone1A_StarterHall", col))

    # Level 1 Unified Cashier Counter + Glowing Collect Cash Pad (near entrance, X=-13, Y=-11)
    cash_parts: list[bpy.types.Object] = []
    cx, cy = -13.5 * S, -11.5 * S
    cash_parts.append(add_box("Cashier_Desk", (4.2 * S, 9.5 * S, 3.6 * S), (cx, cy, 2.6 * S), mats["lacquer_red"], col, bevel=0.04))
    cash_parts.append(add_box("Cashier_Top", (4.6 * S, 10.0 * S, 0.5 * S), (cx, cy, 4.55 * S), mats["imperial_gold"], col))
    cash_parts.append(add_box("Cashier_Register", (1.6 * S, 2.2 * S, 1.6 * S), (cx, cy - 1.5 * S, 5.6 * S), mats["charcoal"], col))
    cash_parts.append(add_box("Cashier_Screen", (0.3 * S, 1.6 * S, 1.1 * S), (cx - 0.7 * S, cy - 1.5 * S, 5.8 * S), mats["orbital_cyan"], col))
    # Glowing Green Collect Cash Pad behind counter + stacked cash bundles
    cash_parts.append(add_box("CollectCashPad", (4.2 * S, 5.5 * S, 0.35 * S), (cx + 4.4 * S, cy, 1.0 * S), mats["pad_green"], col))
    for k in range(3):
        cash_parts.append(add_box(f"CashStack_{k}", (1.3 * S, 2.2 * S, 0.65 * S), (cx + 4.4 * S, cy + (k - 1) * 1.4 * S, 1.5 * S), mats["vibrant_green"], col))
    created.append(join_objects(cash_parts, "Zone1A_CashierAndCollector", col))

    # 4 Starter Open-Hall Hot Pot Tables (with inset induction burner & 4 stools each)
    tbl_parts: list[bpy.types.Object] = []
    table_coords = [(-10, 4), (-10, 14), (-1, 4), (-1, 14)]
    for idx, (tx_st, ty_st) in enumerate(table_coords):
        tx, ty = tx_st * S, ty_st * S
        tbl_parts.append(add_box(f"Tbl{idx}_Base", (2.0 * S, 2.0 * S, 2.6 * S), (tx, ty, 2.1 * S), mats["wood_dark"], col))
        tbl_parts.append(add_box(f"Tbl{idx}_Top", (5.2 * S, 5.2 * S, 0.55 * S), (tx, ty, 3.6 * S), mats["wood_warm"], col, bevel=0.04))
        tbl_parts.append(add_cylinder(f"Tbl{idx}_Burner", 1.15 * S, 0.25 * S, (tx, ty, 3.92 * S), mats["charcoal"], col, vertices=12))
        tbl_parts.append(add_cylinder(f"Tbl{idx}_Pot", 1.0 * S, 0.75 * S, (tx, ty, 4.35 * S), mats["copper"], col, vertices=12))
        for dx_st, dy_st in ((-3.4, 0), (3.4, 0), (0, -3.4), (0, 3.4)):
            sx, sy = tx + dx_st * S, ty + dy_st * S
            tbl_parts.append(add_cylinder(f"Tbl{idx}_Stool_{dx_st}_{dy_st}", 0.9 * S, 2.1 * S, (sx, sy, 1.85 * S), mats["lacquer_red"], col, vertices=10))
            tbl_parts.append(add_cylinder(f"Tbl{idx}_Cush_{dx_st}_{dy_st}", 0.95 * S, 0.35 * S, (sx, sy, 3.0 * S), mats["imperial_gold"], col, vertices=10))
    created.append(join_objects(tbl_parts, "Zone1A_StarterTables", col))

    # Starter Stainless-Steel Commercial Kitchen Pass (+X = 14..20, Y = 4..21)
    k_parts: list[bpy.types.Object] = []
    k_parts.append(add_box("Kitchen_PassCounter", (3.2 * S, 16 * S, 3.6 * S), (11.5 * S, 13 * S, 2.6 * S), mats["steel"], col))
    k_parts.append(add_box("Kitchen_BackPrep", (3.6 * S, 16 * S, 3.6 * S), (18.8 * S, 13 * S, 2.6 * S), mats["steel"], col))
    k_parts.append(add_box("Kitchen_VentHood", (4.4 * S, 14 * S, 2.4 * S), (18.4 * S, 13 * S, 9.6 * S), mats["steel"], col))
    k_parts.append(add_cylinder("Kitchen_Duct1", 0.9 * S, 3.2 * S, (18.4 * S, 9 * S, 12.2 * S), mats["steel"], col, vertices=10))
    k_parts.append(add_cylinder("Kitchen_Duct2", 0.9 * S, 3.2 * S, (18.4 * S, 17 * S, 12.2 * S), mats["steel"], col, vertices=10))
    # Big simmering stockpots on commercial range
    for py_st in (8.5, 13.0, 17.5):
        k_parts.append(add_cylinder(f"StockPot_{py_st}", 1.3 * S, 1.6 * S, (18.2 * S, py_st * S, 5.2 * S), mats["copper"], col, vertices=12))
    created.append(join_objects(k_parts, "Zone1A_KitchenPass", col))
    return created


def build_zone1b_main_expansion(mats: dict, col) -> list[bpy.types.Object]:
    """Zone 1B: Red Booths, Waiting Lounge + Nail Salon, DIY Sauce Bar, Bian Lian Opera Stage, Intake Conveyor + Robot Dock."""
    created: list[bpy.types.Object] = []

    # 1. Plush Red-and-Gold Dining Booths along South Wing (Y = -20..-14, X = -4..+10)
    booth_parts: list[bpy.types.Object] = []
    for idx, bx_st in enumerate((-3.5, 6.5)):
        bx, by = bx_st * S, -19.5 * S
        # High lacquer divider walls + plush velvet bench seats
        booth_parts.append(add_box(f"Booth{idx}_BackL", (1.2 * S, 7.6 * S, 4.8 * S), (bx - 3.8 * S, by, 3.2 * S), mats["lacquer_red"], col))
        booth_parts.append(add_box(f"Booth{idx}_BackR", (1.2 * S, 7.6 * S, 4.8 * S), (bx + 3.8 * S, by, 3.2 * S), mats["lacquer_red"], col))
        booth_parts.append(add_box(f"Booth{idx}_SeatL", (1.9 * S, 7.0 * S, 2.0 * S), (bx - 2.4 * S, by, 1.8 * S), mats["booth_velvet"], col))
        booth_parts.append(add_box(f"Booth{idx}_SeatR", (1.9 * S, 7.0 * S, 2.0 * S), (bx + 2.4 * S, by, 1.8 * S), mats["booth_velvet"], col))
        booth_parts.append(add_box(f"Booth{idx}_Table", (3.2 * S, 6.8 * S, 0.55 * S), (bx, by, 3.6 * S), mats["wood_dark"], col))
        booth_parts.append(add_box(f"Booth{idx}_Leg", (1.4 * S, 4.5 * S, 2.6 * S), (bx, by, 2.1 * S), mats["imperial_gold"], col))
        booth_parts.append(add_cylinder(f"Booth{idx}_Pot", 1.15 * S, 0.75 * S, (bx, by, 4.25 * S), mats["imperial_gold"], col, vertices=12))
    created.append(join_objects(booth_parts, "Zone1B_RedBooths", col))

    # 2. Waiting Lounge (Benches, Snack Kiosk & Haidilao Nail Salon) at South-West corner
    lounge_parts: list[bpy.types.Object] = []
    lx, ly = -15.5 * S, -20.5 * S
    lounge_parts.append(add_box("NailSalon_Desk", (6.5 * S, 2.6 * S, 3.2 * S), (lx, ly, 2.4 * S), mats["pink_salon"], col, bevel=0.05))
    lounge_parts.append(add_box("NailSalon_Top", (6.8 * S, 2.9 * S, 0.35 * S), (lx, ly, 4.1 * S), mats["warm_cream"], col))
    lounge_parts.append(add_box("NailSalon_Mirror", (5.5 * S, 0.4 * S, 3.4 * S), (lx, ly - 1.2 * S, 6.0 * S), mats["imperial_gold"], col))
    # Manicure stools & snack dispenser kiosk
    for sx_off in (-2.0 * S, 2.0 * S):
        lounge_parts.append(add_cylinder(f"NailStool_{sx_off:.0f}", 0.85 * S, 2.0 * S, (lx + sx_off, ly + 2.6 * S, 1.8 * S), mats["pink_salon"], col, vertices=10))
    lounge_parts.append(add_box("SnackKiosk_Body", (3.2 * S, 3.2 * S, 5.2 * S), (-19.5 * S, -14.5 * S, 3.4 * S), mats["lacquer_red"], col))
    lounge_parts.append(add_box("SnackKiosk_Glass", (2.6 * S, 2.6 * S, 2.4 * S), (-19.5 * S, -14.5 * S, 4.6 * S), mats["glass_warm"], col))
    created.append(join_objects(lounge_parts, "Zone1B_WaitingLoungeNailSalon", col))

    # 3. DIY Sauce Bar Island (Center Hall, X = 1.5, Y = -5.5)
    sauce_parts: list[bpy.types.Object] = []
    sx, sy = 1.5 * S, -5.5 * S
    sauce_parts.append(add_box("SauceBar_Base", (7.5 * S, 4.0 * S, 3.4 * S), (sx, sy, 2.5 * S), mats["lacquer_red"], col, bevel=0.04))
    sauce_parts.append(add_box("SauceBar_Top", (8.0 * S, 4.5 * S, 0.45 * S), (sx, sy, 4.35 * S), mats["floor_marble"], col))
    # 8 condiment sauce bowls (chili oil, sesame, garlic, scallions)
    for r in range(2):
        for c in range(4):
            bx = sx + (c - 1.5) * 1.65 * S
            by = sy + (r - 0.5) * 1.45 * S
            mat_b = mats["lacquer_bright"] if (r + c) % 2 == 0 else mats["imperial_gold"]
            sauce_parts.append(add_cylinder(f"SauceBowl_{r}_{c}", 0.55 * S, 0.55 * S, (bx, by, 4.8 * S), mat_b, col, vertices=10))
    # Canopy pillars + golden sneeze-guard hood
    for px in (-3.2 * S, 3.2 * S):
        sauce_parts.append(add_cylinder(f"SaucePost_{px:.0f}", 0.25 * S, 4.0 * S, (sx + px, sy, 6.4 * S), mats["imperial_gold"], col, vertices=8))
    sauce_parts.append(add_box("SauceCanopy", (8.2 * S, 4.8 * S, 0.9 * S), (sx, sy, 8.6 * S), mats["lacquer_red"], col))
    created.append(join_objects(sauce_parts, "Zone1B_DIYSauceBar", col))

    # 4. Raised Sichuan Bian Lian Opera Stage (North-West Spotlight Corner, X = -14.. -4, Y = 19..23.5)
    stg_parts: list[bpy.types.Object] = []
    stx, sty = -10.5 * S, 20.8 * S
    stg_parts.append(add_box("Stage_Platform", (12.5 * S, 6.5 * S, 2.0 * S), (stx, sty, 1.8 * S), mats["lacquer_dark"], col))
    stg_parts.append(add_box("Stage_GoldEdge", (12.8 * S, 6.8 * S, 0.45 * S), (stx, sty, 2.85 * S), mats["imperial_gold"], col))
    # Ornate opera proscenium pillars & curved top arch + red velvet stage curtains
    for dx in (-5.6 * S, 5.6 * S):
        stg_parts.append(add_cylinder(f"StageCol_{dx:.0f}", 0.65 * S, 9.2 * S, (stx + dx, sty - 2.2 * S, 7.4 * S), mats["lacquer_red"], col, vertices=10))
        stg_parts.append(add_box(f"StageCurtain_{dx:.0f}", (1.8 * S, 0.8 * S, 8.2 * S), (stx + dx * 0.78, sty - 2.0 * S, 7.2 * S), mats["stage_curtain"], col))
    stg_parts.append(add_box("Stage_Backdrop", (11.2 * S, 0.6 * S, 8.4 * S), (stx, sty + 2.6 * S, 7.0 * S), mats["lacquer_red"], col))
    stg_parts.append(add_cylinder("Stage_GoldenSun", 2.4 * S, 0.4 * S, (stx, sty + 2.2 * S, 7.6 * S), mats["gold_glow"], col, vertices=16, rotation=(math.radians(90), 0.0, 0.0)))
    stg_parts.append(add_box("Stage_TopBeam", (13.4 * S, 1.8 * S, 1.5 * S), (stx, sty - 2.2 * S, 12.2 * S), mats["imperial_gold"], col))
    created.append(join_objects(stg_parts, "Zone1B_BianLianStage", col))

    # 5. AFK Intake Conveyor Belt (Rear Dock -> Kitchen) + Delivery Robot Charging Dock
    conv_parts: list[bpy.types.Object] = []
    # Conveyor runs from X=+23 (rear dock) through wall into kitchen X=+11 at Y=-3.5
    conv_parts.append(add_box("Conveyor_Frame", (13.5 * S, 3.4 * S, 1.4 * S), (17.2 * S, -3.5 * S, 1.5 * S), mats["steel"], col))
    conv_parts.append(add_box("Conveyor_Belt", (13.2 * S, 2.6 * S, 0.35 * S), (17.2 * S, -3.5 * S, 2.35 * S), mats["conveyor_belt"], col))
    for rx_st in range(11, 24, 2):
        conv_parts.append(add_cylinder(f"ConvRoller_{rx_st}", 0.25 * S, 2.8 * S, (rx_st * S, -3.5 * S, 2.45 * S), mats["imperial_gold"], col, vertices=8, rotation=(math.radians(90), 0.0, 0.0)))
    # Glowing intake scanner arch at rear wall entry
    conv_parts.append(add_box("Conveyor_ArchL", (0.9 * S, 0.6 * S, 4.2 * S), (20.8 * S, -5.2 * S, 3.6 * S), mats["imperial_gold"], col))
    conv_parts.append(add_box("Conveyor_ArchR", (0.9 * S, 0.6 * S, 4.2 * S), (20.8 * S, -1.8 * S, 3.6 * S), mats["imperial_gold"], col))
    conv_parts.append(add_box("Conveyor_ArchTop", (1.1 * S, 4.2 * S, 0.9 * S), (20.8 * S, -3.5 * S, 5.8 * S), mats["pad_green"], col))
    # Delivery Robot Charging Dock beside kitchen pass (X=15, Y=-11)
    conv_parts.append(add_cylinder("RoboDock_Pad", 2.4 * S, 0.45 * S, (15.5 * S, -11.5 * S, 1.0 * S), mats["orbital_cyan"], col, vertices=16))
    conv_parts.append(add_box("RoboDock_Pillar", (1.2 * S, 2.4 * S, 4.4 * S), (17.8 * S, -11.5 * S, 3.0 * S), mats["steel"], col))
    conv_parts.append(add_box("RoboDock_Beacon", (0.8 * S, 1.8 * S, 0.8 * S), (17.5 * S, -11.5 * S, 5.4 * S), mats["orbital_cyan"], col))
    created.append(join_objects(conv_parts, "Zone1B_IntakeConveyorAndRoboDock", col))
    return created


def build_zone2_mezzanine_and_elevator(mats: dict, col) -> list[bpy.types.Object]:
    """Zone 2 (Z = 14..27 studs): Open-Cutaway Mezzanine, Private VIP Room, Huge Lazy Susan Banquet Suite, Gold Lantern Express Elevator."""
    created: list[bpy.types.Object] = []
    z2 = 14.0 * S

    # 1. Open-Cutaway Mezzanine Floor Shell (leaves dramatic front-center atrium overlooking Ground Hall!)
    mez_parts: list[bpy.types.Object] = []
    # Rear + North + South U-shaped mezzanine deck
    mez_parts.append(add_box("Z2_DeckRear", (24 * S, 50 * S, 1.0 * S), (10.0 * S, 0.0, z2), mats["floor_marble"], col))
    mez_parts.append(add_box("Z2_DeckNorthWing", (20 * S, 15 * S, 1.0 * S), (-12.0 * S, 17.5 * S, z2), mats["floor_marble"], col))
    mez_parts.append(add_box("Z2_DeckSouthWing", (20 * S, 14 * S, 1.0 * S), (-12.0 * S, -18.0 * S, z2), mats["floor_marble"], col))
    # Balcony golden railings overlooking central ground-floor atrium
    mez_parts.append(add_box("Z2_RailCenter", (0.7 * S, 22 * S, 2.6 * S), (-1.8 * S, 0.0, z2 + 1.8 * S), mats["imperial_gold"], col))
    mez_parts.append(add_box("Z2_RailNorth", (19 * S, 0.7 * S, 2.6 * S), (-11.5 * S, 10.3 * S, z2 + 1.8 * S), mats["imperial_gold"], col))
    mez_parts.append(add_box("Z2_RailSouth", (19 * S, 0.7 * S, 2.6 * S), (-11.5 * S, -11.3 * S, z2 + 1.8 * S), mats["imperial_gold"], col))
    # Outer L2 Perimeter Structural Walls (North & Rear) + Front Decorative Eave Balcony
    mez_parts.append(add_box("Z2_RearWall", (1.2 * S, 50 * S, 12.5 * S), (21.4 * S, 0.0, z2 + 6.7 * S), mats["lacquer_red"], col))
    mez_parts.append(add_box("Z2_NorthWall", (44 * S, 1.2 * S, 12.5 * S), (0.0, 24.4 * S, z2 + 6.7 * S), mats["lacquer_red"], col))
    # Front Mezzanine eaves & red columns
    for y_st in (-22, -11, 11, 22):
        mez_parts.append(add_cylinder(f"Z2_FrontCol_{y_st}", 0.85 * S, 12.5 * S, (-21.2 * S, y_st * S, z2 + 6.7 * S), mats["lacquer_red"], col, vertices=10))
    mez_parts.append(add_box("Z2_FrontFrieze", (2.0 * S, 48 * S, 2.2 * S), (-21.2 * S, 0.0, z2 + 12.2 * S), mats["imperial_gold"], col))
    created.append(join_objects(mez_parts, "Zone2_MezzanineShell", col))

    # 2. Private VIP Room (North Mezzanine Wing, X=-12, Y=17) with Carved Screens & Luxury Round Table
    vip_parts: list[bpy.types.Object] = []
    vx, vy = -11.0 * S, 17.5 * S
    vip_parts.append(add_box("VIP_Carpet", (14 * S, 11 * S, 0.2 * S), (vx, vy, z2 + 0.6 * S), mats["booth_velvet"], col))
    vip_parts.append(add_box("VIP_ScreenE", (0.7 * S, 10 * S, 9.5 * S), (vx + 7.2 * S, vy, z2 + 5.2 * S), mats["wood_dark"], col))
    vip_parts.append(add_box("VIP_ScreenWindow", (0.9 * S, 7.0 * S, 5.5 * S), (vx + 7.2 * S, vy, z2 + 6.0 * S), mats["glass_warm"], col))
    vip_parts.append(add_cylinder("VIP_TableBase", 1.6 * S, 2.8 * S, (vx, vy, z2 + 2.0 * S), mats["imperial_gold"], col, vertices=12))
    vip_parts.append(add_cylinder("VIP_TableTop", 4.0 * S, 0.6 * S, (vx, vy, z2 + 3.6 * S), mats["lacquer_red"], col, vertices=18))
    vip_parts.append(add_cylinder("VIP_Pot", 1.3 * S, 0.8 * S, (vx, vy, z2 + 4.3 * S), mats["gold_glow"], col, vertices=14))
    for i in range(6):
        ang = i * (2 * math.pi / 6)
        vip_parts.append(add_box(f"VIP_Chair_{i}", (1.8 * S, 1.8 * S, 3.6 * S), (vx + math.cos(ang) * 5.2 * S, vy + math.sin(ang) * 5.2 * S, z2 + 2.4 * S), mats["booth_velvet"], col))
    created.append(join_objects(vip_parts, "Zone2_PrivateVIPRoom", col))

    # 3. Huge Family Banquet Suite with Spinning Lazy Susan (Rear-Center Mezzanine, X=10, Y=2)
    banq_parts: list[bpy.types.Object] = []
    bx, by = 10.5 * S, 2.0 * S
    banq_parts.append(add_cylinder("Banquet_Rug", 9.2 * S, 0.22 * S, (bx, by, z2 + 0.62 * S), mats["lacquer_red"], col, vertices=24))
    banq_parts.append(add_cylinder("Banquet_TablePedestal", 2.6 * S, 2.8 * S, (bx, by, z2 + 2.0 * S), mats["imperial_gold"], col, vertices=16))
    banq_parts.append(add_cylinder("Banquet_TableTop", 6.4 * S, 0.65 * S, (bx, by, z2 + 3.6 * S), mats["warm_cream"], col, vertices=24))
    # Spinning Glass/Gold Lazy Susan Turntable + 6 Platter Bowls + Centerpiece Dragon Pot
    banq_parts.append(add_cylinder("Banquet_LazySusan", 4.1 * S, 0.35 * S, (bx, by, z2 + 4.15 * S), mats["glass_cyan"], col, vertices=24))
    banq_parts.append(add_cylinder("Banquet_CenterPot", 1.75 * S, 1.15 * S, (bx, by, z2 + 4.9 * S), mats["gold_glow"], col, vertices=16))
    for i in range(6):
        ang = i * (2 * math.pi / 6)
        banq_parts.append(add_cylinder(f"Banquet_Platter_{i}", 0.85 * S, 0.35 * S, (bx + math.cos(ang) * 3.0 * S, by + math.sin(ang) * 3.0 * S, z2 + 4.5 * S), mats["lacquer_bright"], col, vertices=10))
    # 10 Luxury Banquet Chairs ringing the Lazy Susan
    for i in range(10):
        ang = i * (2 * math.pi / 10)
        banq_parts.append(add_box(f"Banquet_Chair_{i}", (1.7 * S, 1.7 * S, 3.8 * S), (bx + math.cos(ang) * 7.8 * S, by + math.sin(ang) * 7.8 * S, z2 + 2.5 * S), mats["lacquer_red"], col))
    created.append(join_objects(banq_parts, "Zone2_LazySusanBanquetSuite", col))

    # 4. Gold Lantern Express Elevator (Full 3-Floor Vertical Express Shaft: Z = 0..31 studs, X=-15, Y=-18)
    elev_parts: list[bpy.types.Object] = []
    ex, ey = -14.5 * S, -17.5 * S
    # 4 Golden corner structural rails spanning all 3 floors
    for dx in (-2.8 * S, 2.8 * S):
        for dy in (-2.8 * S, 2.8 * S):
            elev_parts.append(add_cylinder(f"ElevRail_{dx:.0f}_{dy:.0f}", 0.38 * S, 30.5 * S, (ex + dx, ey + dy, 15.6 * S), mats["imperial_gold"], col, vertices=8))
    # Glass express tube & glowing golden lantern elevator cab hovering at Level 2
    elev_parts.append(add_cylinder("Elev_GlassShaft", 2.8 * S, 28.5 * S, (ex, ey, 15.0 * S), mats["glass_warm"], col, vertices=12))
    elev_parts.append(add_cylinder("Elev_CabFloor", 2.9 * S, 0.7 * S, (ex, ey, z2 + 0.5 * S), mats["lacquer_red"], col, vertices=12))
    elev_parts.append(add_cylinder("Elev_CabRoof", 3.1 * S, 0.9 * S, (ex, ey, z2 + 8.5 * S), mats["gold_glow"], col, vertices=12))
    # Top pagoda lantern crown capping the elevator on the Rooftop
    elev_parts.extend(build_curved_pagoda_roof("Elev_CrownRoof", (ex, ey, 30.5 * S), 8.2 * S, 8.2 * S, 3.4 * S, mats, col))
    created.append(join_objects(elev_parts, "GoldLanternExpressElevator", col))
    return created


def build_zone3_rooftop_sky_garden(mats: dict, col) -> list[bpy.types.Object]:
    """Zone 3 (Z = 27.5+ studs): Outdoor Sky Terrace, Koi Pond & Bridge, Imperial Pagodas, Presidential Dragon Suite, Air/Orbital Bay."""
    created: list[bpy.types.Object] = []
    z3 = 27.5 * S

    # 1. Rooftop Sky Garden Terrace + Koi Pond + Curved Red Bridge + Lantern Pagoda
    gar_parts: list[bpy.types.Object] = []
    gar_parts.append(add_box("Z3_RoofSlab", (44 * S, 50 * S, 1.2 * S), (0.0, 0.0, z3), mats["stone_light"], col))
    # Decorative perimeter red-and-gold rooftop balustrade
    gar_parts.append(add_box("Z3_BalustradeW", (1.0 * S, 50 * S, 2.4 * S), (-21.5 * S, 0.0, z3 + 1.8 * S), mats["lacquer_red"], col))
    gar_parts.append(add_box("Z3_BalustradeS", (44 * S, 1.0 * S, 2.4 * S), (0.0, -24.5 * S, z3 + 1.8 * S), mats["lacquer_red"], col))
    gar_parts.append(add_box("Z3_BalustradeN", (44 * S, 1.0 * S, 2.4 * S), (0.0, 24.5 * S, z3 + 1.8 * S), mats["lacquer_red"], col))
    gar_parts.append(add_box("Z3_GoldTopW", (1.2 * S, 50 * S, 0.45 * S), (-21.5 * S, 0.0, z3 + 3.1 * S), mats["imperial_gold"], col))

    # Glowing Koi Pond (Front-Center Rooftop, X=-8, Y=2)
    kx, ky = -8.5 * S, 2.5 * S
    gar_parts.append(add_cylinder("KoiPond_Rim", 9.6 * S, 1.1 * S, (kx, ky, z3 + 0.9 * S), mats["stone_mid"], col, vertices=20))
    gar_parts.append(add_cylinder("KoiPond_Water", 8.5 * S, 0.85 * S, (kx, ky, z3 + 1.1 * S), mats["water_canal"], col, vertices=20))
    # Lotus lily pads & bright orange Koi fish silhouettes swimming inside
    for lx_off, ly_off in ((-4.2, -2.5), (3.8, 3.2), (-2.5, 4.4), (4.5, -3.0)):
        gar_parts.append(add_cylinder(f"LilyPad_{lx_off}", 1.3 * S, 0.15 * S, (kx + lx_off * S, ky + ly_off * S, z3 + 1.6 * S), mats["vibrant_green"], col, vertices=10))
    for fi, (fx_off, fy_off) in enumerate(((-1.5, -3.5), (2.2, 0.8), (-3.0, 1.2))):
        gar_parts.append(add_uv_sphere(f"KoiFish_{fi}", 0.7 * S, (kx + fx_off * S, ky + fy_off * S, z3 + 1.55 * S), mats["koi_orange"], col, segments=8, ring_count=6, scale=(1.8, 0.65, 0.55)))
    # Arched lacquer-red timber footbridge spanning the Koi Pond
    gar_parts.append(add_box("KoiBridge_Deck", (17.5 * S, 4.2 * S, 0.65 * S), (kx, ky, z3 + 2.5 * S), mats["lacquer_red"], col))
    gar_parts.append(add_box("KoiBridge_RailN", (17.5 * S, 0.45 * S, 1.8 * S), (kx, ky + 1.9 * S, z3 + 3.5 * S), mats["imperial_gold"], col))
    gar_parts.append(add_box("KoiBridge_RailS", (17.5 * S, 0.45 * S, 1.8 * S), (kx, ky - 1.9 * S, z3 + 3.5 * S), mats["imperial_gold"], col))
    # Ornamental Cherry/Jade Rooftop Bonsai Trees
    for bx, by in ((-16 * S, 18 * S), (-16 * S, -9 * S)):
        gar_parts.append(add_cylinder(f"RoofTreeTrunk_{by:.0f}", 0.8 * S, 6.2 * S, (bx, by, z3 + 3.6 * S), mats["wood_dark"], col, vertices=8))
        gar_parts.append(add_uv_sphere(f"RoofTreeCanopy_{by:.0f}", 3.6 * S, (bx, by, z3 + 7.8 * S), mats["pink_salon"], col, segments=12, ring_count=8, scale=(1.2, 1.2, 0.75)))
    created.append(join_objects(gar_parts, "Zone3_RooftopKoiGarden", col))

    # 2. Imperial Dragon Presidential Suite Pavilion (Grand Tiered Pagoda crowning the Rooftop!)
    pres_parts: list[bpy.types.Object] = []
    px, py = 9.0 * S, 9.0 * S
    # Raised imperial jade-and-gold dais
    pres_parts.append(add_box("Pres_Dais", (20 * S, 22 * S, 1.8 * S), (px, py, z3 + 1.5 * S), mats["imperial_gold"], col))
    pres_parts.append(add_box("Pres_Carpet", (18 * S, 20 * S, 0.3 * S), (px, py, z3 + 2.55 * S), mats["lacquer_red"], col))
    # 4 Grand Crimson Dragon Pillars
    for dx in (-7.8 * S, 7.8 * S):
        for dy in (-8.8 * S, 8.8 * S):
            pres_parts.append(add_cylinder(f"PresCol_{dx:.0f}_{dy:.0f}", 1.1 * S, 11.5 * S, (px + dx, py + dy, z3 + 8.2 * S), mats["lacquer_red"], col, vertices=12))
            pres_parts.append(add_cylinder(f"PresColBand_{dx:.0f}_{dy:.0f}", 1.28 * S, 1.2 * S, (px + dx, py + dy, z3 + 8.2 * S), mats["imperial_gold"], col, vertices=12))
    # Presidential Royal Dragon Banquet Table centered inside pavilion
    pres_parts.append(add_cylinder("Pres_TableBase", 2.4 * S, 2.8 * S, (px, py, z3 + 4.0 * S), mats["imperial_gold"], col, vertices=16))
    pres_parts.append(add_cylinder("Pres_TableTop", 5.2 * S, 0.7 * S, (px, py, z3 + 5.6 * S), mats["lacquer_dark"], col, vertices=20))
    pres_parts.append(add_cylinder("Pres_DragonPot", 2.1 * S, 1.6 * S, (px, py, z3 + 6.7 * S), mats["gold_glow"], col, vertices=16))
    # Iconic Double-Tiered Smooth Concave Imperial Pagoda Roof crowning the entire restaurant!
    pres_parts.extend(build_curved_pagoda_roof("Pres_RoofLower", (px, py, z3 + 13.8 * S), 25.0 * S, 27.0 * S, 5.2 * S, mats, col))
    pres_parts.extend(build_curved_pagoda_roof("Pres_RoofUpper", (px, py, z3 + 19.2 * S), 16.5 * S, 18.0 * S, 5.0 * S, mats, col))
    created.append(join_objects(pres_parts, "Zone3_PresidentialDragonSuite", col))

    # 3. Rooftop Air / Orbital Logistics Receiver Bay (Rear-South Rooftop, X=11, Y=-15)
    bay_parts: list[bpy.types.Object] = []
    rx, ry = 10.5 * S, -14.5 * S
    bay_parts.append(add_cylinder("RoofBay_Pad", 7.2 * S, 1.0 * S, (rx, ry, z3 + 1.1 * S), mats["charcoal"], col, vertices=8))
    bay_parts.append(add_cylinder("RoofBay_GoldRing", 6.2 * S, 0.3 * S, (rx, ry, z3 + 1.7 * S), mats["imperial_gold"], col, vertices=16))
    bay_parts.append(add_cylinder("RoofBay_CyanGlow", 4.0 * S, 0.35 * S, (rx, ry, z3 + 1.75 * S), mats["orbital_cyan"], col, vertices=16))
    for i in range(4):
        ang = math.radians(45 + 90 * i)
        bay_parts.append(add_cylinder(f"RoofBay_Beacon_{i}", 0.55 * S, 3.8 * S, (rx + math.cos(ang) * 6.5 * S, ry + math.sin(ang) * 6.5 * S, z3 + 3.0 * S), mats["orbital_purple"], col, vertices=8))
    created.append(join_objects(bay_parts, "Zone3_AirOrbitalRoofBay", col))
    return created


def build_batch2_architecture() -> dict:
    reset_scene()
    mats = build_extra_materials(build_standard_materials())
    col = get_or_create_collection("Batch2_Architecture")

    build_zone1a_starter_hall(mats, col)
    build_zone1b_main_expansion(mats, col)
    build_zone2_mezzanine_and_elevator(mats, col)
    build_zone3_rooftop_sky_garden(mats, col)

    return audit_scene_meshes(max_tris_per_object=20000)


def main() -> int:
    do_export = "--export" in sys.argv or "--export-only" in sys.argv
    export_only = "--export-only" in sys.argv
    audit = build_batch2_architecture()

    render_dir = REPO_ROOT / "assets" / "renders" / "batch2"
    render_dir.mkdir(parents=True, exist_ok=True)
    audit_path = render_dir / "batch2_audit.json"
    audit_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")

    if not export_only:
        # Warm interior showcase lights (inside _RenderRig, never exported in GLB)
        rig_col = get_or_create_collection("_RenderRig")
        for lname, lpos, lenergy in [
            ("IntLight_L1_Hall", (-4 * S, -4 * S, 10.5 * S), 1800.0),
            ("IntLight_L1_Kitchen", (12 * S, 8 * S, 10.5 * S), 1400.0),
            ("IntLight_L2_Banquet", (4 * S, 2 * S, 24.5 * S), 2200.0),
            ("IntLight_L3_Roof", (-4 * S, 2 * S, 38.0 * S), 1800.0),
        ]:
            ld = bpy.data.lights.new(lname, type="POINT")
            ld.energy = lenergy
            ld.color = (1.0, 0.86, 0.64)
            ld.shadow_soft_size = 1.8
            lo = bpy.data.objects.new(lname, ld)
            lo.location = Vector(lpos)
            rig_col.objects.link(lo)

        cameras = [
            # 1. Front 3/4 Full 3-Floor Palace Cutaway (entire Presidential Pagoda roof clearly framed)
            ("front_3q", (-80 * S, -76 * S, 48 * S), 32.0),
            # 2. Ground & Mezzanine Interior Showcase (warm-lit Cashier, Booths, Sauce Bar, Elevator, Banquet)
            ("interior_ground", (-48 * S, -66 * S, 22 * S), 30.0),
            # 3. Elevated Rooftop & Rear Cutaway (Koi Pond, Bridge, Presidential Pagoda, Orbital Bay & Rear Conveyor)
            ("interior_upper", (72 * S, -74 * S, 64 * S), 32.0),
        ]
        render_multi_angle_views(
            out_dir=render_dir,
            prefix="batch2",
            target=(0.0, 2.0 * S, 22.0 * S),
            cameras=cameras,
            width=1120,
            height=700,
            samples=20,
        )

    if do_export:
        export_dir = REPO_ROOT / "assets" / "exports" / "batch2"
        export_dir.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(
            filepath=str(export_dir / "batch2_architecture.glb"),
            export_format="GLB",
            use_selection=False,
            export_yup=True,
            export_apply=True,
            export_materials="EXPORT",
        )
        print(f"Exported approved GLB: {export_dir / 'batch2_architecture.glb'}")

    print(f"Batch 2 complete: {len(audit['objects'])} meshes, {audit['total_tris']:,} total tris, {len(audit['over_budget'])} over budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
