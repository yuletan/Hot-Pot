# BATCH 08 / 08 — All 13 Supplier Vehicles (Cart & Red Trike -> Cosmic Spaceship) (13 Models)

> **Copy everything below the divider and paste it directly to Batch AI #8.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 08 of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the 13 modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** https://github.com/yuletan/Hot-Pot
- **Batch JSON Spec (machine-readable):** `greybox_v2/batches/batch_08_spec.json`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
- `greybox_v2/references/ref_02_service_alley_trikes.jpg`

### Batch Art Direction
Grounded rural Sichuan delivery charm escalating smoothly into maritime freight, aviation & cosmic sci-fi (weathered timber handcart, iconic red Sichuan cargo tricycle from ref_02, vintage van, box/reefer/container/18-wheeler trucks, river sampan, cargo trawler, container ship, prop plane, heavy air-freighter, cosmic spaceship).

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
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_08_manifest.json` ONLY.**

### Special Batch 08 Modeling Notes
- **All 13 Tiers Escalating Silhouette:** Progress smoothly from old-town handcart & red cargo trike (`ref_02`) → street van/box trucks → harbor trawler/container ship → prop/cargo planes → cosmic spaceship.
- **Forward Direction:** Every vehicle nose/front MUST point strictly toward **`-Z`** in glTF (`+Y` up, `+X` right). Land vehicles rest wheels flush at `Y = 0.0`; boats/ships place waterline cleanly at `Y = 0.0` (shallow hull keel optional below if documented in manifest); aircraft/spaceship rest landing-gear/thruster bottom at `Y = 0.0`.
- **Visual Fleet Budget:** Up to 8–10 vehicles per plot can animate simultaneously — keep `_VL` strictly 1 merged mesh (≤ `256px` atlas, no normal maps) so Galaxy A10s never drops frames.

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

## 4. Complete Asset Table — Batch 08 (13 Models × 4 LODs = 52 `.glb` Files)
| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |
|---|---|---|---|---|---|---|---|---|
| 1 | **`Veh_01_WalkerCart`** | Vehicle | `2.8×3.4×4.4` | `0.784×0.952×1.232` | `base_center` | 1/0 | VL:`180-320` L:`750-1400` M:`2600-5000` H:`UNLIM`* | 02 |
| 2 | **`Veh_02_RedCargoTrike`** | Vehicle | `3.4×4.2×6.2` | `0.952×1.176×1.736` | `base_center` | 1/0 | VL:`240-440` L:`950-1850` M:`3400-6400` H:`UNLIM`* | 02 |
| 3 | **`Veh_03_VintageVan`** | Vehicle | `5.0×4.8×9.5` | `1.4×1.344×2.66` | `base_center` | 1/0 | VL:`240-440` L:`950-1850` M:`3400-6500` H:`UNLIM`* | 02 |
| 4 | **`Veh_04_SmallTruck`** | Vehicle | `5.6×5.8×11.2` | `1.568×1.624×3.136` | `base_center` | 2/0 | VL:`260-480` L:`1050-2000` M:`3800-7000` H:`UNLIM`* | 02 |
| 5 | **`Veh_05_RefrigeratedTruck`** | Vehicle | `6.2×6.8×13.5` | `1.736×1.904×3.78` | `base_center` | 1/0 | VL:`280-520` L:`1100-2100` M:`4000-7600` H:`UNLIM`* | 02 |
| 6 | **`Veh_06_ContainerTruck`** | Vehicle | `6.8×7.8×16.5` | `1.904×2.184×4.62` | `base_center` | 2/0 | VL:`300-560` L:`1200-2200` M:`4200-7800` H:`UNLIM`* | 02 |
| 7 | **`Veh_07_18WheelerRig`** | Vehicle | `7.4×8.6×22.0` | `2.072×2.408×6.16` | `base_center` | 1/0 | VL:`340-600` L:`1300-2500` M:`4800-8800` H:`UNLIM`* | 02 |
| 8 | **`Veh_08_RiverSampanBoat`** | Vehicle | `5.8×4.8×12.5` | `1.624×1.344×3.5` | `base_center` | 2/0 | VL:`220-400` L:`900-1750` M:`3200-6200` H:`UNLIM`* | 01, 02 |
| 9 | **`Veh_09_CargoTrawler`** | Vehicle | `6.8×8.2×15.5` | `1.904×2.296×4.34` | `base_center` | 2/0 | VL:`260-480` L:`1050-2000` M:`3800-7200` H:`UNLIM`* | 02 |
| 10 | **`Veh_10_OceanContainerShip`** | Vehicle | `8.5×10.5×20.0` | `2.38×2.94×5.6` | `base_center` | 2/0 | VL:`320-580` L:`1250-2400` M:`4500-8500` H:`UNLIM`* | 02 |
| 11 | **`Veh_11_CargoPropPlane`** | Vehicle | `14.5×5.6×12.0` | `4.06×1.568×3.36` | `base_center` | 2/0 | VL:`280-520` L:`1100-2100` M:`4000-7600` H:`UNLIM`* | 02 |
| 12 | **`Veh_12_HeavyAirFreighter`** | Vehicle | `17.5×8.8×15.5` | `4.9×2.464×4.34` | `base_center` | 2/0 | VL:`340-600` L:`1300-2500` M:`4600-8600` H:`UNLIM`* | 03 |
| 13 | **`Veh_13_CosmicSpaceship`** | Vehicle | `14.0×7.6×14.0` | `3.92×2.128×3.92` | `base_center` | 4/0 | VL:`340-620` L:`1350-2600` M:`5000-9400` H:`UNLIM`* | 03 |

*\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

### 1. `Veh_01_WalkerCart` (Vehicle)
- **Exact Dimensions:** `2.8 × 3.4 × 4.4` studs (`0.784 × 0.952 × 1.232` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Wheels rest at Y=0.0; front cart faces -Z (rear push handles at +Z)
- **4-LOD Targets:** `VL`: 180-320 tris (1 mesh, <=256px atlas — A10s target) · `L`: 750-1400 tris (1-2 meshes, 512px atlas) · `M`: 2600-5000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Weathered dark pine slats, iron wheel rims, burlap/pine cargo crates
- **Visual Brief:** Tier 1 Old-Town Wooden Handcart (+10 drop): rustic slatted timber push-cart directly echoing the weathered wooden cart on the left side of ref_02! Spoked wooden/iron wheels, front support legs, stacked burlap/wooden supply boxes.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 2. `Veh_02_RedCargoTrike` (Vehicle)
- **Exact Dimensions:** `3.4 × 4.2 × 6.2` studs (`0.952 × 1.176 × 1.736` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** All 3 rubber tires touch Y=0.0; headlight & handlebars face -Z
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3400-6400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Slightly weathered vermilion-red enamel steel, dark rubber tires, worn leather saddle, brushed steel fork
- **Visual Brief:** Tier 2 SIGNATURE RED SICHUAN CARGO TRICYCLE (+100 drop — directly modeled from the hero red trike in ref_02!!): round chrome headlight, tubular handlebar steering fork, red painted steel slatted flatbed cargo box, bench saddle, mudguards, and crisp spoked motorcycle tires.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 3. `Veh_03_VintageVan` (Vehicle)
- **Exact Dimensions:** `5.0 × 4.8 × 9.5` studs (`1.4 × 1.344 × 2.66` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** All 4 tires touch Y=0.0; windshield & headlights face -Z
- **4-LOD Targets:** `VL`: 240-440 tris (1 mesh, <=256px atlas — A10s target) · `L`: 950-1850 tris (1-2 meshes, 512px atlas) · `M`: 3400-6500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Gloss lacquer crimson & cream paint, dark rubber tires, chrome trim, tinted reflective cab glass
- **Visual Brief:** Tier 3 Charming Imperial Delivery Van (+1K drop): rounded retro-modern kei/delivery van painted lacquer crimson & warm cream two-tone, gold crest emblem on side doors, chrome bumpers, roof rack with strapped crate, tinted glass cab.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 4. `Veh_04_SmallTruck` (Vehicle)
- **Exact Dimensions:** `5.6 × 5.8 × 11.2` studs (`1.568 × 1.624 × 3.136` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tires touch Y=0.0; cab front faces -Z
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 3800-7000 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Semi-gloss crimson cab, brushed cream aluminum cargo box, dark chassis & tires
- **Visual Brief:** Tier 4 Checkpoint Small Box Truck (+10K drop): cab-over-engine crimson truck cab with crisp front grille & amber fog lights, boxy corrugated cream cargo box branded with imperial gold hot-pot badge, side mirrors & mudflaps.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 5. `Veh_05_RefrigeratedTruck` (Vehicle)
- **Exact Dimensions:** `6.2 × 6.8 × 13.5` studs (`1.736 × 1.904 × 3.78` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tires touch Y=0.0; cab faces -Z
- **4-LOD Targets:** `VL`: 280-520 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Clean pearl-white insulated panels, brushed aluminum cooling unit, cyan-blue accent stripe
- **Visual Brief:** Tier 5 Cold-Chain Refrigerated Truck (+100K drop): crisp ice-white & frost-blue insulated reefer body, prominent roof-mounted refrigeration compressor unit above the cab, chrome rear latch bars, frosted badge emblem, dual rear axles.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 6. `Veh_06_ContainerTruck` (Vehicle)
- **Exact Dimensions:** `6.8 × 7.8 × 16.5` studs (`1.904 × 2.184 × 4.62` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Tires touch Y=0.0; tractor faces -Z
- **4-LOD Targets:** `VL`: 300-560 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1200-2200 tris (1-2 meshes, 512px atlas) · `M`: 4200-7800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Industrial navy-blue cab, weathered corrugated container steel, chrome exhaust & rims
- **Visual Brief:** Tier 6 Heavy Container Truck (+1M drop): rugged dark blue-steel cab tractor hauling a ribbed corrugated maritime intermodal container (crimson/teal) with corner twist-locks, side fuel tanks, exhaust stack, and heavy flatbed chassis.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 7. `Veh_07_18WheelerRig` (Vehicle)
- **Exact Dimensions:** `7.4 × 8.6 × 22.0` studs (`2.072 × 2.408 × 6.16` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** All tires touch Y=0.0; tractor grille faces -Z; length <= 22.0 studs
- **4-LOD Targets:** `VL`: 340-600 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1300-2500 tris (1-2 meshes, 512px atlas) · `M`: 4800-8800 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep metallic crimson paint, polished chrome grille/stacks, imperial gold crest decal, matte dark rubber
- **Visual Brief:** Tier 7 Flagship Imperial 18-Wheeler Tractor-Trailer (+10M drop): gleaming crimson-and-gold armored semi cab with chrome bull-bar, twin vertical exhaust stacks, sleeper cabin, hauling a long golden-emblem box trailer over 18 realistic wheels.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 8. `Veh_08_RiverSampanBoat` (Vehicle)
- **Exact Dimensions:** `5.8 × 4.8 × 12.5` studs (`1.624 × 1.344 × 3.5` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Waterline sits at Y=0.5 (hull bottom Y=0.0); pointed bow faces -Z
- **4-LOD Targets:** `VL`: 220-400 tris (1 mesh, <=256px atlas — A10s target) · `L`: 900-1750 tris (1-2 meshes, 512px atlas) · `M`: 3200-6200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Dark tarred timber hull, warm woven bamboo roof, glowing amber bow lantern, pine crates
- **Visual Brief:** Tier 8 Checkpoint Traditional River Cargo Boat (+100M drop): authentic curved Sichuan wooden sampan hull with arched woven bamboo rain canopy shelter, stacked wooden crates midship, warm glowing bow paper lantern, and stern tiller rudder.
- **Ref Photos:** `ref_01_ancient_street_day.jpg`, `ref_02_service_alley_trikes.jpg`
### 9. `Veh_09_CargoTrawler` (Vehicle)
- **Exact Dimensions:** `6.8 × 8.2 × 15.5` studs (`1.904 × 2.296 × 4.34` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Waterline at Y=0.8; bow faces -Z
- **4-LOD Targets:** `VL`: 260-480 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1050-2000 tris (1-2 meshes, 512px atlas) · `M`: 3800-7200 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Navy marine steel, safety orange wheelhouse roof, white trim, oxidized deck rails
- **Visual Brief:** Tier 9 Big Maritime Cargo Trawler (+1B drop): sturdy dark navy-and-rust-red steel hull, raised wheelhouse with recessed glowing bridge windows, tall red smokestack funnel, mast crane rigging, life rings, and refrigerated blue deck cargo pods.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 10. `Veh_10_OceanContainerShip` (Vehicle)
- **Exact Dimensions:** `8.5 × 10.5 × 20.0` studs (`2.38 × 2.94 × 5.6` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Waterline at Y=1.0; bulbous bow faces -Z; beam <= 8.5 (fits Canal cleanly!)
- **4-LOD Targets:** `VL`: 320-580 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1250-2400 tris (1-2 meshes, 512px atlas) · `M`: 4500-8500 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Deep marine crimson/charcoal steel, vibrant matte corrugated containers, crisp white bridge
- **Visual Brief:** Tier 10 Giant Ocean Container Ship (+10B drop): dramatic tapered deep-crimson & charcoal freighter hull stacked neatly with multi-colored corrugated intermodal shipping containers (gold, crimson, teal, navy, emerald), towering aft white bridge deck, and funnel.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 11. `Veh_11_CargoPropPlane` (Vehicle)
- **Exact Dimensions:** `14.5 × 5.6 × 12.0` studs (`4.06 × 1.568 × 3.36` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** All 3 landing gear tires touch Y=0.0; nose cone faces -Z
- **4-LOD Targets:** `VL`: 280-520 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1100-2100 tris (1-2 meshes, 512px atlas) · `M`: 4000-7600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Satin aluminum fuselage, crimson tail fin & stripe, brushed gold nacelles, tinted cockpit glass
- **Visual Brief:** Tier 11 Checkpoint Twin-Prop Cargo Plane (+100B drop): vintage-modern brushed silver & lacquer-red turboprop airlifter with high wing span, twin wing-mounted golden nacelles & 4-blade propellers, cockpit glazing, dorsal beacon, and sturdy tripod landing gear.
- **Ref Photos:** `ref_02_service_alley_trikes.jpg`
### 12. `Veh_12_HeavyAirFreighter` (Vehicle)
- **Exact Dimensions:** `17.5 × 8.8 × 15.5` studs (`4.9 × 2.464 × 4.34` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** Landing gear tires touch Y=0.0; nose faces -Z
- **4-LOD Targets:** `VL`: 340-600 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1300-2500 tris (1-2 meshes, 512px atlas) · `M`: 4600-8600 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Gloss pearl-white aerospace paint, crimson T-tail, brushed gold nose cap, subtle emissive cyan turbine rings
- **Visual Brief:** Tier 12 Heavy Quad-Jet Air Freighter (+1T drop): imposing high-T-tail pearl-white & royal-crimson cargo jet with gold dorsal crown stripe, 4 under-wing turbofan engine pods with glowing blue intake rings, side cargo door seams, and heavy bogie landing gear.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`
### 13. `Veh_13_CosmicSpaceship` (Vehicle)
- **Exact Dimensions:** `14.0 × 7.6 × 14.0` studs (`3.92 × 2.128 × 3.92` m) | **Pivot:** `base_center` | **Circular:** `False`
- **Snap Contract:** 4 landing struts rest at Y=0.0 (can also hover cleanly over Orbital Beam Pad)
- **4-LOD Targets:** `VL`: 340-620 tris (1 mesh, <=256px atlas — A10s target) · `L`: 1350-2600 tris (1-2 meshes, 512px atlas) · `M`: 5000-9400 tris (2-5 meshes, 512-1024px PBR) · `H`: UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)
- **Materials:** Metallic brushed gold & royal violet #7E3AF2 hull, emissive cyan #3FD8F5 rim thrusters, tinted crystal dome
- **Visual Brief:** Tier 13 ULTIMATE COSMIC SPACESHIP (+10T drop): majestic imperial sci-fi saucer-corvette uniting golden palace dome silhouettes with glowing cyan antigrav ring thrusters, royal violet upper hull trim, crimson stabilizer fins, crystal cockpit dome, and 4 articulated landing feet.
- **Ref Photos:** `ref_03_xiangxi_night_skybridge.jpg`

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_08/
├── <AssetId>_VL.glb      # 13 files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # 13 files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # 13 files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # 13 files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_08_manifest.json
```

### `batch_08_manifest.json` Schema
```json
{
  "batch_id": "batch_08",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {
      "asset_id": "Veh_01_WalkerCart",
      "lod": "H",
      "file": "Veh_01_WalkerCart_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [2.8, 3.4, 4.4],
      "pivot": "base_center"
    }
  ]
}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_08/` confirming ALL of the following:
1. Exactly **`52` `.glb` files** + `batch_08_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `52` files and triangle counts per LOD.
