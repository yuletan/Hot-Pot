IMPERIAL HOT POT TYCOON - BATCH A (22 assets x 4 LODs)

FOLDERS
  exports/batch_a/   88 GLB files + manifest.json
  renders/batch_a/   VL | L | M | H comparison sheets (solid + wireframe)
  *.py               source scripts (Blender 4.2 / bpy 4.2)
  audit_report.txt   automated checks on the exported GLBs

REBUILD
  blender -b --python build_batch_a.py
  python render_lod_sheets.py           (needs bpy + pillow)
  python audit_batch_a.py

IMPORT INTO ROBLOX STUDIO (not yet tested in Studio)
  - Files are in metres (1 stud = 0.28 m): set the importer's file units to Meters.
  - Every model uses one shared palette texture, so it should arrive as a single
    coloured MeshPart. Check that colours and glow come through.
  - Elev_ShaftTower has a second mesh, "..._Glass": set its Transparency (~0.7).
  - Fronts face -Y in Blender (+Z in glTF). Rotate 180 degrees if one faces away.

GOOD TO KNOW
  - Arch_GrandStaircase climbs a true 14 studs; with banisters it is about 17.8 tall.
  - A final per-axis fit (about 3% at most) makes sizes match the table exactly.
  - Each model is one mesh object made of overlapping closed parts, not a boolean union.
  - Two stone greys were added to the palette (#A89D90, #6F655C).
