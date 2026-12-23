"""Assemble the full 6-plot Imperial Hot Pot Tycoon world (Batch E map + Batches A–D 4-LOD modular pieces)
and render 8 multi-angle 480p (854x480) Cycles previews matching PadConfig.luau 1:1.

Usage:
    blender --background --python tools/render_full_map_480p.py
"""
import json
import math
import os
import shutil
import bpy
from mathutils import Matrix, Vector

REPO_ROOT = "/home/antigravity/yuletan/Hot-Pot"
SCRATCH_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bad7b367-69ef-496c-9a03-8908bc48f197/scratch"
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bad7b367-69ef-496c-9a03-8908bc48f197"
OUT_DIR = os.path.join(REPO_ROOT, "assets", "renders_full_map")
os.makedirs(OUT_DIR, exist_ok=True)

STUD_M = 0.28


def roblox_to_blender_mat(rx, ry, rz, yaw_deg=0.0):
    """Proper rotation mapping Roblox Y-up (rx, ry, rz) + yaw around +Y to Blender Z-up."""
    return Matrix.Translation((rx * STUD_M, -rz * STUD_M, ry * STUD_M)) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z")


def rpos(rx, ry, rz):
    return Vector((rx * STUD_M, -rz * STUD_M, ry * STUD_M))


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_or_make_collection(name, parent=None):
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(col)
    return col


def build_template_cache(catalog_path, lod_pref="M"):
    """Load each GLB once and cache its (mesh_data, local_world_mat) tuples for fast linked instancing."""
    with open(catalog_path) as f:
        cat = json.load(f)
    paths = {}
    for m in cat["models"]:
        lods = m["lods"]
        rel = lods.get(lod_pref, lods.get("L", lods.get("VL")))["glb"]
        paths[m["id"]] = os.path.join(REPO_ROOT, rel)
    return paths, {}


def load_template(asset_id, paths, cache):
    if asset_id in cache:
        return cache[asset_id]
    glb_path = paths.get(asset_id)
    if not glb_path or not os.path.exists(glb_path):
        print(f"[WARN] Missing GLB for {asset_id}: {glb_path}")
        cache[asset_id] = []
        return []

    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    bpy.context.view_layer.update()
    added = [o for o in bpy.data.objects if o not in before]

    parts = []
    for o in added:
        if o.type == "MESH" and o.data is not None:
            o.data.use_fake_user = True
            # Ensure clean visible shading
            parts.append((o.data, o.matrix_world.copy(), o.name))
    # Remove temp objects so scene stays clean; mesh data stays alive via fake_user + instances
    for o in added:
        bpy.data.objects.remove(o, do_unlink=True)

    cache[asset_id] = parts
    return parts


def place_instance(asset_id, world_mat, collection, paths, cache, label=""):
    parts = load_template(asset_id, paths, cache)
    for idx, (mesh_data, rel_mat, orig_name) in enumerate(parts):
        obj = bpy.data.objects.new(f"{label or asset_id}_{idx}", mesh_data)
        obj.matrix_world = world_mat @ rel_mat
        collection.objects.link(obj)


def make_slab(name, size_studs, world_mat, color_rgba, collection):
    sx, sy, sz = size_studs[0] * STUD_M, size_studs[2] * STUD_M, size_studs[1] * STUD_M
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = (sx, sy, sz)
    obj.matrix_world = world_mat @ Matrix.Diagonal((sx, sy, sz, 1.0))
    mat = bpy.data.materials.get(f"Slab_{name}") or bpy.data.materials.new(f"Slab_{name}")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = color_rgba
        bsdf.inputs["Roughness"].default_value = 0.68
    obj.data.materials.append(mat)
    # Move exclusively into target collection
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    collection.objects.link(obj)
    return obj


def setup_world_and_lighting():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.use_denoising = False  # Ubuntu Blender 4.0.2 built without OIDN
    scene.cycles.samples = 22
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 4
    scene.render.resolution_x = 854
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    # Rich warm twilight sky so lanterns, neon signs, gold trim, and wood interiors pop crisply
    world = bpy.data.worlds.new("NightMarketTwilight")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.14, 0.12, 0.22, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Primary golden-hour twilight key sun
    sun_data = bpy.data.lights.new("TwilightKeySun", type="SUN")
    sun_data.energy = 2.8
    sun_data.color = (1.0, 0.86, 0.68)
    sun_data.angle = math.radians(4.0)
    sun = bpy.data.objects.new("TwilightKeySun", sun_data)
    sun.rotation_euler = (math.radians(48), math.radians(15), math.radians(-35))
    scene.collection.objects.link(sun)

    # Cool blue-violet sky fill sun from opposite side so shadows stay readable
    fill_data = bpy.data.lights.new("SkyFillSun", type="SUN")
    fill_data.energy = 0.95
    fill_data.color = (0.62, 0.72, 1.0)
    fill_data.angle = math.radians(18.0)
    fill = bpy.data.objects.new("SkyFillSun", fill_data)
    fill.rotation_euler = (math.radians(55), math.radians(0), math.radians(145))
    scene.collection.objects.link(fill)

    # Warm interior & street lantern practical lights (concentrated on Hero Plot 5 + Promenade)
    lights_col = get_or_make_collection("Lights")
    def add_pt(name, rx, ry, rz, energy, color=(1.0, 0.82, 0.56), radius=1.2):
        ld = bpy.data.lights.new(name, type="POINT")
        ld.energy = energy
        ld.color = color
        ld.shadow_soft_size = radius
        lo = bpy.data.objects.new(name, ld)
        lo.location = rpos(rx, ry, rz)
        lo.visible_camera = False
        lo.visible_glossy = False
        lights_col.objects.link(lo)

    # Avenue lantern glow points along central promenade
    for z in (-70, -30, 0, 30, 70):
        add_pt(f"AveLight_{z}", 0, 14, z, 360, (1.0, 0.74, 0.42), 2.0)

    # Hero Plot 5 (+41, 0, 0) soft interior fill lights (positioned high to avoid glossy hotspot disks)
    for lx, ly, lz, e in [
        (34, 12.0, -2, 130), (49, 12.0, -2, 110), (39, 12.0, 16, 110), (34, 12.0, -16, 110),
        (34, 24.5, -8, 140), (49, 24.5, -4, 140), (40, 24.5, 12, 110),
        (36, 40.0, -10, 100), (52, 41.0, 4, 110),
    ]:
        add_pt(f"P5Light_{lx}_{ly}_{lz}", lx, ly, lz, e, (1.0, 0.88, 0.72), 2.4)

    # Hero Plot 2 (-41, 0, 0) warm exterior glow
    for ly in (11.0, 24.0, 39.0):
        add_pt(f"P2Light_{ly}", -41, ly, 0, 130, (1.0, 0.84, 0.60), 2.6)

    # Slight filmic exposure boost so shadows & lacquer details stay clear at 480p
    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = 0.35


def look_at_camera(cam_obj, eye_roblox, target_roblox, lens_mm=28.0):
    eye = rpos(*eye_roblox)
    target = rpos(*target_roblox)
    cam_obj.location = eye
    direction = target - eye
    rot_quat = direction.to_track_quat("-Z", "Y")
    cam_obj.rotation_euler = rot_quat.to_euler()
    cam_obj.data.lens = lens_mm
    cam_obj.data.clip_start = 0.1
    cam_obj.data.clip_end = 500.0


def main():
    clear_scene()
    setup_world_and_lighting()

    catalog_path = os.path.join(REPO_ROOT, "assets", "ai_batches", "catalog_4lod.json")
    pad_layout_path = os.path.join(SCRATCH_DIR, "pad_layout.json")
    with open(pad_layout_path) as f:
        pads = json.load(f)

    paths, cache = build_template_cache(catalog_path, lod_pref="M")
    # Load Batch E World Map at L or M LOD for crisp silhouettes & fast Cycles render
    world_col = get_or_make_collection("WorldMap")
    place_instance("Map_NightMarket", Matrix.Identity(4), world_col, paths, cache, "Map_NightMarket")

    # 6-plot layout matching PlotService.luau & world_manifest.json 1:1
    plot_defs = [
        (1, -1, -41, -64, 180, {"Zone1A", "Zone1B", "Zone2"}),
        (2, -1, -41,   0, 180, {"Zone1A", "Zone1B", "Zone2", "Zone3"}),  # Maxed West hero
        (3, -1, -41,  64, 180, {"Zone1A", "Zone1B"}),
        (4,  1,  41, -64,   0, {"Zone1A", "Zone1B", "Zone2"}),
        (5,  1,  41,   0,   0, {"Zone1A", "Zone1B", "Zone2", "Zone3"}),  # Maxed East hero (cutaway shots!)
        (6,  1,  41,  64,   0, {"Zone1A", "Zone1B"}),
    ]

    plot_cols = {}
    for idx, side, px, pz, pyaw, unlocked_zones in plot_defs:
        origin = roblox_to_blender_mat(px, 0, pz, pyaw)
        c_f1 = get_or_make_collection(f"Plot{idx}_F1")
        c_f2 = get_or_make_collection(f"Plot{idx}_F2")
        c_f3 = get_or_make_collection(f"Plot{idx}_F3")
        plot_cols[idx] = {"F1": c_f1, "F2": c_f2, "F3": c_f3}

        # Plot ground slab (warm cream/marble interior floor)
        make_slab(f"P{idx}_Slab1", (48, 0.3, 52), origin @ roblox_to_blender_mat(0, -0.15, 0), (0.86, 0.80, 0.72, 1.0), c_f1)
        if "Zone2" in unlocked_zones:
            make_slab(f"P{idx}_Slab2", (44, 0.8, 46), origin @ roblox_to_blender_mat(0, 14.0, 0), (0.78, 0.69, 0.58, 1.0), c_f2)
        if "Zone3" in unlocked_zones:
            make_slab(f"P{idx}_Slab3", (44, 0.8, 46), origin @ roblox_to_blender_mat(0, 27.5, 0), (0.75, 0.80, 0.72, 1.0), c_f3)

        # Functional pad visuals matching PlotService.Init
        place_instance("Pad_DineHerePedestal", origin @ roblox_to_blender_mat(-25.0, 0.0, 6.5, -90), c_f1, paths, cache, f"P{idx}_DineHere")
        place_instance("Prop_CashStackBundle", origin @ roblox_to_blender_mat(-11.0, 0.4, -8.5, 0), c_f1, paths, cache, f"P{idx}_Cash")
        place_instance("Prop_SupplyCrate_Std", origin @ roblox_to_blender_mat(20.5, 0.0, -2.5, 0), c_f1, paths, cache, f"P{idx}_DockCrate")
        place_instance("Prop_SupplyCrate_Gold2x", origin @ roblox_to_blender_mat(20.5, 0.0, 2.5, 12), c_f1, paths, cache, f"P{idx}_GoldCrate")

        # Show glowing green expansion pad on 1-floor and 2-floor plots (Plots 1, 3, 4, 6)
        if "Zone2" not in unlocked_zones:
            place_instance("Pad_GreenTycoonBase", origin @ roblox_to_blender_mat(-17.5, 0.0, 19.5, 0), c_f1, paths, cache, f"P{idx}_GreenZ2")
        elif "Zone3" not in unlocked_zones:
            place_instance("Pad_GreenTycoonBase", origin @ roblox_to_blender_mat(-9.5, 14.4, -12.0, 0), c_f2, paths, cache, f"P{idx}_GreenZ3")

        # Place all PadConfig modular pieces verbatim!
        for pad in pads:
            if pad["zone"] not in unlocked_zones:
                continue
            lo = pad["local_offset"]
            base_y = pad["base_floor_y"]
            for pc in pad["pieces"]:
                if pc["plot_relative"]:
                    lx, ly, lz = pc["offset"]
                else:
                    lx = lo[0] + pc["offset"][0]
                    ly = base_y + pc["offset"][1]
                    lz = lo[2] + pc["offset"][2]
                # Assign piece to floor collection for crisp cutaway renders
                if ly >= 25.0 or (pad["zone"] == "Zone3" and pc["asset_id"] != "Elev_ShaftTower"):
                    tcol = c_f3
                elif ly >= 12.0:
                    tcol = c_f2
                elif pc["asset_id"] == "Elev_ShaftTower":
                    # Tall shaft spans F1->F3; keep in F2 so Floor 1 cutaway stays uncluttered from above
                    tcol = c_f2
                elif pc["asset_id"] == "Arch_GrandStaircase":
                    tcol = c_f2
                else:
                    tcol = c_f1
                pmat = origin @ roblox_to_blender_mat(lx, ly, lz, pc["yaw_deg"])
                place_instance(pc["asset_id"], pmat, tcol, paths, cache, f"P{idx}_{pad['id']}_{pc['asset_id']}")

        # Populate Batch D Staff Anchor Rigs + Accessories matching NPCAnimatorController.luau
        staff_plan = [
            ("Cook",      (11.5, 0.0, 3.5),   -90, "StaffAnchor_Lv10_ImperialEmperor" if idx in (2, 5) else "StaffAnchor_Lv04_ChefExpert", "Acc_GoldenWokLadle"),
            ("Server",    (-4.5, 0.0, 6.0),     0, "StaffAnchor_Lv04_ChefExpert" if idx in (2, 5) else "StaffAnchor_Lv01_Rookie", "Acc_SilverServingTray"),
            ("Manager",   (-11.5, 0.0, -8.5), -90, "StaffAnchor_Lv07_MasterBianLian" if idx in (2, 5) else "StaffAnchor_Lv01_Rookie", "Acc_VIPClipboard"),
            ("Performer", (-1.5, 1.2, 19.5),  180, "StaffAnchor_Lv07_MasterBianLian", "Acc_FireFan"),
        ]
        for role, (sx, sy, sz), syaw, rig_id, acc_id in staff_plan:
            rmat = origin @ roblox_to_blender_mat(sx, sy, sz, syaw)
            place_instance(rig_id, rmat, c_f1, paths, cache, f"P{idx}_Staff_{role}")
            place_instance(acc_id, origin @ roblox_to_blender_mat(sx, sy + 3.2, sz + 1.0, syaw), c_f1, paths, cache, f"P{idx}_Acc_{role}")

    # Populate ALL 4 Rear Logistics Lanes on BOTH West & East sides with all 13 Batch D vehicles!
    logi_col = get_or_make_collection("Logistics")
    vehicles = [
        # West lanes (Side = -1)
        ("Veh_01_WalkerCart",       -74.0,  0.0,  -88, 180),
        ("Veh_02_Bicycle",          -74.0,  0.0,  -50, 180),
        ("Veh_03_Car",              -74.0,  0.0,  -16, 180),
        ("Veh_04_SmallTruck",       -74.0,  0.0,   18, 180),
        ("Veh_05_RefrigeratedTruck",-74.0,  0.0,   52, 180),
        ("Veh_06_ContainerTruck",   -74.0,  0.0,   88, 180),
        ("Veh_08_RiverBoat",        -104.5, -2.2, -55, 180),
        ("Veh_09_CargoTrawler",     -104.5, -2.2,   8, 180),
        ("Veh_10_OceanContainerShip",-104.5,-2.2,  66, 180),
        ("Veh_11_CargoPropPlane",   -128.75, 10.0, -45, 180),
        ("Veh_12_HeavyAirFreighter",-128.75, 10.0,  28, 180),
        ("Veh_13_CosmicSpaceship",  -149.6,  19.5,  0,   0),
        # East lanes (Side = +1) — showcasing hero trucks, ships, aircraft & spaceship clearly!
        ("Veh_04_SmallTruck",        74.0,  0.0,  -64,   0),
        ("Veh_07_18WheelerRig",      74.0,  0.0,  -10,   0),
        ("Veh_06_ContainerTruck",    74.0,  0.0,   42,   0),
        ("Veh_05_RefrigeratedTruck", 74.0,  0.0,   82,   0),
        ("Veh_08_RiverBoat",         104.5, -2.2, -64,   0),
        ("Veh_09_CargoTrawler",      104.5, -2.2,   0,   0),
        ("Veh_10_OceanContainerShip",104.5, -2.2,  64,   0),
        ("Veh_11_CargoPropPlane",    128.75, 10.0, -56,  0),
        ("Veh_12_HeavyAirFreighter", 128.75, 10.0,  16,  0),
        ("Veh_13_CosmicSpaceship",   149.6,  19.5, -64,  0),
        ("Veh_13_CosmicSpaceship",   149.6,  19.5,   0,  0),
        ("Veh_13_CosmicSpaceship",   149.6,  19.5,  64,  0),
    ]
    for v_id, vx, vy, vz, vyaw in vehicles:
        place_instance(v_id, roblox_to_blender_mat(vx, vy, vz, vyaw), logi_col, paths, cache, f"Veh_{v_id}_{vx}_{vz}")

    # Create camera
    cam_data = bpy.data.cameras.new("RenderCam")
    cam = bpy.data.objects.new("RenderCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    shot_filter = [s.strip() for s in os.environ.get("SHOT_FILTER", "").split(",") if s.strip()]

    def save_shot(filename, eye, target, lens=28.0, hide_cols=()):
        if shot_filter and not any(tok in filename for tok in shot_filter):
            return
        for col in hide_cols:
            col.hide_render = True
        look_at_camera(cam, eye, target, lens_mm=lens)
        out_path = os.path.join(OUT_DIR, filename)
        bpy.context.scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        shutil.copy2(out_path, os.path.join(ARTIFACT_DIR, filename))
        print(f"[RENDERED 480p] {filename}")
        for col in hide_cols:
            col.hide_render = False

    # 8 Multi-Angle 480p Shots covering Full World, Avenue, Logistics & Plot 5 Floor Cutaways!
    p5 = plot_cols[5]
    save_shot("full_map_480p_01_hero_street.png",    (0, 11, -104),     (0, 11, 20),     lens=24.0)
    save_shot("full_map_480p_02_aerial_iso.png",     (128, 112, -162),  (0, 8, 0),       lens=26.0)
    save_shot("full_map_480p_03_rear_logistics.png", (192, 54, -108),   (96, 8, 18),     lens=26.0)
    save_shot("full_map_480p_04_maxed_plot_3q.png",  (-2, 24, -46),     (42, 16, 2),     lens=26.0)
    save_shot("full_map_480p_05_floor1_cutaway.png", (14, 34, -42),     (41, 2.5, 1),    lens=26.0, hide_cols=(p5["F2"], p5["F3"]))
    save_shot("full_map_480p_06_floor2_cutaway.png", (14, 46, -42),     (41, 16.5, 0),   lens=26.0, hide_cols=(p5["F3"],))
    save_shot("full_map_480p_07_floor3_rooftop.png", (14, 52, -38),     (42, 31.0, 2),   lens=26.0)
    save_shot("full_map_480p_08_topdown_plan.png",   (0, 290, -2),      (0, 0, 0),       lens=24.0)

    print(f"All 8 full-map 480p renders completed -> {OUT_DIR}")


if __name__ == "__main__":
    main()
