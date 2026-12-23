"""Build and export Imperial Hot Pot Tycoon Batch A (22 assets x 4 LODs).

Run:  blender --background --python build_batch_a.py -- [out_dir] [AssetID ...]
  or: python build_batch_a.py [out_dir] [AssetID ...]     (with the bpy module)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from hp_lib import Model, LODS, make_materials, finalize, export_glb
from hp_registry import ASSETS

BUDGET = {"VL": (80, 350), "L": (350, 1100), "M": (1100, 3800), "H": (3800, 14000)}


def build(out, only=()):
    exp = os.path.join(out, "exports", "batch_a")
    os.makedirs(exp, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_materials(os.path.join(out, "textures"))
    problems = []
    for asset_id, target, builder, _view in ASSETS:
        if only and asset_id not in only:
            continue
        counts, fits = [], []
        for i, lod in enumerate(LODS):
            model = Model(i)
            builder(model)
            name = "%s_%s" % (asset_id, lod)
            objs, dims, scale = finalize(model, name, target, mats)
            export_glb(objs, os.path.join(exp, name + ".glb"))
            n = model.tris()
            counts.append(n)
            lo, hi = BUDGET[lod]
            if not lo <= n <= hi:
                problems.append("%s: %d tris outside %d-%d" % (name, n, lo, hi))
            fits.append(max(abs(s - 1) for s in scale))
            if fits[-1] > 0.03:
                problems.append("%s: raw size %s needed a %.1f%% fit" %
                                (name, [round(d, 2) for d in dims], fits[-1] * 100))
            for o in objs:
                me = o.data
                bpy.data.objects.remove(o)
                bpy.data.meshes.remove(me)
        print("%-28s %6d %6d %6d %6d" % (asset_id, *counts))
    print("\n".join(problems) or "all builds within budget and size")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    out = argv[0] if argv else os.path.dirname(os.path.abspath(__file__))
    build(out, set(argv[1:]))
