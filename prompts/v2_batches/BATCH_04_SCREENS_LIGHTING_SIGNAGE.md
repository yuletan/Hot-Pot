# BATCH 04 / 08 — Interior Screens, Lighting, Signage, Carpets & Giant Roof Koi (14 Models)

> **Copy everything below the divider and paste it directly to Batch AI #4.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 04 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 14 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_04_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_03_xiangxi_night_skybridge.jpg`
- `greybox_v2/references/ref_04_courtyard_atrium_mezzanine.jpg`
- `greybox_v2/references/ref_05_lattice_booth_interior.jpg`
- `greybox_v2/references/ref_07_shudaxia_booths_sidecarts.jpg`
- `greybox_v2/references/ref_08_grand_beamed_hall.jpg`
- `greybox_v2/references/ref_09_koi_courtyard_veranda.jpg`

### Batch Art Direction
Carved hollow sliding doors & folding screens, woven hexagonal palace chandeliers, calligraphy lanterns, red Chinese-knot lantern pairs, red paper-cut door valances, backlit horizontal/vertical plaques, guardian stone Fu Lions, and the giant glowing roof Koi sculpture.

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_04_manifest.json` ONLY.**

### Special Batch 04 Modeling Notes
- **Hollow Lattice Work:** On `_M` and `_H`, actually model hollow geometric latticework on `Screen_LatticeSlidingDoor` and `Screen_CarvedPrivacyFold` (alpha-card cutout allowed on `_VL`/`_L` to protect Galaxy A10s FPS).
- **Hero Sculpt:** `Decor_GiantRoofKoiSculpture` is a signature leaping silhouette from `ref_09` — curved glowing orange-red scales, flowing fins, and warm inner emissive lantern glow on `_H`.
- **Exact Hanging / Wall Pivots:** Chandeliers and banners use `ceiling_top_center` (`max Y = 0.0`); wall murals, plaques, and neon/timber signs use `wall_back_center` (`max Z = 0.0`, front faces `-Z`).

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

## 4. Complete Asset Table — Batch 04 (14 Models × 4 LODs = 56 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Elev_CarvedSlidingDoors`** | Elevator | `5.2×8.0×0.9` | `1.456×2.24×0.252` | `base_center` | 0/3 | VL:`200-360` L:`850-1600` M:`3200-5800` H:`UNLIM`* | 04, 06 |
| 2 | **`Screen_LatticeSlidingDoor`** | Screen | `8.0×8.8×0.8` | `2.24×2.464×0.224` | `base_center` | 0/1 | VL:`220-400` L:`950-1850` M:`3600-7200` H:`UNLIM`* | 05, 07 |
| 3 | **`Screen_CarvedPrivacyFold`** | Screen | `8.4×7.0×1.2` | `2.352×1.96×0.336` | `base_center` | 0/2 | VL:`240-440` L:`1050-2000` M:`4000-7600` H:`UNLIM`* | 05, 07 |
| 4 | **`Carpet_HallRunner`** | Carpet | `6.0×0.12×14.0` | `1.68×0.034×3.92` | `base_center` | 0/1 | VL:`24-60` L:`180-400` M:`850-2000` H:`UNLIM`* | 04 |
| 5 | **`Carpet_VIPRoundRug`** | Carpet | `11.0×0.12×11.0` | `3.08×0.034×3.08` | `base_center` | 0/1 | VL:`40-90` L:`280-600` M:`1200-2800` H:`UNLIM`* | 04 |
| 6 | **`Carpet_BanquetDragonRug`** | Carpet | `16.0×0.15×16.0` | `4.48×0.042×4.48` | `base_center` | 0/2 | VL:`50-120` L:`320-700` M:`1400-3400` H:`UNLIM`* | 08 |
| 7 | **`Light_PalaceHexChandelier`** | Lighting | `6.2×4.8×6.2` | `1.736×1.344×1.736` | `ceiling_top_center` | 0/5 | VL:`240-440` L:`1050-2000` M:`3800-7400` H:`UNLIM`* | 08, 07 |
| 8 | **`Light_WovenCalligraphyLamp`** | Lighting | `2.2×3.6×2.2` | `0.616×1.008×0.616` | `ceiling_top_center` | 0/4 | VL:`120-240` L:`550-1050` M:`2200-4400` H:`UNLIM`* | 05 |
| 9 | **`Light_LanternKnotPair`** | Lighting | `2.0×4.0×2.0` | `0.56×1.12×0.56` | `ceiling_top_center` | 0/6 | VL:`140-260` L:`650-1250` M:`2600-5000` H:`UNLIM`* | 04 |
| 10 | **`Sign_ImperialHorizPlaque`** | Signage | `13.5×4.2×1.4` | `3.78×1.176×0.392` | `wall_back_center` | 0/1 | VL:`180-320` L:`750-1450` M:`2800-5200` H:`UNLIM`* | 01, 03 |
| 11 | **`Sign_VerticalCalligraphyBox`** | Signage | `2.2×7.5×1.2` | `0.616×2.1×0.336` | `wall_back_center` | 0/1 | VL:`100-200` L:`450-850` M:`1700-3400` H:`UNLIM`* | 03 |
| 12 | **`Decor_StoneFuLion`** | Decor | `3.2×5.2×4.2` | `0.896×1.456×1.176` | `base_center` | 0/4 | VL:`260-480` L:`1050-2000` M:`4200-8200` H:`UNLIM`* | 01 |
| 13 | **`Decor_PaperCutValance`** | Decor | `7.8×2.4×0.3` | `2.184×0.672×0.084` | `ceiling_top_center` | 0/1 | VL:`80-160` L:`420-850` M:`1600-3400` H:`UNLIM`* | 05 |
| 14 | **`Decor_GiantRoofKoiSculpture`** | Landmark | `14.0×7.5×5.0` | `3.92×2.1×1.4` | `base_center` | 0/1 | VL:`350-620` L:`1300-2500` M:`4800-9000` H:`UNLIM`* | 09, 03 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Elev_CarvedSlidingDoors` (Elevator)
- **Exact Dimensions:** `5.2 × 8.0 × 0.9` studs (`1.456 × 2.24 × 0.252` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Snaps onto Elev_TimberGoldShaft front opening (-Z face) on Floors 1, 2 & 3
- **4-LOD Targets:** `VL`: 200-360 tris (1 mesh, <=256px atlas — A10s target) · `L`: 850-1600 tris (1-2 meshes, 512px atlas) · `M`: 3200-5800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Lacquer crimson #8B1E14, burnished gold medallion, dark bronze frame track
- **Visual Brief:** Pair of intricately carved double sliding elevator doors in deep lacquer red and antique gold, central circular longevity/dragon medallion split cleanly down the center seam, flanked by tiny golden floor lights.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`, `ref_06_dragon_grand_staircase.jpg`
### 2. `Screen_LatticeSlidingDoor` (Screen)
- **Exact Dimensions:** `8.0 × 8.8 × 0.8` studs (`2.24 × 2.464 × 0.224` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Rest on floor at Y=0.0; front ornate carving faces -Z; hollow cutouts in M/H
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3600-7200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Aged walnut/rosewood timber, dark gold carved relief medallions, crisp hollow lattice openings
- **Visual Brief:** Authentic Chinese carved hollow lattice room partition / sliding door frame (directly from ref_05 & ref_07!): aged warm walnut wood frame featuring geometric hexagonal & ice-crack lattice cutouts, lower solid recessed carved panel, and gilded corner medallions.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 3. `Screen_CarvedPrivacyFold` (Screen)
- **Exact Dimensions:** `8.4 × 7.0 × 1.2` studs (`2.352 × 1.96 × 0.336` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Free-standing zigzag 4-panel folding screen resting flat on floor Y=0.0
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark rosewood, warm translucent parchment silk panes, antique brass hinges
- **Visual Brief:** Luxury 4-panel folding privacy screen for booths & VIP suites: hinged dark rosewood frames, backlit rice-paper lattice upper sections, brass hinge barrels, and carved imperial cloud/medallion lower wainscot panels.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 4. `Carpet_HallRunner` (Carpet)
- **Exact Dimensions:** `6.0 × 0.12 × 14.0` studs (`1.68 × 0.034 × 3.92` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Flat floor rug (0.12 stud bevel prevents Z-fighting on floor slabs)
- **4-LOD Targets:** `VL`: 24-60 tris (1 mesh, <=256px atlas — A10s target) · `L`: 180-400 tris (1-2 meshes, 512px atlas) · `M`: 850-2000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Matte woven wool/silk texture (roughness 0.85), crimson #8B1E14, gold #D9A73E
- **Visual Brief:** Woven imperial crimson silk hallway runner carpet with ornate antique-gold Greek-key border, central peony/compass medallion, and short fringed ends.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 5. `Carpet_VIPRoundRug` (Carpet)
- **Exact Dimensions:** `11.0 × 0.12 × 11.0` studs (`3.08 × 0.034 × 3.08` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Circular 11.0-stud diameter flat rug centered under Table_VIPRound
- **4-LOD Targets:** `VL`: 40-90 tris (1 mesh, <=256px atlas — A10s target) · `L`: 280-600 tris (1-2 meshes, 512px atlas) · `M`: 1200-2800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep velvet-crimson woven fabric, soft gold thread embroidery normals
- **Visual Brief:** Plush circular burgundy-and-gold woven rug featuring concentric lotus rings, auspicious cloud scrolls, and subtle velvety nap shading.
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 6. `Carpet_BanquetDragonRug` (Carpet)
- **Exact Dimensions:** `16.0 × 0.15 × 16.0` studs (`4.48 × 0.042 × 4.48` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Grand 16.0-stud octagonal/circular rug under Table_LazySusanBanquet & Presidential Suite
- **4-LOD Targets:** `VL`: 50-120 tris (1 mesh, <=256px atlas — A10s target) · `L`: 320-700 tris (1-2 meshes, 512px atlas) · `M`: 1400-3400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dense woven tapestry PBR, rich crimson lacquer base, gleaming muted gold dragon motif
- **Visual Brief:** Monumental royal banquet carpet depicting twin circling golden dragons chasing a flaming pearl around a rich crimson woven field with ornate imperial corner borders.
- **Ref Photos:** `ref_08_grand_beamed_hall.jpg`
### 7. `Light_PalaceHexChandelier` (Lighting)
- **Exact Dimensions:** `6.2 × 4.8 × 6.2` studs (`1.736 × 1.344 × 1.736` m) | **Pivot:** `ceiling_top_center` | **Circular:** `False`
- **Snap Contract:** Top chain anchor touches Y=0.0 (hangs down to -4.8 from Struct_CofferedCeilingBay_12 or slab underside)
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 3800-7400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark carved teakwood, warm ivory emissive parchment, crimson silk tassels, antique brass hanger chain
- **Visual Brief:** Iconic giant hexagonal palace wood-and-parchment lantern chandelier (directly from ref_08!!): tiered dark carved timber lattice frame, glowing warm frosted parchment panels, delicate crimson silk tassels hanging from all 6 upturned corners, and carved top rosette.
- **Ref Photos:** `ref_08_grand_beamed_hall.jpg`, `ref_07_shudaxia_booths_sidecarts.jpg`
### 8. `Light_WovenCalligraphyLamp` (Lighting)
- **Exact Dimensions:** `2.2 × 3.6 × 2.2` studs (`0.616 × 1.008 × 0.616` m) | **Pivot:** `ceiling_top_center` | **Circular:** `False`
- **Snap Contract:** Top cord anchor at Y=0.0 (hangs down to -3.6); ideal above booth tables
- **4-LOD Targets:** `VL`: 120-240 tris (1 mesh, <=256px atlas — A10s target) · `L`: 550-1050 tris (1-2 meshes, 512px atlas) · `M`: 2200-4400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Warm yellow-amber glowing rice paper, bamboo rib cage, brushed red calligraphy motif
- **Visual Brief:** Warm glowing cylindrical woven-bamboo/paper pendant lantern with bold painted crimson calligraphy characters & slatted dark timber ribs (directly from ref_05!).
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`
### 9. `Light_LanternKnotPair` (Lighting)
- **Exact Dimensions:** `2.0 × 4.0 × 2.0` studs (`0.56 × 1.12 × 0.56` m) | **Pivot:** `ceiling_top_center` | **Circular:** `False`
- **Snap Contract:** Top hanging ring at Y=0.0; hangs under Floor 2 balcony edge beams
- **4-LOD Targets:** `VL`: 140-260 tris (1 mesh, <=256px atlas — A10s target) · `L`: 650-1250 tris (1-2 meshes, 512px atlas) · `M`: 2600-5000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Glowing red-orange ribbed silk lantern, vibrant crimson braided cord knot, golden cap rims
- **Visual Brief:** Classic Chinese courtyard hanging lantern paired beside a crimson braided Chinese endless-knot charm with long silk tassel (directly from ref_04!).
- **Ref Photos:** `ref_04_courtyard_atrium_mezzanine.jpg`
### 10. `Sign_ImperialHorizPlaque` (Signage)
- **Exact Dimensions:** `13.5 × 4.2 × 1.4` studs (`3.78 × 1.176 × 0.392` m) | **Pivot:** `wall_back_center` | **Circular:** `False`
- **Snap Contract:** Back mount plate sits flush at Z=0.0; ornate gilded sign FRONT faces -Z (toward street!)
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1450 tris (1-2 meshes, 512px atlas) · `M`: 2800-5200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Lacquer crimson, dark walnut frame, brushed antique gold, warm amber backlit glow
- **Visual Brief:** Grand horizontal Imperial Hot Pot storefront signboard with carved rolling-cloud dark timber frame, burnished gold edge trim, deep crimson lacquered field, and glowing backlit golden emblem/calligraphy centerpiece.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_03_xiangxi_night_skybridge.jpg`
### 11. `Sign_VerticalCalligraphyBox` (Signage)
- **Exact Dimensions:** `2.2 × 7.5 × 1.2` studs (`0.616 × 2.1 × 0.336` m) | **Pivot:** `wall_back_center` | **Circular:** `False`
- **Snap Contract:** Back mounting bracket at Z=0.0; backlit face points -Z
- **4-LOD Targets:** `VL`: 100-200 tris (1 mesh, <=256px atlas — A10s target) · `L`: 450-850 tris (1-2 meshes, 512px atlas) · `M`: 1700-3400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark wood bracket, warm cream emissive acrylic/paper, crisp vermilion lettering
- **Visual Brief:** Retro-Xiangxi vertical glowing lightbox shop sign (directly inspired by ref_03!) with carved dark wood frame, warm cream glowing face, and crisp red traditional calligraphy stripe.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 12. `Decor_StoneFuLion` (Decor)
- **Exact Dimensions:** `3.2 × 5.2 × 4.2` studs (`0.896 × 1.456 × 1.176` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Pedestal base centered at Y=0.0; lion face looks forward toward -Z
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 4200-8200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Weathered carved sandstone/granite, muted mossy crevices, subtle bronze collar & brocade sphere
- **Visual Brief:** Guardian imperial stone Fu Lion (Shishi) seated majestically on a chiseled rectangular granite pedestal with carved relief border, curled mane, bronze bell collar, and paw resting atop a carved brocade ball.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`
### 13. `Decor_PaperCutValance` (Decor)
- **Exact Dimensions:** `7.8 × 2.4 × 0.3` studs (`2.184 × 0.672 × 0.084` m) | **Pivot:** `ceiling_top_center` | **Circular:** `False`
- **Snap Contract:** Top hanging line at Y=0.0 spanning doorway lintels; front faces -Z
- **4-LOD Targets:** `VL`: 80-160 tris (1 mesh, <=256px atlas — A10s target) · `L`: 420-850 tris (1-2 meshes, 512px atlas) · `M`: 1600-3400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Translucent matte crimson paper, crisp cutout/alpha patterns (VL/L uses clean texture alpha)
- **Visual Brief:** Festive row of 7 red Chinese paper-cut pennant flags (Jianzhi banners directly from ref_05!) strung across booth doorways with delicate scalloped bottoms and lattice cutout patterns.
- **Ref Photos:** `ref_05_lattice_booth_interior.jpg`
### 14. `Decor_GiantRoofKoiSculpture` (Landmark)
- **Exact Dimensions:** `14.0 × 7.5 × 5.0` studs (`3.92 × 2.1 × 1.4` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Mounts prominently on Floor 3 courtyard gallery / eave crest; graceful arc faces -Z
- **4-LOD Targets:** `VL`: 350-620 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1300-2500 tris (1-2 meshes, 512px atlas) · `M`: 4800-9000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Translucent vermilion-orange silk/resin emissive gradient, pale pearl belly, subtle ribbed scale normals
- **Visual Brief:** SHOWSTOPPING GIANT ILLUMINATED RED-ORANGE KOI SCULPTURE (directly inspired by ref_09!!): massive arched festive silk-and-wire carp leaping gracefully along the rooftop railing, translucent fiery orange-red body with sweeping ribbed translucent fins and gentle internal glow.
- **Ref Photos:** `ref_09_koi_courtyard_veranda.jpg`, `ref_03_xiangxi_night_skybridge.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_04/
├── <AssetId>_VL.glb      # 14 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 14 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 14 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 14 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_04_manifest.json
```

### `batch_04_manifest.json` Schema
```json
{
  "batch_id": "batch_04",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Elev_CarvedSlidingDoors",
      "lod": "H",
      "file": "Elev_CarvedSlidingDoors_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [5.2, 8.0, 0.9],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_04/` confirming ALL of the following:
1. Exactly **`56` `.glb` files** + `batch_04_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `56` files and triangle counts per LOD.
