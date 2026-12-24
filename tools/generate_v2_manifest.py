#!/usr/bin/env python3
"""Generate Imperial Hot Pot Tycoon v2 Master Placement Manifest & 8 Small Batch Spec JSONs.

Encodes:
  - 102 modular 4-LOD assets split cleanly across 8 small batches (11-14 models each)
  - 4-LOD rules: VL optimized for Samsung Galaxy A10s (single draw call) -> H unlimited total
    vertex/triangle count (only Roblox sub-mesh <= 19,500 tris import limit!)
  - Full 340x260 world placement (6 plots, street promenade, 4-lane rear logistics)
  - Full 3-floor 48x52 plot placement (realistic Sichuan/Xiangxi layout inspired by refs 01-09)
  - Strict automated OBB/circle overlap validator (0 unintended overlaps allowed)
"""
import json
import math
import os

REPO_ROOT = "/home/antigravity/yuletan/Hot-Pot"
OUT_DIR = os.path.join(REPO_ROOT, "greybox_v2")
BATCH_OUT_DIR = os.path.join(OUT_DIR, "batches")
os.makedirs(BATCH_OUT_DIR, exist_ok=True)

STUD_M = 0.28

# Exact 4-LOD policy profiles (VL = Samsung Galaxy A10s @ 30+ FPS; H = NO total vert/tri ceiling!)
LOD_TIERS_DEF = {
    "VL": {
        "target_hardware": "Ultra-low-end mobile (Samsung Galaxy A10s / PowerVR GE8320 / 2GB RAM)",
        "draw_calls": "1 single merged mesh (zero split sub-meshes)",
        "texture_budget": "Max 256x256 shared atlas or vertex colors only (no normal/roughness maps)",
        "geometry_rules": "Crisp recognizable silhouette, flat or baked-gradient shading, no tiny bevels/spindles/carvings",
    },
    "L": {
        "target_hardware": "Budget phones & older tablets",
        "draw_calls": "1-2 merged meshes",
        "texture_budget": "Max 512x512 packed PBR atlas",
        "geometry_rules": "Low-poly chamfered silhouettes, alpha-card or simplified lattice screens",
    },
    "M": {
        "target_hardware": "Standard PC, tablets & mid-range mobile (default balanced preset)",
        "draw_calls": "2-5 logical material/part sub-meshes (each <= 19,500 tris)",
        "texture_budget": "512-1024px PBR (BaseColor + Roughness + Metallic + Normal + Emissive where lit)",
        "geometry_rules": "Rich carved timber silhouettes, beveled roof ridges, hollow lattices, clean UVs",
    },
    "H": {
        "target_hardware": "Gaming PC & high-end laptops (ultra-detailed flagship visuals)",
        "draw_calls": "As many logical sub-meshes as needed — EVERY individual sub-mesh MUST be <= 19,500 tris for Roblox Studio import",
        "texture_budget": "1024-2048px PBR (full BaseColor, Normal, Roughness, Metallic, Emissive, AO baked)",
        "geometry_rules": "NO TOTAL VERTEX OR TRIANGLE LIMIT! Full sculptural detail: individual Qingwa clay roof tiles, carved dragon scales, beveled mortar bricks, hollow lattice fretwork, layered fabric creases, realistic stone weathering.",
    },
}

BATCH_META = [
    {
        "batch_id": "batch_01",
        "title": "Night-Market Street Promenade & Landmarks",
        "color_hex": "#D97706",
        "references": ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_01_STREET_PROMENADE.md",
        "art_theme": "Ancient Sichuan/Xiangxi cobblestone street, dark weathered timber & layered Qingwa upturned clay roofs, glowing sculptural Koi silk lanterns, dragon lamp posts, and the towering Diaojiaolou Sky-Bridge portal.",
    },
    {
        "batch_id": "batch_02",
        "title": "Rear 4-Lane Logistics Terrain & Harbor/Cliff Props",
        "color_hex": "#0284C7",
        "references": ["ref_02_service_alley_trikes.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_02_LOGISTICS_TERRAIN.md",
        "art_theme": "Seamless old-town rear service road, recessed stone-walled harbor canal with timber cargo piers & red steel cranes, terraced green Sichuan cliff hills supporting an airfield runway, pagoda ATC tower, and glowing orbital beam pads.",
    },
    {
        "batch_id": "batch_03",
        "title": "Restaurant Timber Shell, Qingwa Eaves, Atrium & Dragon Staircase",
        "color_hex": "#8B1E14",
        "references": ["ref_01_ancient_street_day.jpg", "ref_04_courtyard_atrium_mezzanine.jpg", "ref_06_dragon_grand_staircase.jpg", "ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_03_ARCHITECTURE_SHELL.md",
        "art_theme": "Aged dark rosewood timber columns on carved grey stone lotus drum bases, hollow geometric wood lattice windows, wuxia ink-wash accent murals, upturned Qingwa clay eaves, carved spindle courtyard balustrades, vaulted timber ceiling bays, monumental Dragon Grand Staircase, and Gold Lantern Express Elevator.",
    },
    {
        "batch_id": "batch_04",
        "title": "Interior Screens, Lighting, Signage, Carpets & Giant Roof Koi",
        "color_hex": "#9333EA",
        "references": ["ref_03_xiangxi_night_skybridge.jpg", "ref_04_courtyard_atrium_mezzanine.jpg", "ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg", "ref_09_koi_courtyard_veranda.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_04_SCREENS_LIGHTING_SIGNAGE.md",
        "art_theme": "Carved hollow sliding doors & folding screens, woven hexagonal palace chandeliers, calligraphy lanterns, red Chinese-knot lantern pairs, red paper-cut door valances, backlit horizontal/vertical plaques, guardian stone Fu Lions, and the giant glowing roof Koi sculpture.",
    },
    {
        "batch_id": "batch_05",
        "title": "Rooftop Koi Courtyard, 5 Modular Tables & 5 Separate Seats",
        "color_hex": "#16A34A",
        "references": ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg", "ref_09_koi_courtyard_veranda.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_05_COURTYARD_TABLES_SEATS.md",
        "art_theme": "Natural mossy rock-rimmed rooftop Koi pond with lily pads & darting koi, arched timber-and-lacquer bridge, double-eave Qingwa pagoda pavilion, banana/maple courtyard trees, plus heavy carved Sichuan rosewood tables and separate benches/chairs/velvet booths/dragon banquet chairs.",
    },
    {
        "batch_id": "batch_06",
        "title": "10 Functional Restaurant Stations & Counter Props",
        "color_hex": "#DC2626",
        "references": ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_06_FUNCTIONAL_STATIONS.md",
        "art_theme": "Cohesive aged dark timber, lacquer red, brushed brass & warm parchment stations blending traditional Sichuan craftsmanship with playful Roblox tycoon readability (Cashier desk, open kitchen pass, DIY sauce pavilion, waiting lounge, snack cart, nail salon alcove, Bian Lian opera stage, intake conveyor, robot dock, courtyard tea set).",
    },
    {
        "batch_id": "batch_07",
        "title": "5 Hot Pot Vessels, 3 Hero Dishes & 6 Side-Cart / Perk Props",
        "color_hex": "#EAB308",
        "references": ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_07_POTS_DISHES_PROPS.md",
        "art_theme": "Appetizing glossy hot pot vessels with rich sculpted chili/bone/mushroom broths (Single -> Yin-Yang -> Quad-Grid -> 9-Grid Butter Bear -> Royal Dragon Banquet), tiered hero platters, Shu Daxia 2-tier wooden side ingredient caddy cart, sleek delivery robot, standard & 2x gold supply crates, bear plushie, and birthday cake.",
    },
    {
        "batch_id": "batch_08",
        "title": "All 13 Supplier Vehicles (Cart & Red Trike -> Cosmic Spaceship)",
        "color_hex": "#0D9488",
        "references": ["ref_02_service_alley_trikes.jpg"],
        "prompt_file": "prompts/v2_batches/BATCH_08_SUPPLIER_VEHICLES.md",
        "art_theme": "Grounded rural Sichuan delivery charm escalating smoothly into maritime freight, aviation & cosmic sci-fi (weathered timber handcart, iconic red Sichuan cargo tricycle from ref_02, vintage van, box/reefer/container/18-wheeler trucks, river sampan, cargo trawler, container ship, prop plane, heavy air-freighter, cosmic spaceship).",
    },
]

def A(batch, aid, size, pivot, vl_tri, l_tri, m_tri, cat, snap, brief, refs, material_notes, is_circle=False):
    """Helper to register a modular 4-LOD asset."""
    return {
        "asset_id": aid,
        "batch_id": batch,
        "category": cat,
        "size_studs": {"W": size[0], "H": size[1], "D": size[2]},
        "size_meters": {"W": round(size[0]*STUD_M, 3), "H": round(size[1]*STUD_M, 3), "D": round(size[2]*STUD_M, 3)},
        "pivot": pivot,  # base_center | ceiling_top_center | wall_back_center | wire_center
        "is_circular": is_circle,
        "snap_points": snap,
        "lod_budgets": {
            "VL": f"{vl_tri} tris (1 mesh, <=256px atlas — A10s target)",
            "L": f"{l_tri} tris (1-2 meshes, 512px atlas)",
            "M": f"{m_tri} tris (2-5 meshes, 512-1024px PBR)",
            "H": "UNLIMITED total verts/tris (split sub-meshes <= 19,500 tris each, 1024-2048px PBR)",
        },
        "lod_max_numeric": {"VL": vl_tri, "L": l_tri, "M": m_tri, "H": None},
        "references": refs,
        "materials": material_notes,
        "visual_brief": brief,
        "instance_count_world": 0,
        "instance_count_per_maxed_plot": 0,
    }

ASSETS = [
    # ==================== BATCH 01 (12): Night-Market Street Promenade & Landmarks ====================
    A("batch_01", "Street_CobbleAvenueTile_24", (22.0, 0.6, 24.0), "base_center", "12-40", "180-400", "1200-3200", "TerrainTile",
      "Seamless tile edges along Z=±12.0; top walkable face sits flush at Y=0.6 (place slab at Y=-0.6 so top=0.0)",
      "Weathered ancient Sichuan grey-blue granite flagstones & mossy cobblestone avenue, subtly crowned drainage seams, damp evening specular sheen for lantern reflections.",
      ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Wet stone PBR (roughness 0.25-0.65), moss crevices, recessed mortar grooves (H models real relief stones)"),
    A("batch_01", "Street_SteppedSidewalk_24", (6.0, 0.5, 24.0), "base_center", "24-60", "220-500", "1400-3500", "TerrainTile",
      "Seamless Z=±12.0; beveled curb along local +X or -X edge; top at Y=0.5 above road",
      "Raised chiseled granite sidewalk curb strip with dark stone tactile edge, mossy step seam, and subtle carved drain grating.",
      ["ref_01_ancient_street_day.jpg", "ref_02_service_alley_trikes.jpg"],
      "Aged grey granite, weathered curb moss, subtle stone chisel normals"),
    A("batch_01", "Street_AlleyCurbFiller_12", (48.0, 1.2, 12.0), "base_center", "30-80", "260-600", "1500-3500", "TerrainFiller",
      "Fills the 12-stud north-south gap between adjacent 48x52 player plots (local X spans plot depth, Z=12.0)",
      "Narrow cobblestone side-alley ground pad bordered by low mossy brick curb walls, decorative drain stones, bamboo planter corner, and subtle stone stepping pads.",
      ["ref_01_ancient_street_day.jpg", "ref_02_service_alley_trikes.jpg"],
      "Dark brick, cobblestone, damp moss, muted green bamboo"),
    A("batch_01", "Street_PaifangSouthGate", (38.0, 26.0, 8.0), "base_center", "550-950", "1800-3400", "6500-12500", "Landmark",
      "Centered over avenue at Z=-114; clear central walk-through opening MUST be >= 22.0 W x 15.0 H",
      "Grand Sichuan triple-bay Paifang entrance gate with upturned dark-grey Qingwa clay tiled roofs, carved dougong bracket clusters, gold plaque framing, red silk lanterns hanging beneath eaves, and stone drum pillar plinths.",
      ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Lacquer dark wood (#3B2418), aged crimson (#7D1B14), Qingwa clay (#2F353B), antique brass (#C9973E), warm emissive lanterns"),
    A("batch_01", "Street_DiaojiaolouSkyBridge", (52.0, 72.0, 18.0), "base_center", "900-1400", "2600-4000", "8500-14000", "MonumentLandmark",
      "Iconic North backdrop centerpiece at Z=+114; lower central arch opening MUST be >= 22.0 W x 24.0 H",
      "Monumental Xiangxi/Chongqing multi-tier stilt-house (Diaojiaolou) Sky-Bridge towering over the street! Asymmetric cantilevered cliffside towers on left/right joined by a warm backlit lattice sky-bridge, sweeping upturned Qingwa roofs, golden glowing window rows, and spotlight beams under the bridge soffit.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Warm honey-amber emissive timber windows, dark cedar stilt beams, layered charcoal Qingwa tiles, subtle uplight gold accents"),
    A("batch_01", "Street_AmbientShopFacade_24", (10.0, 20.0, 24.0), "base_center", "300-550", "1200-2200", "4500-7800", "BackgroundArch",
      "Front facade faces -Z; sits at end-plazas & street corners; flat back wall at Z=+12.0",
      "2-story weathered Sichuan timber shopfront filling street corners: carved lattice shutters, glowing amber shop window interior backing, layered dark Qingwa eave overhang, hanging woven reed/paper lanterns, and stone foundation skirt.",
      ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Aged cedar planks, whitewashed lime plaster panels, dark grey brick plinth, warm window glow"),
    A("batch_01", "Street_MarketAwningStall", (6.5, 8.5, 9.0), "base_center", "220-400", "850-1600", "3000-5500", "StreetProp",
      "Front serving counter faces -Z; rests flat at Y=0.5 on sidewalk",
      "Cozy Sichuan night-market canvas awning snack/souvenir stall with dark timber corner posts, angled canvas canopy, warm string lamp bulb under eave, wooden counter loaded with jars/trays/baskets, and hanging fabric pennant.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Canvas olive/cream fabric, dark stained pine wood, ceramic jars, warm bulb emissive"),
    A("batch_01", "Street_FloatingKoiLanterns", (24.0, 8.0, 10.0), "wire_center", "240-500", "1100-2100", "4000-7600", "OverheadDecor",
      "Origin centered on catenary wire spanning X=-12..+12 across central avenue at Y=16.5..22.0",
      "Cluster of 5 translucent glowing golden-orange silk Koi fish lanterns suspended mid-air above the avenue on thin braided steel cables (modeled from ref_03!), gracefully curved fins, sweeping tails, internal warm amber glow.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Translucent amber-gold silk emissive texture with painted carp scales, dark wire rigging, warm rim gradient"),
    A("batch_01", "Street_DragonLampPost", (3.5, 15.0, 3.5), "base_center", "180-340", "750-1450", "2800-5200", "StreetLighting",
      "Base plinth centered at Y=0; sculpted bracket arm projects toward -Z (over street)",
      "Ornamental Xiangxi wooden street lamp post with stone lotus footing, rising octagonal timber shaft, carved swooping dragon/phoenix rooflet arm, warm hexagonal hanging lantern, and crossbar bracket ready for silk calligraphy banner.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Dark carved teakwood, antique bronze collar, warm frosted paper emissive lantern"),
    A("batch_01", "Street_CalligraphyBanner", (2.2, 8.0, 0.4), "wall_back_center", "40-90", "240-500", "900-1900", "StreetDecor",
      "Top hanger rod touches Y=+4.0, back face Z=0.0, front graphic faces -Z",
      "Vertical glowing saffron-amber silk street banner framed in dark wood trim with painted bold traditional calligraphy silhouette & bottom fringe tassel.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Backlit parchment/silk saffron emissive, dark charcoal brush calligraphy motif, crimson tassel"),
    A("batch_01", "Street_PlanterTrellisBox", (4.2, 5.5, 2.0), "base_center", "140-280", "700-1300", "2600-5000", "StreetDecor",
      "Back edge sits flush against shopfronts (+Z); foliage rises naturally from wooden trough",
      "Rustic Sichuan wooden street planter trough with diagonal bamboo lattice trellis panel, dark soil, trailing leafy vines, potted red blooms, and small mossy corner stones (from ref_01!).",
      ["ref_01_ancient_street_day.jpg"],
      "Weathered slatted cedar, natural green leaf cards (M/L) or sculpted leaves (H), red camellia accents"),
    A("batch_01", "Pad_DineHerePedestal", (3.6, 5.8, 4.8), "base_center", "220-380", "900-1650", "3200-5800", "GameplayPad",
      "Front cyan step-pad faces -Z (into avenue); pedestal holds glowing menu podium",
      "Playable Customer Mode entry arch & pedestal outside each plot: dark timber miniature Qingwa roofed arch reading 'DINE HERE!' in warm gold, red hanging mini-lanterns, lectern menu book, and glowing cyan chevron floor step pad.",
      ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Dark rosewood, lacquer crimson, antique gold, emissive cyan #3FD8F5 step pad, warm ivory parchment menu"),

    # ==================== BATCH 02 (11): Rear 4-Lane Logistics Terrain & Harbor/Cliff Props ====================
    A("batch_02", "Logi_ServiceRoadTile_24", (18.0, 0.6, 24.0), "base_center", "12-40", "160-360", "900-2400", "TerrainTile",
      "Seamless Z=±12.0; top asphalt/concrete road surface flush at Y=0.6 (place at Y=-0.6 so top=0.0)",
      "Weathered Sichuan old-town service road tile (from ref_02): worn grey asphalt/concrete with faded ochre dashed center line, dusty wheel wear, mossy kerbstone shoulders, and cast-iron drainage grates.",
      ["ref_02_service_alley_trikes.jpg"],
      "Worn matte asphalt PBR, subtle oil/dust variation, moss edge strips, muted ochre lane markings"),
    A("batch_02", "Logi_CanalWaterSegment_24", (26.0, 1.0, 24.0), "base_center", "16-40", "200-450", "1200-2800", "TerrainTile",
      "Seamless Z=±12.0; top water plane sits at Y=-2.4 relative to Y=0 road level",
      "Deep emerald-teal harbor canal water tile with subtle directional current ripples, soft stone-edge foam line, and deep river-bed color gradient (looks great both static and with scrolling normals).",
      ["ref_02_service_alley_trikes.jpg"],
      "Deep teal river water (roughness 0.08-0.18), animated-ready normal ripples, subtle depth gradient"),
    A("batch_02", "Logi_StoneQuayWall_24", (2.5, 6.0, 24.0), "base_center", "40-90", "320-680", "1800-3600", "TerrainWall",
      "Seamless Z=±12.0; spans Y=-6.0 (canal bed) up to Y=0.0 (road lip); wet algae line near Y=-2.4",
      "Heavy masonry river quay retaining wall with dressed grey granite blocks, wet dark tidal waterline band, hanging iron mooring rings, and stone coping rail.",
      ["ref_02_service_alley_trikes.jpg"],
      "Wet granite masonry, dark algae waterline band, oxidized iron mooring rings"),
    A("batch_02", "Logi_TimberCargoPier", (16.0, 3.2, 10.0), "base_center", "180-360", "850-1600", "3200-6000", "HarborProp",
      "Attaches flush to quay edge along local -X/+X, deck top at Y=0.0 (pilings extend down to Y=-3.2)",
      "Sturdy weathered timber cargo loading pier projecting over the canal: heavy soaked pilings with iron straps, plank deck with wheel bumper curbs, coiled hemp rope, timber bollards, and corner lantern post.",
      ["ref_02_service_alley_trikes.jpg"],
      "Weathered plank timber, wet dark pilings, rusted iron bolts, hemp rope"),
    A("batch_02", "Logi_HarborJibCrane", (9.0, 16.0, 6.0), "base_center", "240-440", "950-1750", "3600-6500", "HarborProp",
      "Bolted base plate at Y=0.0 on cargo pier; boom projects toward -Z (over canal boats)",
      "Industrial-meets-heritage Sichuan red-painted steel harbor jib crane with concrete base collar, truss boom arm, riveted pulley head, braided steel cable hook, and subtle brass safety plaque.",
      ["ref_02_service_alley_trikes.jpg"],
      "Weathered lacquer-red steel, scratched gunmetal pulleys, yellow/black hazard collar, dark cable"),
    A("batch_02", "Logi_CliffHillsideTier_24", (12.0, 12.5, 24.0), "base_center", "120-260", "700-1400", "3000-6200", "TerrainWall",
      "Seamless Z=±12.0; rises from canal wall Y=-2.5 up to airfield plateau Y=+10.0",
      "Stepped Sichuan karst/mountain cliffside retaining bank (inspired by lush green hillside in ref_02): stratified grey limestone rock face, mossy ledges, stone buttress bands, and dense green shrubs/fern tufts.",
      ["ref_02_service_alley_trikes.jpg"],
      "Layered grey limestone, lush hillside moss & foliage, damp shadow crevices"),
    A("batch_02", "Logi_RunwayStripTile_24", (20.0, 1.0, 24.0), "base_center", "16-40", "180-380", "1000-2600", "TerrainTile",
      "Seamless Z=±12.0; top tarmac surface sits at Y=+10.0 cliff airfield plateau",
      "Cliffside airfield concrete runway strip tile with weathered expansion joints, crisp white centerline dashes, subtle rubber tire marks, amber edge shoulder lines, and low recessed LED edge lights.",
      ["ref_02_service_alley_trikes.jpg"],
      "Gritty concrete tarmac, faded aviation markings, warm amber edge beacons"),
    A("batch_02", "Logi_PagodaControlTower", (12.0, 28.0, 12.0), "base_center", "420-760", "1500-2800", "5500-10500", "Landmark",
      "Mounts at North/South runway ends at Y=+10.0 plateau",
      "Signature blend of heritage & aviation: tapered stone-and-red-timber air traffic control tower topped by an octagonal glass observation deck and upturned dark-grey Qingwa pagoda roof with glowing beacon spire and radar dish.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Aged brick shaft, crimson timber mullions, tinted reflective glass, Qingwa roof tiles, red/amber aviation beacon"),
    A("batch_02", "Logi_OrbitalBeamPad", (18.0, 12.0, 18.0), "base_center", "350-600", "1400-2600", "4800-9000", "SciFiLandmark",
      "Mounts centered on Orbital Deck at Y=+14.0; touchdown ring sits flush at +0.6 above pad base",
      "Royal sci-fi landing pad uniting imperial motifs with cosmic Tier-13 delivery: octagonal gold-trimmed basalt deck with inlaid glowing cyan/violet concentric beam rings, 4 carved dragon-coil energy pylons, and holographic guide chevrons.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Dark basalt metal, antique brushed gold inlays, emissive cyan #3FD8F5 & violet #7E3AF2 energy rings"),
    A("batch_02", "Logi_RearDockGateArch", (2.5, 11.0, 16.0), "base_center", "200-360", "850-1600", "3200-5800", "Architecture",
      "Frames rear plot supply portal at local X=+23.3, Z=0.0; clear pass-through opening >= 12.0 W x 8.5 H",
      "Heavy timber-and-brick rear delivery archway linking plot Intake Conveyor to the Service Road: rolled Qingwa rain hood, iron-studded open lintel beam, hanging amber loading lantern, and painted clearance stripe.",
      ["ref_01_ancient_street_day.jpg", "ref_02_service_alley_trikes.jpg"],
      "Aged red/dark cedar, grey brick piers, wrought iron brackets, amber safety beacon"),
    A("batch_02", "Pad_GreenTycoonBase", (4.8, 0.45, 4.8), "base_center", "140-260", "550-1050", "2200-4200", "GameplayPad",
      "Flat floor-mounted buy pad; rests flush at Y=0.0/14.5/28.5",
      "Tactile glowing Roblox tycoon upgrade pad styled to fit Sichuan night-market luxury: beveled charcoal-bronze frame with tiny corner rivets, inlaid vibrant emerald-green #4EE44E glowing center panel, and raised cream upward chevron arrow.",
      ["ref_01_ancient_street_day.jpg"],
      "Dark bronze charcoal #1E1514, antique gold rivets, emissive vibrant green #4EE44E, warm cream chevron"),

    # ==================== BATCH 03 (12): Restaurant Timber Shell, Qingwa Eaves, Atrium & Dragon Staircase ====================
    A("batch_03", "Struct_TimberColumnLotus", (2.0, 13.5, 2.0), "base_center", "140-280", "700-1300", "2800-5200", "Architecture",
      "Modular floor height 13.5 studs (spans Floor 1 Y=0->13.5 or Floor 2 Y=14.5->28.0); XZ centered",
      "Authentic Sichuan structural column (from ref_04, ref_07, ref_08): sturdy dark stained round rosewood shaft resting on a carved grey stone lotus drum plinth base, topped with intricate layered wood dougong bracket capital.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Deep lacquered walnut/rosewood, carved grey granite drum plinth, subtle antique gold capital trim"),
    A("batch_03", "Wall_MoonGateEntry_12", (12.0, 13.5, 1.4), "base_center", "280-520", "1100-2100", "4500-8200", "Architecture",
      "Modular 12.0 W x 13.5 H wall bay; clear arched doorway opening >= 6.8 W x 9.2 H; exterior faces -Z",
      "Hero restaurant entrance wall (combining ref_01 & ref_05): aged brick lower wainscot skirt, lime-plaster upper frame with dark timber lintels, grand circular/keyhole moon-gate doorway framed in carved gilded timber arch trim, and open walk-through portal.",
      ["ref_01_ancient_street_day.jpg", "ref_05_lattice_booth_interior.jpg"],
      "Weathered cream lime plaster, grey brick dado, dark rosewood framing, burnished gold trim"),
    A("batch_03", "Wall_TimberLatticeWindow_12", (12.0, 13.5, 1.2), "base_center", "260-480", "1100-2100", "4400-8200", "Architecture",
      "Modular 12.0 W x 13.5 H bay; snaps flush beside Wall_MoonGateEntry_12; exterior faces -Z",
      "Iconic Sichuan wood-lattice restaurant window wall (from ref_05 & ref_07): brick plinth base, dark timber framing, wide circular or rectangular hollow geometric fretwork window backed by softly glowing warm translucent rice-paper/glass panes.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Carved rosewood lattice, warm glowing amber shoji/glass panes, grey brick base, subtle brass corner plates"),
    A("batch_03", "Wall_BrickTimberSolid_12", (12.0, 13.5, 1.2), "base_center", "90-180", "480-950", "2200-4600", "Architecture",
      "Modular 12.0 W x 13.5 H solid wall bay; exterior faces -Z",
      "Solid weathered Sichuan interior/exterior wall bay: aged blue-grey brick dado base, warm plaster upper panel framed by dark vertical timber studs, horizontal cornice molding, and carved lower wainscot reliefs.",
      ["ref_01_ancient_street_day.jpg", "ref_04_courtyard_atrium_mezzanine.jpg"],
      "Blue-grey clay brick, textured warm cream plaster, dark stained cedar trim"),
    A("batch_03", "Wall_WuxiaMuralPanel_12", (12.0, 13.5, 1.2), "base_center", "110-210", "550-1100", "2500-4800", "Architecture",
      "Modular 12.0 W x 13.5 H feature wall; mural art faces -Z toward diners",
      "Signature Shu Daxia accent feature wall (directly inspired by ref_07!): parchment-toned plaster panel featuring a dramatic hand-painted wuxia ink-wash mural of a bamboo-hat swordsman, misty mountains & vertical calligraphy poem inside carved dark-wood framing.",
      ["ref_07_shudaxia_booths_sidecarts.jpg"],
      "Warm aged rice-paper plaster, crisp ink-wash painterly texture, dark timber border molding"),
    A("batch_03", "Eave_QingwaTiledCanopy_12", (12.0, 4.2, 4.0), "base_center", "220-400", "950-1850", "3800-7200", "RoofTrim",
      "Mounts at wall top Y=11.8 projecting outward toward -Z (4.0 studs overhang); seamless X=±6.0",
      "Curved overhanging Sichuan upturned clay-tile eave canopy (ref_01 & ref_04): sculpted dark-grey Qingwa cylindrical clay ridge tiles, round eave-end medallions (Wadang), exposed dark wooden rafters & purlins underneath, ready to hang red lanterns.",
      ["ref_01_ancient_street_day.jpg", "ref_04_courtyard_atrium_mezzanine.jpg"],
      "Matte weathered charcoal-grey clay tiles (H models EVERY curved tile!), dark timber underside rafters"),
    A("batch_03", "Eave_QingwaCornerCap", (4.2, 4.4, 4.2), "base_center", "180-320", "750-1450", "2900-5600", "RoofTrim",
      "Snaps flush to 90° exterior corner meetings of Eave_QingwaTiledCanopy_12 at Y=11.8",
      "Sweeping upturned flying-eave corner hip tile cap joining two perpendicular Qingwa canopies with sculpted ceramic ridge beast/scroll finial at the tip.",
      ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Dark grey glazed clay tiles, weathered ceramic ridge dragon-scroll tip, timber soffit"),
    A("batch_03", "Struct_AtriumBalustrade_10", (10.0, 3.8, 1.0), "base_center", "240-440", "950-1850", "3400-6500", "Architecture",
      "Modular 10.0 W x 3.8 H open-atrium railing for Floor 2 & Floor 3 edges; seamless X=±5.0",
      "Authentic courtyard mezzanine balcony railing (directly from ref_04!): weathered carved wood bottom fascia beam, tightly arrayed turned wooden balusters/spindles, ornate geometric inset fretwork rail caps, and capped corner newel posts.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_09_koi_courtyard_veranda.jpg"],
      "Aged dark walnut/grey-brown weathered carved wood, bronze post finials, subtle red lacquer inner rail"),
    A("batch_03", "Struct_CofferedCeilingBay_12", (12.0, 2.2, 12.0), "ceiling_top_center", "200-380", "850-1650", "3400-6200", "Architecture",
      "Top flush at Y=0.0 (hangs down to -2.2 under Floor 2/3 ceiling); seamless X=±6.0, Z=±6.0",
      "Grand vaulted timber ceiling coffer bay (inspired by ref_08!): crisscrossing exposed dark-wood roof beams, recessed arched slatted timber coffer strips, gilded fretwork corner brackets, and central medallion mount for a Palace Chandelier.",
      ["ref_08_grand_beamed_hall.jpg"],
      "Rich dark stained elm/cedar beams, lighter honey-toned ceiling slats, warm gold corner filigree"),
    A("batch_03", "Stair_DragonGrandStaircase", (8.0, 18.5, 17.0), "base_center", "850-1400", "2500-4000", "8500-14000", "MonumentLandmark",
      "Ascends from Floor 1 (Y=0.0, front entry at Z=-8.5) up to Floor 2 (Y=14.5, landing at Z=+8.5); handrails peak at Y=18.5",
      "CENTERPIECE SCULPTED DRAGON GRAND STAIRCASE (directly inspired by ref_06!!): wide stone steps rising between carved wooden balustrades, topped by a breathtaking coiling silver-and-crimson sculpted Chinese dragon wrapping over the upper stair rail with dramatic horned head, glowing amber jaws, whiskers, layered scales, and billowing cloud base.",
      ["ref_06_dragon_grand_staircase.jpg"],
      "Chiseled dark stone treads, carved crimson/gold timber rails, sculpted stone/metallic-bronze dragon with warm red lacquer belly scales"),
    A("batch_03", "Elev_TimberGoldShaft", (7.6, 29.5, 7.6), "base_center", "280-500", "1050-2000", "4000-7500", "Elevator",
      "Spans full Floors 1->3 (Y=0.0 to Y=29.5); clear front doorway on -Z face matching Elev_CarvedSlidingDoors",
      "Heritage luxury glass-and-timber Express Elevator shaft tower: 4 dark lacquered corner columns wrapped in antique brass corner brackets, clear beveled glass side curtain panels, interior brass guide rails, and upturned Qingwa mini-crown cap.",
      ["ref_03_xiangxi_night_skybridge.jpg", "ref_04_courtyard_atrium_mezzanine.jpg"],
      "Dark rosewood frame, brushed brass rails, architectural clear glass (alpha 0.25), Qingwa crown cap"),
    A("batch_03", "Elev_GoldLanternCab", (6.2, 9.2, 6.2), "base_center", "280-480", "1100-2050", "4200-7800", "Elevator",
      "Nests cleanly inside Elev_TimberGoldShaft (X/Z centered, floor flush at Y=0.0)",
      "Opulent imperial elevator cab shaped like a golden palace lantern: warm carved wood-and-brass floor trim, curved glass side walls, glowing warm amber paper ceiling dome, silk tassel corner accents, and subtle lit floor indicator strip.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Burnished antique gold, dark lacquer wood, warm parchment glowing ceiling panel, clear beveled glass"),

    # ==================== BATCH 04 (14): Interior Screens, Lighting, Signage, Carpets & Giant Roof Koi ====================
    A("batch_04", "Elev_CarvedSlidingDoors", (5.2, 8.0, 0.9), "base_center", "200-360", "850-1600", "3200-5800", "Elevator",
      "Snaps onto Elev_TimberGoldShaft front opening (-Z face) on Floors 1, 2 & 3",
      "Pair of intricately carved double sliding elevator doors in deep lacquer red and antique gold, central circular longevity/dragon medallion split cleanly down the center seam, flanked by tiny golden floor lights.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_06_dragon_grand_staircase.jpg"],
      "Lacquer crimson #8B1E14, burnished gold medallion, dark bronze frame track"),
    A("batch_04", "Screen_LatticeSlidingDoor", (8.0, 8.8, 0.8), "base_center", "220-400", "950-1850", "3600-7200", "Screen",
      "Rest on floor at Y=0.0; front ornate carving faces -Z; hollow cutouts in M/H",
      "Authentic Chinese carved hollow lattice room partition / sliding door frame (directly from ref_05 & ref_07!): aged warm walnut wood frame featuring geometric hexagonal & ice-crack lattice cutouts, lower solid recessed carved panel, and gilded corner medallions.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Aged walnut/rosewood timber, dark gold carved relief medallions, crisp hollow lattice openings"),
    A("batch_04", "Screen_CarvedPrivacyFold", (8.4, 7.0, 1.2), "base_center", "240-440", "1050-2000", "4000-7600", "Screen",
      "Free-standing zigzag 4-panel folding screen resting flat on floor Y=0.0",
      "Luxury 4-panel folding privacy screen for booths & VIP suites: hinged dark rosewood frames, backlit rice-paper lattice upper sections, brass hinge barrels, and carved imperial cloud/medallion lower wainscot panels.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Dark rosewood, warm translucent parchment silk panes, antique brass hinges"),
    A("batch_04", "Carpet_HallRunner", (6.0, 0.12, 14.0), "base_center", "24-60", "180-400", "850-2000", "Carpet",
      "Flat floor rug (0.12 stud bevel prevents Z-fighting on floor slabs)",
      "Woven imperial crimson silk hallway runner carpet with ornate antique-gold Greek-key border, central peony/compass medallion, and short fringed ends.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Matte woven wool/silk texture (roughness 0.85), crimson #8B1E14, gold #D9A73E"),
    A("batch_04", "Carpet_VIPRoundRug", (11.0, 0.12, 11.0), "base_center", "40-90", "280-600", "1200-2800", "Carpet",
      "Circular 11.0-stud diameter flat rug centered under Table_VIPRound",
      "Plush circular burgundy-and-gold woven rug featuring concentric lotus rings, auspicious cloud scrolls, and subtle velvety nap shading.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Deep velvet-crimson woven fabric, soft gold thread embroidery normals"),
    A("batch_04", "Carpet_BanquetDragonRug", (16.0, 0.15, 16.0), "base_center", "50-120", "320-700", "1400-3400", "Carpet",
      "Grand 16.0-stud octagonal/circular rug under Table_LazySusanBanquet & Presidential Suite",
      "Monumental royal banquet carpet depicting twin circling golden dragons chasing a flaming pearl around a rich crimson woven field with ornate imperial corner borders.",
      ["ref_08_grand_beamed_hall.jpg"],
      "Dense woven tapestry PBR, rich crimson lacquer base, gleaming muted gold dragon motif"),
    A("batch_04", "Light_PalaceHexChandelier", (6.2, 4.8, 6.2), "ceiling_top_center", "240-440", "1050-2000", "3800-7400", "Lighting",
      "Top chain anchor touches Y=0.0 (hangs down to -4.8 from Struct_CofferedCeilingBay_12 or slab underside)",
      "Iconic giant hexagonal palace wood-and-parchment lantern chandelier (directly from ref_08!!): tiered dark carved timber lattice frame, glowing warm frosted parchment panels, delicate crimson silk tassels hanging from all 6 upturned corners, and carved top rosette.",
      ["ref_08_grand_beamed_hall.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Dark carved teakwood, warm ivory emissive parchment, crimson silk tassels, antique brass hanger chain"),
    A("batch_04", "Light_WovenCalligraphyLamp", (2.2, 3.6, 2.2), "ceiling_top_center", "120-240", "550-1050", "2200-4400", "Lighting",
      "Top cord anchor at Y=0.0 (hangs down to -3.6); ideal above booth tables",
      "Warm glowing cylindrical woven-bamboo/paper pendant lantern with bold painted crimson calligraphy characters & slatted dark timber ribs (directly from ref_05!).",
      ["ref_05_lattice_booth_interior.jpg"],
      "Warm yellow-amber glowing rice paper, bamboo rib cage, brushed red calligraphy motif"),
    A("batch_04", "Light_LanternKnotPair", (2.0, 4.0, 2.0), "ceiling_top_center", "140-260", "650-1250", "2600-5000", "Lighting",
      "Top hanging ring at Y=0.0; hangs under Floor 2 balcony edge beams",
      "Classic Chinese courtyard hanging lantern paired beside a crimson braided Chinese endless-knot charm with long silk tassel (directly from ref_04!).",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Glowing red-orange ribbed silk lantern, vibrant crimson braided cord knot, golden cap rims"),
    A("batch_04", "Sign_ImperialHorizPlaque", (13.5, 4.2, 1.4), "wall_back_center", "180-320", "750-1450", "2800-5200", "Signage",
      "Back mount plate sits flush at Z=0.0; ornate gilded sign FRONT faces -Z (toward street!)",
      "Grand horizontal Imperial Hot Pot storefront signboard with carved rolling-cloud dark timber frame, burnished gold edge trim, deep crimson lacquered field, and glowing backlit golden emblem/calligraphy centerpiece.",
      ["ref_01_ancient_street_day.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Lacquer crimson, dark walnut frame, brushed antique gold, warm amber backlit glow"),
    A("batch_04", "Sign_VerticalCalligraphyBox", (2.2, 7.5, 1.2), "wall_back_center", "100-200", "450-850", "1700-3400", "Signage",
      "Back mounting bracket at Z=0.0; backlit face points -Z",
      "Retro-Xiangxi vertical glowing lightbox shop sign (directly inspired by ref_03!) with carved dark wood frame, warm cream glowing face, and crisp red traditional calligraphy stripe.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Dark wood bracket, warm cream emissive acrylic/paper, crisp vermilion lettering"),
    A("batch_04", "Decor_StoneFuLion", (3.2, 5.2, 4.2), "base_center", "260-480", "1050-2000", "4200-8200", "Decor",
      "Pedestal base centered at Y=0.0; lion face looks forward toward -Z",
      "Guardian imperial stone Fu Lion (Shishi) seated majestically on a chiseled rectangular granite pedestal with carved relief border, curled mane, bronze bell collar, and paw resting atop a carved brocade ball.",
      ["ref_01_ancient_street_day.jpg"],
      "Weathered carved sandstone/granite, muted mossy crevices, subtle bronze collar & brocade sphere"),
    A("batch_04", "Decor_PaperCutValance", (7.8, 2.4, 0.3), "ceiling_top_center", "80-160", "420-850", "1600-3400", "Decor",
      "Top hanging line at Y=0.0 spanning doorway lintels; front faces -Z",
      "Festive row of 7 red Chinese paper-cut pennant flags (Jianzhi banners directly from ref_05!) strung across booth doorways with delicate scalloped bottoms and lattice cutout patterns.",
      ["ref_05_lattice_booth_interior.jpg"],
      "Translucent matte crimson paper, crisp cutout/alpha patterns (VL/L uses clean texture alpha)"),
    A("batch_04", "Decor_GiantRoofKoiSculpture", (14.0, 7.5, 5.0), "base_center", "350-620", "1300-2500", "4800-9000", "Landmark",
      "Mounts prominently on Floor 3 courtyard gallery / eave crest; graceful arc faces -Z",
      "SHOWSTOPPING GIANT ILLUMINATED RED-ORANGE KOI SCULPTURE (directly inspired by ref_09!!): massive arched festive silk-and-wire carp leaping gracefully along the rooftop railing, translucent fiery orange-red body with sweeping ribbed translucent fins and gentle internal glow.",
      ["ref_09_koi_courtyard_veranda.jpg", "ref_03_xiangxi_night_skybridge.jpg"],
      "Translucent vermilion-orange silk/resin emissive gradient, pale pearl belly, subtle ribbed scale normals"),

    # ==================== BATCH 05 (14): Rooftop Koi Courtyard, 5 Tables & 5 Separate Seats ====================
    A("batch_05", "Roof_NaturalKoiPond", (15.0, 2.2, 11.0), "base_center", "320-580", "1250-2400", "4600-8800", "Rooftop",
      "Rests flat on Floor 3 slab at Y=28.5; rim top at +2.2; water surface at +1.4",
      "Naturalistic Chinese courtyard Koi pond basin (directly inspired by ref_09!!): irregular mossy limestone boulders framing the rim, lush green water-plant tufts, dark pebble floor visible under reflective emerald water, floating lily pads, lotus flowers, and swimming orange/white/gold Koi fish.",
      ["ref_09_koi_courtyard_veranda.jpg"],
      "Mossy natural limestone, dark river pebbles, reflective green-teal water, vibrant orange/white Koi"),
    A("batch_05", "Roof_ArchedKoiBridge", (12.5, 3.8, 4.4), "base_center", "260-480", "1050-1950", "3800-7200", "Rooftop",
      "Spans over Roof_NaturalKoiPond lengthwise along X; approach steps sit at Y=0.0",
      "Gracefully arched red-lacquer and dark-timber moon bridge spanning the rooftop Koi pond, featuring curved planked deck with non-slip ribs, turned spindle railings, golden ball post caps, and stone abutment plinths.",
      ["ref_09_koi_courtyard_veranda.jpg"],
      "Aged crimson lacquer rail, dark non-slip plank treads, gold finial caps, carved stone feet"),
    A("batch_05", "Roof_DoubleEavePagoda", (15.5, 14.0, 15.5), "base_center", "650-1100", "2200-3800", "7500-13500", "MonumentLandmark",
      "Covers Presidential Banquet table; 4 corner columns frame clear interior diameter >= 12.2 W x 8.5 H",
      "Majestic double-eave open courtyard pagoda pavilion sheltering the Presidential Suite: stone octagon/square plinth edges, 4 carved dark rosewood columns, sweeping double-tiered upturned dark Qingwa clay tiled roofs with emerald-glazed ridge accents, golden lotus finial spire, and hanging corner lanterns.",
      ["ref_09_koi_courtyard_veranda.jpg", "ref_01_ancient_street_day.jpg"],
      "Dark rosewood columns, Qingwa clay & jade-green glazed roof ridges, antique gold finial, glowing corner lanterns"),
    A("batch_05", "Roof_CourtyardTreeCluster", (8.0, 11.5, 8.0), "base_center", "280-520", "1100-2100", "4000-7600", "Rooftop",
      "Planter rock base flat at Y=0.0; canopy rises above head height (>= 6.5 clear)",
      "Scenic courtyard planter cluster directly inspired by ref_09: low wooden-rimmed planter filled with mossy boulders, broad tropical green banana-leaf palms, delicate twisting ornamental tree trunk, and lush layered foliage canopy.",
      ["ref_09_koi_courtyard_veranda.jpg"],
      "Natural bark, broad glossy banana leaves, airy leafy canopy cards (L/M) or sculpted leaves (H), mossy rocks"),
    A("batch_05", "Table_CarvedTimber4Seat", (5.4, 3.0, 5.4), "base_center", "180-320", "750-1400", "2800-5200", "Table",
      "Tabletop flush at Y=3.0 (hosts Pot_01..02); XZ centered; open underside for bench/chair tuck",
      "Heavy authentic carved Sichuan square rosewood hot pot dining table (directly from ref_07 & ref_08!): recessed inlaid induction burner ring, intricate scroll-carved skirt apron, thick molded legs with cross stretchers, and rich lacquered wood grain.",
      ["ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Rich dark rosewood / cherry lacquer, brushed dark steel burner ring, warm satin varnish"),
    A("batch_05", "Table_BoothTimberRect", (4.2, 3.0, 6.0), "base_center", "180-320", "700-1350", "2600-5000", "Table",
      "Tabletop flush at Y=3.0; long axis along Z so benches sit flush on Z=±4.4 or X=±3.5",
      "Rectangular carved walnut hot pot booth table with beveled protective brass corner trims, central induction burner inset, carved lattice side apron, and sturdy double-pedestal base.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Warm dark walnut, recessed black glass burner, brass corner mounts"),
    A("batch_05", "Table_VIPRoundLacquer", (7.2, 3.1, 7.2), "base_center", "220-400", "900-1700", "3200-6000", "Table",
      "Circular diameter 7.2, tabletop flush at Y=3.1 (hosts Pot_03_QuadGrid + dish)",
      "Refined round red-cloth-draped banquet table (inspired by ref_04!) resting over dark carved pedestal legs, pleated deep crimson tablecloth, inlaid glass protective top plate, subtle gold cord piping, and central burner ring.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Rich crimson woven cloth, subtle satin sheen glass top, carved mahogany base, gold piping", is_circle=True),
    A("batch_05", "Table_LazySusanBanquet", (11.5, 3.4, 11.5), "base_center", "280-500", "1100-2100", "4000-7600", "Table",
      "Circular diameter 11.5, tabletop flush at Y=3.4; raised central Lazy Susan ring top at Y=3.55",
      "Grand 10-seat imperial banquet round table: draped deep crimson & gold-brocade cloth, beveled white marble outer rim, gleaming rotating jade-green/gold inner Lazy Susan turntable ring, brass rim trim, and carved dragon pedestal.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Cream veined marble, jade-tinted tempered glass turntable, crimson silk drape, brushed brass rim", is_circle=True),
    A("batch_05", "Table_VerandaGardenStone", (6.6, 3.0, 6.6), "base_center", "200-360", "850-1600", "3200-5800", "Table",
      "Octagonal stone garden table, top flush at Y=3.0 (hosts Pot_04_NineGridButterBear)",
      "Courtyard lakeside veranda stone dining table inspired by ref_09: chiseled pale mossy granite octagonal slab with inlaid dark jade lotus center border, carved stone drum pedestal base, and brass induction plate.",
      ["ref_09_koi_courtyard_veranda.jpg"],
      "Pale weathered granite, moss accents, inlaid dark celadon jade ring, brushed brass", is_circle=True),
    A("batch_05", "Seat_CarvedWoodBench", (4.6, 2.0, 1.8), "base_center", "140-260", "550-1050", "2000-3800", "Seat",
      "Seat surface top at Y=1.8..2.0; long axis along X (tucks neatly beside Table_CarvedTimber4Seat)",
      "Authentic Sichuan long wooden hot pot dining bench (directly from ref_08!!): thick beveled crimson-stained plank seat, angled splayed mortise-and-tenon legs, lower stretcher rails, and subtle edge carving.",
      ["ref_08_grand_beamed_hall.jpg"],
      "Warm cherry-red lacquered elm wood, satin clearcoat, worn foot-rail edges"),
    A("batch_05", "Seat_SichuanTimberChair", (2.2, 4.0, 2.3), "base_center", "150-280", "650-1250", "2400-4600", "Seat",
      "Seat front faces -Z; seat height Y=1.9, backrest rises to Y=4.0",
      "Traditional straight-backed carved wooden Sichuan dining chair (from ref_04 & ref_05!): curved yoke crest rail, pierced central medallion back splat, warm wood frame, subtle crimson silk seat cushion, and brass foot ferrules.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_05_lattice_booth_interior.jpg"],
      "Dark walnut timber, muted crimson cushion fabric, antique brass feet"),
    A("batch_05", "Seat_VelvetBoothBench", (6.2, 4.6, 2.8), "base_center", "140-260", "600-1150", "2300-4400", "Seat",
      "Seat front faces -Z; back panel sits flush at +Z (matches Table_BoothTimberRect)",
      "Plush tufted red velvet booth sofa framed in carved dark rosewood: high vertical diamond-tufted backrest, brass nailhead stud trim, gold crest cap molding, dark wood plinth toe-kick, and thick padded seat cushion.",
      ["ref_07_shudaxia_booths_sidecarts.jpg"],
      "Deep tufted crimson velvet, brass studs, dark rosewood outer shell"),
    A("batch_05", "Seat_VIPVelvetArmchair", (2.6, 4.6, 2.6), "base_center", "200-360", "850-1650", "3200-6000", "Seat",
      "Seat front faces -Z; arched backrest reaches Y=4.6",
      "High-back imperial VIP dining armchair: sweeping carved gilded wood frame wrapping deep ruby velvet upholstery, button-tufted back, padded scroll armrests, and cabriole dark wood legs with brass sabots.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_09_koi_courtyard_veranda.jpg"],
      "Ruby velvet, carved rosewood, antique gold leaf trim, brass feet"),
    A("batch_05", "Seat_BanquetDragonChair", (2.8, 5.0, 2.8), "base_center", "240-440", "1050-2000", "3800-7400", "Seat",
      "Seat front faces -Z; ornate dragon crest reaches Y=5.0",
      "Flagship royal banquet throne dining chair: towering carved horseshoe backrest crowned with twin gilded dragon-head finials, embossed central golden coin medallion, plush crimson silk seat, and lion-claw carved legs.",
      ["ref_06_dragon_grand_staircase.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Dark rosewood lacquer, sculpted antique gold dragon crest, rich crimson damask cushion"),

    # ==================== BATCH 06 (12): 10 Functional Restaurant Stations + Counter Props ====================
    A("batch_06", "Station_TimberCashierDesk", (7.8, 4.8, 3.4), "base_center", "240-420", "900-1750", "3400-6400", "Station",
      "Guest-facing carved front faces -Z; staff counter top at Y=3.6",
      "Heritage timber-and-marble Unified Level 1 Cashier Desk (from ref_04!): rich carved front coin-medallion panels, white veined marble counter, modern retro-styled POS touch terminal, brass service bell, wooden abacus, and neat payment tray.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Dark lacquer rosewood, crimson recessed panels, veined marble top, brass bell, crisp glowing POS screen"),
    A("batch_06", "Station_OpenKitchenPass", (9.6, 9.6, 4.2), "base_center", "280-520", "1150-2200", "4400-8200", "Station",
      "Serving pass window faces -Z (toward Dining Hall); rear wall edge at +Z",
      "Authentic theatrical open hot-pot kitchen pass station: brushed stainless steel boiling broth vats & copper stock pots, heavy overhead timber-clad exhaust hood with riveted steel risers, hung cleavers & skimmers, prep shelf, and warm heat lamps.",
      ["ref_08_grand_beamed_hall.jpg", "ref_04_courtyard_atrium_mezzanine.jpg"],
      "Brushed stainless steel, hammered copper pots, dark timber hood wrap, warm amber heat lamps"),
    A("batch_06", "Station_DIYSaucePavilion", (8.4, 8.2, 4.0), "base_center", "260-480", "1050-2000", "4000-7600", "Station",
      "Guest front faces -Z; counter top at Y=3.5",
      "Mini Qingwa-roofed DIY Hot Pot Sauce Mixing Bar pavilion! 8 recessed ceramic condiment bowls (chili oil, sesame paste, garlic, scallions, cilantro, satay, vinegar, soy) with tiny brass ladles, sneeze-guard glass canopy, soy bottles, and wood cabinet doors.",
      ["ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Dark carved wood, marble counter, glossy vivid sauce bowls, clear glass guard, Qingwa roof trim"),
    A("batch_06", "Station_WaitingLoungeBench", (7.4, 3.6, 2.8), "base_center", "180-320", "750-1450", "2800-5200", "Station",
      "Seat front faces -Z; pairs beside Station_NailSalonAlcove",
      "Tufted crimson-and-gold courtyard waiting bench with rolled bolsters, carved dark wood armrests, turned legs, and brass corner accents for guests queued outside.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Tufted velvet crimson, gold piping, dark stained walnut legs"),
    A("batch_06", "Station_WaitingSnackCart", (4.4, 4.6, 2.6), "base_center", "220-400", "900-1700", "3400-6400", "Station",
      "Push handle at +X, front display faces -Z; wheels touch Y=0.0",
      "Playful Haidilao-inspired complimentary waiting snack cart in heritage wood & brass: glass pastry dome, tiny ceramic trays of watermelon/peanuts/plum candies, sour plum juice dispenser jar, slatted lower shelf, and spoked brass wheels.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Lacquer wood, antique brass trim, clear glass dome, colorful glossy snack treats"),
    A("batch_06", "Station_NailSalonAlcove", (6.0, 5.0, 3.4), "base_center", "240-440", "950-1850", "3600-6800", "Station",
      "Guest front faces -Z; table height Y=3.0",
      "Famous hot-pot waiting perk! Heritage-chic manicure desk in cream marble, rose-gold & dark walnut wood trim, lit vanity mirror arch, tiny lined-up nail polish bottle racks, soft hand rest cushion, and warm desk lamp.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Soft blush-cream marble, brushed rose-gold, dark walnut accents, glossy miniature polish bottles"),
    A("batch_06", "Station_BianLianOperaStage", (14.0, 11.5, 8.5), "base_center", "350-650", "1400-2600", "5200-9800", "Station",
      "Audience-facing front apron at -Z; stage deck top flush at Y=1.2 (for Performer rig)",
      "Raised Sichuan Bian Lian face-changing opera stage: sweeping crimson-and-gold Qingwa roof canopy, carved raised platform steps, draped velvet proscenium curtains, glowing golden sunburst backdrop gong, and 4 festive glowing stage lanterns.",
      ["ref_03_xiangxi_night_skybridge.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Deep velvet crimson curtains, gilded sun backdrop, dark teakwood deck, Qingwa roof, warm glowing lanterns"),
    A("batch_06", "Station_IntakeConveyor", (10.5, 5.2, 3.6), "base_center", "240-420", "950-1800", "3600-6600", "Station",
      "Long belt axis runs along X (-5.25 -> +5.25); belt top surface at Y=2.8",
      "100% AFK rear dock intake conveyor belt combining heritage industrial charm with crisp gameplay readability: riveted charcoal steel rollers, rubberized segmented belt, brass directional arrow decals, wooden guide rails, scanner gate arch, and glowing green status LED.",
      ["ref_02_service_alley_trikes.jpg"],
      "Dark ribbed rubber belt, gunmetal riveted frame, brushed brass arrows, emissive green LED"),
    A("batch_06", "Station_RobotChargingDock", (4.4, 4.8, 3.6), "base_center", "220-400", "850-1650", "3200-6000", "Station",
      "Robot docking bay faces -Z; floor contact ring flush at Y=0.25",
      "Sleek low-profile charging alcove styled to harmonize with Sichuan wood interiors: curved dark-lacquer & charcoal dock housing, glowing cyan #3FD8F5 induction ring pad, vertical backlit charge bar meter, and brass trim.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Matte dark charcoal, lacquer-wood trim, emissive cyan LED bar & floor pad"),
    A("batch_06", "Station_CourtyardTeaSet", (5.8, 2.2, 4.2), "base_center", "180-340", "750-1450", "2800-5400", "Station",
      "Low tea table rests flat at Y=0.0; cushions included tightly flanking X sides",
      "Serene Mezzanine gongfu tea lounge set: low carved dark-wood slatted table, celadon ceramic teapot, 4 tiny tea cups on bamboo draining tray, brass kettle, and 2 flat embroidered crimson floor cushions.",
      ["ref_04_courtyard_atrium_mezzanine.jpg", "ref_05_lattice_booth_interior.jpg"],
      "Dark carved rootwood, celadon jade glaze ceramic, brushed brass kettle, woven bamboo tray"),
    A("batch_06", "Prop_CashStackBundle", (2.2, 0.9, 1.4), "base_center", "60-120", "320-650", "1200-2400", "Prop",
      "Rest flat on Cashier Desk or Collect Cash Pad (Y=0.0)",
      "Chunky Roblox-readable bundle of bound crisp green cash stacks held by imperial gold paper bands with scattered shiny gold coins beside it.",
      ["ref_04_courtyard_atrium_mezzanine.jpg"],
      "Vibrant money green #4EE44E bills, satin gold bands, shiny brass/gold coins"),
    A("batch_06", "Prop_CondimentSet", (3.6, 1.9, 2.4), "base_center", "120-240", "550-1100", "2100-4000", "Prop",
      "Rest flat on tabletop (Y=3.0..3.4)",
      "Authentic Sichuan hot pot table condiment caddy (from ref_05 & ref_07!): carved miniature wooden tray holding chili oil jar, vinegar bottle, wooden chopstick bucket packed with sticks, small porcelain dipping bowls, and folded tissue box.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Warm teak tray, glossy dark-amber glass bottles, white porcelain, crisp wood chopsticks"),

    # ==================== BATCH 07 (14): 5 Pots, 3 Hero Dishes & 6 Delivery / Side-Cart / Perk Props ====================
    A("batch_07", "Pot_01_Single", (3.8, 1.6, 3.2), "base_center", "120-240", "550-1100", "2200-4200", "Pot",
      "Tabletop flush at Y=0.0; broth surface fully visible from above (NO lid!)",
      "Tier 1 Common Single Hot Pot vessel: hammered stainless steel pot with twin black heat-safe ear handles filled with steaming creamy bone broth, sliced scallions, goji berries, mushrooms, and tofu cubes.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Brushed stainless steel, glossy creamy broth, vibrant fresh herb/goji toppings"),
    A("batch_07", "Pot_02_YinYang", (4.2, 1.7, 3.5), "base_center", "160-300", "700-1350", "2800-5200", "Pot",
      "Tabletop flush at Y=0.0; open S-curved divider showing both broths cleanly",
      "Tier 2 Rare Yin-Yang Dual Hot Pot (Yuanyang): hammered warm antique copper pot split by crisp S-curve divider — blazing glossy crimson Sichuan Mala chili broth on left, silky ivory tomato/bone broth with mushrooms & greens on right.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Hammered warm copper, glossy oil chili broth with whole dried chilies/peppercorns, creamy white bone broth"),
    A("batch_07", "Pot_03_QuadGrid", (4.4, 1.8, 4.4), "base_center", "180-320", "750-1450", "3000-5600", "Pot",
      "Tabletop flush at Y=0.0; square brass pot divided cleanly into 4 quadrants",
      "Tier 3 Epic Quad-Grid 4-Flavor Pot: sculpted brushed bronze-gold square pot with rounded corners & side ring handles containing 4 distinct broths: Mala chili, rich tomato, wild forest mushroom, and golden chicken broth.",
      ["ref_07_shudaxia_booths_sidecarts.jpg"],
      "Brushed antique brass, 4 glossy distinct colored broth shaders with miniature floating garnish"),
    A("batch_07", "Pot_04_NineGridButterBear", (4.6, 2.8, 4.6), "base_center", "220-400", "950-1850", "3600-7000", "Pot",
      "Tabletop flush at Y=0.0; sculpted cute butter bear sits right in the center grid cell!",
      "Tier 4 Legendary 9-Grid Chongqing Spicy Hot Pot! Iconic deep crimson-and-brass 3x3 grid iron pot brimming with bubbling fiery Mala chili oil, dried chilies, and an adorable sculpted golden beef-tallow Butter Bear perched proudly in the center compartment.",
      ["ref_07_shudaxia_booths_sidecarts.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Lacquer crimson rim, brushed gold bands, glossy fiery chili oil, creamy golden butter bear sculpt"),
    A("batch_07", "Pot_05_RoyalDragonBanquet", (6.0, 4.4, 5.2), "base_center", "260-480", "1100-2100", "4200-8200", "Pot",
      "Tabletop flush at Y=0.0; twin arching dragons frame an open clear view of bubbling broth!",
      "Tier 5 Mythic Royal Dragon Banquet centerpiece vessel: pedestal-raised burnished imperial gold cauldron, twin ornate sculpted dragons arching upward to meet over a glowing pearl crest, open rim brimming with golden-crimson royal broth.",
      ["ref_06_dragon_grand_staircase.jpg", "ref_08_grand_beamed_hall.jpg"],
      "Gleaming imperial gold, crimson lacquer enamel, glossy broth surface, tiny jade medallion inlays"),
    A("batch_07", "Dish_WagyuBeefRose", (2.6, 1.2, 2.6), "base_center", "120-240", "600-1200", "2400-4800", "Dish",
      "Flat ceramic platter bottom at Y=0.0",
      "Luxury A5 Wagyu Beef Rose hero dish: square matte-black gold-rimmed lacquer plate displaying spiraled ribbons of marbled crimson-and-ivory A5 beef sculpted into a blooming rose over dark green perilla leaves.",
      ["ref_05_lattice_booth_interior.jpg", "ref_07_shudaxia_booths_sidecarts.jpg"],
      "Matte black lacquer, gold rim, rich marbled beef shader, fresh green leaf garnish"),
    A("batch_07", "Dish_KingCrabPlatter", (3.2, 1.3, 2.4), "base_center", "160-300", "700-1400", "2800-5400", "Dish",
      "Oval brass-trimmed platter bottom at Y=0.0",
      "Fresh King Crab hero platter: oval golden-edged tray heaped with translucent glistening crushed ice cubes supporting vivid coral-red king crab legs, bright lemon wedges, and a tiny green dipping sauce bowl.",
      ["ref_07_shudaxia_booths_sidecarts.jpg"],
      "Translucent icy crystals, glossy vivid coral-red crab shell, antique gold rim, lemon yellow"),
    A("batch_07", "Dish_ImperialDragonTower", (3.0, 3.8, 3.0), "base_center", "200-360", "900-1750", "3400-6800", "Dish",
      "Dry-ice cloud base flat at Y=0.0; 3 vertical tiers topped by golden flame/pearl",
      "Mythic 3-tier Imperial Dragon seafood & wagyu tasting tower rising from sculpted white dry-ice vapor puffs: stacked gold-edged round platters holding spiny lobster, dumplings, rolled meats, and topped by a glowing golden garnish finial.",
      ["ref_08_grand_beamed_hall.jpg"],
      "Fluffy frosted vapor base, glossy crimson lobster, brushed brass stand, warm glowing crest"),
    A("batch_07", "Prop_SideCaddyCart", (3.4, 3.6, 2.2), "base_center", "140-260", "650-1250", "2400-4600", "Prop",
      "Rests flat beside dining tables at Y=0.0 (signature prop directly from ref_07!!)",
      "AUTHENTIC SHU DAXIA 2-TIER WOODEN SIDE INGREDIENT CADDY CART (directly modeled from ref_07!): square warm walnut wooden rolling side table placed right beside hot pot booths, slotted upper shelf holding extra meat plate & tissue box, lower shelf holding folded menu/napkins, and 4 tiny caster wheels.",
      ["ref_07_shudaxia_booths_sidecarts.jpg"],
      "Warm satin walnut timber, cream porcelain plate, wooden tissue box, dark steel casters"),
    A("batch_07", "Prop_DeliveryRobot", (2.8, 6.2, 2.8), "base_center", "220-380", "950-1800", "3400-6400", "Prop",
      "Wheels flat at Y=0.0; cute cat-ear face screen points -Z",
      "Adorable high-tech restaurant delivery robot (BellaBot / Pudu style dressed in subtle imperial red/gold stripes!): rounded pearl-white body, glowing cyan LED smiling face screen, 3 stacked open serving trays, tiny red neckerchief collar, and stable circular base.",
      ["ref_07_shudaxia_booths_sidecarts.jpg"],
      "Glossy pearl white shell, charcoal screen w/ glowing cyan eyes, lacquer red collar trim, brushed gold badge"),
    A("batch_07", "Prop_SupplyCrate_Std", (3.4, 3.2, 3.4), "base_center", "100-180", "450-850", "1700-3400", "Prop",
      "Flat bottom at Y=0.0; stacks cleanly on conveyor Y=2.8 or rear dock",
      "Sturdy slatted pine wooden ingredient delivery crate reinforced with iron corner brackets, diagonal braces, and a stamped crimson 'IMPERIAL' shipping emblem on each side.",
      ["ref_02_service_alley_trikes.jpg"],
      "Raw slatted pine wood, dark stamped stencil logo, matte iron corner braces"),
    A("batch_07", "Prop_SupplyCrate_Gold2x", (3.4, 3.8, 3.4), "base_center", "160-300", "700-1350", "2600-5000", "Prop",
      "Flat bottom at Y=0.0; embossed 3D '2X' badge faces outward on all 4 sides",
      "Rare sparkling Golden Parcel supply crate (optional 2x burst reward): ornate brushed gold metal-bound lacquer chest with raised 3D cream-and-red '2X' emblem plates, silk ribbon cross-straps, and top golden bow knot.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Gleaming imperial gold, crimson silk bow, crisp raised 3D '2X' emblem, subtle emissive trim"),
    A("batch_07", "Prop_CompanionBearPlushie", (2.8, 3.8, 2.5), "base_center", "180-340", "750-1450", "2900-5600", "Prop",
      "Seated plushie base flat at Y=0.0; cute face points -Z",
      "Plump cuddly hot-pot companion teddy bear plushie seated on a chair/tabletop wearing a tiny crimson imperial silk scarf with golden bell — soft sculpted ears, rounded snout, stitched paws.",
      ["ref_05_lattice_booth_interior.jpg"],
      "Soft warm caramel faux-fur matte shading (roughness 0.9), crimson silk scarf, tiny shiny gold bell"),
    A("batch_07", "Prop_BirthdayCake", (3.6, 3.8, 3.6), "base_center", "200-360", "850-1650", "3200-6000", "Prop",
      "Round brass cake stand flat at Y=0.0",
      "Festive 2-tier Birthday Swarm celebration cake on a golden pedestal stand: smooth cream frosting, glossy strawberry-pink drip glaze, piped whipped rosettes, fresh red berries, and 5 glowing lit birthday candles.",
      ["ref_05_lattice_booth_interior.jpg"],
      "Matte cream frosting, glossy red berry/strawberry glaze, brushed brass stand, warm emissive candle flames"),

    # ==================== BATCH 08 (13): All 13 Supplier Vehicles ====================
    A("batch_08", "Veh_01_WalkerCart", (2.8, 3.4, 4.4), "base_center", "180-320", "750-1400", "2600-5000", "Vehicle",
      "Wheels rest at Y=0.0; front cart faces -Z (rear push handles at +Z)",
      "Tier 1 Old-Town Wooden Handcart (+10 drop): rustic slatted timber push-cart directly echoing the weathered wooden cart on the left side of ref_02! Spoked wooden/iron wheels, front support legs, stacked burlap/wooden supply boxes.",
      ["ref_02_service_alley_trikes.jpg"],
      "Weathered dark pine slats, iron wheel rims, burlap/pine cargo crates"),
    A("batch_08", "Veh_02_RedCargoTrike", (3.4, 4.2, 6.2), "base_center", "240-440", "950-1850", "3400-6400", "Vehicle",
      "All 3 rubber tires touch Y=0.0; headlight & handlebars face -Z",
      "Tier 2 SIGNATURE RED SICHUAN CARGO TRICYCLE (+100 drop — directly modeled from the hero red trike in ref_02!!): round chrome headlight, tubular handlebar steering fork, red painted steel slatted flatbed cargo box, bench saddle, mudguards, and crisp spoked motorcycle tires.",
      ["ref_02_service_alley_trikes.jpg"],
      "Slightly weathered vermilion-red enamel steel, dark rubber tires, worn leather saddle, brushed steel fork"),
    A("batch_08", "Veh_03_VintageVan", (5.0, 4.8, 9.5), "base_center", "240-440", "950-1850", "3400-6500", "Vehicle",
      "All 4 tires touch Y=0.0; windshield & headlights face -Z",
      "Tier 3 Charming Imperial Delivery Van (+1K drop): rounded retro-modern kei/delivery van painted lacquer crimson & warm cream two-tone, gold crest emblem on side doors, chrome bumpers, roof rack with strapped crate, tinted glass cab.",
      ["ref_02_service_alley_trikes.jpg"],
      "Gloss lacquer crimson & cream paint, dark rubber tires, chrome trim, tinted reflective cab glass"),
    A("batch_08", "Veh_04_SmallTruck", (5.6, 5.8, 11.2), "base_center", "260-480", "1050-2000", "3800-7000", "Vehicle",
      "Tires touch Y=0.0; cab front faces -Z",
      "Tier 4 Checkpoint Small Box Truck (+10K drop): cab-over-engine crimson truck cab with crisp front grille & amber fog lights, boxy corrugated cream cargo box branded with imperial gold hot-pot badge, side mirrors & mudflaps.",
      ["ref_02_service_alley_trikes.jpg"],
      "Semi-gloss crimson cab, brushed cream aluminum cargo box, dark chassis & tires"),
    A("batch_08", "Veh_05_RefrigeratedTruck", (6.2, 6.8, 13.5), "base_center", "280-520", "1100-2100", "4000-7600", "Vehicle",
      "Tires touch Y=0.0; cab faces -Z",
      "Tier 5 Cold-Chain Refrigerated Truck (+100K drop): crisp ice-white & frost-blue insulated reefer body, prominent roof-mounted refrigeration compressor unit above the cab, chrome rear latch bars, frosted badge emblem, dual rear axles.",
      ["ref_02_service_alley_trikes.jpg"],
      "Clean pearl-white insulated panels, brushed aluminum cooling unit, cyan-blue accent stripe"),
    A("batch_08", "Veh_06_ContainerTruck", (6.8, 7.8, 16.5), "base_center", "300-560", "1200-2200", "4200-7800", "Vehicle",
      "Tires touch Y=0.0; tractor faces -Z",
      "Tier 6 Heavy Container Truck (+1M drop): rugged dark blue-steel cab tractor hauling a ribbed corrugated maritime intermodal container (crimson/teal) with corner twist-locks, side fuel tanks, exhaust stack, and heavy flatbed chassis.",
      ["ref_02_service_alley_trikes.jpg"],
      "Industrial navy-blue cab, weathered corrugated container steel, chrome exhaust & rims"),
    A("batch_08", "Veh_07_18WheelerRig", (7.4, 8.6, 22.0), "base_center", "340-600", "1300-2500", "4800-8800", "Vehicle",
      "All tires touch Y=0.0; tractor grille faces -Z; length <= 22.0 studs",
      "Tier 7 Flagship Imperial 18-Wheeler Tractor-Trailer (+10M drop): gleaming crimson-and-gold armored semi cab with chrome bull-bar, twin vertical exhaust stacks, sleeper cabin, hauling a long golden-emblem box trailer over 18 realistic wheels.",
      ["ref_02_service_alley_trikes.jpg"],
      "Deep metallic crimson paint, polished chrome grille/stacks, imperial gold crest decal, matte dark rubber"),
    A("batch_08", "Veh_08_RiverSampanBoat", (5.8, 4.8, 12.5), "base_center", "220-400", "900-1750", "3200-6200", "Vehicle",
      "Waterline sits at Y=0.5 (hull bottom Y=0.0); pointed bow faces -Z",
      "Tier 8 Checkpoint Traditional River Cargo Boat (+100M drop): authentic curved Sichuan wooden sampan hull with arched woven bamboo rain canopy shelter, stacked wooden crates midship, warm glowing bow paper lantern, and stern tiller rudder.",
      ["ref_01_ancient_street_day.jpg", "ref_02_service_alley_trikes.jpg"],
      "Dark tarred timber hull, warm woven bamboo roof, glowing amber bow lantern, pine crates"),
    A("batch_08", "Veh_09_CargoTrawler", (6.8, 8.2, 15.5), "base_center", "260-480", "1050-2000", "3800-7200", "Vehicle",
      "Waterline at Y=0.8; bow faces -Z",
      "Tier 9 Big Maritime Cargo Trawler (+1B drop): sturdy dark navy-and-rust-red steel hull, raised wheelhouse with recessed glowing bridge windows, tall red smokestack funnel, mast crane rigging, life rings, and refrigerated blue deck cargo pods.",
      ["ref_02_service_alley_trikes.jpg"],
      "Navy marine steel, safety orange wheelhouse roof, white trim, oxidized deck rails"),
    A("batch_08", "Veh_10_OceanContainerShip", (8.5, 10.5, 20.0), "base_center", "320-580", "1250-2400", "4500-8500", "Vehicle",
      "Waterline at Y=1.0; bulbous bow faces -Z; beam <= 8.5 (fits Canal cleanly!)",
      "Tier 10 Giant Ocean Container Ship (+10B drop): dramatic tapered deep-crimson & charcoal freighter hull stacked neatly with multi-colored corrugated intermodal shipping containers (gold, crimson, teal, navy, emerald), towering aft white bridge deck, and funnel.",
      ["ref_02_service_alley_trikes.jpg"],
      "Deep marine crimson/charcoal steel, vibrant matte corrugated containers, crisp white bridge"),
    A("batch_08", "Veh_11_CargoPropPlane", (14.5, 5.6, 12.0), "base_center", "280-520", "1100-2100", "4000-7600", "Vehicle",
      "All 3 landing gear tires touch Y=0.0; nose cone faces -Z",
      "Tier 11 Checkpoint Twin-Prop Cargo Plane (+100B drop): vintage-modern brushed silver & lacquer-red turboprop airlifter with high wing span, twin wing-mounted golden nacelles & 4-blade propellers, cockpit glazing, dorsal beacon, and sturdy tripod landing gear.",
      ["ref_02_service_alley_trikes.jpg"],
      "Satin aluminum fuselage, crimson tail fin & stripe, brushed gold nacelles, tinted cockpit glass"),
    A("batch_08", "Veh_12_HeavyAirFreighter", (17.5, 8.8, 15.5), "base_center", "340-600", "1300-2500", "4600-8600", "Vehicle",
      "Landing gear tires touch Y=0.0; nose faces -Z",
      "Tier 12 Heavy Quad-Jet Air Freighter (+1T drop): imposing high-T-tail pearl-white & royal-crimson cargo jet with gold dorsal crown stripe, 4 under-wing turbofan engine pods with glowing blue intake rings, side cargo door seams, and heavy bogie landing gear.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Gloss pearl-white aerospace paint, crimson T-tail, brushed gold nose cap, subtle emissive cyan turbine rings"),
    A("batch_08", "Veh_13_CosmicSpaceship", (14.0, 7.6, 14.0), "base_center", "340-620", "1350-2600", "5000-9400", "Vehicle",
      "4 landing struts rest at Y=0.0 (can also hover cleanly over Orbital Beam Pad)",
      "Tier 13 ULTIMATE COSMIC SPACESHIP (+10T drop): majestic imperial sci-fi saucer-corvette uniting golden palace dome silhouettes with glowing cyan antigrav ring thrusters, royal violet upper hull trim, crimson stabilizer fins, crystal cockpit dome, and 4 articulated landing feet.",
      ["ref_03_xiangxi_night_skybridge.jpg"],
      "Metallic brushed gold & royal violet #7E3AF2 hull, emissive cyan #3FD8F5 rim thrusters, tinted crystal dome"),
]

ASSET_BY_ID = {a["asset_id"]: a for a in ASSETS}

def check_rot_size(size_studs, yaw_deg):
    rad = math.radians(yaw_deg)
    c, s = abs(math.cos(rad)), abs(math.sin(rad))
    return (
        size_studs["W"] * c + size_studs["D"] * s,
        size_studs["H"],
        size_studs["W"] * s + size_studs["D"] * c,
    )

# ==================== WORLD PLACEMENTS (340 x 260 studs) ====================
# 6 empty 48x52 plot pads preserved at X=±41, Z=-64/0/+64
WORLD_PLACEMENTS = []
def wp(aid, x, y, z, yaw=0, group="world"):
    WORLD_PLACEMENTS.append({"asset_id": aid, "x": x, "y": y, "z": z, "yaw_deg": yaw, "group": group})

# Central Cobblestone Avenue (11 tiles * 24 = 264 studs Z in [-132, +132] clipped neatly at ±130)
for z in range(-120, 121, 24):
    wp("Street_CobbleAvenueTile_24", 0.0, -0.6, float(z), 0, "street")
    wp("Street_SteppedSidewalk_24", -14.0, 0.0, float(z), 0, "street")
    wp("Street_SteppedSidewalk_24",  14.0, 0.0, float(z), 180, "street")

# Alley Curbs filling 12-stud gaps between plots (Z = -96, -32, +32, +96)
for z in (-96, -32, 32, 96):
    wp("Street_AlleyCurbFiller_12", -41.0, -0.6, float(z), 0, "street")
    wp("Street_AlleyCurbFiller_12",  41.0, -0.6, float(z), 0, "street")

# Street Landmarks: South Paifang Gate & North Towering Diaojiaolou Sky-Bridge
wp("Street_PaifangSouthGate", 0.0, 0.0, -114.0, 0, "landmark")
wp("Street_DiaojiaolouSkyBridge", 0.0, 0.0, 114.0, 180, "landmark")

# Ambient Corner Shop Facades flanking the South & North plaza openings
for sx, syaw in ((-26.0, 90), (26.0, -90)):
    for sz in (-108.0, 108.0):
        wp("Street_AmbientShopFacade_24", sx, 0.0, sz, syaw, "street_arch")

# Floating sculptural Koi Silk Lanterns suspended across avenue
for z in (-76, -42, -8, 26, 60, 88):
    wp("Street_FloatingKoiLanterns", 0.0, 17.5, float(z), 0, "street_decor")

# Dragon Lamp Posts + Hanging Calligraphy Banners flanking sidewalks
for z in (-86, -50, -18, 18, 50, 86):
    wp("Street_DragonLampPost", -12.6, 0.5, float(z), -90, "street_decor")
    wp("Street_DragonLampPost",  12.6, 0.5, float(z),  90, "street_decor")
    wp("Street_CalligraphyBanner", -14.2, 8.8, float(z), -90, "street_decor")
    wp("Street_CalligraphyBanner",  14.2, 8.8, float(z),  90, "street_decor")

# Street Market Awning Stalls & Planter Trellis Boxes on side-alley plazas
for z in (-32, 32):
    wp("Street_MarketAwningStall", -20.5, 0.5, float(z), 90, "street_props")
    wp("Street_MarketAwningStall",  20.5, 0.5, float(z), -90, "street_props")
    wp("Street_PlanterTrellisBox", -16.8, 0.5, float(z) - 8.0, 90, "street_props")
    wp("Street_PlanterTrellisBox",  16.8, 0.5, float(z) + 8.0, -90, "street_props")

# [DINE HERE!] Customer Mode pedestals outside every plot
for px, pyaw in ((-41, 180), (41, 0)):
    side_sign = -1 if px < 0 else 1
    for pz in (-64, 0, 64):
        wp("Pad_DineHerePedestal", px - side_sign * 25.0, 0.5, pz + (6.5 if px > 0 else -6.5), -90 if px < 0 else 90, "gameplay_pad")

# Rear 4-Lane Logistics Terrain (Both West -1 and East +1)
for side in (-1, 1):
    for z in range(-120, 121, 24):
        wp("Logi_ServiceRoadTile_24", side * 74.0, -0.6, float(z), 0, "logistics")
        wp("Logi_StoneQuayWall_24", side * 85.0, -6.0, float(z), 0 if side == 1 else 180, "logistics")
        wp("Logi_CanalWaterSegment_24", side * 98.5, -3.4, float(z), 0, "logistics")
        wp("Logi_CliffHillsideTier_24", side * 114.5, -2.5, float(z), 0 if side == 1 else 180, "logistics")
        wp("Logi_RunwayStripTile_24", side * 129.5, 9.0, float(z), 0, "logistics")

    # 3 Timber Cargo Piers + Red Harbor Jib Cranes aligned with plots Z=-64/0/+64
    for pz in (-64, 0, 64):
        wp("Logi_TimberCargoPier", side * 92.5, -3.2, float(pz), 0, "logistics")
        wp("Logi_HarborJibCrane", side * 96.5, 0.0, float(pz) + 3.5, 90 if side == 1 else -90, "logistics")
        wp("Logi_OrbitalBeamPad", side * 152.0, 14.0, float(pz), 0, "logistics")

    # Pagoda Air Traffic Control Towers at North/South runway ends
    wp("Logi_PagodaControlTower", side * 134.0, 10.0, -108.0 if side == -1 else 108.0, 0, "logistics")

# Showcase Supplier Vehicles along rear lanes (for greybox reference)
sample_vehs = [
    ("Veh_01_WalkerCart", -74.0, 0.0, -82.0, 0),
    ("Veh_02_RedCargoTrike", -74.0, 0.0, -48.0, 0),
    ("Veh_03_VintageVan", -74.0, 0.0, -14.0, 0),
    ("Veh_04_SmallTruck", -74.0, 0.0, 22.0, 0),
    ("Veh_05_RefrigeratedTruck", -74.0, 0.0, 58.0, 0),
    ("Veh_06_ContainerTruck", -74.0, 0.0, 92.0, 0),
    ("Veh_07_18WheelerRig", 74.0, 0.0, -8.0, 180),
    ("Veh_04_SmallTruck", 74.0, 0.0, -64.0, 180),
    ("Veh_06_ContainerTruck", 74.0, 0.0, 58.0, 180),
    ("Veh_08_RiverSampanBoat", -104.5, -2.4, -64.0, 0),
    ("Veh_09_CargoTrawler", -104.5, -2.4, 0.0, 0),
    ("Veh_10_OceanContainerShip", -104.5, -2.4, 64.0, 0),
    ("Veh_08_RiverSampanBoat", 104.5, -2.4, -64.0, 180),
    ("Veh_09_CargoTrawler", 104.5, -2.4, 0.0, 180),
    ("Veh_10_OceanContainerShip", 104.5, -2.4, 64.0, 180),
    ("Veh_11_CargoPropPlane", -129.5, 10.0, -56.0, 0),
    ("Veh_12_HeavyAirFreighter", -129.5, 10.0, 22.0, 0),
    ("Veh_11_CargoPropPlane", 129.5, 10.0, -56.0, 180),
    ("Veh_12_HeavyAirFreighter", 129.5, 10.0, 22.0, 180),
    ("Veh_13_CosmicSpaceship", -152.0, 19.5, 0.0, 0),
    ("Veh_13_CosmicSpaceship", 152.0, 19.5, -64.0, 0),
    ("Veh_13_CosmicSpaceship", 152.0, 19.5, 0.0, 0),
    ("Veh_13_CosmicSpaceship", 152.0, 19.5, 64.0, 0),
]
for aid, vx, vy, vz, vyaw in sample_vehs:
    wp(aid, vx, vy, vz, vyaw, "vehicles")


# ==================== SINGLE PLOT 3-FLOOR PLACEMENTS (48 x 52 studs, X in [-24,24], Z in [-26,26]) ====================
# Convention: local -X faces the Night-Market Street; +X faces the rear Service Road!
# glTF forward = -Z -> yaw=+90 faces -X (street), yaw=-90 faces +X (rear), yaw=0 faces -Z (south), yaw=180 faces +Z (north)
PLOT_PLACEMENTS = []
def pp(floor, zone, aid, x, y, z, yaw=0, note=""):
    PLOT_PLACEMENTS.append({"floor": floor, "zone": zone, "asset_id": aid, "x": x, "y": y, "z": z, "yaw_deg": yaw, "note": note})

# --- FLOOR 1 (Y = 0.0 .. 13.5) ---
# Front Street Facade (-X = -23.3) facing street (yaw = +90)
pp(1, "Zone1A", "Wall_MoonGateEntry_12",      -23.3, 0.0,   0.0,  90, "Grand Moon-Gate front entrance")
pp(1, "Zone1A", "Wall_TimberLatticeWindow_12",-23.3, 0.0, -12.5,  90, "Front lattice window south")
pp(1, "Zone1A", "Wall_TimberLatticeWindow_12",-23.3, 0.0,  12.5,  90, "Front lattice window north")
pp(1, "Zone1A", "Wall_BrickTimberSolid_12",   -23.3, 0.0, -21.5,  90, "Front corner pier? Wait: trim width -> use columns")
# Replace that extra wall with clean corner columns & eaves!
PLOT_PLACEMENTS.pop()
pp(1, "Zone1A", "Sign_ImperialHorizPlaque",   -24.0, 10.6,  0.0,  90, "Outward glowing storefront plaque")
pp(1, "Zone1A", "Sign_VerticalCalligraphyBox",-24.0,  6.2, -9.0,  90, "Vertical glowing street sign")
pp(1, "Zone1A", "Decor_StoneFuLion",          -25.8,  0.0, -7.8,  90, "Guardian Fu Lion south of moon gate")
pp(1, "Zone1A", "Decor_StoneFuLion",          -25.8,  0.0,  7.8,  90, "Guardian Fu Lion north of moon gate")

# Overhanging Qingwa clay eaves along front street facade
for ez in (-18.0, -6.0, 6.0, 18.0):
    pp(1, "Zone1A", "Eave_QingwaTiledCanopy_12", -25.2, 11.4, ez, 90, "Overhanging street clay eave")
pp(1, "Zone1A", "Eave_QingwaCornerCap", -24.8, 11.4, -25.2, 90, "Front-south corner flying eave")
pp(1, "Zone1A", "Eave_QingwaCornerCap", -24.8, 11.4,  25.2, 180, "Front-north corner flying eave")

# South & North Perimeter Walls
for wx in (-18.0, -6.0, 6.0, 18.0):
    pp(1, "Zone1B", "Wall_TimberLatticeWindow_12", wx, 0.0, -25.2, 0, "South lattice exterior wall")
for wx, waid in ((-18.0, "Wall_BrickTimberSolid_12"), (-6.0, "Wall_WuxiaMuralPanel_12"), (6.0, "Wall_WuxiaMuralPanel_12"), (18.0, "Wall_BrickTimberSolid_12")):
    pp(1, "Zone1A", waid, wx, 0.0, 25.2, 180, "North wall w/ wuxia ink-wash accent mural")

# Rear Wall & Supply Dock Gate Arch (+X = +23.3)
pp(1, "Zone1B", "Wall_BrickTimberSolid_12",  23.3, 0.0, -18.0, -90, "Rear solid south")
pp(1, "Zone1A", "Wall_BrickTimberSolid_12",  23.3, 0.0,  18.0, -90, "Rear solid north")
pp(1, "Zone1B", "Logi_RearDockGateArch",     23.3, 0.0,   0.0,   0, "Rear intake delivery portal")

# Corner & Load-Bearing Timber Lotus Columns
for cx, cz in ((-22.5, -24.0), (-22.5, 24.0), (22.5, -24.0), (22.5, 24.0), (-22.5, -6.5), (-22.5, 6.5)):
    pp(1, "Zone1A", "Struct_TimberColumnLotus", cx, 0.0, cz, 0, "Ground load-bearing timber lotus column")

# Coffered Ceiling Bays & Lighting on Floor 1
for bx in (-12.0, 0.0, 12.0):
    for bz in (-12.0, 0.0, 12.0):
        pp(1, "Zone1A", "Struct_CofferedCeilingBay_12", bx, 14.0, bz, 0, "Floor 1 coffered timber ceiling")
pp(1, "Zone1A", "Light_PalaceHexChandelier", -3.0, 11.8,  4.0, 0, "Hero hexagonal palace chandelier")
pp(1, "Zone1B", "Light_PalaceHexChandelier",  8.0, 11.8, -16.0, 0, "Booth wing chandelier")
pp(1, "Zone1A", "Light_WovenCalligraphyLamp", -9.0, 11.8, -1.0, 0, "Table 1 pendant lamp")
pp(1, "Zone1A", "Light_WovenCalligraphyLamp", -9.0, 11.8,  9.5, 0, "Table 2 pendant lamp")
pp(1, "Zone1A", "Light_WovenCalligraphyLamp",  2.5, 11.8, -1.0, 0, "Table 3 pendant lamp")
pp(1, "Zone1A", "Light_WovenCalligraphyLamp",  2.5, 11.8,  9.5, 0, "Table 4 pendant lamp")

# Entry Carpet, Paper-Cut Valance & Unified Level 1 Cashier Desk
pp(1, "Zone1A", "Carpet_HallRunner",        -14.5, 0.0,  0.0, 90, "Entry crimson runner")
pp(1, "Zone1A", "Decor_PaperCutValance",    -22.2, 10.6, 0.0, 90, "Festive paper-cut entrance valance")
pp(1, "Zone1A", "Station_TimberCashierDesk",-15.8, 0.0, -9.2, 90, "Unified Level 1 Cashier Desk")
pp(1, "Zone1A", "Prop_CashStackBundle",     -15.8, 3.6, -7.8,  0, "Cash payout stack prop")
pp(1, "Zone1A", "Pad_GreenTycoonBase",       -15.8, 0.0,  6.2,  0, "Example starter hire pad")

# Waiting Lounge, Nail Salon & Snack Cart (Zone 1B, Front-South corner)
pp(1, "Zone1B", "Station_WaitingLoungeBench", -19.5, 0.0, -18.5, -90, "Waiting queue bench")
pp(1, "Zone1B", "Station_NailSalonAlcove",    -11.2, 0.0, -20.8, 180, "Complimentary nail salon")
pp(1, "Zone1B", "Station_WaitingSnackCart",    -4.5, 0.0, -20.5, 180, "Complimentary snack cart")

# Plush Red Velvet Booths + Privacy Screen (Zone 1B, Rear-South wing)
pp(1, "Zone1B", "Table_BoothTimberRect",       4.0, 0.0, -18.5,   0, "Booth Bay #1 Table")
pp(1, "Zone1B", "Seat_VelvetBoothBench",       4.0, 0.0, -23.1, 180, "Booth #1 South bench")
pp(1, "Zone1B", "Seat_VelvetBoothBench",       4.0, 0.0, -13.9,   0, "Booth #1 North bench")
pp(1, "Zone1B", "Pot_02_YinYang",              4.0, 3.0, -18.5,   0, "Booth #1 Yin-Yang Pot")
pp(1, "Zone1B", "Prop_CondimentSet",           4.0, 3.0, -16.4,   0, "Booth #1 Condiments")

pp(1, "Zone1B", "Screen_CarvedPrivacyFold",    9.2, 0.0, -18.5,  90, "Booth privacy divider")

pp(1, "Zone1B", "Table_BoothTimberRect",      14.4, 0.0, -18.5,   0, "Booth Bay #2 Table")
pp(1, "Zone1B", "Seat_VelvetBoothBench",      14.4, 0.0, -23.1, 180, "Booth #2 South bench")
pp(1, "Zone1B", "Seat_VelvetBoothBench",      14.4, 0.0, -13.9,   0, "Booth #2 North bench")
pp(1, "Zone1B", "Pot_03_QuadGrid",            14.4, 3.0, -18.5,   0, "Booth #2 Quad-Grid Pot")
pp(1, "Zone1B", "Prop_CondimentSet",          14.4, 3.0, -20.6, 180, "Booth #2 Condiments")

# 4 Starter Dining Tables in clean 2x2 Hall Grid w/ Wooden Benches/Chairs + Side Caddy Carts!
starter_tables = [
    ("Table1", -9.0, -1.2, "Seat_CarvedWoodBench",   3.9, "Pot_01_Single", (-9.0 + 4.2, -1.2)),
    ("Table2", -9.0, 10.2, "Seat_CarvedWoodBench",   3.9, "Pot_01_Single", (-9.0 + 4.2, 10.2)),
    ("Table3",  2.5, -1.2, "Seat_SichuanTimberChair",4.1, "Pot_02_YinYang",( 2.5 + 4.2, -1.2)),
    ("Table4",  2.5, 10.2, "Seat_SichuanTimberChair",4.1, "Pot_02_YinYang",( 2.5 + 4.2, 10.2)),
]
for tname, tx, tz, seat_id, sr, pot_id, (cx, cz) in starter_tables:
    pp(1, "Zone1A", "Table_CarvedTimber4Seat", tx, 0.0, tz, 0, tname)
    pp(1, "Zone1A", pot_id, tx, 3.0, tz, 0, tname + " pot")
    pp(1, "Zone1A", "Prop_CondimentSet", tx + 1.5, 3.0, tz + 1.5, 0, tname + " condiments")
    pp(1, "Zone1A", "Prop_SideCaddyCart", cx, 0.0, cz, 90, tname + " Shu Daxia side caddy")
    pp(1, "Zone1A", seat_id, tx, 0.0, tz - sr, 180, tname + " south seat")
    pp(1, "Zone1A", seat_id, tx, 0.0, tz + sr,   0, tname + " north seat")

# DIY Sauce Pavilion, Kitchen Pass, AFK Conveyor, Robot Dock & Opera Stage
pp(1, "Zone1B", "Station_DIYSaucePavilion",   -3.0, 0.0,  -9.8, 180, "Central DIY Sauce Pavilion")
pp(1, "Zone1B", "Station_IntakeConveyor",     16.8, 0.0,   0.0,   0, "AFK Intake Conveyor Belt")
pp(1, "Zone1B", "Prop_SupplyCrate_Std",       19.0, 2.8,   0.0,   0, "Standard crate on belt")
pp(1, "Zone1B", "Prop_SupplyCrate_Gold2x",    14.5, 2.8,   0.0,  12, "Rare 2x Golden Parcel")
pp(1, "Zone1B", "Station_RobotChargingDock",  19.2, 0.0,  -8.2,  90, "Robot charging dock")
pp(1, "Zone1B", "Prop_DeliveryRobot",         15.2, 0.0,  -8.2,  90, "Delivery robot ready")
pp(1, "Zone1B", "Station_OpenKitchenPass",    10.4, 0.0,   7.5,  90, "Open theatrical kitchen pass")
pp(1, "Zone1B", "Station_BianLianOperaStage", -1.5, 0.0,  19.8,   0, "Sichuan Bian Lian Opera Stage")

# Gold Lantern Express Elevator + Monumental Dragon Grand Staircase!
pp(1, "Zone2", "Elev_TimberGoldShaft",      -17.8, 0.0, 19.8, 0, "Express Elevator Shaft F1->F3")
pp(1, "Zone2", "Elev_GoldLanternCab",       -17.8, 0.3, 19.8, 0, "Express Elevator Cab")
pp(1, "Zone2", "Elev_CarvedSlidingDoors",   -17.8, 0.0, 15.6, 0, "Elevator Doors F1")
pp(1, "Zone2", "Stair_DragonGrandStaircase", 16.5, 0.0, 14.2, 0, "Monumental Dragon Staircase F1->F2")

# --- FLOOR 2: OPEN-ATRIUM MEZZANINE (Y = 14.5 .. 28.0) ---
pp(2, "Zone2", "Elev_CarvedSlidingDoors", -17.8, 14.5, 15.6, 0, "Elevator Doors F2")

# Corner & Gallery Columns on Mezzanine (Elevator shaft serves as Front-North structural tower!)
for cx, cz in ((-21.8, -22.2), (21.8, -22.2), (21.8, 22.2)):
    pp(2, "Zone2", "Struct_TimberColumnLotus", cx, 14.5, cz, 0, "Mezzanine corner lotus column")

# Courtyard Spindle Balustrades overlooking Street & Atrium edge (ref_04!)
for rz in (-12.0, -1.0, 9.5):
    pp(2, "Zone2", "Struct_AtriumBalustrade_10", -21.8, 14.5, rz, 90, "West balcony rail")
    pp(2, "Zone2", "Light_LanternKnotPair",      -21.0, 14.2, rz, 90, "Balcony lantern & knot")
for rx in (-10.0, 2.0, 14.0):
    pp(2, "Zone2", "Struct_AtriumBalustrade_10", rx, 14.5, -22.4, 0, "South balcony rail")
    pp(2, "Zone2", "Light_LanternKnotPair",      rx, 14.2, -21.6, 0, "Balcony lantern & knot")

# Mezzanine Tea Lounge + Carved Sliding Lattice Screens
pp(2, "Zone2", "Station_CourtyardTeaSet",   -14.2, 14.5,  5.5, 90, "Gongfu Tea Lounge")
pp(2, "Zone2", "Screen_LatticeSlidingDoor",  -9.0, 14.5,  5.5, 90, "Carved hollow lattice divider")

# Private VIP Round Suite (4x) — South-West Mezzanine
pp(2, "Zone2", "Carpet_VIPRoundRug",        -11.0, 14.5, -12.5, 0, "VIP circular woven rug")
pp(2, "Zone2", "Table_VIPRoundLacquer",     -11.0, 14.5, -12.5, 0, "VIP round crimson table")
pp(2, "Zone2", "Pot_03_QuadGrid",           -11.0, 17.6, -12.5, 0, "VIP Quad-Grid Pot")
pp(2, "Zone2", "Dish_WagyuBeefRose",         -8.8, 17.6, -11.2, 0, "VIP Wagyu Beef Rose")
pp(2, "Zone2", "Prop_CompanionBearPlushie", -13.1, 17.6, -13.8, 45, "Optional Companion Bear perk")
pp(2, "Zone2", "Screen_CarvedPrivacyFold",   -3.4, 14.5, -12.5, 90, "VIP East privacy screen")
for i in range(6):
    ang = (i / 6.0) * math.pi * 2.0
    sx = round(-11.0 + math.cos(ang) * 5.2, 2)
    sz = round(-12.5 + math.sin(ang) * 5.2, 2)
    # Face inward toward table center (-11.0, -12.5): glTF -Z points inward
    syaw = round(math.degrees(math.atan2(-( -11.0 - sx), -(-12.5 - sz))), 1)
    pp(2, "Zone2", "Seat_VIPVelvetArmchair", sx, 14.5, sz, syaw, f"VIP chair #{i+1}")

# Lazy Susan Family Banquet (12x) — East Mezzanine
pp(2, "Zone2", "Carpet_BanquetDragonRug",    8.5, 14.5, -6.5, 0, "Dragon banquet rug")
pp(2, "Zone2", "Table_LazySusanBanquet",     8.5, 14.5, -6.5, 0, "Lazy Susan Banquet table")
pp(2, "Zone2", "Pot_04_NineGridButterBear",  8.5, 18.05, -6.5, 0, "9-Grid Butter Bear Pot")
pp(2, "Zone2", "Dish_KingCrabPlatter",      11.8, 17.9, -6.5, 0, "King Crab Platter")
pp(2, "Zone2", "Prop_BirthdayCake",          5.2, 17.9, -6.5, 0, "Optional Birthday Swarm cake")
for i in range(8):
    ang = (i / 8.0) * math.pi * 2.0
    sx = round(8.5 + math.cos(ang) * 7.5, 2)
    sz = round(-6.5 + math.sin(ang) * 7.5, 2)
    syaw = round(math.degrees(math.atan2(-(8.5 - sx), -(-6.5 - sz))), 1)
    pp(2, "Zone2", "Seat_BanquetDragonChair", sx, 14.5, sz, syaw, f"Banquet dragon chair #{i+1}")

pp(2, "Zone2", "Light_PalaceHexChandelier", -11.0, 26.8, -12.5, 0, "VIP Suite chandelier")
pp(2, "Zone2", "Light_PalaceHexChandelier",   8.5, 26.8,  -6.5, 0, "Banquet Suite chandelier")

# --- FLOOR 3: ROOFTOP KOI COURTYARD & IMPERIAL PAGODA (Y = 28.5 .. 42.5) ---
pp(3, "Zone3", "Elev_CarvedSlidingDoors", -17.8, 28.5, 15.6, 0, "Elevator Doors F3")

# Perimeter Balustrades around Rooftop Courtyard
for rz in (-12.0, -1.0, 9.5):
    pp(3, "Zone3", "Struct_AtriumBalustrade_10", -21.8, 28.5, rz, 90, "West rooftop rail")
for rx in (-10.0, 2.0, 14.0):
    pp(3, "Zone3", "Struct_AtriumBalustrade_10", rx, 28.5, -22.4, 0, "South rooftop rail")
for rx in (-6.0, 5.5, 16.5):
    pp(3, "Zone3", "Struct_AtriumBalustrade_10", rx, 28.5, 22.4, 180, "North rooftop rail")

# Natural Courtyard Koi Pond + Arched Bridge + Tropical Tree Cluster + Giant Illuminated Roof Koi Sculpture!
pp(3, "Zone3", "Roof_NaturalKoiPond",        -9.5, 28.5, -12.0, 0, "Natural rock-rimmed Koi pond")
pp(3, "Zone3", "Roof_ArchedKoiBridge",       -9.5, 28.7, -12.0, 0, "Arched lacquer bridge over pond")
pp(3, "Zone3", "Roof_CourtyardTreeCluster",  16.5, 28.5, -16.8, 0, "Banana/maple courtyard tree cluster")
pp(3, "Zone3", "Decor_GiantRoofKoiSculpture",-11.5, 32.3, -21.8, 0, "Iconic glowing roof Koi sculpture (ref_09!)")
pp(3, "Zone3", "Decor_StoneFuLion",         -16.8, 28.5,  -4.2, 180, "Rooftop guardian Fu Lion west")
pp(3, "Zone3", "Decor_StoneFuLion",          -2.2, 28.5,  -4.2, 180, "Rooftop guardian Fu Lion east")

# Koi Pond Sky Terrace Stone Tables (25x)
terrace_tables = [
    ("Terrace1", -13.5, 3.8, "Dish_KingCrabPlatter"),
    ("Terrace2",  -3.2, 6.2, "Dish_WagyuBeefRose"),
]
for tname, tx, tz, hdish in terrace_tables:
    pp(3, "Zone3", "Table_VerandaGardenStone", tx, 28.5, tz, 0, tname + " stone table")
    pp(3, "Zone3", "Pot_04_NineGridButterBear", tx, 31.5, tz, 0, tname + " 9-grid pot")
    pp(3, "Zone3", hdish, tx + 2.0, 31.5, tz + 1.2, 0, tname + " hero dish")
    for ox, oz, cyaw in ((-4.8, 0, -90), (4.8, 0, 90), (0, -4.8, 180), (0, 4.8, 0)):
        pp(3, "Zone3", "Seat_SichuanTimberChair", tx + ox, 28.5, tz + oz, cyaw, tname + " chair")

# Imperial Dragon Presidential Suite (60x) inside Double-Eave Pagoda Pavilion!
pp(3, "Zone3", "Roof_DoubleEavePagoda",      11.5, 28.5,  4.0, 0, "Grand Double-Eave Pagoda Pavilion")
pp(3, "Zone3", "Carpet_BanquetDragonRug",    11.5, 28.5,  4.0, 0, "Presidential dragon rug")
pp(3, "Zone3", "Table_LazySusanBanquet",     11.5, 28.5,  4.0, 0, "Presidential banquet table")
pp(3, "Zone3", "Pot_05_RoyalDragonBanquet",  11.5, 32.05, 4.0, 0, "Royal Dragon Banquet vessel")
pp(3, "Zone3", "Dish_ImperialDragonTower",   14.9, 31.9,  4.0, 0, "Imperial Tiered Dragon Tower")
pp(3, "Zone3", "Light_PalaceHexChandelier",  11.5, 36.8,  4.0, 0, "Pagoda interior chandelier")
for i in range(8):
    ang = (i / 8.0) * math.pi * 2.0
    sx = round(11.5 + math.cos(ang) * 7.5, 2)
    sz = round(4.0 + math.sin(ang) * 7.5, 2)
    syaw = round(math.degrees(math.atan2(-(11.5 - sx), -(4.0 - sz))), 1)
    pp(3, "Zone3", "Seat_BanquetDragonChair", sx, 28.5, sz, syaw, f"Presidential dragon chair #{i+1}")

# Count asset instances
for w in WORLD_PLACEMENTS:
    ASSET_BY_ID[w["asset_id"]]["instance_count_world"] += 1
for p in PLOT_PLACEMENTS:
    ASSET_BY_ID[p["asset_id"]]["instance_count_per_maxed_plot"] += 1

# ==================== AUTOMATED OBB / CIRCLE OVERLAP AUDIT ====================
def check_overlaps(items):
    ignore_cats = {"Carpet", "Lighting", "Pot", "Dish", "Prop", "RoofTrim", "Signage", "OverheadDecor"}
    nested_ok = {
        ("Roof_NaturalKoiPond", "Roof_ArchedKoiBridge"),
        ("Elev_TimberGoldShaft", "Elev_GoldLanternCab"),
        ("Elev_TimberGoldShaft", "Elev_CarvedSlidingDoors"),
        ("Elev_TimberGoldShaft", "Struct_AtriumBalustrade_10"),
        ("Roof_DoubleEavePagoda", "Table_LazySusanBanquet"),
        ("Roof_DoubleEavePagoda", "Seat_BanquetDragonChair"),
        ("Roof_DoubleEavePagoda", "Struct_AtriumBalustrade_10"),
        ("Decor_GiantRoofKoiSculpture", "Struct_AtriumBalustrade_10"),
        ("Wall_MoonGateEntry_12", "Struct_TimberColumnLotus"),
        ("Wall_TimberLatticeWindow_12", "Struct_TimberColumnLotus"),
        ("Wall_BrickTimberSolid_12", "Struct_TimberColumnLotus"),
        ("Wall_WuxiaMuralPanel_12", "Struct_TimberColumnLotus"),
        ("Logi_RearDockGateArch", "Station_IntakeConveyor"),
        ("Logi_RearDockGateArch", "Wall_BrickTimberSolid_12"),
        ("Struct_CofferedCeilingBay_12", "Struct_TimberColumnLotus"),
        ("Struct_CofferedCeilingBay_12", "Elev_TimberGoldShaft"),
        ("Struct_CofferedCeilingBay_12", "Stair_DragonGrandStaircase"),
        ("Struct_CofferedCeilingBay_12", "Wall_MoonGateEntry_12"),
        ("Struct_CofferedCeilingBay_12", "Wall_TimberLatticeWindow_12"),
        ("Struct_CofferedCeilingBay_12", "Wall_BrickTimberSolid_12"),
        ("Struct_CofferedCeilingBay_12", "Wall_WuxiaMuralPanel_12"),
        ("Struct_CofferedCeilingBay_12", "Station_BianLianOperaStage"),
    }
    def is_nested_ok(a, b):
        return (a, b) in nested_ok or (b, a) in nested_ok

    def get_y_range(it, a):
        pv = a["pivot"]
        h = a["size_studs"]["H"]
        if pv in ("ceiling_top_center",):
            return it["y"] - h, it["y"]
        return it["y"], it["y"] + h

    issues = []
    for i in range(len(items)):
        ia = items[i]
        aa = ASSET_BY_ID[ia["asset_id"]]
        if aa["category"] in ignore_cats or aa["category"] == "TerrainTile":
            continue
        if ia["asset_id"] == "Struct_CofferedCeilingBay_12":
            continue
        ya0, ya1 = get_y_range(ia, aa)
        wax, _, waz = check_rot_size(aa["size_studs"], ia["yaw_deg"])
        for j in range(i + 1, len(items)):
            ib = items[j]
            ab = ASSET_BY_ID[ib["asset_id"]]
            if ab["category"] in ignore_cats or ab["category"] == "TerrainTile":
                continue
            if ib["asset_id"] == "Struct_CofferedCeilingBay_12":
                continue
            if is_nested_ok(ia["asset_id"], ib["asset_id"]):
                continue
            yb0, yb1 = get_y_range(ib, ab)
            oy = min(ya1, yb1) - max(ya0, yb0)
            if oy <= 0.4:
                continue
            # Circular check vs OBB
            if aa["is_circular"] or ab["is_circular"]:
                if aa["is_circular"] and ab["is_circular"]:
                    dist = math.hypot(ia["x"] - ib["x"], ia["z"] - ib["z"])
                    pen = (aa["size_studs"]["W"]/2 + ab["size_studs"]["W"]/2) - dist
                    if pen > 0.4:
                        issues.append((pen, ia, ib))
                    continue
                circ, ca = (ia, aa) if aa["is_circular"] else (ib, ab)
                rect, ra = (ib, ab) if aa["is_circular"] else (ia, aa)
                tx, tz = circ["x"] - rect["x"], circ["z"] - rect["z"]
                rad = math.radians(-rect["yaw_deg"])
                lx = tx * math.cos(rad) + tz * math.sin(rad)
                lz = -tx * math.sin(rad) + tz * math.cos(rad)
                cx = max(-ra["size_studs"]["W"]/2, min(ra["size_studs"]["W"]/2, lx))
                cz = max(-ra["size_studs"]["D"]/2, min(ra["size_studs"]["D"]/2, lz))
                pen = ca["size_studs"]["W"]/2 - math.hypot(lx - cx, lz - cz)
                if pen > 0.4:
                    issues.append((pen, ia, ib))
            else:
                wbx, _, wbz = check_rot_size(ab["size_studs"], ib["yaw_deg"])
                ox = min(ia["x"]+wax/2, ib["x"]+wbx/2) - max(ia["x"]-wax/2, ib["x"]-wbx/2)
                oz = min(ia["z"]+waz/2, ib["z"]+wbz/2) - max(ia["z"]-waz/2, ib["z"]-wbz/2)
                if ox > 0.4 and oz > 0.4:
                    issues.append((min(ox, oz), ia, ib))
    return issues

overlaps = check_overlaps(PLOT_PLACEMENTS)
print(f"Total assets registered: {len(ASSETS)} across {len(BATCH_META)} batches")
for b in BATCH_META:
    cnt = sum(1 for a in ASSETS if a["batch_id"] == b["batch_id"])
    print(f"  {b['batch_id']}: {cnt} models — {b['title']}")
print(f"World placements: {len(WORLD_PLACEMENTS)} | Plot placements (maxed 3-floor): {len(PLOT_PLACEMENTS)}")
print(f"Unintended plot overlaps (>0.4 studs): {len(overlaps)}")
for pen, ia, ib in overlaps:
    print(f"  [OVERLAP {pen:.2f}] F{ia['floor']} {ia['asset_id']} ({ia['x']},{ia['y']},{ia['z']}) <-> F{ib['floor']} {ib['asset_id']} ({ib['x']},{ib['y']},{ib['z']})")

# Write master placement manifest
master = {
    "project": "Imperial Hot Pot Tycoon v2 — Cinematic Sichuan/Xiangxi Greybox Masterplan",
    "version": "2.0.0",
    "units": {"stud_meters": STUD_M, "glb_units": "meters", "tolerance_studs": 0.02},
    "axes": {
        "gltf": "+Y up, -Z forward/front, +X right",
        "blender": "+Z up, +Y forward/front, +X right",
        "roblox_to_blender": "bx = rx*0.28, by = -rz*0.28, bz = ry*0.28, rot_z = +yaw_deg",
        "plot_front_rule": "Inside plot local space, -X faces the street (so front-facing asset has yaw=+90 deg); +X faces rear lanes (yaw=-90 deg).",
    },
    "world_bounds_studs": {"x": [-170, 170], "z": [-130, 130], "width": 340, "depth": 260},
    "spawn_position_studs": [0, 0, -24],
    "plots": [
        {"index": 1, "center_studs": [-41, 0, -64], "size_studs": [48, 52], "yaw_deg": 180},
        {"index": 2, "center_studs": [-41, 0,   0], "size_studs": [48, 52], "yaw_deg": 180},
        {"index": 3, "center_studs": [-41, 0,  64], "size_studs": [48, 52], "yaw_deg": 180},
        {"index": 4, "center_studs": [ 41, 0, -64], "size_studs": [48, 52], "yaw_deg":   0},
        {"index": 5, "center_studs": [ 41, 0,   0], "size_studs": [48, 52], "yaw_deg":   0},
        {"index": 6, "center_studs": [ 41, 0,  64], "size_studs": [48, 52], "yaw_deg":   0},
    ],
    "floor_elevations_studs": {"F1": 0.0, "F2_slab_bottom": 14.0, "F2_floor_top": 14.5, "F3_slab_bottom": 28.0, "F3_floor_top": 28.5},
    "lod_policy": LOD_TIERS_DEF,
    "palette": {
        "AgedDarkTimber": "#3B2418",
        "RosewoodLacquer": "#6B1C14",
        "ImperialCrimson": "#8B1E14",
        "QingwaClayTile": "#2F353B",
        "LimePlaster": "#EAE0CE",
        "ChiseledGranite": "#74787B",
        "AntiqueBrassGold": "#D4A036",
        "WarmLanternGlow": "#FFB84D",
        "VibrantGreenPad": "#4EE44E",
        "CustomerCyan": "#3FD8F5",
        "OrbitalViolet": "#7E3AF2",
        "OutlineCharcoal": "#1E1514",
    },
    "batches": BATCH_META,
    "assets": ASSETS,
    "world_placements": WORLD_PLACEMENTS,
    "plot_placements": PLOT_PLACEMENTS,
}

with open(os.path.join(OUT_DIR, "master_placement_manifest.json"), "w") as f:
    json.dump(master, f, indent=2)

# Write 8 individual compact batch spec JSONs for the 8 Batch AIs
for b in BATCH_META:
    b_assets = [a for a in ASSETS if a["batch_id"] == b["batch_id"]]
    spec = {
        "project": master["project"],
        "batch": b,
        "global_units_and_axes": {"units": master["units"], "axes": master["axes"]},
        "lod_policy": LOD_TIERS_DEF,
        "palette": master["palette"],
        "no_render_rule": "DO NOT render preview PNGs. Output PURE 4-LOD .glb files (<AssetId>_VL.glb, _L.glb, _M.glb, _H.glb) + batch_XX_manifest.json ONLY.",
        "model_count": len(b_assets),
        "assets": b_assets,
    }
    out_p = os.path.join(BATCH_OUT_DIR, f"{b['batch_id']}_spec.json")
    with open(out_p, "w") as f:
        json.dump(spec, f, indent=2)

print(f"Wrote master_placement_manifest.json + 8 batch spec JSONs -> {OUT_DIR}")
