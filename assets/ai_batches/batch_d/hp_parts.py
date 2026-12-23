"""Shared vehicle components."""
import math
from hp_geo import *

def wheel(b,x,y,r,w,s,cap='gold',heavy=0):
    lv=b.lv; z=r; o=(x,y,z); X=(1,0,0)
    if lv==1:
        b.cyl((x-w/2,y,z),(x+w/2,y,z),r,'charcoal',n=12)
        b.cyl((x-w/2-.04,y,z),(x+w/2+.04,y,z),r*.52,cap,n=(8,6,4)[heavy]); return
    n=(0,0,(20,16,16)[heavy],(32,24,24)[heavy])[lv]
    if lv==2 and heavy:
        prof=[(r*.6,-w/2),(r,-w*.32),(r,w*.32),(r*.6,w/2)]
    elif lv==2 or heavy==2:
        prof=[(r*.6,-w/2),(r*.9,-w/2),(r,-w*.3),(r,w*.3),(r*.9,w/2),(r*.6,w/2)]
    else:
        half=[(r*.6,-w*.5),(r*.84,-w*.53),(r*.96,-w*.43),(r,-w*.26),(r*.95,-w*.18),(r,-w*.1)]
        prof=half+[(a,-h) for a,h in half[::-1]]
    b.lathe(prof,'charcoal',o,X,n=n)
    b.cyl((x-w/2-.03,y,z),(x+w/2+.03,y,z),r*.62,'silver',n=n)
    fx=x+s*(w/2+.02)
    if lv>=2 and heavy==2 and y<9:          # rear hubs on the 10-wheeler: flat cap
        b.cyl((fx-s*.04,y,z),(fx+s*.1,y,z),r*.27,cap,n=6); return
    b.lathe([(r*.27,-.04),(r*.25,.07),(r*.14,.13),(0,.15)],cap,(fx,y,z),(s,0,0),n=(10 if not heavy else 8) if lv==2 else 14)
    if lv==3:
        b.torus((x+s*(w/2+.03),y,z),r*.54,r*.06,cap,X,n=n,s=4)
        cnt=3 if heavy else 5
        for i in range(cnt):
            b.box((fx,y,z+r*.38),(.07,r*.13,r*.4),'silver',k=0).rotate('x',360*i/cnt,o)
            a=math.radians(360*(i+.5)/cnt)
            b.cyl((fx-s*.02,y+r*.42*math.cos(a),z+r*.42*math.sin(a)),(fx+s*.08,y+r*.42*math.cos(a),z+r*.42*math.sin(a)),r*.05,'gold',n=6)

def axle(b,y,r,tx,w,cap='gold',heavy=0,hub=True):
    """Wheel pair joined by a solid axle. VL: one 8-seg drum (cannot float)."""
    if b.lv==0:
        b.cyl((-tx-w/2,y,r),(tx+w/2,y,r),r,'charcoal',n=8)
        if hub: b.cyl((-tx-w/2-.05,y,r),(tx+w/2+.05,y,r),r*.45,cap,n=6)
        return
    b.cyl((-tx,y,r),(tx,y,r),r*.15,'silver',n=b.pick(6,6,8,12))
    if b.lv==2 and heavy==0: pass
    for s in (-1,1): wheel(b,s*tx,y,r,w,s,cap,heavy)

def spoked(b,x,y,r,w,mat='wood_dark'):
    z=r; o=(x,y,z); X=(1,0,0)
    if b.lv==0:
        b.cyl((x-w/2,y,z),(x+w/2,y,z),r,mat,n=8); return
    t=w/2; n=b.pick(0,12,20,32)
    b.torus(o,r-t,t,mat,X,n=n,s=b.pick(0,4,8,10))
    cnt=b.pick(0,4,8,12); sp=b.pick(0,3,5,6)
    for i in range(cnt):
        a=2*math.pi*i/cnt
        b.cyl(o,(x,y+(r-t)*math.cos(a),z+(r-t)*math.sin(a)),r*.045,'wood' if mat=='wood_dark' else 'silver',n=sp)
    b.cyl((x-w*.85,y,z),(x+w*.85,y,z),r*.17,'gold',n=b.pick(0,8,12,20))
    if b.lv==3:
        b.torus(o,r-w-.02,r*.035,'gold',X,n=32,s=6)
        for s in (-1,1): b.ball((x+s*w*.85,y,z),r*.1,'gold',n=12,m=6)

def lamp(b,p,r,face=1,lens='lamp',ln=8):
    x,y,z=p
    if b.lv==0:
        b.box((x,y+face*.02,z),(r*1.7,.24,r*1.7),lens); return
    b.cyl((x,y-face*.14,z),(x,y+face*.08,z),r*1.18,'gold',n=b.pick(0,ln,12,20))
    if b.lv>=2: b.ball((x,y+face*.07,z),r,lens,n=b.pick(0,0,10,16),m=b.pick(0,0,4,8),sc=(1,.45,1))
    else: b.cyl((x,y,z),(x,y+face*.12,z),r*.8,lens,n=ln)
    if b.lv==3: b.torus((x,y+face*.08,z),r*1.08,r*.12,'silver',(0,1,0),n=24,s=6)

def studs(b,p0,p1,cnt,r,mat='gold',n=6):
    for i in range(cnt):
        t=(i+.5)/cnt
        b.ball(tuple(p0[j]+(p1[j]-p0[j])*t for j in range(3)),r,mat,n=6,m=2)

def rail(b,path,z0,z1,r,mat,post_every=1):
    """Top rail following path [(x,y)], with posts dropping to z0."""
    for i in range(len(path)-1):
        b.cyl((*path[i],z1),(*path[i+1],z1),r,mat,n=b.pick(4,5,8,10))
    for i,(x,y) in enumerate(path):
        if i%post_every==0 or i==len(path)-1:
            b.cyl((x,y,z0),(x,y,z1+r*.5),r*.9,mat,n=b.pick(4,5,8,10))

def emblem(b,c,r,side='x',s=1,ground='red'):
    """Imperial dragon medallion on a flat face (side 'x' or 'y', outward sign s)."""
    if b.lv==0: return
    ax=(s,0,0) if side=='x' else (0,s,0)
    def P(u,v,d):
        return (c[0]+s*d,c[1]+u,c[2]+v) if side=='x' else (c[0]+u,c[1]+s*d,c[2]+v)
    b.cyl(P(0,0,-.06),P(0,0,.07),r,'gold',n=b.pick(0,8,16,24))
    b.cyl(P(0,0,0),P(0,0,.1),r*.76,ground,n=b.pick(0,8,16,24))
    if b.lv==2:
        b.tube([P(r*.45*math.cos(t),r*.45*math.sin(t),.11) for t in [i*.8 for i in range(7)]],r*.09,'gold',n=4)
    if b.lv==3:
        pts=[P(r*(.55-.04*i/2)*math.cos(i*.42),r*(.55-.04*i/2)*math.sin(i*.42),.11) for i in range(15)]
        b.tube(pts,r*.11,'gold_glow',n=6,r_end=r*.035)
        b.ball(pts[0],r*.17,'gold_glow',n=10,m=6)
        for d in (-1,1):
            b.tube([pts[0],P(r*.62+d*r*.05,d*r*.2,.12)],r*.045,'gold',n=6,r_end=r*.01)
        b.ball(P(0,0,.1),r*.13,'red_bright',n=12,m=6)
        for i in range(8):
            a=i*math.pi/4
            b.ball(P(r*.88*math.cos(a),r*.88*math.sin(a),.06),r*.06,'gold_glow',n=6,m=3)

def crate(b,c,s,content):
    x,y,z=c; sx,sy,sz=s
    col={'veg':'veg','tofu':'tofu','meat':'red_bright','carrot':'orange','sea':'cyan'}[content]
    if b.lv==0:
        b.box(c,s,col); return
    b.box((x,y,z-sz*.15),(sx,sy,sz*.7),'wood',.04)
    top=z+sz*.2
    if content in('tofu','meat','sea'):
        nx=b.pick(0,1,2,3)
        for i in range(nx):
            b.box((x-sx/2+sx*(i+.5)/nx,y,top+sz*.08),(sx/nx*.82,sy*.8,sz*.34),col,.05,k=b.pick(0,0,1,2))
    else:
        nx,ny=b.pick((0,0),(2,1),(2,2),(3,3))
        for i in range(nx):
            for j in range(ny):
                b.ball((x-sx/2+sx*(i+.5)/nx,y-sy/2+sy*(j+.5)/ny,top+sz*.06),min(sx/nx,sy/ny)*.52,col,n=b.pick(0,6,8,10),m=b.pick(0,3,4,6))
    if b.lv>=2:
        for dx in (-1,1):
            for dy in (-1,1):
                b.box((x+dx*sx/2,y+dy*sy/2,z-sz*.12),(.09,.09,sz*.8),'wood_dark',k=0)
        for dy in (-1,1): b.box((x,y+dy*sy/2,z-sz*.1),(sx,.06,sz*.14),'wood_dark',k=0)
    if b.lv==3:
        for dx in (-1,1):
            b.box((x+dx*sx/2,y,z-sz*.1),(.06,sy,sz*.14),'wood_dark',k=0)
            for dy in (-1,1): b.ball((x+dx*sx/2,y+dy*sy/2,z+sz*.3),.065,'gold',n=8,m=4)
