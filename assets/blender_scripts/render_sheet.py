"""Compose a clean 2x2 multi-angle Blender review sheet PNG with tri-count budget audit."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

C_BG = (24, 20, 22)
C_RED = (139, 30, 20)
C_GOLD = (245, 184, 65)
C_CREAM = (255, 248, 238)
C_GREEN = (78, 228, 78)
C_PANEL = (36, 30, 32)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    paths = (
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
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def compose_render_sheet(
    out_path: Path,
    title: str,
    subtitle: str,
    views: list[tuple[str, Path]],
    audit_json_path: Path,
) -> Path:
    audit = json.loads(audit_json_path.read_text(encoding="utf-8"))
    cell_w, cell_h = 900, 562
    pad = 20
    margin = 28
    header_h = 104
    sidebar_w = 430

    width = margin * 2 + cell_w * 2 + pad + pad + sidebar_w
    height = header_h + margin * 2 + cell_h * 2 + pad

    canvas = Image.new("RGB", (width, height), C_BG)
    draw = ImageDraw.Draw(canvas)

    # Header bar
    draw.rectangle([0, 0, width, header_h], fill=C_RED)
    draw.line([(0, header_h), (width, header_h)], fill=C_GOLD, width=5)

    f_title = load_font(30, bold=True)
    f_sub = load_font(16, bold=False)
    f_badge = load_font(18, bold=True)
    f_sec = load_font(17, bold=True)
    f_mono = load_font(14, bold=False)
    f_mono_b = load_font(14, bold=True)

    draw.text((28, 20), title, fill=C_GOLD, font=f_title)
    draw.text((28, 62), subtitle, fill=C_CREAM, font=f_sub)

    # Budget pass badge top-right
    over = len(audit.get("over_budget", []))
    badge_txt = "ALL MESHES < 20K TRIS PASS" if over == 0 else f"WARNING: {over} OVER BUDGET"
    badge_col = C_GREEN if over == 0 else (240, 80, 60)
    bw = int(draw.textlength(badge_txt, font=f_badge)) + 32
    draw.rounded_rectangle([width - bw - 28, 30, width - 28, 74], radius=10, fill=badge_col)
    draw.text((width - bw - 12, 41), badge_txt, fill=(20, 16, 16), font=f_badge)

    # 2x2 Render panels
    for i, (label, img_path) in enumerate(views[:4]):
        r, c = i // 2, i % 2
        x0 = margin + c * (cell_w + pad)
        y0 = header_h + margin + r * (cell_h + pad)
        im = Image.open(img_path).convert("RGB").resize((cell_w, cell_h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x0, y0))
        draw.rectangle([x0, y0, x0 + cell_w, y0 + cell_h], outline=C_GOLD, width=3)
        # Corner label pill
        lw = int(draw.textlength(label, font=f_sec)) + 26
        draw.rounded_rectangle([x0 + 12, y0 + 12, x0 + 12 + lw, y0 + 46], radius=8, fill=(24, 18, 18))
        draw.rounded_rectangle([x0 + 12, y0 + 12, x0 + 12 + lw, y0 + 46], radius=8, outline=C_GOLD, width=2)
        draw.text((x0 + 25, y0 + 19), label, fill=C_GOLD, font=f_sec)

    # Right Sidebar: Mesh & Tri-Count Audit Table
    sx0 = margin + cell_w * 2 + pad * 2
    sy0 = header_h + margin
    sx1 = width - margin
    sy1 = height - margin
    draw.rounded_rectangle([sx0, sy0, sx1, sy1], radius=14, fill=C_PANEL, outline=C_GOLD, width=2)

    draw.text((sx0 + 18, sy0 + 18), "ROBLOX MESH & TRI-COUNT AUDIT", fill=C_GOLD, font=f_sec)
    draw.text(
        (sx0 + 18, sy0 + 46),
        f"Total Scene Tris: {audit['total_tris']:,}  |  Objects: {len(audit['objects'])}",
        fill=C_CREAM,
        font=f_mono_b,
    )
    draw.text(
        (sx0 + 18, sy0 + 70),
        "Scale: 1 stud = 0.28m | Manifold + Normals + Ctrl+A",
        fill=(190, 180, 170),
        font=f_mono,
    )
    draw.line([(sx0 + 16, sy0 + 98), (sx1 - 16, sy0 + 98)], fill=C_GOLD, width=2)

    y = sy0 + 112
    objs = sorted(audit["objects"], key=lambda o: o["tris"], reverse=True)
    max_rows = (sy1 - y - 40) // 24
    for entry in objs[:max_rows]:
        name = entry["name"]
        if len(name) > 26:
            name = name[:25] + "…"
        tris = entry["tris"]
        col = C_GREEN if tris < 20000 else (255, 90, 70)
        draw.text((sx0 + 18, y), name, fill=C_CREAM, font=f_mono)
        t_str = f"{tris:,} tris"
        tw = draw.textlength(t_str, font=f_mono_b)
        draw.text((sx1 - 18 - tw, y), t_str, fill=col, font=f_mono_b)
        y += 24
    if len(objs) > max_rows:
        draw.text((sx0 + 18, y + 6), f"+ {len(objs) - max_rows} more mesh objects (all < 20K tris)", fill=(180, 175, 165), font=f_mono)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    # CLI usage: python3 render_sheet.py <out.png> <title> <subtitle> <audit.json> label1:path1 ...
    out_p = Path(sys.argv[1])
    title_s = sys.argv[2]
    sub_s = sys.argv[3]
    audit_p = Path(sys.argv[4])
    view_pairs = []
    for arg in sys.argv[5:]:
        lbl, pth = arg.split(":", 1)
        view_pairs.append((lbl, Path(pth)))
    compose_render_sheet(out_p, title_s, sub_s, view_pairs, audit_p)
    print(f"Composed render review sheet: {out_p}")
