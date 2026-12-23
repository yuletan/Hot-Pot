# PROJECT_STATE.md — Imperial Hot Pot Tycoon (Roblox v1.0)

> **Living Handoff Document** — Read first in any fresh session. Updated after every completed step, approval gate, spec delta, or bug fix. Precedence: **User Overrides / Spec Deltas > Master Engineering Handoff Prompt > `imperial_hot_pot_tycoon_gdd.pdf`**.

---

## 1. Current Status & Active Gate

- **Active Phase:** **POST-AUDIT REMEDIATION COMPLETE — READY FOR ROBLOX STUDIO IMPORT & RE-AUDIT**
- **Completed:**
  - **APPROVAL GATE A (UI Icons) — APPROVED, LOCKED & PUSHED:** 70 real AI-generated raster transparent `512×512` PNG icons with thick `#1E1514` black sticker outlines (`0` SVGs; 31 dishes = `>= 3` dishes per Chef Lv 1–10).
  - **APPROVAL GATE B (All 5 Blender 3D Batches + Standalone Furniture) — APPROVED, RE-EXPORTED & PUSHED:** **53 exported primary 3D model files** (`49` `.glb` + `4` Roblox-ready rigged `.fbx` anchors) + **24 external Audit AI comparison `.glb`s** staged in `assets/exports/audit_comparison/` for instant side-by-side comparison in `tools/model_viewer.html`. All 43 static standalone GLBs are strictly base-centered at `(0, 0, 0)` (`0.000` stud offset), with connected range hood/plane landing gear/rolling cart/crown badge, clean manifold clipboard, upgraded Yin-Yang & Royal Dragon pots, and embossed 3D `2X` gold crate.
  - **APPROVAL GATE C + EXTERNAL AUDIT REMEDIATION — ALL BLOCKERS, CRITICALS & HIGHS RESOLVED:**
    - 30 strict Luau files parsed cleanly (**0 syntax errors**).
    - Pure Luau unit test suite (`tests/run_tests.luau`): **14 / 14 PASS**.
    - External Audit AI reproduction suite (`tests/audit_repro.luau`): **8 / 8 `ok`** (all 8 reproduced bugs fixed & verified!).
    - Rojo (`7.8.1`) compiled **`build/ImperialHotPotTycoon.rbxl`** cleanly (now includes collidable Night-Market base floor, `SpawnLocation`, Floor 1/2/3 collidable slabs, and working player Gold Lantern Express Elevator!).
- **Blockers:** None (only Studio-side Creator Hub upload of approved PNG Asset IDs, `.glb`/`.fbx` imports into `ReplicatedStorage.ModelAssets`, and 4 live Gamepass IDs remain before public publish).
- **Exact Next Action:** Open `tools/model_viewer.html` locally to compare all 24 Primary vs. Audit AI `.glb` models side-by-side, sync into Roblox Studio, upload approved assets/Gamepass IDs, and optionally re-run the Audit AI on the updated `main` commit.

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
| 2026-12-22 | Late-Game Payout Compression | Uncapped `SupplierTierMult` (`300,000×`) + `$85K` dishes pushed max bills to `~2.6Qa` (past `2^53` when buffed) | Compressed `FoodConfig.BaseValue` (`$15`–`$2,500`) & `SupplierConfig.ValueMult` (`1×`–`120×`, preserving exact 10× supply drops `10`–`10T`) so max buffed bills cap safely in **billions (`~$282B << 2^53`)** | User approved post-audit economy compression |
| 2026-12-22 | `EXP-07_SupplyConsumption` + 2-Layer Mutual Exclusion | 6 experiments ran simultaneously per player; flat `1` supply/serving | Added **`EXP-07_SupplyConsumption`** (A: Flat `1` vs. B: Room-Scaled `1/10/250/2.5K/50K/500K`) + **2-Layer Mutual-Exclusion Router**: every player enrolls in **strictly 2 non-conflicting experiments** (`1` from `L1_Exclusive`: EXP-01/02/03/07 + `1` from `L2_Orthogonal`: EXP-04/05/06); non-enrolled tests stay Control | User approved testing supply consumption and capping concurrency to 1–2 per player |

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
- `prompts/ai_prompts/` — 5 self-contained multi-AI 4-LOD (`VL`/`L`/`M`/`H`) 3D production prompts (`AI_01`..`AI_05` + `README.md`) covering 83 individual modular pieces + full Night-Market Street World Map leaving 6 empty player plot pads.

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
- **Client → Server RemoteEvents (19):** `RequestCollectCash`, `RequestStepPad`, `RequestManualSupplyPickup`, `RequestGoldenParcelPickup`, `RequestClaimOfflineBank`, `RequestTriggerTablePerk`, `RequestStartBianLian`, `RequestCompleteNoodleQTE`, `RequestMixSauceBar`, `RequestTutorialStep`, `RequestUpdateSettings`, `RequestTeleportHome`, `RequestUseElevator`, `RequestPurchaseGamepass`, `RequestEnterCustomerMode`, `RequestExitCustomerMode`, `RequestCustomerDipResult`, `RequestCustomerCoolDown`, `RequestSubmitPeerReview`.
- **Server → Client RemoteEvents (13):** `ProfileSync`, `PlotAssigned`, `GuestCountsSync`, `AutoMergeToast`, `OfflineBankReady`, `SoftShopNudge`, `FleetSnapshot`, `DiningVisualEvent`, `TablePerkSpawned`, `FloatingCashPopup`, `BianLianState`, `CustomerModeState`, `SpiceLeaderboardSync`.
- **DataStore Schema:** `v1` (`ImperialHotPotTycoon_v1`, key `User_{UserId}`, `UpdateAsync` session lock with strict `lockAcquired` guard + dense zero-filled tier arrays).
- **Active A/B Experiments (6):** `EXP-01_SupplyPickup`, `EXP-02_TutorialMode`, `EXP-03_EarlyMergeCost`, `EXP-04_PerkFrequency`, `EXP-05_OfflineRate`, `EXP-06_ShopPromptTiming`.

---

## 5. Traps Hit, Bug Fixes & Decisions

- **2026-12-22 (Post-Audit Remediation — B1/B2, C1–C4, High 1–7, Mediums & 3D Models):**
  - **B1/B2:** Added collidable `NightMarketBaseFloor`, `SpawnLocation`, per-plot Floor 1/2/3 slabs, and player-usable Gold Lantern Express Elevator (`RequestUseElevator`) in `PlotService.luau` + `src/client/init.client.luau`.
  - **C1/C2:** Fixed `DataService.LoadPlayer` to verify explicit `lockAcquired` (retried then kicked without ever marking `loadSucceeded=true`), converted `Suppliers`/`Staff`/`DiscoveredPots` to dense zero-filled arrays (zero DataStore gaps), added `inFlightSaves` wait in `BindToClose`, and auto-credited unclaimed Offline Bank on leave.
  - **C3/C4:** Server-timed Customer Mode dips from `SessionStartClock`, blocked own-plot dining, capped streak & session dips, added explicit `EXIT` button in `CustomerModeUI`, and enforced `isFiniteNumber` (`NaN`/`Inf` rejection) on every numeric remote.
  - **High 1–7 & Mediums:** Gated Noodle QTE & Sauce Bar behind unlocked pads + active server prompts + range checks; persisted `SpawnerPurchaseCounts` & flattened hire curve (`1.12x` capped at 30 steps); fixed client startup race via `PlotAssigned` + retry; keyed `AnalyticsService` custom fields by `.Name` string + logged `ZoneProgression` Step 1 + periodic 300s `FlushWebhookAsync`; fixed EXP-01 hauler to exact `20%`; replaced single-table `RollingCashPerMin` with 60s restaurant-wide ledger; added live `GuestCountsSync`, `SoundService` `MusicGroup`/`SFXGroup`, `0.85` min `UIScale` (`>= 52.7px` mobile touch targets), `UserOwnsGamePassAsync` re-verification, non-clobbering `StarRating`, and real Nail Salon (`+15%` tips / faster turn) & Delivery Robot (`+20%` speed) effects.
  - **3D Models:** Added `center_origin_to_base` in `blender_common.py` so all 43 static standalone GLBs have exact `(0,0,0)` base center; fixed `Furn_KitchenPassRange` hood risers, Plane 11/12 landing gear struts, `Prop_RollingCart` posts/handle, `Acc_VIPClipboard` open edges, `Acc_DragonCrownRankBadge` gap, `Pot_02_YinYang` dual-broth split, `Pot_05_RoyalDragonBanquet` open broth + twin dragons, and `Prop_SupplyCrate_Gold2x` 3D `2X` badge.
- **2026-12-22 (Green Tycoon Pad Visuals & Client Proximity Trigger):** Added `PlotService.RefreshGreenPads` and client proximity trigger in `src/client/init.client.luau`.
- **2026-12-22 (Batch 5 Rigged FBX + GLB Dual Export):** Exported BOTH `.fbx` (Roblox) and `.glb` (Viewer) for each of the 4 staff anchors.
- **2026-12-21 (Gate A Raster Override — No SVGs):** Replaced SVG pipeline with AI-generated raster grids + transparent alpha extraction + thick `#1E1514` black sticker borders (`512×512` RGBA PNGs).

---

## 6. Reverse-Chronological Changelog

- **2026-12-23 (Step 11 — 5-AI Modular 4-LOD Batches Downloaded, Unzipped, Audited & Pushed):** Connected Google Drive plugin and downloaded all 5 batch `.zip` archives (`75 MB`), extracted cleanly into `assets/ai_batches/batch_a..batch_e` (**336 valid `.glb` files across 84 assets × 4 LODs**, **0** meshes over Roblox's 20K cap, **100%** monotonic `VL < L < M < H`, **0** static origin errors, plus 84 renders & 5 manifests). Generated unified `assets/ai_batches/catalog_4lod.json` and interactive 4-LOD Three.js viewer `tools/lod_viewer.html`; pushed all assets to `origin/main`.
- **2026-12-22 (Step 10 — 5-AI Modular 4-LOD Prompt Suite Committed & Pushed):** Authored 5 completely self-contained multi-AI Blender Python (`bpy`) 4-LOD (`VL`/`L`/`M`/`H`) production prompts under `prompts/ai_prompts/` (`AI_01` Architecture/Carpets/Screens/Elevators [22], `AI_02` Separate Tables/Chairs/Counters/Stations [20], `AI_03` Pots/Hero Dishes/Props/Crates/Pads [18], `AI_04` 13 Vehicles + 4 R15 Staff Rigs + 6 Accessories [23], `AI_05` Full Night-Market Street & Rear Logistics World Map leaving 6 empty `48×52` plot pads) with mandatory `1920×1080` side-by-side 4-LOD PNG render specs and JSON manifests; pushed to `origin/main`.
- **2026-12-22 (Step 9 — Economy Compression, EXP-07, 2-Layer Experiment Isolation & Side-by-Side Comparison Sheets):** Compressed `FoodConfig` (`$15`–`$2,500`) & `SupplierConfig.ValueMult` (`1×`–`120×`) so max buffed bills cap safely in billions (`<< 2^53`); added `EXP-07_SupplyConsumption` (flat `1` vs. room-scaled `1..500K`) + 2-Layer Mutual-Exclusion Router (`L1_Exclusive` ∩ `L2_Orthogonal` = strictly 2 non-conflicting tests/player, all 7 experiments reported cleanly in `CustomField01..03` = 48 combinations); passed **15/15** unit tests & **8/8** audit repros; rendered 4 side-by-side Primary vs. Audit AI Cycles studio sheets (`assets/renders/comparison/comparison_01..04.png`); rebuilt `.rbxl` and pushed to `origin/main`.
- **2026-12-22 (Step 8 — Post-Audit Remediation & Audit Comparison Integration):** Integrated the Audit AI's 24 comparison `.glb`s (`assets/exports/audit_comparison/`) and `tests/audit_repro.luau`. Fixed every Blocker (B1–B2), Critical (C1–C4), High (1–7), Medium, and 3D model origin/geometry issue. Verified **8/8 `ok`** on `tests/audit_repro.luau`, **14/14 PASS** on `tests/run_tests.luau`, **0 syntax errors**, rebuilt `build/ImperialHotPotTycoon.rbxl`, updated `catalog.json`, and pushed to `origin/main`.
- **2026-12-22 (Step 7 — Gate C Complete):** Exported Batches 4 & 5, built all 30 strict Luau files, 14/14 Lune tests, Rojo `.rbxl`, 3D Audit Viewer, and `AUDIT_MODEL_PROMPT.md`.
- **2026-12-22 (Step 6 — Batches 2/2B/3 Exported & Pushed; Batches 4 & 5 Reviewed):** Exported `batch2_architecture.glb`, 12 standalone furniture `.glb`s, and 12 Batch 3 pot/prop `.glb`s; built & rendered Batches 4 & 5.
- **2026-12-21 (Step 1–5):** Toolchain setup, Gate A locked (70 raster icons / 31 dishes), Batch 1 exported, Batch 2/2B/3 scripts + `AUDIT_MODEL_PROMPT.md` initialized.
