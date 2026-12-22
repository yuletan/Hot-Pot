# AUDIT_MODEL_PROMPT.md — Full Project Summary, Spec Deltas & Audit Brief

> **How to Use This File:** Copy and paste the entire section below (**"PROMPT TO PASTE TO THE AUDIT MODEL"**) directly to the external Audit AI alongside `imperial_hot_pot_tycoon_gdd.pdf` and point it to the GitHub repository **`https://github.com/yuletan/Hot-Pot`** (branch `main`). Every intentional change made from the baseline GDD PDF is explicitly documented below so the Audit AI evaluates against the approved v1.0 specification without false positives.

---

## PROMPT TO PASTE TO THE AUDIT MODEL

You are acting as an **Independent Senior Roblox Systems Auditor, Luau Security Engineer, Economy Balancer, and 3D Technical Artist (Blender `bpy` / glTF / FBX)**.

Your job is twofold:
1. **Audit the entire Imperial Hot Pot Tycoon (Roblox v1.0) codebase, economy, UI icons, and 3D models** in repository **`yuletan/Hot-Pot`** (`main` branch) against the attached baseline **`imperial_hot_pot_tycoon_gdd.pdf`** **PLUS the Approved Spec Deltas in Section 2 below** (where a Spec Delta differs from the PDF, the Spec Delta takes precedence — do NOT flag approved deltas as errors).
2. **Generate your own independent comparison set of standalone 3D models** (individual furniture, hot pot vessels, props, supplier vehicles, and staff NPCs) under `assets/exports/audit_comparison/` so the user can inspect both sets side-by-side in the included interactive 3D Model Viewer (`tools/model_viewer.html`).

---

### 1. What This Project Is About (Complete v1.0 Overview)

**Imperial Hot Pot Tycoon (v1.0)** is a cross-play (PC & Mobile) Roblox tycoon built from scratch with **Rojo v7 + strict Luau**, **Blender 4.0 Python (`bpy`)** procedural 3D assets, and **AI-generated raster UI icons** (`512×512` transparent RGBA PNGs with thick `#1E1514` sticker outlines).

#### Core World & Gameplay Loop
- **6-Plot Night-Market Street:** 3 plots West (`X = -41`), 3 plots East (`X = +41`), spaced at `Z = -64, 0, +64` studs, facing a lantern-lit cobblestone pedestrian street with Paifang archways and flanking 4-lane Harbor-to-Cliff rear logistics (**Service Road Lv 1–7**, **Canal & Cargo Pier Lv 8–10**, **Cliff Airfield Lv 11–12**, **Orbital Beam Pad Lv 13**).
- **3-Floor Sequential Green-Pad Expansion:**
  - **Zone 1A (Ground Starter):** Starter Hall, Unified Level 1 Cashier + glowing Collect Cash Pad, 4 Starter Tables, Starter Kitchen Pass, Rear Parcel Dock, Casual Diners (`Lv 1–5`).
  - **Zone 1B (Ground Main):** Plush Red Velvet Booths (`1.5x`), Waiting Lounge & Nail Salon, DIY Sauce Mixing Bar, Sichuan Bian Lian Opera Stage, **AFK Intake Conveyor Belt**, Delivery Robot Dock, Foodies/Groups (`Lv 6–15`).
  - **Zone 2 (Open-Cutaway Mezzanine):** Private VIP Rooms (`4x`), Spinning Lazy Susan Family Banquet Suite (`12x`), **Gold Lantern Express Elevator** (0.5s shimmer teleport to L1 Cashier), VIPs/Critics/Families (`Lv 16–30`).
  - **Zone 3 (Rooftop Sky Garden):** Koi Pond Sky Terrace (`25x`), Pagodas, **Imperial Dragon Presidential Suite (`60x`)**, Air/Orbital Bay, Tycoons/Celebrities (`Lv 31–50+`).
- **Cash-Only Economy (`$`):** No Gems, no Rebirth in v1.0. Multiplicative payout formula:
  `TablePayout = BaseDishValue(ChefUnlock) × MasteryMult × PotRarityMult × SupplierTierMult × RoomMult × CustomerLvMult × ActiveBuffs`
  with `CustomerLvMult = 1 + (CustomerLv - 1) × 0.15` and 5-Star Mastery (`25/+15%`, `150/+35%`, `750/+75%`, `3,000/+150%`, `10,000/+300% + Golden Platter Aura`).
- **13-Tier Suppliers (10× Visible Supply Quantities) + Automatic 5-to-1 Cascading Merging:**
  - Supply drops scale cleanly 10× per tier (`10` → `10T`) across 13 vehicles (`Walker` → `Cosmic Spaceship`).
  - **ZERO Merge UI / Merge buttons:** Owning 5 identical Suppliers or Staff automatically cascades `5 → 1` into the next tier on the server (including multi-tier atomic cascades like `25 → 1 Lv3`), plays golden swirl VFX, and shows a top-center toast.
  - **4 Zone Checkpoint Spawners** prevent exponential walls: Zone 1A hires Lv 1 Suppliers/Staff, Zone 1B hires Lv 4 Suppliers, Zone 2 hires Lv 8 Suppliers & Lv 4 Staff, Zone 3 hires Lv 11 Suppliers & Lv 7 Staff.
  - Free starter Lv 1 Walker guarantees players can never soft-lock at `$0` & `0` supplies.
- **Chef-Unlocked Food Index (31 Dishes) & Customer-Weighted Pot Rolls (5 Vessels):**
  - Locked dishes show `???` silhouettes until the player's highest Cook reaches Lv 1–10.
  - Seated Customer Level rolls both dish rarity and one of 5 Hot Pot Vessels (`Single 1x`, `Yin-Yang 2.5x`, `Quad-Grid 6x`, `9-Grid Chongqing w/ Butter Bear 18x`, `Royal Dragon Banquet 50x`). Zero manual pot upgrades.
- **100% Stall-Free AFK Dining + Optional Active Perks:**
  - Tables always cook, eat, pay at Level 1 Cashier, and clear at 100% baseline speed.
  - Optional glowing prompts (Foam Skim, Broth Refill, Boil-Over Save, Companion Bear Plushie, Birthday Swarm `1.5x`, Noodle Dance QTE, DIY Sauce Bar) grant `+50%–200%` tip bursts; Managers (`Lv 2+`) passively harvest `15%–60%` while AFK.
  - Bian Lian Stage Show: 90s cooldown contextual button (`+200% Hype`, `+50%` room-wide tips for 25s).
- **Decoupled Playable Customer Mode (`[DINE HERE!]`):**
  - Strictly read-only against host plot tables. Includes **7-Up, 8-Down** circular dip timing ring, **Spice Tolerance Meter** (Sour Plum Juice / Ice Jelly cool-downs + server-wide Spice Challenge Leaderboard), and **1–5 Star Peer Reviews** with daily tip bonuses.
- **Strict Minimalist Cross-Play HUD & 4 Budget Gamepasses ONLY:**
  - NO bottom hotbar, NO Merge UI/button, **EXACTLY 3 left-rail buttons** (`Index`, `Shop`, `More`), `>= 52px` touch targets, `CoreUISafeInsets` + responsive `UIScale`.
  - 4 Gamepasses ONLY: `Fast Walk (39 R$)`, `Auto-Collect (49 R$)`, `2x Cash (89 R$)`, `VIP (129 R$ — tag, +25% Cash, Golden Panda plushie, +4h Offline Bank)`. No Auto-Merge pass.
- **Full 6-Experiment A/B Suite & AI-Ready Telemetry:**
  - Deterministic salted FNV-1a bucketing persisted on first join (`EXP-01`..`EXP-06`), server-only `AnalyticsService` calls using compact `CustomField01..03` enums (`< 8,000` combinations), plus `TelemetryAggregator.luau` generating cohort JSON reports (`5m/15m/30m` retention, median session duration, merges/min, supply idle downtime %, tutorial completion %, gamepass conversion %).

---

### 2. Mandatory Spec Deltas vs. `imperial_hot_pot_tycoon_gdd.pdf` (DO NOT FLAG AS ERRORS!)

The user explicitly requested or approved every change below. Enforce the **Approved New Rule** column:

| # | Area | Original GDD PDF | Approved New Rule (Enforce This) |
| :-: | :--- | :--- | :--- |
| 1 | **UI Outline & Accent Colors** | Charcoal `#211716` (GDD §6) | Bold Charcoal `#1E1514` (`2–3px` outlines) + Vibrant Green `#4EE44E` |
| 2 | **UI Icon Pipeline (Zero SVGs)** | Clean vector/raster pipelines | **ZERO SVGs.** All 70 icons are real AI-generated raster PNGs (`512×512` transparent RGBA) with thick continuous `#1E1514` black sticker outlines (`assets/icons/png/*.png`). |
| 3 | **Food Index Dish Count (`>= 3` per Chef Lv)** | GDD §4 listed 29 dishes (Lv 9 & 10 had only 2 each; Fig 6.2 mockup said `24/36`) | **31 dishes total (`>= 3` distinct dishes at every Chef Lv 1–10):** Lv 1 (4), Lv 2–8 (3 each), Lv 9 (+`dish_30_royal_geoduck` Royal Geoduck Sashimi = 3), Lv 10 (+`dish_31_phoenix_truffle` Golden Phoenix Truffle Platter = 3). |
| 4 | **Standalone Individual 3D Models First** | Batches described as combined scenes | Every furniture piece, seat, table, pot, prop, supplier vehicle, and staff NPC is authored & exported as its own **standalone origin-centered `.glb`/`.fbx` file** before map placement so each asset can be inspected & swapped individually. |
| 5 | **EXP-03 (`EarlyMergeCost`)** | Variant B: First 5 Walkers discounted 40% (GDD §8) | Variant B: `-20%` faster first 3 merges on Zone 1A checkpoint spawners. |
| 6 | **EXP-04 (`PerkFrequency`)** | Variant B: 20s cadence (+75% tip) vs 45s (+100% tip) (GDD §8) | Variant B: High Cadence `1.5×` (`30s` vs `45s`) keeping baseline optional tip burst. |
| 7 | **EXP-06 (`ShopPromptTiming`)** | Variant B: Toast after 10 manual dock trips (GDD §8) | Variant B: Soft non-blocking prompt after Zone 1B Unlock. |
| 8 | **Missing PDF Figures** | PDF pp. 4, 6, 9, 11, 13 had broken `<img>` tags | Geometry derived from intact captions, tables (pp. 5, 7, 10, 12, 14), and Figs 1.1–1.3 & 6.1–6.4. |
| 9 | **Batch 5 Dual Export (FBX + GLB)** | Rigged characters as `.fbx` | All 4 Staff Anchor Rigs (`Lv 1, 4, 7, 10`) are exported as **both `.fbx` (Roblox Studio import, `add_leaf_bones=False`, `FBX_SCALE_UNITS`) and `.glb` (Three.js Model Viewer)**. |
| 10 | **3D Model Comparison Viewer & Audit Brief** | Not in original PDF | Added `tools/model_viewer.html` + `assets/exports/catalog.json` + `AUDIT_MODEL_PROMPT.md` for post-build visual model comparison and code auditing. |

---

### 3. Complete Repository Map & Verification Commands

- **Living State Doc:** `PROJECT_STATE.md`
- **Rojo Project & Built Place:** `default.project.json` → `build/ImperialHotPotTycoon.rbxl` (`74 KB`, built with Rojo 7.8.1)
- **Luau Source (30 strict `.luau` files):**
  - `src/shared/Types/ProfileTypes.luau`, `src/shared/Net/Remotes.luau`
  - `src/shared/Config/` (`EconomyConfig`, `SupplierConfig`, `StaffConfig`, `FoodConfig`, `PotConfig`, `PadConfig`, `GamepassConfig`, `ExperimentConfig`)
  - `src/server/init.server.luau` + 11 Services (`DataService`, `ExperimentService`, `TelemetryAggregator`, `MergeService`, `PlotService`, `TycoonPadService`, `SupplyChainService`, `DiningService`, `PerkActivityService`, `MonetizationService`, `CustomerModeService`)
  - `src/client/init.client.luau` + 7 Controllers (`HUDController`, `ModalController`, `TutorialController`, `VisualFleetController`, `NPCAnimatorController`, `TableVFXController`, `CustomerModeUI`)
- **Pure Luau Unit Tests:** `tests/run_tests.luau` (14 test suites — run `lune run tests/run_tests.luau`)
- **UI Icons (Gate A):** `assets/icons/png/*.png` (70 PNGs), `assets/icons/contact_sheets/sheet_01..04.png`, `assets/icons/manifest.json`
- **3D Models (Gate B — 53 exported files: 49 `.glb` + 4 `.fbx`):**
  - `assets/exports/batch1/batch1_world.glb` (19 meshes, 30,072 tris, max 8,592/mesh)
  - `assets/exports/batch2/batch2_architecture.glb` (16 meshes, 11,104 tris, max 2,180/mesh)
  - `assets/exports/furniture/*.glb` (12 individual furniture pieces, 7,200 tris, max 1,652)
  - `assets/exports/batch3/*.glb` (5 Hot Pot Vessels + 7 Props, 8,428 tris, max 1,996)
  - `assets/exports/batch4/*.glb` (13 Supplier Vehicles Lv 1–13, 7,288 tris, max 1,120)
  - `assets/exports/batch5/` (4 rigged Staff Anchor `.fbx` + 4 viewer `.glb` + 6 accessory `.glb`, 7,544 tris, max 1,688)
  - `assets/exports/catalog.json` (unified manifest for viewer)
  - `assets/blender_scripts/` (all 6 modular `bpy` scripts + shared helpers)
  - `assets/renders/` (multi-angle review sheets & JSON mesh audit logs)
- **Interactive 3D Viewer:** `tools/model_viewer.html` (launch locally from repo root via `python3 -m http.server 8000` → open `http://localhost:8000/tools/model_viewer.html`)

---

### 4. Your Two Mandatory Audit Deliverables

#### Deliverable A — Full Code, Security, Economy & 3D Integrity Audit Report
Inspect the repository and report any genuine bugs, security exploits, race conditions, Luau type/runtime defects, or broken 3D geometry:
1. **3D Mesh & Rig Verification:** Verify all 53 files in `assets/exports/` parse cleanly (glTF/FBX), stay strictly `< 20,000` triangles per mesh object, have outward normals, applied transforms, Y-up orientation, Roblox real-world stud scale (`1 stud = 0.28m`), non-occluded hot pot broths, and zero floating/disconnected/inside-out parts.
2. **All 10 Roblox Engineering Traps Audit:**
   - **TRAP 1:** Verify 4 Checkpoint Spawners prevent 5-to-1 exponential walls.
   - **TRAP 2:** Verify zero server `Humanoid`/`PathfindingService`; confirm client CFrame interpolation, 0.5s Express Elevator shimmer, and 1-Leader+follower banquet groups.
   - **TRAP 3:** Verify supplier visual cap (`<= 10` simultaneous vehicles/plot).
   - **TRAP 4:** Verify `DataService` `UpdateAsync` session locking, `pcall` exponential backoff, failed-load save guard, 180s autosave, and `BindToClose` shutdown budget.
   - **TRAP 5:** Verify every Cash mutation, Green Pad purchase, Auto-Merge, Parcel pickup, Offline Bank claim, Bian Lian trigger, and Customer Review is 100% server-authoritative with debounce and distance checks.
   - **TRAP 6:** Verify `AnalyticsService` is strictly server-only, `<= 10` funnels, `CustomField01..03` compact enums `< 8,000` combinations.
   - **TRAP 7:** Verify Blender export conventions (`.glb` for static, `.fbx` with `add_leaf_bones=False` for rigged staff).
   - **TRAP 8:** Verify `CustomerModeService` is strictly read-only against host plot tables (disconnects/dips never lock host tables).
   - **TRAP 9:** Verify `$0` & `0` supplies cannot soft-lock (free Lv 1 Walker always active).
   - **TRAP 10:** Verify minimalist cross-play UI (NO bottom hotbar, NO Merge UI/button, strictly 3 left-rail buttons `Index`/`Shop`/`More`, `>= 52px` touch targets, `CoreUISafeInsets`, zero hover-only tooltips).
3. **Run Verification Commands:**
   - `lune run tests/run_tests.luau` (confirm 14/14 pass and add regression tests for any edge case you find).
   - `rojo build default.project.json -o build/ImperialHotPotTycoon.rbxl` (confirm clean exit code 0).

#### Deliverable B — Independent Comparison 3D Model Set (`assets/exports/audit_comparison/`)
To give the user an apples-to-apples visual benchmark inside `tools/model_viewer.html`, create your **own independent Blender Python (`bpy`) comparison set** of standalone origin-centered `.glb` models saved under **`assets/exports/audit_comparison/`** using the **exact same filenames** (`1 stud = 0.28m`, resting at `Z=0` in Blender / `Y=0` on glTF export, `< 20,000` tris/mesh, Imperial Hot Pot palette `#8B1E14`, `#FFF8EE`, `#F5B841`, `#4EE44E`, `#1E1514`):
1. **Individual Furniture (12 pieces):** `Furn_StarterTable.glb`, `Furn_DiningStool.glb`, `Furn_RedVelvetBooth.glb`, `Furn_CashierCounter.glb`, `Furn_KitchenPassRange.glb`, `Furn_DIYSauceBar.glb`, `Furn_NailSalonStation.glb`, `Furn_BianLianStage.glb`, `Furn_IntakeConveyor.glb`, `Furn_PrivateVIPTable.glb`, `Furn_LazySusanBanquet.glb`, `Furn_GoldElevatorCab.glb`
2. **Hot Pot Vessels & Props (12 pieces):** `Pot_01_Single.glb`, `Pot_02_YinYang.glb`, `Pot_03_QuadGrid.glb`, `Pot_04_NineGridButterBear.glb`, `Pot_05_RoyalDragonBanquet.glb`, `Prop_SupplyCrate_Std.glb`, `Prop_SupplyCrate_Gold2x.glb`, `Prop_DeliveryRobot.glb`, `Prop_RollingCart.glb`, `Prop_CompanionBearPlushie.glb`, `Prop_BirthdayCake.glb`, `Prop_CondimentSet.glb`
3. **Supplier Vehicles & Staff Anchors (optional extended comparison):** Any subset (or all) of `Veh_01_WalkerCart.glb`..`Veh_13_CosmicSpaceship.glb` and `StaffAnchor_Lv01_Rookie.glb`..`StaffAnchor_Lv10_ImperialEmperor.glb`.

Because `tools/model_viewer.html` automatically detects matching filenames in `assets/exports/audit_comparison/<AssetId>.glb`, dropping your comparison `.glb` files there immediately enables **Side-by-Side Synced 3D Comparison**!
