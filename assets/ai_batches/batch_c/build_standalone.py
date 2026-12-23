"""Build every GLB + manifest.json with plain Python (numpy only, no Blender).
usage: build_standalone.py [asset-id-prefix ...]   (a partial run merges into the existing manifest)"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from hpcore import registry as R, glb, audit  # noqa: E402
from hpcore.lod import NAMES, BUDGET  # noqa: E402

OUT = os.path.join(ROOT, "exports", "batch_c")


def main(want):
    os.makedirs(OUT, exist_ok=True)
    mpath = os.path.join(OUT, "manifest.json")
    entries = {}
    if os.path.exists(mpath):
        entries = {(e["asset_id"], e["lod"]): e for e in json.load(open(mpath))["assets"]}
    for asset in R.ASSETS:
        aid = asset[0]
        if want and not any(aid.startswith(s) for s in want):
            continue
        counts = []
        for lod in NAMES:
            meshes, info = R.build(aid, lod)
            fname = f"{aid}_{lod}.glb"
            glb.write_glb(os.path.join(OUT, fname), meshes, f"{aid}_{lod}")
            r = audit.audit_meshes(glb.read_glb(os.path.join(OUT, fname)), info["target"])
            entries[(aid, lod)] = dict(asset_id=aid, lod=lod, file=fname, **r, fit_scale=info["fit_scale"])
            lo, hi = BUDGET[lod]
            flags = {k: r[k] for k in ("open_edges", "non_manifold_edges", "winding_errors", "degenerate", "inverted") if r[k]}
            if r["floating_groups"] != 1:
                flags["floating_groups"] = r["floating_groups"]
            if not lo <= r["triangles"] <= hi:
                flags["budget"] = (lo, hi)
            counts.append(r["triangles"])
            print(f"{aid:28s} {lod:2s} {r['triangles']:6d} meshes={r['mesh_count']} fit={info['fit_scale']} {flags or 'OK'}", flush=True)
        if not counts == sorted(set(counts)):
            print("  !! not strictly increasing", aid, counts)
    order = [(a[0], n) for a in R.ASSETS for n in NAMES]
    json.dump(dict(batch="C", stud_m=R.STUD, generator="build_standalone.py",
                   assets=[entries[k] for k in order if k in entries]), open(mpath, "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
