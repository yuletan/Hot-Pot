"""APPROVAL GATE B — BATCH 1: World, 6-Plot Night-Market Street & Harbor-to-Cliff Logistics Terrain.

Run headless via:
    blender --background --python assets/blender_scripts/batch1_world.py -- [--export]

Builds (at 1 Roblox stud = 0.28m scale, Z-up in Blender, exported Y-up for Roblox):
1. Cobblestone Night-Market Pedestrian Avenue (central promenade, raised curbs, paving pattern, side planters)
2. 2 Grand Imperial Paifang Archways (South Entrance & North Vista) with tiered curved red-tile roofs & hanging lanterns
3. Overhead Lantern Garlands & Wooden Street Lamp Posts lining the avenue
4. 6 Player Plot Foundations (3 West, 3 East) with starter court curbs, front blue [DINE HERE!] pad & rear dock apron
5. Flanking Harbor-to-Cliff Rear Logistics Corridors (West & East):
   - Lane 1: Rear Service Road (Lv 1–7) with lane stripes & loading bays
   - Lane 2: Canal & Cargo Pier (Lv 8–10) with stone quay, glowing water, timber piers & gantry cranes
   - Lane 3: Cliffside Airfield & Runway (Lv 11–12) on stepped cliff terraces with runway markings & hangar tower
   - Lane 4: Orbital Beam Pad (Lv 13) with octagonal gold-charcoal deck, glowing cyan/purple energy rings & 4 pylons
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
    add_box,
    add_cylinder,
    add_uv_sphere,
    join_objects,
    audit_scene_meshes,
    render_multi_angle_views,
)


def build_curved_pagoda_roof(
    prefix: str,
    center: tuple[float, float, float],
    width: float,
    depth: float,
    height: float,
    mats: dict,
    col,
) -> list[bpy.types.Object]:
    """Smooth sculpted concave Chinese hip-and-gable pagoda roof with upturned eaves & gold finials."""
    parts: list[bpy.types.Object] = []
    cx, cy, cz = center

    # Build smooth concave flared roof mesh via lofted bmesh rings
    mesh = bpy.data.meshes.new(f"{prefix}_SlopeMesh")
    bm = bmesh.new()
    rings = 7
    ring_verts = []
    for i in range(rings):
        t = i / (rings - 1)  # 0 = bottom flared eave, 1 = top ridge
        # Concave Chinese roof swoop curve (steep at top, flared outward at bottom)
        curve = (1.0 - t) ** 1.65
        hw = (width * 0.34) + (width * 0.20) * curve
        hd = (depth * 0.08) + (depth * 0.44) * curve
        z = cz + height * (t ** 0.85)
        # Slight upward corner lift on the lowest two rings for authentic flying eaves
        corner_lift = height * 0.16 * ((1.0 - t) ** 2.2)

        pts = [
            Vector((cx - hw, cy - hd, z + corner_lift)),
            Vector((cx, cy - hd, z)),
            Vector((cx + hw, cy - hd, z + corner_lift)),
            Vector((cx + hw, cy, z + corner_lift * 0.5)),
            Vector((cx + hw, cy + hd, z + corner_lift)),
            Vector((cx, cy + hd, z)),
            Vector((cx - hw, cy + hd, z + corner_lift)),
            Vector((cx - hw, cy, z + corner_lift * 0.5)),
        ]
        ring_verts.append([bm.verts.new(p) for p in pts])

    # Connect rings into clean quad strips
    for i in range(rings - 1):
        r0 = ring_verts[i]
        r1 = ring_verts[i + 1]
        n = len(r0)
        for j in range(n):
            bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
    # Cap top and bottom cleanly (watertight manifold)
    bm.faces.new(ring_verts[-1])
    bm.faces.new(list(reversed(ring_verts[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    roof_obj = bpy.data.objects.new(f"{prefix}_Slope", mesh)
    roof_obj.data.materials.append(mats["roof_tile"])
    col.objects.link(roof_obj)
    parts.append(roof_obj)

    # Under-eave lacquer soffit fascia
    parts.append(add_box(f"{prefix}_Soffit", (width * 0.88, depth * 0.80, height * 0.14), (cx, cy, cz + height * 0.02), mats["lacquer_dark"], col))

    # Golden upturned corner ridge ornaments (4 corners)
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(
                add_uv_sphere(
                    f"{prefix}_corner_{sx}_{sy}",
                    height * 0.13,
                    (cx + sx * width * 0.54, cy + sy * depth * 0.52, cz + height * 0.22),
                    mats["gold_glow"],
                    col,
                    segments=10,
                    ring_count=7,
                )
            )

    # Imperial golden roof spine ridge + dragon end finials + center pearl
    ridge_w = width * 0.70
    parts.append(add_box(f"{prefix}_ridge", (ridge_w, depth * 0.18, height * 0.20), (cx, cy, cz + height * 1.05), mats["imperial_gold"], col))
    for sx in (-1, 1):
        parts.append(
            add_box(
                f"{prefix}_chiwen_{sx}",
                (height * 0.26, depth * 0.20, height * 0.36),
                (cx + sx * ridge_w * 0.50, cy, cz + height * 1.20),
                mats["imperial_gold"],
                col,
                rotation=(0.0, -sx * math.radians(18), 0.0),
            )
        )
    parts.append(
        add_uv_sphere(
            f"{prefix}_orb",
            height * 0.24,
            (cx, cy, cz + height * 1.28),
            mats["gold_glow"],
            col,
            segments=12,
            ring_count=8,
        )
    )
    return parts


def build_grand_archway(name: str, y_pos: float, mats: dict, col) -> bpy.types.Object:
    """Grand 3-Bay Chinese Night-Market Paifang Archway spanning the pedestrian avenue."""
    parts: list[bpy.types.Object] = []
    # 4 columns: inner bay +/- 9 studs, outer bay +/- 18 studs
    col_xs = (-18 * S, -8.5 * S, 8.5 * S, 18 * S)
    col_h = 22 * S

    for idx, x in enumerate(col_xs):
        # Carved stone plinth base
        parts.append(add_box(f"{name}_plinth_{idx}", (3.4 * S, 3.4 * S, 2.6 * S), (x, y_pos, 1.3 * S), mats["stone_light"], col, bevel=0.06))
        # Lacquer red main pillar
        parts.append(add_cylinder(f"{name}_pillar_{idx}", 1.15 * S, col_h, (x, y_pos, 2.6 * S + col_h * 0.5), mats["lacquer_red"], col, vertices=12))
        # Gold collar rings
        for z_off in (3.0 * S, 13.5 * S, 22.5 * S):
            parts.append(add_cylinder(f"{name}_ring_{idx}_{z_off:.1f}", 1.35 * S, 0.7 * S, (x, y_pos, z_off), mats["imperial_gold"], col, vertices=12))

    # Main upper crossbeams
    parts.append(add_box(f"{name}_beam_mid", (40 * S, 2.4 * S, 2.4 * S), (0.0, y_pos, 17.5 * S), mats["lacquer_red"], col))
    parts.append(add_box(f"{name}_beam_top", (42 * S, 2.8 * S, 2.0 * S), (0.0, y_pos, 22.5 * S), mats["lacquer_dark"], col))
    # Gold fretwork lintel accents
    parts.append(add_box(f"{name}_gold_trim", (39 * S, 2.7 * S, 0.7 * S), (0.0, y_pos, 19.2 * S), mats["imperial_gold"], col))

    # Central imperial calligraphy plaque ("IMPERIAL HOT POT")
    parts.append(add_box(f"{name}_plaque_frame", (14 * S, 3.0 * S, 4.8 * S), (0.0, y_pos, 20.6 * S), mats["imperial_gold"], col, bevel=0.05))
    parts.append(add_box(f"{name}_plaque_face", (12.4 * S, 3.2 * S, 3.4 * S), (0.0, y_pos, 20.6 * S), mats["lacquer_dark"], col))

    # Three-tiered curved Chinese roofs: tall center pavilion + two flanking wing roofs
    parts.extend(build_curved_pagoda_roof(f"{name}_roof_center", (0.0, y_pos, 24.4 * S), 24 * S, 8.5 * S, 6.4 * S, mats, col))
    parts.extend(build_curved_pagoda_roof(f"{name}_roof_west", (-14.5 * S, y_pos, 20.8 * S), 13.5 * S, 6.8 * S, 4.5 * S, mats, col))
    parts.extend(build_curved_pagoda_roof(f"{name}_roof_east", (14.5 * S, y_pos, 20.8 * S), 13.5 * S, 6.8 * S, 4.5 * S, mats, col))

    # Hanging glowing red festival lanterns beneath the arch bays
    for lx, lz in ((-13.2 * S, 15.2 * S), (-4.0 * S, 15.4 * S), (4.0 * S, 15.4 * S), (13.2 * S, 15.2 * S)):
        parts.append(add_cylinder(f"{name}_lcord_{lx:.1f}", 0.12 * S, 2.2 * S, (lx, y_pos, lz + 1.6 * S), mats["imperial_gold"], col, vertices=6))
        parts.append(add_uv_sphere(f"{name}_lantern_{lx:.1f}", 1.35 * S, (lx, y_pos, lz), mats["lantern_glow"], col, segments=12, ring_count=8, scale=(1.0, 1.0, 1.25)))
        parts.append(add_cylinder(f"{name}_lcap_t_{lx:.1f}", 0.75 * S, 0.35 * S, (lx, y_pos, lz + 1.55 * S), mats["imperial_gold"], col, vertices=10))
        parts.append(add_cylinder(f"{name}_lcap_b_{lx:.1f}", 0.75 * S, 0.35 * S, (lx, y_pos, lz - 1.55 * S), mats["imperial_gold"], col, vertices=10))

    return join_objects(parts, name, col)


def build_cobblestone_avenue(mats: dict, col) -> bpy.types.Object:
    """Central lantern-lit cobblestone promenade + decorative curbs + stone pavers."""
    parts: list[bpy.types.Object] = []
    avenue_len = 224 * S
    avenue_w = 28 * S

    # Main cobblestone deck
    parts.append(add_box("Avenue_Deck", (avenue_w, avenue_len, 1.4 * S), (0.0, 0.0, -0.7 * S), mats["stone_mid"], col))
    # Central imperial red-stone carpet runner inlaid down middle of promenade
    parts.append(add_box("Avenue_CenterRunner", (8.5 * S, avenue_len - 10 * S, 0.25 * S), (0.0, 0.0, 0.05 * S), mats["stone_light"], col))

    # Stylized cobblestone bands every 12 studs for crisp top-down visual rhythm
    for y_stud in range(-96, 100, 12):
        parts.append(add_box(f"Avenue_Band_{y_stud}", (avenue_w - 2.0 * S, 1.1 * S, 0.18 * S), (0.0, y_stud * S, 0.08 * S), mats["stone_dark"], col))

    # Left and Right raised sidewalks & granite curbs separating street from plots
    for side in (-1, 1):
        cx = side * 15.5 * S
        parts.append(add_box(f"Sidewalk_{side}", (5.0 * S, avenue_len, 1.8 * S), (cx, 0.0, -0.5 * S), mats["stone_light"], col))
        # Decorative red-and-gold market planters between plot gaps
        for py in (-92 * S, -32 * S, 32 * S, 92 * S):
            parts.append(add_box(f"Planter_Base_{side}_{py:.0f}", (3.4 * S, 5.2 * S, 2.2 * S), (side * 14.8 * S, py, 1.1 * S), mats["lacquer_red"], col))
            parts.append(add_box(f"Planter_Trim_{side}_{py:.0f}", (3.7 * S, 5.5 * S, 0.45 * S), (side * 14.8 * S, py, 2.2 * S), mats["imperial_gold"], col))
            parts.append(add_uv_sphere(f"Planter_Bush_{side}_{py:.0f}", 1.9 * S, (side * 14.8 * S, py, 3.2 * S), mats["cliff_grass"], col, segments=10, ring_count=7, scale=(0.95, 1.25, 0.85)))

    return join_objects(parts, "CobblestoneAvenue", col)


def build_lantern_garlands(mats: dict, col) -> bpy.types.Object:
    """Streetlamp posts & sweeping overhead glowing lantern garlands crossing the night-market avenue."""
    parts: list[bpy.types.Object] = []
    post_ys = (-84, -52, -20, 20, 52, 84)
    post_h = 16.5 * S

    for y_st in post_ys:
        y = y_st * S
        for side in (-1, 1):
            px = side * 14.2 * S
            parts.append(add_box(f"PostBase_{side}_{y_st}", (1.8 * S, 1.8 * S, 1.8 * S), (px, y, 0.9 * S), mats["stone_dark"], col))
            parts.append(add_cylinder(f"PostPole_{side}_{y_st}", 0.48 * S, post_h, (px, y, 1.8 * S + post_h * 0.5), mats["lacquer_red"], col, vertices=8))
            parts.append(add_box(f"PostCap_{side}_{y_st}", (2.4 * S, 2.4 * S, 0.7 * S), (px, y, 1.8 * S + post_h), mats["imperial_gold"], col))

        # Overhead catenary garland wire + 7 hanging glowing lanterns spanning across X = -14..+14 studs
        num_lanterns = 7
        span = 26.0 * S
        for i in range(num_lanterns):
            t = (i + 0.5) / num_lanterns
            lx = -span * 0.5 + span * t
            sag = -3.0 * S * math.sin(math.pi * t)
            lz = 17.5 * S + sag
            parts.append(add_uv_sphere(f"GarlandLantern_{y_st}_{i}", 0.95 * S, (lx, y, lz), mats["lantern_glow"], col, segments=10, ring_count=7, scale=(1.0, 1.0, 1.2)))
            parts.append(add_cylinder(f"GarlandCapT_{y_st}_{i}", 0.52 * S, 0.25 * S, (lx, y, lz + 1.1 * S), mats["imperial_gold"], col, vertices=8))
            parts.append(add_cylinder(f"GarlandCapB_{y_st}_{i}", 0.52 * S, 0.25 * S, (lx, y, lz - 1.1 * S), mats["imperial_gold"], col, vertices=8))

        # Segmented catenary rope cable
        segs = 8
        for s_idx in range(segs):
            t0 = s_idx / segs
            t1 = (s_idx + 1) / segs
            x0, x1 = -14.2 * S + 28.4 * S * t0, -14.2 * S + 28.4 * S * t1
            z0 = 18.2 * S - 3.0 * S * math.sin(math.pi * t0)
            z1 = 18.2 * S - 3.0 * S * math.sin(math.pi * t1)
            mx, mz = (x0 + x1) * 0.5, (z0 + z1) * 0.5
            dx, dz = x1 - x0, z1 - z0
            seg_len = math.hypot(dx, dz)
            angle_y = -math.atan2(dz, dx)
            parts.append(add_box(f"Wire_{y_st}_{s_idx}", (seg_len, 0.16 * S, 0.16 * S), (mx, y, mz), mats["charcoal"], col, rotation=(0.0, angle_y, 0.0)))

    return join_objects(parts, "LanternGarlands", col)


def build_player_plot_base(plot_idx: int, side: int, y_center: float, mats: dict, col) -> bpy.types.Object:
    """Single modular Player Plot foundation (46 studs wide x 52 studs deep) facing the street."""
    parts: list[bpy.types.Object] = []
    plot_w = 46 * S
    plot_d = 52 * S
    cx = side * (18.0 * S + plot_w * 0.5)  # Inner street edge starts at X = +/- 18 studs

    # Main raised courtyard pad
    parts.append(add_box(f"Plot{plot_idx}_Slab", (plot_w, plot_d, 1.6 * S), (cx, y_center, -0.6 * S), mats["plot_starter"], col))
    # Decorative lacquer-red & gold perimeter trim frame
    parts.append(add_box(f"Plot{plot_idx}_TrimN", (plot_w + 1.0 * S, 1.2 * S, 0.6 * S), (cx, y_center + plot_d * 0.5, 0.3 * S), mats["lacquer_red"], col))
    parts.append(add_box(f"Plot{plot_idx}_TrimS", (plot_w + 1.0 * S, 1.2 * S, 0.6 * S), (cx, y_center - plot_d * 0.5, 0.3 * S), mats["lacquer_red"], col))
    # Front stone entrance apron facing central street
    street_edge_x = side * 18.5 * S
    parts.append(add_box(f"Plot{plot_idx}_FrontApron", (4.0 * S, 14.0 * S, 0.35 * S), (street_edge_x + side * 1.5 * S, y_center, 0.22 * S), mats["stone_light"], col))
    # Blue [DINE HERE!] Customer Mode entry pad marker outside storefront
    parts.append(add_box(f"Plot{plot_idx}_DineHerePad", (3.6 * S, 5.2 * S, 0.35 * S), (side * 16.0 * S, y_center + 6.5 * S, 0.45 * S), mats["pad_blue"], col))
    # Starter green claim/expand tycoon pad marker at entrance
    parts.append(add_box(f"Plot{plot_idx}_StarterPad", (4.2 * S, 4.2 * S, 0.35 * S), (side * 22.5 * S, y_center - 5.0 * S, 0.38 * S), mats["pad_green"], col))
    # Rear logistics dock loading apron (meets Rear Service Road at X = +/- 64 studs)
    rear_edge_x = side * (18.0 * S + plot_w)
    parts.append(add_box(f"Plot{plot_idx}_RearDock", (5.5 * S, 16.0 * S, 0.5 * S), (rear_edge_x - side * 2.2 * S, y_center, 0.35 * S), mats["stone_dark"], col))
    parts.append(add_box(f"Plot{plot_idx}_DockBumper", (0.9 * S, 15.0 * S, 0.9 * S), (rear_edge_x - side * 0.2 * S, y_center, 0.65 * S), mats["imperial_gold"], col))

    # Corner stone lantern pillars marking plot bounds
    for sy in (-1, 1):
        px = side * 19.2 * S
        py = y_center + sy * (plot_d * 0.46)
        parts.append(add_box(f"Plot{plot_idx}_Pillar_{sy}", (1.8 * S, 1.8 * S, 4.2 * S), (px, py, 2.1 * S), mats["lacquer_red"], col))
        parts.append(add_box(f"Plot{plot_idx}_Lantern_{sy}", (1.5 * S, 1.5 * S, 1.5 * S), (px, py, 4.8 * S), mats["lantern_glow"], col))

    return join_objects(parts, f"PlotBase_{plot_idx}", col)


def build_logistics_corridor(side: int, mats: dict, col) -> list[bpy.types.Object]:
    """Build all 4 Harbor-to-Cliff rear logistics lanes on one side (West=-1 or East=+1)."""
    tag = "West" if side < 0 else "East"
    corridor_len = 232 * S
    created: list[bpy.types.Object] = []

    # --- LANE 1: Rear Service Road (Lv 1-7), X = 64..84 studs ---
    road_parts: list[bpy.types.Object] = []
    road_x = side * 74 * S
    road_parts.append(add_box(f"Road_{tag}_Asphalt", (20 * S, corridor_len, 1.4 * S), (road_x, 0.0, -0.75 * S), mats["asphalt"], col))
    # Yellow dashed center line
    for y_st in range(-106, 108, 12):
        road_parts.append(add_box(f"Road_{tag}_Dash_{y_st}", (0.8 * S, 6.0 * S, 0.14 * S), (road_x, y_st * S, 0.02 * S), mats["road_stripe"], col))
    # Quay curb separating road from canal
    road_parts.append(add_box(f"Road_{tag}_QuayWall", (3.2 * S, corridor_len, 3.6 * S), (side * 85.2 * S, 0.0, -1.2 * S), mats["stone_mid"], col))
    created.append(join_objects(road_parts, f"RearServiceRoad_{tag}", col))

    # --- LANE 2: Canal & Cargo Pier (Lv 8-10), X = 86..122 studs ---
    canal_parts: list[bpy.types.Object] = []
    canal_x = side * 104 * S
    canal_parts.append(add_box(f"Canal_{tag}_Water", (36 * S, corridor_len, 1.2 * S), (canal_x, 0.0, -2.6 * S), mats["water_canal"], col))
    # Subtle water foam edge lines along quay walls
    canal_parts.append(add_box(f"Canal_{tag}_FoamInner", (1.2 * S, corridor_len, 0.12 * S), (side * 87.4 * S, 0.0, -1.96 * S), mats["water_foam"], col))
    canal_parts.append(add_box(f"Canal_{tag}_FoamOuter", (1.2 * S, corridor_len, 0.12 * S), (side * 120.6 * S, 0.0, -1.96 * S), mats["water_foam"], col))

    # 3 Timber-and-Steel Cargo Piers jutting out behind each plot (Y = -64, 0, +64)
    for idx, py_st in enumerate((-64, 0, 64), start=1):
        py = py_st * S
        pier_x = side * 93 * S
        canal_parts.append(add_box(f"Pier_{tag}_{idx}_Deck", (13 * S, 18 * S, 1.0 * S), (pier_x, py, -0.55 * S), mats["wood_warm"], col))
        # Pier pilings down into canal
        for dx in (-4.5 * S, 4.5 * S):
            for dy in (-7.5 * S, 7.5 * S):
                canal_parts.append(add_cylinder(f"Pier_{tag}_{idx}_Pile_{dx:.0f}_{dy:.0f}", 0.65 * S, 3.2 * S, (pier_x + dx, py + dy, -1.8 * S), mats["wood_dark"], col, vertices=8))
        # Yellow steel harbor cargo crane frame on outer corner of each pier
        crane_x = side * 96.5 * S
        crane_y = py + 5.5 * S
        canal_parts.append(add_box(f"Crane_{tag}_{idx}_Tower", (2.0 * S, 2.0 * S, 12.0 * S), (crane_x, crane_y, 5.5 * S), mats["imperial_gold"], col))
        canal_parts.append(add_box(f"Crane_{tag}_{idx}_Boom", (14.0 * S, 1.6 * S, 1.5 * S), (crane_x + side * 3.0 * S, crane_y, 11.2 * S), mats["imperial_gold"], col))
        canal_parts.append(add_box(f"Crane_{tag}_{idx}_Cab", (2.8 * S, 2.8 * S, 2.6 * S), (crane_x, crane_y, 9.2 * S), mats["lacquer_red"], col))

    created.append(join_objects(canal_parts, f"CanalAndPiers_{tag}", col))

    # --- LANE 3: Cliffside Airfield & Runway (Lv 11-12), X = 122..166 studs ---
    cliff_parts: list[bpy.types.Object] = []
    # Stepped rock cliff rising above canal
    cliff_parts.append(add_box(f"Cliff_{tag}_LowerRock", (46 * S, corridor_len, 14 * S), (side * 145 * S, 0.0, 4.0 * S), mats["cliff_rock"], col, bevel=0.35))
    cliff_parts.append(add_box(f"Cliff_{tag}_GrassTop", (44 * S, corridor_len - 4 * S, 1.4 * S), (side * 145 * S, 0.0, 11.4 * S), mats["cliff_grass"], col))
    # Paved airstrip runway running along Y
    runway_x = side * 142 * S
    cliff_parts.append(add_box(f"Runway_{tag}_Deck", (20 * S, corridor_len - 18 * S, 0.7 * S), (runway_x, 0.0, 12.25 * S), mats["asphalt"], col))
    # Runway center dashes & threshold piano keys
    for y_st in range(-92, 96, 14):
        cliff_parts.append(add_box(f"Runway_{tag}_Stripe_{y_st}", (1.2 * S, 7.0 * S, 0.14 * S), (runway_x, y_st * S, 12.62 * S), mats["warm_cream"], col))
    for end_y in (-100 * S, 100 * S):
        for dx_st in (-6, -2, 2, 6):
            cliff_parts.append(add_box(f"Runway_{tag}_Key_{end_y:.0f}_{dx_st}", (1.8 * S, 6.0 * S, 0.14 * S), (runway_x + dx_st * S, end_y, 12.62 * S), mats["warm_cream"], col))
    # Airfield control pagoda-tower at north end of cliff
    tx, ty = side * 158 * S, 72 * S
    cliff_parts.append(add_box(f"AirTower_{tag}_Shaft", (7 * S, 7 * S, 14 * S), (tx, ty, 19 * S), mats["warm_cream"], col))
    cliff_parts.append(add_box(f"AirTower_{tag}_Glass", (9 * S, 9 * S, 4.2 * S), (tx, ty, 27.5 * S), mats["orbital_cyan"], col))
    cliff_parts.extend(build_curved_pagoda_roof(f"AirTower_{tag}_Roof", (tx, ty, 30.0 * S), 13 * S, 13 * S, 4.5 * S, mats, col))
    created.append(join_objects(cliff_parts, f"CliffAirfield_{tag}", col))

    # --- LANE 4: Orbital Beam Pad (Lv 13), X = 172..204 studs (upper cliff terrace) ---
    orb_parts: list[bpy.types.Object] = []
    orb_x = side * 184 * S
    # Upper cliff mesa pedestal
    orb_parts.append(add_box(f"OrbMesa_{tag}_Rock", (36 * S, 76 * S, 24 * S), (orb_x, 0.0, 9.0 * S), mats["cliff_rock"], col, bevel=0.45))
    # Octagonal high-tech Imperial Orbital Landing Pad
    orb_parts.append(add_cylinder(f"OrbPad_{tag}_Base", 15.5 * S, 2.2 * S, (orb_x, 0.0, 22.0 * S), mats["charcoal"], col, vertices=8))
    orb_parts.append(add_cylinder(f"OrbPad_{tag}_GoldRing", 13.8 * S, 0.5 * S, (orb_x, 0.0, 23.2 * S), mats["imperial_gold"], col, vertices=8))
    orb_parts.append(add_cylinder(f"OrbPad_{tag}_PurpleRing", 10.5 * S, 0.55 * S, (orb_x, 0.0, 23.3 * S), mats["orbital_purple"], col, vertices=16))
    orb_parts.append(add_cylinder(f"OrbPad_{tag}_CyanCore", 6.2 * S, 0.6 * S, (orb_x, 0.0, 23.4 * S), mats["orbital_cyan"], col, vertices=16))
    # 4 Tall Imperial-SciFi Energy Pylons around the pad
    for p_idx in range(4):
        ang = math.radians(45 + 90 * p_idx)
        px = orb_x + math.cos(ang) * 14.2 * S
        py = math.sin(ang) * 14.2 * S
        orb_parts.append(add_box(f"OrbPylon_{tag}_{p_idx}_Post", (2.2 * S, 2.2 * S, 11.5 * S), (px, py, 28.0 * S), mats["lacquer_red"], col))
        orb_parts.append(add_box(f"OrbPylon_{tag}_{p_idx}_Gold", (2.6 * S, 2.6 * S, 1.4 * S), (px, py, 33.8 * S), mats["imperial_gold"], col))
        orb_parts.append(add_uv_sphere(f"OrbPylon_{tag}_{p_idx}_Beacon", 1.5 * S, (px, py, 35.8 * S), mats["orbital_cyan"], col, segments=12, ring_count=8))

    created.append(join_objects(orb_parts, f"OrbitalBeamPad_{tag}", col))
    return created


def build_batch1_world() -> dict:
    reset_scene()
    mats = build_standard_materials()
    col_world = get_or_create_collection("Batch1_World")

    # 1. Central Cobblestone Night-Market Street + Solid Landscaped Ground Under All 6 Plots
    build_cobblestone_avenue(mats, col_world)

    # Solid continuous terrain slab spanning under all 6 plots & landscaped side alleys (zero void gaps)
    ground_parts: list[bpy.types.Object] = []
    ground_parts.append(add_box("TownBase_MainSlab", (168 * S, 232 * S, 2.2 * S), (0.0, 0.0, -2.1 * S), mats["stone_dark"], col_world))
    for side in (-1, 1):
        # Landscaped garden strips between Plot 1-2, 2-3 (Y = -32, +32) and end caps (Y = -98, +98)
        for ay_st in (-98, -32, 32, 98):
            ay = ay_st * S
            ground_parts.append(add_box(f"AlleyGrass_{side}_{ay_st}", (44 * S, 10.5 * S, 0.6 * S), (side * 41 * S, ay, -0.75 * S), mats["cliff_grass"], col_world))
            # Stylized bamboo grove clusters in side alleys
            for bx_st in (26, 40, 54):
                bx = side * bx_st * S
                ground_parts.append(add_cylinder(f"Bamboo_{side}_{ay_st}_{bx_st}_a", 0.55 * S, 9.5 * S, (bx, ay - 1.2 * S, 4.4 * S), mats["jade_green"], col_world, vertices=8))
                ground_parts.append(add_cylinder(f"Bamboo_{side}_{ay_st}_{bx_st}_b", 0.45 * S, 7.5 * S, (bx + side * 1.4 * S, ay + 1.1 * S, 3.4 * S), mats["vibrant_green"], col_world, vertices=8))
                ground_parts.append(add_uv_sphere(f"BambooCanopy_{side}_{ay_st}_{bx_st}", 2.6 * S, (bx, ay, 9.6 * S), mats["cliff_grass"], col_world, segments=10, ring_count=7, scale=(1.2, 1.0, 0.75)))
    join_objects(ground_parts, "GroundAlleyTerrain", col_world)

    # 2. South & North Grand Imperial Paifang Archways
    build_grand_archway("GrandArchway_South", -104 * S, mats, col_world)
    build_grand_archway("GrandArchway_North", 104 * S, mats, col_world)

    # 3. Overhead Lantern Garlands & Street Lamps
    build_lantern_garlands(mats, col_world)

    # 4. 6 Player Plots (1-3 on West, 4-6 on East)
    plot_ys = (-64 * S, 0.0, 64 * S)
    for i, py in enumerate(plot_ys, start=1):
        build_player_plot_base(i, -1, py, mats, col_world)
    for i, py in enumerate(plot_ys, start=4):
        build_player_plot_base(i, 1, py, mats, col_world)

    # 5. Flanking Rear Harbor-to-Cliff Logistics Corridors (West & East)
    build_logistics_corridor(-1, mats, col_world)
    build_logistics_corridor(1, mats, col_world)

    # Audit every mesh against Roblox < 20,000 tris budget
    audit = audit_scene_meshes(max_tris_per_object=20000)
    return audit


def main() -> int:
    do_export = "--export" in sys.argv or "--export-only" in sys.argv
    export_only = "--export-only" in sys.argv
    audit = build_batch1_world()

    render_dir = REPO_ROOT / "assets" / "renders" / "batch1"
    render_dir.mkdir(parents=True, exist_ok=True)
    audit_path = render_dir / "batch1_audit.json"
    audit_path.write_text(json.dumps(audit, indent=2), encoding="utf-8")

    if not export_only:
        # 3 distinct camera angles + automatic wireframe pass on 3/4 Isometric
        cameras = [
            ("front", (0.0, -172 * S, 20 * S), 34.0),
            ("iso", (205 * S, -220 * S, 168 * S), 30.0),
            ("rear_logistics", (248 * S, -148 * S, 82 * S), 28.0),
        ]
        render_multi_angle_views(
            out_dir=render_dir,
            prefix="batch1",
            target=(12 * S, 0.0, 6.0 * S),
            cameras=cameras,
            width=1120,
            height=700,
            samples=20,
        )

    if do_export:
        export_dir = REPO_ROOT / "assets" / "exports" / "batch1"
        export_dir.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(
            filepath=str(export_dir / "batch1_world.glb"),
            export_format="GLB",
            use_selection=False,
            export_yup=True,
            export_apply=True,
            export_materials="EXPORT",
        )
        print(f"Exported approved GLB: {export_dir / 'batch1_world.glb'}")

    print(f"Batch 1 complete: {len(audit['objects'])} meshes, {audit['total_tris']:,} total tris, {len(audit['over_budget'])} over budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
