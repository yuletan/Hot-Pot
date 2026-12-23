"""Render the four 1920x1080 showcase PNGs from the exported GLBs (numpy, scipy, Pillow and g++)."""
import ctypes as ct
import json
import os
import subprocess
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter
from nm_core import HEX
from nm_glb import read_glb

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORTS = os.path.join(HERE, 'exports', 'batch_e')
OUT = os.path.join(HERE, 'renders', 'batch_e')
TIERS = ['VL', 'L', 'M', 'H']


def compile_raster():
    lib = os.path.join(tempfile.gettempdir(), 'nm_raster.so')
    subprocess.check_call(['g++', '-O3', '-shared', '-fPIC', '-ffast-math', os.path.join(HERE, 'nm_raster.cpp'), '-o', lib])
    return ct.CDLL(lib)


LIB = compile_raster()
ptr = lambda a: a.ctypes.data_as(ct.c_void_p)
F32 = lambda a: np.ascontiguousarray(a, np.float32)


def lin(c):
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


ATLAS = F32(lin(np.asarray(Image.open(os.path.join(HERE, 'assets', 'nm_atlas.png')).convert('RGB'), np.float32) / 255))


def hexlin(h):
    return lin(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255)


class Scene:
    def __init__(self, tier, hide=()):
        meshes = [m for m in read_glb(os.path.join(EXPORTS, 'Map_NightMarket_%s.glb' % tier))
                  if not m['name'].startswith(tuple(hide) or ('\0',))]
        self.P = F32(np.vstack([m['P'][m['I']] for m in meshes]))
        self.UV = F32(np.vstack([m['UV'][m['I']] for m in meshes]))
        code = {'M_NM_Atlas': 0, 'M_NM_Glow': 1, 'M_NM_Water': 2}
        self.mat = np.concatenate([np.full(len(m['I']), code[m['material']], np.int32) for m in meshes])
        n = np.cross(self.P[:, 1] - self.P[:, 0], self.P[:, 2] - self.P[:, 0])
        self.N = F32(n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9))
        # one warm point light per cluster of glowing triangles
        g = self.mat == 1
        c = self.P[g].mean(1)
        uv = self.UV[g][:, 0]
        key = np.round(c / 3.5).astype(int)
        _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        lights = []
        for k, first in enumerate(idx):
            pos = c[inv.reshape(-1) == k].mean(0)
            u, v = uv[first]
            col = ATLAS[int(v * 1024), int(u * 1024)]
            ring = col[2] > col[0]
            lights.append([*pos, 6.0 if ring else 11.0, *(col * (.22 if ring else .62))])
        self.lights = F32(lights if lights else np.zeros((0, 7)))


def camera(eye, target, up=(0, 1, 0)):
    eye, target = np.array(eye, float), np.array(target, float)
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return F32(np.concatenate([eye, r, u, f]))


def fit(points, azim, elev, fov, W, H, margin=.94):
    """Perspective camera (azimuth from +Z toward +X) that frames all points."""
    a, e = np.radians(azim), np.radians(elev)
    back = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    pts = np.array(points, float)
    target = (pts.min(0) + pts.max(0)) / 2
    focal = H / 2 / np.tan(np.radians(fov) / 2)
    dist = 400.0
    for _ in range(40):
        cam = camera(target + back * dist, target)
        d = pts - cam[:3]
        z = d @ cam[9:12]
        sx, sy = d @ cam[3:6] / z * focal, d @ cam[6:9] / z * focal
        cx, cy = (sx.max() + sx.min()) / 2, (sy.max() + sy.min()) / 2
        target = target + (cam[3:6] * cx + cam[6:9] * cy) * dist / focal
        scale = max((sx.max() - sx.min()) / (W * margin), (sy.max() - sy.min()) / (H * margin))
        dist *= scale ** .8
    return camera(target + back * dist, target), focal


def buffers(W, H):
    return (np.full(W * H, 1e9, np.float32), np.full(W * H, -1, np.int32), np.zeros((W * H, 3), np.float32),
            np.zeros((W * H, 2), np.float32))


def rasterize(sc, cam, ortho, focal, W, H, wire=False):
    depth, tri, wp, uv = buffers(W, H)
    edge = np.full(W * H, 1e9, np.float32) if wire else None
    LIB.raster(len(sc.P), ptr(sc.P), ptr(sc.UV), ptr(cam), int(ortho), ct.c_float(focal), W, H, ct.c_float(1.0),
               ptr(depth), ptr(tri), ptr(wp), ptr(uv), ptr(edge) if wire else None)
    return depth, tri, wp, uv, edge


def render(sc, cam, focal, size, ortho=False, ssaa=2, sun=(-.45, .62, .55), sun_col=(1.75, 1.32, .95),
           sky=(.46, .50, .74), ground=(.30, .22, .19), fog=0.0, bg=('#141B3D', '#C9745C'), exposure=1.0, light_gain=1.0):
    W, H = size[0] * ssaa, size[1] * ssaa
    depth, tri, wp, uv, _ = rasterize(sc, cam, ortho, focal * ssaa, W, H)
    S = 4096
    d = np.array(sun, float) / np.linalg.norm(sun)
    sh_cam = camera(d * 500, (0, 0, 0))
    sh_focal = S / 420.0
    sh = np.full(S * S, 1e9, np.float32)
    casters = Scene.__new__(Scene)
    keep = sc.mat == 0
    casters.P, casters.UV = F32(sc.P[keep]), F32(sc.UV[keep])
    t2, w2, u2 = np.full(S * S, -1, np.int32), np.zeros((S * S, 3), np.float32), np.zeros((S * S, 2), np.float32)
    LIB.raster(len(casters.P), ptr(casters.P), ptr(casters.UV), ptr(sh_cam), 1, ct.c_float(sh_focal), S, S,
               ct.c_float(-1e9), ptr(sh), ptr(t2), ptr(w2), ptr(u2), None)
    out, glow = np.zeros((W * H, 3), np.float32), np.zeros((W * H, 3), np.float32)
    sunv = F32([*d, *sun_col])
    amb = F32([*sky, *ground])
    lights = sc.lights.copy()
    lights[:, 4:] *= light_gain
    LIB.shade(W, H, ptr(depth), ptr(tri), ptr(wp), ptr(uv), ptr(sc.N), ptr(sc.mat), ptr(ATLAS), ptr(cam), int(ortho),
              ct.c_float(focal * ssaa), ptr(sunv), ptr(sh), S, ptr(sh_cam), ct.c_float(sh_focal), len(lights),
              ptr(lights), ptr(amb), ptr(out), ptr(glow))
    out, glow = out.reshape(H, W, 3), glow.reshape(H, W, 3)
    depth = depth.reshape(H, W)
    miss = tri.reshape(H, W) < 0
    top, hor = hexlin(bg[0]), hexlin(bg[1])
    t = np.linspace(0, 1, H)[:, None] ** 1.3
    back = (top * (1 - t) + hor * t)[:, None, :].astype(np.float32)
    if fog:
        f = (1 - np.exp(-fog * np.maximum(depth - 60, 0)))[..., None].astype(np.float32)
        out = np.where(miss[..., None], out, out * (1 - f) + hexlin('#8A5A6E').astype(np.float32) * f)
    out = np.where(miss[..., None], back, out)
    down = lambda a: a.reshape(size[1], ssaa, size[0], ssaa, 3).mean((1, 3))
    out, glow = down(out), down(glow)
    r = max(1.5, size[0] / 320)
    bloom = gaussian_filter(glow, (r, r, 0)) * .65 + gaussian_filter(glow, (r * 3.5, r * 3.5, 0)) * .5
    c = (out + bloom) * exposure
    c = np.clip((c * (1.9 * c + .10)) / (c * (1.75 * c + .75) + .12), 0, 1)
    s = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    return Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8))


def wireframe(sc, cam, focal, size, colour, ssaa=2):
    W, H = size[0] * ssaa, size[1] * ssaa
    depth, tri, wp, uv, edge = rasterize(sc, cam, False, focal * ssaa, W, H, wire=True)
    img = np.tile(np.array([13, 16, 30], np.float32), (W * H, 1))
    hit = tri >= 0
    shade = .55 + .45 * np.abs(sc.N[tri[hit]] @ np.array([.3, .85, .42], np.float32))
    img[hit] = np.array([30, 36, 62], np.float32) * shade[:, None]
    line = hit & (edge < .55 * ssaa)
    img[line] = colour
    img = img.reshape(size[1], ssaa, size[0], ssaa, 3).mean((1, 3))
    return Image.fromarray(img.astype(np.uint8))


def font(size, bold=True):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''),
              'C:/Windows/Fonts/%s' % ('arialbd.ttf' if bold else 'arial.ttf')):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)


def chip(d, xy, text, size=20, fill=(20, 14, 26, 215), fg=(255, 240, 205), border=(245, 184, 65), anchor='mm'):
    f = font(size)
    lines = text.split('\n')
    w = max(d.textlength(t, font=f) for t in lines) + 22
    h = len(lines) * (size + 6) + 12
    x, y = xy
    x0 = x - w / 2 if anchor[0] == 'm' else x
    d.rounded_rectangle([x0, y - h / 2, x0 + w, y + h / 2], 8, fill=fill, outline=border, width=2)
    for i, t in enumerate(lines):
        d.text((x0 + w / 2, y - h / 2 + 9 + i * (size + 6) + size / 2), t, font=f, fill=fg, anchor='mm')


def leader(d, a, b):
    d.line([a, b], fill=(255, 217, 115, 255), width=2)
    d.ellipse([b[0] - 5, b[1] - 5, b[0] + 5, b[1] + 5], fill=(255, 217, 115, 255), outline=(30, 20, 20, 255))


def project(cam, focal, size, p, ortho=False):
    d = np.array(p, float) - cam[:3]
    x, y, z = d @ cam[3:6], d @ cam[6:9], d @ cam[9:12]
    s = focal if ortho else focal / z
    return (size[0] / 2 + x * s, size[1] / 2 - y * s)


def four_lod(manifest):
    canvas = Image.new('RGB', (1920, 1080), (13, 16, 30))
    d = ImageDraw.Draw(canvas)
    d.text((960, 30), 'IMPERIAL HOT POT TYCOON — FULL MAP, 4 LOD TIERS', font=font(30), fill=(255, 217, 115), anchor='mm')
    size = (476, 452)
    box = [(x, y, z) for x in (-46, 46) for y in (0, 22) for z in (-108, -8)]
    cam, focal = fit(box, 24, 29, 40, *size, margin=1.04)
    cols = {'VL': (255, 140, 80), 'L': (245, 196, 80), 'M': (120, 220, 130), 'H': (80, 210, 245)}
    names = {'VL': 'VL  •  Ultra-low mobile', 'L': 'L  •  Mobile / tablet', 'M': 'M  •  Desktop default', 'H': 'H  •  Ultra PC'}
    for i, tier in enumerate(TIERS):
        x = 2 + i * 480
        sc = Scene(tier)
        canvas.paste(render(sc, cam, focal, size, exposure=.98, bg=('#10142A', '#2B2342')), (x, 98))
        canvas.paste(wireframe(sc, cam, focal, size, cols[tier]), (x, 556))
        lod = manifest['lods'][tier]
        d.text((x + 238, 79), names[tier], font=font(21), fill=cols[tier], anchor='mm')
        d.text((x + 238, 1029), '{:,} total tris'.format(lod['total_triangles']), font=font(23), fill=(255, 248, 238), anchor='mm')
        d.text((x + 238, 1058), 'largest mesh {:,}  •  {} meshes'.format(lod['max_mesh_triangles'], lod['mesh_count']),
               font=font(16, False), fill=(190, 195, 220), anchor='mm')
    canvas.save(os.path.join(OUT, 'Map_4LOD_SideBySide_1080p.png'))


def hero():
    size = (1920, 1080)
    sc = Scene('H')
    cam = camera((0, 10.0, 6.0), (0, 9.0, -70))
    focal = size[1] / 2 / np.tan(np.radians(62) / 2)
    img = render(sc, cam, focal, size, fog=.0022, sun=(-.55, .42, .5), sun_col=(1.45, .95, .66),
                 sky=(.34, .38, .66), ground=(.24, .17, .17), exposure=1.08, light_gain=1.05)
    img.save(os.path.join(OUT, 'Map_Hero_StreetView_1080p.png'))


def topdown():
    size = (1920, 1080)
    sc = Scene('H', hide=('Street_LanternGarlands',))
    cam = camera((0, 500, 0), (0, 0, 0), up=(0, 0, -1))
    s = 1080 / 240.0
    img = render(sc, cam, s, size, ortho=True, sun=(-.4, .82, .35), sun_col=(1.35, 1.18, 1.0), sky=(.62, .64, .78),
                 bg=('#10142A', '#10142A'), exposure=.95, light_gain=.45).convert('RGBA')
    over = Image.new('RGBA', size)
    d = ImageDraw.Draw(over)
    at = lambda x, z: project(cam, s, size, (x, 0, z), True)
    for n, x, z in ((1, -41, -64), (2, -41, 0), (3, -41, 64), (4, 41, -64), (5, 41, 0), (6, 41, 64)):
        x0, y0 = at(x - 24, z - 26)
        x1, y1 = at(x + 24, z + 26)
        d.rectangle([x0, y0, x1, y1], outline=(255, 217, 115, 255), width=2)
        chip(d, at(x, z + 15), 'PLOT %d (EMPTY)' % n, 21)
    chip(d, at(0, -34), 'SPAWN\nPLAZA', 17)
    leader(d, at(0, -29), at(0, -23))
    label = Image.new('RGBA', (420, 46))
    chip(ImageDraw.Draw(label), (210, 23), 'NIGHT-MARKET AVENUE', 22)
    label = label.rotate(90, expand=True)
    cx, cy = at(0, 33)
    over.alpha_composite(label, (int(cx - 23), int(cy - 210)))
    for x, z, lx, ly, text in ((-74, -50, 110, 190, 'SERVICE ROAD\nLv 1–7'), (-93, -2, 110, 400, 'CANAL PIER\nLv 8–10'),
                               (-128, 30, 110, 690, 'CLIFF AIRFIELD\nLv 11–12'), (-149.6, 64, 110, 900, 'ORBITAL PAD\nLv 13'),
                               (74, -50, 1810, 190, 'SERVICE ROAD\nLv 1–7'), (93, 0, 1810, 400, 'CANAL PIER\nLv 8–10'),
                               (128, 30, 1810, 690, 'CLIFF AIRFIELD\nLv 11–12'), (149.6, 64, 1810, 900, 'ORBITAL PAD\nLv 13')):
        leader(d, (lx, ly), at(x, z))
        chip(d, (lx, ly), text, 19)
    d.text((114, 40), 'PLAN VIEW', font=font(26), fill=(255, 217, 115, 255), anchor='mm')
    d.text((114, 70), 'H LOD  •  orthographic', font=font(15, False), fill=(200, 205, 225, 255), anchor='mm')
    d.text((114, 1052), 'garlands hidden', font=font(14, False), fill=(170, 175, 200, 255), anchor='mm')
    d.text((1806, 45), 'N ▲', font=font(28), fill=(255, 217, 115, 255), anchor='mm')
    d.text((1806, 76), 'W ◄   ► E', font=font(16), fill=(200, 205, 225, 255), anchor='mm')
    Image.alpha_composite(img, over).convert('RGB').save(os.path.join(OUT, 'Map_TopDown_Layout_1080p.png'))


def logistics():
    size = (1920, 1080)
    sc = Scene('H')
    box = [(x, y, z) for x in (58, 161) for y in (0, 22) for z in (-112, 106)]
    cam, focal = fit(box, -38, 33, 32, *size, margin=.93)
    img = render(sc, cam, focal, size, sun=(-.7, .55, .4), sun_col=(1.7, 1.3, .95), exposure=.98, bg=('#10142A', '#2B2342')).convert('RGBA')
    over = Image.new('RGBA', size)
    d = ImageDraw.Draw(over)
    for p, xy, text in (((74, 0, 30), (250, 870), 'LANE 1  •  SERVICE ROAD\nLv 1–7  •  Y = 0'),
                        ((97, -2.2, -22), (270, 420), 'LANE 2  •  CANAL & CARGO PIER\nLv 8–10  •  water Y = −2.2'),
                        ((128.75, 10, -48), (215, 110), 'LANE 3  •  CLIFF AIRFIELD\nLv 11–12  •  Y = +10'),
                        ((149.6, 14, 0), (1640, 210), 'LANE 4  •  ORBITAL BEAM PAD\nLv 13  •  Y = +14')):
        leader(d, xy, project(cam, focal, size, p))
        chip(d, xy, text, 22)
    chip(d, (960, 1040), 'Rear logistics, east side (the west side mirrors it)', 22)
    Image.alpha_composite(img, over).convert('RGB').save(os.path.join(OUT, 'Map_RearLogistics_1080p.png'))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    manifest = json.load(open(os.path.join(EXPORTS, 'world_manifest.json')))
    for job in (hero, topdown, logistics, lambda: four_lod(manifest)):
        job()
    for f in sorted(os.listdir(OUT)):
        print(f, Image.open(os.path.join(OUT, f)).size)
