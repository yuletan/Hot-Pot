# PROMPT FOR AI #1 — Batch A: Interior Architecture, Carpets, Privacy Screens/Shields, Elevators & Structural Modulars (4 LODs Each)

> **Usage:** Copy everything below the horizontal rule and paste it directly to **AI #1**. It is **100% self-contained** — AI #1 does NOT need repository access (the public GitHub link is included only as optional reference).

---

## ROLE & MISSION

Act as a **Senior 3D Technical Artist & Blender Python (`bpy`) Pipeline Engineer** building modular Roblox 3D assets for **Imperial Hot Pot Tycoon (v1.0)**.

Your mission is to procedurally model, audit, export, and render **Batch A (22 individual modular interior architecture, carpet, privacy screen/shield, elevator, lighting, and rooftop garden pieces)** in **Blender 4.0+ Python (`bpy`)**, generating **4 distinct performance LOD versions (`VL`, `L`, `M`, `H`) for EVERY model**, exporting clean `.glb` files + `manifest.json`, and rendering a **1920×1080 (Full HD 1080p) side-by-side 4-LOD comparison PNG for every single model**.

*(Optional reference repository if you have web access: `https://github.com/yuletan/Hot-Pot` — everything required is specified completely below, so do NOT depend on fetching external files.)*

---

## 1. LOCKED ART DIRECTION & TECHNICAL STANDARDS (MANDATORY)

### Visual Style & Color Palette
Stylized, vibrant, chunky cartoon-premium **Imperial Chinese Hot Pot** look (clean silhouettes readable on mobile, rich warm lacquer & brass detail on PC):
- **Lacquer Red:** `#8B1E14` (bright accent `#B82A1C`, deep `#4E100A`)
- **Warm Cream / Marble:** `#FFF8EE` / `#F2E7D5`
- **Imperial Gold / Brass:** `#F5B841` (emissive highlight `#FFD873`)
- **Vibrant Green (Tycoon / Jade Accent):** `#4EE44E` / Jade `#2E8B57`
- **Bold Charcoal / Dark Wood Trim:** `#1E1514` / `#4A2B18`
- **Warm Lantern Glow:** `#FF8C24` (emissive)
- **Koi Pond / Glass Cyan Accent:** `#1A5F7A` / `#3FD8F5`

### Exact Roblox Studio & glTF Import Rules
1. **Scale:** Strictly **`1 Roblox stud = 0.28 meters`** (`STUD = 0.28`). Every target dimension below is given in **Roblox studs (`W × D × H`)**.
2. **Origin & Placement (`PivotTo` Ready):** For EVERY single exported `.glb`, bake all transforms (`Ctrl+A` Location/Rotation/Scale) and shift vertices so the **bounding-box base center `(cx, cy, min_z)` sits strictly at `(0.0, 0.0, 0.0)`** (`< 0.01` stud tolerance). Grounded models must rest flush at `Z = 0` (`Y = 0` after glTF Y-up export). Wall-mounted/ceiling-mounted pieces (`Arch_WallLanternSconce`, `Arch_ImperialChandelier`, `Arch_NeonStorefrontSign`, `Arch_OperaWallBanner`) still rest cleanly at `min_z = 0` centered in X/Y for studio preview & clean snapping.
3. **Geometry Hygiene:** Watertight manifold geometry (`0` open edges, `0` inverted/inside-out normals, `0` floating disconnected sub-parts — connect every hood, rail, tassel, post, and ornament solidly!). Join all sub-parts of one asset into a single mesh object per `.glb` (or clean parented meshes) with `export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`.
4. **Hard Roblox Per-Mesh Cap:** **EVERY single mesh object MUST stay strictly `< 20,000` triangles**, even at `H` (High PC) LOD!

---

## 2. MANDATORY 4-LOD PERFORMANCE SPECIFICATION (EVERY ASSET)

For **EACH of the 22 assets**, build **4 genuinely distinct procedural LOD variants** (NOT lazy decimation — procedurally adjust cylinder segments, bevels, trim moldings, carved patterns, tassels, and secondary props per tier!):

| Suffix | Tier Name | Target Platform | Triangle Budget (Per Asset) | Procedural Detail Level |
| :--- | :--- | :--- | :---: | :--- |
| `_VL` | **Very Low** | Ultra-Low Mobile / Low-FX / Far LOD | `80 – 350` tris | Crisp recognizable silhouette, 6–8 seg cylinders, 0 bevels, flat trims, minimal sub-parts |
| `_L` | **Low** | Standard Mobile / Tablet | `350 – 1,100` tris | 10–12 seg curves, primary moldings, basic frames/handles, clean color blocking |
| `_M` | **Medium** | Desktop Default / High-End Mobile | `1,100 – 3,800` tris | 16–20 seg curves, edge bevels, layered trims, recessed panels, ornaments, light props |
| `_H` | **High** | Ultra PC Showcase | `3,800 – 14,000` tris *(strictly < 20K)* | 24–32 seg smooth curves, multi-step bevels, carved latticework, braided tassels, relief motifs, sculpted details |

**Strict monotonic rule:** For every single asset, `tris(_VL) < tris(_L) < tris(_M) < tris(_H) < 20,000`.

---

## 3. YOUR 22 INDIVIDUAL ASSETS TO BUILD (BATCH A)

| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 1 | `Carpet_HallRunner` | `6.0 × 14.0 × 0.15` | Imperial Lacquer Red hallway runner carpet with Imperial Gold Greek-key border and corner tassels (`M`/`H` add braided fringe & layered inner gold piping). |
| 2 | `Carpet_VIPRoundRug` | `10.0 × 10.0 × 0.15` | Circular VIP room medallion rug: deep crimson base, concentric gold rings, central cloud/lotus motif (`H` adds relief medallion border & fringe). |
| 3 | `Carpet_BanquetDragonRug` | `15.5 × 15.5 × 0.18` | Grand Zone 2 Lazy Susan Banquet circular carpet: royal lacquer red, octagonal gold filigree trim, stylized gold dragon-coil emblem rings. |
| 4 | `Screen_CarvedPrivacyShield` | `8.4 × 1.2 × 6.8` | 4-panel hinged Chinese folding privacy screen/shield: dark lacquer wood frame, warm translucent rice-paper panels, gold diamond latticework (`M`/`H` add brass corner hinges & carved fretwork). |
| 5 | `Screen_FrostedLatticeDivider` | `7.5 × 0.9 × 6.5` | Standing Zone 1B/2 booth partition shield: solid red wood plinth base, circular moon-gate cutout in frosted amber glass, gold lattice mullions. |
| 6 | `Elev_ShaftTower` | `7.5 × 7.5 × 29.0` | Open-cutaway vertical Gold Lantern Express Elevator shaft frame spanning Floors 1–3 (`Y = 0..29` studs): 4 gold-trimmed red corner columns, glass side panels, glowing floor rings at `Y=14` and `Y=28`. |
| 7 | `Elev_SlidingDoors` | `5.2 × 0.8 × 7.6` | Ornate twin elevator landing doors framed in lacquer red & brass with circular imperial gold medallion split down the center seam + floor indicator arch above. |
| 8 | `Elev_GoldLanternCab` | `6.4 × 6.4 × 9.5` | Rideable Gold Lantern Express Elevator cab: open front entry, red-and-gold lattice cage walls, glowing lantern ceiling dome, upturned pagoda cap with gold finial. |
| 9 | `Arch_WallSolidPanel` | `12.0 × 1.0 × 13.5` | Modular interior/exterior restaurant wall panel: stone wainscoting base, warm cream plaster mid-section, lacquer red top frieze beam with gold trim. |
| 10 | `Arch_WallWindowPanel` | `12.0 × 1.0 × 13.5` | Matching modular wall panel featuring a large round Chinese moon-window or arched lattice window with warm glowing amber glass and wooden lattice grid. |
| 11 | `Arch_WallMoonGateArch` | `12.0 × 1.4 × 13.5` | Modular grand circular Chinese Moon-Gate doorway partition separating dining zones, framed in carved lacquer red timber and gold keystones. |
| 12 | `Arch_MezzanineRailing` | `10.0 × 0.8 × 3.4` | Modular Zone 2 open-cutaway balcony guardrail: dark wood posts with gold lotus finials, red top/bottom rails, geometric Chinese fretwork balusters. |
| 13 | `Arch_ImperialColumn` | `2.0 × 2.0 × 13.5` | Load-bearing restaurant pillar: carved stone plinth base, glossy lacquer red cylindrical shaft, ornate bracketed *dougong* gold/red capital at top. |
| 14 | `Arch_GrandStaircase` | `7.0 × 16.0 × 14.0` | Decorative sweeping red-carpeted interior staircase bridging Floor 1 to Floor 2 (`14` studs rise) with brass stair rods and lacquered side banisters. |
| 15 | `Light_ImperialChandelier` | `5.8 × 5.8 × 4.6` | Hanging grand dining hall chandelier: central gold lotus ring suspending 6 glowing warm-amber silk lanterns with red silk tassels below. |
| 16 | `Light_WallLanternSconce` | `1.8 × 2.2 × 3.2` | Wall-mounted carved dragon-scroll bracket holding a glowing oval red-and-gold Chinese paper lantern with hanging tassel. |
| 17 | `Decor_NeonStorefrontSign` | `14.0 × 1.4 × 4.2` | Exterior restaurant entrance signboard: lacquered wooden plaque with upturned eaves, glowing gold frame, and bold 3D embossed hot-pot cauldron emblem + glowing border bars. |
| 18 | `Decor_OperaWallBanner` | `3.2 × 0.4 × 7.5` | Hanging vertical crimson-and-gold silk scroll banner with wooden top/bottom dowel rods, gold cloud motif, and braided fringe tassels. |
| 19 | `Decor_GuardianFuLion` | `3.0 × 4.2 × 4.8` | Stylized chunky stone-and-gold Imperial Guardian Lion statue on a carved rectangular pedestal (flanks restaurant entrances & Zone 3 Presidential Suite). |
| 20 | `Roof_KoiPondBasin` | `14.0 × 10.0 × 1.8` | Zone 3 Rooftop Sky Garden stone-rimmed Koi Pond: stepped stone coping, turquoise water plane, lily pads, lotus blossoms, and 5 stylized orange/white swimming koi fish (`M`/`H` add rocks & lantern). |
| 21 | `Roof_ArchedKoiBridge` | `12.0 × 4.2 × 3.6` | Curved vermilion-red wooden garden footbridge spanning the Koi Pond with arched side railings and gold post caps. |
| 22 | `Roof_PagodaGazebo` | `13.5 × 13.5 × 11.5` | Zone 3 Rooftop dining pavilion: raised stone platform, 4 red corner pillars, latticed frieze, and sweeping concave upturned curved Chinese pagoda roof with golden lotus finial. |

---

## 4. REQUIRED OUTPUTS, FOLDER LAYOUT & 1920×1080 RENDER SPEC

Write modular Blender Python scripts (e.g., `build_batch_a.py` + `render_lod_sheets.py`) and output:
1. **88 `.glb` files** under `exports/batch_a/`:
   - `<AssetID>_VL.glb`, `<AssetID>_L.glb`, `<AssetID>_M.glb`, `<AssetID>_H.glb` for all 22 assets.
2. **Machine-readable `exports/batch_a/manifest.json`** containing for every asset & LOD:
   - `asset_id`, `lod` (`VL`/`L`/`M`/`H`), `file`, `triangles`, `vertices`, `mesh_count`, `size_studs` (`[W, D, H]`), `origin_offset_studs` (must be `<= 0.01`), `open_edges` (must be `0`), `passes_roblox_20k_cap` (`true`).
3. **22 Full HD 1920×1080 PNG comparison renders** under `renders/batch_a/<AssetID>_4LOD_1080p.png`:
   - **Exact resolution: `1920 × 1080` pixels** per asset!
   - Show all **4 LOD versions side-by-side (`VL | L | M | H`)** in one crisp studio composition:
     - Top 60% row: Lit 3/4 isometric studio renders of `VL`, `L`, `M`, `H` side-by-side on a clean warm-charcoal backdrop (`#1A1312`) with matching camera framing.
     - Bottom 30% row: Wireframe-overlay renders of `VL`, `L`, `M`, `H` directly beneath each solid view so polygon density progression is immediately visible!
     - Crisp header bar (`#8B1E14` + `#F5B841` accent) with Asset ID & dimensions in Roblox studs, and per-column badges showing `VL / L / M / H` + exact triangle count (`e.g. 210 tris | 780 tris | 2,450 tris | 8,920 tris`).
4. **Automated Audit Pass:** Before finishing, run a verification check confirming: `88` GLBs exist and re-import cleanly, `0` meshes `>= 20,000` tris, `0` open edges, strict monotonic `VL < L < M < H` tri counts, `origin_offset_studs <= 0.01`, and all `22` PNGs are exact `1920×1080`.
