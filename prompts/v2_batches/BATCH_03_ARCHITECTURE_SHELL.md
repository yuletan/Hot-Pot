# BATCH 03 / 08 — Restaurant Timber Shell, Qingwa Eaves, Atrium & Dragon Staircase (12 Models)

> **Copy everything below the divider and paste it directly to Batch AI #3.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 03 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 12 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_03_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_01_ancient_street_day.jpg`
- `greybox_v2/references/ref_04_courtyard_atrium_mezzanine.jpg`
- `greybox_v2/references/ref_06_dragon_grand_staircase.jpg`
- `greybox_v2/references/ref_07_shudaxia_booths_sidecarts.jpg`
- `greybox_v2/references/ref_08_grand_beamed_hall.jpg`

### Batch Art Direction
Aged dark rosewood timber columns on carved grey stone lotus drum bases, hollow geometric wood lattice windows, wuxia ink-wash accent murals, upturned Qingwa clay eaves, carved spindle courtyard balustrades, vaulted timber ceiling bays, monumental Dragon Grand Staircase, and Gold Lantern Express Elevator.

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_03_manifest.json` ONLY.**

### Special Batch 03 Modeling Notes
- **Structural Modularity:** Walls, corner pillars, eaves, atrium balustrades, and coffered ceiling bays snap together on a `12-stud` / `6-stud` grid (`±0.02` studs). Keep `Wall_BrickTimberSolid_12` solid on exterior with realistic aged dark timber.
- **Open Moon-Gate & Elevator Shaft:** `Wall_MoonGateEntry_12` MUST have an open circular/arched portal (`≥ 6.8 × 9.2` studs). `Elev_TimberGoldShaft` must be hollow with open doorway faces at `F1=0`, `F2=14.5`, `F3=28.5`.
- **Hero Sculpt:** `Stair_DragonGrandStaircase` is a flagship visual from `ref_06` — go all-out on `_H` with sculpted dragon balustrades, scales, clouds, and carved stone risers (split cleanly into sub-meshes ≤ `19,500` tris each).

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

## 4. Complete Asset Table — Batch 03 (12 Models × 4 LODs = 48 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Struct_TimberColumnLotus`** | Architecture | `2.0×13.5×2.0` | `0.56×3.78×0.56` | `base_center` | 0/9 | VL:`140-280` L:`700-1300` M:`2800-5200` H:`UNLIM`* | 04, 07, 08 |
| 2 | **`Wall_MoonGateEntry_12`** | Architecture | `12.0×13.5×1.4` | `3.36×3.78×0.392` | `base_center` | 0/1 | VL:`280-520` L:`1100-2100` M:`4500-8200` H:`UNLIM`* | 01, 05 |
| 3 | **`Wall_TimberLatticeWindow_12`** | Architecture | `12.0×13.5×1.2` | `3.36×3.78×0.336` | `base_center` | 0/6 | VL:`260-480` L:`1100-2100` M:`4400-8200` H:`UNLIM`* | 05, 07 |
| 4 | **`Wall_BrickTimberSolid_12`** | Architecture | `12.0×13.5×1.2` | `3.36×3.78×0.336` | `base_center` | 0/4 | VL:`90-180` L:`480-950` M:`2200-4600` H:`UNLIM`* | 01, 04 |
| 5 | **`Wall_WuxiaMuralPanel_12`** | Architecture | `12.0×13.5×1.2` | `3.36×3.78×0.336` | `base_center` | 0/2 | VL:`110-210` L:`550-1100` M:`2500-4800` H:`UNLIM`* | 07 |
| 6 | **`Eave_QingwaTiledCanopy_12`** | RoofTrim | `12.0×4.2×4.0` | `3.36×1.176×1.12` | `base_center` | 0/4 | VL:`220-400` L:`950-1850` M:`3800-7200` H:`UNLIM`* | 01, 04 |
| 7 | **`Eave_QingwaCornerCap`** | RoofTrim | `4.2×4.4×4.2` | `1.176×1.232×1.176` | `base_center` | 0/2 | VL:`180-320` L:`750-1450` M:`2900-5600` H:`UNLIM`* | 01, 03 |
| 8 | **`Struct_AtriumBalustrade_10`** | Architecture | `10.0×3.8×1.0` | `2.8×1.064×0.28` | `base_center` | 0/15 | VL:`240-440` L:`950-1850` M:`3400-6500` H:`UNLIM`* | 04, 09 |
| 9 | **`Struct_CofferedCeilingBay_12`** | Architecture | `12.0×2.2×12.0` | `3.36×0.616×3.36` | `ceiling_top_center` | 0/9 | VL:`200-380` L:`850-1650` M:`3400-6200` H:`UNLIM`* | 08 |
| 10 | **`Stair_DragonGrandStaircase`** | MonumentLandmark | `8.0×18.5×17.0` | `2.24×5.18×4.76` | `base_center` | 0/1 | VL:`850-1400` L:`2500-4000` M:`8500-14000` H:`UNLIM`* | 06 |
| 11 | **`Elev_TimberGoldShaft`** | Elevator | `7.6×29.5×7.6` | `2.128×8.26×2.128` | `base_center` | 0/1 | VL:`280-500` L:`1050-2000` M:`4000-7500` H:`UNLIM`* | 03, 04 |
| 12 | **`Elev_GoldLanternCab`** | Elevator | `6.2×9.2×6.2` | `1.736×2.576×1.736` | `base_center` | 0/1 | VL:`280-480` L:`1100-2050` M:`4200-7800` H:`UNLIM`* | 04, 08 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Struct_TimberColumnLotus` (Architecture)
- **Exact Dimensions:** `2.0 × 13.5 × 2.0` studs (`0.56 × 3.78 × 0.56` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Modular floor height 13.5 studs (spans Floor 1 Y=0->13.5 or Floor 2 Y=14.5->28.0); XZ centered
- **4-LOD Targets:** `VL`: 140-280 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1300 tris (1-2 meshes, 512px atlas) · `M`: 2800-5200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep lacquered walnut/rosewood, carved grey granite drum plinth, subtle antique gold capital trim
- **Visual Brief:** Authentic Sichuan structural column (from ref_04, ref_07, ref_08): sturdy dark stained round rosewood shaft resting on a carved grey stone lotus drum plinth base, topped with intricate layered wood dougong bracket capital.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`, `ref_08_grand_beamed_hall.jpg`
### 2. `Wall_MoonGateEntry_12` (Architecture)
- **Exact Dimensions:** `12.0 × 13.5 × 1.4` studs (`3.36 × 3.78 × 0.392` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Modular 12.0 W x 13.5 H wall bay; clear arched doorway opening >= 6.8 W x 9.2 H; exterior faces -Z
- **4-LOD Targets:** `VL`: 280-520 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4500-8200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Weathered cream lime plaster, grey brick dado, dark rosewood framing, burnished gold trim
- **Visual Brief:** Hero restaurant entrance wall (combining ref_01 & ref_05): aged brick lower wainscot skirt, lime-plaster upper frame with dark timber lintels, grand circular/keyhole moon-gate doorway framed in carved gilded timber arch trim, and open walk-through portal.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_05_lattice_booth_interior.jpg`
### 3. `Wall_TimberLatticeWindow_12` (Architecture)
- **Exact Dimensions:** `12.0 × 13.5 × 1.2` studs (`3.36 × 3.78 × 0.336` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Modular 12.0 W x 13.5 H bay; snaps flush beside Wall_MoonGateEntry_12; exterior faces -Z
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4400-8200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Carved rosewood lattice, warm glowing amber shoji/glass panes, grey brick base, subtle brass corner plates
- **Visual Brief:** Iconic Sichuan wood-lattice restaurant window wall (from ref_05 & ref_07): brick plinth base, dark timber framing, wide circular or rectangular hollow geometric fretwork window backed by softly glowing warm translucent rice-paper/glass panes.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 4. `Wall_BrickTimberSolid_12` (Architecture)
- **Exact Dimensions:** `12.0 × 13.5 × 1.2` studs (`3.36 × 3.78 × 0.336` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Modular 12.0 W x 13.5 H solid wall bay; exterior faces -Z
- **4-LOD Targets:** `VL`: 90-180 tris (1 mesh, <=256px atlas — A10s target) · `L`: 480-950 tris (1-2 meshes, 512px atlas) · `M`: 2200-4600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Blue-grey clay brick, textured warm cream plaster, dark stained cedar trim
- **Visual Brief:** Solid weathered Sichuan interior/exterior wall bay: aged blue-grey brick dado base, warm plaster upper panel framed by dark vertical timber studs, horizontal cornice molding, and carved lower wainscot reliefs.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_04_courtyard_atrium_mezzanine.jpg`
### 5. `Wall_WuxiaMuralPanel_12` (Architecture)
- **Exact Dimensions:** `12.0 × 13.5 × 1.2` studs (`3.36 × 3.78 × 0.336` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Modular 12.0 W x 13.5 H feature wall; mural art faces -Z toward diners
- **4-LOD Targets:** `VL`: 110-210 tris (1 mesh, <=256px atlas — A10s target) · `L`: 550-1100 tris (1-2 meshes, 512px atlas) · `M`: 2500-4800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm aged rice-paper plaster, crisp ink-wash painterly texture, dark timber border molding
- **Visual Brief:** Signature Shu Daxia accent feature wall (directly inspired by ref_07!): parchment-toned plaster panel featuring a dramatic hand-painted wuxia ink-wash mural of a bamboo-hat swordsman, misty mountains & vertical calligraphy poem inside carved dark-wood framing.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`
### 6. `Eave_QingwaTiledCanopy_12` (RoofTrim)
- **Exact Dimensions:** `12.0 × 4.2 × 4.0` studs (`3.36 × 1.176 × 1.12` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Mounts at wall top Y=11.8 projecting outward toward -Z (4.0 studs overhang); seamless X=±6.0
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3800-7200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Matte weathered charcoal-grey clay tiles (H models EVERY curved tile!), dark timber underside rafters
- **Visual Brief:** Curved overhanging Sichuan upturned clay-tile eave canopy (ref_01 & ref_04): sculpted dark-grey Qingwa cylindrical clay ridge tiles, round eave-end medallions (Wadang), exposed dark wooden rafters & purlins underneath, ready to hang red lanterns.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_04_courtyard_atrium_mezzanine.jpg`
### 7. `Eave_QingwaCornerCap` (RoofTrim)
- **Exact Dimensions:** `4.2 × 4.4 × 4.2` studs (`1.176 × 1.232 × 1.176` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Snaps flush to 90° exterior corner meetings of Eave_QingwaTiledCanopy_12 at Y=11.8
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 2900-5600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark grey glazed clay tiles, weathered ceramic ridge dragon-scroll tip, timber soffit
- **Visual Brief:** Sweeping upturned flying-eave corner hip tile cap joining two perpendicular Qingwa canopies with sculpted ceramic ridge beast/scroll finial at the tip.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_03_xiangxi_night_skybridge.jpg`
### 8. `Struct_AtriumBalustrade_10` (Architecture)
- **Exact Dimensions:** `10.0 × 3.8 × 1.0` studs (`2.8 × 1.064 × 0.28` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Modular 10.0 W x 3.8 H open-atrium railing for Floor 2 & Floor 3 edges; seamless X=±5.0
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3400-6500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged dark walnut/grey-brown weathered carved wood, bronze post finials, subtle red lacquer inner rail
- **Visual Brief:** Authentic courtyard mezzanine balcony railing (directly from ref_04!): weathered carved wood bottom fascia beam, tightly arrayed turned wooden balusters/spindles, ornate geometric inset fretwork rail caps, and capped corner newel posts.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_09_koi_courtyard_veranda.jpg`
### 9. `Struct_CofferedCeilingBay_12` (Architecture)
- **Exact Dimensions:** `12.0 × 2.2 × 12.0` studs (`3.36 × 0.616 × 3.36` m) | **Pivot:** `ceiling_top_center` | **Circular:** `False`
- **Snap Contract:** Top flush at Y=0.0 (hangs down to -2.2 under Floor 2/3 ceiling); seamless X=±6.0, Z=±6.0
- **4-LOD Targets:** `VL`: 200-380 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1650 tris (1-2 meshes, 512px atlas) · `M`: 3400-6200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Rich dark stained elm/cedar beams, lighter honey-toned ceiling slats, warm gold corner filigree
- **Visual Brief:** Grand vaulted timber ceiling coffer bay (inspired by ref_08!): crisscrossing exposed dark-wood roof beams, recessed arched slatted timber coffer strips, gilded fretwork corner brackets, and central medallion mount for a Palace Chandelier.
- **Ref Photos:** `ref_08_grand_beamed_hall.jpg`
### 10. `Stair_DragonGrandStaircase` (MonumentLandmark)
- **Exact Dimensions:** `8.0 × 18.5 × 17.0` studs (`2.24 × 5.18 × 4.76` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Ascends from Floor 1 (Y=0.0, front entry at Z=-8.5) up to Floor 2 (Y=14.5, landing at Z=+8.5); handrails peak at Y=18.5
- **4-LOD Targets:** `VL`: 850-1400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 2500-4000 tris (1-2 meshes, 512px atlas) · `M`: 8500-14000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Chiseled dark stone treads, carved crimson/gold timber rails, sculpted stone/metallic-bronze dragon with warm red lacquer belly scales
- **Visual Brief:** CENTERPIECE SCULPTED DRAGON GRAND STAIRCASE (directly inspired by ref_06!!): wide stone steps rising between carved wooden balustrades, topped by a breathtaking coiling silver-and-crimson sculpted Chinese dragon wrapping over the upper stair rail with dramatic horned head, glowing amber jaws, whiskers, layered scales, and billowing cloud base.
- **Ref Photos:** `ref_06_dragon_grand_staircase.jpg`
### 11. `Elev_TimberGoldShaft` (Elevator)
- **Exact Dimensions:** `7.6 × 29.5 × 7.6` studs (`2.128 × 8.26 × 2.128` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Spans full Floors 1->3 (Y=0.0 to Y=29.5); clear front doorway on -Z face matching Elev_CarvedSlidingDoors
- **4-LOD Targets:** `VL`: 280-500 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 4000-7500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark rosewood frame, brushed brass rails, architectural clear glass (alpha 0.25), Qingwa crown cap
- **Visual Brief:** Heritage luxury glass-and-timber Express Elevator shaft tower: 4 dark lacquered corner columns wrapped in antique brass corner brackets, clear beveled glass side curtain panels, interior brass guide rails, and upturned Qingwa mini-crown cap.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`, `ref_04_courtyard_atrium_mezzanine.jpg`
### 12. `Elev_GoldLanternCab` (Elevator)
- **Exact Dimensions:** `6.2 × 9.2 × 6.2` studs (`1.736 × 2.576 × 1.736` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Nests cleanly inside Elev_TimberGoldShaft (X/Z centered, floor flush at Y=0.0)
- **4-LOD Targets:** `VL`: 280-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2050 tris (1-2 meshes, 512px atlas) · `M`: 4200-7800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Burnished antique gold, dark lacquer wood, warm parchment glowing ceiling panel, clear beveled glass
- **Visual Brief:** Opulent imperial elevator cab shaped like a golden palace lantern: warm carved wood-and-brass floor trim, curved glass side walls, glowing warm amber paper ceiling dome, silk tassel corner accents, and subtle lit floor indicator strip.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_08_grand_beamed_hall.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_03/
├── <AssetId>_VL.glb      # 12 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 12 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 12 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 12 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_03_manifest.json
```

### `batch_03_manifest.json` Schema
```json
{
  "batch_id": "batch_03",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Struct_TimberColumnLotus",
      "lod": "H",
      "file": "Struct_TimberColumnLotus_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [2.0, 13.5, 2.0],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_03/` confirming ALL of the following:
1. Exactly **`48` `.glb` files** + `batch_03_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `48` files and triangle counts per LOD.
