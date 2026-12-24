# BATCH 06 / 08 — 10 Functional Restaurant Stations & Counter Props (12 Models)

> **Copy everything below the divider and paste it directly to Batch AI #6.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 06 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 12 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_06_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_04_courtyard_atrium_mezzanine.jpg`
- `greybox_v2/references/ref_05_lattice_booth_interior.jpg`
- `greybox_v2/references/ref_07_shudaxia_booths_sidecarts.jpg`
- `greybox_v2/references/ref_08_grand_beamed_hall.jpg`

### Batch Art Direction
Cohesive aged dark timber, lacquer red, brushed brass & warm parchment stations blending traditional Sichuan craftsmanship with playful Roblox tycoon readability (Cashier desk, open kitchen pass, DIY sauce pavilion, waiting lounge, snack cart, nail salon alcove, Bian Lian opera stage, intake conveyor, robot dock, courtyard tea set).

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_06_manifest.json` ONLY.**

### Special Batch 06 Modeling Notes
- **Clear Functional Silhouette:** Every station (`Cashier`, `Sauce Bar`, `Nail Salon`, `Waiting Bench`, `Kitchen Pass`, `Bian Lian Stage`, `Intake Conveyor`, `Robot Charging Dock`, `Tea Set`, `Tycoon Pad`) must read instantaneously from third-person camera height.
- **Glowing Green Pad Readability:** `Pad_GreenTycoonBase` uses Vibrant Green `#4EE44E` with beveled dark bronze rim and low profile (`H` flush for players to walk onto without tripping).
- **Open Kitchen & Stage Fronts:** Hero operator/customer interaction sides face strictly **`-Z`** in glTF so plot yaw snaps them toward walkways automatically.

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

## 4. Complete Asset Table — Batch 06 (12 Models × 4 LODs = 48 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Station_TimberCashierDesk`** | Station | `7.8×4.8×3.4` | `2.184×1.344×0.952` | `base_center` | 0/1 | VL:`240-420` L:`900-1750` M:`3400-6400` H:`UNLIM`* | 04, 08 |
| 2 | **`Station_OpenKitchenPass`** | Station | `9.6×9.6×4.2` | `2.688×2.688×1.176` | `base_center` | 0/1 | VL:`280-520` L:`1150-2200` M:`4400-8200` H:`UNLIM`* | 08, 04 |
| 3 | **`Station_DIYSaucePavilion`** | Station | `8.4×8.2×4.0` | `2.352×2.296×1.12` | `base_center` | 0/1 | VL:`260-480` L:`1050-2000` M:`4000-7600` H:`UNLIM`* | 07, 08 |
| 4 | **`Station_WaitingLoungeBench`** | Station | `7.4×3.6×2.8` | `2.072×1.008×0.784` | `base_center` | 0/1 | VL:`180-320` L:`750-1450` M:`2800-5200` H:`UNLIM`* | 04 |
| 5 | **`Station_WaitingSnackCart`** | Station | `4.4×4.6×2.6` | `1.232×1.288×0.728` | `base_center` | 0/1 | VL:`220-400` L:`900-1700` M:`3400-6400` H:`UNLIM`* | 04 |
| 6 | **`Station_NailSalonAlcove`** | Station | `6.0×5.0×3.4` | `1.68×1.4×0.952` | `base_center` | 0/1 | VL:`240-440` L:`950-1850` M:`3600-6800` H:`UNLIM`* | 04 |
| 7 | **`Station_BianLianOperaStage`** | Station | `14.0×11.5×8.5` | `3.92×3.22×2.38` | `base_center` | 0/1 | VL:`350-650` L:`1400-2600` M:`5200-9800` H:`UNLIM`* | 03, 08 |
| 8 | **`Station_IntakeConveyor`** | Station | `10.5×5.2×3.6` | `2.94×1.456×1.008` | `base_center` | 0/1 | VL:`240-420` L:`950-1800` M:`3600-6600` H:`UNLIM`* | 02 |
| 9 | **`Station_RobotChargingDock`** | Station | `4.4×4.8×3.6` | `1.232×1.344×1.008` | `base_center` | 0/1 | VL:`220-400` L:`850-1650` M:`3200-6000` H:`UNLIM`* | 03 |
| 10 | **`Station_CourtyardTeaSet`** | Station | `5.8×2.2×4.2` | `1.624×0.616×1.176` | `base_center` | 0/1 | VL:`180-340` L:`750-1450` M:`2800-5400` H:`UNLIM`* | 04, 05 |
| 11 | **`Prop_CashStackBundle`** | Prop | `2.2×0.9×1.4` | `0.616×0.252×0.392` | `base_center` | 0/1 | VL:`60-120` L:`320-650` M:`1200-2400` H:`UNLIM`* | 04 |
| 12 | **`Prop_CondimentSet`** | Prop | `3.6×1.9×2.4` | `1.008×0.532×0.672` | `base_center` | 0/6 | VL:`120-240` L:`550-1100` M:`2100-4000` H:`UNLIM`* | 05, 07 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Station_TimberCashierDesk` (Station)
- **Exact Dimensions:** `7.8 × 4.8 × 3.4` studs (`2.184 × 1.344 × 0.952` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Guest-facing carved front faces -Z; staff counter top at Y=3.6
- **4-LOD Targets:** `VL`: 240-420 tris (1 mesh, <=256px atlas — A10s target) · `L`: 900-1750 tris (1-2 meshes, 512px atlas) · `M`: 3400-6400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark lacquer rosewood, crimson recessed panels, veined marble top, brass bell, crisp glowing POS screen
- **Visual Brief:** Heritage timber-and-marble Unified Level 1 Cashier Desk (from ref_04!): rich carved front coin-medallion panels, white veined marble counter, modern retro-styled POS touch terminal, brass service bell, wooden abacus, and neat payment tray.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_08_grand_beamed_hall.jpg`
### 2. `Station_OpenKitchenPass` (Station)
- **Exact Dimensions:** `9.6 × 9.6 × 4.2` studs (`2.688 × 2.688 × 1.176` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Serving pass window faces -Z (toward Dining Hall); rear wall edge at +Z
- **4-LOD Targets:** `VL`: 280-520 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1150-2200 tris (1-2 meshes, 512px atlas) · `M`: 4400-8200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Brushed stainless steel, hammered copper pots, dark timber hood wrap, warm amber heat lamps
- **Visual Brief:** Authentic theatrical open hot-pot kitchen pass station: brushed stainless steel boiling broth vats & copper stock pots, heavy overhead timber-clad exhaust hood with riveted steel risers, hung cleavers & skimmers, prep shelf, and warm heat lamps.
- **Ref Photos:** `ref_08_grand_beamed_hall.jpg`, `ref_04_courtyard_atrium_mezzanine.jpg`
### 3. `Station_DIYSaucePavilion` (Station)
- **Exact Dimensions:** `8.4 × 8.2 × 4.0` studs (`2.352 × 2.296 × 1.12` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Guest front faces -Z; counter top at Y=3.5
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark carved wood, marble counter, glossy vivid sauce bowls, clear glass guard, Qingwa roof trim
- **Visual Brief:** Mini Qingwa-roofed DIY Hot Pot Sauce Mixing Bar pavilion! 8 recessed ceramic condiment bowls (chili oil, sesame paste, garlic, scallions, cilantro, satay, vinegar, soy) with tiny brass ladles, sneeze-guard glass canopy, soy bottles, and wood cabinet doors.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`, `ref_08_grand_beamed_hall.jpg`
### 4. `Station_WaitingLoungeBench` (Station)
- **Exact Dimensions:** `7.4 × 3.6 × 2.8` studs (`2.072 × 1.008 × 0.784` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seat front faces -Z; pairs beside Station_NailSalonAlcove
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 2800-5200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Tufted velvet crimson, gold piping, dark stained walnut legs
- **Visual Brief:** Tufted crimson-and-gold courtyard waiting bench with rolled bolsters, carved dark wood armrests, turned legs, and brass corner accents for guests queued outside.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 5. `Station_WaitingSnackCart` (Station)
- **Exact Dimensions:** `4.4 × 4.6 × 2.6` studs (`1.232 × 1.288 × 0.728` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Push handle at +X, front display faces -Z; wheels touch Y=0.0
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 900-1700 tris (1-2 meshes, 512px atlas) · `M`: 3400-6400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Lacquer wood, antique brass trim, clear glass dome, colorful glossy snack treats
- **Visual Brief:** Playful Haidilao-inspired complimentary waiting snack cart in heritage wood & brass: glass pastry dome, tiny ceramic trays of watermelon/peanuts/plum candies, sour plum juice dispenser jar, slatted lower shelf, and spoked brass wheels.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 6. `Station_NailSalonAlcove` (Station)
- **Exact Dimensions:** `6.0 × 5.0 × 3.4` studs (`1.68 × 1.4 × 0.952` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Guest front faces -Z; table height Y=3.0
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3600-6800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Soft blush-cream marble, brushed rose-gold, dark walnut accents, glossy miniature polish bottles
- **Visual Brief:** Famous hot-pot waiting perk! Heritage-chic manicure desk in cream marble, rose-gold & dark walnut wood trim, lit vanity mirror arch, tiny lined-up nail polish bottle racks, soft hand rest cushion, and warm desk lamp.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 7. `Station_BianLianOperaStage` (Station)
- **Exact Dimensions:** `14.0 × 11.5 × 8.5` studs (`3.92 × 3.22 × 2.38` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Audience-facing front apron at -Z; stage deck top flush at Y=1.2 (for Performer rig)
- **4-LOD Targets:** `VL`: 350-650 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1400-2600 tris (1-2 meshes, 512px atlas) · `M`: 5200-9800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep velvet crimson curtains, gilded sun backdrop, dark teakwood deck, Qingwa roof, warm glowing lanterns
- **Visual Brief:** Raised Sichuan Bian Lian face-changing opera stage: sweeping crimson-and-gold Qingwa roof canopy, carved raised platform steps, draped velvet proscenium curtains, glowing golden sunburst backdrop gong, and 4 festive glowing stage lanterns.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`, `ref_08_grand_beamed_hall.jpg`
### 8. `Station_IntakeConveyor` (Station)
- **Exact Dimensions:** `10.5 × 5.2 × 3.6` studs (`2.94 × 1.456 × 1.008` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Long belt axis runs along X (-5.25 -> +5.25); belt top surface at Y=2.8
- **4-LOD Targets:** `VL`: 240-420 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1800 tris (1-2 meshes, 512px atlas) · `M`: 3600-6600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark ribbed rubber belt, gunmetal riveted frame, brushed brass arrows, emissive green LED
- **Visual Brief:** 100% AFK rear dock intake conveyor belt combining heritage industrial charm with crisp gameplay readability: riveted charcoal steel rollers, rubberized segmented belt, brass directional arrow decals, wooden guide rails, scanner gate arch, and glowing green status LED.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 9. `Station_RobotChargingDock` (Station)
- **Exact Dimensions:** `4.4 × 4.8 × 3.6` studs (`1.232 × 1.344 × 1.008` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Robot docking bay faces -Z; floor contact ring flush at Y=0.25
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1650 tris (1-2 meshes, 512px atlas) · `M`: 3200-6000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Matte dark charcoal, lacquer-wood trim, emissive cyan LED bar & floor pad
- **Visual Brief:** Sleek low-profile charging alcove styled to harmonize with Sichuan wood interiors: curved dark-lacquer & charcoal dock housing, glowing cyan #3FD8F5 induction ring pad, vertical backlit charge bar meter, and brass trim.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 10. `Station_CourtyardTeaSet` (Station)
- **Exact Dimensions:** `5.8 × 2.2 × 4.2` studs (`1.624 × 0.616 × 1.176` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Low tea table rests flat at Y=0.0; cushions included tightly flanking X sides
- **4-LOD Targets:** `VL`: 180-340 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 2800-5400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark carved rootwood, celadon jade glaze ceramic, brushed brass kettle, woven bamboo tray
- **Visual Brief:** Serene Mezzanine gongfu tea lounge set: low carved dark-wood slatted table, celadon ceramic teapot, 4 tiny tea cups on bamboo draining tray, brass kettle, and 2 flat embroidered crimson floor cushions.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_05_lattice_booth_interior.jpg`
### 11. `Prop_CashStackBundle` (Prop)
- **Exact Dimensions:** `2.2 × 0.9 × 1.4` studs (`0.616 × 0.252 × 0.392` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Rest flat on Cashier Desk or Collect Cash Pad (Y=0.0)
- **4-LOD Targets:** `VL`: 60-120 tris (1 mesh, <=256px atlas — A10s target) · `L`: 320-650 tris (1-2 meshes, 512px atlas) · `M`: 1200-2400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Vibrant money green #4EE44E bills, satin gold bands, shiny brass/gold coins
- **Visual Brief:** Chunky Roblox-readable bundle of bound crisp green cash stacks held by imperial gold paper bands with scattered shiny gold coins beside it.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 12. `Prop_CondimentSet` (Prop)
- **Exact Dimensions:** `3.6 × 1.9 × 2.4` studs (`1.008 × 0.532 × 0.672` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Rest flat on tabletop (Y=3.0..3.4)
- **4-LOD Targets:** `VL`: 120-240 tris (1 mesh, <=256px atlas — A10s target) · `L`: 550-1100 tris (1-2 meshes, 512px atlas) · `M`: 2100-4000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm teak tray, glossy dark-amber glass bottles, white porcelain, crisp wood chopsticks
- **Visual Brief:** Authentic Sichuan hot pot table condiment caddy (from ref_05 & ref_07!): carved miniature wooden tray holding chili oil jar, vinegar bottle, wooden chopstick bucket packed with sticks, small porcelain dipping bowls, and folded tissue box.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_06/
├── <AssetId>_VL.glb      # 12 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 12 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 12 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 12 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_06_manifest.json
```

### `batch_06_manifest.json` Schema
```json
{
  "batch_id": "batch_06",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Station_TimberCashierDesk",
      "lod": "H",
      "file": "Station_TimberCashierDesk_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [7.8, 4.8, 3.4],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_06/` confirming ALL of the following:
1. Exactly **`48` `.glb` files** + `batch_06_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `48` files and triangle counts per LOD.
