# PROMPT FOR AI #2 — Batch B: Dining Furniture, Individual Chairs/Stools, Counters & Service Stations (4 LODs Each)

> **Usage:** Copy everything below the horizontal rule and paste it directly to **AI #2**. It is **100% self-contained** — AI #2 does NOT need repository access (the public GitHub link is included only as optional reference).

---

## ROLE & MISSION

Act as a **Senior 3D Technical Artist & Blender Python (`bpy`) Pipeline Engineer** building modular Roblox 3D assets for **Imperial Hot Pot Tycoon (v1.0)**.

Your mission is to procedurally model, audit, export, and render **Batch B (20 individual standalone dining furniture pieces — tables separated from chairs/stools so every piece can be placed and swapped individually, plus booths, counters, kitchen pass, sauce bar, waiting lounge, nail salon, opera stage, conveyor, and robot dock)** in **Blender 4.0+ Python (`bpy`)**, generating **4 distinct performance LOD versions (`VL`, `L`, `M`, `H`) for EVERY model**, exporting clean `.glb` files + `manifest.json`, and rendering a **1920×1080 (Full HD 1080p) side-by-side 4-LOD comparison PNG for every single model**.

*(Optional reference repository if you have web access: `https://github.com/yuletan/Hot-Pot` — everything required is specified completely below, so do NOT depend on fetching external files.)*

---

## 1. LOCKED ART DIRECTION & TECHNICAL STANDARDS (MANDATORY)

### Visual Style & Color Palette
Stylized, appetizing, chunky cartoon-premium **Imperial Chinese Hot Pot** look (clean silhouettes readable on mobile, rich carved wood, brass & velvet detail on PC):
- **Lacquer Red:** `#8B1E14` (bright accent `#B82A1C`, plush velvet `#9E1B1B`)
- **Warm Cream / Marble:** `#FFF8EE` / `#EFE4D4`
- **Imperial Gold / Brass:** `#F5B841` (bright metallic `#FFD873`)
- **Vibrant Green (Tycoon / Cash / Ready Accent):** `#4EE44E`
- **Bold Charcoal / Induction Glass:** `#1E1514`
- **Warm Wood / Dark Wood:** `#8B542E` / `#4A2B18`
- **Stainless Steel / Copper:** `#B8C2CC` / `#C46E36`
- **Salon Pastel Pink (Waiting Lounge Nail Salon):** `#F5B8C8`

### Exact Roblox Studio & glTF Import Rules
1. **Scale:** Strictly **`1 Roblox stud = 0.28 meters`** (`STUD = 0.28`). Every target dimension below is in **Roblox studs (`W × D × H`)**.
2. **Origin & Placement (`PivotTo` Ready):** For EVERY exported `.glb`, bake transforms (`Ctrl+A` Location/Rotation/Scale) and shift vertices so the **bounding-box base center `(cx, cy, min_z)` sits strictly at `(0.0, 0.0, 0.0)`** (`< 0.01` stud tolerance), resting flush at `Z = 0` (`Y = 0` after glTF Y-up export).
3. **Geometry Hygiene:** Watertight manifold geometry (`0` open edges, `0` inverted normals, **ZERO floating disconnected parts** — connect range hoods to backsplashes with solid risers, connect lamp shades to arms, connect canopies to posts!). Export with `export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`.
4. **Hard Roblox Per-Mesh Cap:** **EVERY mesh object MUST stay strictly `< 20,000` triangles**, even at `H` (High PC) LOD!

---

## 2. MANDATORY 4-LOD PERFORMANCE SPECIFICATION (EVERY ASSET)

Build **4 genuinely distinct procedural LOD variants** per asset (procedurally varying segment counts, bevels, cushion tufting, hardware trim, utensils, sauce bowls, and carvings — NO blind decimation):

| Suffix | Tier Name | Target Platform | Triangle Budget (Per Asset) | Procedural Detail Level |
| :--- | :--- | :--- | :---: | :--- |
| `_VL` | **Very Low** | Ultra-Low Mobile / Low-FX / Far LOD | `80 – 350` tris | Clean readable silhouette, 6–8 seg cylinders, 0 bevels, flat cushions/tops |
| `_L` | **Low** | Standard Mobile / Tablet | `350 – 1,100` tris | 10–12 seg curves, brass trim bands, basic induction burners & legs |
| `_M` | **Medium** | Desktop Default / High-End Mobile | `1,100 – 3,800` tris | 16–20 seg curves, chamfered bevels, tufted backrests, small tabletop/station props |
| `_H` | **High** | Ultra PC Showcase | `3,800 – 14,000` tris *(strictly < 20K)* | 24–32 seg smooth curves, multi-bevel moldings, tufted diamond buttons, brass foot ferrules, layered dishes/bottles/lamps |

**Strict monotonic rule:** For every single asset, `tris(_VL) < tris(_L) < tris(_M) < tris(_H) < 20,000`.

---

## 3. YOUR 20 INDIVIDUAL ASSETS TO BUILD (BATCH B)

### Group 1 — Individual Dining Tables (5 Separate Pieces — NO Chairs Attached!)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 1 | `Table_StarterSquare` | `5.2 × 5.2 × 3.0` | Zone 1A warm oak square hot-pot table with 4 sturdy brass-shod legs (or pedestal), beveled tabletop, and recessed black induction burner ring with glowing heat coils in center. |
| 2 | `Table_BoothRect` | `4.2 × 5.8 × 3.0` | Zone 1B elongated lacquer-and-marble booth table designed to slide cleanly between two booth benches, featuring dual induction heating zones and gold edge trim. |
| 3 | `Table_VIPRound` | `7.2 × 7.2 × 3.1` | Zone 2 luxury round Private VIP hot-pot table: glossy lacquer red top, cream marble inlay ring, central brass induction collar, sculpted gold-banded pedestal base. |
| 4 | `Table_LazySusanBanquet` | `11.5 × 11.5 × 3.4` | Grand Zone 2 8–12 seat Family Banquet table: marble-topped circular table with raised spinning glass/jade Lazy Susan turntable, gold perimeter trim, and central recessed hot-pot well. |
| 5 | `Table_RooftopGardenStone` | `6.8 × 6.8 × 3.0` | Zone 3 Rooftop Sky Garden carved imperial stone & jade octagonal hot-pot table with brass burner inlay and lotus relief carvings around the base. |

### Group 2 — Individual Chairs, Stools & Benches (5 Separate Pieces!)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 6 | `Seat_StarterStool` | `1.9 × 1.9 × 2.0` | Traditional round Chinese wooden dining stool with padded lacquer-red cushion, 4 tapered legs with brass foot caps, and circular brass footrest ring. |
| 7 | `Seat_LacquerDiningChair` | `2.2 × 2.3 × 3.8` | Classic Chinese wooden dining chair with curved yoke-back crest rail, central carved splat medallion, red seat pad, and stretchers. |
| 8 | `Seat_RedVelvetBoothBench` | `6.2 × 2.8 × 4.6` | Single-sided plush red velvet tufted booth sofa bench (`M`/`H` include brass button tufting, gold top-cap trim, and dark wood base plinth; pair 2 facing `Table_BoothRect`). |
| 9 | `Seat_VIPVelvetChair` | `2.5 × 2.6 × 4.4` | Luxury high-back upholstered red-velvet VIP dining chair with gold piped armrests, curved legs, and imperial gold emblem on backrest. |
| 10 | `Seat_BanquetDragonChair` | `2.7 × 2.8 × 4.8` | Ornate Zone 2/3 royal armchair with carved horseshoe armrest, gold dragon-scroll crest, tufted crimson cushion, and gilt claw feet. |

### Group 3 — Service Counters, Kitchen, Perks & Lounge Stations (10 Separate Pieces!)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 11 | `Station_CashierCounter` | `7.6 × 3.4 × 4.6` | Unified Level 1 Cashier Counter: lacquer red cabinet with gold coin panels, marble counter, POS monitor/terminal, brass bell, and neat green cash stacks on top. |
| 12 | `Station_KitchenPassRange` | `9.2 × 4.0 × 9.2` | Commercial stainless-steel hot-pot prep pass: 3-door stainless lower cabinet, simmering copper stockpots on induction burners, full-height backsplash, overhead heat-lamp shelf & vent hood connected cleanly by solid vertical risers (`0` floating gaps!). |
| 13 | `Station_DIYSauceBar` | `8.2 × 3.8 × 7.6` | Haidilao-style DIY Condiment & Sauce Mixing Bar: lacquer-and-marble island holding 10 recessed stainless steel bowls filled with colorful chili oil, garlic, scallions, sesame paste, and cilantro under a curved pagoda-trimmed canopy with warm under-lights. |
| 14 | `Station_WaitingLoungeBench` | `7.2 × 2.8 × 3.4` | Plush cream-and-red cushioned waiting lounge sofa bench with gold piping and wooden side armrests for queued guests. |
| 15 | `Station_WaitingSnackCart` | `4.4 × 2.6 × 4.4` | Complimentary waiting-lounge snack & fruit trolley with brass frame, caster wheels, glass sneeze guard, bowls of watermelon/oranges, and popcorn/candy jars. |
| 16 | `Station_NailSalonDesk` | `5.8 × 3.2 × 4.8` | Iconic Haidilao waiting-lounge manicure station: pastel pink & white marble desk, cushioned wrist rest, miniature nail-polish bottle rack, arched brass desk lamp, and framed vanity mirror. |
| 17 | `Station_TeaLoungeSet` | `5.6 × 4.0 × 2.0` | Zone 2 Tea Lounge low dark-wood kung-fu tea table with ceramic gongfu teapot, 4 tiny teacups, and bamboo drainage tray on a woven tatami mat base. |
| 18 | `Station_BianLianStage` | `13.5 × 8.5 × 11.0` | Raised Sichuan Bian Lian Face-Changing Opera Stage: red-and-gold stepped deck, side crimson curtains, hanging round red stage lanterns, glowing golden sun backdrop, and upturned Chinese proscenium roof. |
| 19 | `Station_IntakeConveyor` | `10.5 × 3.4 × 5.2` | Zone 1B 100% AFK Rear-Dock Supply Conveyor: industrial steel side rails on sturdy legs, dark ribbed conveyor belt with gold rollers, glowing green chevron direction markers, and an arched red-and-gold scanner gate with green status beacon. |
| 20 | `Station_RobotChargingDock` | `4.2 × 3.6 × 4.5` | Delivery Robot parking & charging station: glowing cyan circular floor pad, sleek white-and-red curved charging pillar, battery bar LED display, and brass bumper guards. |

---

## 4. REQUIRED OUTPUTS, FOLDER LAYOUT & 1920×1080 RENDER SPEC

Write modular Blender Python scripts (e.g., `build_batch_b.py` + `render_lod_sheets.py`) and output:
1. **80 `.glb` files** under `exports/batch_b/`:
   - `<AssetID>_VL.glb`, `<AssetID>_L.glb`, `<AssetID>_M.glb`, `<AssetID>_H.glb` for all 20 assets.
2. **Machine-readable `exports/batch_b/manifest.json`** listing for every asset & LOD:
   - `asset_id`, `lod`, `file`, `triangles`, `vertices`, `mesh_count`, `size_studs` (`[W, D, H]`), `origin_offset_studs` (`<= 0.01`), `open_edges` (`0`), `passes_roblox_20k_cap` (`true`).
3. **20 Full HD 1920×1080 PNG comparison renders** under `renders/batch_b/<AssetID>_4LOD_1080p.png`:
   - **Exact resolution: `1920 × 1080` pixels** per asset!
   - Side-by-side 4-column layout (`VL | L | M | H`):
     - Top row: Lit 3/4 isometric Cycles studio renders of `VL`, `L`, `M`, `H` with identical camera framing.
     - Bottom row: Wireframe-overlay renders of `VL`, `L`, `M`, `H` directly below each solid render.
     - Header bar (`#8B1E14` + `#F5B841`) with Asset ID & stud dimensions, plus per-LOD label badges showing exact triangle counts.
4. **Automated Audit Pass:** Verify all `80` GLBs re-import cleanly, `0` meshes `>= 20,000` tris, `0` open edges, strict `VL < L < M < H` triangle progression, `origin_offset_studs <= 0.01`, and all `20` PNGs are exact `1920×1080`.
