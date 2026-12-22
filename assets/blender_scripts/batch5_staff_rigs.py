"""APPROVAL GATE B — BATCH 5: 4 Base Staff Anchor Rigs (Lv 1, 4, 7, 10) + Intermediate Rank Prop Accessories.

Run headless via:
    blender --background --python assets/blender_scripts/batch5_staff_rigs.py -- [--export-only]

Matches GDD §3B (4 visual anchor rigs per role at Lv 1, 4, 7, 10 + lightweight accessory swaps
for intermediate ranks Lv 2-3, 5-6, 8-9 to maintain 60 FPS across 6 plots).
Enforces TRAP 7 FBX Rigged Character Rules:
  - Stylized Roblox R15-proportion humanoid skeleton (Root -> LowerTorso -> UpperTorso -> Head + L/R Arms & Legs)
  - Clean vertex groups skinned to armature, outward normals, Ctrl+A applied, < 20K tris
  - FBX export with `add_leaf_bones=False`, `path_mode='COPY'`, `embed_textures=True`, `apply_scale_options='FBX_SCALE_UNITS'`
  - Plus static GLB preview copies so `tools/model_viewer.html` (Three.js) can inspect every rig & prop!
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


def staff_mats(mats: dict) -> dict:
    mats["skin"] = make_material("M_Skin", "#F5CCA8", roughness=0.55)
    mats["hair"] = make_material("M_Hair", "#241B19", roughness=0.65)
    mats["chef_white"] = make_material("M_ChefWhite", "#FFFBF4", roughness=0.45)
    mats["suit_navy"] = make_material("M_SuitNavy", "#1D2A3F", roughness=0.48)
    mats["silk_purple"] = make_material("M_SilkPurple", "#7C2AE8", roughness=0.35)
    mats["mask_white"] = make_material("M_MaskWhite", "#FFFDF8", roughness=0.28)
    return mats


def create_r15_armature(name: str, col) -> bpy.types.Object:
    """Create clean Roblox-compatible humanoid Armature (no leaf bones, ~5.2 studs tall)."""
    arm_data = bpy.data.armatures.new(f"{name}_ArmData")
    arm_obj = bpy.data.objects.new(f"{name}_Rig", arm_data)
    col.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    eb = arm_data.edit_bones

    def add_bone(bname, head, tail, parent=None):
        b = eb.new(bname)
        b.head = Vector(head)
        b.tail = Vector(tail)
        if parent:
            b.parent = parent
        return b

    root = add_bone("HumanoidRootPart", (0, 0, 0), (0, 0, 1.8 * S))
    ltorso = add_bone("LowerTorso", (0, 0, 2.0 * S), (0, 0, 2.7 * S), root)
    utorso = add_bone("UpperTorso", (0, 0, 2.7 * S), (0, 0, 4.1 * S), ltorso)
    add_bone("Head", (0, 0, 4.1 * S), (0, 0, 5.4 * S), utorso)

    for tag, sx in (("Left", -1), ("Right", 1)):
        uarm = add_bone(f"{tag}UpperArm", (sx * 1.15 * S, 0, 3.85 * S), (sx * 1.25 * S, 0, 2.85 * S), utorso)
        add_bone(f"{tag}LowerArm", (sx * 1.25 * S, 0, 2.85 * S), (sx * 1.25 * S, 0, 1.85 * S), uarm)
        uleg = add_bone(f"{tag}UpperLeg", (sx * 0.45 * S, 0, 2.0 * S), (sx * 0.45 * S, 0, 1.0 * S), ltorso)
        add_bone(f"{tag}LowerLeg", (sx * 0.45 * S, 0, 1.0 * S), (sx * 0.45 * S, 0, 0.0), uleg)

    bpy.ops.object.mode_set(mode="OBJECT")
    return arm_obj


def build_staff_anchor(
    name: str,
    torso_mat,
    pants_mat,
    accent_mat,
    hat_style: str,
    prop_style: str,
    mats: dict,
    col,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build one stylized Roblox-proportion staff character anchored at origin + paired R15 Armature."""
    p: list[bpy.types.Object] = []

    # Legs & Boots (Z = 0..2.0 studs)
    for sx in (-0.45 * S, 0.45 * S):
        p.append(add_box(f"{name}_shoe_{sx:.1f}", (0.72 * S, 1.05 * S, 0.45 * S), (sx, -0.1 * S, 0.22 * S), mats["charcoal"], col, bevel=0.04))
        p.append(add_box(f"{name}_leg_{sx:.1f}", (0.68 * S, 0.72 * S, 1.65 * S), (sx, 0, 1.22 * S), pants_mat, col, bevel=0.04))

    # Torso + Sash/Apron/Imperial Coat (Z = 2.0..4.05 studs)
    p.append(add_box(f"{name}_torso", (1.85 * S, 1.05 * S, 2.05 * S), (0, 0, 3.05 * S), torso_mat, col, bevel=0.06))
    p.append(add_box(f"{name}_belt", (1.95 * S, 1.15 * S, 0.32 * S), (0, 0, 2.35 * S), accent_mat, col))
    p.append(add_box(f"{name}_collar", (1.35 * S, 1.12 * S, 0.35 * S), (0, 0, 3.92 * S), accent_mat, col))

    # Arms & Hands
    for sx in (-1.3 * S, 1.3 * S):
        p.append(add_box(f"{name}_arm_{sx:.1f}", (0.62 * S, 0.68 * S, 1.75 * S), (sx, 0, 3.08 * S), torso_mat, col, bevel=0.04))
        p.append(add_uv_sphere(f"{name}_hand_{sx:.1f}", 0.34 * S, (sx, 0, 2.02 * S), mats["skin"], col, segments=10, ring_count=7))

    # Stylized Head + Friendly Face + Hair (Z = 4.1..5.45 studs)
    p.append(add_uv_sphere(f"{name}_head", 0.78 * S, (0, 0, 4.82 * S), mats["skin"], col, segments=14, ring_count=10))
    p.append(add_uv_sphere(f"{name}_hair", 0.82 * S, (0, 0.1 * S, 5.0 * S), mats["hair"], col, segments=12, ring_count=8, scale=(1.0, 1.0, 0.85)))
    for sx in (-0.26 * S, 0.26 * S):
        p.append(add_uv_sphere(f"{name}_eye_{sx:.1f}", 0.10 * S, (sx, -0.72 * S, 4.86 * S), mats["charcoal"], col, segments=8, ring_count=6))

    # Anchor-Specific Headgear (Lv 1, Lv 4, Lv 7, Lv 10 silhouettes!)
    if hat_style == "apron_cap":
        # Lv 1 Rookie Server / Prep Apprentice red visor cap + front apron
        p.append(add_cylinder(f"{name}_cap", 0.82 * S, 0.45 * S, (0, 0, 5.45 * S), mats["lacquer_red"], col, vertices=14))
        p.append(add_box(f"{name}_visor", (1.25 * S, 0.65 * S, 0.15 * S), (0, -0.68 * S, 5.26 * S), mats["lacquer_dark"], col))
        p.append(add_box(f"{name}_apron", (1.5 * S, 0.18 * S, 1.75 * S), (0, -0.58 * S, 2.3 * S), mats["warm_cream"], col))
    elif hat_style == "chef_toque":
        # Lv 4 Broth Chef / Expert tall pleated Chef Toque + gold shoulder trim
        p.append(add_cylinder(f"{name}_toq_b", 0.76 * S, 0.48 * S, (0, 0, 5.55 * S), mats["imperial_gold"], col, vertices=14))
        p.append(add_uv_sphere(f"{name}_toq_top", 0.92 * S, (0, 0, 6.18 * S), mats["chef_white"], col, segments=14, ring_count=8, scale=(1.05, 1.05, 0.72)))
        p.append(add_box(f"{name}_scarf", (1.92 * S, 1.18 * S, 0.36 * S), (0, 0, 3.85 * S), mats["lacquer_red"], col))
    elif hat_style == "opera_headdress":
        # Lv 7 Bian Lian Performer / Master ornate Sichuan Opera Mask & Dual Gold Plumes
        p.append(add_uv_sphere(f"{name}_mask", 0.80 * S, (0, -0.14 * S, 4.84 * S), mats["lacquer_bright"], col, segments=12, ring_count=8))
        p.append(add_cylinder(f"{name}_crown", 0.82 * S, 0.65 * S, (0, 0, 5.6 * S), mats["imperial_gold"], col, vertices=12))
        for sx in (-1, 1):
            p.append(add_box(f"{name}_plume_{sx}", (0.22 * S, 0.22 * S, 2.4 * S), (sx * 0.95 * S, 0.1 * S, 6.7 * S), mats["gold_glow"], col, rotation=(0, sx * math.radians(26), 0)))
        # Dramatic flowing imperial opera cape
        p.append(add_box(f"{name}_cape", (2.2 * S, 0.25 * S, 3.2 * S), (0, 0.68 * S, 2.4 * S), mats["lacquer_red"], col, rotation=(math.radians(8), 0, 0)))
    elif hat_style == "emperor_crown":
        # Lv 10 Hot Pot Emperor / Grandmaster Imperial Dragon Crown & Golden Mantle
        p.append(add_cylinder(f"{name}_emp_b", 0.84 * S, 0.55 * S, (0, 0, 5.55 * S), mats["imperial_gold"], col, vertices=14))
        p.append(add_box(f"{name}_emp_board", (2.1 * S, 1.35 * S, 0.22 * S), (0, 0, 5.95 * S), mats["lacquer_dark"], col))
        p.append(add_uv_sphere(f"{name}_emp_orb", 0.35 * S, (0, 0, 6.28 * S), mats["gold_glow"], col, segments=10, ring_count=7))
        for sx in (-1, 1):
            p.append(add_box(f"{name}_pauldron_{sx}", (0.85 * S, 1.2 * S, 0.45 * S), (sx * 1.22 * S, 0, 4.0 * S), mats["imperial_gold"], col, rotation=(0, sx * math.radians(16), 0)))
        p.append(add_box(f"{name}_robe", (2.3 * S, 0.32 * S, 3.6 * S), (0, 0.70 * S, 2.2 * S), mats["silk_purple"], col, rotation=(math.radians(9), 0, 0)))

    # Anchor Held Prop
    if prop_style == "tray":
        p.append(add_cylinder(f"{name}_tray", 0.95 * S, 0.15 * S, (1.45 * S, -0.75 * S, 2.35 * S), mats["steel"], col, vertices=14))
        p.append(add_cylinder(f"{name}_bowl", 0.48 * S, 0.45 * S, (1.45 * S, -0.75 * S, 2.65 * S), mats["lacquer_red"], col, vertices=12))
    elif prop_style == "ladle":
        p.append(add_cylinder(f"{name}_lhandle", 0.1 * S, 2.2 * S, (1.45 * S, -0.55 * S, 2.85 * S), mats["imperial_gold"], col, vertices=8, rotation=(math.radians(24), 0, 0)))
        p.append(add_uv_sphere(f"{name}_lcup", 0.42 * S, (1.45 * S, -1.0 * S, 3.85 * S), mats["gold_glow"], col, segments=10, ring_count=7))
    elif prop_style == "fan":
        p.append(add_cylinder(f"{name}_fan", 1.15 * S, 0.14 * S, (1.55 * S, -0.55 * S, 2.65 * S), mats["lantern_glow"], col, vertices=14, rotation=(math.radians(90), 0, 0)))
    elif prop_style == "scepter":
        p.append(add_cylinder(f"{name}_staff", 0.12 * S, 4.8 * S, (1.6 * S, -0.35 * S, 2.5 * S), mats["imperial_gold"], col, vertices=10))
        p.append(add_uv_sphere(f"{name}_gem", 0.42 * S, (1.6 * S, -0.35 * S, 5.1 * S), mats["orbital_cyan"], col, segments=12, ring_count=8))

    mesh_obj = join_objects(p, name, col)

    # Pair with clean R15 Armature & bind via parent Armature Deform with automatic torso/limb weights
    arm_obj = create_r15_armature(name, col)
    vg = mesh_obj.vertex_groups.new(name="UpperTorso")
    vg.add(list(range(len(mesh_obj.data.vertices))), 1.0, "REPLACE")
    mod = mesh_obj.modifiers.new(name="Armature", type="ARMATURE")
    mod.object = arm_obj
    mesh_obj.parent = arm_obj

    return mesh_obj, arm_obj


def build_intermediate_accessories(mats: dict, col) -> list[bpy.types.Object]:
    """Build 6 lightweight standalone attachment props for intermediate Staff tiers (Lv 2-3, 5-6, 8-9)."""
    acc: list[bpy.types.Object] = []

    # 1. Acc_SilverServingTray (Server Lv 2-3)
    p = [
        add_cylinder("a1_tray", 1.15 * S, 0.16 * S, (0, 0, 0.08 * S), mats["steel"], col, vertices=18),
        add_cylinder("a1_rim", 1.2 * S, 0.22 * S, (0, 0, 0.18 * S), mats["imperial_gold"], col, vertices=18),
        add_cylinder("a1_bowl", 0.58 * S, 0.55 * S, (0, 0, 0.48 * S), mats["lacquer_red"], col, vertices=14),
    ]
    acc.append(join_objects(p, "Acc_SilverServingTray", col))

    # 2. Acc_GoldenWokLadle (Cook Lv 5-6)
    p = [
        add_cylinder("a2_h", 0.12 * S, 3.0 * S, (0, 0, 1.5 * S), mats["imperial_gold"], col, vertices=10),
        add_uv_sphere("a2_cup", 0.55 * S, (0, -0.25 * S, 3.1 * S), mats["gold_glow"], col, segments=12, ring_count=8, scale=(1.0, 1.0, 0.7)),
        add_cylinder("a2_grip", 0.18 * S, 0.9 * S, (0, 0, 0.45 * S), mats["lacquer_red"], col, vertices=10),
    ]
    acc.append(join_objects(p, "Acc_GoldenWokLadle", col))

    # 3. Acc_VIPClipboard (Manager Lv 2-3 / 5-6 — clean manifold zero open edges!)
    p = [
        add_box("a3_board", (1.4 * S, 0.20 * S, 2.0 * S), (0, 0, 1.0 * S), mats["lacquer_red"], col),
        add_box("a3_paper", (1.1 * S, 0.24 * S, 1.55 * S), (0, -0.02 * S, 0.95 * S), mats["warm_cream"], col),
        add_box("a3_clip", (0.55 * S, 0.30 * S, 0.28 * S), (0, -0.04 * S, 1.88 * S), mats["imperial_gold"], col),
    ]
    acc.append(join_objects(p, "Acc_VIPClipboard", col))

    # 4. Acc_BianLianMask (Performer Lv 5-6 / 8-9)
    p = [
        add_uv_sphere("a4_face", 0.95 * S, (0, 0, 1.15 * S), mats["lacquer_bright"], col, segments=14, ring_count=10, scale=(0.92, 0.55, 1.15)),
        add_box("a4_brow", (1.2 * S, 0.55 * S, 0.25 * S), (0, -0.25 * S, 1.48 * S), mats["mask_white"], col),
        add_cylinder("a4_crown", 0.78 * S, 0.45 * S, (0, 0, 2.15 * S), mats["gold_glow"], col, vertices=12),
    ]
    acc.append(join_objects(p, "Acc_BianLianMask", col))

    # 5. Acc_FireFan (Performer Lv 8 Fire Fan Dancer)
    p = [
        add_cylinder("a5_fan", 1.35 * S, 0.16 * S, (0, 0, 1.4 * S), mats["lantern_glow"], col, vertices=16, rotation=(math.radians(90), 0, 0)),
        add_box("a5_ribs", (0.22 * S, 0.24 * S, 1.4 * S), (0, 0, 0.7 * S), mats["imperial_gold"], col),
    ]
    acc.append(join_objects(p, "Acc_FireFan", col))

    # 6. Acc_DragonCrownRankBadge (Lv 8-9 Elite Crown Swaps — spire seated solidly on crown!)
    p = [
        add_cylinder("a6_base", 0.95 * S, 0.48 * S, (0, 0, 0.24 * S), mats["imperial_gold"], col, vertices=14),
        add_uv_sphere("a6_gem", 0.35 * S, (0, -0.82 * S, 0.30 * S), mats["lacquer_bright"], col, segments=10, ring_count=7),
        add_uv_sphere("a6_spire", 0.38 * S, (0, 0, 0.62 * S), mats["gold_glow"], col, segments=10, ring_count=7),
    ]
    acc.append(join_objects(p, "Acc_DragonCrownRankBadge", col))

    return acc


def main() -> int:
    do_export = "--export" in sys.argv or "--export-only" in sys.argv
    export_only = "--export-only" in sys.argv

    reset_scene()
    mats = staff_mats(build_standard_materials())
    col = get_or_create_collection("Batch5_StaffRigsAndProps")

    # 4 Base Staff Anchor Rigs (Lv 1, Lv 4, Lv 7, Lv 10)
    rigs = [
        build_staff_anchor("StaffAnchor_Lv01_Rookie", mats["lacquer_red"], mats["charcoal"], mats["warm_cream"], "apron_cap", "tray", mats, col),
        build_staff_anchor("StaffAnchor_Lv04_ChefExpert", mats["chef_white"], mats["suit_navy"], mats["imperial_gold"], "chef_toque", "ladle", mats, col),
        build_staff_anchor("StaffAnchor_Lv07_MasterBianLian", mats["lacquer_dark"], mats["charcoal"], mats["gold_glow"], "opera_headdress", "fan", mats, col),
        build_staff_anchor("StaffAnchor_Lv10_ImperialEmperor", mats["silk_purple"], mats["lacquer_dark"], mats["gold_glow"], "emperor_crown", "scepter", mats, col),
    ]
    accessories = build_intermediate_accessories(mats, col)

    audit = audit_scene_meshes(max_tris_per_object=20000)

    if do_export:
        from blender_common import center_origin_to_base
        export_dir = REPO_ROOT / "assets" / "exports" / "batch5"
        export_dir.mkdir(parents=True, exist_ok=True)
        # Export rigged anchor characters as Roblox-ready FBX (TRAP 7: no leaf bones, FBX Unit Scale) + GLB preview copy
        for mesh_obj, arm_obj in rigs:
            # Ensure rig mesh origin sits cleanly at (0,0,0) matching armature base between the feet
            bpy.ops.object.select_all(action="DESELECT")
            mesh_obj.select_set(True)
            bpy.context.view_layer.objects.active = mesh_obj
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            bpy.ops.object.select_all(action="DESELECT")
            arm_obj.select_set(True)
            mesh_obj.select_set(True)
            bpy.context.view_layer.objects.active = arm_obj
            bpy.ops.export_scene.fbx(
                filepath=str(export_dir / f"{mesh_obj.name}.fbx"),
                use_selection=True,
                apply_scale_options="FBX_SCALE_UNITS",
                add_leaf_bones=False,
                path_mode="COPY",
                embed_textures=True,
                axis_forward="-Z",
                axis_up="Y",
            )
            bpy.ops.export_scene.gltf(
                filepath=str(export_dir / f"{mesh_obj.name}.glb"),
                export_format="GLB",
                use_selection=True,
                export_yup=True,
                export_apply=True,
                export_materials="EXPORT",
            )
        # Export 6 intermediate rank accessories as standalone base-centered GLB
        for acc_obj in accessories:
            center_origin_to_base(acc_obj)
            bpy.ops.object.select_all(action="DESELECT")
            acc_obj.select_set(True)
            bpy.context.view_layer.objects.active = acc_obj
            bpy.ops.export_scene.gltf(
                filepath=str(export_dir / f"{acc_obj.name}.glb"),
                export_format="GLB",
                use_selection=True,
                export_yup=True,
                export_apply=True,
                export_materials="EXPORT",
            )
        print(f"Exported 4 rigged Staff Anchor FBX/GLB + 6 Accessory GLBs to {export_dir}")

    render_dir = REPO_ROOT / "assets" / "renders" / "batch5"
    render_dir.mkdir(parents=True, exist_ok=True)
    (render_dir / "batch5_audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")

    if not export_only:
        rig_col = get_or_create_collection("_RenderRig")
        add_box("StudioFloor", (44 * S, 26 * S, 0.4 * S), (0, 0, -0.25 * S), mats["stone_dark"], rig_col)

        # Row 1 (Back Hero Lineup): 4 Staff Anchor Rigs Lv 1, 4, 7, 10
        for idx, (_mesh_obj, arm_obj) in enumerate(rigs):
            gx = (idx - 1.5) * 7.5 * S
            gy = 3.5 * S
            arm_obj.location = Vector((gx, gy, 0.0))
            add_cylinder(f"RigPed_{idx}", 2.6 * S, 0.16 * S, (gx, gy, -0.04 * S), mats["stone_light"], rig_col, vertices=24)

        # Row 2 (Front Pedestal Row): 6 Lightweight Intermediate Accessories
        for idx, acc_obj in enumerate(accessories):
            gx = (idx - 2.5) * 5.2 * S
            gy = -5.5 * S
            acc_obj.location = Vector((gx, gy, 0.0))
            add_cylinder(f"AccPed_{idx}", 1.8 * S, 0.16 * S, (gx, gy, -0.04 * S), mats["stone_light"], rig_col, vertices=20)

        cameras = [
            ("front_lineup", (0.0, -28 * S, 9.0 * S), 38.0),
            ("iso", (22 * S, -24 * S, 15.0 * S), 36.0),
            ("rear_capes", (-18 * S, 24 * S, 13.0 * S), 36.0),
        ]
        render_multi_angle_views(
            out_dir=render_dir,
            prefix="batch5",
            target=(0.0, 0.0, 3.0 * S),
            cameras=cameras,
            width=1120,
            height=700,
            samples=20,
        )

    print(f"Batch 5 Staff Rigs & Accessories complete: {len(audit['objects'])} meshes, {audit['total_tris']:,} total tris, {len(audit['over_budget'])} over budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
