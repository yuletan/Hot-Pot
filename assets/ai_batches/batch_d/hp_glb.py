"""Minimal GLB 2.0 writer/reader (static meshes + R15 skins) used when Blender is not available."""
import json, struct, math
import numpy as np
from hp_common import STUD, palette_textures

def y_up(p): p=np.asarray(p,float); return np.stack([p[...,0],p[...,2],-p[...,1]],-1)

def corner_normals(V,T,angle=40):
    V=np.asarray(V,float); T=np.asarray(T)
    fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    un=fn/np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-12)
    adj=[[] for _ in range(len(V))]
    for f,t in enumerate(T):
        for v in t: adj[v].append(f)
    lim=math.cos(math.radians(angle)); out=np.zeros((len(T),3,3))
    for f,t in enumerate(T):
        for k,v in enumerate(t):
            a=adj[v]; n=fn[a][un[a]@un[f]>lim].sum(0); l=np.linalg.norm(n)
            out[f,k]=n/l if l>1e-12 else un[f]
    return out

def split_vertices(g):
    N=corner_normals(g['v'],g['t']); key={}; src=[]; nrm=[]; idx=[]
    for f,t in enumerate(g['t']):
        for k,v in enumerate(t):
            h=(v,*np.round(N[f,k],3))
            j=key.get(h)
            if j is None: j=key[h]=len(src); src.append(v); nrm.append(N[f,k])
            idx.append(j)
    return src,np.array(nrm),idx

def write_glb(path,model,groups):
    blob=bytearray(); views=[]; acc=[]
    def view(data,target=None):
        while len(blob)%4: blob.append(0)
        v={'buffer':0,'byteOffset':len(blob),'byteLength':len(data)}
        if target: v['target']=target
        blob.extend(data); views.append(v); return len(views)-1
    def accessor(arr,ctype,kind,target=None,minmax=False):
        a={'bufferView':view(arr.tobytes(),target),'componentType':ctype,'count':len(arr),'type':kind}
        if minmax: a['min']=arr.min(0).tolist(); a['max']=arr.max(0).tolist()
        acc.append(a); return len(acc)-1
    tx=palette_textures()
    images=[{'bufferView':view(tx[k]),'mimeType':'image/png','name':f'hp_palette_{k}'} for k in ('base','mr','emissive')]
    gj={'asset':{'version':'2.0','generator':'hp_glb (Imperial Hot Pot Batch D)'},'scene':0,'images':images,
        'samplers':[{'magFilter':9728,'minFilter':9728,'wrapS':33071,'wrapT':33071}],
        'textures':[{'source':i,'sampler':0} for i in range(3)],
        'materials':[{'name':'HP_Palette','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':1}},
                      'emissiveTexture':{'index':2},'emissiveFactor':[1,1,1]}],
        'nodes':[],'meshes':[],'scenes':[{'nodes':[]}]}
    J=model['joints']; roots=gj['scenes'][0]['nodes']
    if J:
        names=list(J); ni={}
        for n in names:
            h,par=J[n]; base=np.array(J[par][0]) if par else 0
            ni[n]=len(gj['nodes'])
            gj['nodes'].append({'name':n,'translation':(y_up(np.array(h)-base)*STUD).tolist()})
            if par: gj['nodes'][ni[par]].setdefault('children',[]).append(ni[n])
        ibm=np.array([np.eye(4) for _ in names],np.float32)
        for i,n in enumerate(names): ibm[i,3,:3]=-y_up(J[n][0])*STUD          # column-major
        gj['skins']=[{'name':'R15','joints':[ni[n] for n in names],'skeleton':ni[names[0]],
                      'inverseBindMatrices':accessor(ibm.reshape(len(names),16),5126,'MAT4')}]
        arm=len(gj['nodes']); gj['nodes'].append({'name':'Armature','children':[ni[names[0]]]}); roots.append(arm)
    for g in groups:
        src,nrm,idx=split_vertices(g)
        pos=(y_up(np.array(g['v'])[src])*STUD).astype(np.float32)
        attr={'POSITION':accessor(pos,5126,'VEC3',34962,True),
              'NORMAL':accessor(y_up(nrm).astype(np.float32),5126,'VEC3',34962),
              'TEXCOORD_0':accessor(np.array(g['uv'],np.float32)[src],5126,'VEC2',34962)}
        if J:
            names=list(J); jt=np.zeros((len(src),4),np.uint8); wt=np.zeros((len(src),4),np.float32)
            for i,v in enumerate(src):
                for k,(bn,w) in enumerate(list(g['w'][v].items())[:4]): jt[i,k]=names.index(bn); wt[i,k]=w
            wt/=wt.sum(1,keepdims=True)
            attr['JOINTS_0']=accessor(jt,5121,'VEC4',34962); attr['WEIGHTS_0']=accessor(wt,5126,'VEC4',34962)
        big=len(src)>65535
        ind=accessor(np.array(idx,np.uint32 if big else np.uint16),5125 if big else 5123,'SCALAR',34963)
        gj['meshes'].append({'name':g['name'],'primitives':[{'attributes':attr,'indices':ind,'material':0}]})
        node={'name':g['name'],'mesh':len(gj['meshes'])-1}
        if J: node['skin']=0
        roots.append(len(gj['nodes'])); gj['nodes'].append(node)
    while len(blob)%4: blob.append(0)
    gj.update(bufferViews=views,accessors=acc,buffers=[{'byteLength':len(blob)}])
    js=json.dumps(gj,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<III',0x46546C67,2,28+len(js)+len(blob)))
        f.write(struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(blob),0x004E4942)+bytes(blob))

def read_glb(path):
    """Re-read from disk: per-mesh positions (studs, Blender axes), triangles, weights."""
    d=open(path,'rb').read(); magic,ver,total=struct.unpack_from('<III',d,0)
    assert magic==0x46546C67 and ver==2 and total==len(d)
    jl=struct.unpack_from('<I',d,12)[0]; gj=json.loads(d[20:20+jl]); bin0=28+jl
    def get(i):
        a=gj['accessors'][i]; v=gj['bufferViews'][a['bufferView']]
        dt={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32}[a['componentType']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        return np.frombuffer(d,dt,a['count']*n,bin0+v['byteOffset']).reshape(a['count'],n)
    meshes=[]
    for m in gj['meshes']:
        pr=m['primitives'][0]; at=pr['attributes']
        p=get(at['POSITION']).astype(float)/STUD
        mm={'name':m['name'],'v':np.stack([p[:,0],-p[:,2],p[:,1]],1),'t':get(pr['indices']).reshape(-1,3).astype(int)}
        if 'WEIGHTS_0' in at:
            mm['wsum']=get(at['WEIGHTS_0']).sum(1); mm['jmax']=int(get(at['JOINTS_0']).max())
        meshes.append(mm)
    bones=len(gj['skins'][0]['joints']) if 'skins' in gj else 0
    return meshes,bones
