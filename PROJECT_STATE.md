# PROJECT_STATE.md — Imperial Hot Pot Tycoon (Roblox v1.0)

> **Living Handoff Document** — Read first in any fresh session. Updated after every completed step, approval gate, spec delta, or bug fix. Precedence: **User Overrides / Spec Deltas > Master Engineering Handoff Prompt > `imperial_hot_pot_tycoon_gdd.pdf`**.

---

## 1. Current Status & Active Gate

- **Active Phase:** **v2.2 `72 × 60` (`6 × 5` BAYS) FULL ROJO + LUAU INTEGRATION & REBALANCED F1/F2/F3 PACING COMPLETE — ALL CHECKS GREEN**
- **Completed:**
  - **APPROVAL GATE A (UI Icons) — APPROVED, LOCKED & PUSHED:** 70 real AI-generated raster transparent `512×512` PNG icons with thick `#1E1514` black sticker outlines (`0` SVGs; 31 dishes = `>= 3` dishes per Chef Lv 1–10).
  - **3D ASSET PIPELINE COMPLETE (`160` UNIQUE MODELS / `640` VERIFIED `.glb`s across v2 Base 102 + v2.1 Yu Garden 15 + v2.2 Interior/Water-Garden 43; `151` entries registered in `AssetCatalog.luau` incl. archived `Decor_GiantRoofKoiSculpture`):**
    - v2.1 Yu Garden Street Delta (`60` GLBs): `0` Hard / `0` Soft, `<=1024px` PBR, opaque 3D foliage, `0`-hit open `Env_Paifang` & `Env_RearWallGate_12`.
    - v2.2 Interior/Baojian/Pavilion/Water Garden (`172` GLBs across 3 packs): `172/172` PASS, hollowed wells (`1.995 / 1.845 / 1.695 / 1.745`), `flange_y0` round pots, split `LazySusan_Ring`, `Leaf_Left/Right`, `Door_Left/Right`, `0`-hit `Wall_Baojian_DoorBay_11` & `Garden_MoonGateWall`.
    - Phone Greybox test place built & uploaded (`ImperialHotPot_v22_PhoneGreybox.rbxlx`, Drive `1XKaTFsE3dhVWqZZh9bEkib-KTJP2-Cc6`, `40 KB`).
  - **v2.2 `72 × 60` FULL LUAU INTEGRATION & REBALANCED ECONOMY — ALL CHECKS GREEN (2026-12-25):**
    - **`AssetCatalog.luau`:** Expanded to **151** entries (`A:22, B:20, C:18, D:23, E:1, V2:9, V21:15, V22:43`) with exact verified M-LOD stud bounds, monotonic 4-LOD tris, `PivotNote`, and `Archived = true` on `Decor_GiantRoofKoiSculpture`.
    - **`PadConfig.luau`:** Upgraded to **`72 × 60`** (`6 × 5` exact `12`-stud bays), **46 sequential unlock pads** (`Orders 1..46` at exact `v22_layout.json` `(X, Z)` coords) + **16 repeatable checkpoint spawners** = **62 pads**, **100 seats** (`40` F1, `32` F2, `28` F3), locked **`10.0`-stud** `包厢` (`R1–R4`) & `水榭` Pavilion walls tagged for camera-hide, compacted `Cabinet_Beicantai` (`sx=0.55` at `Z = ±7.2`), recessed `_v2` tables & pots (`1.00 / 1.27 / 1.73`), and fixed Express Elevator at `(30, y, -23.5)`.
    - **Verified In-Game Pacing Curve (costly 5→1 merges + big milestone unlock walls `> next 3 pads`, simulated):**
      - Floor 1 (Pads 1–22): **`54.2 min`** active / **`58.2 min`** pure AFK (`< 1 hr`; Z1B wall `$42K` > `$18K/$28K/$38K`, F2 wall `$4.5M` > `$1.8M/$2.9M/$4.2M`).
      - Floor 2 (Pads 23–34): **`+2.67 hrs`** active / **`+2.87 hrs`** pure AFK (`2–3 hrs`; F3 wall `$18B` > `$6B/$10B/$15.5B`).
      - Floor 3 (Pads 35–46): **`+8.0+ hrs`** active / **`+8.7+ hrs`** pure AFK (`8+ hrs`, final Pavilion `$12.5T`, ~**3 days** casual w/ capped `4h/6h` offline bank + `+4h` VIP).
    - **Server & Client Wiring:** `PlotService` (unowned `Shell_PlotFront_12` hoarding, Yu Garden street dressing, non-collidable smart walls + invisible colliders, `Scale` support), `DiningService` (emits `PotScale` & `TableTopY`), **new `CameraZoneController.luau`** (Claude's 7 camera wall-hide rules w/ `0.8`-stud hysteresis, mobile full-hide, auto-open `Leaf_Left/Right` & `Door_Left/Right`, spinning `LazySusan_Ring`), `VisualFleetController` (Modified-B1 front road → `12`-stud alley → rear dock for `Veh_01..03`, `+24`-stud shifted rear lanes `±98/±128.5/±152.75/±173.6` for `Veh_04..13`, muted ambient traffic `3` Low / `6` High), `NPCAnimatorController` (recessed `flange_y0` pots, fixed Elevator checkout, **curbside taxi customer drop-offs** capped to 1/side), `TableVFXController`, and `init.client.luau`.
    - **Playtime Rewards & UI Visual System (2026-12-25):** Added `PlaytimeRewardConfig.luau`, `PlaytimeRewardService.luau`, `RequestClaimPlaytimeReward`, right-side HUD **Rewards** button (live timer + `CLAIM!` badge), and **Playtime Rewards** modal (8 daily tiers: Coins, `+35%/+50%` Speed Boost 5m, `2× Customers` 5m, `15m/30m` AFK Time-Skip scaled to `RollingCashPerMin`). Locked `Montserrat ExtraBold` + `BuilderSans SemiBold` `FontFace` pairing and staged 2 UI mockups (`assets/ui_references/`) + external AI prompt (`prompts/UI_AND_ANIMATION_HANDOFF.md`).
    - **Verification Results (2026-12-25):**
      - Pure Luau unit tests (`tests/run_tests.luau`): **20 / 20 PASS**.
      - Audit reproduction suite (`tests/audit_repro.luau`): **8 / 8 `ok`**.
      - Luau syntax compile check (`src/`): **34 / 34 compiled cleanly (`0` errors)**.
      - Rojo (`7.8.1`) build: **`build/ImperialHotPotTycoon.rbxl`**.
- **Blockers:** None — v2.2 codebase, Playtime Rewards, and UI references pushed to `origin/main`, ready for external UI animation polish and Roblox Studio asset import.
- **Exact Next Action:** Hand `prompts/UI_AND_ANIMATION_HANDOFF.md` + `assets/ui_references/*.jpg` to the UI AI for 3D depth & hover/spring polish, then open `build/ImperialHotPotTycoon.rbxl` in Roblox Studio to import `.glb` models into `ReplicatedStorage.ModelAssets` and upload Gate A PNG icons.

---

## 2. Spec Deltas vs. Original Prompt / GDD PDF

| Date | Area | Original GDD Rule | New Approved Rule | Reason |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-21 | UI Color Palette | Outline Charcoal `#211716` (GDD §6) | Bold Charcoal `#1E1514` (`2–3px` outlines) + Vibrant Green `#4EE44E` accent | Newer rule in Master Engineering Handoff (Gate A art direction) |
| 2026-12-21 | UI Icon Pipeline | Clean vector/raster pipelines | **No SVGs** — all 70 icons use real AI-generated raster artwork (`generate_image`) with thick continuous `#1E1514` black outer borders and 100% transparent PNG backgrounds | Explicit user override at Gate A review |
| 2026-12-21 | Food Index Dish Count (3+ per Chef Lv) | GDD §4 lists 29 dishes (Lv 9 & Lv 10 had only 2 each) | **31 dishes total (`>= 3` distinct dishes per Chef level Lv 1–10)**: Lv 1 (4), Lv 2–8 (3 each), Lv 9 (+`Royal Geoduck Sashimi` = 3), Lv 10 (+`Golden Phoenix Truffle Platter` = 3) | Explicit user request at Gate A approval |
| 2026-12-21 | EXP-03 (`EarlyMergeCost`) | Variant B: First 5 Walkers discounted 40% (GDD §8) | Variant B: `-20%` Faster First 3 Merges (Zone 1A checkpoint spawner curve) | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | EXP-04 (`PerkFrequency`) | Variant B: 20s cadence, +75% tip vs 45s, +100% tip (GDD §8) | Variant B: High Cadence `1.5×` (30s vs 45s) | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | EXP-06 (`ShopPromptTiming`) | Variant B: Toast for Auto-Collect after 10 manual dock trips (GDD §8) | Variant B: Soft Non-Blocking Prompt after Zone 1B Unlock | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-22 | Late-Game Payout Compression | Uncapped `SupplierTierMult` (`300,000×`) + `$85K` dishes pushed max bills past `2^53` when buffed | Compressed `FoodConfig.BaseValue` (`$15`–`$2,500`) & `SupplierConfig.ValueMult` (`1×`–`120×`, preserving exact 10× supply drops `10`–`10T`) so max buffed bills cap safely in **billions (`~$282B << 2^53`)** | User approved post-audit economy compression |
| 2026-12-22 | `EXP-07_SupplyConsumption` + 2-Layer Mutual Exclusion | 6 experiments ran simultaneously per player; flat `1` supply/serving | Added **`EXP-07_SupplyConsumption`** (A: Flat `1` vs. B: Room-Scaled `1/10/250/2.5K/50K/500K`) + **2-Layer Mutual-Exclusion Router**: every player enrolls in **strictly 2 non-conflicting experiments** (`1` from `L1_Exclusive`: EXP-01/02/03/07 + `1` from `L2_Orthogonal`: EXP-04/05/06); non-enrolled tests stay Control | User approved testing supply consumption and capping concurrency to 1–2 per player |
| 2026-12-23 | 5-AI Modular 4-LOD Asset Replacement | Single-LOD grouped scene models (`assets/exports/`) | Replaced ALL legacy 3D models/scripts with the **5-AI 84-Asset 4-LOD (`VL/L/M/H`) Modular Library** (`assets/ai_batches/batch_a..e`, 336 `.glb`s) assembled piece-by-piece in `PadConfig` + `PlotService` + client controllers via `AssetCatalog.luau` | User requested separate modular pieces, 4 performance LOD tiers, and removal of old prototype models |
| 2026-12-24 | v2 Visual Overhaul & 8-Batch Modular Greybox | v1.0 5-AI stylized street/interior (`assets/ai_batches/`, 84 models) | New **v2 Sichuan/Xiangxi/Shu Daxia/Koi Courtyard Greybox Masterplan** (`greybox_v2/`, **102 assets** across **8 small batches**, `340×260` world, `0` plot overlaps, 9 real-world ref photos) | User requested richer street & restaurant interior matching 9 real-world photos, split into tiny modeling-only batches |
| 2026-12-24 | Updated v2 4-LOD Policy | Capped `_H` tri budgets (`12K–15K` per asset) | **`_H` (PC / high-end laptop): NO total vertex or triangle limit** — split logical sub-meshes strictly **`≤ 19,500` tris each**. **`_VL` (Samsung Galaxy A10s / 2 GB RAM): 1 merged mesh**, `≤ 256×256` atlas, no normal/roughness maps | Explicit user override for maximum PC fidelity + Galaxy A10s mobile playability |
| 2026-12-24 | Pure-`.glb` Batch Delivery | v1.0 prompts requested 1080p PNG renders per model | **NO PNG preview renders required from Batch AIs** — deliver pure `<AssetId>_{VL,L,M,H}.glb` + manifest JSON ONLY | Explicit user override to keep external batch AI runs fast |
| 2026-12-25 | v2.1 Yu Garden Street, Shells & Modified-B1 Logistics | Bare empty plots, open Level 2 balconies, rear-only vehicles | Added **15 v2.1 assets (`60` GLBs)**: `Shell_PlotFront_12` hoarding on unowned plots, enclosed Yu Garden L2 facade, `Env_Road_20` one-way road + `Env_Paifang` + `Env_BollardRow_12` + `Env_RearWallGate_12`, **Modified-B1** (`Veh_01..03` front road → `12`-stud alley → rear dock), muted ambient traffic (`3` Low / `6` High) + **curbside taxi customer drop-offs** | User + Claude v2.1 street audit verdict |
| 2026-12-25 | v2.2 `72 × 60` Plots, Recessed Pots & Enclosed Rooms | `48 × 52` plots (58 seats), pots resting atop tables, open rooftop | **Option B `72 × 60`** (`6 × 5` bays, **100 seats**: 40/32/28), **46 sequential unlock pads + 16 spawners**, **locked `10.0`-stud** walls on F2 `包厢` (`R1–R4`) & F3 enclosed `水榭` Water Pavilion, **recessed `flange_y0` pots** (`1.00 / 1.27 / 1.73`), **`Decor_GiantRoofKoiSculpture` retired from F3 (kept archived)**, `CameraZoneController` wall-hide + doors + `LazySusan_Ring` | User + Claude v2.2 interior & rooftop audit |
| 2026-12-25 | v2.2 In-Game Pacing & Milestone Walls | Old v1.0 curve cleared all 3 floors in ~12–20 min | **Floor 1 `<1 hr` (`54–58m`), Floor 2 `2–3 hrs` (`+2.67–2.87h`), Floor 3 `8+ hrs` (`+8.0–8.7h`, ~3–4 days casual)**; big milestone unlock walls (`Z1B $42K`, `F2 $4.5M`, `F3 $18B`) strictly exceed next 3 pads; steeper `1.18–1.22` checkpoint merge scaling | Explicit user pacing & milestone wall requests |
| 2026-12-25 | Right-Side Playtime Rewards & Typography Lock | No playtime rewards button; `Enum.Font.GothamBlack` | Added **Right-Side Playtime Rewards** icon + 8-tier daily ladder (`Coins`, `+35%/+50%` Speed Boost 5m, `2× Customers` 5m, `15m/30m` AFK Time-Skip scaled to `RollingCashPerMin`); locked **`Montserrat ExtraBold` + `BuilderSans SemiBold`** `FontFace` pairing | Explicit user request for playtime rewards & clean Roblox fonts |

---

## 3. Asset & Icon Manifest

### A. UI Icons (Gate A — 70 Real Generated Raster Icons, Thick Black Borders, No Background)
| Batch / Category | Script Path | Output / Contact Sheet Path | Count | Approval Status | Roblox Asset ID |
| :--- | :--- | :--- | :---: | :--- | :--- |
| Sheet 1: HUD, Nav, Settings & Shop Passes | `assets/icons/extract_raster_icons.py` | `assets/icons/contact_sheets/sheet_01_hud_nav_shop.png` | 18 | **Approved & Pushed** | TBD (Studio Upload) |
| Sheet 2: Table Perks, Activities & Customer Mode | `assets/icons/extract_raster_icons.py` | `assets/icons/contact_sheets/sheet_02_perks_activities_customer.png` | 16 | **Approved & Pushed** | TBD (Studio Upload) |
| Sheet 3: 5 Hot Pot Vessels & Chef Lv 1–5 Dishes | `assets/icons/extract_raster_icons.py` | `assets/icons/contact_sheets/sheet_03_pots_dishes_lv1_5.png` | 21 | **Approved & Pushed** | TBD (Studio Upload) |
| Sheet 4: Chef Lv 6–10 High-Tier Dishes (3/level) | `assets/icons/extract_raster_icons.py` | `assets/icons/contact_sheets/sheet_04_dishes_lv6_10.png` | 15 | **Approved & Pushed** | TBD (Studio Upload) |
| Raw Grids, Individual PNGs & Manifest | `assets/icons/extract_raster_icons.py` | `assets/icons/raw_grids/*.jpg`, `assets/icons/png/*.png`, `assets/icons/manifest.json` | 70 | **Approved & Pushed** | TBD (Studio Upload) |

### B. Canonical 5-AI Modular 4-LOD 3D Library (84 Models × 4 LODs = 336 `.glb`s — Old Models Removed)
| Batch | Scope | Source / Manifest Path | Export Path | Tri Range (`VL → H`) | Integration Status | Roblox Asset ID |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| Batch A (22) | Interior Arch (Walls/Columns/Stairs/Railings), 3 Carpets, 2 Screens/Shields, 3 Elevator Pieces, 2 Lights, 3 Decor, 3 Rooftop Koi Garden Pieces | `assets/ai_batches/batch_a/` | `assets/ai_batches/batch_a/exports/batch_a/*.glb` (88 GLBs) | `108 → 13,852` | **Wired in `PadConfig`/`PlotService`** | TBD (Studio Import) |
| Batch B (20) | 5 Modular Tables, 5 Separate Chairs/Stools/Booth Benches, 10 Functional Stations (Cashier, Kitchen, Sauce Bar, Lounge, Nail Salon, Stage, Conveyor, Robot Dock, Tea Set) | `assets/ai_batches/batch_b/` | `assets/ai_batches/batch_b/exports/batch_b/*.glb` (80 GLBs) | `96 → 13,968` | **Wired in `PadConfig`/`PlotService`** | TBD (Studio Import) |
| Batch C (18) | 5 Hot Pot Vessels, 3 Hero 3D Dishes, 2 Pads (`Pad_GreenTycoonBase`, `Pad_DineHerePedestal`), 8 Props (Robot, Cart, Crates, Bear, Cake, Cash, Condiments) | `assets/ai_batches/batch_c/` | `assets/ai_batches/batch_c/exports/batch_c/*.glb` (72 GLBs) | `100 → 13,896` | **Wired in `PadConfig`/`PotConfig`/`PlotService`/`NPCAnimator`/`TableVFX`** | TBD (Studio Import) |
| Batch D (23) | 13 Supplier Vehicles (`Veh_01`..`Veh_13`), 4 Skinned Staff Anchor Rigs (`Lv 1/4/7/10`), 6 Rank Accessories | `assets/ai_batches/batch_d/` | `assets/ai_batches/batch_d/exports/batch_d/*.glb` (92 GLBs) | `120 → 14,910` | **Wired in `SupplierConfig`/`StaffConfig`/`VisualFleet`/`NPCAnimator`** | TBD (Studio Import) |
| Batch E (1) | Full Night-Market Street & 4-Lane Rear Logistics Map (`320×230` studs, 6 empty `48×52` plot pads, Spawn `(0,0,-18)`) | `assets/ai_batches/batch_e/exports/batch_e/world_manifest.json` | `assets/ai_batches/batch_e/exports/batch_e/Map_NightMarket_*.glb` (4 GLBs) | `9,824 → 138,120` (max mesh `8,204`) | **Mounted in `PlotService.Init` & lane-synced in `VisualFleetController`** | TBD (Studio Import) |
| 480p Collages & Viewer | 11 480p (`854×480`) contact collages + Unified JSON Catalog + Interactive Three.js 4-LOD Viewer | `tools/lod_viewer.html` | `assets/collages_480p/*.png`, `assets/ai_batches/catalog_4lod.json` | 84 models / 336 GLBs | **Built, Verified & Pushed** | N/A |

### C. v2 Sichuan/Xiangxi Greybox Masterplan & 8-Batch Spec (102 Models × 4 LODs = 408 `.glb`s Target)
- **Master Deliverables:** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf` (**16-page** A4 Landscape, `13.0 MB`), `greybox_v2/master_placement_manifest.json` (`102` assets, `244` world placements on `340×260` studs, `189` maxed-plot placements, `0` overlaps), `greybox_v2/references/ref_01..ref_09.jpg`, `greybox_v2/diagrams/gb_01..gb_06.png` (720p Cycles), `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb` (`417 KB`), `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb` (`186 KB`), and `prompts/v2_batches/README.md`.

| Batch | Count | `.glb`s (×4) | Scope | Spec JSON | Prompt File | Status |
| :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| `batch_01` | 12 | 48 | Night-Market Street Promenade & Landmarks (`Paifang`, `Diaojiaolou Sky-Bridge`, Koi Lanterns) | `greybox_v2/batches/batch_01_spec.json` | `prompts/v2_batches/BATCH_01_STREET_PROMENADE.md` | Spec & Prompt Ready |
| `batch_02` | 11 | 44 | Rear 4-Lane Logistics Terrain & Harbor/Cliff Props | `greybox_v2/batches/batch_02_spec.json` | `prompts/v2_batches/BATCH_02_LOGISTICS_TERRAIN.md` | Spec & Prompt Ready |
| `batch_03` | 12 | 48 | Restaurant Timber Shell, Qingwa Eaves, Atrium & Dragon Staircase | `greybox_v2/batches/batch_03_spec.json` | `prompts/v2_batches/BATCH_03_ARCHITECTURE_SHELL.md` | Spec & Prompt Ready |
| `batch_04` | 14 | 56 | Interior Screens, Lighting, Signage, Carpets & Giant Roof Koi | `greybox_v2/batches/batch_04_spec.json` | `prompts/v2_batches/BATCH_04_SCREENS_LIGHTING_SIGNAGE.md` | Spec & Prompt Ready |
| `batch_05` | 14 | 56 | Rooftop Koi Courtyard, 5 Modular Tables & 5 Separate Seats | `greybox_v2/batches/batch_05_spec.json` | `prompts/v2_batches/BATCH_05_COURTYARD_TABLES_SEATS.md` | Spec & Prompt Ready |
| `batch_06` | 12 | 48 | 10 Functional Restaurant Stations & Counter Props | `greybox_v2/batches/batch_06_spec.json` | `prompts/v2_batches/BATCH_06_FUNCTIONAL_STATIONS.md` | Spec & Prompt Ready |
| `batch_07` | 14 | 56 | 5 Hot Pot Vessels, 3 Hero Dishes & 6 Side-Cart / Perk Props | `greybox_v2/batches/batch_07_spec.json` | `prompts/v2_batches/BATCH_07_POTS_DISHES_PROPS.md` | Spec & Prompt Ready |
| `batch_08` | 13 | 52 | All 13 Supplier Vehicles (Handcart & Red Cargo Trike → Cosmic Spaceship) | `greybox_v2/batches/batch_08_spec.json` | `prompts/v2_batches/BATCH_08_SUPPLIER_VEHICLES.md` | Spec & Prompt Ready |

---

## 4. Architecture & Module Index

### A. Build, Test & Tooling Entry Points
- `default.project.json` — Rojo v7 tree mapping `ReplicatedStorage.Shared`, `ServerScriptService.Server`, `StarterPlayer.StarterPlayerScripts.Client`, `Workspace`, `SoundService`.
- `build/ImperialHotPotTycoon.rbxl` — Compiled Rojo place file (`103 KB`, verified clean build with Rojo 7.8.1).
- `tests/run_tests.luau` — Pure Luau unit test suite (`17/17 PASS` via `lune run tests/run_tests.luau`).
- `tests/audit_repro.luau` — External Audit AI end-to-end server reproduction suite (`8/8 ok`).
- `tools/lod_viewer.html` + `tools/README.md` — Interactive Three.js 4-LOD Inspector for all 84 v1.0 models (`VL / L / M / H`).
- `tools/generate_v2_manifest.py` — Builds `greybox_v2/master_placement_manifest.json` + `batch_01..08_spec.json` and runs OBB/circle overlap validator (`0` unintended overlaps).
- `tools/build_greybox_v2.py` — Headless Blender 4.0.2 greybox exporter (`2` `.glb`s) & 720p Cycles renderer (`gb_01..gb_06.png`, `--only-gb04` quick flag).
- `tools/build_greybox_pdf.py` — Compiles 16-page Landscape A4 PDF blueprint binder (`greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`) via headless Chrome (`--no-pdf-header-footer`).
- `tools/generate_v2_prompts.py` — Generates `prompts/v2_batches/BATCH_01..08_*.md` + `README.md` verbatim from `master_placement_manifest.json`.
- `prompts/ai_prompts/` — Legacy v1.0 5-AI multi-LOD prompts (`AI_01`..`AI_05` + `README.md`).

### B. Shared Modules (`src/shared/` → `ReplicatedStorage.Shared`)
- `Types/ProfileTypes.luau` — Strict Luau schemas for `PlayerProfile` (v1), `MergeEventPayload`, `OfflineBankSummary`, and `AICohortReport`.
- `Config/AssetCatalog.luau` — Canonical registry of all **84** 4-LOD assets (Batches A–E) with exact stud bounds, LOD tri counts, `GetPreferredLOD(isLowFX, isMobile)`, `FindTemplate` fallback chain (`preferred -> L/M -> VL -> H -> baseId`), and `GetHeroDishModel`.
- `Config/EconomyConfig.luau` — Cash-only (`$`) multiplicative payout formula, 6 room multipliers (`1x`..`60x`), `CustomerLvMult`, 5-Star Mastery (`25/150/750/3000/10000`), Offline Cash Bank, and `FormatCash`/`FormatNumber`.
- `Config/SupplierConfig.luau` — 13 Supplier tiers with exact 10× supply scaling (`10`..`10T`), compressed `ValueMult` (`1×..120×`), 4 Zone Checkpoint Spawners (`Lv 1, 4, 8, 11`), `MAX_VISUAL_VEHICLES_PER_PLOT = 10`, and EXP-03 `-20%` discount.
- `Config/StaffConfig.luau` — 4 roles × 10 tiers, 4 Batch D Visual Anchor Rigs (`Lv 1, 4, 7, 10`) + 6 accessory swaps, Manager passive AFK perk harvest (`15%..60%`), Server speed, and Performer hype bonuses.
- `Config/FoodConfig.luau` — **31 dishes** (`>= 3` per Chef Lv 1–10, `$15..$2,500`) + customer-level rarity-biased dish roll engine.
- `Config/PotConfig.luau` — 5 Batch C Hot Pot Vessels (`1x, 2.5x, 6x, 18x, 50x`) + 4 Customer-Level weighted pot roll brackets (zero manual pot upgrades).
- `Config/PadConfig.luau` — Acyclic 3-floor sequential Green-Pad expansion DAG (Zone 1A → 1B → 2 → 3) where every structural/table/feature pad defines a **`ModularPieces`** array placing individual Batch A, B & C assets (carpets, screens, walls, columns, elevator tower/cab/doors, tables + separate radial chairs/stools, counters, koi pond/bridge/pagoda, hero dishes, pots, crates).
- `Config/GamepassConfig.luau` — Strictly 4 budget Gamepasses ONLY (`FastWalk 39 R$`, `AutoCollect 49 R$`, `Cash2x 89 R$`, `VIP 129 R$`; ZERO Auto-Merge pass).
- `Config/ExperimentConfig.luau` — All **7** A/B experiments (`EXP-01`..`EXP-07`) with **2-Layer Mutual-Exclusion Router** (`L1_Exclusive` ∩ `L2_Orthogonal` = strictly 2 non-conflicting tests per player) + salted FNV-1a 32-bit deterministic bucketing.
- `Net/Remotes.luau` — Central `HotPotRemotes` folder registry for all RemoteEvents + `GetInitialSnapshot` RemoteFunction.

### C. Server Services (`src/server/` → `ServerScriptService.Server`)
- `init.server.luau` — Master server bootstrapper: initializes all 11 services, player join/leave lifecycle, `GetInitialSnapshot`, `RequestUpdateSettings`, `BindToClose`, and unified 4 Hz simulation tick loop.
- `Services/DataService.luau` — Session-locked `UpdateAsync` DataStore persistence (`v1`, key `User_{UserId}`), strict `lockAcquired` guard, dense zero-filled tier arrays, failed-load save guard (TRAP 4), 180s autosave, `BindToClose` flush, and Offline Cash Bank claim validation.
- `Services/ExperimentService.luau` — Deterministic 7-experiment 2-layer bucketing on first join + server-only `AnalyticsService` wrappers enforcing compact `CustomField01..03` enums (48 total combinations `<< 8,000`, TRAP 6).
- `Services/TelemetryAggregator.luau` — In-memory cohort accumulator generating AI-ready JSON summaries (`5m/15m/30m` retention, median session duration, merges/min, supply idle downtime %, tutorial completion %, gamepass conversion %) with periodic 300s flush.
- `Services/MergeService.luau` — Pure server-authoritative automatic 5-to-1 cascading merge engine for Suppliers (max Lv 13) and Staff (max Lv 10, role-isolated) with zero Merge UI.
- `Services/PlotService.luau` — Mounts Batch E `Map_NightMarket` (plus physics base floor/SpawnLocation at `(0, 0.5, -18)`), manages 6 plots (`Plot_1..Plot_6` at `X=±41, Z=-64/0/+64`), spawns `Pad_GreenTycoonBase`/`Pad_DineHerePedestal`/`Prop_CashStackBundle` pad visuals, and assembles multi-piece `ModularPieces` models via `AssetCatalog.FindTemplate` (with `AssetCatalog`-sized fallback parts pre-import).
- `Services/TycoonPadService.luau` — Server-authoritative Green Pad step validation (ownership, DAG prerequisites, 22-stud distance check, 0.25s debounce, persisted `SpawnerPurchaseCounts`, EXP-02 `$0` SuperSimple 5th Walker, EXP-03 `-20%` discount, automatic 5→1 merge broadcast, EXP-06 Zone 1B soft nudge).
- `Services/SupplyChainService.luau` — Supply accrual, EXP-01 A vs. B (true 20% hauler), Zone 1B AFK Intake Conveyor automation, rare Golden Parcel `2x` manual burst, anti-soft-lock free Walker, and `FleetSnapshot` broadcasting.
- `Services/DiningService.luau` — Lightweight 4 Hz server state machine (ZERO server `Humanoid`/`PathfindingService`, TRAP 2): seats guests, consumes supplies (`EXP-07`), rolls customer-weighted Dish + Pot, feeds Unified Level 1 Cashier bank, updates 5-Star Mastery + 60s rolling `RollingCashPerMin`, and emits `DiningVisualEvent` (with `PotModel` + `DishRarity`) & `FloatingCashPopup`.
- `Services/PerkActivityService.luau` — 100% optional stall-free active perks, Manager Lv 2+ passive AFK perk harvesting (`15%..60%`), and 90s-cooldown Bian Lian Stage Show (`+200%` Hype, `+50%` room-wide tips for 25s).
- `Services/MonetizationService.luau` — `MarketplaceService` integration for the 4 budget Gamepasses (`FastWalk`, `AutoCollect`, `Cash2x`, `VIP`) + `UserOwnsGamePassAsync` verification.
- `Services/CustomerModeService.luau` — Strictly read-only decoupled Playable Customer Mode (TRAP 8): `[DINE HERE!]` entry on other players' plots, server-timed 7-Up 8-Down dip scoring, Spice Tolerance Meter + Leaderboard, and 1–5 Star Peer Reviews.

### D. Client Controllers (`src/client/` → `StarterPlayer.StarterPlayerScripts.Client`)
- `init.client.luau` — Single cross-play `ScreenGui` (`CoreUISafeInsets` + responsive `UIScale >= 0.85`), controller bootstrap, snapshot sync with retry, `SoundService` groups, staff/perk plot sync, and 0.30s proximity detector.
- `Controllers/HUDController.luau` — Strict minimalist HUD (Cash, Stars, Guests, **EXACTLY 3 left-rail buttons**: `Index`, `Shop`, `More`, contextual `Bian Lian Ready!`, Auto-Merge `5→1` toast, Offline modal, EXP-06 nudge; ZERO bottom hotbar; ZERO Merge UI).
- `Controllers/ModalController.luau` — Tabbed Food Index (`Dishes` 31 + `Pots` 5), 4-card Gamepass `Shop`, and `More` panel.
- `Controllers/TutorialController.luau` — EXP-02 Variant A vs. B non-blocking banner with instant Skip button.
- `Controllers/VisualFleetController.luau` — Client-side CFrame interpolation for up to 10 Batch D 4-LOD vehicles/plot (`Veh_01..13`) + Golden Parcel crate (`Prop_SupplyCrate_Gold2x`) aligned 1:1 with Batch E `world_manifest.json` lanes (`Road X=±74`, `Canal X=±104.5 Y=-2.2`, `Air X=±128.75 Y=10`, `Orbital X=±149.6 Y=22`) + dynamic `LowFXMode` LOD swap.
- `Controllers/NPCAnimatorController.luau` — Client-side CFrame waypoint NPC dining animations, Express Elevator shimmer, Banquet Leader+Followers, live Batch D Staff Anchor Rigs + Rank Accessories (`SyncStaffVisuals`), and live Batch C Pot + Hero Dish table swaps!
- `Controllers/TableVFXController.luau` — Pooled floating cash popups (capped at 15), optional glowing table perk prompts, and dynamic 4-LOD Batch C perk props (`Prop_CompanionBearPlushie`, `Prop_BirthdayCake`).
- `Controllers/CustomerModeUI.luau` — Playable Customer Mode HUD overlay (7-Up 8-Down timing ring, Spice Tolerance bar, explicit `EXIT` button, and 1–5 Star Peer Review drawer).

### E. Network Contract (`ReplicatedStorage.HotPotRemotes`) & Persistence
- **RemoteFunction (1):** `GetInitialSnapshot`
- **Client → Server RemoteEvents (19):** `RequestCollectCash`, `RequestStepPad`, `RequestManualSupplyPickup`, `RequestGoldenParcelPickup`, `RequestClaimOfflineBank`, `RequestTriggerTablePerk`, `RequestStartBianLian`, `RequestCompleteNoodleQTE`, `RequestMixSauceBar`, `RequestTutorialStep`, `RequestUpdateSettings`, `RequestTeleportHome`, `RequestUseElevator`, `RequestPurchaseGamepass`, `RequestEnterCustomerMode`, `RequestExitCustomerMode`, `RequestCustomerDipResult`, `RequestCustomerCoolDown`, `RequestSubmitPeerReview`.
- **Server → Client RemoteEvents (13):** `ProfileSync`, `PlotAssigned`, `GuestCountsSync`, `AutoMergeToast`, `OfflineBankReady`, `SoftShopNudge`, `FleetSnapshot`, `DiningVisualEvent`, `TablePerkSpawned`, `FloatingCashPopup`, `BianLianState`, `CustomerModeState`, `SpiceLeaderboardSync`.
- **DataStore Schema:** `v1` (`ImperialHotPotTycoon_v1`, key `User_{UserId}`, `UpdateAsync` session lock + dense zero-filled tier arrays).
- **Active A/B Experiments (7, 2-Layer Mutual Exclusion):** `L1_Exclusive` (`EXP-01_SupplyPickup`, `EXP-02_TutorialMode`, `EXP-03_EarlyMergeCost`, `EXP-07_SupplyConsumption`) ∩ `L2_Orthogonal` (`EXP-04_PerkFrequency`, `EXP-05_OfflineRate`, `EXP-06_ShopPromptTiming`).

---

## 5. Traps Hit, Bug Fixes & Decisions

- **2026-12-23 (Full 84-Asset 4-LOD Integration & Cleanup):**
  - System Blender 4.0.2 on Ubuntu VM lacks OpenImageDenoiser (`use_denoising = False` required for headless Cycles); rendered the 4 missing Batch A hero tiles (`Decor_GuardianFuLion`, `Roof_ArchedKoiBridge`, `Roof_KoiPondBasin`, `Roof_PagodaGazebo`) and stitched all **11 480p (`854×480`) collages**.
  - Updated `VisualFleetController` lane coordinates to match Batch E `world_manifest.json` exactly (`Air` moved from `X=±142` → `X=±128.75`, `Orbital` moved from `X=±184` [outside map!] → `X=±149.6`).
  - Added defensive `type(FindFirstChild) == "function"` guards in `AssetCatalog.FindTemplate` & `PlotService.tryCloneAsset` so minimal mock harnesses (`tests/audit_repro.luau`) never fail when `ReplicatedStorage` is a stub table.
- **2026-12-22 (Post-Audit Remediation — B1/B2, C1–C4, High 1–7 & Mediums):** Fixed collidable floor/slabs & player Express Elevator, strict DataStore `lockAcquired` & dense tier arrays, server-timed Customer Mode & NaN rejection, persisted spawner curves, 60s restaurant-wide `RollingCashPerMin`, client startup race, `AnalyticsService` string keys + webhook flush, `SoundService` groups, and compressed late-game payouts (`<< 2^53`).
- **2026-12-21 (Gate A Raster Override — No SVGs):** Replaced SVG pipeline with AI-generated raster grids + transparent alpha extraction + thick `#1E1514` black sticker borders (`512×512` RGBA PNGs).

---

## 6. Reverse-Chronological Changelog

- **2026-12-25 (Step 15 — v2.2 `72 × 60` Full Luau Integration, Camera Zone Controller, Modified-B1 + Taxis & Rebalanced Pacing):** Wired all **15 v2.1** & **43 v2.2** 4-LOD models (+9 referenced v2.0 incl. archived `Decor_GiantRoofKoiSculpture`) into `AssetCatalog.luau` (**151** entries); upgraded `PadConfig.luau` to **`72 × 60`** (`46` sequential unlock pads matching `v22_layout.json` verbatim + `16` repeatable checkpoint spawners, **100 seats**: `40/32/28`, `10.0`-stud `包厢` & `水榭` walls, compacted `Cabinet_Beicantai` `sx=0.55`, fixed Elevator `(30, y, -23.5)`); rebalanced `PadConfig`/`SupplierConfig`/`StaffConfig` for verified pacing (**F1 `45.9m` / `49.3m` AFK, F2 `+2.36h` / `+2.53h`, F3 `+9.68h` / `+10.23h`, total `12.8–13.6h` active, ~3 days casual w/ capped offline bank**); upgraded `PotConfig.luau` (`_v2` `flange_y0` recessed pots + `1.00/1.27/1.73` scale helper), `DiningService.luau` (`PotScale`/`TableTopY`), `PlotService.luau` (unowned `Shell_PlotFront_12` hoarding, Yu Garden street dressing, non-collidable smart walls + invisible colliders, `Scale` support); added **`CameraZoneController.luau`** (7 wall-hide rules w/ `0.8`-stud hysteresis, mobile full-hide, auto-open `Leaf_Left/Right` & `Door_Left/Right`, spinning `LazySusan_Ring`); updated `VisualFleetController.luau` (Modified-B1 front→`12`-stud alley→rear splines, `+24`-stud shifted rear lanes, muted ambient traffic) & `NPCAnimatorController.luau` (recessed pots + curbside taxi drop-offs); verified **19/19** unit tests, **8/8** `audit_repro`, **32/32** Luau compile OK, and rebuilt **`build/ImperialHotPotTycoon.rbxl` (`124 KB`)**.
- **2026-12-24 (Step 14 — v2 Sichuan/Xiangxi Greybox Masterplan PDF & 8 External Batch Prompts):** Staged 9 user real-world reference photos (`greybox_v2/references/ref_01..ref_09.jpg`), built `tools/generate_v2_manifest.py` → `greybox_v2/master_placement_manifest.json` (`102` modular assets, `244` world placements, `189` maxed-plot placements, `0` unintended overlaps) + `batch_01..08_spec.json`; built `tools/build_greybox_v2.py` → 2 loadable greybox `.glb`s (`417 KB`, `186 KB`) + 6 720p Cycles diagrams (`gb_01..gb_06.png`, unobstructed `gb_04_floor1_cutaway.png`); compiled crisp **16-page Landscape A4 PDF** (`greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`, `13.0 MB`, zero overflow/print headers/SVG collisions); generated 8 copy-paste-ready prompts (`prompts/v2_batches/BATCH_01..08_*.md` + `README.md`) with unlimited-vert `_H` (`≤ 19,500`/sub-mesh), Samsung Galaxy A10s `_VL` single-mesh, and pure-`.glb` NO-RENDER rules; verified existing v1.0 tests (`17/17 PASS`, `8/8 ok`) with `src/`, `tests/`, and `assets/ai_batches/` untouched for Audit AI.
- **2026-12-23 (Step 13 — Full 6-Plot World Assembly, Zero-Overlap Floorplan & 8 Multi-Angle 480p Previews):** Fixed all modular spatial overlaps across Floors 1–3 (`0` unintended overlaps via OBB-vs-circle audit on 179 pieces/maxed plot), flipped `Decor_NeonStorefrontSign` (`YawDeg: 90 → -90`) to face the avenue, relocated elevator core to front-north `(-17.5, y, 19.5)` and updated `PlotService` & `NPCAnimatorController` cashier/staff/elevator anchors, sized `NightMarketBaseFloor` invisibly to `166×2×230` when `Map_NightMarket` is mounted so recessed Canals remain open, built `tools/render_full_map_480p.py`, rendered 8 multi-angle 480p (`854×480`) Cycles shots (`assets/renders_full_map/`), verified **17/17** unit tests & **8/8** `audit_repro` & **33/33** syntax OK, rebuilt `build/ImperialHotPotTycoon.rbxl` (`103 KB`), and pushed to `origin/main`.
- **2026-12-23 (Step 12 — 480p Collages, Legacy Cleanup & Full 84-Model 4-LOD Code Integration):** Rendered 4 missing Batch A hero tiles and generated 11 480p (`854×480`) collages (`assets/collages_480p/`); deleted all old prototype models, Blender scripts, renders, and legacy viewer (`assets/exports/`, `assets/blender_scripts/`, `assets/renders/`, `tools/model_viewer.html`); created `src/shared/Config/AssetCatalog.luau` and wired all **84/84** canonical 4-LOD models modularly across `PadConfig`, `PlotService`, `DiningService`, `VisualFleetController`, `NPCAnimatorController`, `TableVFXController`, and `init.client.luau`; verified **17/17** unit tests, **8/8** `audit_repro`, **33/33** Luau syntax compile, rebuilt `build/ImperialHotPotTycoon.rbxl` (`102 KB`), and pushed to `origin/main`.
- **2026-12-23 (Step 11 — 5-AI Modular 4-LOD Batches Downloaded, Unzipped, Audited & Pushed):** Downloaded all 5 batch `.zip` archives from Google Drive into `assets/ai_batches/batch_a..batch_e` (84 assets, 336 `.glb`s, 0 errors), built `catalog_4lod.json` & `tools/lod_viewer.html`, and pushed to `origin/main`.
- **2026-12-22 (Step 10 — 5-AI Modular 4-LOD Prompt Suite):** Authored `prompts/ai_prompts/AI_01..AI_05` + `README.md`.
- **2026-12-22 (Step 9 — Economy Compression, EXP-07 & 2-Layer Experiment Isolation):** Compressed late-game economy (`<< 2^53`), added `EXP-07_SupplyConsumption` + 2-layer mutual-exclusion router (2 non-conflicting tests/player).
- **2026-12-22 (Step 8 — Post-Audit Remediation):** Fixed all Audit Report Blockers, Criticals, Highs & Mediums (`8/8 ok` on `tests/audit_repro.luau`).
- **2026-12-21 (Step 1–7):** Toolchain setup, Gate A approved (70 raster icons / 31 dishes), initial Rojo/Luau full game architecture (`30` Luau files), unit tests, and Rojo `.rbxl` build.
