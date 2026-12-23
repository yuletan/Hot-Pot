"""Palette: key -> (hex, roughness, metallic). GLOW colours become separate meshes (Neon in Roblox)."""
import struct
import zlib

PAL = {
    "lacquer": ("8B1E14", .30, 0), "lacquer_hi": ("B82A1C", .25, 0), "cream": ("FFF8EE", .45, 0),
    "bone": ("F7E8C8", .18, 0), "mala": ("C82012", .15, 0), "tomato": ("E55824", .18, 0),
    "shroom_broth": ("7A4E2D", .18, 0), "goldbroth": ("F2C25A", .15, 0),
    "gold": ("F5B841", .28, 1), "brass": ("D9A441", .34, 1), "copper": ("C46F3E", .32, 1),
    "bronze": ("9C6B33", .38, 1), "steel": ("C6CBD1", .30, 1), "steel_dk": ("8D949C", .35, 1),
    "green": ("4EE44E", .50, 0), "green_dk": ("23953A", .55, 0), "charcoal": ("1E1514", .50, 0),
    "black_lq": ("191314", .18, 0), "screen": ("0F151B", .10, 0), "white": ("F3F4F5", .28, 0),
    "ceramic": ("F6F1E7", .20, 0), "bear": ("B87B4B", .90, 0), "bear_dk": ("8E5A34", .90, 0),
    "bear_cream": ("F1DAB4", .90, 0), "butter": ("F2B830", .22, 0), "butter_hi": ("FFD66B", .25, 0),
    "wood": ("B9854C", .75, 0), "wood_dk": ("7A4F2A", .75, 0), "wood_lt": ("D6A66A", .7, 0),
    "scallion": ("5DBB3F", .45, 0), "scallion_lt": ("B9E27A", .45, 0), "jujube": ("7E1A12", .30, 0),
    "goji": ("EE4A1E", .30, 0), "chili": ("9E0D08", .20, 0), "shroom": ("8B5E3C", .55, 0),
    "shroom_lt": ("EBDCC0", .55, 0), "beef": ("B22A30", .40, 0), "beef_dk": ("8E1B24", .40, 0),
    "fat": ("F7E2D6", .40, 0), "shiso": ("3E8E3A", .55, 0), "crab": ("D92B1A", .28, 0),
    "crab_white": ("FBEBDD", .35, 0), "lemon": ("F7CE2E", .40, 0), "lemon_lt": ("FCEE9C", .35, 0),
    "ice": ("D5EEF8", .08, 0), "cloud": ("EEF3F8", .85, 0), "lobster": ("D23A1F", .28, 0),
    "scallop": ("F6E7CB", .35, 0), "sear": ("C4853A", .40, 0), "soy": ("3B1D0E", .08, 0),
    "vinegar": ("6B2A12", .08, 0), "sesame": ("C99A5B", .30, 0), "berry": ("B30F2C", .18, 0),
    "ruby": ("C10E2E", .06, 0), "satin": ("C4161C", .18, 0), "dumpling": ("F3E3C3", .45, 0),
    "eye": ("120C0B", .06, 0), "paper": ("F5E6B8", .6, 0),
}
GLOW = {  # key: (hex, emission strength in Blender)
    "mala_glow": ("C82012", 0.45),
    "gold_glow": ("FFD873", 1.2), "cyan_glow": ("3FD8F5", 1.4), "neon_green": ("4EE44E", 1.1),
    "eye_glow": ("5CFFD0", 2.0), "flame": ("FF9D2E", 2.2),
}
KEYS = list(PAL)
GRID = 16          # 16x16 swatches
PX = 4             # pixels per swatch


def rgb(hexs):
    return tuple(int(hexs[i:i + 2], 16) for i in (0, 2, 4))


def uv_of(key):
    """Swatch centre in Blender/OpenGL UV space (v up)."""
    i = KEYS.index(key)
    return ((i % GRID) + 0.5) / GRID, 1.0 - ((i // GRID) + 0.5) / GRID


def png_bytes(pix, w, h):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    raw = b"".join(b"\x00" + bytes(pix[y * w * 3:(y + 1) * w * 3]) for y in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def atlases():
    """(basecolor_png, metallic_roughness_png). MR follows glTF: G=roughness, B=metallic."""
    size = GRID * PX
    base = bytearray(size * size * 3)
    mr = bytearray(size * size * 3)
    for i, k in enumerate(KEYS):
        hexs, rough, metal = PAL[k]
        for y in range(PX):
            for x in range(PX):
                o = (((i // GRID) * PX + y) * size + (i % GRID) * PX + x) * 3
                base[o:o + 3] = bytes(rgb(hexs))
                mr[o:o + 3] = bytes((255, int(rough * 255), int(metal * 255)))
    return png_bytes(base, size, size), png_bytes(mr, size, size)
