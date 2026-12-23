"""Blender 4.0+ exporter for Batch D.
  blender -b -P build_batch_d.py                      (everything)
  blender -b -P build_batch_d.py -- Veh_03 Lv01       (only matching asset IDs)
  blender -b -P build_batch_d.py -- --roblox-naming   (bones Root > HumanoidRootNode, per Roblox avatar docs)
Writes GLB (all) + FBX (staff), re-imports every file, writes manifest.json. Exit code 1 on any failed check."""
import bpy, os, sys, json, math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from hp_common import *

OUT=os.path.join(HERE,'exports','batch_d'); TEX=os.path.join(OUT,'_textures')

def write_textures():
    os.makedirs(TEX,exist_ok=True)
    for k,v in palette_textures().items():
        with open(os.path.join(TEX,f'hp_palette_{k}.png'),'wb') as f: f.write(v)

def clear(): bpy.ops.wm.read_factory_settings(use_empty=True)

def material():
    m=bpy.data.materials.new('HP_Palette'); m.use_nodes=True
    nt=m.node_tree; bsdf=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    def tex(kind,data=False):
        n=nt.nodes.new('ShaderNodeTexImage'); im=bpy.data.images.load(os.path.join(TEX,f'hp_palette_{kind}.png'))
        if data: im.colorspace_settings.name='Non-Color'
        im.pack(); n.image=im; n.interpolation='Closest'; return n
    nt.links.new(tex('base').outputs['Color'],bsdf.inputs['Base Color'])
    sep=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex('mr',True).outputs['Color'],sep.inputs[0])
    nt.links.new(sep.outputs['Green'],bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'],bsdf.inputs['Metallic'])
    nt.links.new(tex('emissive').outputs['Color'],bsdf.inputs['Emission Color' if 'Emission Color' in bsdf.inputs.keys() else 'Emission'])
    bsdf.inputs['Emission Strength'].default_value=1.0
    return m

def link(ob): bpy.context.scene.collection.objects.link(ob); return ob

def make_mesh(g,mat):
    me=bpy.data.meshes.new(g['name'])
    me.from_pydata([tuple(float(c)*STUD for c in v) for v in g['v']],[],g['t'])
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            u,v=g['uv'][me.loops[li].vertex_index]
            if hasattr(uv,'uv'): uv.uv[li].vector=(u,1-v)      # 3.5+ API
            else: uv.data[li].uv=(u,1-v)
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    if hasattr(me,'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(40))
    elif hasattr(me,'use_auto_smooth'): me.use_auto_smooth=True; me.auto_smooth_angle=math.radians(40)
    me.validate(); me.update()
    return link(bpy.data.objects.new(g['name'],me))

def make_armature(joints,roblox_naming):
    arm=bpy.data.armatures.new('Armature'); ob=link(bpy.data.objects.new('Armature',arm))
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(name,head,parent):
        b=arm.edit_bones.new(name); h=tuple(float(c)*STUD for c in head)
        b.head=h; b.tail=(h[0],h[1],h[2]+.3*STUD)          # all bones world-aligned, zero roll
        if parent is not None: b.parent=parent
        return b
    made={}
    for name,(head,par) in joints.items():
        if roblox_naming and name=='HumanoidRootPart':
            made[name]=bone('HumanoidRootNode',head,bone('Root',(0,0,0),None))
        else: made[name]=bone(name,head,made[par] if par else None)
    bpy.ops.object.mode_set(mode='OBJECT')
    return ob

def make_scene(asset_id,lod,roblox_naming=False):
    model=assemble(asset_id,lod); mat=material(); meshes=[]
    arm=make_armature(model['joints'],roblox_naming) if model['joints'] else None
    for g in mesh_groups(model):
        ob=make_mesh(g,mat); meshes.append(ob)
        if arm:
            vg={}
            for i,w in enumerate(g['w']):
                for bn,wt in w.items():
                    if bn not in vg: vg[bn]=ob.vertex_groups.new(name=bn)
                    vg[bn].add([i],float(wt),'REPLACE')
            mod=ob.modifiers.new('Armature','ARMATURE'); mod.object=arm; ob.parent=arm
    return model,meshes

def export(path):
    for o in bpy.context.scene.objects: o.select_set(True)
    if path.endswith('.glb'):
        bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,
                                  export_skins=True,export_animations=False)
    else:
        bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'ARMATURE','MESH'},
            apply_scale_options='FBX_SCALE_UNITS',add_leaf_bones=False,path_mode='COPY',embed_textures=True,
            axis_forward='-Z',axis_up='Y',bake_anim=False,mesh_smooth_type='FACE')

def reimport(path,staff):
    """Fresh scene, import the file, measure what is actually in it (studs)."""
    clear()
    if path.endswith('.glb'): bpy.ops.import_scene.gltf(filepath=path)
    else: bpy.ops.import_scene.fbx(filepath=path)
    bpy.context.view_layer.update()
    objs=list(bpy.context.scene.objects)
    shapes={pb.custom_shape for o in objs if o.type=='ARMATURE' for pb in o.pose.bones if pb.custom_shape}
    meshes=[o for o in objs if o.type=='MESH' and o not in shapes]
    res={'mesh_count':len(meshes),'bone_count':sum(len(o.data.bones) for o in objs if o.type=='ARMATURE'),
         'triangles':0,'max_mesh':0,'open_edges':0,'size':[0,0,0],'offset':[99,99,99]}
    allv=[]; feet=[]
    for o in meshes:
        V=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices],float)/STUD
        T=[]
        for p in o.data.polygons:
            vs=list(p.vertices); T+=[(vs[0],vs[i],vs[i+1]) for i in range(1,len(vs)-1)]
        res['triangles']+=len(T); res['max_mesh']=max(res['max_mesh'],len(T))
        res['open_edges']+=open_edges(V,T,4); allv.append(V)
        if 'Foot_Geo' in o.name: feet.append(V)
    if allv:
        V=np.concatenate(allv); res['size']=(V.max(0)-V.min(0)).round(3).tolist()
        ref=np.concatenate(feet) if staff and feet else V
        c=(ref.min(0)+ref.max(0))/2
        res['offset']=[round(float(c[0]),4),round(float(c[1]),4),round(float(V[:,2].min()),4)]
    return res

def main():
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    roblox='--roblox-naming' in argv; only=[a for a in argv if not a.startswith('--')]
    os.makedirs(OUT,exist_ok=True); write_textures()
    records=[]; failed=[]
    for aid,(fn,target,cat) in REGISTRY.items():
        if only and not any(k in aid for k in only): continue
        tris=[]
        for lod in LODS:
            clear(); model,_=make_scene(aid,lod,roblox)
            verts=sum(len(g['v']) for g in mesh_groups(model)); clusters=components(model['parts'])
            if slivers(model['parts']): failed.append((aid,lod,'source','zero_area',slivers(model['parts'])))
            files={'glb':f'{aid}_{lod}.glb'}
            if cat=='staff': files['fbx']=f'{aid}_{lod}.fbx'
            for f in files.values(): export(os.path.join(OUT,f))
            audit={k:reimport(os.path.join(OUT,f),cat=='staff') for k,f in files.items()}
            for kind,a in audit.items():
                checks={'open_edges':a['open_edges']==0,'under_20k':0<a['max_mesh']<20000,
                    'in_budget':BUDGET[lod][0]<=a['triangles']<=BUDGET[lod][1],
                    'size':all(abs(s-t)<.02 for s,t in zip(a['size'],target)),
                    'origin':all(abs(v)<.01 for v in a['offset']),'nothing_floating':clusters==1,
                    'bones':a['bone_count']==((17 if roblox else 16) if cat=='staff' else 0)}
                failed+=[(aid,lod,kind,k,a) for k,ok in checks.items() if not ok]
            g=audit['glb']; tris.append(g['triangles'])
            records.append({'asset_id':aid,'lod':lod,'glb_file':files['glb'],'fbx_file':files.get('fbx'),
                'triangles':g['triangles'],'vertices':verts,'mesh_count':g['mesh_count'],'bone_count':g['bone_count'],
                'size_studs':g['size'],'origin_offset_studs':g['offset'],'open_edges':g['open_edges'],
                'connected_clusters':clusters,'passes_roblox_20k_cap':0<g['max_mesh']<20000})
        if not all(a<b for a,b in zip(tris,tris[1:])): failed.append((aid,'*','*','lod_order',tris))
        print('BUILT',aid,tris,flush=True)
    with open(os.path.join(OUT,'manifest.json'),'w') as f:
        json.dump({'batch':'D','generator':'build_batch_d.py','units':'studs (1 stud = 0.28 m in the files)',
            'axes':'[W, D, H] in Blender axes','forward_axis':'all assets face Blender +Y = glTF/FBX -Z; character right = +X',
            'assets':records},f,indent=1)
    print(f'AUDIT: {len(records)} LODs, {len(failed)} failed checks')
    for x in failed[:40]: print('  FAIL',x[:4],x[4])
    if failed: sys.exit(1)

if __name__=='__main__': main()
