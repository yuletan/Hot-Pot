# PROJECT_STATE.md — Imperial Hot Pot Tycoon (Roblox v1.0)

> **Living Handoff Document** — Read first in any fresh session. Updated after every completed step, approval gate, spec delta, or bug fix. Precedence: **User Overrides / Spec Deltas > Master Engineering Handoff Prompt > `imperial_hot_pot_tycoon_gdd.pdf`**.

---

## 1. Current Status & Active Gate

- **Active Phase:** **APPROVAL GATE B — BATCH 4 (13 VEHICLES) & BATCH 5 (4 STAFF RIGS + 6 PROPS) PAUSED FOR USER REVIEW**
- **Completed:**
  - **APPROVAL GATE A — APPROVED & LOCKED:** 70 real raster transparent thick-outlined PNG icons (31 dishes, `>= 3` dishes per Chef level Lv 1–10).
  - **APPROVAL GATE B — EXPORTED & PUSHED TO GITHUB (`yuletan/Hot-Pot`):**
    - `assets/exports/batch1/batch1_world.glb` (19 meshes, `30,072` tris)
    - `assets/exports/batch2/batch2_architecture.glb` (16 modular 3-floor meshes, `11,104` tris)
    - `assets/exports/furniture/*.glb` (**12 standalone furniture GLBs**, `7,200` total tris)
    - `assets/exports/batch3/*.glb` (**12 standalone Hot Pot Vessels & Props GLBs**, `8,428` total tris)
  - Created living **`AUDIT_MODEL_PROMPT.md`** at repo root for the external Audit AI.
  - Built & rendered **Batch 4 (`batch4_vehicles.py`)**: **13 standalone Supplier Vehicles** (`7,288` total tris, max `1,120` tris).
  - Built & rendered **Batch 5 (`batch5_staff_rigs.py`)**: **4 R15 Staff Anchor Rigs (`Lv 1, 4, 7, 10`) + 6 Intermediate Accessories** (`7,544` total tris, max `1,688` tris).
- **In Progress:** Awaiting user review & sign-off on **Batch 4** and **Batch 5** before final `.glb`/`.fbx` export.
- **Blockers:** Gate B4/B5 human-in-the-loop pause (no Batch 4/5 exports yet until approved).
- **Exact Next Action:** Upon approval of Batches 4 & 5, export all 13 Batch 4 `.glb`s + 4 Batch 5 `.fbx`/`.glb`s + 6 accessory `.glb`s, push them to GitHub, and build **Gate C (Full Rojo + Luau Server/Client Architecture, 6-Experiment A/B Telemetry, Pure Luau Unit Tests via Lune, and Standalone 3D Model & Furniture Comparison Viewer)**.

---

## 2. Spec Deltas vs. Original Prompt / GDD PDF

| Date | Area | Original GDD Rule | New Approved Rule | Reason |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-21 | UI Color Palette | Outline Charcoal `#211716` (GDD §6) | Bold Charcoal `#1E1514` (`2–3px` outlines) + Vibrant Green `#4EE44E` accent | Newer rule in Master Engineering Handoff (Gate A art direction) |
| 2026-12-21 | UI Icon Pipeline | Clean vector/raster pipelines | **No SVGs** — all 70 icons use real AI-generated raster artwork (`generate_image`) with thick continuous `#1E1514` black outer borders and 100% transparent PNG backgrounds | Explicit user override at Gate A review |
| 2026-12-21 | Food Index Dish Count (3+ per Chef Lv) | GDD §4 lists 29 dishes (Lv 9 & Lv 10 had only 2 each; Fig 6.2 mockup said `24/36`) | **31 dishes total (`>= 3` distinct dishes per Chef level Lv 1–10)**: Lv 1 (4), Lv 2–8 (3 each), Lv 9 (+`Royal Geoduck Sashimi` = 3), Lv 10 (+`Golden Phoenix Truffle Platter` = 3) | Explicit user request at Gate A approval |
| 2026-12-21 | Standalone Individual 3D Models First + Audit Comparison Brief | Batches grouped as scenes | Author & export **every individual furniture piece, seat, table, pot, prop, vehicle & NPC as its own standalone origin-centered `.glb`/`.fbx`** before map placement, push all `.glb`/`.fbx` to GitHub, and maintain **`AUDIT_MODEL_PROMPT.md`** instructing the Audit AI to build its own comparison set | Explicit user directive at Gate B2 & B3 |
| 2026-12-21 | EXP-03 (`EarlyMergeCost`) | Variant B: First 5 Walkers discounted 40% (GDD §8) | Variant B: `-20%` Faster First 3 Merges (Zone 1A curve) | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | EXP-04 (`PerkFrequency`) | Variant B: 20s cadence, +75% tip vs 45s, +100% tip (GDD §8) | Variant B: High Cadence `1.5×` (30s vs 45s) | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | EXP-06 (`ShopPromptTiming`) | Variant B: Toast for Auto-Collect after 10 manual dock trips (GDD §8) | Variant B: Soft Non-Blocking Prompt after Zone 1B Unlock | Newer rule in Master Engineering Handoff (§1) |
| 2026-12-21 | PDF Visual References | Figs 1.4, 1.5, 3.1, 4.1, 5.1 broken `<img>` tags in PDF export | Use captions + tables on pp. 5, 7, 10, 12, 14 and working Figs 1.1–1.3 & 6.1–6.4 as visual baseline | Source PDF omitted 5 embedded images during export |
| 2026-12-21 | Audit & Model Viewer | Not in GDD | Deliver standalone **3D Model & Furniture Viewer** (`tools/model_viewer.html`) supporting side-by-side Primary vs. Audit Comparison `.glb` inspection + `AUDIT_MODEL_PROMPT.md` | Explicitly requested by user for post-build AI code/model audit |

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

### B. Blender 3D Model Batches (Gate B — Standalone Assets First)
| Batch | Scope | Script Path | Export Path | Tri Count | Approval Status | Roblox Asset ID |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- |
| Batch 1 | 6-Plot Night-Market Street, 2 Paifang Archways, Lantern Garlands, Bamboo Alleys, Rear Harbor-to-Cliff Logistics Terrain (19 meshes) | `assets/blender_scripts/batch1_world.py` | `assets/exports/batch1/batch1_world.glb` | `30,072` total (max `8,592`/mesh) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 2 (Shell) | Modular 3-Floor Restaurant Architecture Shell — Zones 1A, 1B, 2, 3 (16 meshes) | `assets/blender_scripts/batch2_architecture.py` | `assets/exports/batch2/batch2_architecture.glb` | `11,104` total (max `2,180`/mesh) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 2B (Indiv.) | **12 Standalone Individual Furniture Pieces** | `assets/blender_scripts/batch2b_furniture.py` | `assets/exports/furniture/*.glb` (12 GLBs) | `7,200` total (max `1,652`/asset) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 3 (Indiv.) | **12 Standalone Pots & Props** (5 Hot Pot Vessels + 7 Props) | `assets/blender_scripts/batch3_props_pots.py` | `assets/exports/batch3/*.glb` (12 GLBs) | `8,428` total (max `1,996`/asset) | **Approved, Exported & Pushed** | TBD (Studio Import) |
| Batch 4 (Indiv.) | **13 Standalone Supplier Vehicles** (Walker → Cosmic Spaceship) | `assets/blender_scripts/batch4_vehicles.py` | `assets/exports/batch4/*.glb` (pending) | `7,288` total (max `1,120`/veh) | **Draft (Awaiting Gate B4)** | TBD |
| Batch 5 (Indiv.) | **4 Standalone Staff Anchor Rigs (Lv 1/4/7/10) + 6 Intermediate Accessories** | `assets/blender_scripts/batch5_staff_rigs.py` | `assets/exports/batch5/*.fbx` + `*.glb` (pending) | `7,544` total (max `1,688`/rig) | **Draft (Awaiting Gate B5)** | TBD |

---

## 4. Architecture & Module Index

*Planned modules (will be populated with verified contracts & schemas in Gate C):*

- **Audit & Model Viewer Brief:** `AUDIT_MODEL_PROMPT.md` (living prompt for external Audit AI)
- **Rojo Config:** `default.project.json` (`ReplicatedStorage.Shared`, `ServerScriptService.Server`, `StarterPlayer.StarterPlayerScripts.Client`)
- **Shared Configs (`src/shared/Config/`):** `EconomyConfig.luau`, `SupplierConfig.luau`, `StaffConfig.luau`, `FoodConfig.luau`, `PotConfig.luau`, `PadConfig.luau`, `GamepassConfig.luau`, `ExperimentConfig.luau`
- **Shared Types & Net (`src/shared/`):** `Types/ProfileTypes.luau`, `Net/Remotes.luau`
- **Server Services (`src/server/Services/`):** `DataService.luau`, `ExperimentService.luau`, `TelemetryAggregator.luau`, `PlotService.luau`, `TycoonPadService.luau`, `MergeService.luau`, `SupplyChainService.luau`, `DiningService.luau`, `PerkActivityService.luau`, `MonetizationService.luau`, `CustomerModeService.luau`
- **Client Controllers (`src/client/Controllers/`):** `HUDController.luau`, `ModalController.luau`, `TutorialController.luau`, `VisualFleetController.luau`, `NPCAnimatorController.luau`, `TableVFXController.luau`, `CustomerModeUI.luau`
- **DataStore Schema Version:** `v1` (Key: `User_{UserId}`, session-locked `UpdateAsync` / ProfileStore pattern)
- **Active A/B Experiments:** `EXP-01_SupplyPickup`, `EXP-02_TutorialMode`, `EXP-03_EarlyMergeCost`, `EXP-04_PerkFrequency`, `EXP-05_OfflineRate`, `EXP-06_ShopPromptTiming`

---

## 5. Traps Hit, Bug Fixes & Decisions

- **2026-12-22 (Batch 5 Rigged FBX + GLB Dual Export):** Roblox Studio expects rigged staff anchors as `.fbx` (`add_leaf_bones=False`, `FBX_SCALE_UNITS`), while our web Three.js 3D Model Viewer loads `.glb` effortlessly; `batch5_staff_rigs.py` exports BOTH `.fbx` (Roblox) and `.glb` (Viewer) for each anchor rig once approved.
- **2026-12-21 (Batch 3 Pot Broth Occlusion Fix):** Initial Batch 3 render showed solid rim caps occluding the red Mala/orange Tomato/creamy Bone broths on Pots 1–4. Fixed by raising broth surfaces cleanly above the rim cap and raising metallic dividers above the broth.
- **2026-12-21 (Blender glTF Export `numpy` Dependency):** Installed `sudo apt-get install python3-numpy` for system Blender 4.0 `io_scene_gltf2` + added `--export-only` fast path.
- **2026-12-21 (Batch 1 Visual QA Fix):** Added `GroundAlleyTerrain` bamboo alleys + smooth concave lofted `bmesh` Chinese roofs (`build_curved_pagoda_roof`).
- **2026-12-21 (Gate A Raster Override — No SVGs):** Replaced SVG pipeline with AI-generated raster grids (`generate_image`) + transparent alpha extraction + thick `#1E1514` black sticker borders (`512×512` RGBA PNGs).

---

## 6. Reverse-Chronological Changelog

- **2026-12-22 (Step 6 — Batches 2/2B/3 Exported & Pushed to GitHub; Batches 4 & 5 Ready):** Exported `batch2_architecture.glb`, 12 standalone furniture `.glb`s, and 12 standalone Batch 3 pot/prop `.glb`s. Built & rendered Batch 4 (13 Supplier Vehicles, 7,288 tris) and Batch 5 (4 R15 Staff Anchor Rigs + 6 Accessories, 7,544 tris). Committed & pushed all approved icons, scripts, renders, and 26 exported `.glb` files to `origin/main`. Paused at Gate B4/B5.
- **2026-12-21 (Step 5 — Standalone Furniture Catalog, Batch 3 & `AUDIT_MODEL_PROMPT.md`):** Authored `AUDIT_MODEL_PROMPT.md`, `batch2b_furniture.py`, and `batch3_props_pots.py`.
- **2026-12-21 (Step 1–4):** Toolchain setup, Gate A locked (70 raster icons / 31 dishes), Batch 1 exported (`batch1_world.glb`), Batch 2 architecture shell built.
