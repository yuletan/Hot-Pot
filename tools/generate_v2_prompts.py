#!/usr/bin/env python3
"""Generate 8 copy-paste-ready external Batch AI prompts + README for v2 greybox masterplan.

Reads greybox_v2/master_placement_manifest.json verbatim so every size, pivot, snap rule,
reference photo, palette swatch, and 4-LOD policy matches the PDF and batch_XX_spec.json 100%.
"""
import json
import os

REPO_ROOT = "/home/antigravity/yuletan/Hot-Pot"
MANIFEST_PATH = os.path.join(REPO_ROOT, "greybox_v2", "master_placement_manifest.json")
OUT_DIR = os.path.join(REPO_ROOT, "prompts", "v2_batches")
REPO_URL = "https://github.com/yuletan/Hot-Pot"


def fmt_palette(palette):
    lines = ["| Material Swatch | Hex |", "|---|---|"]
    for name, hx in palette.items():
        lines.append(f"| `{name}` | `{hx}` |")
    return "\n".join(lines)


def fmt_lod_policy(lod_policy):
    lines = [
        "| LOD | Target Hardware | Sub-Meshes / Draw Calls | Texture Budget | Geometry Rules |",
        "|---|---|---|---|---|",
    ]
    for tier in ("VL", "L", "M", "H"):
        d = lod_policy[tier]
        lines.append(
            f"| **`_{tier}`** | {d['target_hardware']} | {d['draw_calls']} | {d['texture_budget']} | {d['geometry_rules']} |"
        )
    return "\n".join(lines)


def batch_special_notes(batch_id):
    notes = {
        "batch_01": (
            "- **Seamless Z-tiling:** `Street_CobbleAvenueTile_24` and `Street_SteppedSidewalk_24` MUST tile cleanly along `Z = ±12.0` studs (`±3.36 m`) with zero gap or UV seam.\n"
            "- **Open Archways:** `Street_PaifangSouthGate` clear span must stay ≥ `22 × 15` studs; `Street_DiaojiaolouSkyBridge` central arch ≥ `22 × 16` studs so players walk straight through.\n"
            "- **Catenary & Overhead Pivots:** Check `wire_center` / `base_center` per row — lantern strings drape cleanly above `Y = 17.5` studs without blocking sightlines down the avenue."
        ),
        "batch_02": (
            "- **No Plot Overlap:** Rear logistics lanes sit behind `X = ±65` studs (`Road`, `Canal`, `Cliff Airfield`, `Orbital Pad`). Keep modular edges flush within `±0.02` studs.\n"
            "- **Recessed Canal Depth:** Canal water sits at `Y = -2.4` studs with stone bed down to `-5.5`; ensure embankment retaining walls drop cleanly below water level with no z-fighting gaps.\n"
            "- **Open Dock Arch:** `Logi_RearDockGateArch` opening must stay ≥ `12 × 8.5` studs so supplier crates and the rear Intake Conveyor feed straight through."
        ),
        "batch_03": (
            "- **Structural Modularity:** Walls, corner pillars, eaves, atrium balustrades, and coffered ceiling bays snap together on a `12-stud` / `6-stud` grid (`±0.02` studs). Keep `Wall_BrickTimberSolid_12` solid on exterior with realistic aged dark timber.\n"
            "- **Open Moon-Gate & Elevator Shaft:** `Wall_MoonGateEntry_12` MUST have an open circular/arched portal (`≥ 6.8 × 9.2` studs). `Elev_TimberGoldShaft` must be hollow with open doorway faces at `F1=0`, `F2=14.5`, `F3=28.5`.\n"
            "- **Hero Sculpt:** `Stair_DragonGrandStaircase` is a flagship visual from `ref_06` — go all-out on `_H` with sculpted dragon balustrades, scales, clouds, and carved stone risers (split cleanly into sub-meshes ≤ `19,500` tris each)."
        ),
        "batch_04": (
            "- **Hollow Lattice Work:** On `_M` and `_H`, actually model hollow geometric latticework on `Screen_LatticeSlidingDoor` and `Screen_CarvedPrivacyFold` (alpha-card cutout allowed on `_VL`/`_L` to protect Galaxy A10s FPS).\n"
            "- **Hero Sculpt:** `Decor_GiantRoofKoiSculpture` is a signature leaping silhouette from `ref_09` — curved glowing orange-red scales, flowing fins, and warm inner emissive lantern glow on `_H`.\n"
            "- **Exact Hanging / Wall Pivots:** Chandeliers and banners use `ceiling_top_center` (`max Y = 0.0`); wall murals, plaques, and neon/timber signs use `wall_back_center` (`max Z = 0.0`, front faces `-Z`)."
        ),
        "batch_05": (
            "- **Tables & Seats MUST Be Separate GLBs:** Every table and every chair/stool/bench is its own standalone `.glb` so Roblox scripts can swap, seat avatars, and upgrade independently. Never bake chairs onto tables!\n"
            "- **Exact Table Top Y:** Leave center tabletop flat and clear (flush burner ring recessed or ≤ `0.05` studs raised) so Batch 07 hot pot vessels sit cleanly on top with zero floating or clipping.\n"
            "- **Hero Rooftop Courtyard:** `Roof_NaturalKoiPond` (`ref_09`) must read as organic mossy river boulders, dark recessed water plane with swimming koi relief on `_H`, and lotus pads; `Roof_DoubleEavePagoda` must remain open underneath to frame the Royal Dragon Banquet."
        ),
        "batch_06": (
            "- **Clear Functional Silhouette:** Every station (`Cashier`, `Sauce Bar`, `Nail Salon`, `Waiting Bench`, `Kitchen Pass`, `Bian Lian Stage`, `Intake Conveyor`, `Robot Charging Dock`, `Tea Set`, `Tycoon Pad`) must read instantaneously from third-person camera height.\n"
            "- **Glowing Green Pad Readability:** `Pad_GreenTycoonBase` uses Vibrant Green `#4EE44E` with beveled dark bronze rim and low profile (`H` flush for players to walk onto without tripping).\n"
            "- **Open Kitchen & Stage Fronts:** Hero operator/customer interaction sides face strictly **`-Z`** in glTF so plot yaw snaps them toward walkways automatically."
        ),
        "batch_07": (
            "- **Tabletop Seating Fit:** All 5 hot pot vessels (`Pot_01_Single` through `Pot_05_RoyalDragonBanquet`) and 3 hero dishes sit cleanly at `base_center` (`min Y = 0.0`) so they drop straight onto Batch 05 tables.\n"
            "- **Stylized Yet Rich Appetite Appeal:** Use rich glossy ceramic, hammered antique copper/brass, shimmering saffron/crimson chili broth (emissive accent allowed on `_M`/`_H`), sculpted butter bear in `Pot_04_NineGridButterBear`, and ornate twin dragon handles on `Pot_05_RoyalDragonBanquet`.\n"
            "- **Side Caddy Cart (`Prop_SideCaddyCart`):** Faithful 2-tier dark walnut Shu Daxia rolling cart (`ref_07`) with caster wheels, towel rail, and raised rim trays."
        ),
        "batch_08": (
            "- **All 13 Tiers Escalating Silhouette:** Progress smoothly from old-town handcart & red cargo trike (`ref_02`) → street van/box trucks → harbor trawler/container ship → prop/cargo planes → cosmic spaceship.\n"
            "- **Forward Direction:** Every vehicle nose/front MUST point strictly toward **`-Z`** in glTF (`+Y` up, `+X` right). Land vehicles rest wheels flush at `Y = 0.0`; boats/ships place waterline cleanly at `Y = 0.0` (shallow hull keel optional below if documented in manifest); aircraft/spaceship rest landing-gear/thruster bottom at `Y = 0.0`.\n"
            "- **Visual Fleet Budget:** Up to 8–10 vehicles per plot can animate simultaneously — keep `_VL` strictly 1 merged mesh (≤ `256px` atlas, no normal maps) so Galaxy A10s never drops frames."
        ),
    }
    return notes.get(batch_id, "")


def render_batch_prompt(manifest, batch):
    bid = batch["batch_id"]
    b_num = int(bid.split("_")[1])
    b_assets = [a for a in manifest["assets"] if a["batch_id"] == bid]
    refs = batch["references"]
    ref_list_md = "\n".join(f"- `greybox_v2/references/{r}`" for r in refs)
    spec_rel = f"greybox_v2/batches/{bid}_spec.json"

    asset_rows = [
        "| # | Asset ID | Category | Size W×H×D (studs) | Size W×H×D (m) | Pivot | Qty (W/P) | VL / L / M / H Tris | Refs |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    asset_details = []
    for i, a in enumerate(b_assets, start=1):
        ss, sm = a["size_studs"], a["size_meters"]
        lmn = a["lod_max_numeric"]
        rshort = ", ".join(r.split("_")[1] for r in a["references"])
        asset_rows.append(
            f"| {i} | **`{a['asset_id']}`** | {a['category']} | "
            f"`{ss['W']}×{ss['H']}×{ss['D']}` | `{sm['W']}×{sm['H']}×{sm['D']}` | "
            f"`{a['pivot']}` | {a['instance_count_world']}/{a['instance_count_per_maxed_plot']} | "
            f"VL:`{lmn['VL']}` L:`{lmn['L']}` M:`{lmn['M']}` H:`UNLIM`* | {rshort} |"
        )
        asset_details.append(
            f"### {i}. `{a['asset_id']}` ({a['category']})\n"
            f"- **Exact Dimensions:** `{ss['W']} × {ss['H']} × {ss['D']}` studs (`{sm['W']} × {sm['H']} × {sm['D']}` m) | **Pivot:** `{a['pivot']}` | **Circular:** `{a['is_circular']}`\n"
            f"- **Snap Contract:** {a['snap_points']}\n"
            f"- **4-LOD Targets:** `VL`: {a['lod_budgets']['VL']} · `L`: {a['lod_budgets']['L']} · `M`: {a['lod_budgets']['M']} · `H`: {a['lod_budgets']['H']}\n"
            f"- **Materials:** {a['materials']}\n"
            f"- **Visual Brief:** {a['visual_brief']}\n"
            f"- **Ref Photos:** {', '.join(f'`{r}`' for r in a['references'])}"
        )

    return f"""# BATCH 0{b_num} / 08 — {batch['title']} ({len(b_assets)} Models)

> **Copy everything below the divider and paste it directly to Batch AI #{b_num}.**
> Pure `.glb` production only — **NO layout planning, NO PNG preview renders.**

---

You are a **Senior 3D Environment & Prop Artist (Blender Python / `bpy` → glTF Binary `.glb`)** assigned to **Batch 0{b_num} of 8** for **Imperial Hot Pot Tycoon v2 (Roblox, PC & Mobile cross-play)**.

Your job is **strictly to sculpt and export the {len(b_assets)} modular 4-LOD `.glb` models** listed below—nothing more, nothing less. Do **NOT** design a map layout, do **NOT** arrange/place props, and do **NOT** render preview PNGs or contact sheets.

## 1. Repository & Mandatory Reference Files
Pull or read these exact files from GitHub (`main` branch):
- **Repo:** {REPO_URL}
- **Batch JSON Spec (machine-readable):** `{spec_rel}`
- **Architectural Greybox PDF (dimensions, floorplans, snap rules):** `greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`
- **Loadable 3D Greybox Bounding References (optional scale check):**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **Primary Visual Reference Photos for This Batch:**
{ref_list_md}

### Batch Art Direction
{batch['art_theme']}

---

## 2. Hard Technical Rules (Mandatory)
- **Linear Scale:** **`1 Roblox stud = 0.28 meters`**. Export ALL `.glb` geometry in **meters**, matching spec `W × H × D` within **`±0.02 studs` (`±0.0056 m`)** on modular tiles, walls, tables, and snap surfaces.
- **Coordinate Axes:** Standard glTF Y-up (**`+Y` Up, `-Z` Forward/Front, `+X` Right**). *(In Blender Z-up before export: `+Z` Up, `+Y` Front, `+X` Right; export with `export_yup=True, export_apply=True`.)*
- **Plot Front Convention:** Inside each 48×52 plot, local `-X` faces the street. Every front-facing asset MUST point its hero face toward **`-Z`** in glTF.
- **Pivots:**
  - `base_center`: `min Y = 0.0`, `X`/`Z` centered at `0.0`.
  - `ceiling_top_center`: `max Y = 0.0` (hangs downward into `-Y`).
  - `wall_back_center`: `max Z = 0.0` (mounts flush against wall, front faces `-Z`).
  - `wire_center`: centered along the catenary wire axis.
- **Geometry Hygiene:** Outward-facing normals, watertight/solid visible shells, zero NaN/Inf vertices, all PBR textures packed/embedded inside each `.glb` (no external file paths).
- **NO PNG RENDERS:** Do **NOT** spend time rendering previews, collages, or turntables. Deliver **pure `.glb` files + `batch_{b_num:02d}_manifest.json` ONLY.**

### Special Batch 0{b_num} Modeling Notes
{batch_special_notes(bid)}

---

## 3. 4-LOD Policy (Samsung Galaxy A10s `_VL` → Unlimited-Vertex PC `_H`)
{fmt_lod_policy(manifest['lod_policy'])}

> **CRITICAL `_H` Guardrail:** There is **NO total vertex or triangle limit on `_H`** — go genuinely detailed and realistic! However, Roblox Studio rejects any *single* mesh object over ~20,000 triangles, so split every multi-part `_H.glb` (and `_M.glb`) into cleanly named logical sub-meshes where **every individual mesh object is strictly `≤ 19,500` triangles**.
> **CRITICAL `_VL` Guardrail:** Every `_VL.glb` MUST run smoothly on **Samsung Galaxy A10s (PowerVR GE8320, 2 GB RAM, 30+ FPS across 6 plots)** — strictly **1 merged mesh**, max **`256×256` atlas or vertex colors**, **zero** normal/roughness maps.

### Shared Material Palette
{fmt_palette(manifest['palette'])}

---

## 4. Complete Asset Table — Batch 0{b_num} ({len(b_assets)} Models × 4 LODs = {len(b_assets) * 4} `.glb` Files)
{chr(10).join(asset_rows)}

*\\* `_H` has NO total vertex/triangle limit; split logical sub-meshes so each individual sub-mesh is strictly `≤ 19,500` triangles.*

---

## 5. Per-Asset Sculpt Briefs & Snap Contracts

{chr(10).join(asset_details)}

---

## 6. Required Output Package & Pre-Flight Validation
Deliver **exactly** this folder structure (zipped or uploaded cleanly to Drive/repo):

```text
exports/v2_batch_{b_num:02d}/
├── <AssetId>_VL.glb      # {len(b_assets)} files — 1 merged mesh each (Samsung Galaxy A10s)
├── <AssetId>_L.glb       # {len(b_assets)} files — 1-2 meshes each (Budget mobile)
├── <AssetId>_M.glb       # {len(b_assets)} files — 2-5 meshes each (Standard PC / tablet)
├── <AssetId>_H.glb       # {len(b_assets)} files — NO total vert cap, each sub-mesh <= 19,500 tris
└── batch_{b_num:02d}_manifest.json
```

### `batch_{b_num:02d}_manifest.json` Schema
```json
{{
  "batch_id": "{bid}",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [
    {{
      "asset_id": "{b_assets[0]['asset_id']}",
      "lod": "H",
      "file": "{b_assets[0]['asset_id']}_H.glb",
      "triangles_total": 0,
      "max_submesh_triangles": 0,
      "submesh_count": 1,
      "bounds_studs": [{b_assets[0]['size_studs']['W']}, {b_assets[0]['size_studs']['H']}, {b_assets[0]['size_studs']['D']}],
      "pivot": "{b_assets[0]['pivot']}"
    }}
  ]
}}
```

### Mandatory Automated Pre-Flight Checks Before Finishing
Write and run a quick verification pass over `exports/v2_batch_{b_num:02d}/` confirming ALL of the following:
1. Exactly **`{len(b_assets) * 4}` `.glb` files** + `batch_{b_num:02d}_manifest.json` exist (no missing LODs, no extra PNG renders).
2. Every asset's bounding box matches spec `W × H × D` in meters (`studs × 0.28`) within `±0.02 studs` on modular edges.
3. Every individual mesh/primitive in EVERY `.glb` (including unlimited-vert `_H`) has **`triangles ≤ 19,500`**.
4. Every `_VL.glb` has strictly **`1` mesh object** and no textures larger than `256×256` (or vertex colors only).
5. Zero `NaN` or `Inf` vertex coordinates, outward normals, clean embedded PBR textures, and open clear portals where specified.
6. Reply with only the output archive/folder location + a compact pass/fail summary table of `{len(b_assets) * 4}` files and triangle counts per LOD.
"""


def render_readme(manifest):
    rows = [
        "| Batch | Models | `.glb` Files (×4 LOD) | Title | Prompt File | Spec JSON | Primary Refs |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, b in enumerate(manifest["batches"], start=1):
        cnt = sum(1 for a in manifest["assets"] if a["batch_id"] == b["batch_id"])
        refs = ", ".join(r.split("_")[1] for r in b["references"])
        pf = os.path.basename(b["prompt_file"])
        rows.append(
            f"| **Batch 0{i}** | {cnt} | {cnt*4} | {b['title']} | [`{pf}`]({pf}) | `greybox_v2/batches/{b['batch_id']}_spec.json` | {refs} |"
        )
    total_models = len(manifest["assets"])
    return f"""# Imperial Hot Pot Tycoon v2 — 8 External Batch AI Prompts

Every AI receives **one small self-contained batch** (`11–14` models) so it can finish quickly without doing any layout planning or PNG rendering.

## Source of Truth (All Committed on `main`)
- **PDF Masterplan:** [`greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf`](../../greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf)
- **Master Placement Manifest:** [`greybox_v2/master_placement_manifest.json`](../../greybox_v2/master_placement_manifest.json) (`{total_models}` modular assets, `{len(manifest['world_placements'])}` world placements, `{len(manifest['plot_placements'])}` maxed-plot placements, `0` unintended overlaps)
- **3D Greybox Bounding GLBs:**
  - `greybox_v2/greybox_models/Greybox_FullWorld_Street_and_Logistics.glb`
  - `greybox_v2/greybox_models/Greybox_SinglePlot_3Floor_Restaurant.glb`
- **9 Real-World Reference Photos:** `greybox_v2/references/ref_01..ref_09.jpg`

## Batch Roster ({total_models} Models × 4 LODs = {total_models * 4} `.glb` Files)
{chr(10).join(rows)}

## Updated v2 Rules (Differing from v1.0)
1. **No Total Vertex/Tri Limit on `_H`:** PC/high-end laptop `_H` models can use unlimited total detail; only enforce Roblox Studio's **`≤ 19,500` triangles per individual sub-mesh** limit by splitting logical sub-meshes.
2. **Ultra-Low-End `_VL` (Samsung Galaxy A10s):** 1 single merged mesh, max `256×256` atlas or vertex colors, no normal/roughness maps (`30+` FPS across 6 plots).
3. **Zero Preview Renders Required:** Output pure `.glb` files + `batch_XX_manifest.json` only into `exports/v2_batch_XX/`.
4. **Staff Rigs Note:** Character/staff anchor rigs & accessories remain in `assets/ai_batches/` (v1.0 Batch D) while these 8 batches upgrade the street, logistics corridor, 3-floor restaurant architecture, interior props, pots/dishes, and 13 supplier vehicles.
5. **Audit Safety:** Existing `src/`, `tests/`, and `assets/ai_batches/` on `main` (`c855894`) are untouched while the v1.0 Audit AI finishes its review.
"""


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(MANIFEST_PATH, encoding="utf-8") as f:
        manifest = json.load(f)

    written = []
    for b in manifest["batches"]:
        fname = os.path.basename(b["prompt_file"])
        out_p = os.path.join(OUT_DIR, fname)
        with open(out_p, "w", encoding="utf-8") as f:
            f.write(render_batch_prompt(manifest, b))
        written.append(out_p)
        print(f"[PROMPT WRITTEN] {out_p} ({os.path.getsize(out_p)/1024:.1f} KB)")

    readme_p = os.path.join(OUT_DIR, "README.md")
    with open(readme_p, "w", encoding="utf-8") as f:
        f.write(render_readme(manifest))
    print(f"[README WRITTEN] {readme_p} ({os.path.getsize(readme_p)/1024:.1f} KB)")
    print(f"Total prompts generated: {len(written)} + README.md")


if __name__ == "__main__":
    main()
