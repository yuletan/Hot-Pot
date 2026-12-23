# Imperial Hot Pot Tycoon: night-market world map (batch E)

## Run
    blender -b -P build_nightmarket_map.py   # 4 GLBs + audit + manifest (not yet run in real Blender)
    python build_nightmarket_map.py          # same without Blender (numpy only); made the shipped GLBs
    python render_map_1080p.py               # numpy, scipy, Pillow, g++; made the shipped PNGs

## Roblox Studio
1. Import one GLB per quality tier with the 3D Importer, scale unit = Meter.
   Check the avenue is 34 studs wide.
2. Check the pad marked 1 sits at (-41, 0, -64). If it is at (41, 0, 64), rotate the model 180 degrees about Y.
3. Set every map MeshPart to CanCollide = false, then create anchored invisible Parts from
   `collision_boxes` in world_manifest.json (the boundary walls there are optional).
4. `*_Glow_*` meshes: Material = Neon, colour from `roblox_hint` (clear TextureID if it looks flat).
5. The cliff terraces can be jumped from the canal. Add an invisible wall at X = +-111 if the
   runway and orbital lanes should stay out of reach.

## Notes
- Mesh names follow the brief, split by side (_W/_E, _N/_S) and by glow colour.
- `cashier_anchor_local` and `dine_here_anchor_local` are proposed values: check them against server code.
