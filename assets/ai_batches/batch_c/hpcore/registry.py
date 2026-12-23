"""The 18 Batch C assets, their stud targets, and the shared finalise step."""
import importlib
import math
import numpy as np
from .lod import LOD, NAMES, BUDGET
from .palette import GLOW

STUD = 0.28  # metres per Roblox stud

# (asset_id, module, function, (W, D, H) studs, preview camera elevation, azimuth)
ASSETS = [
    ("Pot_01_Single", "pots", "pot_single", (3.8, 3.2, 1.6), 42, 24),
    ("Pot_02_YinYang", "pots", "pot_yinyang", (4.2, 3.5, 1.7), 44, 24),
    ("Pot_03_QuadGrid", "pots", "pot_quad", (4.4, 4.4, 1.8), 44, 24),
    ("Pot_04_NineGridButterBear", "pots", "pot_nine", (4.6, 4.6, 2.8), 40, 22),
    ("Pot_05_RoyalDragonBanquet", "pots", "pot_dragon", (6.0, 5.2, 4.4), 36, 24),
    ("Dish_WagyuBeefRose", "dishes", "wagyu", (2.6, 2.6, 1.2), 38, 26),
    ("Dish_KingCrabPlatter", "dishes", "crab", (3.2, 2.4, 1.3), 40, 22),
    ("Dish_ImperialDragonTower", "dishes", "tower", (3.0, 3.0, 3.8), 26, 24),
    ("Prop_CondimentSet", "props", "condiments", (3.8, 2.4, 1.9), 34, 22),
    ("Prop_RollingCart", "props", "cart", (3.8, 2.4, 4.0), 24, 32),
    ("Prop_DeliveryRobot", "props", "robot", (2.8, 2.8, 6.2), 18, 28),
    ("Prop_CompanionBearPlushie", "props", "plushie", (2.8, 2.5, 3.8), 18, 24),
    ("Prop_BirthdayCake", "props", "cake", (3.6, 3.6, 3.8), 28, 24),
    ("Prop_SupplyCrate_Std", "props", "crate_std", (3.4, 3.4, 3.2), 28, 30),
    ("Prop_SupplyCrate_Gold2x", "props", "crate_gold", (3.4, 3.4, 3.8), 24, 30),
    ("Prop_CashStackBundle", "props", "cash", (2.2, 1.4, 0.9), 40, 24),
    ("Pad_GreenTycoonBase", "props", "pad_green", (4.8, 4.8, 0.45), 46, 28),
    ("Pad_DineHerePedestal", "props", "pad_dine", (3.6, 5.2, 5.6), 24, 28),
]
BY_ID = {a[0]: a for a in ASSETS}


def build(asset_id, lod_name):
    """Return (meshes, info). meshes: list of dict(name, verts[studs], tris, colors, parts)."""
    _, mod, fn, target, _, _ = BY_ID[asset_id]
    parts = getattr(importlib.import_module("hpcore." + mod), fn)(LOD(lod_name))
    allv = np.vstack([p.v for p in parts])
    mn, mx = allv.min(0), allv.max(0)
    fit = np.array(target, float) / (mx - mn)
    pivot = np.array([(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, mn[2]])
    for p in parts:
        p.v = (p.v - pivot) * fit
    groups = {}
    for p in parts:
        key = "Glow_" + "".join(w.title() for w in p.c.split("_") if w != "glow") if p.c in GLOW else "Body"
        groups.setdefault(key, []).append(p)
    meshes = []
    for key in sorted(groups):
        ps = groups[key]
        off, verts, tris, cols = 0, [], [], []
        for p in ps:
            verts.append(p.v)
            tris.append(p.t + off)
            cols += [p.c] * len(p.t)
            off += len(p.v)
        meshes.append(dict(name=f"{asset_id}_{lod_name}_{key}", key=key, verts=np.vstack(verts),
                           tris=np.vstack(tris), colors=cols, parts=ps))
    return meshes, dict(fit_scale=[round(float(f), 4) for f in fit], target=list(target))


def corner_normals(V, T, angle_deg=40.0):
    """Per-corner normals with an auto-smooth angle. Returns (len(T), 3, 3)."""
    p = V[T]
    fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-20
    ang = np.zeros((len(T), 3))
    for k in range(3):
        a = p[:, (k + 1) % 3] - p[:, k]
        b = p[:, (k + 2) % 3] - p[:, k]
        c = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-20)
        ang[:, k] = np.arccos(np.clip(c, -1, 1))
    inc = [[] for _ in range(len(V))]
    for f, tri in enumerate(T.tolist()):
        for k in range(3):
            inc[tri[k]].append((f, k))
    out = np.zeros((len(T), 3, 3))
    thr = math.cos(math.radians(angle_deg))
    for lst in inc:
        if not lst:
            continue
        fs = np.array([f for f, _ in lst])
        ws = np.array([ang[f, k] for f, k in lst])
        N = fn[fs]
        S = ((N @ N.T) >= thr) * ws[None, :]
        res = S @ N
        res /= np.linalg.norm(res, axis=1)[:, None] + 1e-20
        for i, (f, k) in enumerate(lst):
            out[f, k] = res[i]
    return out
