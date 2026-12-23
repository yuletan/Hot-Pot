# Imperial Hot Pot Tycoon – Batch D

## In this package
- `exports/batch_d/` – 92 GLBs (23 assets x VL/L/M/H) + `manifest.json`
- `renders/batch_d_preview/` – 23 comparison sheets, 1920x1080 (software rasterizer, NOT Cycles)
- Python source. All geometry is procedural (`hp_vehicles.py`, `hp_staff.py`).

## Finish in Blender 4.0+ (not done yet)
These two scripts have NEVER been run in real Blender. Test one staff asset first:

    blender -b -P build_batch_d.py -- Lv01
    blender -b -P render_lod_sheets.py -- Lv01

Then run both without a filter:

    blender -b -P build_batch_d.py        # GLB (overwrites these) + 16 FBX, re-import audit, new manifest
    blender -b -P render_lod_sheets.py    # 23 Cycles sheets in renders/batch_d/

A filtered build writes a manifest listing only the filtered assets.

## Without Blender (needs numpy)
    python3 preview_without_blender.py
    python3 audit_geometry.py

## Notes
- Vehicles/accessories: one mesh, one material, small palette texture. Staff: 15 `<Bone>_Geo` meshes.
- Roblox import: check the size (rookie = 5.4 studs tall) and set the importer's scale unit to suit.
- Bones use `HumanoidRootPart`; `--roblox-naming` gives `Root > HumanoidRootNode`. Animations untested in Studio.
- Everything faces Blender +Y (= -Z in glTF); character's right is +X.
- VL wheels are one 8-segment drum per axle.
- Exact stud sizes come from per-axis fitting, up to about 13% on one axis.
- `fbx_file` is null in the current manifest until the Blender build runs.
