"""Audit the 72 GLBs, manifest and 18 PNGs. Exit code 1 on any failure.

    blender -b -P audit_batch_c.py     # re-imports every GLB through Blender's glTF importer
    python3 audit_batch_c.py           # same checks with the built-in GLB reader (numpy only)
"""
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import numpy as np  # noqa: E402
from hpcore import registry as R, glb, audit  # noqa: E402
from hpcore.lod import NAMES, BUDGET  # noqa: E402

try:
    import bpy
except ImportError:
    bpy = None


def load(path):
    if bpy is None:
        return glb.read_glb(path)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    out = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        me = o.data
        me.calc_loop_triangles()
        V = np.array([tuple(o.matrix_world @ v.co) for v in me.vertices], float)
        T = np.array([tuple(t.vertices) for t in me.loop_triangles], np.int64)
        out.append((o.name, V, T))
    return out


def main():
    exp, ren = os.path.join(ROOT, "exports", "batch_c"), os.path.join(ROOT, "renders", "batch_c")
    fails, checked = [], 0
    with open(os.path.join(exp, "manifest.json")) as fh:
        manifest = {(e["asset_id"], e["lod"]): e for e in json.load(fh)["assets"]}
    for asset in R.ASSETS:
        aid, target = asset[0], asset[3]
        counts = []
        for lod in NAMES:
            path = os.path.join(exp, f"{aid}_{lod}.glb")
            if not os.path.exists(path):
                fails.append(f"missing {path}")
                continue
            r = audit.audit_meshes(load(path), target)
            checked += 1
            counts.append(r["triangles"])
            bad = [k for k in ("open_edges", "non_manifold_edges", "winding_errors", "degenerate", "inverted") if r[k]]
            if r["floating_groups"] != 1:
                bad.append("floating_parts")
            if r["origin_offset_studs"] > .01:
                bad.append("origin")
            if r["size_error_studs"] > .01:
                bad.append("size")
            if not r["passes_roblox_20k_cap"]:
                bad.append("20k_cap")
            lo, hi = BUDGET[lod]
            if not lo <= r["triangles"] <= hi:
                bad.append("lod_budget")
            if manifest.get((aid, lod), {}).get("triangles") != r["triangles"]:
                bad.append("manifest_mismatch")
            if bad:
                fails.append(f"{aid}_{lod}: {', '.join(bad)}")
        if len(counts) != 4 or not counts[0] < counts[1] < counts[2] < counts[3]:
            fails.append(f"{aid}: triangle counts not strictly increasing {counts}")
        png = os.path.join(ren, f"{aid}_4LOD_1080p.png")
        if not os.path.exists(png):
            fails.append(f"missing {png}")
        else:
            with open(png, "rb") as fh:
                head = fh.read(24)
            if struct.unpack(">II", head[16:24]) != (1920, 1080):
                fails.append(f"{png}: not 1920x1080")
    print(f"audited {checked} GLBs with {'Blender re-import' if bpy else 'built-in reader'}: {len(fails)} failure(s)")
    for f in fails:
        print("  FAIL", f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
