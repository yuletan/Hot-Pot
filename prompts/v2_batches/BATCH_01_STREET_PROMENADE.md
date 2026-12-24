# BATCH 01 / 08 — Night-Market Street Promenade & Landmarks (12 Models)

> **Copy everything below the divider and paste it directly to Batch AI #1.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 01 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 12 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_01_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_01_ancient_street_day.jpg`
- `greybox_v2/references/ref_03_xiangxi_night_skybridge.jpg`

### Batch Art Direction
Ancient Sichuan/Xiangxi cobblestone street, dark weathered timber & layered Qingwa upturned clay roofs, glowing sculptural Koi silk lanterns, dragon lamp posts, and the towering Diaojiaolou Sky-Bridge portal.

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_01_manifest.json` ONLY.**

### Special Batch 01 Modeling Notes
- **Seamless Z-tiling:** `Street_CobbleAvenueTile_24` and `Street_SteppedSidewalk_24` MUST tile cleanly along `Z = ±12.0` studs (`±3.36 m`) with zero gap or UV seam.
- **Open Archways:** `Street_PaifangSouthGate` clear span must stay ≥ `22 × 15` studs; `Street_DiaojiaolouSkyBridge` central arch ≥ `22 × 16` studs so players walk straight through.
- **Catenary & Overhead Pivots:** Check `wire_center` / `base_center` per row — lantern strings drape cleanly above `Y = 17.5` studs without blocking sightlines down the avenue.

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

## 4. Complete Asset Table — Batch 01 (12 Models × 4 LODs = 48 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Street_CobbleAvenueTile_24`** | TerrainTile | `22.0×0.6×24.0` | `6.16×0.168×6.72` | `base_center` | 11/0 | VL:`12-40` L:`180-400` M:`1200-3200` H:`UNLIM`* | 01, 03 |
| 2 | **`Street_SteppedSidewalk_24`** | TerrainTile | `6.0×0.5×24.0` | `1.68×0.14×6.72` | `base_center` | 22/0 | VL:`24-60` L:`220-500` M:`1400-3500` H:`UNLIM`* | 01, 02 |
| 3 | **`Street_AlleyCurbFiller_12`** | TerrainFiller | `48.0×1.2×12.0` | `13.44×0.336×3.36` | `base_center` | 8/0 | VL:`30-80` L:`260-600` M:`1500-3500` H:`UNLIM`* | 01, 02 |
| 4 | **`Street_PaifangSouthGate`** | Landmark | `38.0×26.0×8.0` | `10.64×7.28×2.24` | `base_center` | 1/0 | VL:`550-950` L:`1800-3400` M:`6500-12500` H:`UNLIM`* | 01, 03 |
| 5 | **`Street_DiaojiaolouSkyBridge`** | MonumentLandmark | `52.0×72.0×18.0` | `14.56×20.16×5.04` | `base_center` | 1/0 | VL:`900-1400` L:`2600-4000` M:`8500-14000` H:`UNLIM`* | 03 |
| 6 | **`Street_AmbientShopFacade_24`** | BackgroundArch | `10.0×20.0×24.0` | `2.8×5.6×6.72` | `base_center` | 4/0 | VL:`300-550` L:`1200-2200` M:`4500-7800` H:`UNLIM`* | 01, 03 |
| 7 | **`Street_MarketAwningStall`** | StreetProp | `6.5×8.5×9.0` | `1.82×2.38×2.52` | `base_center` | 4/0 | VL:`220-400` L:`850-1600` M:`3000-5500` H:`UNLIM`* | 03 |
| 8 | **`Street_FloatingKoiLanterns`** | OverheadDecor | `24.0×8.0×10.0` | `6.72×2.24×2.8` | `wire_center` | 6/0 | VL:`240-500` L:`1100-2100` M:`4000-7600` H:`UNLIM`* | 03 |
| 9 | **`Street_DragonLampPost`** | StreetLighting | `3.5×15.0×3.5` | `0.98×4.2×0.98` | `base_center` | 12/0 | VL:`180-340` L:`750-1450` M:`2800-5200` H:`UNLIM`* | 03 |
| 10 | **`Street_CalligraphyBanner`** | StreetDecor | `2.2×8.0×0.4` | `0.616×2.24×0.112` | `wall_back_center` | 12/0 | VL:`40-90` L:`240-500` M:`900-1900` H:`UNLIM`* | 03 |
| 11 | **`Street_PlanterTrellisBox`** | StreetDecor | `4.2×5.5×2.0` | `1.176×1.54×0.56` | `base_center` | 4/0 | VL:`140-280` L:`700-1300` M:`2600-5000` H:`UNLIM`* | 01 |
| 12 | **`Pad_DineHerePedestal`** | GameplayPad | `3.6×5.8×4.8` | `1.008×1.624×1.344` | `base_center` | 6/0 | VL:`220-380` L:`900-1650` M:`3200-5800` H:`UNLIM`* | 01, 03 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Street_CobbleAvenueTile_24` (TerrainTile)
- **Exact Dimensions:** `22.0 × 0.6 × 24.0` studs (`6.16 × 0.168 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless tile edges along Z=±12.0; top walkable face sits flush at Y=0.6 (place slab at Y=-0.6 so top=0.0)
- **4-LOD Targets:** `VL`: 12-40 tris (1 mesh, <=256px atlas — A10s target) · `L`: 180-400 tris (1-2 meshes, 512px atlas) · `M`: 1200-3200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Wet stone PBR (roughness 0.25-0.65), moss crevices, recessed mortar grooves (H models real relief stones)
- **Visual Brief:** Weathered ancient Sichuan grey-blue granite flagstones & mossy cobblestone avenue, subtly crowned drainage seams, damp evening specular sheen for lantern reflections.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_03_xiangxi_night_skybridge.jpg`
### 2. `Street_SteppedSidewalk_24` (TerrainTile)
- **Exact Dimensions:** `6.0 × 0.5 × 24.0` studs (`1.68 × 0.14 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless Z=±12.0; beveled curb along local +X or -X edge; top at Y=0.5 above road
- **4-LOD Targets:** `VL`: 24-60 tris (1 mesh, <=256px atlas — A10s target) · `L`: 220-500 tris (1-2 meshes, 512px atlas) · `M`: 1400-3500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged grey granite, weathered curb moss, subtle stone chisel normals
- **Visual Brief:** Raised chiseled granite sidewalk curb strip with dark stone tactile edge, mossy step seam, and subtle carved drain grating.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_02_service_alley_trikes.jpg`
### 3. `Street_AlleyCurbFiller_12` (TerrainFiller)
- **Exact Dimensions:** `48.0 × 1.2 × 12.0` studs (`13.44 × 0.336 × 3.36` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Fills the 12-stud north-south gap between adjacent 48x52 player plots (local X spans plot depth, Z=12.0)
- **4-LOD Targets:** `VL`: 30-80 tris (1 mesh, <=256px atlas — A10s target) · `L`: 260-600 tris (1-2 meshes, 512px atlas) · `M`: 1500-3500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark brick, cobblestone, damp moss, muted green bamboo
- **Visual Brief:** Narrow cobblestone side-alley ground pad bordered by low mossy brick curb walls, decorative drain stones, bamboo planter corner, and subtle stone stepping pads.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_02_service_alley_trikes.jpg`
### 4. `Street_PaifangSouthGate` (Landmark)
- **Exact Dimensions:** `38.0 × 26.0 × 8.0` studs (`10.64 × 7.28 × 2.24` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Centered over avenue at Z=-114; clear central walk-through opening MUST be >= 22.0 W x 15.0 H
- **4-LOD Targets:** `VL`: 550-950 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1800-3400 tris (1-2 meshes, 512px atlas) · `M`: 6500-12500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Lacquer dark wood (#3B2418), aged crimson (#7D1B14), Qingwa clay (#2F353B), antique brass (#C9973E), warm emissive lanterns
- **Visual Brief:** Grand Sichuan triple-bay Paifang entrance gate with upturned dark-grey Qingwa clay tiled roofs, carved dougong bracket clusters, gold plaque framing, red silk lanterns hanging beneath eaves, and stone drum pillar plinths.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_03_xiangxi_night_skybridge.jpg`
### 5. `Street_DiaojiaolouSkyBridge` (MonumentLandmark)
- **Exact Dimensions:** `52.0 × 72.0 × 18.0` studs (`14.56 × 20.16 × 5.04` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Iconic North backdrop centerpiece at Z=+114; lower central arch opening MUST be >= 22.0 W x 24.0 H
- **4-LOD Targets:** `VL`: 900-1400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 2600-4000 tris (1-2 meshes, 512px atlas) · `M`: 8500-14000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm honey-amber emissive timber windows, dark cedar stilt beams, layered charcoal Qingwa tiles, subtle uplight gold accents
- **Visual Brief:** Monumental Xiangxi/Chongqing multi-tier stilt-house (Diaojiaolou) Sky-Bridge towering over the street! Asymmetric cantilevered cliffside towers on left/right joined by a warm backlit lattice sky-bridge, sweeping upturned Qingwa roofs, golden glowing window rows, and spotlight beams under the bridge soffit.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 6. `Street_AmbientShopFacade_24` (BackgroundArch)
- **Exact Dimensions:** `10.0 × 20.0 × 24.0` studs (`2.8 × 5.6 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Front facade faces -Z; sits at end-plazas & street corners; flat back wall at Z=+12.0
- **4-LOD Targets:** `VL`: 300-550 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1200-2200 tris (1-2 meshes, 512px atlas) · `M`: 4500-7800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged cedar planks, whitewashed lime plaster panels, dark grey brick plinth, warm window glow
- **Visual Brief:** 2-story weathered Sichuan timber shopfront filling street corners: carved lattice shutters, glowing amber shop window interior backing, layered dark Qingwa eave overhang, hanging woven reed/paper lanterns, and stone foundation skirt.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_03_xiangxi_night_skybridge.jpg`
### 7. `Street_MarketAwningStall` (StreetProp)
- **Exact Dimensions:** `6.5 × 8.5 × 9.0` studs (`1.82 × 2.38 × 2.52` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Front serving counter faces -Z; rests flat at Y=0.5 on sidewalk
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1600 tris (1-2 meshes, 512px atlas) · `M`: 3000-5500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Canvas olive/cream fabric, dark stained pine wood, ceramic jars, warm bulb emissive
- **Visual Brief:** Cozy Sichuan night-market canvas awning snack/souvenir stall with dark timber corner posts, angled canvas canopy, warm string lamp bulb under eave, wooden counter loaded with jars/trays/baskets, and hanging fabric pennant.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 8. `Street_FloatingKoiLanterns` (OverheadDecor)
- **Exact Dimensions:** `24.0 × 8.0 × 10.0` studs (`6.72 × 2.24 × 2.8` m) | **Pivot:** `wire_center` | **Circular:** `False`
- **Snap Contract:** Origin centered on catenary wire spanning X=-12..+12 across central avenue at Y=16.5..22.0
- **4-LOD Targets:** `VL`: 240-500 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Translucent amber-gold silk emissive texture with painted carp scales, dark wire rigging, warm rim gradient
- **Visual Brief:** Cluster of 5 translucent glowing golden-orange silk Koi fish lanterns suspended mid-air above the avenue on thin braided steel cables (modeled from ref_03!), gracefully curved fins, sweeping tails, internal warm amber glow.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 9. `Street_DragonLampPost` (StreetLighting)
- **Exact Dimensions:** `3.5 × 15.0 × 3.5` studs (`0.98 × 4.2 × 0.98` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Base plinth centered at Y=0; sculpted bracket arm projects toward -Z (over street)
- **4-LOD Targets:** `VL`: 180-340 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 2800-5200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark carved teakwood, antique bronze collar, warm frosted paper emissive lantern
- **Visual Brief:** Ornamental Xiangxi wooden street lamp post with stone lotus footing, rising octagonal timber shaft, carved swooping dragon/phoenix rooflet arm, warm hexagonal hanging lantern, and crossbar bracket ready for silk calligraphy banner.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 10. `Street_CalligraphyBanner` (StreetDecor)
- **Exact Dimensions:** `2.2 × 8.0 × 0.4` studs (`0.616 × 2.24 × 0.112` m) | **Pivot:** `wall_back_center` | **Circular:** `False`
- **Snap Contract:** Top hanger rod touches Y=+4.0, back face Z=0.0, front graphic faces -Z
- **4-LOD Targets:** `VL`: 40-90 tris (1 mesh, <=256px atlas — A10s target) · `L`: 240-500 tris (1-2 meshes, 512px atlas) · `M`: 900-1900 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Backlit parchment/silk saffron emissive, dark charcoal brush calligraphy motif, crimson tassel
- **Visual Brief:** Vertical glowing saffron-amber silk street banner framed in dark wood trim with painted bold traditional calligraphy silhouette & bottom fringe tassel.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 11. `Street_PlanterTrellisBox` (StreetDecor)
- **Exact Dimensions:** `4.2 × 5.5 × 2.0` studs (`1.176 × 1.54 × 0.56` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Back edge sits flush against shopfronts (+Z); foliage rises naturally from wooden trough
- **4-LOD Targets:** `VL`: 140-280 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1300 tris (1-2 meshes, 512px atlas) · `M`: 2600-5000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Weathered slatted cedar, natural green leaf cards (M/L) or sculpted leaves (H), red camellia accents
- **Visual Brief:** Rustic Sichuan wooden street planter trough with diagonal bamboo lattice trellis panel, dark soil, trailing leafy vines, potted red blooms, and small mossy corner stones (from ref_01!).
- **Ref Photos:** `ref_01_ancient_street_day.jpg`
### 12. `Pad_DineHerePedestal` (GameplayPad)
- **Exact Dimensions:** `3.6 × 5.8 × 4.8` studs (`1.008 × 1.624 × 1.344` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Front cyan step-pad faces -Z (into avenue); pedestal holds glowing menu podium
- **4-LOD Targets:** `VL`: 220-380 tris (1 mesh, <=256px atlas — A10s target) · `L`: 900-1650 tris (1-2 meshes, 512px atlas) · `M`: 3200-5800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark rosewood, lacquer crimson, antique gold, emissive cyan #3FD8F5 step pad, warm ivory parchment menu
- **Visual Brief:** Playable Customer Mode entry arch & pedestal outside each plot: dark timber miniature Qingwa roofed arch reading 'DINE HERE!' in warm gold, red hanging mini-lanterns, lectern menu book, and glowing cyan chevron floor step pad.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_03_xiangxi_night_skybridge.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_01/
├── <AssetId>_VL.glb      # 12 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 12 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 12 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 12 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_01_manifest.json
```

### `batch_01_manifest.json` Schema
```json
{
  "batch_id": "batch_01",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Street_CobbleAvenueTile_24",
      "lod": "H",
      "file": "Street_CobbleAvenueTile_24_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [22.0, 0.6, 24.0],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_01/` confirming ALL of the following:
1. Exactly **`48` `.glb` files** + `batch_01_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `48` files and triangle counts per LOD.
