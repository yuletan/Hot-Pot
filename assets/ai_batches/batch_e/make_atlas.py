"""Creates assets/nm_atlas.png (palette swatches + calligraphy decals). Needs Pillow and a CJK font."""
import os
from PIL import Image, ImageDraw, ImageFont
from nm_core import PALETTE, REGIONS, HEX

CJK = ['/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 'C:/Windows/Fonts/simsunb.ttf',
       '/System/Library/Fonts/Supplemental/Songti.ttc']


def font(size):
    for p in CJK:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    raise SystemExit('No CJK font found: keep the shipped assets/nm_atlas.png')


def plate(d, name, lines, bg, fg, border):
    x0, y0, x1, y1 = REGIONS[name]
    d.rectangle([x0, y0, x1 - 1, y1 - 1], fill=bg)
    h = y1 - y0
    for k, w in ((int(h * .05), int(h * .045)), (int(h * .14), max(2, int(h * .015)))):
        d.rectangle([x0 + k, y0 + k, x1 - 1 - k, y1 - 1 - k], outline=border, width=w)
    for text, size, fy in lines:
        d.text(((x0 + x1) / 2, y0 + h * fy), text, font=font(size), fill=fg, anchor='mm')


def make(path):
    img = Image.new('RGB', (1024, 1024), '#5A524D')
    d = ImageDraw.Draw(img)
    for i, (_, hx) in enumerate(PALETTE):
        x, y = i % 16 * 64, i // 16 * 64
        d.rectangle([x, y, x + 63, y + 63], fill=hx)
    plate(d, 'plaque_north', [('皇 家 夜 市', 150, .50)], HEX['lacquer_dark'], HEX['gold_light'], HEX['gold'])
    plate(d, 'plaque_south', [('火 锅 天 下', 150, .50)], HEX['lacquer_dark'], HEX['gold_light'], HEX['gold'])
    plate(d, 'sign_market', [('夜市  NIGHT MARKET', 40, .50)], HEX['lacquer'], HEX['cream'], HEX['gold'])
    plate(d, 'sign_hotpot', [('火锅街  HOTPOT ST', 40, .50)], HEX['wood_dark'], HEX['gold_light'], HEX['gold'])
    plate(d, 'kiosk_tea', [('茶', 80, .50)], HEX['lacquer_dark'], HEX['gold_light'], HEX['gold'])
    plate(d, 'kiosk_tang', [('糖葫芦', 36, .50)], HEX['lacquer'], HEX['cream'], HEX['gold'])
    for i in range(6):
        plate(d, 'num%d' % (i + 1), [(str(i + 1), 88, .49)], HEX['terracotta'], HEX['cream'], HEX['gold'])
    img.save(path, optimize=True)


if __name__ == '__main__':
    os.makedirs('assets', exist_ok=True)
    make('assets/nm_atlas.png')
