# PROMPT FOR AI #3 — Batch C: 5 Hot Pot Vessels, Hero Dish Platters, Table Props, Crates & Tycoon Pads (4 LODs Each)

> **Usage:** Copy everything below the horizontal rule and paste it directly to **AI #3**. It is **100% self-contained** — AI #3 does NOT need repository access (the public GitHub link is included only as optional reference).

---

## ROLE & MISSION

Act as a **Senior 3D Technical Artist & Blender Python (`bpy`) Pipeline Engineer** building modular Roblox 3D assets for **Imperial Hot Pot Tycoon (v1.0)**.

Your mission is to procedurally model, audit, export, and render **Batch C (18 individual standalone hero vessels, gourmet dish platters, interactive table/service props, supply crates, and glowing tycoon pads)** in **Blender 4.0+ Python (`bpy`)**, generating **4 distinct performance LOD versions (`VL`, `L`, `M`, `H`) for EVERY model**, exporting clean `.glb` files + `manifest.json`, and rendering a **1920×1080 (Full HD 1080p) side-by-side 4-LOD comparison PNG for every single model**.

*(Optional reference repository if you have web access: `https://github.com/yuletan/Hot-Pot` — everything required is specified completely below, so do NOT depend on fetching external files.)*

---

## 1. LOCKED ART DIRECTION & TECHNICAL STANDARDS (MANDATORY)

### Visual Style & Color Palette
Stylized, ultra-appetizing, chunky cartoon-premium **Imperial Chinese Hot Pot** look:
- **Lacquer Red:** `#8B1E14` (bright accent `#B82A1C`)
- **Warm Cream / Bone Broth:** `#FFF8EE` / `#F7E8C8`
- **Spicy Sichuan Mala Red Broth:** `#C82012` (glossy chili-oil surface, roughness `0.15`)
- **Tomato Orange Broth / Mushroom Brown Broth:** `#E55824` / `#7A4E2D`
- **Imperial Gold / Brass:** `#F5B841` (glow highlight `#FFD873`)
- **Vibrant Green (Tycoon Pad / Cash / Scallions):** `#4EE44E`
- **Bold Charcoal:** `#1E1514`
- **Customer-Mode Cyan (`[DINE HERE!]`):** `#3FD8F5`
- **Plush Bear Fur / Golden Butter Bear:** `#B87B4B` / `#F2B830`

### Exact Roblox Studio & glTF Import Rules
1. **Scale:** Strictly **`1 Roblox stud = 0.28 meters`** (`STUD = 0.28`). Target dimensions below are in **Roblox studs (`W × D × H`)**.
2. **Origin & Placement (`PivotTo` Ready):** For EVERY exported `.glb`, bake all transforms (`Ctrl+A`) and shift vertices so the **bounding-box base center `(cx, cy, min_z)` sits strictly at `(0.0, 0.0, 0.0)`** (`< 0.01` stud tolerance), resting flush at `Z = 0` (`Y = 0` after glTF Y-up export).
3. **Hot Pot Visibility Rule (CRITICAL):** NEVER occlude broth with opaque rims or roofs! Broth surfaces must sit cleanly visible inside a recessed pot wall, with dividers rising crisply above the broth surface so players immediately recognize Single vs. Yin-Yang vs. Quad vs. 9-Grid vs. Royal Dragon from a 3/4 isometric camera!
4. **Geometry Hygiene:** Watertight manifold geometry (`0` open edges, `0` inverted normals, `0` floating sub-parts). Export with `export_yup=True`, `export_apply=True`, `export_materials='EXPORT'`.
5. **Hard Roblox Per-Mesh Cap:** **EVERY mesh object MUST stay strictly `< 20,000` triangles**, even at `H` (High PC) LOD!

---

## 2. MANDATORY 4-LOD PERFORMANCE SPECIFICATION (EVERY ASSET)

Build **4 genuinely distinct procedural LOD variants** per asset (procedurally scaling curve smoothness, garnish count, dragon/bear sculpting, tableware detail, and bevels — NO blind decimation):

| Suffix | Tier Name | Target Platform | Triangle Budget (Per Asset) | Procedural Detail Level |
| :--- | :--- | :--- | :---: | :--- |
| `_VL` | **Very Low** | Ultra-Low Mobile / Low-FX / Far LOD | `80 – 350` tris | Iconic silhouette, 8-seg circles, 0 bevels, bold broth color blocking |
| `_L` | **Low** | Standard Mobile / Tablet | `350 – 1,100` tris | 12–14 seg curves, crisp handles/dividers, primary garnishes/ribbons |
| `_M` | **Medium** | Desktop Default / High-End Mobile | `1,100 – 3,800` tris | 18–24 seg smooth bowls, beveled rims, floating chili/scallions/jujubes, cute facial features |
| `_H` | **High** | Ultra PC Showcase | `3,800 – 14,000` tris *(strictly < 20K)* | 32-seg sculpted curves, curled dragon horns/scales, layered Wagyu petals, smooth frosted drips, detailed cutlery/bottles |

**Strict monotonic rule:** For every single asset, `tris(_VL) < tris(_L) < tris(_M) < tris(_H) < 20,000`.

---

## 3. YOUR 18 INDIVIDUAL ASSETS TO BUILD (BATCH C)

### Group 1 — All 5 Hot Pot Vessels (Customer-Weighted Rarity Tiers)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 1 | `Pot_01_Single` | `3.8 × 3.2 × 1.6` | **Tier 1 Common (1×):** Brushed stainless-steel round single pot with charcoal side handles, recessed golden-cream clear bone broth, green scallion rings, red jujube & goji berries. |
| 2 | `Pot_02_YinYang` | `4.2 × 3.5 × 1.7` | **Tier 2 Rare (2.5×):** Copper & brass Yin-Yang dual pot with a crisp curved **S-shaped stainless divider** cleanly separating **glowing spicy Mala red broth** (with red chili pods) on one side and **creamy white bone broth** (with scallions & mushrooms) on the other. |
| 3 | `Pot_03_QuadGrid` | `4.4 × 4.4 × 1.8` | **Tier 3 Epic (6×):** Rounded-square bronze & gold 4-flavor pot with crisp cross `+` steel divider showing 4 distinct vividly colored broths: **Mala Red, Tomato Orange, Savory Mushroom Brown, Golden Bone Cream**. |
| 4 | `Pot_04_NineGridButterBear` | `4.6 × 4.6 × 2.8` | **Tier 4 Legendary (18×):** Chongqing crimson-and-gold copper pot with a raised `#` 9-grid brass lattice over bubbling Mala red broth, featuring an adorable **Melting Golden-Orange Tallow Butter Bear** sitting in the center square! |
| 5 | `Pot_05_RoyalDragonBanquet` | `6.0 × 5.2 × 4.4` | **Tier 5 Mythic (50×):** Grand Imperial Gold circular banquet cauldron on a ruby-jeweled pedestal, **wide open visible Mala + Golden Fish Maw broth** in concentric gold rings, flanked by **twin sculpted golden Imperial Dragons** curving gracefully over the rim toward a glowing flaming Dragon Pearl (NO broth-blocking roof!). |

### Group 2 — Hero Plated Dish Props (3 Showpiece Table Platters)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 6 | `Dish_WagyuBeefRose` | `2.6 × 2.6 × 1.2` | Chef Lv 7 Legendary showpiece: black lacquer slate plate topped with layered marbled red-and-cream **A5 Wagyu beef rose petals** garnished with gold leaf & green shiso. |
| 7 | `Dish_KingCrabPlatter` | `3.2 × 2.4 × 1.3` | Chef Lv 8 Legendary showpiece: crushed-ice porcelain platter heaped with bright crimson-and-white **King Crab legs**, lemon wedges, and dipping bowl. |
| 8 | `Dish_ImperialDragonTower` | `3.0 × 3.0 × 3.8` | Chef Lv 10 Mythic showpiece: 3-tier golden ornate banquet tower stacked with lobster, scallops, marbled wagyu, and dry-ice cloud base. |

### Group 3 — Interactive Table Perks, Service Props, Crates & Tycoon Pads (10 Pieces)
| # | Exact Asset ID | Target Size (Studs `W × D × H`) | Visual & Functional Description |
| :-: | :--- | :---: | :--- |
| 9 | `Prop_CondimentSet` | `3.8 × 2.4 × 1.9` | Wooden table tray holding soy & vinegar glass bottles, 3 colorful dipping sauce bowls, a red chopstick holder with wooden chopsticks, and a brass broth refill teapot. |
| 10 | `Prop_RollingCart` | `3.8 × 2.4 × 4.0` | 3-tier luxury lacquer-red & brass dim-sum/hot-pot serving trolley on 4 connected caster wheels, push handle solidly attached to rear posts, topped with a silver cloche dome & small food plates. |
| 11 | `Prop_DeliveryRobot` | `2.8 × 2.8 × 6.2` | Autonomous Haidilao-style cat-ear delivery robot: white rounded chassis, glowing cyan LED ring base, 3 illuminated serving trays carrying hot-pot plates, cute dark-screen face with glowing green/cyan happy eyes, and golden cat ears. |
| 12 | `Prop_CompanionBearPlushie` | `2.8 × 2.5 × 3.8` | Haidilao solo-diner companion plush teddy bear seated upright with soft rounded paws, cream muzzle & belly, glossy dark eyes, and a big lacquer-red bowtie with gold center knot. |
| 13 | `Prop_BirthdayCake` | `3.6 × 3.6 × 3.8` | Festive 2–3 tier Birthday Swarm cake (`1.5×` Viral Hype) on a golden pedestal with cream icing, red berry drips, gold pearls, and glowing sparkler candles on top. |
| 14 | `Prop_SupplyCrate_Std` | `3.4 × 3.4 × 3.2` | Wooden rear-dock ingredient supply crate resting on a slatted timber pallet with reinforced diagonal corner braces, red imperial cargo straps, and a front shipping manifest plaque. |
| 15 | `Prop_SupplyCrate_Gold2x` | `3.4 × 3.4 × 3.8` | Periodic glowing Golden Parcel (`2×` optional manual supply burst): shimmering gold-and-charcoal reinforced crate with red satin ribbon + festive top bow AND bold **3D embossed `"2X"` badges** on both front and back faces! |
| 16 | `Prop_CashStackBundle` | `2.2 × 1.4 × 0.9` | Chunky bound bundle of bright vibrant-green (`#4EE44E`) tycoon cash bills wrapped in a gold paper band (for Collect Cash Pad visual piling). |
| 17 | `Pad_GreenTycoonBase` | `4.8 × 4.8 × 0.45` | Sleek beveled dark-charcoal & gold floor frame containing a glowing Vibrant Green (`#4EE44E`) neon step-plate for sequential restaurant unlock pads. |
| 18 | `Pad_DineHerePedestal` | `3.6 × 5.2 × 5.6` | Street-side `[DINE HERE!]` Customer Mode entry pad: glowing cyan (`#3FD8F5`) step plate backed by an ornate mini red-and-gold menu podium with hanging red mini-lanterns. |

---

## 4. REQUIRED OUTPUTS, FOLDER LAYOUT & 1920×1080 RENDER SPEC

Write modular Blender Python scripts (e.g., `build_batch_c.py` + `render_lod_sheets.py`) and output:
1. **72 `.glb` files** under `exports/batch_c/`:
   - `<AssetID>_VL.glb`, `<AssetID>_L.glb`, `<AssetID>_M.glb`, `<AssetID>_H.glb` for all 18 assets.
2. **Machine-readable `exports/batch_c/manifest.json`** listing for every asset & LOD:
   - `asset_id`, `lod`, `file`, `triangles`, `vertices`, `mesh_count`, `size_studs` (`[W, D, H]`), `origin_offset_studs` (`<= 0.01`), `open_edges` (`0`), `passes_roblox_20k_cap` (`true`).
3. **18 Full HD 1920×1080 PNG comparison renders** under `renders/batch_c/<AssetID>_4LOD_1080p.png`:
   - **Exact resolution: `1920 × 1080` pixels** per asset!
   - Side-by-side 4-column layout (`VL | L | M | H`):
     - Top row: Lit 3/4 isometric Cycles studio renders of `VL`, `L`, `M`, `H` with identical framing (ensure all 5 Hot Pot Vessels clearly show their broth interiors!).
     - Bottom row: Wireframe-overlay renders of `VL`, `L`, `M`, `H` directly beneath each solid render.
     - Header bar (`#8B1E14` + `#F5B841`) with Asset ID & stud dimensions + per-LOD triangle count badges.
4. **Automated Audit Pass:** Verify all `72` GLBs re-import cleanly, `0` meshes `>= 20,000` tris, `0` open edges, strict `VL < L < M < H` triangle progression, `origin_offset_studs <= 0.01`, and all `18` PNGs are exact `1920×1080`.
