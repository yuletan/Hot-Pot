"""Registry, palette, fitting and geometry audit. Pure Python + numpy (Blender ships numpy)."""
import struct, zlib
import numpy as np
from hp_geo import Builder
from hp_vehicles import VEHICLES
from hp_staff import STAFF, ACCESSORIES, joints

STUD=0.28
LODS=('VL','L','M','H')
BUDGET={'VL':(100,400),'L':(400,1200),'M':(1200,4200),'H':(4200,15000)}
REGISTRY={}
for _cat,_lst in (('vehicle',VEHICLES),('staff',STAFF),('accessory',ACCESSORIES)):
    for _id,_fn,_t in _lst: REGISTRY[_id]=(_fn,_t,_cat)

# name: (hex, roughness, metallic, emissive)
PALETTE=[('red','8B1E14',.3,0,0),('red_bright','B82A1C',.28,0,0),('red_deep','4E100A',.3,0,0),('cream','FFF8EE',.6,0,0),
 ('white','F7F9FC',.5,0,0),('gold','F5B841',.32,.85,0),('gold_glow','FFD873',.3,.4,.6),('gold_dark','C98F24',.38,.85,0),
 ('green','4EE44E',.5,0,0),('charcoal','1E1514',.75,0,0),('cyan','3FD8F5',.3,0,.8),('purple','7E3AF2',.45,0,0),
 ('navy','1F3B5C',.4,0,0),('orange','E06A28',.45,0,0),('silver','CBD4DE',.3,.8,0),('wood','9A5B2E',.7,0,0),
 ('wood_dark','6B3A1C',.7,0,0),('wood_light','BC7D47',.7,0,0),('bamboo','D9B36A',.65,0,0),('skin','F2C29A',.6,0,0),
 ('skin_shade','DFA57E',.6,0,0),('hair','2A1A14',.6,0,0),('glass','6FA8C8',.1,.3,0),('lamp','FFE7A8',.2,0,.9),
 ('tofu','F4EBD0',.7,0,0),('veg','3FA34D',.6,0,0),('purple_deep','4A1D96',.45,0,0),('jade','2FBF8F',.25,.1,0),
 ('blush','F08C80',.7,0,0),('crystal','A8ECFA',.05,.2,.35)]
PAL={p[0]:i for i,p in enumerate(PALETTE)}
def rgb(i): h=PALETTE[i][1]; return tuple(int(h[k:k+2],16) for k in (0,2,4))
def swatch_uv(name):                       # glTF convention: v=0 at the top
    i=PAL[name]; return ((i%8+.5)/8, (i//8+.5)/4)

def png_bytes(a):
    a=np.ascontiguousarray(a,np.uint8); h,w,c=a.shape
    raw=b''.join(b'\0'+a[y].tobytes() for y in range(h))
    ch=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2 if c==3 else 6,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b'')

def palette_textures():
    base=np.zeros((64,128,3),np.uint8); mr=base.copy(); em=base.copy()
    for i,(n,_,rough,metal,e) in enumerate(PALETTE):
        s=(slice(i//8*16,i//8*16+16),slice(i%8*16,i%8*16+16))
        base[s]=rgb(i); mr[s]=(255,int(rough*255),int(metal*255)); em[s]=[int(c*e) for c in rgb(i)]
    return {'base':png_bytes(base),'mr':png_bytes(mr),'emissive':png_bytes(em)}

def assemble(asset_id,lod):
    """Build one LOD, fit it to the target stud size and place the origin. Returns a dict."""
    fn,target,cat=REGISTRY[asset_id]
    b=Builder(LODS.index(lod)); fn(b)
    V=np.array([v for p in b.parts for v in p.v])
    lo,hi=V.min(0),V.max(0); stretch=np.array(target)/(hi-lo)
    if cat=='staff':
        feet=np.array([v for p in b.parts if p.bone in ('LeftFoot','RightFoot') for v in p.v])
        c=(feet.min(0)+feet.max(0))/2
        origin=np.array([c[0],c[1],lo[2]])
    else:
        origin=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
    for p in b.parts: p.v=[tuple((np.array(v)-origin)*stretch) for v in p.v]
    J=None
    if cat=='staff':
        J={n:(tuple((np.array(h)-origin)*stretch) if n!='HumanoidRootPart' else (0.0,0.0,float(h[2]*stretch[2])),par) for n,(h,par) in joints().items()}
    return {'id':asset_id,'lod':lod,'cat':cat,'target':target,'parts':b.parts,'joints':J,'stretch':stretch}

def mesh_groups(m):
    """Merge parts into export meshes: one per vehicle/accessory, 15 '<Bone>_Geo' for R15 staff."""
    order=list(m['joints'])[1:] if m['joints'] else [None]
    out=[]
    for key in order:
        g={'name':f"{key}_Geo" if key else f"{m['id']}_{m['lod']}",'bone':key,'v':[],'t':[],'uv':[],'w':[]}
        for p in m['parts']:
            if key is not None and p.bone!=key: continue
            off=len(g['v']); g['v']+=p.v; g['t']+=[(a+off,b+off,c+off) for a,b,c in p.t]
            g['uv']+=[swatch_uv(p.mat)]*len(p.v)
            if key: g['w']+=p.weights or [{p.bone:1.0}]*len(p.v)
        if g['t']: out.append(g)
    return out

# ---------------------------------------------------------------- audit
def open_edges(verts,tris,tol=5):
    idx={}; r=[idx.setdefault(tuple(round(float(c),tol) for c in v),len(idx)) for v in verts]
    E={}
    for a,b,c in tris:
        for x,y in ((r[a],r[b]),(r[b],r[c]),(r[c],r[a])):
            if x!=y:
                k=(x,y) if x<y else (y,x); E[k]=E.get(k,0)+1
    return sum(1 for v in E.values() if v==1)

def bad_shells(parts):
    """Parts that are not closed, consistently wound 2-manifolds."""
    bad=0
    for p in parts:
        D={}
        for a,b,c in p.t:
            for e in ((a,b),(b,c),(c,a)): D[e]=D.get(e,0)+1
        bad+=any(n!=1 or D.get((e[1],e[0]))!=1 for e,n in D.items())
    return bad

def slivers(parts):
    """Zero-area triangles (they produce invalid normals)."""
    total=0
    for p in parts:
        V=np.array(p.v); T=np.array(p.t)
        total+=int((np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)<1e-7).sum())
    return total

def _hits(E,T,eps=1e-7,count=False):
    total=0
    v0=T[:,0]; e1=T[:,1]-v0; e2=T[:,2]-v0
    for i in range(0,len(E),128):
        o=E[i:i+128,0][:,None,:]; d=E[i:i+128,1][:,None,:]-o
        p=np.cross(d,e2[None]); det=(p*e1[None]).sum(-1)
        ok=np.abs(det)>1e-10; inv=1/np.where(ok,det,1)
        s=o-v0[None]; u=(s*p).sum(-1)*inv; q=np.cross(s,e1[None])
        v=(d*q).sum(-1)*inv; t=(q*e2[None]).sum(-1)*inv
        h=ok&(u>=-eps)&(v>=-eps)&(u+v<=1+eps)&(t>=-eps)&(t<=1+eps)
        if count: total+=int(h.sum())
        elif h.any(): return 1
    return total

def components(parts):
    """Number of physically disconnected clusters (1 = nothing floats): surfaces must cross, touch or enclose."""
    V=[np.array(p.v) for p in parts]; T=[v[np.array(p.t)] for v,p in zip(V,parts)]
    E=[np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]) for t in T]
    lo=np.array([v.min(0) for v in V]); hi=np.array([v.max(0) for v in V])
    root=list(range(len(parts)))
    def find(i):
        while root[i]!=i: root[i]=root[root[i]]; i=root[i]
        return i
    near=lambda X,a,b,ax: X[((X.min(ax)<=b+1e-4)&(X.max(ax)>=a-1e-4)).all(-1)]
    ray=np.array([31.1,47.3,59.7])
    for i in range(len(parts)):
        for j in np.nonzero(((lo<=hi[i]+1e-4)&(hi>=lo[i]-1e-4)).all(1))[0]:
            if j<=i or find(i)==find(j): continue
            joined=False
            for a,b in ((i,j),(j,i)):
                e=near(E[a],lo[b],hi[b],1); t=near(T[b],lo[a],hi[a],1)
                if len(e) and len(t) and _hits(e,t): joined=True; break
                if _hits(np.array([[V[a][0],V[a][0]+ray]]),T[b],count=True)%2: joined=True; break
            if joined: root[find(i)]=find(j)
    return len({find(i) for i in range(len(parts))})
