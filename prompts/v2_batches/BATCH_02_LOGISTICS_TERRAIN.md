# BATCH 02 / 08 — Rear 4-Lane Logistics Terrain & Harbor/Cliff Props (11 Models)

> **Copy everything below the divider and paste it directly to Batch AI #2.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 02 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 11 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_02_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_02_service_alley_trikes.jpg`
- `greybox_v2/references/ref_03_xiangxi_night_skybridge.jpg`

### Batch Art Direction
Seamless old-town rear service road, recessed stone-walled harbor canal with timber cargo piers & red steel cranes, terraced green Sichuan cliff hills supporting an airfield runway, pagoda ATC tower, and glowing orbital beam pads.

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_02_manifest.json` ONLY.**

### Special Batch 02 Modeling Notes
- **No Plot Overlap:** Rear logistics lanes sit behind `X = ±65` studs (`Road`, `Canal`, `Cliff Airfield`, `Orbital Pad`). Keep modular edges flush within `±0.02` studs.
- **Recessed Canal Depth:** Canal water sits at `Y = -2.4` studs with stone bed down to `-5.5`; ensure embankment retaining walls drop cleanly below water level with no z-fighting gaps.
- **Open Dock Arch:** `Logi_RearDockGateArch` opening must stay ≥ `12 × 8.5` studs so supplier crates and the rear Intake Conveyor feed straight through.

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

## 4. Complete Asset Table — Batch 02 (11 Models × 4 LODs = 44 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Logi_ServiceRoadTile_24`** | TerrainTile | `18.0×0.6×24.0` | `5.04×0.168×6.72` | `base_center` | 22/0 | VL:`12-40` L:`160-360` M:`900-2400` H:`UNLIM`* | 02 |
| 2 | **`Logi_CanalWaterSegment_24`** | TerrainTile | `26.0×1.0×24.0` | `7.28×0.28×6.72` | `base_center` | 22/0 | VL:`16-40` L:`200-450` M:`1200-2800` H:`UNLIM`* | 02 |
| 3 | **`Logi_StoneQuayWall_24`** | TerrainWall | `2.5×6.0×24.0` | `0.7×1.68×6.72` | `base_center` | 22/0 | VL:`40-90` L:`320-680` M:`1800-3600` H:`UNLIM`* | 02 |
| 4 | **`Logi_TimberCargoPier`** | HarborProp | `16.0×3.2×10.0` | `4.48×0.896×2.8` | `base_center` | 6/0 | VL:`180-360` L:`850-1600` M:`3200-6000` H:`UNLIM`* | 02 |
| 5 | **`Logi_HarborJibCrane`** | HarborProp | `9.0×16.0×6.0` | `2.52×4.48×1.68` | `base_center` | 6/0 | VL:`240-440` L:`950-1750` M:`3600-6500` H:`UNLIM`* | 02 |
| 6 | **`Logi_CliffHillsideTier_24`** | TerrainWall | `12.0×12.5×24.0` | `3.36×3.5×6.72` | `base_center` | 22/0 | VL:`120-260` L:`700-1400` M:`3000-6200` H:`UNLIM`* | 02 |
| 7 | **`Logi_RunwayStripTile_24`** | TerrainTile | `20.0×1.0×24.0` | `5.6×0.28×6.72` | `base_center` | 22/0 | VL:`16-40` L:`180-380` M:`1000-2600` H:`UNLIM`* | 02 |
| 8 | **`Logi_PagodaControlTower`** | Landmark | `12.0×28.0×12.0` | `3.36×7.84×3.36` | `base_center` | 2/0 | VL:`420-760` L:`1500-2800` M:`5500-10500` H:`UNLIM`* | 03 |
| 9 | **`Logi_OrbitalBeamPad`** | SciFiLandmark | `18.0×12.0×18.0` | `5.04×3.36×5.04` | `base_center` | 6/0 | VL:`350-600` L:`1400-2600` M:`4800-9000` H:`UNLIM`* | 03 |
| 10 | **`Logi_RearDockGateArch`** | Architecture | `2.5×11.0×16.0` | `0.7×3.08×4.48` | `base_center` | 0/1 | VL:`200-360` L:`850-1600` M:`3200-5800` H:`UNLIM`* | 01, 02 |
| 11 | **`Pad_GreenTycoonBase`** | GameplayPad | `4.8×0.45×4.8` | `1.344×0.126×1.344` | `base_center` | 0/1 | VL:`140-260` L:`550-1050` M:`2200-4200` H:`UNLIM`* | 01 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Logi_ServiceRoadTile_24` (TerrainTile)
- **Exact Dimensions:** `18.0 × 0.6 × 24.0` studs (`5.04 × 0.168 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless Z=±12.0; top asphalt/concrete road surface flush at Y=0.6 (place at Y=-0.6 so top=0.0)
- **4-LOD Targets:** `VL`: 12-40 tris (1 mesh, <=256px atlas — A10s target) · `L`: 160-360 tris (1-2 meshes, 512px atlas) · `M`: 900-2400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Worn matte asphalt PBR, subtle oil/dust variation, moss edge strips, muted ochre lane markings
- **Visual Brief:** Weathered Sichuan old-town service road tile (from ref_02): worn grey asphalt/concrete with faded ochre dashed center line, dusty wheel wear, mossy kerbstone shoulders, and cast-iron drainage grates.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 2. `Logi_CanalWaterSegment_24` (TerrainTile)
- **Exact Dimensions:** `26.0 × 1.0 × 24.0` studs (`7.28 × 0.28 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless Z=±12.0; top water plane sits at Y=-2.4 relative to Y=0 road level
- **4-LOD Targets:** `VL`: 16-40 tris (1 mesh, <=256px atlas — A10s target) · `L`: 200-450 tris (1-2 meshes, 512px atlas) · `M`: 1200-2800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep teal river water (roughness 0.08-0.18), animated-ready normal ripples, subtle depth gradient
- **Visual Brief:** Deep emerald-teal harbor canal water tile with subtle directional current ripples, soft stone-edge foam line, and deep river-bed color gradient (looks great both static and with scrolling normals).
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 3. `Logi_StoneQuayWall_24` (TerrainWall)
- **Exact Dimensions:** `2.5 × 6.0 × 24.0` studs (`0.7 × 1.68 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless Z=±12.0; spans Y=-6.0 (canal bed) up to Y=0.0 (road lip); wet algae line near Y=-2.4
- **4-LOD Targets:** `VL`: 40-90 tris (1 mesh, <=256px atlas — A10s target) · `L`: 320-680 tris (1-2 meshes, 512px atlas) · `M`: 1800-3600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Wet granite masonry, dark algae waterline band, oxidized iron mooring rings
- **Visual Brief:** Heavy masonry river quay retaining wall with dressed grey granite blocks, wet dark tidal waterline band, hanging iron mooring rings, and stone coping rail.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 4. `Logi_TimberCargoPier` (HarborProp)
- **Exact Dimensions:** `16.0 × 3.2 × 10.0` studs (`4.48 × 0.896 × 2.8` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Attaches flush to quay edge along local -X/+X, deck top at Y=0.0 (pilings extend down to Y=-3.2)
- **4-LOD Targets:** `VL`: 180-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1600 tris (1-2 meshes, 512px atlas) · `M`: 3200-6000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Weathered plank timber, wet dark pilings, rusted iron bolts, hemp rope
- **Visual Brief:** Sturdy weathered timber cargo loading pier projecting over the canal: heavy soaked pilings with iron straps, plank deck with wheel bumper curbs, coiled hemp rope, timber bollards, and corner lantern post.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 5. `Logi_HarborJibCrane` (HarborProp)
- **Exact Dimensions:** `9.0 × 16.0 × 6.0` studs (`2.52 × 4.48 × 1.68` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Bolted base plate at Y=0.0 on cargo pier; boom projects toward -Z (over canal boats)
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1750 tris (1-2 meshes, 512px atlas) · `M`: 3600-6500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Weathered lacquer-red steel, scratched gunmetal pulleys, yellow/black hazard collar, dark cable
- **Visual Brief:** Industrial-meets-heritage Sichuan red-painted steel harbor jib crane with concrete base collar, truss boom arm, riveted pulley head, braided steel cable hook, and subtle brass safety plaque.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 6. `Logi_CliffHillsideTier_24` (TerrainWall)
- **Exact Dimensions:** `12.0 × 12.5 × 24.0` studs (`3.36 × 3.5 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless Z=±12.0; rises from canal wall Y=-2.5 up to airfield plateau Y=+10.0
- **4-LOD Targets:** `VL`: 120-260 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1400 tris (1-2 meshes, 512px atlas) · `M`: 3000-6200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Layered grey limestone, lush hillside moss & foliage, damp shadow crevices
- **Visual Brief:** Stepped Sichuan karst/mountain cliffside retaining bank (inspired by lush green hillside in ref_02): stratified grey limestone rock face, mossy ledges, stone buttress bands, and dense green shrubs/fern tufts.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 7. `Logi_RunwayStripTile_24` (TerrainTile)
- **Exact Dimensions:** `20.0 × 1.0 × 24.0` studs (`5.6 × 0.28 × 6.72` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seamless Z=±12.0; top tarmac surface sits at Y=+10.0 cliff airfield plateau
- **4-LOD Targets:** `VL`: 16-40 tris (1 mesh, <=256px atlas — A10s target) · `L`: 180-380 tris (1-2 meshes, 512px atlas) · `M`: 1000-2600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Gritty concrete tarmac, faded aviation markings, warm amber edge beacons
- **Visual Brief:** Cliffside airfield concrete runway strip tile with weathered expansion joints, crisp white centerline dashes, subtle rubber tire marks, amber edge shoulder lines, and low recessed LED edge lights.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 8. `Logi_PagodaControlTower` (Landmark)
- **Exact Dimensions:** `12.0 × 28.0 × 12.0` studs (`3.36 × 7.84 × 3.36` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Mounts at North/South runway ends at Y=+10.0 plateau
- **4-LOD Targets:** `VL`: 420-760 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1500-2800 tris (1-2 meshes, 512px atlas) · `M`: 5500-10500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged brick shaft, crimson timber mullions, tinted reflective glass, Qingwa roof tiles, red/amber aviation beacon
- **Visual Brief:** Signature blend of heritage & aviation: tapered stone-and-red-timber air traffic control tower topped by an octagonal glass observation deck and upturned dark-grey Qingwa pagoda roof with glowing beacon spire and radar dish.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 9. `Logi_OrbitalBeamPad` (SciFiLandmark)
- **Exact Dimensions:** `18.0 × 12.0 × 18.0` studs (`5.04 × 3.36 × 5.04` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Mounts centered on Orbital Deck at Y=+14.0; touchdown ring sits flush at +0.6 above pad base
- **4-LOD Targets:** `VL`: 350-600 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1400-2600 tris (1-2 meshes, 512px atlas) · `M`: 4800-9000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark basalt metal, antique brushed gold inlays, emissive cyan #3FD8F5 & violet #7E3AF2 energy rings
- **Visual Brief:** Royal sci-fi landing pad uniting imperial motifs with cosmic Tier-13 delivery: octagonal gold-trimmed basalt deck with inlaid glowing cyan/violet concentric beam rings, 4 carved dragon-coil energy pylons, and holographic guide chevrons.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 10. `Logi_RearDockGateArch` (Architecture)
- **Exact Dimensions:** `2.5 × 11.0 × 16.0` studs (`0.7 × 3.08 × 4.48` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Frames rear plot supply portal at local X=+23.3, Z=0.0; clear pass-through opening >= 12.0 W x 8.5 H
- **4-LOD Targets:** `VL`: 200-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1600 tris (1-2 meshes, 512px atlas) · `M`: 3200-5800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged red/dark cedar, grey brick piers, wrought iron brackets, amber safety beacon
- **Visual Brief:** Heavy timber-and-brick rear delivery archway linking plot Intake Conveyor to the Service Road: rolled Qingwa rain hood, iron-studded open lintel beam, hanging amber loading lantern, and painted clearance stripe.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_02_service_alley_trikes.jpg`
### 11. `Pad_GreenTycoonBase` (GameplayPad)
- **Exact Dimensions:** `4.8 × 0.45 × 4.8` studs (`1.344 × 0.126 × 1.344` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Flat floor-mounted buy pad; rests flush at Y=0.0/14.5/28.5
- **4-LOD Targets:** `VL`: 140-260 tris (1 mesh, <=256px atlas — A10s target) · `L`: 550-1050 tris (1-2 meshes, 512px atlas) · `M`: 2200-4200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark bronze charcoal #1E1514, antique gold rivets, emissive vibrant green #4EE44E, warm cream chevron
- **Visual Brief:** Tactile glowing Roblox tycoon upgrade pad styled to fit Sichuan night-market luxury: beveled charcoal-bronze frame with tiny corner rivets, inlaid vibrant emerald-green #4EE44E glowing center panel, and raised cream upward chevron arrow.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_02/
├── <AssetId>_VL.glb      # 11 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 11 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 11 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 11 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_02_manifest.json
```

### `batch_02_manifest.json` Schema
```json
{
  "batch_id": "batch_02",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Logi_ServiceRoadTile_24",
      "lod": "H",
      "file": "Logi_ServiceRoadTile_24_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [18.0, 0.6, 24.0],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_02/` confirming ALL of the following:
1. Exactly **`44` `.glb` files** + `batch_02_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `44` files and triangle counts per LOD.
