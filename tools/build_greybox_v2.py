"""Build loadable 3D Greybox Reference GLBs and render 6 crisp 720p architectural greybox views
directly from greybox_v2/master_placement_manifest.json (color-coded by Batch 01–08).

Usage:
    blender --background --python tools/build_greybox_v2.py
"""
import json
import math
import os
import shutil
import bpy
import bmesh
from mathutils import Matrix, Vector

REPO_ROOT = "/home/antigravity/yuletan/Hot-Pot"
GB_DIR = os.path.join(REPO_ROOT, "greybox_v2")
MANIFEST_PATH = os.path.join(GB_DIR, "master_placement_manifest.json")
MODELS_OUT = os.path.join(GB_DIR, "greybox_models")
DIAGRAMS_OUT = os.path.join(GB_DIR, "diagrams")
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bad7b367-69ef-496c-9a03-8908bc48f197"
os.makedirs(MODELS_OUT, exist_ok=True)
os.makedirs(DIAGRAMS_OUT, exist_ok=True)

STUD_M = 0.28


def hex_rgba(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, a)


def rmat(rx, ry, rz, yaw_deg=0.0):
    return Matrix.Translation((rx * STUD_M, -rz * STUD_M, ry * STUD_M)) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")


def rpos(rx, ry, rz):
    return Vector((rx * STUD_M, -rz * STUD_M, ry * STUD_M))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_col(name):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


MAT_CACHE = {}
def get_mat(name, rgba, rough=0.62, metal=0.05, emit=0.0):
    if name in MAT_CACHE:
        return MAT_CACHE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        # Slight sRGB->linear lift for faithful architectural diagram look
        lin = tuple(pow(c, 2.2) for c in rgba[:3]) + (rgba[3],)
        bsdf.inputs["Base Color"].default_value = lin
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if emit > 0 and "Emission Color" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = lin
            bsdf.inputs["Emission Strength"].default_value = emit
    MAT_CACHE[name] = m
    return m


def add_bm_box(bm, sx, sy, sz, cx=0.0, cy=0.0, cz=0.0):
    mat = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mat)


def add_bm_cyl(bm, radius, height, segs=16, cx=0.0, cy=0.0, cz=0.0):
    mat = Matrix.Translation((cx, cy, cz))
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=height, matrix=mat)


def add_bm_roof_prism(bm, w, d, h, z0):
    """Pitched Qingwa-style hipped/pyramid roof silhouette in Blender coords (w=X, d=Y, h=Z)."""
    hx, hy = w * 0.5, d * 0.5
    top_x = w * 0.25 if w > d else 0.0
    top_y = d * 0.25 if d > w else 0.0
    v0 = bm.verts.new((-hx, -hy, z0))
    v1 = bm.verts.new(( hx, -hy, z0))
    v2 = bm.verts.new(( hx,  hy, z0))
    v3 = bm.verts.new((-hx,  hy, z0))
    if top_x > 0:
        r0 = bm.verts.new((-top_x, 0, z0 + h))
        r1 = bm.verts.new(( top_x, 0, z0 + h))
        bm.faces.new((v0, v3, r0))
        bm.faces.new((v1, r1, v2))
        bm.faces.new((v0, r0, r1, v1))
        bm.faces.new((v2, r1, r0, v3))
        bm.faces.new((v3, v0, v1, v2))
    elif top_y > 0:
        r0 = bm.verts.new((0, -top_y, z0 + h))
        r1 = bm.verts.new((0,  top_y, z0 + h))
        bm.faces.new((v0, r0, v1))
        bm.faces.new((v2, v3, r1))
        bm.faces.new((v0, v3, r1, r0))
        bm.faces.new((v1, r0, r1, v2))
        bm.faces.new((v3, v2, v1, v0))
    else:
        apex = bm.verts.new((0, 0, z0 + h))
        bm.faces.new((v0, v1, apex))
        bm.faces.new((v1, v2, apex))
        bm.faces.new((v2, v3, apex))
        bm.faces.new((v3, v0, apex))
        bm.faces.new((v3, v2, v1, v0))


def build_asset_mesh(asset, batch_colors):
    """Build crisp semantic greybox silhouette in Blender meters matching asset pivot & stud bounds."""
    aid = asset["asset_id"]
    sw = asset["size_studs"]["W"] * STUD_M
    sh = asset["size_studs"]["H"] * STUD_M
    sd = asset["size_studs"]["D"] * STUD_M
    pivot = asset["pivot"]
    z0 = -sh if pivot == "ceiling_top_center" else (-sh * 0.5 if pivot == "wire_center" else 0.0)
    yc = sd * 0.5 if pivot == "wall_back_center" else 0.0  # front faces +Y in Blender = -Z glTF!

    bm = bmesh.new()
    # Semantic architectural silhouettes so reviewers immediately read every piece!
    if aid == "Street_DiaojiaolouSkyBridge":
        tw = sw * 0.27
        add_bm_box(bm, tw, sd, sh * 0.88, cx=-sw * 0.365, cz=sh * 0.44)
        add_bm_box(bm, tw, sd, sh * 0.88, cx= sw * 0.365, cz=sh * 0.44)
        add_bm_box(bm, sw * 0.96, sd * 0.82, sh * 0.38, cz=sh * 0.62)
        add_bm_roof_prism(bm, sw * 1.06, sd * 1.08, sh * 0.14, sh * 0.81)
        add_bm_roof_prism(bm, tw * 1.25, sd * 1.15, sh * 0.10, sh * 0.86)
    elif aid == "Street_PaifangSouthGate":
        for px in (-sw * 0.42, -sw * 0.28, sw * 0.28, sw * 0.42):
            add_bm_cyl(bm, 0.22, sh * 0.72, 10, cx=px, cz=sh * 0.36)
        add_bm_box(bm, sw * 0.94, sd * 0.55, sh * 0.18, cz=sh * 0.66)
        add_bm_roof_prism(bm, sw * 1.04, sd * 1.0, sh * 0.22, sh * 0.75)
    elif aid == "Wall_MoonGateEntry_12":
        # Open hollow portal!
        pw = sw * 0.22
        add_bm_box(bm, pw, sd, sh, cx=-sw * 0.39, cz=sh * 0.5)
        add_bm_box(bm, pw, sd, sh, cx= sw * 0.39, cz=sh * 0.5)
        add_bm_box(bm, sw * 0.58, sd, sh * 0.28, cz=sh * 0.86)
    elif aid == "Logi_RearDockGateArch":
        add_bm_box(bm, sw, sd * 0.14, sh, cy=-sd * 0.43, cz=sh * 0.5)
        add_bm_box(bm, sw, sd * 0.14, sh, cy= sd * 0.43, cz=sh * 0.5)
        add_bm_box(bm, sw * 1.1, sd, sh * 0.22, cz=sh * 0.89)
    elif aid == "Stair_DragonGrandStaircase":
        steps = 10
        for i in range(steps):
            t0 = i / steps
            t1 = (i + 1) / steps
            st_h = t1 * sh * 0.78
            sy = -sd * 0.5 + (i + 0.5) * (sd / steps)
            add_bm_box(bm, sw * 0.84, sd / steps, st_h, cy=sy, cz=st_h * 0.5)
        # Side sculpted dragon ridge rail
        add_bm_box(bm, sw * 0.14, sd, sh * 0.16, cx=-sw * 0.43, cy=0, cz=sh * 0.55)
        add_bm_box(bm, sw * 0.14, sd, sh * 0.16, cx= sw * 0.43, cy=0, cz=sh * 0.55)
        add_bm_cyl(bm, sw * 0.22, sh * 0.26, 10, cx=-sw * 0.42, cy=-sd * 0.36, cz=sh * 0.82)
    elif aid == "Roof_DoubleEavePagoda":
        for px in (-sw * 0.41, sw * 0.41):
            for py in (-sd * 0.41, sd * 0.41):
                add_bm_cyl(bm, 0.22, sh * 0.62, 10, cx=px, cy=py, cz=sh * 0.31)
        add_bm_roof_prism(bm, sw * 1.02, sd * 1.02, sh * 0.22, sh * 0.58)
        add_bm_roof_prism(bm, sw * 0.68, sd * 0.68, sh * 0.22, sh * 0.78)
    elif aid == "Eave_QingwaTiledCanopy_12":
        add_bm_roof_prism(bm, sw, sd, sh * 0.65, z0 + sh * 0.2)
    elif aid == "Eave_QingwaCornerCap":
        add_bm_roof_prism(bm, sw, sd, sh * 0.75, z0 + sh * 0.15)
    elif aid == "Roof_ArchedKoiBridge":
        segs = 8
        for i in range(segs):
            t = (i + 0.5) / segs - 0.5
            bx = t * sw
            arch_z = math.cos(t * math.pi) * sh * 0.68
            add_bm_box(bm, sw / segs * 1.06, sd * 0.9, 0.18, cx=bx, cz=arch_z + 0.12)
            add_bm_box(bm, sw / segs * 1.04, 0.12, sh * 0.38, cx=bx, cy=-sd * 0.44, cz=arch_z + sh * 0.31)
            add_bm_box(bm, sw / segs * 1.04, 0.12, sh * 0.38, cx=bx, cy= sd * 0.44, cz=arch_z + sh * 0.31)
    elif aid == "Roof_CourtyardTreeCluster":
        add_bm_box(bm, sw * 0.65, sd * 0.65, sh * 0.16, cz=sh * 0.08)
        add_bm_cyl(bm, sw * 0.08, sh * 0.65, 8, cz=sh * 0.40)
        add_bm_cyl(bm, sw * 0.46, sh * 0.36, 12, cz=sh * 0.80)
    elif aid == "Decor_GiantRoofKoiSculpture":
        for i in range(5):
            t = (i / 4.0) - 0.5
            add_bm_cyl(bm, sd * (0.45 - abs(t) * 0.4), sw * 0.22, 10, cx=t * sw * 0.75, cz=math.cos(t * math.pi) * sh * 0.48 + sh * 0.28)
    elif aid == "Street_FloatingKoiLanterns":
        for fx in (-sw * 0.32, -sw * 0.14, 0.0, sw * 0.16, sw * 0.34):
            add_bm_cyl(bm, sd * 0.16, sh * 0.42, 10, cx=fx, cy=(fx * 0.2) % 0.6, cz=math.sin(fx) * 0.35)
    elif aid == "Logi_PagodaControlTower":
        add_bm_cyl(bm, sw * 0.24, sh * 0.68, 8, cz=sh * 0.34)
        add_bm_cyl(bm, sw * 0.38, sh * 0.16, 8, cz=sh * 0.72)
        add_bm_roof_prism(bm, sw * 0.96, sd * 0.96, sh * 0.20, sh * 0.80)
    elif aid == "Logi_OrbitalBeamPad":
        add_bm_cyl(bm, sw * 0.48, sh * 0.08, 12, cz=sh * 0.04)
        for ang in (0, 90, 180, 270):
            r = math.radians(ang)
            add_bm_cyl(bm, 0.18, sh * 0.92, 8, cx=math.cos(r) * sw * 0.42, cy=math.sin(r) * sd * 0.42, cz=sh * 0.48)
    elif aid in ("Struct_TimberColumnLotus", "Table_VIPRoundLacquer", "Table_LazySusanBanquet", "Table_VerandaGardenStone", "Carpet_VIPRoundRug", "Light_PalaceHexChandelier", "Light_WovenCalligraphyLamp", "Light_LanternKnotPair") or aid.startswith("Pot_0"):
        segs = 18 if "Table_" in aid or "Carpet_" in aid else 12
        add_bm_cyl(bm, sw * 0.5, sh, segs, cy=yc, cz=z0 + sh * 0.5)
    elif aid == "Elev_TimberGoldShaft":
        # Open frame tower so cab is visible inside
        for px in (-sw * 0.44, sw * 0.44):
            for py in (-sd * 0.44, sd * 0.44):
                add_bm_box(bm, sw * 0.12, sd * 0.12, sh, cx=px, cy=py, cz=sh * 0.5)
        add_bm_box(bm, sw, sd, sh * 0.05, cz=sh * 0.975)
    elif aid == "Station_BianLianOperaStage":
        add_bm_box(bm, sw, sd, sh * 0.12, cz=sh * 0.06)
        add_bm_box(bm, sw * 0.96, sd * 0.18, sh * 0.72, cy=-sd * 0.41, cz=sh * 0.48)
        add_bm_roof_prism(bm, sw * 1.04, sd * 1.04, sh * 0.22, sh * 0.80)
    elif aid == "Station_DIYSaucePavilion":
        add_bm_box(bm, sw * 0.92, sd * 0.78, sh * 0.44, cz=sh * 0.22)
        add_bm_roof_prism(bm, sw * 1.05, sd * 1.05, sh * 0.24, sh * 0.76)
    elif aid == "Veh_13_CosmicSpaceship":
        add_bm_cyl(bm, sw * 0.48, sh * 0.26, 16, cz=sh * 0.52)
        add_bm_cyl(bm, sw * 0.22, sh * 0.34, 12, cz=sh * 0.78)
    elif aid in ("Veh_11_CargoPropPlane", "Veh_12_HeavyAirFreighter"):
        add_bm_box(bm, sw * 0.22, sd * 0.92, sh * 0.36, cz=sh * 0.56)
        add_bm_box(bm, sw, sd * 0.26, sh * 0.08, cy=sd * 0.06, cz=sh * 0.62)
        add_bm_box(bm, sw * 0.08, sd * 0.22, sh * 0.40, cy=-sd * 0.36, cz=sh * 0.80)
    else:
        add_bm_box(bm, sw, sd, sh, cy=yc, cz=z0 + sh * 0.5)

    mesh = bpy.data.meshes.new(f"GB_{aid}")
    bm.to_mesh(mesh)
    bm.free()

    # Batch-coded clean matte greybox shader (special colors for terrain/water/pads/lanterns for high clarity!)
    bcol = batch_colors.get(asset["batch_id"], "#94A3B8")
    emit = 0.0
    if "Water" in aid or "KoiPond" in aid:
        bcol = "#0E7490"
    elif "CobbleAvenue" in aid:
        bcol = "#525866"
    elif "ServiceRoad" in aid or "Runway" in aid:
        bcol = "#374151"
    elif "CliffHillside" in aid:
        bcol = "#3F6212"
    elif "Pad_GreenTycoon" in aid:
        bcol, emit = "#4EE44E", 1.2
    elif "Pad_DineHere" in aid:
        bcol, emit = "#3FD8F5", 0.9
    elif "OrbitalBeamPad" in aid:
        bcol, emit = "#7E3AF2", 0.45
    elif "FloatingKoi" in aid or "GiantRoofKoi" in aid:
        bcol, emit = "#F97316", 0.75
    elif "Light_" in aid or "Sign_" in aid:
        bcol, emit = "#F5B841", 0.85

    mat = get_mat(f"GBMat_{aid}", hex_rgba(bcol), rough=0.58 if emit == 0 else 0.35, emit=emit)
    mesh.materials.append(mat)
    mesh.use_fake_user = True
    return mesh


def setup_studio_render():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False  # Ubuntu Blender 4.0.2 lacks OIDN
    scene.cycles.samples = 16
    scene.cycles.max_bounces = 3
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    world = bpy.data.worlds.new("GreyboxDay")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.76, 0.80, 0.86, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    sun_d = bpy.data.lights.new("SunKey", type="SUN")
    sun_d.energy = 3.0
    sun_d.color = (1.0, 0.96, 0.90)
    sun = bpy.data.objects.new("SunKey", sun_d)
    sun.rotation_euler = (math.radians(44), math.radians(12), math.radians(-38))
    scene.collection.objects.link(sun)

    fill_d = bpy.data.lights.new("SunFill", type="SUN")
    fill_d.energy = 0.95
    fill_d.color = (0.80, 0.88, 1.0)
    fill = bpy.data.objects.new("SunFill", fill_d)
    fill.rotation_euler = (math.radians(52), 0, math.radians(142))
    scene.collection.objects.link(fill)

    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "Medium High Contrast"


def look_at(cam_obj, eye_r, tgt_r, lens=26.0):
    eye = rpos(*eye_r)
    tgt = rpos(*tgt_r)
    cam_obj.location = eye
    cam_obj.rotation_euler = (tgt - eye).to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.1
    cam_obj.data.clip_end = 600.0


def make_slab(name, sx, sy, sz, mat_obj, color_hex, col):
    bm = bmesh.new()
    add_bm_box(bm, sx * STUD_M, sz * STUD_M, sy * STUD_M)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    m.materials.append(get_mat(f"Mat_{name}", hex_rgba(color_hex), rough=0.72))
    o = bpy.data.objects.new(name, m)
    o.matrix_world = mat_obj
    col.objects.link(o)
    return o


def export_collection_glb(col_names, out_path):
    bpy.ops.object.select_all(action="DESELECT")
    for cname in col_names:
        col = bpy.data.collections.get(cname)
        if col:
            for o in col.objects:
                if o.type == "MESH":
                    o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        use_selection=True,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
    )
    print(f"[EXPORTED GLB] {out_path} ({os.path.getsize(out_path)/1024:.1f} KB)")


def main():
    clear_scene()
    setup_studio_render()

    with open(MANIFEST_PATH) as f:
        manifest = json.load(f)

    batch_colors = {b["batch_id"]: b["color_hex"] for b in manifest["batches"]}
    mesh_cache = {a["asset_id"]: build_asset_mesh(a, batch_colors) for a in manifest["assets"]}

    # 1. Build World Greybox
    c_world = get_col("GB_World")
    for idx, w in enumerate(manifest["world_placements"]):
        o = bpy.data.objects.new(f"W_{idx}_{w['asset_id']}", mesh_cache[w["asset_id"]])
        o.matrix_world = rmat(w["x"], w["y"], w["z"], w["yaw_deg"])
        c_world.objects.link(o)

    # Empty 48x52 plot pad slabs on world
    for pl in manifest["plots"]:
        px, py, pz = pl["center_studs"]
        make_slab(f"PlotPad_{pl['index']}", 48, 0.4, 52, rmat(px, -0.2, pz, pl["yaw_deg"]), "#E5E7EB", c_world)

    # 2. Build Full 3-Floor Greybox Plot on Plot 5 (+41, 0, 0) & Plot 2 (-41, 0, 0)
    def build_plot_into_cols(tag, origin_mat, show_all_floors=True):
        c1, c2, c3 = get_col(f"{tag}_F1"), get_col(f"{tag}_F2"), get_col(f"{tag}_F3")
        make_slab(f"{tag}_SlabF1", 48, 0.4, 52, origin_mat @ rmat(0, -0.2, 0), "#D6CBB8", c1)
        make_slab(f"{tag}_SlabF2", 44, 0.5, 46, origin_mat @ rmat(0, 14.25, 0), "#C7B8A1", c2)
        make_slab(f"{tag}_SlabF3", 44, 0.5, 46, origin_mat @ rmat(0, 28.25, 0), "#BAC4B8", c3)
        for idx, p in enumerate(manifest["plot_placements"]):
            fl = p["floor"]
            if not show_all_floors and fl > 1:
                continue
            tcol = c3 if fl == 3 else (c2 if fl == 2 else c1)
            # Keep tall shaft, staircase & F1 ceiling bays in F2 so F1 cutaway is completely readable from above
            if p["asset_id"] in ("Elev_TimberGoldShaft", "Stair_DragonGrandStaircase", "Struct_CofferedCeilingBay_12"):
                tcol = c2
            o = bpy.data.objects.new(f"{tag}_{idx}_{p['asset_id']}", mesh_cache[p["asset_id"]])
            o.matrix_world = origin_mat @ rmat(p["x"], p["y"], p["z"], p["yaw_deg"])
            tcol.objects.link(o)
        return c1, c2, c3

    p5_cols = build_plot_into_cols("P5", rmat(41, 0, 0, 0))
    build_plot_into_cols("P2", rmat(-41, 0, 0, 180))
    # Show 2-floor on Plot 1/4, 1-floor on Plot 3/6 for scale reference
    for tag, px, pz, pyaw, max_fl in (("P1", -41, -64, 180, 2), ("P4", 41, -64, 0, 2), ("P3", -41, 64, 180, 1), ("P6", 41, 64, 0, 1)):
        c_other = get_col("GB_OtherPlots")
        origin = rmat(px, 0, pz, pyaw)
        make_slab(f"{tag}_SlabF1", 48, 0.4, 52, origin @ rmat(0, -0.2, 0), "#D6CBB8", c_other)
        if max_fl >= 2:
            make_slab(f"{tag}_SlabF2", 44, 0.5, 46, origin @ rmat(0, 14.25, 0), "#C7B8A1", c_other)
        for idx, p in enumerate(manifest["plot_placements"]):
            if p["floor"] > max_fl:
                continue
            if max_fl == 1 and p["asset_id"] in ("Elev_TimberGoldShaft", "Elev_GoldLanternCab", "Elev_CarvedSlidingDoors", "Stair_DragonGrandStaircase", "Struct_CofferedCeilingBay_12"):
                continue
            o = bpy.data.objects.new(f"{tag}_{idx}_{p['asset_id']}", mesh_cache[p["asset_id"]])
            o.matrix_world = origin @ rmat(p["x"], p["y"], p["z"], p["yaw_deg"])
            c_other.objects.link(o)

    import sys
    only_gb04 = "--only-gb04" in sys.argv
    if not only_gb04:
        # Export loadable greybox GLBs for external Batch AIs!
        export_collection_glb(["GB_World", "P5_F1", "P5_F2", "P5_F3", "P2_F1", "P2_F2", "P2_F3", "GB_OtherPlots"],
                              os.path.join(MODELS_OUT, "Greybox_FullWorld_Street_and_Logistics.glb"))

        # Temporarily move P5 to origin to export a clean standalone plot greybox GLB
        p5_inv = rmat(41, 0, 0, 0).inverted()
        orig_mats = {}
        for col in p5_cols:
            for o in col.objects:
                orig_mats[o] = o.matrix_world.copy()
                o.matrix_world = p5_inv @ o.matrix_world
        export_collection_glb(["P5_F1", "P5_F2", "P5_F3"],
                              os.path.join(MODELS_OUT, "Greybox_SinglePlot_3Floor_Restaurant.glb"))
        for o, m in orig_mats.items():
            o.matrix_world = m

    # Render 6 crisp 720p architectural greybox views!
    cam_d = bpy.data.cameras.new("GBCam")
    cam = bpy.data.objects.new("GBCam", cam_d)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    def shot(fname, eye, tgt, lens=24.0, hide=()):
        for c in hide:
            c.hide_render = True
        look_at(cam, eye, tgt, lens)
        out_p = os.path.join(DIAGRAMS_OUT, fname)
        bpy.context.scene.render.filepath = out_p
        bpy.ops.render.render(write_still=True)
        shutil.copy2(out_p, os.path.join(ARTIFACT_DIR, fname))
        print(f"[RENDERED] {fname}")
        for c in hide:
            c.hide_render = False

    if only_gb04:
        shot("gb_04_floor1_cutaway.png", (10, 46, -40), (41, 2, 0), lens=24.0, hide=(p5_cols[1], p5_cols[2]))
    else:
        shot("gb_01_street_perspective.png", (0, 13, -104), (0, 18, 60), lens=21.0)
        shot("gb_02_world_iso.png",          (148, 128, -172), (0, 10, 0), lens=24.0)
        shot("gb_03_plot_exterior_3q.png",   (-6, 26, -50), (41, 16, 2), lens=25.0)
        shot("gb_04_floor1_cutaway.png",     (10, 46, -40), (41, 2, 0), lens=24.0, hide=(p5_cols[1], p5_cols[2]))
        shot("gb_05_floor2_cutaway.png",     (12, 52, -44), (41, 17, 0), lens=25.0, hide=(p5_cols[2],))
        shot("gb_06_floor3_rooftop.png",     (12, 56, -40), (41, 31, 2), lens=25.0)
    print("Done building greybox GLBs & 6 720p diagrams!")


if __name__ == "__main__":
    main()
