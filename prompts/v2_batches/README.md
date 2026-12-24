# Imperial Hot Pot Tycoon v2 — 8 External Batch AI Prompts

Every AI receives **one small self-contained batch** (`11–14` models) so it can finish quickly without doing any layout planning or PNG rendering.

## Source of Truth (All Committed on `main`)
- **PDF Masterplan:** [`greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`](../../greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf)
- **Master Placement Manifest:** [`greybox_v2/master_placement_manifest.json`](../../greybox_v2/master_placement_manifest.json) (`102` modular assets, `244` world placements, `189` maxed-plot placements, `0` unintended overlaps)
- **3D Greybox Bounding GLBs:**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **9 Real-World Reference Photos:** `greybox_v2/references/ref_01..ref_09.jpg`

## Batch Roster (102 Models × 4 LODs = 408 `.glb` Files)
| Batch | Models | `.glb` Files (×4 LOD) | Title | Prompt File | Spec JSON | Primary Refs |
|---|---|---|---|---|---|---|
| **Batch 01** | 12 | 48 | Night-Market Street Promenade & Landmarks | [`BATCH_01_STREET_PROMENADE.md`](BATCH_01_STREET_PROMENADE.md) | `greybox_v2/batches/batch_01_spec.json` | 01, 03 |
| **Batch 02** | 11 | 44 | Rear 4-Lane Logistics Terrain & Harbor/Cliff Props | [`BATCH_02_LOGISTICS_TERRAIN.md`](BATCH_02_LOGISTICS_TERRAIN.md) | `greybox_v2/batches/batch_02_spec.json` | 02, 03 |
| **Batch 03** | 12 | 48 | Restaurant Timber Shell, Qingwa Eaves, Atrium & Dragon Staircase | [`BATCH_03_ARCHITECTURE_SHELL.md`](BATCH_03_ARCHITECTURE_SHELL.md) | `greybox_v2/batches/batch_03_spec.json` | 01, 04, 06, 07, 08 |
| **Batch 04** | 14 | 56 | Interior Screens, Lighting, Signage, Carpets & Giant Roof Koi | [`BATCH_04_SCREENS_LIGHTING_SIGNAGE.md`](BATCH_04_SCREENS_LIGHTING_SIGNAGE.md) | `greybox_v2/batches/batch_04_spec.json` | 03, 04, 05, 07, 08, 09 |
| **Batch 05** | 14 | 56 | Rooftop Koi Courtyard, 5 Modular Tables & 5 Separate Seats | [`BATCH_05_COURTYARD_TABLES_SEATS.md`](BATCH_05_COURTYARD_TABLES_SEATS.md) | `greybox_v2/batches/batch_05_spec.json` | 04, 05, 07, 08, 09 |
| **Batch 06** | 12 | 48 | 10 Functional Restaurant Stations & Counter Props | [`BATCH_06_FUNCTIONAL_STATIONS.md`](BATCH_06_FUNCTIONAL_STATIONS.md) | `greybox_v2/batches/batch_06_spec.json` | 04, 05, 07, 08 |
| **Batch 07** | 14 | 56 | 5 Hot Pot Vessels, 3 Hero Dishes & 6 Side-Cart / Perk Props | [`BATCH_07_POTS_DISHES_PROPS.md`](BATCH_07_POTS_DISHES_PROPS.md) | `greybox_v2/batches/batch_07_spec.json` | 05, 07, 08 |
| **Batch 08** | 13 | 52 | All 13 Supplier Vehicles (Cart & Red Trike -> Cosmic Spaceship) | [`BATCH_08_SUPPLIER_VEHICLES.md`](BATCH_08_SUPPLIER_VEHICLES.md) | `greybox_v2/batches/batch_08_spec.json` | 02 |

## Updated v2 Rules (Differing from v1.0)
1. **No Total Vertex/Tri Limit on `_H`:** PC/high-end laptop `_H` models can use unlimited total detail; only enforce Roblox Studio's **`≤ 19,500` triangles per individual sub-mesh** limit by splitting logical sub-meshes.
2. **Ultra-Low-End `_VL` (Samsung Galaxy A10s):** 1 single merged mesh, max `256×256` atlas or vertex colors, no normal/roughness maps (`30+` FPS across 6 plots).
3. **Zero Preview Renders Required:** Output pure `.glb` files + `batch_XX_manifest.json` only into `exports/v2_batch_XX/`.
4. **Staff Rigs Note:** Character/staff anchor rigs & accessories remain in `assets/ai_batches/` (v1.0 Batch D) while these 8 batches upgrade the street, logistics corridor, 3-floor restaurant architecture, interior props, pots/dishes, and 13 supplier vehicles.
5. **Audit Safety:** Existing `src/`, `tests/`, and `assets/ai_batches/` on `main` (`c855894`) are untouched while the v1.0 Audit AI finishes its review.
