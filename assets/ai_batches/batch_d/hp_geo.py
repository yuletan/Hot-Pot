"""Pure-Python watertight solid primitives (units: Roblox studs, Blender axes: +Y forward, +Z up)."""
import math

def add(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def mul(a,s): return (a[0]*s,a[1]*s,a[2]*s)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):
    l=math.sqrt(dot(a,a)) or 1.0
    return (a[0]/l,a[1]/l,a[2]/l)

class Part:
    def __init__(self,v,t,mat):
        self.v,self.t,self.mat=v,t,mat
        self.bone=None; self.weights=None          # weights: list of {bone: w} per vertex
    def rotate(self,axis,deg,c=(0,0,0)):
        a=math.radians(deg); cs,sn=math.cos(a),math.sin(a)
        i,j={'x':(1,2),'y':(2,0),'z':(0,1)}[axis]
        out=[]
        for p in self.v:
            q=list(p); u=p[i]-c[i]; w=p[j]-c[j]
            q[i]=c[i]+u*cs-w*sn; q[j]=c[j]+u*sn+w*cs
            out.append(tuple(q))
        self.v=out; return self

def finish(V,T,mat):
    """Weld coincident vertices, drop degenerate triangles, orient outward."""
    idx={}; nv=[]; remap=[]
    for p in V:
        k=(round(p[0],5),round(p[1],5),round(p[2],5))
        j=idx.get(k)
        if j is None:
            j=idx[k]=len(nv); nv.append((float(p[0]),float(p[1]),float(p[2])))
        remap.append(j)
    nt=[]
    for a,b,c in T:
        a,b,c=remap[a],remap[b],remap[c]
        if a!=b and b!=c and a!=c: nt.append((a,b,c))
    o=nv[0]
    if sum(dot(sub(nv[a],o),cross(sub(nv[b],o),sub(nv[c],o))) for a,b,c in nt)<0:
        nt=[(a,c,b) for a,b,c in nt]
    return Part(nv,nt,mat)

def loft(rings,mat,closed=False,strip=False):
    """strip=True: ring is front points + reversed back points; cap it quad by quad (no slivers)."""
    n=len(rings[0]); m=len(rings)
    V=[p for r in rings for p in r]; T=[]
    for i in range(m if closed else m-1):
        a=i*n; b=((i+1)%m)*n
        for k in range(n):
            k2=(k+1)%n
            T.append((a+k,a+k2,b+k2)); T.append((a+k,b+k2,b+k))
    if not closed:
        o=(m-1)*n
        if strip:
            for i in range(n//2-1):
                a,c,d,e=i,i+1,n-2-i,n-1-i
                T+=[(a,d,c),(a,e,d),(o+a,o+c,o+d),(o+a,o+d,o+e)]
        else:
            for k in range(1,n-1):
                T.append((0,k+1,k)); T.append((o,o+k,o+k+1))
    return finish(V,T,mat)

def box(c,s,mat,bev=0.0,k=0):
    hx,hy,hz=s[0]/2,s[1]/2,s[2]/2
    r=min(bev,hx*0.9,hy*0.9,hz*0.9)
    if k<=0 or r<=0.004:
        rings=[[(c[0]+a*hx,c[1]+b*hy,c[2]+z) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))] for z in (-hz,hz)]
        return loft(rings,mat)
    ix,iy,iz=hx-r,hy-r,hz-r
    levels=[(-90+90*i/k,-iz) for i in range(k+1)]+[(90*i/k,iz) for i in range(k+1)]
    rings=[]
    for phi,z0 in levels:
        cr=r*math.cos(math.radians(phi)); z=c[2]+z0+r*math.sin(math.radians(phi))
        ring=[]
        for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(k+1):
                th=math.radians(90*q+90*i/k)
                ring.append((c[0]+sx*ix+cr*math.cos(th),c[1]+sy*iy+cr*math.sin(th),z))
        rings.append(ring)
    return loft(rings,mat)

def basis(a):
    a=norm(a)
    u=(0,1,0) if abs(a[0])>0.9 else (1,0,0)
    u=norm(sub(u,mul(a,dot(u,a))))
    return a,u,cross(a,u)

def ring(c,u,v,r,n,phase=0.0):
    out=[]
    for i in range(n):
        t=2*math.pi*i/n+phase
        out.append(tuple(c[j]+r*(math.cos(t)*u[j]+math.sin(t)*v[j]) for j in range(3)))
    return out

def cyl(p0,p1,r,n,mat,r1=None,phase=0.0):
    a,u,v=basis(sub(p1,p0))
    return loft([ring(p0,u,v,r,n,phase),ring(p1,u,v,r if r1 is None else r1,n,phase)],mat)

def lathe(prof,n,mat,o=(0,0,0),axis=(0,0,1),closed=False,phase=0.0):
    """prof = [(radius, height along axis), ...]"""
    a,u,v=basis(axis)
    return loft([ring(add(o,mul(a,h)),u,v,r,n,phase) for r,h in prof],mat,closed=closed)

def torus(o,R,r,mat,axis=(0,0,1),n=16,s=6):
    prof=[(R+r*math.cos(2*math.pi*i/s),r*math.sin(2*math.pi*i/s)) for i in range(s)]
    return lathe(prof,n,mat,o,axis,closed=True)

def ellipsoid(c,rx,ry,rz,n,m,mat,lo=-90,hi=90):
    rings=[]
    for i in range(m+1):
        la=math.radians(lo+(hi-lo)*i/m); cl=math.cos(la)
        rings.append([(c[0]+rx*cl*math.cos(2*math.pi*k/n),c[1]+ry*cl*math.sin(2*math.pi*k/n),c[2]+rz*math.sin(la)) for k in range(n)])
    return loft(rings,mat)

def tube(pts,r,n,mat,r_end=None):
    rings=[]; u=None; m=len(pts)
    for i,p in enumerate(pts):
        t=norm(sub(pts[min(i+1,m-1)],pts[max(i-1,0)]))
        if u is None: u=basis(t)[1]
        u=norm(sub(u,mul(t,dot(u,t))))
        rr=r if r_end is None else r+(r_end-r)*i/(m-1)
        rings.append(ring(p,u,cross(t,u),rr,n))
    return loft(rings,mat)

def _earclip(P):
    idx=list(range(len(P))); out=[]
    def cr(a,b,c): return (P[b][0]-P[a][0])*(P[c][1]-P[a][1])-(P[b][1]-P[a][1])*(P[c][0]-P[a][0])
    while len(idx)>3:
        for i in range(len(idx)):
            a,b,c=idx[i-1],idx[i],idx[(i+1)%len(idx)]
            if cr(a,b,c)<=1e-10: continue
            if any(cr(a,b,p)>=-1e-10 and cr(b,c,p)>=-1e-10 and cr(c,a,p)>=-1e-10 for p in idx if p not in (a,b,c)): continue
            out.append((a,b,c)); idx.pop(i); break
        else:
            raise ValueError("ear clipping failed")
    out.append(tuple(idx)); return out

def prism(poly,lo,hi,plane,mat):
    """Extrude a 2D polygon. plane 'yz' extrudes along X, 'xz' along Y, 'xy' along Z."""
    area=sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(len(poly)))
    if area<0: poly=poly[::-1]
    f={'yz':lambda a,b,t:(t,a,b),'xz':lambda a,b,t:(a,t,b),'xy':lambda a,b,t:(a,b,t)}[plane]
    n=len(poly)
    V=[f(a,b,lo) for a,b in poly]+[f(a,b,hi) for a,b in poly]; T=[]
    for k in range(n):
        k2=(k+1)%n
        T+=[(k,k2,k2+n),(k,k2+n,k+n)]
    for a,b,c in _earclip(poly):
        T+=[(a,c,b),(a+n,b+n,c+n)]
    return finish(V,T,mat)

class Builder:
    """LOD-aware part collector. lv: 0=VL 1=L 2=M 3=H"""
    def __init__(self,lv): self.lv=lv; self.parts=[]; self.bone=None; self.tall_hat=False
    def pick(self,*a): return a[self.lv]
    def add(self,p):
        p.bone=self.bone; self.parts.append(p); return p
    def box(self,c,s,mat,bev=0.0,k=None):
        if k is None:
            m=min(s); k=(0,0,1 if m>.28 else 0,3 if m>1.0 else (2 if m>.18 else 1))[self.lv]
        return self.add(box(c,s,mat,bev,k))
    def cyl(self,p0,p1,r,mat,n=None,r1=None,phase=0.0):
        return self.add(cyl(p0,p1,r,n or self.pick(6,8,12,20),mat,r1,phase))
    def lathe(self,prof,mat,o=(0,0,0),axis=(0,0,1),n=None,closed=False,phase=0.0):
        return self.add(lathe(prof,n or self.pick(8,12,20,32),mat,o,axis,closed,phase))
    def torus(self,o,R,r,mat,axis=(0,0,1),n=None,s=None):
        n=n or self.pick(8,12,16,32); s=s or self.pick(3,4,6,6)
        if R<.7: n=min(n,16); s=min(s,4)          # small rings need less radial resolution
        return self.add(torus(o,R,r,mat,axis,n,s))
    def ball(self,c,r,mat,n=None,m=None,sc=(1,1,1)):
        n=n or self.pick(6,8,10,14); m=m or self.pick(2,3,6,8)
        if r<.15: n=min(n,8); m=min(m,4)
        return self.add(ellipsoid(c,r*sc[0],r*sc[1],r*sc[2],n,m,mat))
    def tube(self,pts,r,mat,n=None,r_end=None):
        return self.add(tube(pts,r,n or self.pick(4,5,6,8),mat,r_end))
    def prism(self,poly,lo,hi,plane,mat): return self.add(prism(poly,lo,hi,plane,mat))
    def loft(self,rings,mat,strip=False): return self.add(loft(rings,mat,strip=strip))
