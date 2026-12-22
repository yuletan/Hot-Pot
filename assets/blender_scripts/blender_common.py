"""Shared Blender 4.0+ Python (bpy) utilities for Imperial Hot Pot Tycoon (Gate B).

Enforces Roblox Studio import discipline (TRAP 7):
- Scale: 1 Roblox stud = 0.28 meters (we model in meters with stud helper `S = 0.28`)
- Clean watertight manifold meshes with outward normals
- Ctrl+A Apply All Transforms (location/rotation/scale baked cleanly)
- Strict < 20,000 triangles per mesh object budget verification
- Stylized warm Imperial Chinese Hot Pot palette materials (Principled BSDF)
- Multi-angle Cycles/Workbench headless studio preview renderer (Front, 3/4 Iso,
  Side/Back, and Wireframe + Tri-Count overlay contact sheet via Pillow).
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import Iterable

import bpy
import bmesh
from mathutils import Vector, Euler

# 1 Roblox stud = 0.28 meters
STUD = 0.28

# Locked Stylized Imperial Hot Pot Palette (linearized sRGB helper below)
HEX_PALETTE = {
    "lacquer_red": "#8B1E14",
    "lacquer_red_bright": "#B82A1C",
    "lacquer_dark": "#4E100A",
    "warm_cream": "#FFF5E4",
    "imperial_gold": "#F5B841",
    "gold_bright": "#FFD873",
    "vibrant_green": "#4EE44E",
    "jade_green": "#2E8B57",
    "charcoal": "#261E1D",
    "roof_tile": "#6E1C16",
    "roof_slate": "#2C3540",
    "wood_dark": "#4A2B18",
    "wood_warm": "#8B542E",
    "wood_bamboo": "#CFA15E",
    "stone_light": "#B7ADA0",
    "stone_mid": "#8A8178",
    "stone_dark": "#524D49",
    "asphalt": "#36383D",
    "road_stripe": "#E6B94D",
    "water_canal": "#1A5F7A",
    "water_foam": "#8AD7E8",
    "cliff_rock": "#5D524B",
    "cliff_grass": "#4A7C44",
    "lantern_glow": "#FF8C24",
    "orbital_cyan": "#3FD8F5",
    "orbital_purple": "#7E3AF2",
    "steel": "#B8C2CC",
    "copper": "#C46E36",
    "plot_starter": "#A68C6D",
    "pad_green": "#3BE85B",
    "pad_blue": "#2FD6FA",
}


def hex_to_linear_rgba(hex_str: str, alpha: float = 1.0) -> tuple[float, float, float, float]:
    h = hex_str.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))

    def srgb_to_lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return (srgb_to_lin(r), srgb_to_lin(g), srgb_to_lin(b), alpha)


def reset_scene() -> None:
    """Clear all objects, meshes, materials, and collections for a clean build."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0


def get_or_create_collection(name: str, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(col)
    else:
        parent.children.link(col)
    return col


def make_material(
    name: str,
    hex_color: str,
    roughness: float = 0.45,
    metallic: float = 0.0,
    emission_strength: float = 0.0,
    emission_hex: str | None = None,
) -> bpy.types.Material:
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    rgba = hex_to_linear_rgba(hex_color)
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_strength > 0.0:
        em_rgba = hex_to_linear_rgba(emission_hex or hex_color)
        if "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = em_rgba
            bsdf.inputs["Emission Strength"].default_value = emission_strength
        elif "Emission" in bsdf.inputs:
            bsdf.inputs["Emission"].default_value = em_rgba
    mat.diffuse_color = rgba
    return mat


def build_standard_materials() -> dict[str, bpy.types.Material]:
    return {
        "lacquer_red": make_material("M_LacquerRed", HEX_PALETTE["lacquer_red"], roughness=0.30),
        "lacquer_bright": make_material("M_LacquerBright", HEX_PALETTE["lacquer_red_bright"], roughness=0.28),
        "lacquer_dark": make_material("M_LacquerDark", HEX_PALETTE["lacquer_dark"], roughness=0.38),
        "warm_cream": make_material("M_WarmCream", HEX_PALETTE["warm_cream"], roughness=0.55),
        "imperial_gold": make_material("M_ImperialGold", HEX_PALETTE["imperial_gold"], roughness=0.25, metallic=0.85),
        "gold_glow": make_material("M_GoldGlow", HEX_PALETTE["gold_bright"], roughness=0.20, metallic=0.6, emission_strength=1.5),
        "vibrant_green": make_material("M_VibrantGreen", HEX_PALETTE["vibrant_green"], roughness=0.35),
        "jade_green": make_material("M_JadeGreen", HEX_PALETTE["jade_green"], roughness=0.32),
        "charcoal": make_material("M_Charcoal", HEX_PALETTE["charcoal"], roughness=0.50),
        "roof_tile": make_material("M_RoofTile", HEX_PALETTE["roof_tile"], roughness=0.38),
        "roof_slate": make_material("M_RoofSlate", HEX_PALETTE["roof_slate"], roughness=0.42),
        "wood_dark": make_material("M_WoodDark", HEX_PALETTE["wood_dark"], roughness=0.62),
        "wood_warm": make_material("M_WoodWarm", HEX_PALETTE["wood_warm"], roughness=0.58),
        "wood_bamboo": make_material("M_WoodBamboo", HEX_PALETTE["wood_bamboo"], roughness=0.50),
        "stone_light": make_material("M_StoneLight", HEX_PALETTE["stone_light"], roughness=0.72),
        "stone_mid": make_material("M_StoneMid", HEX_PALETTE["stone_mid"], roughness=0.76),
        "stone_dark": make_material("M_StoneDark", HEX_PALETTE["stone_dark"], roughness=0.78),
        "asphalt": make_material("M_Asphalt", HEX_PALETTE["asphalt"], roughness=0.85),
        "road_stripe": make_material("M_RoadStripe", HEX_PALETTE["road_stripe"], roughness=0.50),
        "water_canal": make_material("M_WaterCanal", HEX_PALETTE["water_canal"], roughness=0.12, metallic=0.1),
        "water_foam": make_material("M_WaterFoam", HEX_PALETTE["water_foam"], roughness=0.25, emission_strength=0.4),
        "cliff_rock": make_material("M_CliffRock", HEX_PALETTE["cliff_rock"], roughness=0.88),
        "cliff_grass": make_material("M_CliffGrass", HEX_PALETTE["cliff_grass"], roughness=0.78),
        "lantern_glow": make_material("M_LanternGlow", HEX_PALETTE["lantern_glow"], roughness=0.25, emission_strength=4.5, emission_hex="#FFA63B"),
        "orbital_cyan": make_material("M_OrbitalCyan", HEX_PALETTE["orbital_cyan"], roughness=0.18, metallic=0.3, emission_strength=3.2),
        "orbital_purple": make_material("M_OrbitalPurple", HEX_PALETTE["orbital_purple"], roughness=0.22, metallic=0.4, emission_strength=2.2),
        "steel": make_material("M_Steel", HEX_PALETTE["steel"], roughness=0.28, metallic=0.82),
        "copper": make_material("M_Copper", HEX_PALETTE["copper"], roughness=0.30, metallic=0.78),
        "plot_starter": make_material("M_PlotStarter", HEX_PALETTE["plot_starter"], roughness=0.70),
        "pad_green": make_material("M_PadGreen", HEX_PALETTE["pad_green"], roughness=0.25, emission_strength=2.4),
        "pad_blue": make_material("M_PadBlue", HEX_PALETTE["pad_blue"], roughness=0.25, emission_strength=2.4),
    }


def link_obj(obj: bpy.types.Object, col: bpy.types.Collection) -> bpy.types.Object:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


def add_box(
    name: str,
    size: tuple[float, float, float],
    location: tuple[float, float, float],
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    bevel: float = 0.0,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES", clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    obj.rotation_euler = Euler(rotation, "XYZ")
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_cylinder(
    name: str,
    radius: float,
    depth: float,
    location: tuple[float, float, float],
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    vertices: int = 16,
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0),
    radius_top: float | None = None,
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rt = radius if radius_top is None else radius_top
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=vertices,
        radius1=radius,
        radius2=rt,
        depth=depth,
    )
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    obj.rotation_euler = Euler(rotation, "XYZ")
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def add_uv_sphere(
    name: str,
    radius: float,
    location: tuple[float, float, float],
    mat: bpy.types.Material,
    col: bpy.types.Collection,
    segments: int = 14,
    ring_count: int = 10,
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segments, v_segments=ring_count, radius=radius)
    if scale != (1.0, 1.0, 1.0):
        bmesh.ops.scale(bm, vec=Vector(scale), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.location = Vector(location)
    obj.data.materials.append(mat)
    return link_obj(obj, col)


def join_objects(objs: list[bpy.types.Object], name: str, col: bpy.types.Collection) -> bpy.types.Object:
    """Join a list of mesh objects into one clean Roblox-ready mesh with baked transforms and outward normals."""
    assert len(objs) > 0, f"No objects to join for {name}"
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    merged = bpy.context.view_layer.objects.active
    merged.name = name
    merged.data.name = f"{name}_Mesh"

    # Ctrl+A -> Apply All Transforms (TRAP 7)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

    # Recalculate outward normals
    bm = bmesh.new()
    bm.from_mesh(merged.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(merged.data)
    bm.free()

    link_obj(merged, col)
    return merged


def center_origin_to_base(obj: bpy.types.Object) -> bpy.types.Object:
    """Bake transforms and shift mesh vertices so bounding-box base center sits strictly at (0, 0, 0)."""
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    verts = obj.data.vertices
    if len(verts) == 0:
        return obj
    xs = [v.co.x for v in verts]
    ys = [v.co.y for v in verts]
    zs = [v.co.z for v in verts]
    cx = 0.5 * (min(xs) + max(xs))
    cy = 0.5 * (min(ys) + max(ys))
    min_z = min(zs)
    shift = Vector((-cx, -cy, -min_z))
    for v in verts:
        v.co += shift
    obj.data.update()
    obj.location = Vector((0.0, 0.0, 0.0))
    return obj


def get_mesh_tri_count(obj: bpy.types.Object) -> int:
    if obj.type != "MESH":
        return 0
    mesh = obj.data
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)


def audit_scene_meshes(max_tris_per_object: int = 20000) -> dict:
    """Audit every mesh object in scene for tri counts and Roblox budget compliance."""
    report = {"objects": [], "total_tris": 0, "over_budget": []}
    for obj in sorted(bpy.data.objects, key=lambda o: o.name):
        if obj.type != "MESH":
            continue
        tris = get_mesh_tri_count(obj)
        report["total_tris"] += tris
        entry = {"name": obj.name, "tris": tris, "verts": len(obj.data.vertices)}
        report["objects"].append(entry)
        if tris > max_tris_per_object:
            report["over_budget"].append(entry)
    return report


def setup_night_market_lighting(scene: bpy.types.Scene) -> None:
    """Warm Chinese night-market dusk studio lighting for vibrant renders."""
    world = bpy.data.worlds.new("NightMarketWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hex_to_linear_rgba("#1E2438")
    bg.inputs["Strength"].default_value = 0.9

    light_col = get_or_create_collection("_RenderRig")

    # Warm Sunset/Lantern Key Sun
    sun_data = bpy.data.lights.new("KeySun", type="SUN")
    sun_data.energy = 3.2
    sun_data.color = (1.0, 0.86, 0.68)
    sun_obj = bpy.data.objects.new("KeySun", sun_data)
    sun_obj.rotation_euler = Euler((math.radians(48), math.radians(16), math.radians(38)), "XYZ")
    link_obj(sun_obj, light_col)

    # Cool twilight sky fill sun from opposite direction
    fill_data = bpy.data.lights.new("FillSun", type="SUN")
    fill_data.energy = 1.25
    fill_data.color = (0.62, 0.76, 1.0)
    fill_obj = bpy.data.objects.new("FillSun", fill_data)
    fill_obj.rotation_euler = Euler((math.radians(58), math.radians(-18), math.radians(-135)), "XYZ")
    link_obj(fill_obj, light_col)

    # Rim accent sun
    rim_data = bpy.data.lights.new("RimSun", type="SUN")
    rim_data.energy = 0.85
    rim_data.color = (1.0, 0.75, 0.45)
    rim_obj = bpy.data.objects.new("RimSun", rim_data)
    rim_obj.rotation_euler = Euler((math.radians(32), math.radians(0), math.radians(165)), "XYZ")
    link_obj(rim_obj, light_col)


def configure_cycles_cpu(scene: bpy.types.Scene, width: int = 1280, height: int = 800, samples: int = 24) -> None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    scene.view_settings.exposure = 0.2


def point_camera_at(cam_obj: bpy.types.Object, location: tuple[float, float, float], target: tuple[float, float, float], lens: float = 35.0) -> None:
    cam_obj.location = Vector(location)
    direction = Vector(target) - Vector(location)
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.1
    cam_obj.data.clip_end = 1000.0


def render_multi_angle_views(
    out_dir: Path,
    prefix: str,
    target: tuple[float, float, float],
    cameras: list[tuple[str, tuple[float, float, float], float]],
    width: int = 1280,
    height: int = 800,
    samples: int = 24,
) -> dict[str, Path]:
    """Render named views + a Freestyle wireframe/edge pass on the 3/4 isometric view."""
    out_dir.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    configure_cycles_cpu(scene, width=width, height=height, samples=samples)
    setup_night_market_lighting(scene)

    rig_col = get_or_create_collection("_RenderRig")
    cam_data = bpy.data.cameras.new("PreviewCam")
    cam_obj = bpy.data.objects.new("PreviewCam", cam_data)
    link_obj(cam_obj, rig_col)
    scene.camera = cam_obj

    rendered: dict[str, Path] = {}
    for view_name, cam_pos, lens in cameras:
        point_camera_at(cam_obj, cam_pos, target, lens=lens)
        out_path = out_dir / f"{prefix}_{view_name}.png"
        scene.render.filepath = str(out_path)
        bpy.ops.render.render(write_still=True)
        rendered[view_name] = out_path

    # Wireframe technical view from the 3/4 isometric camera (second camera in list)
    iso_name, iso_pos, iso_lens = cameras[1] if len(cameras) > 1 else cameras[0]
    point_camera_at(cam_obj, iso_pos, target, lens=iso_lens)

    # Apply temporary clay + wireframe modifier look via Wireframe material override
    wire_mat = bpy.data.materials.new("M_WireframeAudit")
    wire_mat.use_nodes = True
    nt = wire_mat.node_tree
    nt.nodes.clear()
    n_out = nt.nodes.new("ShaderNodeOutputMaterial")
    n_mix = nt.nodes.new("ShaderNodeMixShader")
    n_wf = nt.nodes.new("ShaderNodeWireframe")
    n_wf.use_pixel_size = True
    n_wf.inputs["Size"].default_value = 1.4
    n_clay = nt.nodes.new("ShaderNodeBsdfDiffuse")
    n_clay.inputs["Color"].default_value = (0.72, 0.68, 0.64, 1.0)
    n_line = nt.nodes.new("ShaderNodeEmission")
    n_line.inputs["Color"].default_value = (0.04, 0.08, 0.14, 1.0)
    n_line.inputs["Strength"].default_value = 1.2
    nt.links.new(n_wf.outputs["Fac"], n_mix.inputs["Fac"])
    nt.links.new(n_clay.outputs["BSDF"], n_mix.inputs[1])
    nt.links.new(n_line.outputs["Emission"], n_mix.inputs[2])
    nt.links.new(n_mix.outputs["Shader"], n_out.inputs["Surface"])

    # Save and override materials on view layer
    scene.view_layers[0].material_override = wire_mat
    scene.cycles.samples = 12
    wire_path = out_dir / f"{prefix}_wireframe.png"
    scene.render.filepath = str(wire_path)
    bpy.ops.render.render(write_still=True)
    scene.view_layers[0].material_override = None
    rendered["wireframe"] = wire_path

    return rendered
