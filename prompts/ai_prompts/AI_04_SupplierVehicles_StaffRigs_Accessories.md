# PROMPT FOR AI #4 — Batch D: 13 Supplier Delivery Vehicles (Lv 1–13) + 4 R15 Staff Anchor Rigs + 6 Staff Accessories (4 LODs Each)

> **Usage:** Copy everything below the horizontal rule and paste it directly to **AI #4**. It is **100% self-contained** — AI #4 does NOT need repository access (the public GitHub link is included only as optional reference).

---

## ROLE & MISSION

Act as a **Senior 3D Vehicle/Character Technical Artist & Blender Python (`bpy`) Pipeline Engineer** building modular Roblox 3D assets for **Imperial Hot Pot Tycoon (v1.0)**.

Your mission is to procedurally model, rig, audit, export, and render **Batch D (23 individual standalone assets: all 13 escalating Supplier Delivery Vehicles from Lv 1 Walker to Lv 13 Cosmic Spaceship + 4 Rigged R15 Staff Anchor Characters at Lv 1/4/7/10 + 6 Intermediate Staff Accessories)** in **Blender 4.0+ Python (`bpy`)**, generating **4 distinct performance LOD versions (`VL`, `L`, `M`, `H`) for EVERY asset**, exporting clean `.glb` files (plus Roblox-ready `.fbx` for the 4 rigged staff anchors!) + `manifest.json`, and rendering a **1920×1080 (Full HD 1080p) side-by-side 4-LOD comparison PNG for every single asset**.

*(Optional reference repository if you have web access: `https://github.com/yuletan/Hot-Pot` — everything required is specified completely below, so do NOT depend on fetching external files.)*

---

## 1. LOCKED ART DIRECTION & TECHNICAL STANDARDS (MANDATORY)

### Visual Style & Color Palette
Stylized, joyful, chunky cartoon-premium **Imperial Chinese Hot Pot Logistics & Staff** look:
- **Lacquer Red:** `#8B1E14` / bright `#B82A1C` / deep `#4E100A`
- **Warm Cream / Chef White:** `#FFF8EE` / `#F7F9FC`
- **Imperial Gold / Brass:** `#F5B841` (emissive highlight `#FFD873`)
- **Vibrant Green (Fresh Supply Accent):** `#4EE44E`
- **Charcoal / Tires:** `#1E1514`
- **Refrigerated / Orbital Cyan Glow:** `#3FD8F5` & **Cosmic Purple:** `#7E3AF2`
- **Maritime Navy / Cargo Orange / Aviation Silver:** `#1F3B5C` / `#E06A28` / `#CBD4DE`

### Exact Roblox Studio, glTF & FBX Import Rules
1. **Scale:** Strictly **`1 Roblox stud = 0.28 meters`** (`STUD = 0.28`). Target dimensions below are in **Roblox studs (`W × D × H`)**.
2. **Origin & Placement (`PivotTo` Ready):**
   - For all **13 Vehicles** and **6 Accessories**: bake transforms (`Ctrl+A`) and shift vertices so **bounding-box base center `(cx, cy, min_z)` sits strictly at `(0.0, 0.0, 0.0)`** (`< 0.01` stud tolerance), resting flush on `Z = 0` (`Y = 0` after glTF Y-up export), facing **`+Y` forward in Blender** (`-Z` forward in glTF).
   - For the **4 Rigged R15 Staff Anchors**: place armature & mesh origin strictly at `(0.0, 0.0, 0.0)` centered between the two feet (`min_z = 0.0`), facing `-Y` front (or consistent forward axis documented in `manifest.json`).
3. **Zero Floating Parts (CRITICAL):** Connect every wheel to its chassis via solid axles/fenders, connect airplane landing gear wheels to fuselage/wings via solid vertical struts + nose gear, connect bicycle forks/handlebars/pedals cleanly, and connect engine pylons to wings!
4. **Rigged FBX Rules (Staff Anchors Only):** Export each Staff Anchor LOD as BOTH `.fbx` (for Roblox Studio: `apply_scale_options='FBX_SCALE_UNITS'`, `add_leaf_bones=False`, `path_mode='COPY'`, `embed_textures=True`, `axis_forward='-Z'`, `axis_up='Y'`) AND `.glb` (for Three.js 3D viewer preview). Use a clean Roblox R15-compatible bone hierarchy (`HumanoidRootPart` → `LowerTorso` → `UpperTorso` → `Head`, `Left/RightUpperArm` → `LowerArm` → `Hand`, `Left/RightUpperLeg` → `LowerLeg` → `Foot`) with clean vertex weight assignments.
5. **Hard Roblox Per-Mesh Cap:** **EVERY mesh object MUST stay strictly `< 20,000` triangles**, even at `H` (High PC) LOD!

---

## 2. MANDATORY 4-LOD PERFORMANCE SPECIFICATION (EVERY ASSET)

Build **4 genuinely distinct procedural LOD variants** per asset (procedurally varying wheel segments, rim spokes, headlights/grilles, container corrugation, cockpit windows, propellers/turbines, clothing folds, and accessories — NO blind decimation):

| Suffix | Tier Name | Target Platform | Triangle Budget (Per Asset) | Procedural Detail Level |
| :--- | :--- | :--- | :---: | :--- |
| `_VL` | **Very Low** | Ultra-Low Mobile / Distant Fleet | `100 – 400` tris | Iconic silhouette, 8-seg wheels/limbs, 0 bevels, clean livery blocks |
| `_L` | **Low** | Standard Mobile / Tablet | `400 – 1,200` tris | 12-seg wheels, bumpers, mirrors, basic crates/windows/hats |
| `_M` | **Medium** | Desktop Default / High-End Mobile | `1,200 – 4,200` tris | 16–20 seg wheels w/ hubcaps, bevels, exhaust stacks, container ribs, headlights, crisp character trim |
| `_H` | **High** | Ultra PC Showcase | `4,200 – 15,000` tris *(strictly < 20K)* | 24–32 seg smooth wheels/hulls, multi-bevels, grilles, railings, twin props/turbines, sculpted dragon emblems & garments |

**Strict monotonic rule:** For every single asset, `tris(_VL) < tris(_L) < tris(_M) < tris(_H) < 20,000`.

---

## 3. YOUR 23 INDIVIDUAL ASSETS TO BUILD (BATCH D)

### Group 1 — All 13 Escalating Supplier Delivery Vehicles (4 Lanes: Road → Canal → Air → Orbital)
| # | Exact Asset ID | Lane & Supply Drop | Target Size (Studs `W × D × H`) | Visual Description |
| :-: | :--- | :---: | :---: | :--- |
| 1 | `Veh_01_WalkerCart` | Road (`+10`) | `2.8 × 4.2 × 3.2` | Wooden push-handcart with red lacquer side rails, brass handles, 2 spoked wheels connected by solid axle, loaded with miniature veggie & tofu crates. |
| 2 | `Veh_02_Bicycle` | Road (`+100`) | `2.4 × 5.2 × 3.4` | Stylized red-and-gold Chinese cargo delivery tricycle/bicycle with sturdy frame, handlebars, front headlamp, and rear insulated lacquer delivery box. |
| 3 | `Veh_03_Car` | Road (`+1K`) | `4.8 × 9.2 × 4.0` | Chunky retro-cute lacquer-red & cream Hot Pot delivery hatchback with golden roof-rack carrying tied ingredient boxes & glowing warm headlights. |
| 4 | `Veh_04_SmallTruck` | Road (`+10K`, Z1B Checkpoint) | `5.6 × 11.2 × 5.8` | Cute cab-over white-and-red Japanese/Chinese kei box truck with gold bumper, side mirrors, and red imperial stripe along cargo box. |
| 5 | `Veh_05_RefrigeratedTruck` | Road (`+100K`) | `6.2 × 13.5 × 6.8` | Sleek white-and-cyan chilled-seafood/Wagyu reefer truck with glowing cyan front roof cooling unit, silver roll-up rear door, and frosted snowflake motif. |
| 6 | `Veh_06_ContainerTruck` | Road (`+1M`) | `6.8 × 16.5 × 7.8` | Heavy crimson tractor cab hauling a ribbed corrugated Imperial Gold shipping container on a tandem-axle flatbed chassis. |
| 7 | `Veh_07_18WheelerRig` | Road (`+10M`) | `7.4 × 22.0 × 8.6` | Long-nose American/Chinese imperial semi-truck with twin chrome exhaust stacks, bullbar grille, 5 axle pairs, and massive red-and-gold branded mega-trailer. |
| 8 | `Veh_08_RiverBoat` | Canal (`+100M`, Z2 Checkpoint) | `5.8 × 12.5 × 4.6` | Traditional wooden sampan/canal supply boat with upturned red prow, curved bamboo-mat canopy roof, hanging bow lantern, and stacked cargo crates. |
| 9 | `Veh_09_CargoTrawler` | Canal (`+1B`) | `6.8 × 15.5 × 8.2` | Chunky navy-and-orange harbor supply trawler with white pilothouse, red smokestack, deck railings, and foredeck chilled seafood containers. |
| 10 | `Veh_10_OceanContainerShip` | Canal (`+10B`) | `8.5 × 20.0 × 10.5` | Stylized ocean mega-freighter with lacquer-dark hull, gold waterline trim, aft bridge tower, and colorful 3×2 stacked shipping containers. |
| 11 | `Veh_11_CargoPropPlane` | Air (`+100B`, Z3 Checkpoint) | `14.5 × 12.0 × 5.6` | Twin-engine silver-and-red high-wing cargo prop plane with twin wing-mounted golden nacelles, spinning-style prop blades, and **solid connected landing-gear struts + nose wheel**. |
| 12 | `Veh_12_HeavyAirFreighter` | Air (`+1T`) | `17.5 × 15.5 × 8.8` | Quad-jet jumbo white-gold-red imperial air-freighter with swept wings, 4 under-wing pylon-mounted cyan-glow turbines, T-tail, and **solid connected landing gear + nose wheel**. |
| 13 | `Veh_13_CosmicSpaceship` | Orbital (`+10T`) | `14.0 × 14.0 × 7.6` | Mythic Imperial Dragon-Gold & purple cosmic saucer freighter with glowing cyan anti-grav ring, crystal bridge dome, 4 swept red/gold thruster fins, landing pods, and under-belly beam emitter. |

### Group 2 — 4 Rigged R15 Staff Anchor Characters (`.fbx` + `.glb`, 4 LODs Each)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual Description |
| :-: | :--- | :---: | :--- |
| 14 | `StaffAnchor_Lv01_Rookie` | `3.0 × 2.0 × 5.4` | Stylized blocky-charming R15 character: red imperial tunic, cream waist apron, neat cap, warm friendly proportions (base rig for Lv 1–3 Staff). |
| 15 | `StaffAnchor_Lv04_ChefExpert` | `3.2 × 2.2 × 5.9` | Double-breasted crisp white chef jacket with gold buttons, dark trousers, red neckerchief, tall pleated white Chef Toque hat (base rig for Lv 4–6 Staff). |
| 16 | `StaffAnchor_Lv07_MasterBianLian` | `3.6 × 2.4 × 6.4` | Ornate crimson-and-gold Sichuan Opera silk robe with dramatic shoulder pauldrons, flowing back cape, and tall feathered Bian Lian headdress (base rig for Lv 7–9 Staff). |
| 17 | `StaffAnchor_Lv10_ImperialEmperor` | `4.0 × 2.8 × 6.8` | Royal purple, gold-embroidered dragon robe, wide imperial ceremonial sash, layered gilded shoulder mantle, and radiant beaded Imperial Crown (base rig for Lv 10 Grandmasters/Emperors). |

### Group 3 — 6 Intermediate Staff Accessories (Attachments for Lv 2–3, 5–6, 8–9)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual Description |
| :-: | :--- | :---: | :--- |
| 18 | `Acc_SilverServingTray` | `2.4 × 2.4 × 0.8` | Polished silver circular serving tray with gold rim carrying a miniature lacquer hot-pot bowl & cup. |
| 19 | `Acc_GoldenWokLadle` | `1.1 × 1.1 × 3.4` | Long golden-brass chef soup ladle with red insulated handle grip and deep rounded scoop cup. |
| 20 | `Acc_VIPClipboard` | `1.4 × 0.35 × 2.0` | Lacquer-red manager VIP reservation clipboard holding cream guest-list sheet under a gleaming gold spring clip (`0` open edges!). |
| 21 | `Acc_BianLianMask` | `1.8 × 1.0 × 2.4` | Bold crimson, white & gold painted Sichuan Opera face-changing mask topped with a miniature golden crest. |
| 22 | `Acc_FireFan` | `2.6 × 0.35 × 2.2` | Open folding Chinese opera silk fan with glowing orange-gold flame pattern and brass folding ribs. |
| 23 | `Acc_DragonCrownRankBadge` | `1.9 × 1.9 × 1.1` | Miniature wearable golden dragon rank crown studded with a front ruby gem and seated central gold finial (`0` gaps!). |

---

## 4. REQUIRED OUTPUTS, FOLDER LAYOUT & 1920×1080 RENDER SPEC

Write modular Blender Python scripts (e.g., `build_batch_d.py` + `render_lod_sheets.py`) and output:
1. **92 `.glb` files + 16 rigged `.fbx` files** under `exports/batch_d/`:
   - All 23 assets: `<AssetID>_VL.glb`, `_L.glb`, `_M.glb`, `_H.glb`.
   - Plus the 4 Staff Anchors: `StaffAnchor_*_VL/L/M/H.fbx` (Roblox-ready R15 rigs, `add_leaf_bones=False`).
2. **Machine-readable `exports/batch_d/manifest.json`** listing for every asset & LOD:
   - `asset_id`, `lod`, `glb_file`, `fbx_file` (or `null`), `triangles`, `vertices`, `mesh_count`, `bone_count`, `size_studs`, `origin_offset_studs`, `open_edges` (`0`), `passes_roblox_20k_cap` (`true`).
3. **23 Full HD 1920×1080 PNG comparison renders** under `renders/batch_d/<AssetID>_4LOD_1080p.png`:
   - **Exact resolution: `1920 × 1080` pixels** per asset!
   - Side-by-side 4-column layout (`VL | L | M | H`): top row lit 3/4 Cycles studio renders, bottom row wireframe-overlay renders, crimson/gold header bar with Asset ID + stud dimensions + exact tri count per LOD.
4. **Automated Audit Pass:** Verify all `92` GLBs & `16` FBXs re-import cleanly, `0` meshes `>= 20,000` tris, `0` open edges, strict `VL < L < M < H` triangle progression, `0` floating wheels/props, and all `23` PNGs are exact `1920×1080`.
