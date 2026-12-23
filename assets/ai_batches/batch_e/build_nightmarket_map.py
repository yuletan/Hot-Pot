"""Build the 4 LOD world GLBs + world_manifest.json.

Blender:   blender -b -P build_nightmarket_map.py      (bpy export path)
No Blender: python build_nightmarket_map.py            (built-in GLB writer, numpy only)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import nm_world
from nm_core import STUD
from nm_glb import write_glb, MATS
import audit_map

try:
    import bpy
except ImportError:
    bpy = None

TIERS = ['VL', 'L', 'M', 'H']
ATLAS = os.path.join(HERE, 'assets', 'nm_atlas.png')
OUT = os.path.join(HERE, 'exports', 'batch_e')


def blender_material(kind, image):
    mat = bpy.data.materials.new(MATS[kind])
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = image
    links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.15 if kind == 'water' else 0.85
    if kind == 'glow':
        key = 'Emission Color' if 'Emission Color' in bsdf.inputs.keys() else 'Emission'
        links.new(tex.outputs['Color'], bsdf.inputs[key])
        bsdf.inputs['Emission Strength'].default_value = 1.0
    return mat


def export_blender(meshes, path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    image = bpy.data.images.load(ATLAS)
    image.pack()
    mats = {k: blender_material(k, image) for k in MATS}
    for m in meshes:
        V, F, UV = m.arrays()
        # Roblox (x, y, z) studs -> Blender Z-up (x, -z, y) metres
        co = [(float(x) * STUD, float(-z) * STUD, float(y) * STUD) for x, y, z in V]
        me = bpy.data.meshes.new(m.name)
        me.from_pydata(co, [], F.tolist())
        layer = me.uv_layers.new(name='UVMap')
        uv = UV.reshape(-1, 2).copy()
        uv[:, 1] = 1.0 - uv[:, 1]
        layer.uv.foreach_set('vector', uv.astype('float32').ravel())
        me.materials.append(mats[m.material])
        me.update()
        bpy.context.scene.collection.objects.link(bpy.data.objects.new(m.name, me))
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True,
                              export_apply=True, export_materials='EXPORT')


def main():
    os.makedirs(OUT, exist_ok=True)
    png = open(ATLAS, 'rb').read()
    glow = {}
    for level, tier in enumerate(TIERS):
        meshes = nm_world.build(level)
        path = os.path.join(OUT, 'Map_NightMarket_%s.glb' % tier)
        if bpy:
            export_blender(meshes, path)
        else:
            write_glb(path, meshes, png)
        glow.update({m.name: m.glow for m in meshes if m.glow})
        print('exported', path)
    ok = audit_map.run(OUT, glow, 'blender ' + bpy.app.version_string if bpy else 'built-in numpy GLB writer (no Blender)')
    if not ok:
        sys.exit(1)


if __name__ == '__main__':
    main()
