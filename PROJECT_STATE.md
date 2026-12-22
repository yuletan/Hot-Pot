# PROJECT_STATE.md — Imperial Hot Pot Tycoon (Roblox v1.0)

> **Living Handoff Document** — Read first in any fresh session. Updated after every completed step, approval gate, spec delta, or bug fix. Precedence: **User Overrides / Spec Deltas > Master Engineering Handoff Prompt > `imperial_hot_pot_tycoon_gdd.pdf`**.

---

## 1. Current Status & Active Gate

- **Active Phase:** **APPROVAL GATE C — READY FOR REVIEW (COMPLETE v1.0 BUILD, TESTS PASSING, 3D VIEWER & AUDIT PROMPT READY)**
- **Completed:**
  - **APPROVAL GATE A (UI Icons) — APPROVED, LOCKED & PUSHED:** 70 real AI-generated raster transparent `512×512` PNG icons with thick `#1E1514` black sticker outlines (`0` SVGs; 31 dishes = `>= 3` dishes per Chef Lv 1–10).
  - **APPROVAL GATE B (All 5 Blender 3D Batches + Standalone Furniture) — APPROVED, EXPORTED & PUSHED:** **53 exported 3D model files** (`49` `.glb` + `4` Roblox-ready rigged `.fbx` anchors) across Batch 1 World, Batch 2 3-Floor Shell, Batch 2B 12 Individual Furniture GLBs, Batch 3 5 Pots + 7 Props, Batch 4 13 Supplier Vehicles, and Batch 5 4 R15 Staff Anchors + 6 Accessories. Zero meshes exceed Roblox's `20,000`-triangle cap.
  - **APPROVAL GATE C (Rojo + Luau Core Loop, 6-Experiment A/B Telemetry & Unit Tests) — BUILT & VERIFIED:**
    - 30 strict Luau files (`src/shared`, `src/server`, `src/client`) parsed cleanly with **0 syntax errors** via Lune (`0.11.2`).
    - Pure Luau unit test suite (`tests/run_tests.luau`) passed **14 / 14 tests** (0 failures).
    - Rojo (`7.8.1`) compiled **`build/ImperialHotPotTycoon.rbxl`** (`74 KB`, exit code 0).
  - **Interactive 3D Furniture & Audit Comparison Viewer:** Built `tools/model_viewer.html` + `assets/exports/catalog.json` + `tools/README.md` supporting live Roblox stud scaling (`1 stud = 0.28m`), triangle-budget checks, wireframe/lighting toggles, and synced side-by-side comparison against `assets/exports/audit_comparison/*.glb`.
  - **External Audit AI Prompt:** Finalized **`AUDIT_MODEL_PROMPT.md`** at repo root with full project summary, every Spec Delta vs. `imperial_hot_pot_tycoon_gdd.pdf`, verification commands, and independent 3D comparison instructions.
- **Blockers:** None.
- **Exact Next Action:** User reviews Gate C deliverables, uploads approved Gate A PNGs & Gate B `.glb`/`.fbx` assets into Roblox Studio (replacing placeholder `IconAssetId` / `RobloxPassId` values once published to Creator Hub), and hands `AUDIT_MODEL_PROMPT.md` + `imperial_hot_pot_tycoon_gdd.pdf` to the external Audit AI.

---

## 2. Spec Deltas vs. Original Prompt / GDD PDF

| Date | Area | Original GDD Rule | New Approved Rule | Reason |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-21 | UI Color Palette | Outline Charcoal `#211716` (GDD §6) | Bold Charcoal `#1E1514` (`2–3px` outlines) + Vibrant Green `#4EE44E` accent | Newer rule in Master Engineering Handoff (Gate A art direction) |
| 2026-12-21 | UI Icon Pipeline | Clean vector/raster pipelines | **No SVGs** — all 70 icons use real AI-generated raster artwork (`generate_image`) with thick continuous `#1E1514` black outer borders and 100% transparent PNG backgrounds | Explicit user override at Gate A review |
| 2026-12-21 | Food Index Dish Count (3+ per Chef Lv) | GDD §4 lists 29 dishes (Lv 9 & Lv 10 had only 2 each; Fig 6.2 mockup said `24/36`) | **31 dishes total (`>= 3` distinct dishes per Chef level Lv 1–10)**: Lv 1 (4), Lv 2–8 (3 each), Lv 9 (+`Royal Geoduck Sashimi` = 3), Lv 10 (+`Golden Phoenix Truffle Platter` = 3) | Explicit user request at Gate A approval |
| 2026-12-21 | Standalone Individual 3D Models First + Audit Comparison Brief | Batches grouped as scenes | Author & export **every individual furniture piece, seat, table, pot, prop, vehicle & NPC as its own standalone origin-centered `.glb`/`.fbx`** before map placement, push all `.glb`/`.fbx` to GitHub, and maintain **`AUDIT_MODEL_PROMPT.md`** instructing the Audit AI to build its own comparison set | Explicit user directive at Gate B2 & B3 |
| 2026-12-21 | EXP-03 (`EarlyMergeCost`) | Variant B: First 5 Walkers discounted 40% (GDD §8) | Variant B: `-20%` Faster First 3 Merges (Zone 1A checkpoint spawner curve) | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | EXP-04 (`PerkFrequency`) | Variant B: 20s cadence, +75% tip vs 45s, +100% tip (GDD §8) | Variant B: High Cadence `1.5×` (30s vs 45s) | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | EXP-06 (`ShopPromptTiming`) | Variant B: Toast for Auto-Collect after 10 manual dock trips (GDD §8) | Variant B: Soft Non-Blocking Prompt after Zone 1B Unlock | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | PDF Visual References | Figs 1.4, 1.5, 3.1, 4.1, 5.1 broken `<img>` tags in PDF export | Use captions + tables on pp. 5, 7, 10, 12, 14 and working Figs 1.1–1.3 & 6.1–6.4 as visual baseline | Source PDF omitted 5 embedded images during export |
| 2026-12-21 | Audit & Model Viewer | Not in GDD | Deliver standalone **3D Model & Furniture Viewer** (`tools/model_viewer.html` + `assets/exports/catalog.json`) supporting side-by-side Primary vs. Audit Comparison `.glb` inspection + `AUDIT_MODEL_PROMPT.md` | Explicitly requested by user for post-build AI code/model audit |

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

### B. Blender 3D Model Batches (Gate B — All 5 Batches + Standalone Furniture Approved, Exported & Pushed)
| Batch | Scope | Script Path | Export Path | Tri Count | Approval Status | Roblox Asset ID |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| Batch 1 | 6-Plot Night-Market Street, 2 Paifang Archways, Lantern Garlands, Bamboo Alleys, Rear Harbor-to-Cliff Logistics Terrain (19 meshes) | `assets/blender_scripts/batch1_world.py` | `assets/exports/batch1/batch1_world.glb` | `30,072` total (max `8,592`/mesh) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 2 (Shell) | Modular 3-Floor Restaurant Architecture Shell — Zones 1A, 1B, 2, 3 (16 meshes) | `assets/blender_scripts/batch2_architecture.py` | `assets/exports/batch2/batch2_architecture.glb` | `11,104` total (max `2,180`/mesh) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 2B (Indiv.) | **12 Standalone Individual Furniture Pieces** | `assets/blender_scripts/batch2b_furniture.py` | `assets/exports/furniture/*.glb` (12 GLBs) | `7,200` total (max `1,652`/asset) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 3 (Indiv.) | **12 Standalone Pots & Props** (5 Hot Pot Vessels + 7 Props) | `assets/blender_scripts/batch3_props_pots.py` | `assets/exports/batch3/*.glb` (12 GLBs) | `8,428` total (max `1,996`/asset) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 4 (Indiv.) | **13 Standalone Supplier Vehicles** (Walker → Cosmic Spaceship) | `assets/blender_scripts/batch4_vehicles.py` | `assets/exports/batch4/*.glb` (13 GLBs) | `7,288` total (max `1,120`/veh) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 5 (Indiv.) | **4 Standalone R15 Staff Anchor Rigs (Lv 1/4/7/10) + 6 Intermediate Accessories** | `assets/blender_scripts/batch5_staff_rigs.py` | `assets/exports/batch5/*.fbx` (4) + `*.glb` (10) | `7,544` total (max `1,688`/rig) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Viewer Catalog | Unified JSON manifest of all 49 GLBs + 4 FBXs + Audit Comparison slots | `tools/model_viewer.html` | `assets/exports/catalog.json` | 49 GLBs / 4 FBXs | **Built & Pushed** | N/A |

---

## 4. Architecture & Module Index

### A. Build, Test & Tooling Entry Points
- `default.project.json` — Rojo v7 tree mapping `ReplicatedStorage.Shared`, `ServerScriptService.Server`, `StarterPlayer.StarterPlayerScripts.Client`, `Workspace`, `SoundService`.
- `build/ImperialHotPotTycoon.rbxl` — Compiled Rojo place file (`74 KB`, verified clean build with Rojo 7.8.1).
- `tests/run_tests.luau` — Pure Luau unit test suite (`14/14 PASS` via `lune run tests/run_tests.luau`).
- `tools/model_viewer.html` + `tools/README.md` — Interactive Three.js 3D Furniture & Audit Comparison Viewer.
- `AUDIT_MODEL_PROMPT.md` — Final copy-paste handoff prompt for the external Audit AI.

### B. Shared Modules (`src/shared/` → `ReplicatedStorage.Shared`)
- `Types/ProfileTypes.luau` — Strict Luau schemas for `PlayerProfile` (v1), `MergeEventPayload`, `OfflineBankSummary`, and `AICohortReport`.
- `Config/EconomyConfig.luau` — Cash-only (`$`) multiplicative payout formula, 6 room multipliers (`1x`..`60x`), `CustomerLvMult`, 5-Star Mastery (`25/150/750/3000/10000`), Offline Cash Bank, and `FormatCash`/`FormatNumber`.
- `Config/SupplierConfig.luau` — 13 Supplier tiers with exact 10× supply scaling (`10`..`10T`), 4 Zone Checkpoint Spawners (`Lv 1, 4, 8, 11`), `MAX_VISUAL_VEHICLES_PER_PLOT = 10`, anti-soft-lock starter Walker throughput, and EXP-03 `-20%` discount.
- `Config/StaffConfig.luau` — 4 roles × 10 tiers, 4 Visual Anchor Rigs (`Lv 1, 4, 7, 10`) + 6 accessory swaps, Manager passive AFK perk harvest (`15%..60%`), Server speed, and Performer hype bonuses.
- `Config/FoodConfig.luau` — **31 dishes** (`>= 3` per Chef Lv 1–10) + customer-level rarity-biased dish roll engine.
- `Config/PotConfig.luau` — 5 Hot Pot Vessels (`1x, 2.5x, 6x, 18x, 50x`) + 4 Customer-Level weighted pot roll brackets (zero manual pot upgrades).
- `Config/PadConfig.luau` — Acyclic 3-floor sequential Green-Pad expansion DAG (Zone 1A → 1B → 2 → 3) + Checkpoint Spawner definitions + plot local stud offsets.
- `Config/GamepassConfig.luau` — Strictly 4 budget Gamepasses ONLY (`FastWalk 39 R$`, `AutoCollect 49 R$`, `Cash2x 89 R$`, `VIP 129 R$`; ZERO Auto-Merge pass).
- `Config/ExperimentConfig.luau` — All 6 A/B experiments + pure Luau salted FNV-1a 32-bit deterministic bucketing + EXP-04/EXP-05 parameter getters.
- `Net/Remotes.luau` — Central `HotPotRemotes` folder registry for all 27 RemoteEvents + 1 RemoteFunction.

### C. Server Services (`src/server/` → `ServerScriptService.Server`)
- `init.server.luau` — Master server bootstrapper: initializes all 11 services, player join/leave lifecycle, `GetInitialSnapshot`, `RequestUpdateSettings`, `BindToClose`, and unified 4 Hz simulation tick loop.
- `Services/DataService.luau` — Session-locked `UpdateAsync` DataStore persistence (`v1`, key `User_{UserId}`), `pcall` exponential backoff, failed-load save guard (TRAP 4), 180s autosave, `BindToClose` flush, and Offline Cash Bank claim validation.
- `Services/ExperimentService.luau` — Deterministic 6-experiment bucketing on first join + server-only `AnalyticsService` wrappers (`LogOnboardingFunnelStepEvent`, `LogFunnelStepEvent`, `LogCustomEvent`, `LogEconomyEvent`) enforcing compact `CustomField01..03` enums (`< 8,000` combinations, TRAP 6).
- `Services/TelemetryAggregator.luau` — In-memory cohort accumulator generating AI-ready JSON summaries (`5m/15m/30m` retention, median session duration, merges/min, supply idle downtime %, tutorial completion %, gamepass conversion %) ready for external webhook/analytics export.
- `Services/MergeService.luau` — Pure server-authoritative automatic 5-to-1 cascading merge engine for Suppliers (max Lv 13) and Staff (max Lv 10, role-isolated) with zero Merge UI.
- `Services/PlotService.luau` — 6-plot night-market street ownership (`Plot_1..Plot_6` aligned with Batch 1 coords), CollectCash/RearDock/DineHere markers, dynamic `GreenPads` folder with price `BillboardGui`s, `ModelAssets` clone/fallback spawning, and Teleport Home.
- `Services/TycoonPadService.luau` — Server-authoritative Green Pad step validation (ownership, DAG prerequisites, 22-stud distance check, 0.25s debounce, EXP-02 `$0` SuperSimple 5th Walker, EXP-03 `-20%` discount, automatic 5→1 merge broadcast, EXP-06 Zone 1B soft nudge).
- `Services/SupplyChainService.luau` — Supply accrual, EXP-01 A (Manual Stand-to-Collect) vs. B (Slow NPC Hauler), Zone 1B AFK Intake Conveyor automation, rare Golden Parcel `2x` manual burst, anti-soft-lock free Walker, and `FleetSnapshot` broadcasting.
- `Services/DiningService.luau` — Lightweight 4 Hz server state machine (ZERO server `Humanoid`/`PathfindingService`, TRAP 2): seats guests, rolls customer-weighted Dish + Pot, computes multiplicative payout, feeds Unified Level 1 Cashier bank, updates 5-Star Mastery, and emits `DiningVisualEvent` + `FloatingCashPopup`.
- `Services/PerkActivityService.luau` — 100% optional stall-free active perks (Foam Skim, Broth Refill, Boil-Over Save, Companion Bear Plushie, Birthday Swarm `1.5x`, Noodle Dance QTE, DIY Sauce Bar), Manager Lv 2+ passive AFK perk harvesting (`15%..60%`), and 90s-cooldown Bian Lian Stage Show (`+200%` Hype, `+50%` room-wide tips for 25s).
- `Services/MonetizationService.luau` — `MarketplaceService` integration for the 4 budget Gamepasses (`FastWalk` 22.4 studs/s, `AutoCollect`, `Cash2x`, `VIP` +25% cash & +4h offline cap) + server-side purchase prompt & conversion telemetry.
- `Services/CustomerModeService.luau` — Strictly read-only decoupled Playable Customer Mode (TRAP 8): `[DINE HERE!]` entry on any plot, 7-Up 8-Down dip scoring, Spice Tolerance Meter + Sour Plum/Ice Jelly cooldowns, server-wide Spice Challenge Leaderboard, and 1–5 Star Peer Reviews with daily tip caps.

### D. Client Controllers (`src/client/` → `StarterPlayer.StarterPlayerScripts.Client`)
- `init.client.luau` — Single cross-play `ScreenGui` (`CoreUISafeInsets` + responsive `UIScale`), controller bootstrap, initial snapshot sync, and 0.30s proximity detector for Collect Cash, Rear Dock, `[DINE HERE!]`, and active Green Tycoon Pads.
- `Controllers/HUDController.luau` — Strict minimalist HUD: Top-Left Cash pill, Top-Right Star Rating & Guests pills, **EXACTLY 3 left-rail buttons** (`Index`, `Shop`, `More`, `>= 52px`, anchored above mobile thumbstick), contextual bottom-right `Bian Lian Ready!` button, top-center Auto-Merge `5→1` toast, Welcome Back Offline modal, and EXP-06 soft shop nudge. ZERO bottom hotbar; ZERO Merge UI.
- `Controllers/ModalController.luau` — Tabbed Food Index (`Dishes` with `???` locked silhouettes + 5-Star Mastery bars & `Pots` tab), 4-card Gamepass `Shop`, and `More` panel (Music/SFX volume, Low-FX Mobile toggle, Spice Leaderboard, Teleport Home).
- `Controllers/TutorialController.luau` — EXP-02 Variant A (`Simple 30s`) vs. Variant B (`SuperSimple 10s`) non-blocking banner with instant Skip button (never teaches manual hot pot chores).
- `Controllers/VisualFleetController.luau` — Client-side CFrame interpolation for up to 10 supplier vehicles/plot (TRAP 3) across all 4 lanes (Road, Canal, Air, Orbital) + Low-FX mode.
- `Controllers/NPCAnimatorController.luau` — Client-side CFrame waypoint NPC dining animations, 0.5s Gold Lantern Express Elevator shimmer teleport, and 1-Leader + synced follower offsets for Banquet groups (TRAP 2).
- `Controllers/TableVFXController.luau` — Pooled floating cash popups (capped at 15), optional glowing table perk prompts (tap/click to collect instant tip bursts), and Bian Lian stage flash VFX.
- `Controllers/CustomerModeUI.luau` — Playable Customer Mode HUD overlay: 7-Up 8-Down circular timing ring, Spice Tolerance bar with Sour Plum / Ice Jelly cool-down buttons, and 1–5 Star Peer Review drawer.

### E. Network Contract (`ReplicatedStorage.HotPotRemotes`) & Persistence
- **RemoteFunction (1):** `GetInitialSnapshot`
- **Client → Server RemoteEvents (17):** `RequestCollectCash`, `RequestStepPad`, `RequestManualSupplyPickup`, `RequestGoldenParcelPickup`, `RequestClaimOfflineBank`, `RequestTriggerTablePerk`, `RequestStartBianLian`, `RequestCompleteNoodleQTE`, `RequestMixSauceBar`, `RequestTutorialStep`, `RequestUpdateSettings`, `RequestTeleportHome`, `RequestPurchaseGamepass`, `RequestEnterCustomerMode`, `RequestExitCustomerMode`, `RequestCustomerDipResult`, `RequestCustomerCoolDown`, `RequestSubmitPeerReview` (18 total C→S events).
- **Server → Client RemoteEvents (11):** `ProfileSync`, `AutoMergeToast`, `OfflineBankReady`, `SoftShopNudge`, `FleetSnapshot`, `DiningVisualEvent`, `TablePerkSpawned`, `FloatingCashPopup`, `BianLianState`, `CustomerModeState`, `SpiceLeaderboardSync`.
- **DataStore Schema:** `v1` (`ImperialHotPot_PlayerData_v1`, key `User_{UserId}`, `UpdateAsync` session lock).
- **Active A/B Experiments (6):** `EXP-01_SupplyPickup`, `EXP-02_TutorialMode`, `EXP-03_EarlyMergeCost`, `EXP-04_PerkFrequency`, `EXP-05_OfflineRate`, `EXP-06_ShopPromptTiming`.

---

## 5. Traps Hit, Bug Fixes & Decisions

- **2026-12-22 (Green Tycoon Pad Visuals & Client Proximity Trigger):** During Gate C verification, caught that `PlotService` spawned CollectCash/RearDock/DineHere markers while `TycoonPadService` awaited `RequestStepPad` without visible Green Pad parts in `Workspace`. Added `PlotService.RefreshGreenPads` (neon green/gold pads with `BillboardGui` titles & dynamic `$Cost` labels) and client proximity trigger in `src/client/init.client.luau` so the entire 3-floor expansion loop is playable out-of-the-box on first Studio Play.
- **2026-12-22 (Batch 5 Rigged FBX + GLB Dual Export):** Roblox Studio expects rigged staff anchors as `.fbx` (`add_leaf_bones=False`, `FBX_SCALE_UNITS`), while our web Three.js 3D Model Viewer loads `.glb`; `batch5_staff_rigs.py` exports BOTH `.fbx` (Roblox) and `.glb` (Viewer) for each of the 4 staff anchors.
- **2026-12-21 (Batch 3 Pot Broth Occlusion Fix):** Raised colored broth surfaces above solid rim caps and raised metallic dividers above broths on Pots 1–4.
- **2026-12-21 (Blender glTF Export `numpy` Dependency):** Installed `python3-numpy` for system Blender 4.0 `io_scene_gltf2` + added `--export-only` fast path.
- **2026-12-21 (Batch 1 Visual QA Fix):** Added `GroundAlleyTerrain` bamboo alleys + smooth concave lofted `bmesh` Chinese roofs (`build_curved_pagoda_roof`).
- **2026-12-21 (Gate A Raster Override — No SVGs):** Replaced SVG pipeline with AI-generated raster grids (`generate_image`) + transparent alpha extraction + thick `#1E1514` black sticker borders (`512×512` RGBA PNGs).

---

## 6. Reverse-Chronological Changelog

- **2026-12-22 (Step 7 — Gate C Complete: Full Luau Build, 14/14 Lune Tests, Rojo `.rbxl`, 3D Audit Viewer & Final Push):** Exported Batches 4 & 5 (`13` vehicle GLBs + `4` staff FBXs + `4` staff GLBs + `6` accessory GLBs). Built all 30 strict Luau files across `src/shared`, `src/server`, and `src/client`, wired dynamic Green Tycoon Pads + client step triggers, verified 0 syntax errors, passed 14/14 pure Luau unit tests (`lune run tests/run_tests.luau`), built `build/ImperialHotPotTycoon.rbxl` (`74 KB`), built interactive 3D Furniture & Audit Comparison Viewer (`tools/model_viewer.html` + `assets/exports/catalog.json`), finalized `PROJECT_STATE.md` & `AUDIT_MODEL_PROMPT.md`, and pushed everything to `origin/main`.
- **2026-12-22 (Step 6 — Batches 2/2B/3 Exported & Pushed; Batches 4 & 5 Reviewed):** Exported `batch2_architecture.glb`, 12 standalone furniture `.glb`s, and 12 standalone Batch 3 pot/prop `.glb`s. Built & rendered Batch 4 (13 Supplier Vehicles) and Batch 5 (4 R15 Staff Anchors + 6 Accessories).
- **2026-12-21 (Step 1–5):** Toolchain setup, Gate A locked (70 raster icons / 31 dishes), Batch 1 exported (`batch1_world.glb`), Batch 2/2B/3 scripts + `AUDIT_MODEL_PROMPT.md` initialized.
