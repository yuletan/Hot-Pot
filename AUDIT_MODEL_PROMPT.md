# AUDIT_MODEL_PROMPT.md — Final Audit AI Handoff Brief (v1.0)

> **How to Use This File:** Copy and paste the entire section below (**"PROMPT TO PASTE TO THE AUDIT AI"**) directly to the external Audit AI alongside `imperial_hot_pot_tycoon_gdd.pdf`. Point it to the GitHub repository **`https://github.com/yuletan/Hot-Pot`** (branch `main`). Every single image (collages, full-map 480p renders, UI icon contact sheets, individual PNGs, and per-batch renders) and all 336 `.glb` models are committed on GitHub.

---

## PROMPT TO PASTE TO THE AUDIT AI

You are acting as an **Independent Senior Roblox Systems Auditor, Luau Security Engineer, Economy Balancer, Spatial Level Designer, and 3D Technical Artist (glTF / Blender)**.

Your job is to **audit the complete, finalized Imperial Hot Pot Tycoon (Roblox v1.0) repository** at **`https://github.com/yuletan/Hot-Pot`** (branch **`main`**) against:
1. The attached baseline **`imperial_hot_pot_tycoon_gdd.pdf`**
2. The **Approved Spec Deltas in Section 2 below** (where a Spec Delta differs from the PDF, the **Spec Delta takes precedence** — do **NOT** flag approved deltas as bugs or errors!).

First, clone/pull `https://github.com/yuletan/Hot-Pot` (`main`), read `PROJECT_STATE.md`, and **extract and visually inspect ALL committed images listed in Section 4 directly from the repository** before writing your audit report.

---

### 1. What This Project Is About (Complete v1.0 Summary)

**Imperial Hot Pot Tycoon (v1.0)** is a cross-play (PC & Mobile) Roblox tycoon built with **Rojo v7 + strict Luau**, **70 AI-generated raster UI icons** (`512×512` transparent RGBA PNGs with thick `#1E1514` black sticker outlines), and an **84-asset, 4-LOD (`VL / L / M / H`) modular 3D library** (**336 `.glb` files** across Batches A–E, replacing all early prototype single-LOD models).

#### Core World & Gameplay Loop
- **6-Plot Night-Market Street (`320 × 230` studs, Batch E `Map_NightMarket`):**
  - 3 West plots (`X = -41`, yaw `180°`) and 3 East plots (`X = +41`, yaw `0°`) at `Z = -64, 0, +64`; each empty plot pad is `48 × 52` studs flat at `Y = 0`. Spawn Plaza is `(0, 0, -18)`.
  - Flanking 4-lane rear logistics corridor aligned 1:1 with `world_manifest.json`: **Service Road** (`Lv 1–7`, `X = ±74, Y = 0`), **Canal & Cargo Pier** (`Lv 8–10`, `X = ±104.5, Y = -2.2`), **Cliff Airfield** (`Lv 11–12`, `X = ±128.75, Y = 10`), and **Orbital Beam Pad** (`Lv 13`, `X = ±149.6, Y = 14.09..28`).
- **3-Floor Sequential Green-Pad Expansion (Modular Piece-by-Piece Assembly — 179 pieces/maxed plot):**
  - **Zone 1A (Ground Starter):** Moon-gate storefront + neon sign (`YawDeg = -90` outward), Guardian Fu Lions, Unified Level 1 Cashier Counter + Collect Cash Pad, 4 Starter Tables with radial stools/chairs, Starter Kitchen Pass, Rear Parcel Dock. Spawns Casual Diners (`Lv 1–5`).
  - **Zone 1B (Ground Main):** Plush Red Velvet Booths (`1.5×`) + privacy shield, Waiting Lounge & Nail Salon (`+15%` tips & faster seating), DIY Sauce Mixing Bar, Sichuan Bian Lian Opera Stage, **AFK Intake Conveyor Belt**, Delivery Robot Dock (`+20%` service speed). Spawns Foodies/Groups (`Lv 6–15`).
  - **Zone 2 (Open-Cutaway Mezzanine):** Private VIP Round Suite (`4×`), Spinning Lazy Susan Family Banquet (`12×`), Tea Lounge, Grand Staircase, **Gold Lantern Express Elevator** (front-north corner `(-17.5, y, 19.5)`, `0.5s` shimmer teleport to L1 Cashier for guests + player-usable floor transport). Spawns VIPs/Critics/Families (`Lv 16–30`).
  - **Zone 3 (Rooftop Sky Garden):** Koi Pond Basin + Arched Koi Bridge, 2 Sky Terrace Stone Tables (`25×`), **Imperial Dragon Presidential Suite (`60×`)** under green-tiled Pagoda Gazebo. Spawns Tycoons/Celebrities (`Lv 31–50+`).
- **Cash-Only Economy (`$`) — Zero Gems, Zero Rebirth in v1.0:**
  - `TablePayout = BaseDishValue(ChefUnlock) × MasteryMult × PotRarityMult × SupplierTierMult × RoomMult × CustomerLvMult × ActiveBuffs`
  - Room multipliers: Normal `1×`, Booth `1.5×`, VIP `4×`, Banquet `12×`, Rooftop `25×`, Presidential `60×`.
  - `CustomerLvMult = 1 + (CustomerLv - 1) × 0.15`; 5-Star Mastery: `25 (+15%)`, `150 (+35%)`, `750 (+75%)`, `3,000 (+150%)`, `10,000 (+300%)`.
- **13-Tier Suppliers (10× Visible Supply Quantities) + Automatic 5-to-1 Cascading Merging:**
  - Visible supply drops scale 10× per tier (`+10` → `+10T`). Free starter Lv 1 Walker prevents supply-starvation soft-locks.
  - **Zero Merge UI / Merge button:** Owning 5 identical Suppliers or Staff automatically cascades `5 → 1` server-side with golden toast notification.
  - **4 Zone Checkpoint Spawners** prevent exponential walls (`1.12×` flattened curve, persisted `SpawnerPurchaseCounts`, capped at 30 steps).
- **Chef-Unlocked Food Index (31 Dishes) & 5 Hot Pot Vessels:**
  - Locked dishes show `???` silhouettes until highest Cook hits `Lv 1–10`. Customer Level rolls both dish rarity and pot (`Single 1×`, `Yin-Yang 2.5×`, `Quad-Grid 6×`, `9-Grid Chongqing w/ Butter Bear 18×`, `Royal Dragon Banquet 50×`). Zero manual pot upgrades.
- **100% Stall-Free AFK Dining + Optional Active Perks:**
  - Tables always cook, eat, pay at Level 1 Cashier, and clear automatically.
  - Optional glowing prompts (`Foam Skim`, `Broth Refill`, `Boil-Over Save`, `Companion Bear Plushie`, `Birthday Swarm 1.5×`, `Noodle Dance QTE`, `DIY Sauce Bar`) grant instant tip bursts; Managers (`Lv 2+`) passively harvest `15%–60%` while AFK.
  - Bian Lian Stage Show: `90s` cooldown contextual button (`+200%` Hype, `+50%` room-wide tips for `25s`).
- **Decoupled Playable Customer Mode (`[DINE HERE!]`):**
  - Strictly read-only against host plot tables (cannot dine on own plot). Server-timed `7-Up, 8-Down` dip scoring, Spice Tolerance Meter + Sour Plum/Ice Jelly cool-downs + server-wide Spice Challenge Leaderboard, explicit `EXIT` button, and `NaN`-safe `1–5` Star Peer Reviews with daily tip caps.
- **Strict Minimalist Cross-Play HUD & 4 Budget Gamepasses ONLY:**
  - No bottom hotbar, no Merge UI/button, **exact 3 left-rail buttons** (`Index`, `Shop`, `More`), `CoreUISafeInsets` + responsive `UIScale` (floor `0.85` keeping `>= 52.7px` mobile touch targets).
  - 4 Gamepasses ONLY: `Fast Walk (39 R$)`, `Auto-Collect (49 R$)`, `2x Cash (89 R$)`, `VIP (129 R$)`. Zero Auto-Merge pass.
- **7-Experiment 2-Layer Mutual-Exclusion A/B Suite & AI-Ready Telemetry:**
  - Every player enrolls in **strictly 2 non-conflicting experiments** (`1` from `L1_Exclusive`: `EXP-01/02/03/07` + `1` from `L2_Orthogonal`: `EXP-04/05/06`); non-enrolled tests stay Control.
  - Server-only `AnalyticsService` calls using compact `CustomField01..03` enums (48 total combinations `<< 8,000`), plus `TelemetryAggregator.luau` JSON cohort reports with periodic `300s` flush.

---

### 2. Mandatory Approved Spec Deltas vs. Original GDD PDF (DO NOT FLAG AS ERRORS!)

| # | Area | Original GDD PDF | Approved New Rule in `main` (Enforce This) |
| :-: | :--- | :--- | :--- |
| 1 | **UI Outline & Accent Colors** | Charcoal `#211716` | Bold Charcoal `#1E1514` (`2–3px` outlines) + Vibrant Green `#4EE44E` |
| 2 | **UI Icon Pipeline (Zero SVGs)** | Vector/raster pipelines | **ZERO SVGs.** All 70 icons are AI-generated raster PNGs (`512×512` transparent RGBA) with thick continuous `#1E1514` black sticker outlines (`assets/icons/png/*.png`). |
| 3 | **Food Index Dish Count (`>= 3` per Chef Lv)** | 29 dishes (Lv 9 & 10 had 2 each; mockup said `24/36`) | **31 dishes total (`>= 3` at every Chef Lv 1–10):** Lv 1 (`4`), Lv 2–8 (`3` each), Lv 9 (`+Royal Geoduck Sashimi = 3`), Lv 10 (`+Golden Phoenix Truffle Platter = 3`). |
| 4 | **84-Asset 4-LOD Modular Library (Legacy Removed)** | Single-LOD grouped models | ALL old prototype models/scripts/renders (`assets/exports/`, `assets/blender_scripts/`, `assets/renders/`, `tools/model_viewer.html`) were **intentionally deleted** and replaced by **84 modular 4-LOD (`VL / L / M / H`) models** (`assets/ai_batches/batch_a..batch_e/`, **336 `.glb`s**) wired piece-by-piece via `AssetCatalog.luau` & `PadConfig.luau`. |
| 5 | **Late-Game Payout Compression** | Uncapped `SupplierTierMult` (`300,000×`) + `$85K` dishes pushed max bills past `2^53` | Compressed `FoodConfig.BaseValue` (`$15`–`$2,500`) & `SupplierConfig.ValueMult` (`1×`–`120×`, preserving exact 10× supply drops `10`–`10T`) so max buffed bills cap safely in **billions (`~$282B << 2^53`)**. |
| 6 | **`EXP-07_SupplyConsumption` + 2-Layer Mutual Exclusion** | 6 simultaneous experiments/player; flat `1` supply/serving | Added **`EXP-07_SupplyConsumption`** (A: Flat `1` vs. B: Room-Scaled `1 / 10 / 250 / 2.5K / 50K / 500K`) + **2-Layer Router** (strictly 2 active non-conflicting tests/player). |
| 7 | **EXP-03 (`EarlyMergeCost`)** | First 5 Walkers discounted 40% | `-20%` faster first 3 merges on Zone 1A checkpoint spawners. |
| 8 | **EXP-04 (`PerkFrequency`)** | 20s cadence (+75% tip) vs 45s (+100% tip) | High Cadence `1.5×` (`30s` vs `45s`). |
| 9 | **EXP-06 (`ShopPromptTiming`)** | Toast after 10 manual dock trips | Soft non-blocking prompt after Zone 1B Unlock. |
| 10 | **Missing PDF Figures** | PDF pp. 4, 6, 9, 11, 13 omitted embedded images | Derived from intact tables, captions, and working Figs 1.1–1.3 & 6.1–6.4. |
| 11 | **4-LOD Three.js Viewer** | Not in original PDF | `tools/lod_viewer.html` + `assets/ai_batches/catalog_4lod.json` replaces legacy viewer. |
| 12 | **Post-Audit Remediation Already Landed** | Earlier draft had B1/B2, C1–C4, H1–H7 issues | All 8 previous `tests/audit_repro.luau` bugs were fixed and verified `8/8 ok`. Please verify there are **no regressions or newly introduced exploits**. |

---

### 3. Complete Repository Map & Current Verification Baseline

- **Living State Doc:** `PROJECT_STATE.md`
- **Rojo Project & Built Place:** `default.project.json` → `build/ImperialHotPotTycoon.rbxl` (**`103 KB`**, Rojo 7.8.1)
- **Luau Files (`31` in `src/` + `2` in `tests/` = `33` total):**
  - `src/shared/`: `Types/ProfileTypes.luau`, `Net/Remotes.luau` (`33` remote entries: 19 C→S, 13 S→C, 1 RF), `Config/{AssetCatalog, EconomyConfig, SupplierConfig, StaffConfig, FoodConfig, PotConfig, PadConfig, GamepassConfig, ExperimentConfig}.luau`
  - `src/server/`: `init.server.luau` + 11 Services (`DataService`, `ExperimentService`, `TelemetryAggregator`, `MergeService`, `PlotService`, `TycoonPadService`, `SupplyChainService`, `DiningService`, `PerkActivityService`, `MonetizationService`, `CustomerModeService`)
  - `src/client/`: `init.client.luau` + 7 Controllers (`HUDController`, `ModalController`, `TutorialController`, `VisualFleetController`, `NPCAnimatorController`, `TableVFXController`, `CustomerModeUI`)
- **Automated Verification Suites (run these yourself!):**
  - `lune run tests/run_tests.luau` → baseline **17 / 17 PASS** (includes `AssetCatalog` 84-model monotonic 4-LOD tris & proof that **84/84** models are wired across configs/code)
  - `lune run tests/audit_repro.luau` → baseline **8 / 8 `ok`**
  - `rojo build default.project.json -o build/ImperialHotPotTycoon.rbxl` → clean exit code 0
- **3D Assets (`336` `.glb` files — 84 models × 4 LODs):**
  - `assets/ai_batches/batch_a/exports/batch_a/*.glb` (`22 × 4 = 88`) — Architecture, Carpets, Screens, Elevator, Lighting, Decor, Rooftop Koi Garden
  - `assets/ai_batches/batch_b/exports/batch_b/*.glb` (`20 × 4 = 80`) — Tables, Separate Chairs/Stools/Booths, Functional Stations
  - `assets/ai_batches/batch_c/exports/batch_c/*.glb` (`18 × 4 = 72`) — 5 Hot Pot Vessels, 3 Hero Dishes, 2 Pads, 8 Props
  - `assets/ai_batches/batch_d/exports/batch_d/*.glb` (`23 × 4 = 92`) — 13 Supplier Vehicles, 4 Skinned Staff Rigs, 6 Rank Accessories
  - `assets/ai_batches/batch_e/exports/batch_e/Map_NightMarket_{VL,L,M,H}.glb` + `world_manifest.json` (`1 × 4 = 4`)
  - Unified catalog: `assets/ai_batches/catalog_4lod.json`
- **4-LOD Viewer & Full-Map Render Script:**
  - `tools/lod_viewer.html` (interactive Three.js 4-LOD inspector; serve repo root locally with `python3 -m http.server 8080`)
  - `tools/render_full_map_480p.py` (assembles Batch E + Batches A–D verbatim from `PadConfig.luau` in headless Blender Cycles)

---

### 4. Committed Images on GitHub — EXTRACT & VISUALLY INSPECT ALL OF THESE!

All **177 PNGs** are committed directly on `main` in `yuletan/Hot-Pot`. Open and visually inspect them:

1. **8 Full Assembled 6-Plot World 480p Renders (`assets/renders_full_map/`):**
   - `full_map_480p_01_hero_street.png` — Night-Market Street Promenade hero view (verify outward-facing neon storefront signs, Fu Lions, moon-gate entrances, lantern garlands)
   - `full_map_480p_02_aerial_iso.png` — Full `320 × 230` world isometric overview (6 plots + 4 logistics lanes)
   - `full_map_480p_03_rear_logistics.png` — Rear Harbor-to-Cliff corridor (Road trucks, Canal ships, Airfield planes, Orbital spaceships)
   - `full_map_480p_04_maxed_plot_3q.png` — Maxed 3-floor Restaurant exterior (Plot 5)
   - `full_map_480p_05_floor1_cutaway.png` — Plot 5 Floor 1 interior cutaway (Cashier, Tables, Booths, Sauce Bar, Nail Salon, Bian Lian Stage, Kitchen, Conveyor, Robot, Staff)
   - `full_map_480p_06_floor2_cutaway.png` — Plot 5 Floor 2 Mezzanine cutaway (Elevator, Staircase, Tea Lounge, VIP Round Suite, Lazy Susan Banquet)
   - `full_map_480p_07_floor3_rooftop.png` — Plot 5 Floor 3 Rooftop Sky Garden (Koi Pond, Arched Bridge, Stone Tables, Presidential Pagoda Gazebo)
   - `full_map_480p_08_topdown_plan.png` — Top-down layout plan of all 6 plots & lanes
   - *(Note on preview-only artifacts: the soft translucent white puffs next to preview staff/rooftop in Shots 5 & 7 come strictly from `shadow_soft_size = 2.4m` inside `tools/render_full_map_480p.py`'s Blender Cycles point lights — those are NOT game meshes.)*

2. **11 × 480p Model Collages Covering ALL 84 Assets (`assets/collages_480p/`):**
   - `collage_480p_01_batch_a1.png`, `collage_480p_02_batch_a2.png`, `collage_480p_03_batch_a3.png` (Batch A — 22/22 models)
   - `collage_480p_04_batch_b1.png`, `collage_480p_05_batch_b2.png`, `collage_480p_06_batch_b3.png` (Batch B — 20/20 models)
   - `collage_480p_07_batch_c1.png`, `collage_480p_08_batch_c2.png` (Batch C — 18/18 models)
   - `collage_480p_09_batch_d1.png`, `collage_480p_10_batch_d2.png`, `collage_480p_11_batch_d3_and_map.png` (Batch D — 23/23 models + Batch E Night-Market Map)

3. **4 Approved UI Icon Contact Sheets + 70 Individual PNGs (`assets/icons/`):**
   - `assets/icons/contact_sheets/sheet_01_hud_nav_shop.png`
   - `assets/icons/contact_sheets/sheet_02_perks_activities_customer.png`
   - `assets/icons/contact_sheets/sheet_03_pots_dishes_lv1_5.png`
   - `assets/icons/contact_sheets/sheet_04_dishes_lv6_10.png`
   - Individual `512×512` transparent RGBA icons: `assets/icons/png/*.png`

4. **Per-Batch High-Res Reference Renders (`assets/ai_batches/`):**
   - `batch_a/renders/` (18 PNGs — 4 omitted individual sheets are included in `collage_480p_03_batch_a3.png`)
   - `batch_b/renders/` (20 PNGs), `batch_c/renders/` (18 PNGs), `batch_d/renders/` (23 PNGs)
   - `batch_e/renders/batch_e/` (4 × 1080p world map shots) + `batch_e/assets/nm_atlas.png`

---

### 5. Known Intentional Pre-Publish Placeholders (Do NOT Misjudge as Broken Code)

These 4 manual Creator Hub / Studio steps require the owner's Roblox account inside Studio and are **expected** to remain pending in the repo:
1. Importing chosen LOD `.glb` tiers from `assets/ai_batches/` into `ReplicatedStorage.ModelAssets` (until imported, `PlotService` / client controllers cleanly fall back to `AssetCatalog`-sized proxy parts).
2. Uploading the 70 approved PNG icons from `assets/icons/png/` and filling `IconAssetId` strings in `src/shared/Config/FoodConfig.luau`.
3. Creating the 4 budget Gamepasses (`39 / 49 / 89 / 129 R$`) on Creator Hub and replacing `RobloxPassId = 0` placeholders in `src/shared/Config/GamepassConfig.luau`.
4. Enabling *Studio Access to API Services* on a separate test place, running a live PC/Mobile Studio playtest, and publishing.

---

### 6. Your Audit Checklist & Expected Report

Produce a concise, prioritized Audit Report (`CRITICAL / HIGH / MEDIUM / LOW`) with exact file paths, line numbers, reproduction steps, and concrete fixes covering:
1. **Visual & Spatial Audit (from the committed images + `PadConfig.luau` + `PlotService.luau`):**
   - Verify orientation/facing, grounding, scale, clipping, and readability of every model in the 11 collages and 8 full-map 480p renders.
   - Check specifically whether `Station_CashierCounter`, `Station_BianLianStage`, `Station_DIYSauceBar`, `Station_IntakeConveyor`, `Decor_NeonStorefrontSign`, `Decor_GuardianFuLion`, `Pad_DineHerePedestal`, `Arch_GrandStaircase`, `Elev_SlidingDoors`, and all chairs/booths face the intended playable directions.
   - Check whether `NightMarketBaseFloor` (`166×2×230` invisible when `Map_NightMarket` is mounted) properly avoids covering the recessed Canals (`X = ±84.5..±109.5`).
   - Check all 336 `.glb` meshes programmatically (`< 20,000` tris/mesh, valid glTF binary headers, monotonic `VL < L < M < H`, grounded origins, zero NaN vertices).
2. **Code, Security, Economy & Regression Audit:**
   - Re-verify all **10 Roblox Engineering Traps** (Checkpoints, Zero-Humanoid/CFrame, Vehicle Cap `<= 10`, DataStore `UpdateAsync` lock + `BindToClose`, Server Authority + Distance/Debounce + NaN rejection, `AnalyticsService` string keys & `< 8,000` combinations, glTF/GLB import conventions, Read-Only Customer Mode, Zero Soft-Lock, Minimalist Cross-Play UI).
   - Check the new **`AssetCatalog.luau`** LOD fallback logic and **modular piece spawning** in `PlotService.luau` / `VisualFleetController.luau` / `NPCAnimatorController.luau` / `TableVFXController.luau` for any runtime bugs inside real Roblox Studio (e.g., `PrimaryPart` assumptions on imported glTF `Model`s, `PivotTo` orientation mismatches between Blender/glTF/Roblox, anchored/collision state on cloned parts, memory leaks when players leave plots or respawn vehicles/staff/table dishes, or `ClientStaffVisuals` / `ClientTableServiceVisuals` showing only local vs. all plots).
   - Run `lune run tests/run_tests.luau`, `lune run tests/audit_repro.luau`, Luau syntax compilation across all 33 files, and `rojo build default.project.json -o build/ImperialHotPotTycoon.rbxl`.
   - Flag any **genuine** remaining bug, exploit, Studio-runtime failure, visual flaw, or mismatch vs. the PDF + Section 2 Spec Deltas — and clearly distinguish verified passes from blockers!
