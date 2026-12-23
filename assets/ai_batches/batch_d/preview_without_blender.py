"""Builds all GLBs + manifest.json + preview sheets with no Blender (numpy only).
The sheets are software-rasterised previews; render_lod_sheets.py makes the real Cycles ones."""
import os, sys, json, math
import numpy as np
from hp_common import *
from hp_glb import write_glb, read_glb, corner_normals
from hp_sheet import TW,TH,camera,frame,backdrop,compose

HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,'exports','batch_d'); REN=os.path.join(HERE,'renders','batch_d_preview')
SS=2

def raster(model,groups,centre,width):
    r,u,c=camera(model['cat'],model['id']); W,H=TW*SS,TH*SS; s=W/width
    col=np.zeros((H,W,3)); z=np.full((H,W),-1e9); edges=[]; pts=[]
    L1=np.array([.35,.55,.75]); L1/=np.linalg.norm(L1); L2=np.array([-.8,.25,.3]); L2/=np.linalg.norm(L2)
    Hv=L1+c; Hv/=np.linalg.norm(Hv)
    by_uv={swatch_uv(p[0]):i for i,p in enumerate(PALETTE)}
    for g in groups:
        V=np.array(g['v']); T=np.array(g['t']); N=corner_normals(V,T)
        d=V-centre
        P=np.stack([W/2+(d@r)*s, H/2-(d@u)*s, d@c],1); pts.append(P)
        mats=[by_uv[g['uv'][t[0]]] for t in T]
        for f,t in enumerate(T):
            a,b,cc=P[t]
            den=(b[1]-cc[1])*(a[0]-cc[0])+(cc[0]-b[0])*(a[1]-cc[1])
            if abs(den)<1e-9: continue
            x0,x1=max(int(min(a[0],b[0],cc[0])),0),min(int(max(a[0],b[0],cc[0]))+1,W-1)
            y0,y1=max(int(min(a[1],b[1],cc[1])),0),min(int(max(a[1],b[1],cc[1]))+1,H-1)
            if x1<x0 or y1<y0: continue
            xs=np.arange(x0,x1+1)+.5; ys=(np.arange(y0,y1+1)+.5)[:,None]
            l0=((b[1]-cc[1])*(xs-cc[0])+(cc[0]-b[0])*(ys-cc[1]))/den
            l1=((cc[1]-a[1])*(xs-cc[0])+(a[0]-cc[0])*(ys-cc[1]))/den
            l2=1-l0-l1
            zz=l0*a[2]+l1*b[2]+l2*cc[2]
            sub=z[y0:y1+1,x0:x1+1]
            m=(l0>=-1e-4)&(l1>=-1e-4)&(l2>=-1e-4)&(zz>sub)
            if not m.any(): continue
            sub[m]=zz[m]
            i=mats[f]; _,_,rough,metal,em=PALETTE[i]; base=np.array(rgb(i),float)
            n=l0[m][:,None]*N[f,0]+l1[m][:,None]*N[f,1]+l2[m][:,None]*N[f,2]
            n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
            lum=.46+.52*np.clip(n@L1,0,None)+.16*np.clip(n@L2,0,None)+.10*n[:,2]
            spec=np.clip(n@Hv,0,None)**(60*(1-rough)+4)*(70+140*metal)*(1-rough)
            px=base*lum[:,None]+spec[:,None]
            if em: px=px*(1-em)+np.minimum(base*1.12+14,255)*em
            col[y0:y1+1,x0:x1+1][m]=px
        E=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
        edges.append(P[E])
    # soft ground shadow from the footprint
    foot=[]
    for g in groups:
        V=np.array(g['v']).copy(); V[:,2]=0; d=V-centre
        foot.append(np.stack([W/2+(d@r)*s,H/2-(d@u)*s],1))
    F=np.concatenate(foot)
    F=sorted(set(map(tuple,np.round(F,1))))
    def half(seq):
        h=[]
        for p in seq:
            while len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=0: h.pop()
            h.append(p)
        return h[:-1]
    hull=half(F)+half(F[::-1])
    yy,xx=np.mgrid[0:H,0:W]; inside=np.ones((H,W),bool)
    for a,b in zip(hull,hull[1:]+hull[:1]): inside&=(b[0]-a[0])*(yy-a[1])-(b[1]-a[1])*(xx-a[0])>=0
    sh=inside.astype(float); k=18*SS
    for ax in (0,1,0,1):
        pad=np.cumsum(np.pad(sh,[(k+1,k) if i==ax else (0,0) for i in range(2)]),axis=ax)
        sh=(np.take(pad,range(2*k+1,pad.shape[ax]),ax)-np.take(pad,range(0,pad.shape[ax]-2*k-1),ax))/(2*k+1)
    bg=np.repeat(np.repeat(backdrop(),SS,0),SS,1)*(1-.3*sh[...,None])
    mask=z>-1e8
    lit=np.where(mask[...,None],np.clip(col,0,255),bg)
    # wireframe: faded shading with depth-tested edges
    wire=np.where(mask[...,None],lit*.42+255*.58,bg)
    zmin=np.where(mask,z,-1e9)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)): zmin=np.minimum(zmin,np.roll(z,(dy,dx),(0,1)))
    E=np.concatenate(edges); n=(np.abs(E[:,1,:2]-E[:,0,:2]).max(1)*1.2).astype(int)+2
    i=np.repeat(np.arange(len(E)),n)
    t=(np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n))/np.repeat(n-1,n)
    q=E[i,0]+(E[i,1]-E[i,0])*t[:,None]
    x=np.clip(q[:,0].astype(int),0,W-1); y=np.clip(q[:,1].astype(int),0,H-1)
    vis=q[:,2]>=zmin[y,x]-.04
    wire[y[vis],x[vis]]=(96,22,16)
    down=lambda a:(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4
    return down(lit),down(wire)

def main(only):
    os.makedirs(OUT,exist_ok=True); os.makedirs(REN,exist_ok=True)
    records=[]; problems=[]
    for aid,(fn,target,cat) in REGISTRY.items():
        if only and not any(k in aid for k in only): continue
        models={lv:assemble(aid,lv) for lv in LODS}
        allv=np.concatenate([p.v for p in models['H']['parts']])
        centre,width=frame(allv,cat,aid)
        tops=[]; bots=[]; tris=[]
        for lv in LODS:
            m=models[lv]; groups=mesh_groups(m)
            name=f"{aid}_{lv}.glb"; path=os.path.join(OUT,name)
            write_glb(path,m,groups)
            # ---- audit the file that was actually written
            meshes,bones=read_glb(path)
            V=np.concatenate([x['v'] for x in meshes]); per=[len(x['t']) for x in meshes]; n=sum(per)
            size=V.max(0)-V.min(0); oe=sum(open_edges(x['v'],x['t'],4) for x in meshes)
            if cat=='staff':
                feet=np.concatenate([x['v'] for x in meshes if x['name'] in ('LeftFoot_Geo','RightFoot_Geo')])
                off=[*((feet.min(0)+feet.max(0))/2)[:2],V[:,2].min()]
            else: off=[*((V.min(0)+V.max(0))/2)[:2],V[:,2].min()]
            comp=components(m['parts']); bad=bad_shells(m['parts'])
            checks={'open_edges':oe==0,'under_20k':max(per)<20000,'in_budget':BUDGET[lv][0]<=n<=BUDGET[lv][1],
                    'size':bool(np.all(np.abs(size-target)<.01)),'origin':bool(np.all(np.abs(off)<.01)),
                    'nothing_floating':comp==1,'closed_shells':bad==0,'no_zero_area':slivers(m['parts'])==0,
                    'weights':all(np.allclose(x['wsum'],1,atol=1e-4) and x['jmax']<bones for x in meshes if 'wsum' in x)}
            problems+=[(aid,lv,k) for k,v in checks.items() if not v]
            records.append({'asset_id':aid,'lod':lv,'glb_file':name,'fbx_file':None,'triangles':n,
                'vertices':sum(len(g['v']) for g in groups),'mesh_count':len(meshes),'bone_count':bones,
                'size_studs':[round(float(v),3) for v in size],'origin_offset_studs':[round(float(v),4)+0.0 for v in off],
                'open_edges':int(oe),'connected_clusters':comp,'max_triangles_in_one_mesh':max(per),
                'passes_roblox_20k_cap':max(per)<20000})
            lit,wire=raster(m,groups,centre,width); tops.append(lit); bots.append(wire); tris.append(n)
        if not all(a<b for a,b in zip(tris,tris[1:])): problems.append((aid,'*','lod_order'))
        compose(os.path.join(REN,f"{aid}_4LOD_1080p.png"),aid,target,tris,tops,bots,'PREVIEW: software rasterizer, not Cycles')
        print(aid,tris,flush=True)
    json.dump({'batch':'D','generator':'preview_without_blender.py (FBX files need build_batch_d.py in Blender)',
               'units':'studs (1 stud = 0.28 m in the files)','axes':'sizes and offsets are [W, D, H] with Blender axes: +Y forward, +Z up',
               'forward_axis':'all assets, staff included, face Blender +Y = glTF -Z (Roblox forward); character right = +X',
               'assets':records},open(os.path.join(OUT,'manifest.json'),'w'),indent=1)
    print('records',len(records),'problems',len(problems),problems[:20])
    return 1 if problems else 0

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
