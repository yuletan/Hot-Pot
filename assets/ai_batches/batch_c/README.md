# Imperial Hot Pot Tycoon - Batch C

## Contents
- `exports/batch_c/` - 72 GLBs + `manifest.json`
- `renders/batch_c/` - 18 sheets, 1920x1080. **Preview renderer (custom CPU ray tracer), not Cycles.**
- `hpcore/` - geometry code (no bpy dependency)
- `build_batch_c.py`, `render_lod_sheets.py`, `audit_batch_c.py` - Blender 4.0+
- `build_standalone.py`, `preview/` - the no-Blender path used to make these files

## Run in Blender
    blender -b -P build_batch_c.py        # re-export the GLBs through Blender
    blender -b -P render_lod_sheets.py    # Cycles sheets (overwrites the preview PNGs)
    blender -b -P audit_batch_c.py

## Run without Blender (numpy; Pillow and gcc for sheets)
    python3 build_standalone.py
    python3 audit_batch_c.py
    gcc -O3 -ffast-math -shared -fPIC preview/rt.c -o preview/rt.so -lm
    python3 preview/render_preview.py

## Tested / not tested
- Tested: the standalone build, the GLB audit (built-in reader), the preview renderer.
- NOT tested: the three Blender scripts (syntax-checked only), import into Roblox Studio.

## Roblox import
- Each asset has one `_Body` mesh coloured by a small embedded palette texture, plus separate `_Glow_*` meshes.
- GLB units are metres (1 stud = 0.28 m). Check an imported Size against `size_studs` in the manifest.
  Studio shows Size as (W, H, D).
- Fronts face Blender -Y (glTF +Z). Rotate 180 degrees if a model faces away.
- Select the imported models, then run this in the command bar to set up the glow parts
  (skip `Mala` if Neon broth looks too bright):

```lua
local colors = {Gold="FFD873", Cyan="3FD8F5", NeonGreen="4EE44E", Eye="5CFFD0", Flame="FF9D2E", Mala="C82012"}
for _, root in game:GetService("Selection"):Get() do
	local list = root:GetDescendants()
	table.insert(list, root)
	for _, p in list do
		local key = p:IsA("MeshPart") and p.Name:match("_Glow_(%a+)")
		if key and colors[key] then
			p.Material = Enum.Material.Neon
			p.Color = Color3.fromHex(colors[key])
		end
	end
end
```

## Departures from the spec
- Exact stud sizes come from a final per-axis fit (`fit_scale` in the manifest).
- Some small parts use fewer segments than the tier targets, to stay inside triangle budgets.
- Lower tiers drop some garnish and trim for the same reason.
- Colours use a shared palette texture rather than one material per colour.
