"""PREVIEW sheets (custom CPU ray tracer, NOT Cycles). usage: render_preview.py [asset-id-prefix ...]"""
import ctypes
import json
import math
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from hpcore import registry as R, glb  # noqa: E402
from hpcore.lod import NAMES  # noqa: E402

W, H, HEAD = 1920, 1080, 140
TW, TH = 480, (H - HEAD) // 2
lib = ctypes.CDLL(os.path.join(ROOT, "preview", "rt.so"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"


def font(size, bold=True):
    return ImageFont.truetype(FONT % ("-Bold" if bold else ""), size)


def camera(target, el, az):
    el, az = math.radians(el), math.radians(az)
    d = -np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)])
    r = np.cross(d, [0, 0, 1])
    r /= np.linalg.norm(r)
    u = np.cross(r, d)
    w, dp, h = target
    pts = np.array([(x, y, z) for x in (-w / 2, w / 2) for y in (-dp / 2, dp / 2) for z in (0, h)])
    px, py = pts @ r, pts @ u
    c = r * (px.max() + px.min()) / 2 + u * (py.max() + py.min()) / 2
    half_h = max((py.max() - py.min()) / 2, (px.max() - px.min()) / 2 * TH / TW) * 1.06
    return np.array([*c, *r, *u, *d, half_h * TW / TH, half_h], np.float32)


def shoot(path, cam):
    tri, nrm, mat = glb.read_glb_shaded(path)
    tri, nrm, mat = (np.ascontiguousarray(a, np.float32) for a in (tri, nrm, mat))
    solid = np.zeros((TH, TW, 4), np.float32)
    wire = np.zeros((TH, TW, 4), np.float32)
    P = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    lib.render(len(tri), P(tri), P(nrm), P(mat), P(cam), TW, TH, 3, P(solid), P(wire))
    return solid, wire, len(tri)


def tone(img, top, bot):
    g = np.linspace(0, 1, TH)[:, None, None]
    bg = glb.srgb_to_lin(top), glb.srgb_to_lin(bot)
    bg = np.array(bg[0]) * (1 - g) + np.array(bg[1]) * g
    c = img[..., :3] + bg * (1 - np.clip(img[..., 3:4], 0, 1))
    c = np.where(c > .8, .8 + .2 * (1 - np.exp(-(c - .8) / .2)), c)
    c = np.clip(c, 0, 1)
    s = np.where(c <= .0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - .055)
    return Image.fromarray((s * 255 + .5).astype(np.uint8))


def sheet(asset, out_dir):
    aid, _, _, target, el, az = asset
    cam = camera(target, el, az)
    img = Image.new("RGB", (W, H), (30, 21, 20))
    tris = []
    for i, lod in enumerate(NAMES):
        solid, wire, n = shoot(os.path.join(ROOT, "exports", "batch_c", f"{aid}_{lod}.glb"), cam)
        tris.append(n)
        img.paste(tone(solid, (239, 229, 214), (214, 201, 184)), (i * TW, HEAD))
        img.paste(tone(wire, (205, 195, 182), (187, 176, 163)), (i * TW, HEAD + TH))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 86], fill="#8B1E14")
    d.rectangle([0, 86, W, 91], fill="#F5B841")
    d.text((28, 16), aid, font=font(46), fill="#FFF8EE")
    d.text((W - 28, 14), f"{target[0]} × {target[1]} × {target[2]} studs  (W × D × H)", font=font(28), fill="#F5B841", anchor="ra")
    d.text((W - 28, 52), "PREVIEW RENDER (custom ray tracer, not Cycles)  ·  Batch C", font=font(18, False), fill="#FFD9CC", anchor="ra")
    names = dict(VL="Very Low", L="Low", M="Medium", H="High")
    for i, lod in enumerate(NAMES):
        cx = i * TW + TW // 2
        d.rounded_rectangle([cx - 190, 98, cx + 190, 133], 17, fill="#F5B841")
        d.text((cx, 115), f"{lod}  ·  {names[lod]}  ·  {tris[i]:,} tris", font=font(20), fill="#1E1514", anchor="mm")
    for i in range(1, 4):
        d.line([(i * TW, HEAD), (i * TW, H)], fill="#F5B841", width=2)
    d.line([(0, HEAD + TH), (W, HEAD + TH)], fill="#F5B841", width=3)
    for label, y in (("SOLID", HEAD + 10), ("WIREFRAME", HEAD + TH + 10)):
        d.text((12, y), label, font=font(15), fill="#8B1E14")
    out = os.path.join(out_dir, f"{aid}_4LOD_1080p.png")
    img.save(out, optimize=True)
    return out


if __name__ == "__main__":
    out_dir = os.path.join(ROOT, "renders", "batch_c")
    os.makedirs(out_dir, exist_ok=True)
    want = sys.argv[1:]
    for a in R.ASSETS:
        if not want or any(a[0].startswith(s) for s in want):
            print(sheet(a, out_dir), flush=True)
