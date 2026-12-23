# PROJECT_STATE.md — Imperial Hot Pot Tycoon (Roblox v1.0)

> **Living Handoff Document** — Read first in any fresh session. Updated after every completed step, approval gate, spec delta, or bug fix. Precedence: **User Overrides / Spec Deltas > Master Engineering Handoff Prompt > `imperial_hot_pot_tycoon_gdd.pdf`**.

---

## 1. Current Status & Active Gate

- **Active Phase:** **FULL 6-PLOT WORLD ASSEMBLED, ZERO-OVERLAP VERIFIED & 480p RENDERED — READY FOR ROBLOX STUDIO IMPORT & PUBLISH**
- **Completed:**
  - **APPROVAL GATE A (UI Icons) — APPROVED, LOCKED & PUSHED:** 70 real AI-generated raster transparent `512×512` PNG icons with thick `#1E1514` black sticker outlines (`0` SVGs; 31 dishes = `>= 3` dishes per Chef Lv 1–10).
  - **5-AI MODULAR 4-LOD ASSET LIBRARY (Batches A–E) — COLLAGED, WIRED, ZERO-OVERLAP & FULL-MAP RENDERED:**
    - Rendered **11 crisp 480p (`854×480`) contact collages** (`assets/collages_480p/`) showcasing all **84 models** (`336` verified `.glb` meshes across `VL/L/M/H`).
    - Eliminated all spatial overlaps across all 3 floors (**`0` unintended overlaps** via OBB-vs-circle audit across 179 pieces/maxed plot), flipped `Decor_NeonStorefrontSign` (`YawDeg: 90 → -90`) so neon faces the street, aligned elevator/cashier/staff anchors (`(-17.5, y, 19.5)` / `(-11.0, y, -8.5)`), and sized `NightMarketBaseFloor` invisibly to `166×2×230` when `Map_NightMarket` is mounted so recessed Canals remain open.
    - Assembled the full live 6-plot server + 24 logistics vehicles + 24 staff rigs verbatim from `PadConfig.luau` via `tools/render_full_map_480p.py` and rendered **8 multi-angle 480p (`854×480`) Cycles shots** (`assets/renders_full_map/`).
  - **APPROVAL GATE C + AUDIT REMEDIATION — ALL CHECKS GREEN:**
    - **33 / 33** Luau files compile with **0 syntax errors**.
    - Pure Luau unit test suite (`tests/run_tests.luau`): **17 / 17 PASS**.
    - External Audit AI reproduction suite (`tests/audit_repro.luau`): **8 / 8 `ok`**.
    - Rojo (`7.8.1`) compiled **`build/ImperialHotPotTycoon.rbxl`** (`103 KB`).
- **Blockers:** None — only the **4 Roblox Studio / Creator Hub manual steps** remain (import chosen LOD `.glb` tiers into `ReplicatedStorage.ModelAssets`, upload the 70 approved PNG icons & paste `IconAssetId`s, create & paste the 4 live Gamepass IDs in `GamepassConfig.luau`, and enable Studio API Services / publish).
- **Exact Next Action:** Open `build/ImperialHotPotTycoon.rbxl` in Roblox Studio, complete the 4 Creator Hub / import steps above, run a quick live Studio playtest, and publish.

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

---

## 4. Architecture & Module Index

### A. Build, Test & Tooling Entry Points
- `default.project.json` — Rojo v7 tree mapping `ReplicatedStorage.Shared`, `ServerScriptService.Server`, `StarterPlayer.StarterPlayerScripts.Client`, `Workspace`, `SoundService`.
- `build/ImperialHotPotTycoon.rbxl` — Compiled Rojo place file (`103 KB`, verified clean build with Rojo 7.8.1).
- `tests/run_tests.luau` — Pure Luau unit test suite (`17/17 PASS` via `lune run tests/run_tests.luau`).
- `tests/audit_repro.luau` — External Audit AI end-to-end server reproduction suite (`8/8 ok`).
- `tools/lod_viewer.html` + `tools/README.md` — Interactive Three.js 4-LOD Inspector for all 84 models (`VL / L / M / H`).
- `prompts/ai_prompts/` — 5 self-contained multi-AI 4-LOD production prompts (`AI_01`..`AI_05` + `README.md`).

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

- **2026-12-23 (Step 13 — Full 6-Plot World Assembly, Zero-Overlap Floorplan & 8 Multi-Angle 480p Previews):** Fixed all modular spatial overlaps across Floors 1–3 (`0` unintended overlaps via OBB-vs-circle audit on 179 pieces/maxed plot), flipped `Decor_NeonStorefrontSign` (`YawDeg: 90 → -90`) to face the avenue, relocated elevator core to front-north `(-17.5, y, 19.5)` and updated `PlotService` & `NPCAnimatorController` cashier/staff/elevator anchors, sized `NightMarketBaseFloor` invisibly to `166×2×230` when `Map_NightMarket` is mounted so recessed Canals remain open, built `tools/render_full_map_480p.py`, rendered 8 multi-angle 480p (`854×480`) Cycles shots (`assets/renders_full_map/`), verified **17/17** unit tests & **8/8** `audit_repro` & **33/33** syntax OK, rebuilt `build/ImperialHotPotTycoon.rbxl` (`103 KB`), and pushed to `origin/main`.
- **2026-12-23 (Step 12 — 480p Collages, Legacy Cleanup & Full 84-Model 4-LOD Code Integration):** Rendered 4 missing Batch A hero tiles and generated 11 480p (`854×480`) collages (`assets/collages_480p/`); deleted all old prototype models, Blender scripts, renders, and legacy viewer (`assets/exports/`, `assets/blender_scripts/`, `assets/renders/`, `tools/model_viewer.html`); created `src/shared/Config/AssetCatalog.luau` and wired all **84/84** canonical 4-LOD models modularly across `PadConfig`, `PlotService`, `DiningService`, `VisualFleetController`, `NPCAnimatorController`, `TableVFXController`, and `init.client.luau`; verified **17/17** unit tests, **8/8** `audit_repro`, **33/33** Luau syntax compile, rebuilt `build/ImperialHotPotTycoon.rbxl` (`102 KB`), and pushed to `origin/main`.
- **2026-12-23 (Step 11 — 5-AI Modular 4-LOD Batches Downloaded, Unzipped, Audited & Pushed):** Downloaded all 5 batch `.zip` archives from Google Drive into `assets/ai_batches/batch_a..batch_e` (84 assets, 336 `.glb`s, 0 errors), built `catalog_4lod.json` & `tools/lod_viewer.html`, and pushed to `origin/main`.
- **2026-12-22 (Step 10 — 5-AI Modular 4-LOD Prompt Suite):** Authored `prompts/ai_prompts/AI_01..AI_05` + `README.md`.
- **2026-12-22 (Step 9 — Economy Compression, EXP-07 & 2-Layer Experiment Isolation):** Compressed late-game economy (`<< 2^53`), added `EXP-07_SupplyConsumption` + 2-layer mutual-exclusion router (2 non-conflicting tests/player).
- **2026-12-22 (Step 8 — Post-Audit Remediation):** Fixed all Audit Report Blockers, Criticals, Highs & Mediums (`8/8 ok` on `tests/audit_repro.luau`).
- **2026-12-21 (Step 1–7):** Toolchain setup, Gate A approved (70 raster icons / 31 dishes), initial Rojo/Luau full game architecture (`30` Luau files), unit tests, and Rojo `.rbxl` build.
