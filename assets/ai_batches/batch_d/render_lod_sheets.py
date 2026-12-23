"""Cycles 1920x1080 sheets:  blender -b -P render_lod_sheets.py [-- [--samples 64] [asset filter ...]]"""
import bpy, os, sys, struct
import numpy as np
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from hp_common import *
from hp_sheet import TW,TH,camera,frame,backdrop,compose
from build_batch_d import make_scene,clear,write_textures,link

REN=os.path.join(HERE,'renders','batch_d'); TMP=os.path.join(REN,'_tile.png')

def aim(ob,direction): ob.rotation_euler=Vector([float(v) for v in direction]).to_track_quat('Z','Y').to_euler()

def stage(cat,aid,centre,width,samples):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True
    sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=TW,TH,100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    r,u,c=camera(cat,aid)
    cd=bpy.data.cameras.new('cam'); cd.type='ORTHO'; cd.ortho_scale=width*STUD; cd.clip_end=1000
    cam=link(bpy.data.objects.new('cam',cd))
    cam.location=[float(centre[i]*STUD+c[i]*80) for i in range(3)]; aim(cam,c); sc.camera=cam
    for name,d,energy in (('key',(.35,.55,.75),2.4),('fill',(-.8,.25,.35),.8),('rim',(.2,-.8,.5),1.0)):
        ld=bpy.data.lights.new(name,'SUN'); ld.energy=energy; ld.angle=.25
        aim(link(bpy.data.objects.new(name,ld)),d)
    w=bpy.data.worlds.new('w'); w.use_nodes=True; sc.world=w
    bg=w.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(.8,.76,.7,1); bg.inputs['Strength'].default_value=.55
    me=bpy.data.meshes.new('floor'); s=200.0
    me.from_pydata([(-s,-s,-.002),(s,-s,-.002),(s,s,-.002),(-s,s,-.002)],[],[(0,1,2,3)])
    link(bpy.data.objects.new('floor',me)).is_shadow_catcher=True

def shoot():
    sc=bpy.context.scene; sc.render.filepath=TMP
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(TMP)
    a=np.zeros(TW*TH*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    a=a.reshape(TH,TW,4)[::-1]
    return a[...,:3]*255*a[...,3:]+backdrop()*(1-a[...,3:])

def wire_overlay(meshes,width):
    m=bpy.data.materials.new('wire'); m.use_nodes=True; nt=m.node_tree
    em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(.07,.004,.002,1)
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); nt.links.new(em.outputs[0],out.inputs['Surface'])
    for o in meshes:
        w=o.copy(); w.data=o.data.copy(); link(w)
        w.modifiers.clear(); w.data.materials.clear(); w.data.materials.append(m)
        mod=w.modifiers.new('wire','WIREFRAME'); mod.thickness=width*STUD*.0015; mod.use_replace=True; mod.use_even_offset=False
        w.visible_shadow=False

def main():
    argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    samples=64
    if '--samples' in argv:
        i=argv.index('--samples'); samples=int(argv[i+1]); del argv[i:i+2]
    os.makedirs(REN,exist_ok=True); write_textures(); bad=[]
    for aid,(fn,target,cat) in REGISTRY.items():
        if argv and not any(k in aid for k in argv): continue
        allv=np.concatenate([p.v for p in assemble(aid,'H')['parts']])
        centre,width=frame(allv,cat,aid); top=[]; bot=[]; tris=[]
        for lod in LODS:
            clear(); model,meshes=make_scene(aid,lod)
            stage(cat,aid,centre,width,samples)
            top.append(shoot()); wire_overlay(meshes,width); bot.append(shoot())
            tris.append(sum(len(p.t) for p in model['parts']))
        path=os.path.join(REN,f'{aid}_4LOD_1080p.png')
        compose(path,aid,target,tris,top,bot,'Blender Cycles')
        with open(path,'rb') as f: f.seek(16); dims=struct.unpack('>II',f.read(8))
        if dims!=(1920,1080): bad.append((aid,dims))
        print('RENDERED',aid,dims,flush=True)
    if os.path.exists(TMP): os.remove(TMP)
    if bad: print('BAD SIZE',bad); sys.exit(1)

if __name__=='__main__': main()
