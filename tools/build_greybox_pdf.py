#!/usr/bin/env python3
"""Compile Imperial Hot Pot Tycoon v2 Architectural Greybox Masterplan PDF via headless Chrome.

Produces:
  - greybox_v2/greybox_masterplan.html (source binder HTML w/ embedded dimensioned SVGs)
  - greybox_v2/IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf (A4 Landscape architectural PDF)
"""
import html
import json
import os
import subprocess
import shutil

REPO_ROOT = "/home/antigravity/yuletan/Hot-Pot"
GB_DIR = os.path.join(REPO_ROOT, "greybox_v2")
MANIFEST_PATH = os.path.join(GB_DIR, "master_placement_manifest.json")
HTML_OUT = os.path.join(GB_DIR, "greybox_masterplan.html")
PDF_OUT = os.path.join(GB_DIR, "IMPERIAL_HOT_POT_V2_GREYBOX_MASTERPLAN.pdf")
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/bad7b367-69ef-496c-9a03-8908bc48f197"


def esc(s):
    return html.escape(str(s))


def svg_world_plan(manifest):
    """Dimensioned 2D SVG World Site Plan (340 x 260 studs)."""
    W, H = 980, 440
    # Map world X in [-172, 172] -> [60, 920], Z in [-132, 132] -> [40, 400]
    def mx(x): return 60 + (x + 172) / 344.0 * 860
    def mz(z): return 40 + (132 - z) / 264.0 * 360  # North (+Z) at top

    parts = [f'<svg viewBox="0 0 {W} {H}" class="blueprint-svg">']
    parts.append('<rect x="0" y="0" width="980" height="440" fill="#101827" rx="8"/>')
    # Grid stripes
    for gx in range(-160, 161, 40):
        px = mx(gx)
        parts.append(f'<line x1="{px:.1f}" y1="36" x2="{px:.1f}" y2="404" stroke="#1E293B" stroke-width="1"/>')
        parts.append(f'<text x="{px:.1f}" y="422" fill="#94A3B8" font-size="9" text-anchor="middle">X={gx}</text>')
    for gz in (-120, -64, 0, 64, 120):
        py = mz(gz)
        parts.append(f'<line x1="56" y1="{py:.1f}" x2="924" y2="{py:.1f}" stroke="#1E293B" stroke-width="1"/>')
        parts.append(f'<text x="50" y="{py+3:.1f}" fill="#94A3B8" font-size="9" text-anchor="end">Z={gz}</text>')

    # Zones on both sides
    def rect_band(x0, x1, z0, z1, fill, stroke="none", label=None, ty=22):
        rx = mx(min(x0, x1)); rw = abs(mx(x1) - mx(x0))
        ry = mz(max(z0, z1)); rh = abs(mz(z1) - mz(z0))
        parts.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
        if label:
            parts.append(f'<text x="{rx+rw/2:.1f}" y="{ry+ty:.1f}" fill="#F8FAFC" font-size="8.5" font-weight="700" text-anchor="middle">{esc(label)}</text>')

    rect_band(-11, 11, -130, 130, "#475569", "#64748B", "AVENUE 22w")
    for s in (-1, 1):
        rect_band(s*11, s*17, -130, 130, "#64748B")
        rect_band(s*65, s*83, -130, 130, "#334155", "#475569", "ROAD", 22)
        rect_band(s*85.5, s*111.5, -130, 130, "#0C4A6E", "#0284C7", "CANAL", 22)
        rect_band(s*119.5, s*139.5, -130, 130, "#1E293B", "#4ADE80", "AIR", 22)
        rect_band(s*142, s*162, -130, 130, "#312E81", "#A855F7", "ORB", 22)

    # 6 Player Plots (48 x 52 studs)
    for pl in manifest["plots"]:
        px, _, pz = pl["center_studs"]
        rx = mx(px - 24); rw = mx(px + 24) - rx
        ry = mz(pz + 26); rh = mz(pz - 26) - ry
        parts.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="#7C2D12" fill-opacity="0.72" stroke="#F5B841" stroke-width="2"/>')
        parts.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2-4:.1f}" fill="#FFF8EE" font-size="11" font-weight="800" text-anchor="middle">PLOT {pl["index"]}</text>')
        parts.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2+10:.1f}" fill="#FDE68A" font-size="8.5" text-anchor="middle">48×52 • Y=0</text>')

    # Landmarks
    rect_band(-26, 26, 105, 123, "#9A3412", "#F59E0B", "DIAOJIAOLOU SKY-BRIDGE (52×72×18)", 16)
    rect_band(-19, 19, -118, -110, "#991B1B", "#F59E0B", "PAIFANG GATE (38×26×8)", 10)
    # Spawn plaza
    sx, sy = mx(0), mz(-24)
    parts.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="9" fill="#4EE44E" stroke="#1E1514" stroke-width="2"/>')
    parts.append(f'<text x="{sx:.1f}" y="{sy+3:.1f}" fill="#0F172A" font-size="7" font-weight="900" text-anchor="middle">SPN</text>')
    parts.append('<text x="490" y="24" fill="#FDE68A" font-size="12" font-weight="800" text-anchor="middle">WORLD SITE PLAN — 340 × 260 STUDS (1 stud = 0.28 m) — NORTH (+Z) UP</text>')
    parts.append('</svg>')
    return "\n".join(parts)


def svg_elevation_section():
    """East-West Cross-Section showing Avenue, 3-Floor Restaurant, Road, Canal, Cliff Runway & Orbital Deck."""
    W, H = 980, 250
    def mx(x): return 48 + (x + 170) / 340.0 * 892
    def my(y): return 208 - (y + 8) / 56.0 * 170

    parts = [f'<svg viewBox="0 0 {W} {H}" class="blueprint-svg">']
    parts.append('<rect x="0" y="0" width="980" height="250" fill="#0F172A" rx="8"/>')
    # Y datum lines
    for yv, col, lbl in [(0, "#64748B", "Y=0"), (14.5, "#94A3B8", "F2=14.5"), (28.5, "#94A3B8", "F3=28.5"), (42.5, "#FDE68A", "Y=42.5")]:
        py = my(yv)
        parts.append(f'<line x1="46" y1="{py:.1f}" x2="945" y2="{py:.1f}" stroke="{col}" stroke-dasharray="4 4" stroke-width="0.8"/>')
        parts.append(f'<text x="44" y="{py+3:.1f}" fill="{col}" font-size="8" text-anchor="end">{lbl}</text>')

    # Terrain profile polyline
    pts = [
        (-168, 14), (-142, 14), (-140, 10), (-119, 10), (-112, -2.5), (-111, -5.5),
        (-86, -5.5), (-85, 0), (-17, 0), (-17, 0.5), (-11, 0.5), (-11, 0),
        (11, 0), (11, 0.5), (17, 0.5), (17, 0), (85, 0), (86, -5.5), (111, -5.5),
        (112, -2.5), (119, 10), (140, 10), (142, 14), (168, 14)
    ]
    poly = " ".join(f"{mx(x):.1f},{my(y):.1f}" for x, y in pts) + f" {mx(168):.1f},{my(-8):.1f} {mx(-168):.1f},{my(-8):.1f}"
    parts.append(f'<polygon points="{poly}" fill="#334155" stroke="#94A3B8" stroke-width="1.5"/>')

    # Canal water
    for s in (-1, 1):
        rx = mx(min(s*86, s*111)); rw = abs(mx(s*111) - mx(s*86))
        parts.append(f'<rect x="{rx:.1f}" y="{my(-2.4):.1f}" width="{rw:.1f}" height="{my(-5.5)-my(-2.4):.1f}" fill="#0284C7" fill-opacity="0.7"/>')
        # Restaurant 3-floor blocks
        bx = mx(min(s*17, s*65)); bw = abs(mx(s*65) - mx(s*17))
        parts.append(f'<rect x="{bx:.1f}" y="{my(14):.1f}" width="{bw:.1f}" height="{my(0)-my(14):.1f}" fill="#8B1E14" fill-opacity="0.85" stroke="#F5B841" stroke-width="1.2"/>')
        parts.append(f'<rect x="{bx+bw*0.04:.1f}" y="{my(28):.1f}" width="{bw*0.92:.1f}" height="{my(14.5)-my(28):.1f}" fill="#991B1B" fill-opacity="0.68" stroke="#F5B841" stroke-width="1.1"/>')
        parts.append(f'<rect x="{bx+bw*0.18:.1f}" y="{my(41.5):.1f}" width="{bw*0.36:.1f}" height="{my(28.5)-my(41.5):.1f}" fill="#15803D" fill-opacity="0.82" stroke="#FDE68A" stroke-width="1"/>')
        parts.append(f'<text x="{bx+bw/2:.1f}" y="{my(6.5):.1f}" fill="#FFF8EE" font-size="8.5" font-weight="700" text-anchor="middle">3-FLOOR PLOT</text>')

    # Labels
    for x, lbl in [(0, "AVENUE Y=0"), (-74, "ROAD"), (74, "ROAD"), (-98.5, "CANAL -2.4"), (98.5, "CANAL -2.4"), (-129.5, "AIR +10"), (129.5, "AIR +10"), (-152, "ORB +14"), (152, "ORB +14")]:
        parts.append(f'<text x="{mx(x):.1f}" y="232" fill="#E2E8F0" font-size="8.2" font-weight="700" text-anchor="middle">{lbl}</text>')
    parts.append('<text x="490" y="20" fill="#FDE68A" font-size="11.5" font-weight="800" text-anchor="middle">EAST–WEST ELEVATION CROSS-SECTION (STUDS) — ZERO OVERLAP BETWEEN PLOTS &amp; RECESSED CANALS</text>')
    parts.append('</svg>')
    return "\n".join(parts)


def svg_floorplan(manifest, floor_num, title, subtitle):
    """Dimensioned 2D SVG floorplan for Floor 1, 2, or 3 inside 48x52 plot pad."""
    asset_map = {a["asset_id"]: a for a in manifest["assets"]}
    batch_col = {b["batch_id"]: b["color_hex"] for b in manifest["batches"]}
    W, H = 560, 420
    def mx(x): return 55 + (x + 28) / 56.0 * 465
    def mz(z): return 48 + (29 - z) / 58.0 * 332  # North (+Z) at top

    parts = [f'<svg viewBox="0 0 {W} {H}" class="floor-svg">']
    parts.append(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#0F172A" rx="8"/>')
    parts.append(f'<text x="{W/2}" y="22" fill="#FDE68A" font-size="11.5" font-weight="800" text-anchor="middle">{esc(title)}</text>')
    parts.append(f'<text x="{W/2}" y="35" fill="#94A3B8" font-size="8.5" text-anchor="middle">{esc(subtitle)}</text>')

    # Plot 48x52 outer boundary
    px0, py0 = mx(-24), mz(26)
    pw, ph = mx(24) - px0, mz(-26) - py0
    parts.append(f'<rect x="{px0:.1f}" y="{py0:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="#1E293B" stroke="#F5B841" stroke-width="1.6" stroke-dasharray="5 3"/>')
    # Grid lines every 6 studs
    for gx in range(-24, 25, 6):
        px = mx(gx)
        parts.append(f'<line x1="{px:.1f}" y1="{py0:.1f}" x2="{px:.1f}" y2="{py0+ph:.1f}" stroke="#334155" stroke-width="0.6"/>')
        parts.append(f'<text x="{px:.1f}" y="{py0+ph+13:.1f}" fill="#94A3B8" font-size="7.5" text-anchor="middle">{gx}</text>')
    for gz in range(-24, 25, 6):
        py = mz(gz)
        parts.append(f'<line x1="{px0:.1f}" y1="{py:.1f}" x2="{px0+pw:.1f}" y2="{py:.1f}" stroke="#334155" stroke-width="0.6"/>')
        parts.append(f'<text x="{px0-6:.1f}" y="{py+3:.1f}" fill="#94A3B8" font-size="7.5" text-anchor="end">{gz}</text>')

    # Street & Rear labels
    parts.append(f'<text x="20" y="{py0+ph/2:.1f}" fill="#38BDF8" font-size="8" font-weight="800" text-anchor="middle" transform="rotate(-90 20 {py0+ph/2:.1f})">← STREET (-X)</text>')
    parts.append(f'<text x="542" y="{py0+ph/2:.1f}" fill="#4ADE80" font-size="8" font-weight="800" text-anchor="middle" transform="rotate(90 542 {py0+ph/2:.1f})">REAR DOCK (+X) →</text>')

    skip_cats = {"Lighting", "RoofTrim", "Dish", "Pot", "OverheadDecor"}
    for p in manifest["plot_placements"]:
        if p["floor"] != floor_num and not (floor_num == 2 and p["asset_id"] in ("Elev_TimberGoldShaft", "Stair_DragonGrandStaircase")):
            continue
        a = asset_map[p["asset_id"]]
        if a["category"] in skip_cats or p["asset_id"] in ("Struct_CofferedCeilingBay_12", "Prop_CondimentSet", "Prop_CashStackBundle", "Prop_CompanionBearPlushie", "Prop_BirthdayCake", "Prop_SupplyCrate_Std", "Prop_SupplyCrate_Gold2x"):
            continue
        col = batch_col.get(a["batch_id"], "#94A3B8")
        cx, cz = mx(p["x"]), mz(p["z"])
        if a["is_circular"]:
            rx = (a["size_studs"]["W"] * 0.5) / 56.0 * 465
            parts.append(f'<circle cx="{cx:.1f}" cy="{cz:.1f}" r="{rx:.1f}" fill="{col}" fill-opacity="0.48" stroke="#FFF8EE" stroke-width="0.9"/>')
        else:
            import math
            rad = math.radians(p["yaw_deg"])
            dw = a["size_studs"]["W"]*abs(math.cos(rad)) + a["size_studs"]["D"]*abs(math.sin(rad))
            dd = a["size_studs"]["W"]*abs(math.sin(rad)) + a["size_studs"]["D"]*abs(math.cos(rad))
            rw = max(4.0, dw / 56.0 * 465)
            rh = max(4.0, dd / 58.0 * 332)
            op = "0.24" if a["category"] == "Carpet" else "0.62"
            parts.append(f'<rect x="{cx-rw/2:.1f}" y="{cz-rh/2:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="{col}" fill-opacity="{op}" stroke="#F8FAFC" stroke-width="0.7" rx="1.5"/>')

        # Short label for major items
        short = p["asset_id"].split("_", 1)[1][:10]
        if p["asset_id"] == "Elev_GoldLanternCab":
            continue
        if a["category"] in ("Station", "Table", "Rooftop", "Elevator", "MonumentLandmark", "GameplayPad"):
            ly = cz + 2.5
            if p["asset_id"] == "Roof_NaturalKoiPond":
                ly = cz + 18
            elif p["asset_id"] == "Roof_ArchedKoiBridge":
                ly = cz - 3
            elif p["asset_id"] == "Roof_DoubleEavePagoda":
                ly = cz - 24
            parts.append(f'<text x="{cx:.1f}" y="{ly:.1f}" fill="#FFFFFF" font-size="6.4" font-weight="700" text-anchor="middle">{esc(short)}</text>')

    parts.append('</svg>')
    return "\n".join(parts)


def build_html(manifest):
    css = """
    @page { size: A4 landscape; margin: 7mm 8mm; }
    * { box-sizing: border-box; }
    body { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; margin: 0; color: #1E1514; background: #FFF8EE; font-size: 9.2px; line-height: 1.32; }
    .page { page-break-after: always; break-after: page; padding: 2px 0; }
    .page:last-child { page-break-after: auto; break-after: auto; }
    .hdr { display: flex; justify-content: space-between; align-items: center; gap: 8px; border-bottom: 3px solid #8B1E14; padding-bottom: 4px; margin-bottom: 8px; }
    .hdr h1, .hdr h2 { margin: 0; color: #8B1E14; font-size: 13px; letter-spacing: 0.3px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .hdr .tag { background: #1E1514; color: #F5B841; font-weight: 800; padding: 3px 9px; border-radius: 4px; font-size: 8.5px; white-space: nowrap; flex-shrink: 0; }
    .hdr .badge { white-space: nowrap; flex-shrink: 0; }
    .cover { background: linear-gradient(135deg, #1E1514 0%, #4A1510 60%, #8B1E14 100%); color: #FFF8EE; padding: 18px 24px; border-radius: 10px; border: 3px solid #F5B841; }
    .cover h1 { margin: 0; font-size: 28px; color: #F5B841; letter-spacing: 0.5px; }
    .cover .sub { font-size: 13px; color: #FDE68A; margin: 4px 0 12px; }
    .ref-grid-9 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 6px; margin-top: 8px; }
    .ref-card { background: #1E1514; border: 1.5px solid #D4A036; border-radius: 5px; overflow: hidden; }
    .ref-card img { width: 100%; height: 92px; object-fit: cover; display: block; }
    .ref-card span { display: block; padding: 2px 5px; font-size: 7.5px; color: #FDE68A; font-weight: 700; }
    .swatch-row { display: grid; grid-template-columns: repeat(6, 1fr); gap: 6px; margin-top: 8px; }
    .swatch { border: 1.5px solid #1E1514; border-radius: 5px; overflow: hidden; background: #FFF; }
    .swatch .box { height: 22px; }
    .swatch .lbl { padding: 2px 4px; font-size: 7.2px; font-weight: 700; text-align: center; }
    .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; align-items: start; }
    .blueprint-svg, .floor-svg { width: 100%; height: auto; display: block; border: 1.5px solid #1E1514; border-radius: 8px; }
    .gb-img { width: 100%; height: auto; border-radius: 8px; border: 2px solid #1E1514; display: block; }
    .card { background: #FFFFFF; border: 1.5px solid #1E1514; border-radius: 6px; padding: 8px 10px; margin-bottom: 8px; }
    .card h3 { margin: 0 0 4px; color: #8B1E14; font-size: 11px; }
    table { width: 100%; border-collapse: collapse; font-size: 7.4px; }
    th { background: #1E1514; color: #F5B841; padding: 3.5px 4px; text-align: left; border: 1px solid #1E1514; }
    td { padding: 3px 4px; border: 1px solid #CBD5E1; vertical-align: top; }
    tr:nth-child(even) td { background: #FAF3E8; }
    .mono { font-family: "DejaVu Sans Mono", monospace; font-size: 7px; }
    .badge { display: inline-block; padding: 1px 5px; border-radius: 3px; font-size: 7px; font-weight: 800; color: #FFF; }
    .ref-strip { display: flex; gap: 6px; margin-bottom: 6px; }
    .ref-strip img { height: 74px; width: auto; border-radius: 4px; border: 1.5px solid #1E1514; object-fit: cover; }
    .batch-page .hdr { margin-bottom: 5px; padding-bottom: 3px; }
    .batch-page .ref-strip { margin-bottom: 4px; }
    .batch-page .ref-strip img { height: 50px; }
    .batch-page .card { padding: 4px 8px; }
    .batch-page .card h3 { font-size: 9.5px; margin-bottom: 2px; }
    .batch-page table { font-size: 6.7px; line-height: 1.18; }
    .batch-page .mono { font-size: 6.4px; }
    .batch-page th { padding: 2.5px 3.5px; }
    .batch-page td { padding: 1.8px 3.5px; }
    .rule-box { background: #FEF3C7; border: 2px solid #D97706; border-radius: 6px; padding: 7px 10px; margin-top: 6px; font-size: 8.4px; }
    """

    def img_uri(rel):
        return "file://" + os.path.join(GB_DIR, rel)

    pages = []

    # PAGE 1: COVER + 9 REFERENCE PHOTOS + MATERIAL PALETTE
    ref_labels = [
        ("ref_01_ancient_street_day.jpg", "REF 01: Sichuan Timber & Qingwa Street"),
        ("ref_02_service_alley_trikes.jpg", "REF 02: Old-Town Service Alley & Red Trikes"),
        ("ref_03_xiangxi_night_skybridge.jpg", "REF 03: Xiangxi Koi Lanterns & Sky-Bridge"),
        ("ref_04_courtyard_atrium_mezzanine.jpg", "REF 04: Open Courtyard Atrium & Mezzanine"),
        ("ref_05_lattice_booth_interior.jpg", "REF 05: Hollow Lattice Screens & Paper-Cut Banners"),
        ("ref_06_dragon_grand_staircase.jpg", "REF 06: Sculpted Dragon Grand Staircase"),
        ("ref_07_shudaxia_booths_sidecarts.jpg", "REF 07: Wuxia Mural, Booths & 2-Tier Side Carts"),
        ("ref_08_grand_beamed_hall.jpg", "REF 08: Vaulted Timber Hall & Hex Chandeliers"),
        ("ref_09_koi_courtyard_veranda.jpg", "REF 09: Koi Courtyard, Veranda & Roof Koi"),
    ]
    ref_cards = "".join(f'<div class="ref-card"><img src="{img_uri("references/"+f)}"/><span>{esc(l)}</span></div>' for f, l in ref_labels)
    swatches = "".join(f'<div class="swatch"><div class="box" style="background:{hx}"></div><div class="lbl">{esc(nm)}<br>{hx}</div></div>'
                       for nm, hx in list(manifest["palette"].items()))
    pages.append(f"""
    <div class="page">
      <div class="cover">
        <div style="display:flex;justify-content:space-between;align-items:flex-end;">
          <div>
            <h1>IMPERIAL HOT POT TYCOON v2 — GREYBOX MASTERPLAN</h1>
            <div class="sub">102 Modular 4-LOD Assets • 8 Small Production Batches • Authentic Sichuan / Xiangxi Architecture + Roblox Readability</div>
          </div>
          <div style="text-align:right;font-size:9px;color:#FDE68A;"><b>REPO:</b> github.com/yuletan/Hot-Pot<br><b>SCALE:</b> 1 stud = 0.28 m<br><b>NO PNG RENDERS REQUIRED</b></div>
        </div>
        <div class="ref-grid-9">{ref_cards}</div>
      </div>
      <div class="swatch-row">{swatches}</div>
    </div>
    """)

    # PAGE 2: GLOBAL TECHNICAL SPEC, AXES, PIVOTS & 4-LOD BUDGETS (A10s -> UNLIMITED PC!)
    lod_rows = "".join(
        f'<tr><td><b>{t}</b></td><td>{esc(d["target_hardware"])}</td><td>{esc(d["draw_calls"])}</td><td>{esc(d["texture_budget"])}</td><td>{esc(d["geometry_rules"])}</td></tr>'
        for t, d in manifest["lod_policy"].items()
    )
    pages.append(f"""
    <div class="page">
      <div class="hdr"><h2>01. GLOBAL TECHNICAL CONTRACT — SCALE, AXES, PIVOTS &amp; 4-LOD BUDGETS</h2><span class="tag">MANDATORY FOR ALL 8 BATCH AIs</span></div>
      <div class="two-col">
        <div class="card">
          <h3>Units, Coordinate Axes &amp; Modular Snap Tolerance</h3>
          <table>
            <tr><th style="width:32%">Rule</th><th>Exact Specification</th></tr>
            <tr><td><b>Linear Scale</b></td><td><b>1 Roblox stud = 0.28 meters.</b> Export ALL <code>.glb</code> meshes in meters. Modular walls/tiles snap within <b>±0.02 studs</b>.</td></tr>
            <tr><td><b>glTF Export Axes</b></td><td>Standard glTF Binary (<code>.glb</code>): <b>+Y Up, -Z Forward/Front, +X Right</b> (Blender Z-up: +Z Up, +Y Front, +X Right).</td></tr>
            <tr><td><b>Plot Front Rule</b></td><td>Inside each 48×52 plot, local <code>-X</code> faces the street. Every front-facing asset has its hero face pointing <b>-Z</b> in glTF (so Plot placement uses <code>yaw=+90°</code>).</td></tr>
            <tr><td><b>Per-Asset Pivot Rule</b></td><td><code>base_center</code>: min Y = 0.0, XZ centered.<br><code>ceiling_top_center</code>: max Y = 0.0 (hangs downward).<br><code>wall_back_center</code>: max Z = 0.0 (front faces -Z).<br><code>wire_center</code>: centered on catenary wire.</td></tr>
            <tr><td><b>Avatar Clearance</b></td><td>Roblox R15 avatar ≈ 2×5.5×2 studs. Keep all walkways <b>≥ 4.0 studs</b>, Moon-Gate portal <b>≥ 6.8×9.2</b>, Street Paifang arch <b>≥ 22×15</b>, Rear Dock arch <b>≥ 12×8.5</b>.</td></tr>
          </table>
        </div>
        <div class="card">
          <h3>8 Small Batch Roster (102 Models • Pure GLB Delivery)</h3>
          <table>
            <tr><th>Batch</th><th>Count</th><th>Scope</th><th>Badge</th></tr>
            {"".join(f'<tr><td class="mono"><b>{b["batch_id"]}</b></td><td>{sum(1 for a in manifest["assets"] if a["batch_id"]==b["batch_id"])}</td><td>{esc(b["title"])}</td><td><span class="badge" style="background:{b["color_hex"]}">{b["color_hex"]}</span></td></tr>' for b in manifest["batches"])}
          </table>
          <div class="rule-box"><b>⚠ CRITICAL — PURE .GLB DELIVERY (NO RENDERS):</b> Batch AIs are <b>ONLY</b> modeling the 4-LOD <code>.glb</code> assets listed in their assigned <code>batch_XX_spec.json</code>. <b>Do NOT plan placement, and do NOT render PNG previews.</b> Output <code>&lt;AssetId&gt;_VL.glb</code>, <code>_L.glb</code>, <code>_M.glb</code>, <code>_H.glb</code> + <code>batch_XX_manifest.json</code>.</div>
        </div>
      </div>
      <div class="card">
        <h3>4-LOD Performance Matrix (Samsung Galaxy A10s VL → Unlimited-Vertex Gaming PC H)</h3>
        <table>
          <tr><th style="width:6%">LOD</th><th style="width:21%">Target Device</th><th style="width:17%">Sub-Meshes / Draw Calls</th><th style="width:18%">Texture Budget</th><th>Geometry Rules</th></tr>
          {lod_rows}
        </table>
      </div>
      <div class="card">
        <h3>Roblox Engine Guardrail for Unlimited-Vertex <code>_H</code> Models</h3>
        <p style="margin:2px 0;">High-end PC <code>_H</code> models have <b>NO total triangle or vertex ceiling</b> — go full hero-sculptural on <code>Street_DiaojiaolouSkyBridge</code>, <code>Stair_DragonGrandStaircase</code>, <code>Roof_DoubleEavePagoda</code>, carved hollow latticework, individual <i>Qingwa</i> roof tiles, and ornate dragon chairs! <b>Just split each multi-part <code>_H.glb</code> cleanly into logical named sub-meshes where EVERY individual mesh object is strictly ≤ 19,500 triangles</b> so Roblox Studio's importer accepts every piece losslessly without auto-decimating.</p>
      </div>
    </div>
    """)

    # PAGE 3: WORLD SITE PLAN (2D SVG + ELEVATION + 3D GREYBOX ISO)
    pages.append(f"""
    <div class="page">
      <div class="hdr"><h2>02. FULL WORLD SITE PLAN (340 × 260 STUDS) &amp; ELEVATION CROSS-SECTION</h2><span class="tag">6 PLOTS • 4 LOGISTICS LANES</span></div>
      {svg_world_plan(manifest)}
      <div style="height:8px"></div>
      <div class="two-col" style="grid-template-columns:1.18fr 0.82fr;">
        {svg_elevation_section()}
        <div><img class="gb-img" src="{img_uri('diagrams/gb_02_world_iso.png')}" style="max-height:192px;object-fit:cover;"/></div>
      </div>
    </div>
    """)

    # PAGE 4: STREET PROMENADE PERSPECTIVE + PLOT 3/4 EXTERIOR
    pages.append(f"""
    <div class="page">
      <div class="hdr"><h2>03. NIGHT-MARKET STREET PROMENADE &amp; 3-FLOOR RESTAURANT EXTERIOR</h2><span class="tag">BATCHES 01–04 SIGHTLINES</span></div>
      <div class="two-col">
        <div>
          <img class="gb-img" src="{img_uri('diagrams/gb_01_street_perspective.png')}"/>
          <div class="card" style="margin-top:6px;">
            <h3>Street Promenade Composition (ref_01 &amp; ref_03)</h3>
            <p style="margin:2px 0;">22-stud cobblestone avenue framed by +0.5-stud stepped stone sidewalks, dragon lamp posts w/ glowing saffron banners, 6 floating amber Koi silk lantern clusters (Y=17.5), south triple-bay <b>Paifang Gate</b> (Z=-114), and towering 72-stud <b>Diaojiaolou Sky-Bridge</b> (Z=+114).</p>
          </div>
        </div>
        <div>
          <img class="gb-img" src="{img_uri('diagrams/gb_03_plot_exterior_3q.png')}"/>
          <div class="card" style="margin-top:6px;">
            <h3>3-Floor Restaurant Plot Massing (48 × 52 studs)</h3>
            <p style="margin:2px 0;"><b>Floor 1 (Y=0):</b> Moon-gate doorway, overhanging <i>Qingwa</i> clay eaves, outward plaque &amp; Fu Lions.<br><b>Floor 2 (Y=14.5):</b> Open courtyard atrium gallery w/ spindle balustrades &amp; lantern-knot pairs.<br><b>Floor 3 (Y=28.5):</b> Rock-rimmed Koi pond, giant roof Koi sculpture &amp; Double-Eave Pagoda.</p>
          </div>
        </div>
      </div>
    </div>
    """)

    # PAGES 5–7: DIMENSIONED FLOORPLANS + 3D GREYBOX CUTAWAYS FOR F1, F2, F3
    for fl, ttl, sub, gb_fname, notes in [
        (1, "FLOOR 1 — STARTER HALL & MAIN EXPANSION (Y = 0.0..13.5)", "Zone 1A & 1B • 1 unit = 1 stud • Local -X faces Street, +X faces Rear Dock", "gb_04_floor1_cutaway.png",
         "<b>Key Flow:</b> Guests enter Moon-Gate (-X) → Crimson runner → Unified Cashier (-15.8,-9.2). 2×2 starter dining tables feature Shu Daxia 2-tier side caddy carts (<code>Prop_SideCaddyCart</code>). Rear Intake Conveyor feeds straight from <code>Logi_RearDockGateArch</code> (+X). Monumental <b>Dragon Grand Staircase</b> ascends rear-north corner (16.5,14.2); <b>Gold Express Elevator</b> sits front-north (-17.8,19.8)."),
        (2, "FLOOR 2 — OPEN-ATRIUM MEZZANINE (Y = 14.5..28.0)", "Zone 2 • VIP Round Suite (4×) + Lazy Susan Banquet (12×) + Tea Lounge", "gb_05_floor2_cutaway.png",
         "<b>Key Flow:</b> Open cutaway balcony with spindle balustrades &amp; red lantern/knot pairs overlooks the street (<code>ref_04</code>). Elevator opens cleanly onto (-17.8,15.6); Grand Staircase arrives rear-north. Private VIP Suite sits south-west behind folding privacy screens; 10-seat Lazy Susan Family Banquet anchors east wing."),
        (3, "FLOOR 3 — ROOFTOP KOI COURTYARD & PAGODA (Y = 28.5..42.5)", "Zone 3 • Natural Koi Pond + Stone Terrace (25×) + Presidential Suite (60×)", "gb_06_floor3_rooftop.png",
         "<b>Key Flow:</b> Inspired directly by <code>ref_09</code> — mossy boulder Koi pond w/ arched lacquer bridge, tropical banana/maple tree cluster, and giant glowing roof Koi leaping along the south railing! Two lakeside stone veranda tables (25×) sit beside the soaring Double-Eave Pagoda sheltering the Royal Dragon Banquet (60×)."),
    ]:
        pages.append(f"""
        <div class="page">
          <div class="hdr"><h2>0{fl+3}. {esc(ttl)}</h2><span class="tag">ZERO UNINTENDED OVERLAPS</span></div>
          <div class="two-col" style="grid-template-columns:1.05fr 0.95fr;">
            {svg_floorplan(manifest, fl, ttl, sub)}
            <div>
              <img class="gb-img" src="{img_uri('diagrams/'+gb_fname)}"/>
              <div class="card" style="margin-top:6px;">
                <h3>Layout &amp; Playability Notes</h3>
                <p style="margin:2px 0;">{notes}</p>
              </div>
            </div>
          </div>
        </div>
        """)

    # PAGES 8–15: 1 DEDICATED SPEC SHEET PER BATCH (BATCHES 01–08)
    for bi, b in enumerate(manifest["batches"], start=1):
        b_assets = [a for a in manifest["assets"] if a["batch_id"] == b["batch_id"]]
        ref_imgs = "".join(f'<img src="{img_uri("references/"+rf)}"/>' for rf in b["references"][:5])
        rows = []
        for a in b_assets:
            ss, sm = a["size_studs"], a["size_meters"]
            rows.append(f"""
            <tr>
              <td class="mono"><b>{esc(a["asset_id"])}</b><br><span style="color:#64748B">{esc(a["category"])}</span></td>
              <td class="mono">{ss["W"]}×{ss["H"]}×{ss["D"]} st<br><span style="color:#64748B">{sm["W"]}×{sm["H"]}×{sm["D"]} m</span></td>
              <td class="mono">{esc(a["pivot"])}</td>
              <td>W:{a["instance_count_world"]} / P:{a["instance_count_per_maxed_plot"]}</td>
              <td class="mono">VL: {esc(a["lod_max_numeric"]["VL"])} | L: {esc(a["lod_max_numeric"]["L"])}<br>M: {esc(a["lod_max_numeric"]["M"])} | H: <b>UNLIM</b>*</td>
              <td>{esc(a["visual_brief"])}<br><i style="color:#64748B">Snap: {esc(a["snap_points"])}</i></td>
            </tr>
            """)
        pages.append(f"""
        <div class="page batch-page">
          <div class="hdr"><h2>BATCH 0{bi} / 08 — {esc(b["title"]).upper()} ({len(b_assets)} MODELS)</h2><span class="badge" style="background:{b["color_hex"]};font-size:8.5px;padding:2.5px 8px;">{b["batch_id"]} • {esc(b["prompt_file"])}</span></div>
          <div class="ref-strip">{ref_imgs}
            <div class="card" style="flex:1;margin:0;"><h3>Visual Direction</h3><p style="margin:2px 0;font-size:7.6px;">{esc(b["art_theme"])}</p></div>
          </div>
          <table>
            <tr><th style="width:17%">Asset ID</th><th style="width:10%">W × H × D</th><th style="width:9%">Pivot</th><th style="width:6%">Qty</th><th style="width:15%">4-LOD Tris</th><th>Visual Sculpt Brief &amp; Snap Contract</th></tr>
            {"".join(rows)}
          </table>
          <div style="font-size:6.8px;color:#475569;margin-top:3px;">* <b>H (PC Ultra):</b> Zero total vertex/triangle limit — split sub-meshes strictly ≤ 19,500 tris each. <b>VL (A10s):</b> 1 merged draw call, ≤256px atlas. <b>Output:</b> Pure <code>.glb</code>s only (NO preview PNG renders).</div>
        </div>
        """)

    # PAGE 16: DELIVERY CHECKLIST & INTEGRATION CONTRACT
    pages.append("""
    <div class="page">
      <div class="hdr"><h2>07. BATCH AI DELIVERY CHECKLIST &amp; PURE-.GLB EXPORT CONTRACT</h2><span class="tag">NO PREVIEW RENDERS</span></div>
      <div class="two-col">
        <div class="card">
          <h3>Exact Output Folder &amp; File Naming (Per Batch AI)</h3>
          <pre style="font-family:monospace;font-size:8.5px;background:#0F172A;color:#E2E8F0;padding:10px;border-radius:6px;">exports/v2_batch_XX/
├── &lt;AssetId&gt;_VL.glb      # Single merged mesh (Galaxy A10s)
├── &lt;AssetId&gt;_L.glb       # 1-2 meshes (Budget mobile)
├── &lt;AssetId&gt;_M.glb       # 2-5 meshes (Standard PC / tablet)
├── &lt;AssetId&gt;_H.glb       # NO total vert cap (each sub-mesh &lt;= 19,500 tris)
└── batch_XX_manifest.json</pre>
          <p>Do <b>NOT</b> include rendered PNGs, contact sheets, or <code>.blend</code> source blobs unless specifically requested — pure <code>.glb</code> + manifest keeps generation fast and small!</p>
        </div>
        <div class="card">
          <h3>Mandatory Manifest Schema (<code>batch_XX_manifest.json</code>)</h3>
          <pre style="font-family:monospace;font-size:7.8px;background:#0F172A;color:#E2E8F0;padding:10px;border-radius:6px;">{
  "batch_id": "batch_XX",
  "stud_meters": 0.28,
  "axes": "+Y up, -Z forward, +X right",
  "assets": [{
    "asset_id": "Street_DiaojiaolouSkyBridge",
    "lod": "H",
    "file": "Street_DiaojiaolouSkyBridge_H.glb",
    "triangles_total": 148500,
    "max_submesh_triangles": 18900,
    "submesh_count": 12,
    "bounds_studs": [52.0, 72.0, 18.0],
    "pivot": "base_center"
  }]
}</pre>
        </div>
      </div>
      <div class="card">
        <h3>Pre-Flight Validation Checklist (Every Batch AI Must Pass Before Finishing)</h3>
        <table>
          <tr><th>#</th><th>Check</th><th>Pass Requirement</th></tr>
          <tr><td>1</td><td>Exact Filenames</td><td>Every asset in <code>greybox_v2/batches/batch_XX_spec.json</code> exported across all 4 tiers (<code>_VL/_L/_M/_H.glb</code>).</td></tr>
          <tr><td>2</td><td>Scale &amp; Bounds</td><td>glTF vertices strictly in meters (<code>1 stud = 0.28 m</code>), matching spec W×H×D within <b>±0.02 studs</b> on modular walls/tiles/tables.</td></tr>
          <tr><td>3</td><td>Orientation &amp; Pivot</td><td><code>+Y</code> up, front facing <code>-Z</code>. Exact pivot (<code>base_center</code> min Y=0, <code>ceiling_top_center</code> max Y=0, <code>wall_back_center</code> max Z=0).</td></tr>
          <tr><td>4</td><td>Roblox Sub-Mesh Rule</td><td>Every individual mesh primitive/object inside EVERY <code>.glb</code> (including unlimited-vert <code>_H</code>!) is strictly <b>≤ 19,500 triangles</b>.</td></tr>
          <tr><td>5</td><td>A10s <code>_VL</code> Draw Calls</td><td>Every <code>_VL.glb</code> contains strictly <b>1 merged mesh object</b>, packed ≤ 256px atlas or vertex colors, no normal maps.</td></tr>
          <tr><td>6</td><td>Manifold / Normals</td><td>Outward-facing normals, zero NaN/Inf vertices, zero inside-out walls, open clear portals (no blocked Moon Gate/Paifang!).</td></tr>
          <tr><td>7</td><td>Materials Embedded</td><td>All PBR textures packed cleanly inside each binary <code>.glb</code> (no broken external file paths).</td></tr>
        </table>
      </div>
    </div>
    """)

    doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>Imperial Hot Pot Tycoon v2 Greybox Masterplan</title><style>{css}</style></head><body>{"".join(pages)}</body></html>'
    with open(HTML_OUT, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"[HTML WRITTEN] {HTML_OUT} ({len(pages)} pages)")


def compile_pdf():
    cmd = [
        "/usr/bin/google-chrome",
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--allow-file-access-from-files",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_OUT}",
        f"file://{HTML_OUT}",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(PDF_OUT):
        print("CHROME STDERR:", res.stderr)
        raise SystemExit(1)
    size_kb = os.path.getsize(PDF_OUT) / 1024
    print(f"[PDF COMPILED] {PDF_OUT} ({size_kb:.1f} KB)")
    shutil.copy2(PDF_OUT, os.path.join(ARTIFACT_DIR, os.path.basename(PDF_OUT)))


def main():
    with open(MANIFEST_PATH) as f:
        manifest = json.load(f)
    build_html(manifest)
    compile_pdf()


if __name__ == "__main__":
    main()
