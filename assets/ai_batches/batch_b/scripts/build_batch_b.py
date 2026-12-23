"""Build all Batch B assets: 20 x 4 LOD GLBs.
  blender --background --python scripts/build_batch_b.py -- [AssetID ...]
  python scripts/build_batch_b.py [AssetID ...]          (bpy module)"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import hpkit, assets_tables_seats as A, assets_stations as B

OUT = HERE.parent / "exports" / "batch_b"
LODS = ("VL", "L", "M", "H")
BANDS = {"VL": (80, 350), "L": (350, 1100), "M": (1100, 3800), "H": (3800, 14000)}
ASSETS = {
    "Table_StarterSquare": (5.2, 5.2, 3.0), "Table_BoothRect": (4.2, 5.8, 3.0), "Table_VIPRound": (7.2, 7.2, 3.1),
    "Table_LazySusanBanquet": (11.5, 11.5, 3.4), "Table_RooftopGardenStone": (6.8, 6.8, 3.0),
    "Seat_StarterStool": (1.9, 1.9, 2.0), "Seat_LacquerDiningChair": (2.2, 2.3, 3.8),
    "Seat_RedVelvetBoothBench": (6.2, 2.8, 4.6), "Seat_VIPVelvetChair": (2.5, 2.6, 4.4),
    "Seat_BanquetDragonChair": (2.7, 2.8, 4.8), "Station_CashierCounter": (7.6, 3.4, 4.6),
    "Station_KitchenPassRange": (9.2, 4.0, 9.2), "Station_DIYSauceBar": (8.2, 3.8, 7.6),
    "Station_WaitingLoungeBench": (7.2, 2.8, 3.4), "Station_WaitingSnackCart": (4.4, 2.6, 4.4),
    "Station_NailSalonDesk": (5.8, 3.2, 4.8), "Station_TeaLoungeSet": (5.6, 4.0, 2.0),
    "Station_BianLianStage": (13.5, 8.5, 11.0), "Station_IntakeConveyor": (10.5, 3.4, 5.2),
    "Station_RobotChargingDock": (4.2, 3.6, 4.5),
}

def build(asset, lod_i):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit = hpkit.Kit(lod_i)
    getattr(A, asset, getattr(B, asset, None))(kit)
    objs, fit = hpkit.realise(kit, f"{asset}_{LODS[lod_i]}", ASSETS[asset])
    tris = sum(len(o.data.polygons) for o in objs)
    bpy.ops.export_scene.gltf(filepath=str(OUT / f"{asset}_{LODS[lod_i]}.glb"), export_format='GLB',
                              export_yup=True, export_apply=True, export_materials='EXPORT')
    return tris, fit, len(objs)

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    argv = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ([] if "--background" in sys.argv else sys.argv[1:])
    for asset in (argv or ASSETS):
        row = []
        for i, lod in enumerate(LODS):
            tris, fit, meshes = build(asset, i)
            lo, hi = BANDS[lod]
            worst = max(fit, key=lambda f: abs(f-1))
            row.append(f"{lod}={tris}{'' if lo <= tris <= hi else '!'}({worst:.3f},{meshes})")
        print("RESULT", asset, *row, flush=True)
