# BATCH 07 / 08 — 5 Hot Pot Vessels, 3 Hero Dishes & 6 Side-Cart / Perk Props (14 Models)

> **Copy everything below the divider and paste it directly to Batch AI #7.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 07 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 14 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_07_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_05_lattice_booth_interior.jpg`
- `greybox_v2/references/ref_07_shudaxia_booths_sidecarts.jpg`
- `greybox_v2/references/ref_08_grand_beamed_hall.jpg`

### Batch Art Direction
Appetizing glossy hot pot vessels with rich sculpted chili/bone/mushroom broths (Single -> Yin-Yang -> Quad-Grid -> 9-Grid Butter Bear -> Royal Dragon Banquet), tiered hero platters, Shu Daxia 2-tier wooden side ingredient caddy cart, sleek delivery robot, standard & 2x gold supply crates, bear plushie, and birthday cake.

---

## 2. Hard Technical Rules (Mandatory)
- **Linear Scale:** **`1 Roblox stud = 0.28 meters`**. Export ALL `.glb` geometry in **meters**, matching spec `W × H × D` within **`±0.02 studs` (`±0.0056 m`)** on modular tiles, walls, tables, and snap surfaces.
- **Coordinate Axes:** Standard glTF Y-up (**`+Y` Up, `-Z` Forward/Front, `+X` Right**). *(In Blender Z-up before export: `+Z` Up, `+Y` Front, `+X` Right; export with `export_yup=True, export_apply=True`.)*
- **Plot Front Convention:** Inside each 48×52 plot, local `-X` faces the street. Every front-facing asset MUST point its hero face toward **`-Z`** in glTF.
- **Pivots:**
  - `base_center`: `min Y = 0.0`, `X`/`Z` centered at `0.0`.
  - `ceiling_top_center`: `max Y = 0.0` (hangs downward into `-Y`).
  - `wall_back_center`: `max Z = 0.0` (mounts flush against wall, front faces `-Z`).
  - `wire_center`: centered along the catenary wire axis.
- **Geometry Hygiene:** Outward-facing normals, watertight/solid visible shells, zero NaN/Inf vertices, all PBR textures packed/embedded inside each `.glb` (no external file paths).
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_07_manifest.json` ONLY.**

### Special Batch 07 Modeling Notes
- **Tabletop Seating Fit:** All 5 hot pot vessels (`Pot_01_Single` through `Pot_05_RoyalDragonBanquet`) and 3 hero dishes sit cleanly at `base_center` (`min Y = 0.0`) so they drop straight onto Batch 05 tables.
- **Stylized Yet Rich Appetite Appeal:** Use rich glossy ceramic, hammered antique copper/brass, shimmering saffron/crimson chili broth (emissive accent allowed on `_M`/`_H`), sculpted butter bear in `Pot_04_NineGridButterBear`, and ornate twin dragon handles on `Pot_05_RoyalDragonBanquet`.
- **Side Caddy Cart (`Prop_SideCaddyCart`):** Faithful 2-tier dark walnut Shu Daxia rolling cart (`ref_07`) with caster wheels, towel rail, and raised rim trays.

---

## 3. 4-LOD Policy (Samsung Galaxy A10s `_VL` → Unlimited-Vertex PC `_H`)
| LOD | Target Hardware | Sub-Meshes / Draw Calls | Texture Budget | Geometry Rules |
|---|---|---|---|---|
| **`_VL`** | Ultra-low-end mobile (Samsung Galaxy A10s / PowerVR GE8320 / 2GB RAM) | 1 single merged mesh (zero split sub-meshes) | Max 256x256 shared atlas or vertex colors only (no normal/roughness maps) | Crisp recognizable silhouette, flat or baked-gradient shading, no tiny bevels/spindles/carvings |
| **`_L`** | Budget phones & older tablets | 1-2 merged meshes | Max 512x512 packed PBR atlas | Low-poly chamfered silhouettes, alpha-card or simplified lattice screens |
| **`_M`** | Standard PC, tablets & mid-range mobile (default balanced preset) | 2-5 logical material/part sub-meshes (each <= 19,500 tris) | 512-1024px PBR (BaseColor + Roughness + Metallic + Normal + Emissive where lit) | Rich carved timber silhouettes, beveled roof ridges, hollow lattices, clean UVs |
| **`_H`** | Gaming PC & high-end laptops (ultra-detailed flagship visuals) | As many logical sub-meshes as needed — EVERY individual sub-mesh MUST be <= 19,500 tris for Roblox Studio import | 1024-2048px PBR (full BaseColor, Normal, Roughness, Metallic, Emissive, AO baked) | NO TOTAL VERTEX OR TRIANGLE LIMIT! Full sculptural detail: individual Qingwa clay roof tiles, carved dragon scales, beveled mortar bricks, hollow lattice fretwork, layered fabric creases, realistic stone weathering. |

> **CRITICAL `_H` Guardrail:** There is **NO total vertex or triangle limit on `_H`** — go genuinely detailed and realistic! However, Roblox Studio rejects any *single* mesh object over ~20,000 triangles, so split every multi-part `_H.glb` (and `_M.glb`) into cleanly named logical sub-meshes where **every individual mesh object is strictly `≤ 19,500` triangles**.
> **CRITICAL `_VL` Guardrail:** Every `_VL.glb` MUST run smoothly on **Samsung Galaxy A10s (PowerVR GE8320, 2 GB RAM, 30+ FPS across 6 plots)** — strictly **1 merged mesh**, max **`256×256` atlas or vertex colors**, **zero** normal/roughness maps.

### Shared Material Palette
| Material Swatch | Hex |
|---|---|
| `AgedDarkTimber` | `#3B2418` |
| `RosewoodLacquer` | `#6B1C14` |
| `ImperialCrimson` | `#8B1E14` |
| `QingwaClayTile` | `#2F353B` |
| `LimePlaster` | `#EAE0CE` |
| `ChiseledGranite` | `#74787B` |
| `AntiqueBrassGold` | `#D4A036` |
| `WarmLanternGlow` | `#FFB84D` |
| `VibrantGreenPad` | `#4EE44E` |
| `CustomerCyan` | `#3FD8F5` |
| `OrbitalViolet` | `#7E3AF2` |
| `OutlineCharcoal` | `#1E1514` |

---

## 4. Complete Asset Table — Batch 07 (14 Models × 4 LODs = 56 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Pot_01_Single`** | Pot | `3.8×1.6×3.2` | `1.064×0.448×0.896` | `base_center` | 0/2 | VL:`120-240` L:`550-1100` M:`2200-4200` H:`UNLIM`* | 05, 07 |
| 2 | **`Pot_02_YinYang`** | Pot | `4.2×1.7×3.5` | `1.176×0.476×0.98` | `base_center` | 0/3 | VL:`160-300` L:`700-1350` M:`2800-5200` H:`UNLIM`* | 05, 07 |
| 3 | **`Pot_03_QuadGrid`** | Pot | `4.4×1.8×4.4` | `1.232×0.504×1.232` | `base_center` | 0/2 | VL:`180-320` L:`750-1450` M:`3000-5600` H:`UNLIM`* | 07 |
| 4 | **`Pot_04_NineGridButterBear`** | Pot | `4.6×2.8×4.6` | `1.288×0.784×1.288` | `base_center` | 0/3 | VL:`220-400` L:`950-1850` M:`3600-7000` H:`UNLIM`* | 07, 08 |
| 5 | **`Pot_05_RoyalDragonBanquet`** | Pot | `6.0×4.4×5.2` | `1.68×1.232×1.456` | `base_center` | 0/1 | VL:`260-480` L:`1100-2100` M:`4200-8200` H:`UNLIM`* | 06, 08 |
| 6 | **`Dish_WagyuBeefRose`** | Dish | `2.6×1.2×2.6` | `0.728×0.336×0.728` | `base_center` | 0/2 | VL:`120-240` L:`600-1200` M:`2400-4800` H:`UNLIM`* | 05, 07 |
| 7 | **`Dish_KingCrabPlatter`** | Dish | `3.2×1.3×2.4` | `0.896×0.364×0.672` | `base_center` | 0/2 | VL:`160-300` L:`700-1400` M:`2800-5400` H:`UNLIM`* | 07 |
| 8 | **`Dish_ImperialDragonTower`** | Dish | `3.0×3.8×3.0` | `0.84×1.064×0.84` | `base_center` | 0/1 | VL:`200-360` L:`900-1750` M:`3400-6800` H:`UNLIM`* | 08 |
| 9 | **`Prop_SideCaddyCart`** | Prop | `3.4×3.6×2.2` | `0.952×1.008×0.616` | `base_center` | 0/4 | VL:`140-260` L:`650-1250` M:`2400-4600` H:`UNLIM`* | 07 |
| 10 | **`Prop_DeliveryRobot`** | Prop | `2.8×6.2×2.8` | `0.784×1.736×0.784` | `base_center` | 0/1 | VL:`220-380` L:`950-1800` M:`3400-6400` H:`UNLIM`* | 07 |
| 11 | **`Prop_SupplyCrate_Std`** | Prop | `3.4×3.2×3.4` | `0.952×0.896×0.952` | `base_center` | 0/1 | VL:`100-180` L:`450-850` M:`1700-3400` H:`UNLIM`* | 02 |
| 12 | **`Prop_SupplyCrate_Gold2x`** | Prop | `3.4×3.8×3.4` | `0.952×1.064×0.952` | `base_center` | 0/1 | VL:`160-300` L:`700-1350` M:`2600-5000` H:`UNLIM`* | 03 |
| 13 | **`Prop_CompanionBearPlushie`** | Prop | `2.8×3.8×2.5` | `0.784×1.064×0.7` | `base_center` | 0/1 | VL:`180-340` L:`750-1450` M:`2900-5600` H:`UNLIM`* | 05 |
| 14 | **`Prop_BirthdayCake`** | Prop | `3.6×3.8×3.6` | `1.008×1.064×1.008` | `base_center` | 0/1 | VL:`200-360` L:`850-1650` M:`3200-6000` H:`UNLIM`* | 05 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Pot_01_Single` (Pot)
- **Exact Dimensions:** `3.8 × 1.6 × 3.2` studs (`1.064 × 0.448 × 0.896` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=0.0; broth surface fully visible from above (NO lid!)
- **4-LOD Targets:** `VL`: 120-240 tris (1 mesh, <=256px atlas — A10s target) · `L`: 550-1100 tris (1-2 meshes, 512px atlas) · `M`: 2200-4200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Brushed stainless steel, glossy creamy broth, vibrant fresh herb/goji toppings
- **Visual Brief:** Tier 1 Common Single Hot Pot vessel: hammered stainless steel pot with twin black heat-safe ear handles filled with steaming creamy bone broth, sliced scallions, goji berries, mushrooms, and tofu cubes.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 2. `Pot_02_YinYang` (Pot)
- **Exact Dimensions:** `4.2 × 1.7 × 3.5` studs (`1.176 × 0.476 × 0.98` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=0.0; open S-curved divider showing both broths cleanly
- **4-LOD Targets:** `VL`: 160-300 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1350 tris (1-2 meshes, 512px atlas) · `M`: 2800-5200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Hammered warm copper, glossy oil chili broth with whole dried chilies/peppercorns, creamy white bone broth
- **Visual Brief:** Tier 2 Rare Yin-Yang Dual Hot Pot (Yuanyang): hammered warm antique copper pot split by crisp S-curve divider — blazing glossy crimson Sichuan Mala chili broth on left, silky ivory tomato/bone broth with mushrooms & greens on right.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 3. `Pot_03_QuadGrid` (Pot)
- **Exact Dimensions:** `4.4 × 1.8 × 4.4` studs (`1.232 × 0.504 × 1.232` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=0.0; square brass pot divided cleanly into 4 quadrants
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 3000-5600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Brushed antique brass, 4 glossy distinct colored broth shaders with miniature floating garnish
- **Visual Brief:** Tier 3 Epic Quad-Grid 4-Flavor Pot: sculpted brushed bronze-gold square pot with rounded corners & side ring handles containing 4 distinct broths: Mala chili, rich tomato, wild forest mushroom, and golden chicken broth.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`
### 4. `Pot_04_NineGridButterBear` (Pot)
- **Exact Dimensions:** `4.6 × 2.8 × 4.6` studs (`1.288 × 0.784 × 1.288` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=0.0; sculpted cute butter bear sits right in the center grid cell!
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3600-7000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Lacquer crimson rim, brushed gold bands, glossy fiery chili oil, creamy golden butter bear sculpt
- **Visual Brief:** Tier 4 Legendary 9-Grid Chongqing Spicy Hot Pot! Iconic deep crimson-and-brass 3x3 grid iron pot brimming with bubbling fiery Mala chili oil, dried chilies, and an adorable sculpted golden beef-tallow Butter Bear perched proudly in the center compartment.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`, `ref_08_grand_beamed_hall.jpg`
### 5. `Pot_05_RoyalDragonBanquet` (Pot)
- **Exact Dimensions:** `6.0 × 4.4 × 5.2` studs (`1.68 × 1.232 × 1.456` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=0.0; twin arching dragons frame an open clear view of bubbling broth!
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4200-8200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Gleaming imperial gold, crimson lacquer enamel, glossy broth surface, tiny jade medallion inlays
- **Visual Brief:** Tier 5 Mythic Royal Dragon Banquet centerpiece vessel: pedestal-raised burnished imperial gold cauldron, twin ornate sculpted dragons arching upward to meet over a glowing pearl crest, open rim brimming with golden-crimson royal broth.
- **Ref Photos:** `ref_06_dragon_grand_staircase.jpg`, `ref_08_grand_beamed_hall.jpg`
### 6. `Dish_WagyuBeefRose` (Dish)
- **Exact Dimensions:** `2.6 × 1.2 × 2.6` studs (`0.728 × 0.336 × 0.728` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Flat ceramic platter bottom at Y=0.0
- **4-LOD Targets:** `VL`: 120-240 tris (1 mesh, <=256px atlas — A10s target) · `L`: 600-1200 tris (1-2 meshes, 512px atlas) · `M`: 2400-4800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Matte black lacquer, gold rim, rich marbled beef shader, fresh green leaf garnish
- **Visual Brief:** Luxury A5 Wagyu Beef Rose hero dish: square matte-black gold-rimmed lacquer plate displaying spiraled ribbons of marbled crimson-and-ivory A5 beef sculpted into a blooming rose over dark green perilla leaves.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 7. `Dish_KingCrabPlatter` (Dish)
- **Exact Dimensions:** `3.2 × 1.3 × 2.4` studs (`0.896 × 0.364 × 0.672` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Oval brass-trimmed platter bottom at Y=0.0
- **4-LOD Targets:** `VL`: 160-300 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1400 tris (1-2 meshes, 512px atlas) · `M`: 2800-5400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Translucent icy crystals, glossy vivid coral-red crab shell, antique gold rim, lemon yellow
- **Visual Brief:** Fresh King Crab hero platter: oval golden-edged tray heaped with translucent glistening crushed ice cubes supporting vivid coral-red king crab legs, bright lemon wedges, and a tiny green dipping sauce bowl.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`
### 8. `Dish_ImperialDragonTower` (Dish)
- **Exact Dimensions:** `3.0 × 3.8 × 3.0` studs (`0.84 × 1.064 × 0.84` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Dry-ice cloud base flat at Y=0.0; 3 vertical tiers topped by golden flame/pearl
- **4-LOD Targets:** `VL`: 200-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 900-1750 tris (1-2 meshes, 512px atlas) · `M`: 3400-6800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Fluffy frosted vapor base, glossy crimson lobster, brushed brass stand, warm glowing crest
- **Visual Brief:** Mythic 3-tier Imperial Dragon seafood & wagyu tasting tower rising from sculpted white dry-ice vapor puffs: stacked gold-edged round platters holding spiny lobster, dumplings, rolled meats, and topped by a glowing golden garnish finial.
- **Ref Photos:** `ref_08_grand_beamed_hall.jpg`
### 9. `Prop_SideCaddyCart` (Prop)
- **Exact Dimensions:** `3.4 × 3.6 × 2.2` studs (`0.952 × 1.008 × 0.616` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Rests flat beside dining tables at Y=0.0 (signature prop directly from ref_07!!)
- **4-LOD Targets:** `VL`: 140-260 tris (1 mesh, <=256px atlas — A10s target) · `L`: 650-1250 tris (1-2 meshes, 512px atlas) · `M`: 2400-4600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm satin walnut timber, cream porcelain plate, wooden tissue box, dark steel casters
- **Visual Brief:** AUTHENTIC SHU DAXIA 2-TIER WOODEN SIDE INGREDIENT CADDY CART (directly modeled from ref_07!): square warm walnut wooden rolling side table placed right beside hot pot booths, slotted upper shelf holding extra meat plate & tissue box, lower shelf holding folded menu/napkins, and 4 tiny caster wheels.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`
### 10. `Prop_DeliveryRobot` (Prop)
- **Exact Dimensions:** `2.8 × 6.2 × 2.8` studs (`0.784 × 1.736 × 0.784` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Wheels flat at Y=0.0; cute cat-ear face screen points -Z
- **4-LOD Targets:** `VL`: 220-380 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1800 tris (1-2 meshes, 512px atlas) · `M`: 3400-6400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Glossy pearl white shell, charcoal screen w/ glowing cyan eyes, lacquer red collar trim, brushed gold badge
- **Visual Brief:** Adorable high-tech restaurant delivery robot (BellaBot / Pudu style dressed in subtle imperial red/gold stripes!): rounded pearl-white body, glowing cyan LED smiling face screen, 3 stacked open serving trays, tiny red neckerchief collar, and stable circular base.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`
### 11. `Prop_SupplyCrate_Std` (Prop)
- **Exact Dimensions:** `3.4 × 3.2 × 3.4` studs (`0.952 × 0.896 × 0.952` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Flat bottom at Y=0.0; stacks cleanly on conveyor Y=2.8 or rear dock
- **4-LOD Targets:** `VL`: 100-180 tris (1 mesh, <=256px atlas — A10s target) · `L`: 450-850 tris (1-2 meshes, 512px atlas) · `M`: 1700-3400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Raw slatted pine wood, dark stamped stencil logo, matte iron corner braces
- **Visual Brief:** Sturdy slatted pine wooden ingredient delivery crate reinforced with iron corner brackets, diagonal braces, and a stamped crimson 'IMPERIAL' shipping emblem on each side.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 12. `Prop_SupplyCrate_Gold2x` (Prop)
- **Exact Dimensions:** `3.4 × 3.8 × 3.4` studs (`0.952 × 1.064 × 0.952` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Flat bottom at Y=0.0; embossed 3D '2X' badge faces outward on all 4 sides
- **4-LOD Targets:** `VL`: 160-300 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1350 tris (1-2 meshes, 512px atlas) · `M`: 2600-5000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Gleaming imperial gold, crimson silk bow, crisp raised 3D '2X' emblem, subtle emissive trim
- **Visual Brief:** Rare sparkling Golden Parcel supply crate (optional 2x burst reward): ornate brushed gold metal-bound lacquer chest with raised 3D cream-and-red '2X' emblem plates, silk ribbon cross-straps, and top golden bow knot.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 13. `Prop_CompanionBearPlushie` (Prop)
- **Exact Dimensions:** `2.8 × 3.8 × 2.5` studs (`0.784 × 1.064 × 0.7` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seated plushie base flat at Y=0.0; cute face points -Z
- **4-LOD Targets:** `VL`: 180-340 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 2900-5600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Soft warm caramel faux-fur matte shading (roughness 0.9), crimson silk scarf, tiny shiny gold bell
- **Visual Brief:** Plump cuddly hot-pot companion teddy bear plushie seated on a chair/tabletop wearing a tiny crimson imperial silk scarf with golden bell — soft sculpted ears, rounded snout, stitched paws.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`
### 14. `Prop_BirthdayCake` (Prop)
- **Exact Dimensions:** `3.6 × 3.8 × 3.6` studs (`1.008 × 1.064 × 1.008` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Round brass cake stand flat at Y=0.0
- **4-LOD Targets:** `VL`: 200-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1650 tris (1-2 meshes, 512px atlas) · `M`: 3200-6000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Matte cream frosting, glossy red berry/strawberry glaze, brushed brass stand, warm emissive candle flames
- **Visual Brief:** Festive 2-tier Birthday Swarm celebration cake on a golden pedestal stand: smooth cream frosting, glossy strawberry-pink drip glaze, piped whipped rosettes, fresh red berries, and 5 glowing lit birthday candles.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_07/
├── <AssetId>_VL.glb      # 14 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 14 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 14 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 14 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_07_manifest.json
```

### `batch_07_manifest.json` Schema
```json
{
  "batch_id": "batch_07",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Pot_01_Single",
      "lod": "H",
      "file": "Pot_01_Single_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [3.8, 1.6, 3.2],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_07/` confirming ALL of the following:
1. Exactly **`56` `.glb` files** + `batch_07_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `56` files and triangle counts per LOD.
