# BATCH 05 / 08 — Rooftop Koi Courtyard, 5 Modular Tables & 5 Separate Seats (14 Models)

> **Copy everything below the divider and paste it directly to Batch AI #5.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 05 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 14 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_05_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_04_courtyard_atrium_mezzanine.jpg`
- `greybox_v2/references/ref_05_lattice_booth_interior.jpg`
- `greybox_v2/references/ref_07_shudaxia_booths_sidecarts.jpg`
- `greybox_v2/references/ref_08_grand_beamed_hall.jpg`
- `greybox_v2/references/ref_09_koi_courtyard_veranda.jpg`

### Batch Art Direction
Natural mossy rock-rimmed rooftop Koi pond with lily pads & darting koi, arched timber-and-lacquer bridge, double-eave Qingwa pagoda pavilion, banana/maple courtyard trees, plus heavy carved Sichuan rosewood tables and separate benches/chairs/velvet booths/dragon banquet chairs.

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_05_manifest.json` ONLY.**

### Special Batch 05 Modeling Notes
- **Tables & Seats MUST Be Separate GLBs:** Every table and every chair/stool/bench is its own standalone `.glb` so Roblox scripts can swap, seat avatars, and upgrade independently. Never bake chairs onto tables!
- **Exact Table Top Y:** Leave center tabletop flat and clear (flush burner ring recessed or ≤ `0.05` studs raised) so Batch 07 hot pot vessels sit cleanly on top with zero floating or clipping.
- **Hero Rooftop Courtyard:** `Roof_NaturalKoiPond` (`ref_09`) must read as organic mossy river boulders, dark recessed water plane with swimming koi relief on `_H`, and lotus pads; `Roof_DoubleEavePagoda` must remain open underneath to frame the Royal Dragon Banquet.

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

## 4. Complete Asset Table — Batch 05 (14 Models × 4 LODs = 56 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Roof_NaturalKoiPond`** | Rooftop | `15.0×2.2×11.0` | `4.2×0.616×3.08` | `base_center` | 0/1 | VL:`320-580` L:`1250-2400` M:`4600-8800` H:`UNLIM`* | 09 |
| 2 | **`Roof_ArchedKoiBridge`** | Rooftop | `12.5×3.8×4.4` | `3.5×1.064×1.232` | `base_center` | 0/1 | VL:`260-480` L:`1050-1950` M:`3800-7200` H:`UNLIM`* | 09 |
| 3 | **`Roof_DoubleEavePagoda`** | MonumentLandmark | `15.5×14.0×15.5` | `4.34×3.92×4.34` | `base_center` | 0/1 | VL:`650-1100` L:`2200-3800` M:`7500-13500` H:`UNLIM`* | 09, 01 |
| 4 | **`Roof_CourtyardTreeCluster`** | Rooftop | `8.0×11.5×8.0` | `2.24×3.22×2.24` | `base_center` | 0/1 | VL:`280-520` L:`1100-2100` M:`4000-7600` H:`UNLIM`* | 09 |
| 5 | **`Table_CarvedTimber4Seat`** | Table | `5.4×3.0×5.4` | `1.512×0.84×1.512` | `base_center` | 0/4 | VL:`180-320` L:`750-1400` M:`2800-5200` H:`UNLIM`* | 07, 08 |
| 6 | **`Table_BoothTimberRect`** | Table | `4.2×3.0×6.0` | `1.176×0.84×1.68` | `base_center` | 0/2 | VL:`180-320` L:`700-1350` M:`2600-5000` H:`UNLIM`* | 05, 07 |
| 7 | **`Table_VIPRoundLacquer`** | Table | `7.2×3.1×7.2` | `2.016×0.868×2.016` | `base_center` | 0/1 | VL:`220-400` L:`900-1700` M:`3200-6000` H:`UNLIM`* | 04 |
| 8 | **`Table_LazySusanBanquet`** | Table | `11.5×3.4×11.5` | `3.22×0.952×3.22` | `base_center` | 0/2 | VL:`280-500` L:`1100-2100` M:`4000-7600` H:`UNLIM`* | 04, 08 |
| 9 | **`Table_VerandaGardenStone`** | Table | `6.6×3.0×6.6` | `1.848×0.84×1.848` | `base_center` | 0/2 | VL:`200-360` L:`850-1600` M:`3200-5800` H:`UNLIM`* | 09 |
| 10 | **`Seat_CarvedWoodBench`** | Seat | `4.6×2.0×1.8` | `1.288×0.56×0.504` | `base_center` | 0/4 | VL:`140-260` L:`550-1050` M:`2000-3800` H:`UNLIM`* | 08 |
| 11 | **`Seat_SichuanTimberChair`** | Seat | `2.2×4.0×2.3` | `0.616×1.12×0.644` | `base_center` | 0/12 | VL:`150-280` L:`650-1250` M:`2400-4600` H:`UNLIM`* | 04, 05 |
| 12 | **`Seat_VelvetBoothBench`** | Seat | `6.2×4.6×2.8` | `1.736×1.288×0.784` | `base_center` | 0/4 | VL:`140-260` L:`600-1150` M:`2300-4400` H:`UNLIM`* | 07 |
| 13 | **`Seat_VIPVelvetArmchair`** | Seat | `2.6×4.6×2.6` | `0.728×1.288×0.728` | `base_center` | 0/6 | VL:`200-360` L:`850-1650` M:`3200-6000` H:`UNLIM`* | 04, 09 |
| 14 | **`Seat_BanquetDragonChair`** | Seat | `2.8×5.0×2.8` | `0.784×1.4×0.784` | `base_center` | 0/16 | VL:`240-440` L:`1050-2000` M:`3800-7400` H:`UNLIM`* | 06, 08 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Roof_NaturalKoiPond` (Rooftop)
- **Exact Dimensions:** `15.0 × 2.2 × 11.0` studs (`4.2 × 0.616 × 3.08` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Rests flat on Floor 3 slab at Y=28.5; rim top at +2.2; water surface at +1.4
- **4-LOD Targets:** `VL`: 320-580 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1250-2400 tris (1-2 meshes, 512px atlas) · `M`: 4600-8800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Mossy natural limestone, dark river pebbles, reflective green-teal water, vibrant orange/white Koi
- **Visual Brief:** Naturalistic Chinese courtyard Koi pond basin (directly inspired by ref_09!!): irregular mossy limestone boulders framing the rim, lush green water-plant tufts, dark pebble floor visible under reflective emerald water, floating lily pads, lotus flowers, and swimming orange/white/gold Koi fish.
- **Ref Photos:** `ref_09_koi_courtyard_veranda.jpg`
### 2. `Roof_ArchedKoiBridge` (Rooftop)
- **Exact Dimensions:** `12.5 × 3.8 × 4.4` studs (`3.5 × 1.064 × 1.232` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Spans over Roof_NaturalKoiPond lengthwise along X; approach steps sit at Y=0.0
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-1950 tris (1-2 meshes, 512px atlas) · `M`: 3800-7200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged crimson lacquer rail, dark non-slip plank treads, gold finial caps, carved stone feet
- **Visual Brief:** Gracefully arched red-lacquer and dark-timber moon bridge spanning the rooftop Koi pond, featuring curved planked deck with non-slip ribs, turned spindle railings, golden ball post caps, and stone abutment plinths.
- **Ref Photos:** `ref_09_koi_courtyard_veranda.jpg`
### 3. `Roof_DoubleEavePagoda` (MonumentLandmark)
- **Exact Dimensions:** `15.5 × 14.0 × 15.5` studs (`4.34 × 3.92 × 4.34` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Covers Presidential Banquet table; 4 corner columns frame clear interior diameter >= 12.2 W x 8.5 H
- **4-LOD Targets:** `VL`: 650-1100 tris (1 mesh, <=256px atlas — A10s target) · `L`: 2200-3800 tris (1-2 meshes, 512px atlas) · `M`: 7500-13500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark rosewood columns, Qingwa clay & jade-green glazed roof ridges, antique gold finial, glowing corner lanterns
- **Visual Brief:** Majestic double-eave open courtyard pagoda pavilion sheltering the Presidential Suite: stone octagon/square plinth edges, 4 carved dark rosewood columns, sweeping double-tiered upturned dark Qingwa clay tiled roofs with emerald-glazed ridge accents, golden lotus finial spire, and hanging corner lanterns.
- **Ref Photos:** `ref_09_koi_courtyard_veranda.jpg`, `ref_01_ancient_street_day.jpg`
### 4. `Roof_CourtyardTreeCluster` (Rooftop)
- **Exact Dimensions:** `8.0 × 11.5 × 8.0` studs (`2.24 × 3.22 × 2.24` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Planter rock base flat at Y=0.0; canopy rises above head height (>= 6.5 clear)
- **4-LOD Targets:** `VL`: 280-520 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Natural bark, broad glossy banana leaves, airy leafy canopy cards (L/M) or sculpted leaves (H), mossy rocks
- **Visual Brief:** Scenic courtyard planter cluster directly inspired by ref_09: low wooden-rimmed planter filled with mossy boulders, broad tropical green banana-leaf palms, delicate twisting ornamental tree trunk, and lush layered foliage canopy.
- **Ref Photos:** `ref_09_koi_courtyard_veranda.jpg`
### 5. `Table_CarvedTimber4Seat` (Table)
- **Exact Dimensions:** `5.4 × 3.0 × 5.4` studs (`1.512 × 0.84 × 1.512` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=3.0 (hosts Pot_01..02); XZ centered; open underside for bench/chair tuck
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1400 tris (1-2 meshes, 512px atlas) · `M`: 2800-5200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Rich dark rosewood / cherry lacquer, brushed dark steel burner ring, warm satin varnish
- **Visual Brief:** Heavy authentic carved Sichuan square rosewood hot pot dining table (directly from ref_07 & ref_08!): recessed inlaid induction burner ring, intricate scroll-carved skirt apron, thick molded legs with cross stretchers, and rich lacquered wood grain.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`, `ref_08_grand_beamed_hall.jpg`
### 6. `Table_BoothTimberRect` (Table)
- **Exact Dimensions:** `4.2 × 3.0 × 6.0` studs (`1.176 × 0.84 × 1.68` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tabletop flush at Y=3.0; long axis along Z so benches sit flush on Z=±4.4 or X=±3.5
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 700-1350 tris (1-2 meshes, 512px atlas) · `M`: 2600-5000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm dark walnut, recessed black glass burner, brass corner mounts
- **Visual Brief:** Rectangular carved walnut hot pot booth table with beveled protective brass corner trims, central induction burner inset, carved lattice side apron, and sturdy double-pedestal base.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 7. `Table_VIPRoundLacquer` (Table)
- **Exact Dimensions:** `7.2 × 3.1 × 7.2` studs (`2.016 × 0.868 × 2.016` m) | **Pivot:** `base_center` | **Circular:** `True`
- **Snap Contract:** Circular diameter 7.2, tabletop flush at Y=3.1 (hosts Pot_03_QuadGrid + dish)
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 900-1700 tris (1-2 meshes, 512px atlas) · `M`: 3200-6000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Rich crimson woven cloth, subtle satin sheen glass top, carved mahogany base, gold piping
- **Visual Brief:** Refined round red-cloth-draped banquet table (inspired by ref_04!) resting over dark carved pedestal legs, pleated deep crimson tablecloth, inlaid glass protective top plate, subtle gold cord piping, and central burner ring.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 8. `Table_LazySusanBanquet` (Table)
- **Exact Dimensions:** `11.5 × 3.4 × 11.5` studs (`3.22 × 0.952 × 3.22` m) | **Pivot:** `base_center` | **Circular:** `True`
- **Snap Contract:** Circular diameter 11.5, tabletop flush at Y=3.4; raised central Lazy Susan ring top at Y=3.55
- **4-LOD Targets:** `VL`: 280-500 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Cream veined marble, jade-tinted tempered glass turntable, crimson silk drape, brushed brass rim
- **Visual Brief:** Grand 10-seat imperial banquet round table: draped deep crimson & gold-brocade cloth, beveled white marble outer rim, gleaming rotating jade-green/gold inner Lazy Susan turntable ring, brass rim trim, and carved dragon pedestal.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_08_grand_beamed_hall.jpg`
### 9. `Table_VerandaGardenStone` (Table)
- **Exact Dimensions:** `6.6 × 3.0 × 6.6` studs (`1.848 × 0.84 × 1.848` m) | **Pivot:** `base_center` | **Circular:** `True`
- **Snap Contract:** Octagonal stone garden table, top flush at Y=3.0 (hosts Pot_04_NineGridButterBear)
- **4-LOD Targets:** `VL`: 200-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1600 tris (1-2 meshes, 512px atlas) · `M`: 3200-5800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Pale weathered granite, moss accents, inlaid dark celadon jade ring, brushed brass
- **Visual Brief:** Courtyard lakeside veranda stone dining table inspired by ref_09: chiseled pale mossy granite octagonal slab with inlaid dark jade lotus center border, carved stone drum pedestal base, and brass induction plate.
- **Ref Photos:** `ref_09_koi_courtyard_veranda.jpg`
### 10. `Seat_CarvedWoodBench` (Seat)
- **Exact Dimensions:** `4.6 × 2.0 × 1.8` studs (`1.288 × 0.56 × 0.504` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seat surface top at Y=1.8..2.0; long axis along X (tucks neatly beside Table_CarvedTimber4Seat)
- **4-LOD Targets:** `VL`: 140-260 tris (1 mesh, <=256px atlas — A10s target) · `L`: 550-1050 tris (1-2 meshes, 512px atlas) · `M`: 2000-3800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm cherry-red lacquered elm wood, satin clearcoat, worn foot-rail edges
- **Visual Brief:** Authentic Sichuan long wooden hot pot dining bench (directly from ref_08!!): thick beveled crimson-stained plank seat, angled splayed mortise-and-tenon legs, lower stretcher rails, and subtle edge carving.
- **Ref Photos:** `ref_08_grand_beamed_hall.jpg`
### 11. `Seat_SichuanTimberChair` (Seat)
- **Exact Dimensions:** `2.2 × 4.0 × 2.3` studs (`0.616 × 1.12 × 0.644` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seat front faces -Z; seat height Y=1.9, backrest rises to Y=4.0
- **4-LOD Targets:** `VL`: 150-280 tris (1 mesh, <=256px atlas — A10s target) · `L`: 650-1250 tris (1-2 meshes, 512px atlas) · `M`: 2400-4600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark walnut timber, muted crimson cushion fabric, antique brass feet
- **Visual Brief:** Traditional straight-backed carved wooden Sichuan dining chair (from ref_04 & ref_05!): curved yoke crest rail, pierced central medallion back splat, warm wood frame, subtle crimson silk seat cushion, and brass foot ferrules.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_05_lattice_booth_interior.jpg`
### 12. `Seat_VelvetBoothBench` (Seat)
- **Exact Dimensions:** `6.2 × 4.6 × 2.8` studs (`1.736 × 1.288 × 0.784` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seat front faces -Z; back panel sits flush at +Z (matches Table_BoothTimberRect)
- **4-LOD Targets:** `VL`: 140-260 tris (1 mesh, <=256px atlas — A10s target) · `L`: 600-1150 tris (1-2 meshes, 512px atlas) · `M`: 2300-4400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep tufted crimson velvet, brass studs, dark rosewood outer shell
- **Visual Brief:** Plush tufted red velvet booth sofa framed in carved dark rosewood: high vertical diamond-tufted backrest, brass nailhead stud trim, gold crest cap molding, dark wood plinth toe-kick, and thick padded seat cushion.
- **Ref Photos:** `ref_07_shudaxia_booths_sidecarts.jpg`
### 13. `Seat_VIPVelvetArmchair` (Seat)
- **Exact Dimensions:** `2.6 × 4.6 × 2.6` studs (`0.728 × 1.288 × 0.728` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seat front faces -Z; arched backrest reaches Y=4.6
- **4-LOD Targets:** `VL`: 200-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1650 tris (1-2 meshes, 512px atlas) · `M`: 3200-6000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Ruby velvet, carved rosewood, antique gold leaf trim, brass feet
- **Visual Brief:** High-back imperial VIP dining armchair: sweeping carved gilded wood frame wrapping deep ruby velvet upholstery, button-tufted back, padded scroll armrests, and cabriole dark wood legs with brass sabots.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_09_koi_courtyard_veranda.jpg`
### 14. `Seat_BanquetDragonChair` (Seat)
- **Exact Dimensions:** `2.8 × 5.0 × 2.8` studs (`0.784 × 1.4 × 0.784` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Seat front faces -Z; ornate dragon crest reaches Y=5.0
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 3800-7400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark rosewood lacquer, sculpted antique gold dragon crest, rich crimson damask cushion
- **Visual Brief:** Flagship royal banquet throne dining chair: towering carved horseshoe backrest crowned with twin gilded dragon-head finials, embossed central golden coin medallion, plush crimson silk seat, and lion-claw carved legs.
- **Ref Photos:** `ref_06_dragon_grand_staircase.jpg`, `ref_08_grand_beamed_hall.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_05/
├── <AssetId>_VL.glb      # 14 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 14 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 14 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 14 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_05_manifest.json
```

### `batch_05_manifest.json` Schema
```json
{
  "batch_id": "batch_05",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Roof_NaturalKoiPond",
      "lod": "H",
      "file": "Roof_NaturalKoiPond_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [15.0, 2.2, 11.0],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_05/` confirming ALL of the following:
1. Exactly **`56` `.glb` files** + `batch_05_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `56` files and triangle counts per LOD.
