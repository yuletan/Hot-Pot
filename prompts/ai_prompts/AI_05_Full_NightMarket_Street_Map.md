# PROMPT FOR AI #5 — Batch E: Full Night-Market Street & Rear Logistics World Map (4 LODs + `world_manifest.json`, Leaving 6 Empty Player Tycoon Plot Pads!)

> **Usage:** Copy everything below the horizontal rule and paste it directly to **AI #5**. It is **100% self-contained** — AI #5 does NOT need repository access (the public GitHub link is included only as optional reference).

---

## ROLE & MISSION

Act as a **Senior 3D Environment Artist & Blender Python (`bpy`) World-Builder** for **Imperial Hot Pot Tycoon (Roblox v1.0)**.

Your mission is to build, audit, export, and render the **COMPLETE Night-Market Street & 4-Lane Rear Logistics World Map** as **4 performance-tiered full-map `.glb` files (`VL`, `L`, `M`, `H`)** + a detailed **`world_manifest.json`** + **1920×1080 (Full HD 1080p) side-by-side 4-LOD & multi-angle showcase PNGs**.

### CRITICAL WORLD RULE — STREET & ENVIRONMENT ONLY, 6 EMPTY PLAYER PLOT PADS!
- Build **the entire shared Night-Market pedestrian street, Spawn Plaza, Paifang Grand Archways, lantern garlands, street decorations/kiosks, bamboo garden dividers between plots, AND the flanking 4-lane Harbor-to-Cliff Rear Logistics Corridor** on BOTH the West and East sides.
- **DO NOT build player restaurants inside the 6 plot footprints!** Leave all **6 Player Tycoon Plot Pads (`48 × 52` studs each)** completely **flat, clear, empty, and ready at `Y = 0`** (styled as crisp stone/terracotta paved starter plot pads with low decorative corner curb trim + subtle plot number markers `1..6`) so players spawn on the street, claim an empty plot, and build their own 3-floor hot-pot empire via green tycoon pads!

*(Optional reference repository if you have web access: `https://github.com/yuletan/Hot-Pot` — every exact stud coordinate and rule is given below, so do NOT depend on fetching external files.)*

---

## 1. EXACT ROBLOX WORLD COORDINATE CONTRACT (MANDATORY — MUST MATCH SERVER CODE!)

**Scale:** Strictly **`1 Roblox stud = 0.28 meters`** (`STUD = 0.28`).
**Coordinate System (Roblox / glTF Y-Up Export):**
- `X` = East (`+X`) / West (`-X`) across the street and flanking logistics lanes
- `Y` = Vertical height (`Y = 0.0` is the exact walkable street & plot ground surface!)
- `Z` = North (`-Z`) / South (`+Z`) along the length of the cobblestone Night-Market Avenue
*(In Blender Z-up before `export_yup=True`: `Blender X = Roblox X`, `Blender Y = -Roblox Z`, `Blender Z = Roblox Y` — verify exported glTF coordinates match the table below!)*

### Exact Locked Footprint Table (In Roblox Studs)

| World Zone | Exact Roblox Coordinates (`X`, `Y`, `Z` in Studs) | Footprint / Notes |
| :--- | :--- | :--- |
| **Central Night-Market Avenue** | `X = -17` to `+17` (`34` studs wide), `Z = -110` to `+110` (`220` studs long), `Y = 0` | Continuous collidable cobblestone street + raised stone sidewalks (`X = ±12..±17`) |
| **Player Spawn Plaza** | Centered at `(0, 0, -18)`, radius `10` studs | Clear flat decorative medallion plaza in the street where players spawn (`NightMarketSpawn`) — keep completely unobstructed! |
| **North & South Paifang Grand Archways** | North Arch at `(0, 0, -104)`, South Arch at `(0, 0, +104)` | Towering 3-bay Imperial Red & Gold Chinese entrance gates with curved concave pagoda roofs, lanterns & calligraphy plaques spanning the `34`-stud avenue |
| **Plot 1 (West North — EMPTY PAD)** | Center `(-41, 0, -64)`, Yaw `180°` (faces East `+X` toward street) | **`48` studs (`X: -65..-17`) × `52` studs (`Z: -90..-38`)**, completely clear & flat at `Y = 0`! |
| **Plot 2 (West Center — EMPTY PAD)** | Center `(-41, 0, 0)`, Yaw `180°` (faces East `+X` toward street) | **`48` studs (`X: -65..-17`) × `52` studs (`Z: -26..+26`)**, completely clear & flat at `Y = 0`! |
| **Plot 3 (West South — EMPTY PAD)** | Center `(-41, 0, +64)`, Yaw `180°` (faces East `+X` toward street) | **`48` studs (`X: -65..-17`) × `52` studs (`Z: +38..+90`)**, completely clear & flat at `Y = 0`! |
| **Plot 4 (East North — EMPTY PAD)** | Center `(+41, 0, -64)`, Yaw `0°` (faces West `-X` toward street) | **`48` studs (`X: +17..+65`) × `52` studs (`Z: -90..-38`)**, completely clear & flat at `Y = 0`! |
| **Plot 5 (East Center — EMPTY PAD)** | Center `(+41, 0, 0)`, Yaw `0°` (faces West `-X` toward street) | **`48` studs (`X: +17..+65`) × `52` studs (`Z: -26..+26`)**, completely clear & flat at `Y = 0`! |
| **Plot 6 (East South — EMPTY PAD)** | Center `(+41, 0, +64)`, Yaw `0°` (faces West `-X` toward street) | **`48` studs (`X: +17..+65`) × `52` studs (`Z: +38..+90`)**, completely clear & flat at `Y = 0`! |
| **Bamboo Garden Alleys (Between Plots)** | `Z = -38..-26` and `Z = +26..+38` on both West (`X = -65..-17`) & East (`X = +17..+65`) | `12`-stud-wide landscaped bamboo groves, stone garden lanterns, stepping stones, low red garden walls — ZERO void gaps between plots! |
| **Rear Lane 1 — Service Road (Lv 1–7)** | `X = -83..-65` (West) & `X = +65..+83` (East), `Z = -115..+115`, `Y = 0` | `18`-stud-wide dark asphalt delivery highway with dashed golden lane markings, curbs, and rear dock apron connecting seamlessly to every plot back edge (`X = ±65`) |
| **Rear Lane 2 — Canal & Cargo Pier (Lv 8–10)** | `X = -111..-83` (West) & `X = +83..+111` (East), `Z = -115..+115`, water at `Y = -2.2` | Stone quay seawalls, shimmering teal canal water, wooden cargo piers on solid pilings behind each plot (`Z = -64, 0, +64`), mooring bollards, pier cranes |
| **Rear Lane 3 — Cliff Airfield Runway (Lv 11–12)** | `X = -139..-111` (West) & `X = +111..+139` (East), `Z = -115..+115`, plateau at `Y = +10` | Dramatic terraced rock-and-grass coastal cliffs rising cleanly from the canal bank to an elevated aviation tarmac runway with painted centerline dashes, wind-sock/beacon lights, and small control tower |
| **Rear Lane 4 — Orbital Beam Pad (Lv 13)** | `X = -159..-139` (West) & `X = +139..+159` (East), `Z = -115..+115`, pad at `Y = +14` | Sleek high-cliff circular sci-fi-meets-Imperial orbital landing platform behind each plot row with glowing cyan (`#3FD8F5`) & purple (`#7E3AF2`) energy rings and gilded dragon-tech pylons |

---

## 2. LOCKED ART DIRECTION & STREET PROPS TO INCLUDE

### Palette
- **Lacquer Red:** `#8B1E14` / `#B82A1C`
- **Imperial Gold:** `#F5B841` / `#FFD873`
- **Warm Cream & Cobblestone:** `#FFF8EE` / `#5A524D` / `#8A8178`
- **Warm Lantern Glow:** `#FF8C24` (emissive)
- **Bamboo & Cliff Foliage:** `#2E8B57` / `#4A7C44`
- **Canal Water & Orbital Glow:** `#1A5F7A` / `#3FD8F5` / `#7E3AF2`

### Street Atmosphere & Storytelling Elements (Keeping Walkable Street Clear!)
- **Overhead Catenary Lantern Garlands:** Festive red-and-gold Chinese lantern strings crisscrossing high (`Y = 15..18` studs) over the cobblestone street between ornate red-and-gold lamppost poles along both sidewalks.
- **Sidewalk Street Props (Along Outer Edge & Ends Only — NEVER blocking plot entrances or Spawn Plaza!):**
  - Carved stone bollards, red-lacquered street planters with bamboo/cherry-blossom bonsai, glowing night-market directional signposts, 2 decorative non-playable street-corner tea/boba/tanghulu kiosk booths at the far North/South plaza corners (`Z = ±96`), and stone guardian Fu Lions flanking the North & South Paifang archways!
- **Continuous Ground Guarantee:** Zero gaps/holes anywhere across the entire `320 × 230` stud world (`X = -160..+160`, `Z = -115..+115`) so no player can ever fall through the map!

---

## 3. MANDATORY 4-LOD FULL-MAP EXPORT SPECIFICATION

Export **4 complete performance-tiered world `.glb` files** under `exports/batch_e/`:
- **CRITICAL ROBLOX RULE:** Split the world into logical, cleanly named modular mesh objects inside each `.glb` (e.g., `Street_CobblestoneBase`, `Street_SpawnPlaza`, `Arch_PaifangNorth`, `Arch_PaifangSouth`, `Street_LanternGarlands`, `Plots_EmptyPads_1to6`, `Alleys_BambooGardens`, `Logistics_ServiceRoads`, `Logistics_CanalAndPiers`, `Logistics_CliffAirfields`, `Logistics_OrbitalPads`, `Street_CornerKiosks`, `Street_SidewalkProps`) so **EVERY INDIVIDUAL MESH OBJECT stays strictly `< 20,000` triangles** even at `H` (High PC) LOD!

| Export File | LOD Tier | Target Platform | Total Map Tri Budget | Max Tris / Mesh Object | Detail Level |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `Map_NightMarket_VL.glb` | **Very Low** | Ultra-Low Mobile / Low-FX | `4,000 – 10,000` tris | `< 3,000` tris | Flat street/cliffs, simplified archways, low-poly lanterns, minimal alley foliage |
| `Map_NightMarket_L.glb` | **Low** | Standard Mobile / Tablet | `12,000 – 25,000` tris | `< 6,000` tris | Curved archway roofs, pier pilings, bamboo stalks, sidewalk lampposts & bollards |
| `Map_NightMarket_M.glb` | **Medium** | Desktop Default | `30,000 – 65,000` tris | `< 12,000` tris | Detailed Paifang dougong brackets, catenary lantern cords, corner kiosks, cliff rock strata, runway beacons |
| `Map_NightMarket_H.glb` | **High** | Ultra PC Showcase | `75,000 – 140,000` tris | **Strictly `< 20,000` tris** | Sculpted Fu Lions, ornate multi-tier curved pagoda eaves, braided lantern tassels, cobblestone relief curbs, detailed harbor cranes, control towers & orbital pylons |

**Strict monotonic rule:** `total_tris(_VL) < total_tris(_L) < total_tris(_M) < total_tris(_H)` AND `max_mesh_tris < 20,000` in ALL 4 files!

---

## 4. REQUIRED `world_manifest.json` + 1920×1080 RENDERS

Write modular Blender Python scripts (e.g., `build_nightmarket_map.py` + `render_map_1080p.py`) and output:
1. **4 Full-Map `.glb` files** under `exports/batch_e/`:
   - `Map_NightMarket_VL.glb`, `Map_NightMarket_L.glb`, `Map_NightMarket_M.glb`, `Map_NightMarket_H.glb` (`export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`, `0` open edges, `0` inverted normals).
2. **Complete `exports/batch_e/world_manifest.json`** containing:
   - Exact `stud_meters: 0.28`, `world_bounds_studs`, `spawn_position_studs: [0, 0, -18]`.
   - Exact `plots` array (`Plot_1`..`Plot_6`) with `center_studs`, `size_studs: [48, 52]`, `yaw_deg`, `street_facing_dir`, `cashier_anchor_local`, `rear_dock_anchor_local`, `dine_here_anchor_local`, `verified_empty: true`.
   - Exact `logistics_lanes` array (`Road`, `Canal`, `Air`, `Orbital`) with waypoint polylines in Roblox studs for client vehicle animation.
   - Per-LOD (`VL`/`L`/`M`/`H`) breakdown listing every mesh object name, triangle count, vertex count, bounding box, open edges (`0`), and `passes_20k_cap: true`.
3. **Full HD 1920×1080 PNG Showcase Renders** under `renders/batch_e/`:
   - **`Map_4LOD_SideBySide_1080p.png` (`1920 × 1080`):** 4-column side-by-side comparison (`VL | L | M | H`) showing lit 3/4 aerial street view on top row + wireframe overlay on bottom row + exact total/max-mesh tri counts per LOD!
   - **`Map_Hero_StreetView_1080p.png` (`1920 × 1080`):** Eye-level night-market street perspective looking from the Spawn Plaza toward the North Paifang Archway showing lantern garlands, sidewalks, and clearly visible empty plot pads on left & right!
   - **`Map_TopDown_Layout_1080p.png` (`1920 × 1080`):** Clean overhead orthographic/high-angle plan view clearly labeling `PLOT 1..6 (EMPTY)`, `SPAWN PLAZA`, `NIGHT-MARKET AVENUE`, `SERVICE ROAD`, `CANAL PIER`, `CLIFF AIRFIELD`, and `ORBITAL PAD`!
   - **`Map_RearLogistics_1080p.png` (`1920 × 1080`):** 3/4 aerial showcase of the 4 escalating Harbor-to-Cliff rear logistics lanes!
4. **Automated Audit Pass:** Verify all 4 `.glb` files re-import cleanly, `0` meshes `>= 20,000` tris, `0` open edges, all 6 plot footprints `[48 × 52]` are 100% unobstructed above `Y = 0.05`, and every PNG is exact `1920×1080`.
