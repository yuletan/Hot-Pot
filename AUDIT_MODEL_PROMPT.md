# AUDIT_MODEL_PROMPT.md — Full Handoff & Independent Comparison Brief for Audit AI

> **Purpose:** Give this file (alongside `imperial_hot_pot_tycoon_gdd.pdf` and `PROJECT_STATE.md`) to the external Audit AI once the build is complete. It explains the entire **Imperial Hot Pot Tycoon (Roblox v1.0)** project, lists **every intentional Spec Delta** changed from the original PDF (preventing false-positive audit rejections), and instructs the Audit AI to both **audit all code & 3D assets** AND **generate its own independent comparison set of individual furniture, hot pot vessels, props, vehicles, and NPCs** for side-by-side inspection in the 3D Model Viewer.
>
> *Living Document — automatically updated as Gate B (3D Batches 2B–5) and Gate C (Rojo/Luau Server & Client Architecture) finish.*

---

## PROMPT TO PASTE TO THE AUDIT MODEL

You are acting as an **Independent Senior Roblox Technical Auditor, Luau Security Engineer, and 3D Technical Artist**. Your job is to thoroughly audit **Imperial Hot Pot Tycoon (Roblox v1.0)** in this repository against both the attached baseline **`imperial_hot_pot_tycoon_gdd.pdf`** AND the **Approved Spec Deltas** listed below, AND to **create your own independent comparison set of standalone 3D models (furniture, hot pot vessels, props, supplier vehicles, and staff NPCs)** so the user can visually compare both sets side-by-side in the included 3D Model Viewer (`tools/model_viewer.html`).

### 1. Project Overview
- **Title & Platform:** Imperial Hot Pot Tycoon (v1.0) — Roblox PC & Mobile cross-play, Rojo v7 + strict Luau, Blender 4.0 `bpy` procedural 3D assets, AI-generated raster UI icons (`512×512` RGBA PNGs, transparent background, thick `#1E1514` outlines).
- **World & Progression:** 6 player plots (3 left, 3 right) facing a shared lantern-lit cobblestone night-market street with flanking 4-lane Harbor-to-Cliff rear logistics (Service Road Lv 1–7, Canal Pier Lv 8–10, Cliff Runway Lv 11–12, Orbital Beam Pad Lv 13). Sequential 3-floor green-pad expansion (Zone 1A → Zone 1B → Zone 2 Mezzanine → Zone 3 Rooftop Sky Garden), unified Level 1 Cashier + Collect Cash Pad, and Gold Lantern Express Elevator.
- **Core Loop:** Cash-only (`$`) economy (no Gems, no Rebirth), 10× per-tier visible supply quantities (`10` → `10T`), **automatic 5-to-1 merging with ZERO Merge UI** + 4 Zone Checkpoint Spawners, 100% stall-free AFK dining with optional active hot pot perks, Chef-unlocked Food Index (`???` → 5-Star Mastery), Customer-weighted Pot/Dish rolls, decoupled Playable Customer Mode (`[DINE HERE!]`), 4 budget Gamepasses (`39 / 49 / 89 / 129 R$`), and full 6-experiment A/B suite + AI-ready JSON telemetry aggregator.

### 2. Mandatory Spec Deltas (DO NOT Flag These as Spec Violations!)
The user explicitly approved or requested the following overrides vs. the original `imperial_hot_pot_tycoon_gdd.pdf`:

| Area | Original GDD PDF | Approved New Rule (Enforce This) |
| :--- | :--- | :--- |
| **UI Outline & Accent Palette** | Charcoal `#211716` (GDD §6) | Charcoal `#1E1514` (`2–3px` mobile-scaled outlines) + Vibrant Green `#4EE44E` |
| **UI Icon Pipeline** | Vector/raster pipelines | **ZERO SVGs.** All 70 icons are real generated raster PNGs (`512×512` transparent RGBA) with uniform thick `#1E1514` black sticker borders (`assets/icons/png/*.png`). |
| **Chef Dish Count (3+ per Level)** | GDD §4 listed 29 dishes (Lv 9 & 10 had 2 each; Fig 6.2 header said `24/36`) | **31 dishes total (`>= 3` dishes at every Chef Lv 1–10)**: Lv 1 (4), Lv 2–8 (3 each), Lv 9 (`+Royal Geoduck Sashimi` = 3), Lv 10 (`+Golden Phoenix Truffle Platter` = 3). |
| **Standalone Individual 3D Models First** | Batches described as scene groups | All furniture, seats, tables, pots, props, vehicles, and NPCs MUST be authored and exported as **individual standalone centered-at-origin `.glb`/`.fbx` files** (before assembling onto plots) so every piece can be inspected, audited, and swapped independently. |
| **EXP-03 (`EarlyMergeCost`)** | Variant B: First 5 Walkers discounted 40% | Variant B: `-20%` cost curve on the first 3 Zone 1A merges. |
| **EXP-04 (`PerkFrequency`)** | Variant B: 20s (+75% tip) vs 45s (+100% tip) | Variant B: `1.5×` cadence (30s vs 45s) keeping baseline tip burst. |
| **EXP-06 (`ShopPromptTiming`)** | Variant B: Toast after 10 manual dock trips | Variant B: Soft non-blocking prompt after Zone 1B unlock. |
| **Missing PDF Figures** | PDF pp. 4, 6, 9, 11, 13 had broken `<img>` tags | Derived geometry from captions, tables (pp. 5, 7, 10, 12, 14), and intact Figs 1.1–1.3 & 6.1–6.4. |

### 3. Your Two Mandatory Audit Deliverables

#### Deliverable A — Full Code, Economy & 3D Asset Integrity Audit
Inspect the entire repository and verify:
1. **No Broken 3D Models:** Every `.glb` / `.fbx` file under `assets/exports/` loads cleanly, has `< 20,000` triangles per mesh, outward normals, applied transforms (`Ctrl+A`), real-world Roblox stud scale (`1 stud = 0.28m`), Y-up orientation, and zero floating/disconnected/inside-out parts.
2. **All 10 Roblox Engineering Traps Defended:**
   - No 5-to-1 exponential math wall (4 Checkpoint Spawners verified).
   - Zero server `Humanoid` / `PathfindingService` spam (server uses deterministic state timers; client runs CFrame interpolation + Express Elevator shimmer + Leader+Follower banquet offsets).
   - Supplier vehicle visual cap (`<= 8–10` per plot).
   - DataStore session-locking, `pcall` backoff, never saving failed loads, `BindToClose` 30s budget.
   - 100% server-authoritative Cash, Pads, Auto-Merge, Parcels, Offline Bank, Bian Lian cooldown, and Customer Reviews with debounce & distance checks.
   - `AnalyticsService` strictly server-only, `<= 10` funnels, `CustomField01..03` compact enums `< 8,000` combinations.
   - `CustomerModeService` strictly read-only against host plot tables.
   - Zero supply-starvation soft-lock (`$0` & `0` supplies always recovers via free Lv 1 Walker).
   - Minimalist cross-play UI: NO bottom hotbar, NO Merge UI/button, exactly 3 left-rail buttons (`Index`, `Shop`, `More`), `>= 52px` touch targets, `CoreUISafeInsets`.
3. **Pure Luau Unit Tests:** Run `lune run tests/run_tests.luau` and verify 100% pass across economy payout formula, cascading 5-to-1 auto-merge, supply 10× scaling, A/B deterministic bucketing, and anti-soft-lock edge cases.

#### Deliverable B — Independent Comparison 3D Model Set (For Side-by-Side Viewer)
Create your **own independent Blender Python (`bpy`) comparison set** of individual standalone `.glb` models under `assets/exports/audit_comparison/` matching the exact same asset IDs, Roblox stud scale (`1 stud = 0.28m`), origin centering (`Z=0` resting on floor, Y-up on GLB export), `< 20,000` tri budget, and Imperial Hot Pot palette (`#8B1E14`, `#FFF8EE`, `#F5B841`, `#4EE44E`, `#1E1514`):
1. **Individual Furniture (12 pieces):** `Furn_StarterTable`, `Furn_DiningStool`, `Furn_RedVelvetBooth`, `Furn_CashierCounter`, `Furn_KitchenPassRange`, `Furn_DIYSauceBar`, `Furn_NailSalonStation`, `Furn_BianLianStage`, `Furn_IntakeConveyor`, `Furn_PrivateVIPTable`, `Furn_LazySusanBanquet`, `Furn_GoldElevatorCab`
2. **Hot Pot Vessels & Table Props (12 pieces):** `Pot_01_Single`, `Pot_02_YinYang`, `Pot_03_QuadGrid`, `Pot_04_NineGridButterBear`, `Pot_05_RoyalDragonBanquet`, `Prop_SupplyCrate_Std`, `Prop_SupplyCrate_Gold2x`, `Prop_DeliveryRobot`, `Prop_RollingCart`, `Prop_CompanionBearPlushie`, `Prop_BirthdayCake`, `Prop_CondimentSet`
3. **Key Supplier Vehicles & Staff Anchor Rigs:** Compare against `assets/exports/batch4/` (13 vehicles) and `assets/exports/batch5/` (4 Staff Anchor Rigs `Lv 1, 4, 7, 10` + intermediate rank props).

Drop your `.glb` files into `assets/exports/audit_comparison/` (or load them via the **"Load Comparison .GLB"** button inside `tools/model_viewer.html`) so the user can toggle **Primary vs. Audit Comparison** side-by-side in real time!

---

## 4. Current Build Manifest Snapshot (Updated Automatically)
- **Icons (Gate A — Approved & Pushed):** `assets/icons/png/` — 70 real raster `512×512` transparent PNGs with thick `#1E1514` borders (`manifest.json`).
- **3D Batch 1 (World — Exported & Pushed):** `assets/exports/batch1/batch1_world.glb` (19 meshes, 30,072 tris).
- **3D Batch 2 (3-Floor Shell — Exported & Pushed):** `assets/exports/batch2/batch2_architecture.glb` (16 meshes, 11,104 tris).
- **3D Batch 2B (Individual Furniture — Exported & Pushed):** `assets/exports/furniture/*.glb` — 12 standalone origin-centered furniture GLBs (7,200 tris).
- **3D Batch 3 (5 Pots & 7 Props — Exported & Pushed):** `assets/exports/batch3/*.glb` — 12 standalone origin-centered pot/prop GLBs (8,428 tris).
- **3D Batch 4 (13 Supplier Vehicles — Awaiting Gate B4 Approval):** `assets/blender_scripts/batch4_vehicles.py` (7,288 tris).
- **3D Batch 5 (4 Staff Anchor Rigs + 6 Accessories — Awaiting Gate B5 Approval):** `assets/blender_scripts/batch5_staff_rigs.py` (7,544 tris).
- **Rojo / Luau Codebase & 3D Viewer:** Pending Gate B4/B5 sign-off (Gate C).
