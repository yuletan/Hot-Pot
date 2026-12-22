#!/usr/bin/env python3
"""Extract 68 real raster game UI icons from generated grids with transparent backgrounds
and crisp thick black cartoon sticker outlines (#1E1514), then compose 4 Gate A contact sheets.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

ROOT = Path(__file__).resolve().parent
RAW_DIR = ROOT / "raw_grids"
PNG_DIR = ROOT / "png"
SHEET_DIR = ROOT / "contact_sheets"

# Locked Palette
OUTLINE_RGB = (30, 21, 20)      # Bold Charcoal Black #1E1514
C_BG = (255, 248, 238)          # Warm Cream #FFF8EE
C_RED = (139, 30, 20)           # Lacquer Red #8B1E14
C_RED_DARK = (90, 17, 10)
C_GOLD = (245, 184, 65)         # Imperial Gold #F5B841
C_GREEN = (78, 228, 78)         # Vibrant Green #4EE44E
C_OUTLINE = (30, 21, 20)
C_CARD = (255, 252, 246)
C_SUBTEXT = (96, 74, 66)

# Icons that contain genuine enclosed studio-white cutouts (gear holes, handles, rings, loops)
ENCLOSED_HOLE_ICONS = {
    "nav_more",
    "hud_offline_clock",
    "more_spice_lb",
    "perk_broth_refill",
    "perk_boil_over",
    "act_noodle_dance",
    "cust_7up_8down",
    "cust_locked_mystery",
    "pass_auto_collect",
    "pot_01_single",
    "pot_02_yinyang",
    "pot_03_quad",
    "pot_04_ninegrid",
    "pot_05_royal_dragon",
    "dish_18_seafood_platter",
    "dish_22_tiger_prawns",
    "dish_25_king_crab_legs",
    "dish_26_spiny_lobster",
}

# Mapping of generated source grids -> exact icon definitions (row-major)
GRID_SPECS = [
    (
        "icon_grid_01_hud_nav",
        "3x3",
        [
            ("hud_cash", "HUD: Cash ($)"),
            ("hud_star", "HUD: Star Rating"),
            ("hud_guests", "HUD: Guests Counter"),
            ("nav_index", "Nav: Food Index"),
            ("nav_shop", "Nav: Shop"),
            ("nav_more", "Nav: More / Settings"),
            ("hud_bian_lian", "HUD: Bian Lian Show"),
            ("hud_merge_burst", "HUD: Auto-Merge 5->1"),
            ("hud_offline_clock", "Modal: Offline Cash Bank"),
        ],
    ),
    (
        "icon_grid_02_settings_shop",
        "3x3",
        [
            ("more_music", "Settings: Music"),
            ("more_sfx", "Settings: SFX"),
            ("more_low_fx", "Settings: Low-FX Mobile"),
            ("more_spice_lb", "More: Spice Leaderboard"),
            ("more_teleport_home", "More: Teleport Home"),
            ("pass_fast_walk", "Pass: Fast Walk (39 R$)"),
            ("pass_auto_collect", "Pass: Auto-Collect (49 R$)"),
            ("pass_2x_cash", "Pass: 2x Cash (89 R$)"),
            ("pass_vip", "Pass: VIP Crown (129 R$)"),
        ],
    ),
    (
        "icon_grid_03_perks_acts",
        "3x3",
        [
            ("perk_foam_skim", "Perk: Foam Skim"),
            ("perk_broth_refill", "Perk: Broth Refill"),
            ("perk_boil_over", "Perk: Boil-Over Save!"),
            ("perk_bear_plushie", "Perk: Companion Bear"),
            ("perk_birthday_swarm", "Perk: Birthday Swarm"),
            ("act_noodle_dance", "Activity: Noodle Dance"),
            ("act_sauce_bar", "Activity: DIY Sauce Bar"),
            ("act_waiting_lounge", "Activity: Nail Salon Lounge"),
            ("act_golden_parcel", "Activity: 2x Golden Parcel"),
        ],
    ),
    (
        "icon_grid_04_customer_pots1",
        "3x3",
        [
            ("cust_dine_here", "Customer: Dine Here Pad"),
            ("cust_7up_8down", "Customer: 7-Up 8-Down"),
            ("cust_spice_flame", "Customer: Spice Meter"),
            ("cust_sour_plum", "Customer: Sour Plum Juice"),
            ("cust_ice_jelly", "Customer: Ice Jelly (Bingfen)"),
            ("cust_peer_review", "Customer: Peer Review"),
            ("cust_locked_mystery", "Codex: Locked (???)"),
            ("pot_01_single", "Pot T1: Single Bone (1x)"),
            ("pot_02_yinyang", "Pot T2: Yin-Yang (2.5x)"),
        ],
    ),
    (
        "icon_grid_05_pots2_dishes1",
        "3x3",
        [
            ("pot_03_quad", "Pot T3: Quad-Grid (6x)"),
            ("pot_04_ninegrid", "Pot T4: 9-Grid Bear (18x)"),
            ("pot_05_royal_dragon", "Pot T5: Royal Dragon (50x)"),
            ("dish_01_napa_cabbage", "Lv1: Napa Cabbage"),
            ("dish_02_frozen_tofu", "Lv1: Frozen Tofu"),
            ("dish_03_sliced_pork", "Lv1: Sliced Pork"),
            ("dish_04_fish_balls", "Lv1: Fish Balls"),
            ("dish_05_lotus_root", "Lv2: Lotus Root"),
            ("dish_06_enoki_mushrooms", "Lv2: Enoki Mushrooms"),
        ],
    ),
    (
        "icon_grid_06_dishes2",
        "3x3",
        [
            ("dish_07_quail_eggs", "Lv2: Quail Eggs"),
            ("dish_08_marbled_beef_rolls", "Lv3: Marbled Beef Rolls"),
            ("dish_09_handmade_dumplings", "Lv3: Handmade Dumplings"),
            ("dish_10_duck_blood", "Lv3: Duck Blood"),
            ("dish_11_shrimp_paste", "Lv4: Shrimp Paste"),
            ("dish_12_beef_tripe", "Lv4: Crisp Beef Tripe"),
            ("dish_13_pork_belly", "Lv4: Pork Belly Slices"),
            ("dish_14_kung_fu_noodles", "Lv5: Kung Fu Noodles"),
            ("dish_15_shrimp_dumplings", "Lv5: Shrimp Dumplings"),
        ],
    ),
    (
        "icon_grid_07_dishes3",
        "3x3",
        [
            ("dish_16_lamb_shoulder", "Lv5: Lamb Shoulder"),
            ("dish_17_angus_ribeye", "Lv6: Prime Angus Ribeye"),
            ("dish_18_seafood_platter", "Lv6: Seafood Platter Mix"),
            ("dish_19_bamboo_fungus", "Lv6: Bamboo Fungus"),
            ("dish_20_wagyu_rose", "Lv7: A5 Wagyu Beef Rose"),
            ("dish_21_fresh_scallops", "Lv7: Fresh Scallops"),
            ("dish_22_tiger_prawns", "Lv7: Black Tiger Prawns"),
            ("dish_23_fresh_abalone", "Lv8: Fresh Abalone"),
            ("dish_24_matsutake", "Lv8: Matsutake Mushrooms"),
        ],
    ),
    (
        "icon_grid_08_dishes4_mythic",
        "3+2",
        [
            ("dish_25_king_crab_legs", "Lv8: King Crab Legs"),
            ("dish_26_spiny_lobster", "Lv9: Whole Spiny Lobster"),
            ("dish_27_golden_fish_maw", "Lv9: Golden Fish Maw"),
            ("dish_28_dragon_tower", "Lv10: Imperial Dragon Tower"),
            ("dish_29_cosmic_wagyu", "Lv10: Cosmic Wagyu Platter"),
        ],
    ),
    (
        "icon_grid_09_mythic_bonus",
        "1x2",
        [
            ("dish_30_royal_geoduck", "Lv9: Royal Geoduck Sashimi"),
            ("dish_31_phoenix_truffle", "Lv10: Phoenix Truffle Platter"),
        ],
    ),
]


def find_grid_file(prefix: str) -> Path:
    matches = sorted(RAW_DIR.glob(f"{prefix}*.jpg")) + sorted(RAW_DIR.glob(f"{prefix}*.png"))
    if not matches:
        raise FileNotFoundError(f"Missing raw grid for {prefix} in {RAW_DIR}")
    return matches[-1]


def slice_cells(img: Image.Image, layout: str) -> list[Image.Image]:
    w, h = img.size
    cells: list[Image.Image] = []
    if layout == "3x3":
        cw = w / 3.0
        ch = h / 3.0
        for r in range(3):
            for c in range(3):
                cells.append(img.crop((int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch))))
    elif layout == "3+2":
        mid_y = int(h * 0.50)
        # Top 3
        cw3 = w / 3.0
        for c in range(3):
            cells.append(img.crop((int(c * cw3), 0, int((c + 1) * cw3), mid_y)))
        # Bottom 2
        mid_x = int(w * 0.50)
        cells.append(img.crop((0, mid_y, mid_x, h)))
        cells.append(img.crop((mid_x, mid_y, w, h)))
    elif layout == "1x2":
        mid_x = int(w * 0.50)
        cells.append(img.crop((0, 0, mid_x, h)))
        cells.append(img.crop((mid_x, 0, w, h)))
    else:
        raise ValueError(f"Unknown layout: {layout}")
    return cells


def extract_sticker_icon(
    cell: Image.Image,
    stem: str,
    out_size: int = 512,
    border_px: float = 9.5,
) -> Image.Image:
    """Remove white background cleanly, punch enclosed holes where appropriate,
    and apply a crisp, uniform thick black border outline (#1E1514) with transparent BG.
    """
    rgb = np.asarray(cell.convert("RGB"), dtype=np.float32)
    h, w, _ = rgb.shape

    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    max_c = np.maximum(np.maximum(r, g), b)
    min_c = np.minimum(np.minimum(r, g), b)
    chroma = max_c - min_c
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    # 1. Outer white background flood-fill (catches pure white + soft anti-aliased edge)
    bg_cand = (min_c >= 224) & (chroma <= 22)
    labeled, _ = ndimage.label(bg_cand)
    border_labels = set(
        np.concatenate([labeled[0, :], labeled[-1, :], labeled[:, 0], labeled[:, -1]])
    )
    border_labels.discard(0)
    bg_mask = np.isin(labeled, list(border_labels))

    # 2. Shave faint pale-glow / soft floor-shadow fringe adjacent to outer background
    near_bg = ndimage.binary_dilation(bg_mask, iterations=4)
    faint_halo = near_bg & (lum >= 226) & (chroma <= 28)
    bg_mask = bg_mask | faint_halo

    # 3. For icons with enclosed cutouts (gear hole, handles, timing ring), punch pure studio white holes
    if stem in ENCLOSED_HOLE_ICONS:
        pure_white = (min_c >= 242) & (chroma <= 10) & (~bg_mask)
        hlbl, hcount = ndimage.label(pure_white)
        if hcount > 0:
            sizes = ndimage.sum(pure_white, hlbl, range(1, hcount + 1))
            for idx_lbl, sz in enumerate(sizes, start=1):
                if sz >= 28:
                    bg_mask |= (hlbl == idx_lbl)

    fg_mask = ~bg_mask

    # 4. Remove tiny stray JPEG speckles (< 16 px) while preserving sparkles & Zzz
    flbl, fcount = ndimage.label(fg_mask)
    if fcount > 1:
        sizes = ndimage.sum(fg_mask, flbl, range(1, fcount + 1))
        for idx_lbl, sz in enumerate(sizes, start=1):
            if sz < 16:
                fg_mask[flbl == idx_lbl] = False

    # 5. Trim 1px bright anti-aliased white rim directly touching bg so outline seals cleanly
    outer_rim = fg_mask & ndimage.binary_dilation(~fg_mask, iterations=2)
    white_rim = outer_rim & (lum >= 210) & (chroma <= 32)
    fg_mask = fg_mask & (~white_rim)

    # Tight bounding box around foreground
    ys, xs = np.where(fg_mask)
    if len(xs) == 0:
        raise RuntimeError(f"Empty foreground extracted for {stem}")
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1

    # Build clean RGBA cutout at native crop resolution
    crop_rgb = rgb[y0:y1, x0:x1].astype(np.uint8)
    crop_mask = fg_mask[y0:y1, x0:x1]

    # Slightly feather interior foreground edge against the black outline we will place underneath
    dist_in = ndimage.distance_transform_edt(crop_mask)
    fg_alpha = np.clip((dist_in - 0.35) / 1.0, 0.0, 1.0)
    # Darken outermost 1px of foreground slightly toward outline so zero bright fringe appears
    edge_band = (dist_in > 0) & (dist_in <= 1.8)
    crop_rgb_f = crop_rgb.astype(np.float32)
    for ch, oc in enumerate(OUTLINE_RGB):
        blend = np.where(edge_band, np.clip((dist_in - 0.4) / 1.4, 0.0, 1.0), 1.0)
        crop_rgb_f[:, :, ch] = crop_rgb_f[:, :, ch] * blend + oc * (1.0 - blend)

    cutout_rgba = np.dstack([crop_rgb_f.astype(np.uint8), (fg_alpha * 255).astype(np.uint8)])
    cutout_pil = Image.fromarray(cutout_rgba, mode="RGBA")

    # Fit cleanly inside 512x512 leaving room for thick black border + safe margin
    margin = 36
    avail = out_size - margin * 2
    cw, ch = cutout_pil.size
    scale = min(avail / cw, avail / ch)
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = cutout_pil.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas_fg = Image.new("RGBA", (out_size, out_size), (0, 0, 0, 0))
    ox = (out_size - nw) // 2
    oy = (out_size - nh) // 2
    canvas_fg.paste(resized, (ox, oy))

    # 6. Apply thick uniform black cartoon sticker border (#1E1514) via Euclidean distance transform
    fg_arr = np.asarray(canvas_fg, dtype=np.float32)
    alpha_norm = fg_arr[:, :, 3] / 255.0
    solid_mask = alpha_norm >= 0.45

    dist_out = ndimage.distance_transform_edt(~solid_mask)
    outline_alpha = np.clip((border_px + 0.85 - dist_out) / 1.7, 0.0, 1.0)

    # Composite: foreground OVER thick black border, strictly transparent outside
    out_alpha = np.maximum(alpha_norm, outline_alpha)
    out_rgb = np.zeros((out_size, out_size, 3), dtype=np.float32)
    for ch, oc in enumerate(OUTLINE_RGB):
        # Porter-Duff source-over: fg over opaque outline color
        out_rgb[:, :, ch] = fg_arr[:, :, ch] * alpha_norm + oc * (1.0 - alpha_norm)

    # Zero RGB where fully transparent for clean PNG compression
    zero_a = out_alpha < 0.004
    out_rgb[zero_a] = 0
    out_alpha[zero_a] = 0

    final_arr = np.dstack([np.clip(out_rgb, 0, 255).astype(np.uint8), np.clip(out_alpha * 255, 0, 255).astype(np.uint8)])
    return Image.fromarray(final_arr, mode="RGBA")


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_checkerboard(canvas: Image.Image, x0: int, y0: int, w: int, h: int, tile: int = 12) -> None:
    """Draw a subtle transparency checkerboard so reviewer sees 100% transparent background."""
    chk = Image.new("RGBA", (w, h), (242, 236, 226, 255))
    d = ImageDraw.Draw(chk)
    c1 = (246, 240, 230, 255)
    c2 = (224, 214, 200, 255)
    for yy in range(0, h, tile):
        for xx in range(0, w, tile):
            col = c1 if ((xx // tile + yy // tile) % 2 == 0) else c2
            d.rectangle([xx, yy, min(xx + tile - 1, w - 1), min(yy + tile - 1, h - 1)], fill=col)
    canvas.alpha_composite(chk, (x0, y0))


def compose_contact_sheet(
    sheet_filename: str,
    title: str,
    subtitle: str,
    items: list[tuple[str, str]],
    cols: int = 6,
) -> Path:
    card_w = 296
    card_h = 316
    pad_x = 22
    pad_y = 22
    margin_x = 34
    header_h = 122
    footer_h = 46

    rows = math.ceil(len(items) / cols)
    width = margin_x * 2 + cols * card_w + (cols - 1) * pad_x
    height = header_h + margin_x + rows * card_h + (rows - 1) * pad_y + margin_x + footer_h

    canvas = Image.new("RGBA", (width, height), C_BG + (255,))
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([8, 8, width - 9, height - 9], outline=C_RED, width=6)
    draw.rectangle([16, 16, width - 17, height - 17], outline=C_GOLD, width=3)
    draw.rectangle([16, 16, width - 17, header_h], fill=C_RED)
    draw.line([(16, header_h), (width - 17, header_h)], fill=C_GOLD, width=5)

    swatches = [
        ("Red", C_RED_DARK),
        ("Cream", C_BG),
        ("Gold", C_GOLD),
        ("Green", C_GREEN),
        ("Ink", C_OUTLINE),
    ]
    swatch_block_w = len(swatches) * 80 + 24
    max_title_w = width - 40 - swatch_block_w - 28

    title_size = 32
    f_title = load_font(title_size, bold=True)
    while draw.textlength(title, font=f_title) > max_title_w and title_size > 18:
        title_size -= 2
        f_title = load_font(title_size, bold=True)

    sub_size = 17
    f_sub = load_font(sub_size, bold=False)
    while draw.textlength(subtitle, font=f_sub) > max_title_w and sub_size > 12:
        sub_size -= 1
        f_sub = load_font(sub_size, bold=False)

    f_file = load_font(13, bold=False)
    f_tiny = load_font(11, bold=True)

    draw.text((40, 28), title, fill=C_GOLD, font=f_title)
    draw.text((40, 78), subtitle, fill=C_BG, font=f_sub)

    sx = width - swatch_block_w - 16
    for name, col in swatches:
        draw.rounded_rectangle([sx, 42, sx + 70, 84], radius=8, fill=col, outline=C_OUTLINE, width=2)
        txt_col = C_OUTLINE if name in ("Cream", "Gold", "Green") else C_BG
        draw.text((sx + 10, 55), name, fill=txt_col, font=f_tiny)
        sx += 80

    for idx, (stem, label) in enumerate(items):
        r = idx // cols
        c = idx % cols
        x0 = margin_x + c * (card_w + pad_x)
        y0 = header_h + margin_x + r * (card_h + pad_y)
        x1 = x0 + card_w
        y1 = y0 + card_h

        draw.rounded_rectangle([x0 + 4, y0 + 5, x1 + 4, y1 + 5], radius=16, fill=(30, 21, 20, 45))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=C_CARD, outline=C_OUTLINE, width=3)
        draw.rounded_rectangle([x0 + 3, y0 + 3, x1 - 3, y0 + 36], radius=12, fill=(246, 234, 215))

        draw.text((x0 + 12, y0 + 10), f"#{idx + 1:02d} • TRANSPARENT PNG", fill=C_RED, font=f_tiny)

        # Checkerboard transparency window behind main 184x184 preview
        draw_checkerboard(canvas, x0 + 20, y0 + 44, 188, 188, tile=12)
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([x0 + 20, y0 + 44, x0 + 208, y0 + 232], outline=(210, 195, 175), width=2)

        icon_img = Image.open(PNG_DIR / f"{stem}.png").convert("RGBA")
        main_icon = icon_img.resize((184, 184), Image.Resampling.LANCZOS)
        canvas.alpha_composite(main_icon, (x0 + 22, y0 + 46))

        # 52x52 mobile check on Dark Lacquer Red
        mob_x = x1 - 70
        mob_y = y0 + 46
        draw = ImageDraw.Draw(canvas)
        draw.rounded_rectangle(
            [mob_x - 4, mob_y - 4, mob_x + 56, mob_y + 56],
            radius=10,
            fill=C_RED,
            outline=C_GOLD,
            width=2,
        )
        mob_icon = icon_img.resize((52, 52), Image.Resampling.LANCZOS)
        canvas.alpha_composite(mob_icon, (mob_x, mob_y))
        draw = ImageDraw.Draw(canvas)
        draw.text((mob_x + 6, mob_y + 60), "52px", fill=C_SUBTEXT, font=f_tiny)

        # Label + filename
        draw.line([(x0 + 12, y0 + 240), (x1 - 12, y0 + 240)], fill=(224, 204, 178), width=2)
        lbl_size = 16
        f_label = load_font(lbl_size, bold=True)
        while draw.textlength(label, font=f_label) > (card_w - 28) and lbl_size > 11:
            lbl_size -= 1
            f_label = load_font(lbl_size, bold=True)
        draw.text((x0 + 14, y0 + 250), label, fill=C_OUTLINE, font=f_label)
        draw.text((x0 + 14, y0 + 278), f"{stem}.png", fill=C_SUBTEXT, font=f_file)

    fy = height - footer_h - 14
    draw = ImageDraw.Draw(canvas)
    draw.line([(28, fy), (width - 28, fy)], fill=C_GOLD, width=2)
    draw.text(
        (36, fy + 12),
        f"APPROVAL GATE A (RASTER v2) — {len(items)} Generated PNG Icons • Thick #1E1514 Borders • 100% Transparent Background (No SVG)",
        fill=C_SUBTEXT,
        font=f_file,
    )

    out_path = SHEET_DIR / sheet_filename
    canvas.convert("RGB").save(out_path, "PNG", optimize=True)
    return out_path


def main() -> int:
    PNG_DIR.mkdir(parents=True, exist_ok=True)
    SHEET_DIR.mkdir(parents=True, exist_ok=True)

    # Clear old SVG-rendered PNGs first
    for old_png in PNG_DIR.glob("*.png"):
        old_png.unlink()

    all_items: list[tuple[str, str]] = []
    for prefix, layout, entries in GRID_SPECS:
        src_path = find_grid_file(prefix)
        img = Image.open(src_path).convert("RGB")
        cells = slice_cells(img, layout)
        assert len(cells) == len(entries), f"Cell count mismatch for {prefix}"
        for cell, (stem, label) in zip(cells, entries):
            icon = extract_sticker_icon(cell, stem=stem, out_size=512, border_px=9.5)
            out_png = PNG_DIR / f"{stem}.png"
            icon.save(out_png, "PNG", optimize=True)

            # Verify transparent background at corners & non-empty silhouette
            arr = np.asarray(icon)
            assert arr.shape == (512, 512, 4), f"Bad shape {arr.shape} for {stem}"
            assert arr[0, 0, 3] == 0 and arr[0, -1, 3] == 0 and arr[-1, 0, 3] == 0 and arr[-1, -1, 3] == 0, (
                f"Non-transparent corner in {stem}"
            )
            assert (arr[:, :, 3] > 200).sum() > 8000, f"Too small silhouette in {stem}"
            all_items.append((stem, label))
        print(f"Extracted {len(entries)} transparent outlined PNGs from {src_path.name}")

    # Organize into 4 thematic contact sheets matching Gate A spec
    sheet_defs = [
        (
            "sheet_01_hud_nav_shop.png",
            "SHEET 1 — HUD, NAVIGATION, SETTINGS & 4 SHOP GAMEPASSES",
            "Generated Raster Icons • Thick Black Borders • Transparent PNG (No Background)",
            all_items[0:18],
            6,
        ),
        (
            "sheet_02_perks_activities_customer.png",
            "SHEET 2 — TABLE PERKS, SIGNATURE ACTIVITIES & CUSTOMER MODE",
            "Generated Raster Icons • Thick Black Borders • Transparent PNG (No Background)",
            all_items[18:34],
            4,
        ),
        (
            "sheet_03_pots_dishes_lv1_5.png",
            "SHEET 3 — 5 HOT POT VESSELS & CHEF LV 1–5 DISHES",
            "Generated Raster Icons • Thick Black Borders • Transparent PNG (No Background)",
            all_items[34:55],
            7,
        ),
        (
            "sheet_04_dishes_lv6_10.png",
            "SHEET 4 — CHEF LV 6–10 HIGH-TIER DISHES (3+ DISHES PER LEVEL)",
            "All 15 Epic, Legendary & Mythic Dishes (Including Lv9 Royal Geoduck & Lv10 Phoenix Truffle)",
            all_items[55:70],
            5,
        ),
    ]

    manifest = {
        "pipeline": "AI Raster Generation (generate_image) -> Transparent Alpha Extraction + Thick #1E1514 Sticker Border (No SVGs)",
        "total_icons": len(all_items),
        "sheets": [],
        "icons": [],
    }
    for sheet_file, title, subtitle, items, cols in sheet_defs:
        compose_contact_sheet(sheet_file, title, subtitle, items, cols=cols)
        manifest["sheets"].append({
            "file": f"assets/icons/contact_sheets/{sheet_file}",
            "title": title,
            "count": len(items),
        })
        for stem, label in items:
            manifest["icons"].append({
                "id": stem,
                "label": label,
                "sheet": sheet_file,
                "png": f"assets/icons/png/{stem}.png",
                "format": "512x512 RGBA PNG (Transparent, Thick #1E1514 Outline)",
                "status": "Draft (Awaiting Gate A Approval)",
                "roblox_asset_id": "",
            })
        print(f"Composed {sheet_file} ({len(items)} icons)")

    (ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"SUCCESS: Extracted & verified {len(all_items)} real raster PNG icons with thick black outlines and transparent backgrounds.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
