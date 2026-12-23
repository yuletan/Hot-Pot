"""4 R15 staff anchors (+Y forward, character's right = +X) and 6 accessories."""
import math
from hp_geo import *
from hp_parts import *
PI=math.pi

def joints():
    J={'HumanoidRootPart':((0,0,2.2),None),'LowerTorso':((0,0,2.02),'HumanoidRootPart'),
       'UpperTorso':((0,0,2.45),'LowerTorso'),'Head':((0,0,3.72),'UpperTorso')}
    for side,s in (('Left',-1),('Right',1)):
        J[side+'UpperArm']=((s*1.0,0,3.55),'UpperTorso')
        J[side+'LowerArm']=((s*1.19,0,2.98),side+'UpperArm')
        J[side+'Hand']=((s*1.19,0,2.28),side+'LowerArm')
        J[side+'UpperLeg']=((s*.43,0,2.02),'LowerTorso')
        J[side+'LowerLeg']=((s*.43,0,1.12),side+'UpperLeg')
        J[side+'Foot']=((s*.43,0,.32),side+'LowerLeg')
    return J

def body(b,top,sleeve,cuff,trouser,shoe,trim,skin='skin'):
    """Blocky-charming base body shared by all four anchors."""
    soft=b.pick(0,0,1,2)
    for side,s in (('Left',-1),('Right',1)):
        x=s*.43
        b.bone=side+'Foot'
        b.box((x,0,.19),(.74,1.16,.38),shoe,.16,k=soft)
        if b.lv>=1: b.box((x,0,.05),(.78,1.22,.1),'gold' if b.lv>=2 else 'charcoal',.03)
        b.bone=side+'LowerLeg'; b.box((x,0,.73),(.7,.76,.86),trouser,.14,k=soft)
        b.bone=side+'UpperLeg'; b.box((x,0,1.6),(.73,.82,.96),trouser,.14,k=soft)
        if b.lv>=2:
            b.bone=side+'LowerLeg'; b.box((x,0,.42),(.76,.82,.14),cuff if b.lv==3 else trim,.04)
        ax=s*1.19
        b.bone=side+'UpperArm'; b.box((ax,0,3.34),(.62,.72,.82),sleeve,.22,k=soft)
        b.bone=side+'LowerArm'; b.box((ax,0,2.64),(.58,.66,.76),sleeve,.14,k=soft)
        if b.lv>=1: b.box((ax,0,2.36),(.64,.73,.2),cuff,.05)
        b.bone=side+'Hand'
        b.box((ax,0,2.06),(.52,.6,.5),skin,.18,k=soft)
        if b.lv>=2: b.ball((ax-s*.19,.26,2.14),.14,skin,sc=(1,1,1.3))
        if b.lv==3:
            for i in range(4): b.box((ax,-.2+i*.135,1.86),(.44,.11,.2),skin,.045,k=1)
    b.bone='LowerTorso'; b.box((0,0,2.23),(1.72,.98,.56),top,.14,k=soft)
    b.bone='UpperTorso'; b.box((0,0,3.11),(1.82,1.04,1.34),top,.26,k=soft)
    b.bone='Head'

def face(b,brow='hair',lips='red_bright',hair=True):
    b.bone='Head'
    z=4.34
    b.box((0,0,z),(1.34,1.22,1.24),'skin',.36,k=b.pick(0,1,2,3))
    if hair and (b.lv>0 or not b.tall_hat):
        b.box((0,-.16,z+.36),(1.44,1.08,.62),'hair',.26,k=b.pick(0,0,1,3))
        if b.lv>=2:
            for s in (-1,1): b.box((s*.66,-.05,z+.02),(.16,.62,.62),'hair',.07)
    y=.61
    for s in (-1,1):
        if b.lv==0:
            b.box((s*.27,y,z+.04),(.17,.06,.24),'charcoal'); continue
        b.ball((s*.27,y-.01,z+.04),.11,'charcoal',n=b.pick(0,6,10,16),m=b.pick(0,4,6,10),sc=(.85,.45,1.2))
        b.box((s*.28,y+.01,z+.25),(.3,.07,.075),brow,.025).rotate('y',s*7,(s*.28,y,z+.25))
        if b.lv>=2:
            b.ball((s*.24,y+.035,z+.09),.038,'white',n=8,m=4)
            b.ball((s*.44,y-.015,z-.18),.12,'blush',sc=(1.1,.3,.7),n=b.pick(0,0,10,14),m=b.pick(0,0,4,6))
    if b.lv>=1:
        smile=[(-.2,y+.0,z-.24),(-.1,y+.015,z-.31),(0,y+.02,z-.33),(.1,y+.015,z-.31),(.2,y+.0,z-.24)]
        b.tube(smile if b.lv>=2 else smile[::2],.038,lips)
    if b.lv>=2: b.ball((0,y,z-.09),.085,'skin_shade',sc=(1,.8,.9),n=b.pick(0,0,10,16),m=b.pick(0,0,6,10))
    if b.lv==3:
        for s in (-1,1):
            b.ball((s*.69,-.02,z-.06),.16,'skin',sc=(.55,.8,1.15),n=16,m=10)
            b.torus((s*.75,-.02,z-.06),.07,.022,'skin_shade',(1,0,0),n=14,s=4)
        for i in range(7):
            b.ball((-.48+i*.16,.43,z+.54-abs(i-3)*.015),.13,'hair',sc=(1,1.1,.75),n=12,m=8)

def buttons(b,xs,zs,y,mat='gold',r=.075):
    for x in xs:
        for z in zs:
            if b.lv<=1: b.box((x,y,z),(r*1.7,.08,r*1.7),mat,k=0)
            else:
                b.cyl((x,y-.05,z),(x,y+.05,z),r,mat,n=b.pick(0,0,10,18))
                if b.lv==3: b.ball((x,y+.05,z),r*.55,'gold_glow',n=8,m=4)

def piping(b,pts,mat='gold',r=.045):
    if b.lv==0: return
    b.tube(pts,r,mat,n=b.pick(0,4,6,8))

def belt(b,z,mat,h=.22,w=1.84,d=1.1):
    b.box((0,0,z),(w,d,h),mat,.05)

def staff_rookie(b):
    body(b,'red','red','cream','charcoal','red_deep','red_bright')
    b.bone='LowerTorso'
    belt(b,2.43,'gold' if b.lv==0 else 'cream',.2)
    ap=[(-.72,2.45),(.72,2.45),(.82,1.2),(-.82,1.2)]
    b.prism(ap,.46,.58,'xz','cream')
    if b.lv>=1:
        b.box((0,-.62,2.42),(.46,.3,.22),'cream',.07)
        piping(b,[(-.82,.585,1.26),(.82,.585,1.26)],'red_bright')
    if b.lv>=2:
        b.box((0,.59,1.86),(.82,.08,.42),'white',.02)
        piping(b,[(-.42,.62,2.07),(.42,.62,2.07)],'gold',.035)
        for s in (-1,1):
            b.tube([(s*.04,-.72,2.4),(s*.34,-.84,2.02),(s*.4,-.74,1.72)],.07,'cream')
    b.bone='UpperTorso'
    b.box((0,.02,3.74),(.8,.74,.16),'gold',.06)
    buttons(b,(0,),(3.45,3.12,2.8),.53)
    if b.lv>=2:
        for s in (-1,1):
            piping(b,[(s*.07,.54,3.72),(s*.5,.54,3.5),(s*.62,.535,2.62)])
        emblem(b,(.55,.525,3.25),.19,'y',1)
    face(b)
    b.lathe(b.pick([(.76,4.9),(.6,5.4)],[(.77,4.88),(.74,5.14),(.55,5.36),(0,5.4)],[(.77,4.88),(.77,5.0),(.73,5.17),(.62,5.3),(.4,5.38),(0,5.4)],
                   [(.77,4.88),(.79,4.94),(.77,5.02),(.75,5.12),(.7,5.21),(.6,5.3),(.45,5.37),(.25,5.4),(0,5.41)]),'red')
    b.box((0,.78,4.94),(.92,.5,.13),'red_deep',.05)
    if b.lv>=1:
        b.torus((0,0,4.96),.76,.06,'gold')
        b.ball((0,0,5.39),.09,'gold')
    if b.lv>=2:
        b.cyl((0,.7,5.1),(0,.8,5.1),.14,'gold',n=b.pick(0,0,12,24))

def staff_chef(b):
    body(b,'white','white','white','charcoal','charcoal','silver')
    b.bone='LowerTorso'; belt(b,2.4,'charcoal' if b.lv==0 else 'white',.22)
    if b.lv>=1:
        b.prism([(-.8,2.4),(.8,2.4),(.86,1.42),(-.86,1.42)],.46,.56,'xz','white')
    b.bone='UpperTorso'
    b.prism([(-.5,3.76),(.5,3.76),(0,3.22)],.5,.64,'xz','red_bright')
    b.box((0,0,3.74),(.92,.9,.18),'red_bright',.07)
    buttons(b,(-.33,.33),(3.3,2.98,2.66),.54)
    if b.lv>=1:
        b.ball((0,.62,3.66),.13,'red',sc=(1.2,.8,.9))
        piping(b,[(.55,.54,3.72),(.62,.545,3.1),(.56,.54,2.5)],'gold',.035)
    if b.lv>=2:
        for s in (-1,1):
            b.tube([(s*.05,.62,3.6),(s*.2,.66,3.38),(s*.26,.6,3.14)],.07,'red_bright')
        b.box((-.62,.53,3.28),(.34,.06,.34),'white',.02)
        b.cyl((-.68,.58,3.2),(-.68,.58,3.62),.035,'silver',n=8)
        emblem(b,(.64,.525,3.36),.17,'y',1)
        for s in (-1,1): b.box((s*1.5,.0,3.45),(.05,.34,.34),'red_bright',.02)
    face(b)
    b.cyl((0,0,4.86),(0,0,5.3),.66,'white')
    if b.lv>=1: b.torus((0,0,4.94),.66,.06,'gold' if b.lv>=2 else 'silver')
    n=b.pick(8,12,32,48); pleats=b.pick(0,0,8,12)
    levels=b.pick([(5.2,.64),(5.55,1.02),(5.9,.6)],[(5.2,.64),(5.45,.99),(5.7,.96),(5.9,.55)],
                  [(5.2,.64),(5.36,.86),(5.52,.96),(5.68,.93),(5.82,.76),(5.9,.45)],
                  [(5.2,.64),(5.28,.73),(5.37,.82),(5.47,.89),(5.58,.92),(5.68,.89),(5.77,.81),(5.84,.69),(5.89,.52),(5.91,.3)])
    rings=[]
    for z,r in levels:
        rings.append([((r*(1+(.09*abs(math.sin(pleats*PI*i/n)) if pleats else 0)))*math.cos(2*PI*i/n),
                       (r*(1+(.09*abs(math.sin(pleats*PI*i/n)) if pleats else 0)))*math.sin(2*PI*i/n),z) for i in range(n)])
    b.loft(rings,'white')
    if b.lv==3:
        for i in range(12):
            a=2*PI*i/12
            piping(b,[(.675*math.cos(a),.675*math.sin(a),4.98),(.665*math.cos(a),.665*math.sin(a),5.24)],'silver',.02)

def skirt(b,mat,hem,zbot,wx,wy,zt=2.4):
    """Robe skirt, blended from LowerTorso at the waist into the two upper legs."""
    b.bone='LowerTorso'
    n=b.pick(8,12,20,40); m=b.pick(1,2,4,10)
    rings=[]
    for j in range(m+1):
        t=j/m; z=zt+(zbot-zt)*t
        rx=.93+(wx-.93)*t; ry=.6+(wy-.6)*t
        fold=[1+(.05*t*math.sin(8*2*PI*i/n) if b.lv>=2 else 0) for i in range(n)]
        rings.append(superring(rx,ry,z,n,fold))
    p=b.loft(rings,mat)
    def weigh(p):
        p.weights=[]
        for x,y,z in p.v:
            t=max(0,min(1,(zt-z)/(zt-zbot)))*.75
            r=max(0,min(1,.5+x/.8))
            w={'LowerTorso':1-t,'RightUpperLeg':t*r,'LeftUpperLeg':t*(1-r)}
            p.weights.append({k:v for k,v in w.items() if v>1e-3})
    weigh(p)
    if b.lv>=1:
        h=b.loft([superring(wx*1.035,wy*1.05,z,n,[1]*n) for z in (zbot+.16,zbot-.02)],hem); weigh(h)

def superring(rx,ry,z,n,fold,e=.7):
    out=[]
    for i in range(n):
        a=2*PI*i/n+PI/n; c,s=math.cos(a),math.sin(a)
        out.append((rx*fold[i]*math.copysign(abs(c)**e,c),ry*fold[i]*math.copysign(abs(s)**e,s),z))
    return out

def cape(b,mat,hem,zbot,w,yb):
    b.bone='UpperTorso'
    nx=b.pick(2,4,8,18); nz=b.pick(1,3,5,12)
    rings=[]
    for j in range(nz+1):
        t=j/nz; z=3.72+(zbot-3.72)*t
        hw=.86+(w-.86)*t; y=-.49+(yb+.49)*t**1.3
        front=[(-hw+2*hw*i/nx, y+(.09*math.sin(i*PI*.5*(18/nx)) if b.lv>=2 else 0)*t, z) for i in range(nx+1)]
        rings.append(front+[(x,yy-.09,zz) for x,yy,zz in front[::-1]])
    b.loft(rings,mat,strip=True)
    if b.lv>=1: b.tube([p for p in rings[-1][:nx+1]],.07,hem)

def staff_bianlian(b):
    b.tall_hat=True
    body(b,'red','red','gold','red_deep','charcoal','gold')
    skirt(b,'red','gold',.62,1.18,.8)
    cape(b,'red_deep','gold',.55,1.5,-1.3)
    b.bone='LowerTorso'; belt(b,2.42,'gold',.3,1.96,1.28)
    if b.lv>=1: b.prism([(-.3,2.3),(.3,2.3),(.38,1.0),(0,.78),(-.38,1.0)],.72,.84,'xz','gold')
    if b.lv>=2:
        emblem(b,(0,.68,2.42),.22,'y',1)
        for s in (-1,1): b.tube([(s*.6,.68,2.32),(s*.72,.82,1.6),(s*.7,.88,1.05)],.06,'green')
    b.bone='UpperTorso'
    for s in (-1,1):
        b.box((s*1.27,0,3.76),(1.06,1.04,.24),'gold',.11)
        if b.lv>=1:
            b.box((s*1.38,0,3.93),(.74,.86,.2),'red_bright',.09)
            b.tube([(s*1.55,0,3.95),(s*1.74,0,4.1),(s*1.72,0,4.28)],.09,'gold',r_end=.03)
        if b.lv>=2:
            for y in (-.34,0,.34):
                b.cyl((s*1.66,y,3.7),(s*1.66,y,3.42),.035,'gold',n=6); b.ball((s*1.66,y,3.38),.075,'green',n=6 if b.lv==2 else 8,m=2 if b.lv==2 else 4)
        if b.lv==3:
            studs(b,(s*.82,.54,3.76),(s*1.74,.54,3.76),8,.05,'gold_glow')
            for i in range(5): b.box((s*(.95+i*.17),0,4.05),(.11,.74,.06),'gold',.02,k=2)
    buttons(b,(0,),(3.42,3.08,2.74),.54)
    piping(b,[(-.55,.54,3.75),(0,.55,3.52),(.55,.54,3.75)],'gold',.06)
    if b.lv>=2:
        for s in (-1,1):
            piping(b,[(s*.85,.535,3.6),(s*.45,.54,3.2),(s*.72,.54,2.9),(s*.4,.54,2.6)],'gold',.04)
        emblem(b,(0,.53,3.02),.33,'y',1,'red_deep')
    face(b,brow='charcoal')
    if b.lv>=1:
        for s in (-1,1):
            b.prism([(s*.06,4.52),(s*.56,4.78),(s*.5,4.45),(s*.2,4.42)],.595,.628,'xz','red_bright')
    # headdress
    b.box((0,0,5.1),(1.5,1.34,.3),'gold',.1)
    if b.lv: b.box((0,-.05,5.34),(1.2,1.0,.34),'red_bright',.15)
    if b.lv>=1:
        b.prism([(-.5,5.15),(.5,5.15),(.32,5.62),(0,5.92),(-.32,5.62)],.56,.7,'xz','gold')
        b.ball((0,.71,5.42),.14,'red_bright',sc=(1,.7,1))
    cnt=b.pick(3,5,7,9)
    for i in range(cnt):
        t=(i/(cnt-1))*2-1
        base=(t*.55,-.15,5.2); mid=(t*.95,-.3,5.9-abs(t)*.15); tip=(t*1.3,-.42,6.4-abs(t)*.45)
        col=('green','gold','cyan')[i%3]
        b.tube([base,mid,tip],.1 if b.lv<2 else .12,col,r_end=.03)
        if b.lv>=2: b.ball(tip,.09,'gold_glow')
        if b.lv==3:
            for k in range(1,6):
                u=k/6
                p=tuple((1-u)**2*base[j]+2*u*(1-u)*mid[j]+u*u*tip[j] for j in range(3))
                q=tuple(base[j]+(mid[j]-base[j])*min(1,2*u) if u<.5 else mid[j]+(tip[j]-mid[j])*(2*u-1) for j in range(3))
                b.ball(q,.14*(1-.5*u),col,sc=(1.5,.35,.6),n=8,m=3)
    if b.lv>=2:
        for s in (-1,1):
            b.tube([(s*.72,.2,5.05),(s*.86,.26,4.6),(s*.82,.3,4.12)],.04,'gold')
            b.ball((s*.82,.3,4.08),.11,'red_bright')

def staff_emperor(b):
    b.tall_hat=True
    body(b,'purple','purple','gold','purple_deep','charcoal','gold')
    skirt(b,'purple','gold',.42,1.34,.98)
    cape(b,'purple_deep','gold',.3,1.75,-1.55)
    b.bone='LowerTorso'; belt(b,2.42,'gold',.42,2.02,1.34)
    b.prism([(-.4,2.3),(.4,2.3),(.5,.85),(0,.55),(-.5,.85)],.78,.96,'xz','red_bright')
    if b.lv>=1:
        b.box((0,.7,2.42),(.5,.14,.36),'jade',.06)
        for s in ((-1,1) if b.lv>=2 else ()): piping(b,[(s*.4,.97,2.26),(s*.49,.97,.9),(0,.97,.6)],'gold',.05)
    if b.lv>=2:
        for s in (-1,1):
            b.tube([(s*.7,.7,2.3),(s*.82,.9,1.7),(s*.8,1.0,1.2)],.06,'gold')
            b.ball((s*.8,1.0,1.1),.13,'jade'); b.cyl((s*.8,1.0,1.02),(s*.8,1.02,.7),.09,'red_bright',n=10,r1=.14)
        if b.lv==3: emblem(b,(0,.95,1.5),.3,'y',1,'purple')
    if b.lv==3:
        for s in (-1,1): studs(b,(s*.3,.96,2.2),(s*.38,.96,.95),9,.05,'gold_glow')
    b.bone='UpperTorso'
    # layered gilded mantle
    b.box((0,0,3.74),(4.0 if b.lv==0 else 2.5,1.26,.2),'gold',.09)
    for s in (-1,1):
        if b.lv: b.box((s*1.42,0,3.78),(1.16,1.2,.24),'gold',.11)
        if b.lv>=1:
            b.box((s*1.5,0,3.95),(.9,1.0,.18),'gold_dark',.08)
            if b.lv>=2: b.tube([(s*1.75,0,3.96),(s*1.95,0,4.1),(s*1.93,0,4.34)],.1,'gold',r_end=.03)
        if b.lv>=2:
            b.box((s*1.52,0,4.09),(.6,.76,.14),'gold',.06)
            for y in (-.42,-.14,.14,.42):
                b.cyl((s*1.9,y,3.72),(s*1.9,y,3.46),.035,'gold',n=6); b.ball((s*1.9,y,3.42),.07,'jade',n=6 if b.lv==2 else 8,m=2 if b.lv==2 else 4)
        if b.lv==3:
            studs(b,(s*.3,.63,3.76),(s*1.95,.63,3.76),12,.055,'gold_glow')
            b.ball((s*1.52,.3,4.18),.13,'red_bright',n=14,m=8)
    if b.lv>=1:
        dragon=[(-.6,.55,2.72),(-.25,.6,2.95),(.2,.6,2.8),(.52,.58,3.0),(.35,.6,3.3),(-.1,.6,3.25),(-.3,.58,3.5),(.05,.62,3.62)]
        b.tube(dragon,.085,'gold_glow',r_end=.11)
        b.ball((.08,.64,3.62),.17,'gold',sc=(1.2,.7,.95))
        if b.lv>=2:
            for s in (-1,1):
                b.tube([(.08+s*.1,.64,3.7),(.08+s*.26,.62,3.92),(.08+s*.22,.62,4.0)],.04,'gold',r_end=.01)
                b.ball((.08+s*.08,.76,3.66),.045,'red_bright')
            b.ball((.45,.62,2.66),.12,'cyan')
        if b.lv==3:
            for p,q in zip(dragon,dragon[1:]):
                m=tuple((p[j]+q[j])/2 for j in range(3))
                b.lathe([(.06,0),(0,.16)],'gold',(m[0],m[1],m[2]+.04),n=6)
                b.ball((m[0],m[1]+.07,m[2]),.05,'gold',n=8,m=4)
    face(b,brow='charcoal')
    if b.lv>=2:
        b.tube([(-.26,.62,4.1),(0,.66,4.14),(.26,.62,4.1)],.04,'hair')
        b.prism([(-.14,3.99),(.14,3.99),(.04,3.62),(-.04,3.62)],.56,.64,'xz','hair')
    # imperial crown with beaded curtains
    b.box((0,0,5.12),(1.42,1.3,.34),'gold',.12)
    b.cyl((0,-.05,5.25),(0,-.05,5.95),.5,'gold_dark',r1=.42,n=b.pick(4,8,12,20))
    b.box((0,0,6.02),(1.5,1.9,.14),'charcoal',.04)
    if b.lv>=1:
        b.box((0,0,6.11),(1.3,1.7,.06),'purple',.02)
        if b.lv==1: b.box((0,.68,5.16),(.3,.16,.28),'red_bright')
        else: b.ball((0,.66,5.16),.17,'red_bright',sc=(1,.7,1))
    strands=b.pick(1,2,4,7); beads=b.pick(1,2,3,6)
    for s in (-1,1):
        for i in range(strands):
            x=-.62+1.24*i/max(strands-1,1) if strands>1 else 0; y=s*.9
            if b.lv==0:
                b.box((x,y,5.72),(1.2,.1,.5),'gold_glow'); continue
            b.cyl((x,y,6.0),(x,y,5.46),.022,'gold',n=4)
            for k in range(beads):
                z=5.95-.48*(k+.5)/beads
                b.ball((x,y,z),.055 if b.lv<3 else .05,('red_bright','jade','gold_glow')[k%3],n=8 if b.lv==3 else 6,m=3 if b.lv==3 else 2)
    if b.lv==0: b.cyl((0,0,6.05),(0,0,6.8),.24,'gold_glow',r1=0,n=6)
    else:
        b.cyl((0,0,6.08),(0,0,6.38),.2,'gold',r1=.1)
        b.ball((0,0,6.52),.2,'gold_glow')
        b.cyl((0,0,6.66),(0,0,6.8),.07,'gold',r1=0,n=b.pick(4,6,10,16))
    # radiance
    rays=b.pick(3,5,9,15)
    for i in range(rays):
        a=-72+144*i/(rays-1)
        ray=b.prism([(-.07,5.6),(.07,5.6),(0,6.72 if i%2==0 else 6.45)],-.66,-.6,'xz','gold_glow')
        ray.rotate('y',a*.85,(0,-.63,5.35))
    b.box((0,-.52,5.45),(1.1,.22,.6),'gold',.06)
    if b.lv>=2: b.torus((0,-.63,5.45),.62,.06,'gold',(0,1,0))

# ---------------- accessories ----------------
def acc_tray(b):
    n=b.pick(8,16,28,56)
    b.lathe(b.pick([(1.0,0),(1.2,.2)],[(.95,0),(1.16,.08),(1.2,.2),(1.08,.16)],[(.9,0),(1.1,.04),(1.2,.14),(1.2,.22),(1.1,.22),(1.04,.14)],
        [(.88,0),(.98,.01),(1.08,.04),(1.16,.09),(1.2,.15),(1.2,.21),(1.16,.245),(1.11,.23),(1.07,.18),(1.04,.14),(.95,.13)]),'silver',n=n)
    if b.lv>=1: b.torus((0,0,.2),1.14,.055,'gold',n=n,s=b.pick(0,4,8,10))
    bx,by=-.28,.12
    b.lathe(b.pick([(.35,.1),(.55,.58)],[(.3,.1),(.55,.3),(.6,.56),(.46,.56)],[(.3,.1),(.36,.18),(.52,.28),(.6,.44),(.62,.58),(.54,.6),(.49,.52)],
        [(.3,.1),(.34,.13),(.32,.19),(.42,.21),(.52,.28),(.58,.37),(.61,.47),(.63,.56),(.61,.61),(.55,.61),(.52,.56),(.49,.51)]),'red',(bx,by,0),n=b.pick(8,12,24,40))
    b.cyl((bx,by,.44),(bx,by,.54 if b.lv else .62),.5,'orange',n=b.pick(8,12,24,40))
    if b.lv>=1:
        b.torus((bx,by,.58),.57,.045,'gold',n=b.pick(0,12,24,40),s=b.pick(0,4,6,8))
        for s in (-1,1): b.torus((bx+s*.64,by,.48),.13,.035,'gold',(0,1,0),n=b.pick(0,8,12,20),s=b.pick(0,3,6,8))
    if b.lv>=2:
        for i,(dx,dy,m) in enumerate(((-.2,.1,'veg'),(.18,.16,'tofu'),(.05,-.2,'red_bright'),(-.08,.22,'tofu'),(.24,-.06,'veg'))):
            b.ball((bx+dx,by+dy,.55),.11 if i<3 else .09,m,sc=(1,1,.75),n=b.pick(0,0,8,14),m=b.pick(0,0,5,8))
    cx,cy=.6,-.35
    b.lathe(b.pick([(.2,.1),(.27,.6)],[(.19,.1),(.27,.56),(.22,.56)],[(.17,.1),(.23,.16),(.28,.36),(.29,.58),(.24,.6),(.22,.5)],
        [(.15,.1),(.19,.12),(.19,.16),(.24,.2),(.27,.32),(.28,.46),(.3,.58),(.28,.62),(.25,.61),(.23,.5)]),'white',(cx,cy,0),n=b.pick(6,10,20,32))
    if b.lv>=1:
        b.torus((cx+.33,cy,.38),.13,.04,'gold',(0,1,0),n=b.pick(0,8,12,20),s=b.pick(0,3,6,8))
        b.torus((cx,cy,.555 if b.lv==1 else .58),.265 if b.lv==1 else .28,.025,'gold',n=b.pick(0,10,20,32),s=4)
        b.cyl((cx,cy,.46),(cx,cy,.54),.22,'wood_light',n=b.pick(0,10,20,32))
    b.ball((bx,by,.7),.11,'gold',n=b.pick(4,6,8,14),m=b.pick(2,3,5,8),sc=(1,1,1))  if False else None
    if b.lv>=2: b.ball((.45,.55,.18),.14,'veg',sc=(1.6,1,.6),n=b.pick(0,0,10,16),m=b.pick(0,0,5,8))
    if b.lv==3:
        for i in range(24):
            a=2*PI*i/24
            b.ball((1.0*math.cos(a),1.0*math.sin(a),.135),.038,'gold_glow',n=8,m=4)
        for s in (-.05,.05):
            b.cyl((-.95,-.55+s,.16),(.25,-.78+s,.16),.028,'wood_dark',n=10)
    # steam-free: every item rests on the tray
    if b.lv>=1: b.box((-.35,-.66,.15),(.12,.4,.1),'jade',.03)
    # porcelain spoon resting in the broth (sets the 0.8 stud height)
    b.tube([(bx,by,.5),(bx+.28,by+.2,.66),(bx+.55,by+.42,.77)],.04,'gold',n=b.pick(4,4,8,12))
    b.ball((bx+.55,by+.42,.77),.06,'gold',n=b.pick(4,6,10,16),m=b.pick(2,3,6,8))

def acc_ladle(b):
    n=b.pick(8,16,32,56)
    out=b.pick([(0,0),(.45,.12),(.55,.48)],[(0,0),(.3,.04),(.47,.17),(.55,.48)],[(0,0),(.2,.015),(.36,.075),(.47,.18),(.53,.32),(.55,.48)],
               [(0,0),(.12,.005),(.23,.025),(.33,.065),(.42,.13),(.49,.22),(.535,.33),(.55,.45),(.55,.5)])
    inner=[(max(r-.07,0),h+.07 if r<.5 else h) for r,h in out]
    b.lathe(out+[(.5,.52)]+inner[::-1][1:],'gold',n=n)
    if b.lv>=1: b.torus((0,0,.5),.525,.026,'gold_glow',n=n,s=b.pick(0,4,6,8))
    path=[(0,-.5,.46),(0,-.53,.9),(0,-.42,1.45),(0,-.1,1.95),(0,0,2.4),(0,0,3.1)]
    if b.lv==0: path=[path[0],path[2],path[4],path[5]]
    b.tube(path,.085,'gold',n=b.pick(4,6,10,16))
    b.cyl((0,0,2.15),(0,0,3.05),.14,'red',n=b.pick(6,10,18,32))
    for z in (2.15,3.05): b.cyl((0,0,z-.05),(0,0,z+.05),.165,'gold',n=b.pick(6,10,18,32))
    b.torus((0,0,3.22),.11,.04,'gold',(0,1,0),n=b.pick(6,10,18,32),s=b.pick(3,4,8,10))
    if b.lv==0: return
    b.ball((0,-.5,.5),.13,'gold',sc=(1,1,1.2))
    if b.lv>=2:
        for i in range(b.pick(0,0,8,16)):
            z=2.27+.68*(i+.5)/b.pick(1,1,8,16)
            b.torus((0,0,z),.14,.018 if b.lv==3 else .024,'red_deep',n=b.pick(0,0,14,28),s=4)
        b.tube([(0,0,3.34),(.1,0,3.3),(.24,0,3.05),(.27,0,2.82)],.028,'red_bright')
        b.ball((.27,0,2.77),.07,'jade')
        b.cyl((.27,0,2.72),(.27,0,2.45),.04,'red_bright',n=b.pick(0,0,8,14),r1=.09)
    if b.lv==3:
        for i in range(16):
            a=2*PI*i/16
            b.ball((.545*math.cos(a),.545*math.sin(a),.4),.035,'gold_glow',n=8,m=4)
        b.torus((0,0,.14),.45,.02,'gold_glow',n=40,s=4)

def acc_clipboard(b):
    def rrect(hw,z0,z1,r,k):
        pts=[]
        for cx,cz,a0 in ((hw-r,z1-r,0),(-hw+r,z1-r,90),(-hw+r,z0+r,180),(hw-r,z0+r,270)):
            for i in range(k+1):
                a=math.radians(a0+90*i/max(k,1)); pts.append((cx+r*math.cos(a),cz+r*math.sin(a)))
        return pts
    k=b.pick(1,4,8,16)
    b.prism(rrect(.7,0,1.9,.14,k),-.175 if b.lv<2 else -.12,.02,'xz','red')
    b.box((0,.05,.88),(1.16,.08,1.54),'cream',.01,k=0)
    b.box((0,.11,1.77),(.74,.13,.22),'gold',.05,k=b.pick(0,0,1,3))
    b.cyl((-.2,.04,1.92),(.2,.04,1.92),.08,'gold',n=b.pick(6,10,18,32))
    rows=b.pick(3,5,7,9)
    for i in range(rows):
        z=1.42-1.15*i/(rows-1)
        b.box((-.06 if i%2 else .0,.093,z),(.82 if i%2 else .92,.03,.055),'charcoal',k=0)
    if b.lv==0:
        b.box((0,.0,1.95),(.3,.1,.1),'gold'); return
    b.torus((0,.04,1.93),.075,.026,'gold',(0,1,0),n=b.pick(0,8,16,32),s=b.pick(0,4,6,8))
    for s in (-1,1): b.cyl((s*.26,.07,1.77),(s*.26,.16,1.77),.05,'silver',n=b.pick(0,8,14,24))
    for i in range(rows if b.lv>=1 else 0):
        z=1.42-1.15*i/(rows-1)
        b.cyl((.5,.07,z),(.5,.115,z),.05,'veg' if i%3 else 'red_bright',n=b.pick(0,8,12,24))
    if b.lv>=2:
        for sx in (-1,1):
            for z in (.11,1.79):
                b.cyl((sx*.59,-.01,z),(sx*.59,.06,z),.07,'gold',n=b.pick(0,0,12,28))
        b.box((-.16,.095,1.56),(.6,.035,.1),'red_bright',k=0)
        b.tube([(.52,.03,1.82),(.62,.1,1.2),(.6,.1,.55)],.032,'gold')
        b.cyl((.6,.1,.6),(.6,.1,.34),.05,'red_deep',n=b.pick(0,0,10,18))
        b.cyl((0,-.155,1.0),(0,-.1,1.0),.36,'gold',n=b.pick(0,0,24,40))
        b.cyl((0,-.175,1.0),(0,-.12,1.0),.27,'red_deep',n=b.pick(0,0,24,40))
        if b.lv==3:
            pts=[(.2*(1-.03*i)*math.cos(i*.45),-.175,1.0+.2*(1-.03*i)*math.sin(i*.45)) for i in range(17)]
            b.tube([(x,y+.012,z) for x,y,z in pts],.012,'gold_glow',n=8,r_end=.008)
    if b.lv==3:
        for z in (.08,1.82):
            b.tube([(-.55,.035,z),(.55,.035,z)],.02,'gold_glow',n=10)
        for x in (-.63,.63):
            b.tube([(x,.035,.2),(x,.035,1.7)],.02,'gold_glow',n=10)
        for i in range(rows):
            z=1.42-1.15*i/(rows-1)
            b.torus((-.52,.09,z),.04,.012,'charcoal',(0,1,0),n=16,s=4)
        for i in range(11): b.ball((-.3+i*.06,.15,1.71),.022,'gold_glow',n=8,m=4)

def mask_y(x,z):
    return .42*math.sqrt(max(0,1-(x/.95)**2))*(1-.25*((z-1.05)/1.2)**2)

def patch(b,rows,mat,t_in,t_out,nx):
    """Closed curved slab hugging the mask: rows=[(z, x_left, x_right)]."""
    rings=[]
    for z,x0,x1 in rows:
        xs=[x0+(x1-x0)*i/nx for i in range(nx+1)]
        rings.append([(x,mask_y(x,z)+t_out,z) for x in xs]+[(x,mask_y(x,z)-t_in,z) for x in xs[::-1]])
    b.loft(rings,mat,strip=True)

def acc_mask(b):
    outline=[(0,.18),(.12,.42),(.35,.68),(.68,.86),(1.0,.9),(1.35,.89),(1.65,.8),(1.85,.62),(1.98,.34)]
    zs=b.pick([0,.35,1.0,1.65,1.98],[0,.12,.35,.68,1.0,1.35,1.65,1.85,1.98],None,None)
    def hw(z):
        for (z0,w0),(z1,w1) in zip(outline,outline[1:]):
            if z0<=z<=z1: return w0+(w1-w0)*(z-z0)/(z1-z0)
        return outline[-1][1]
    m=b.pick(0,0,16,36)
    if zs is None: zs=[1.98*i/m for i in range(m+1)]
    nx=b.pick(4,8,14,32)
    patch(b,[(z,-hw(z),hw(z)) for z in zs],'white',.14,0,nx)
    k=b.pick(1,3,6,12)
    def seg(z0,z1,xl,xr,mat,t=.035,n=None):
        rows=[]
        for i in range(k+1):
            u=i/k; rows.append((z0+(z1-z0)*u,xl(u),xr(u)))
        patch(b,rows,mat,.03,t,n or b.pick(1,3,4,8))
    # forehead flame, eye patches, mouth, cheek stripes
    seg(1.38,1.98,lambda u:-.1-.22*u,lambda u:.1+.22*u,'red_bright')
    for s in (-1,1):
        def L(u,s=s): return min(s*.12,s*(.52+.24*u))
        def R(u,s=s): return max(s*.12,s*(.52+.24*u))
        seg(1.0,1.36,L,R,'charcoal')
        seg(.4,.92,lambda u,s=s:min(s*(.3+.1*u),s*(.46+.3*u)),lambda u,s=s:max(s*(.3+.1*u),s*(.46+.3*u)),'red')
        if b.lv>=1:
            seg(1.1,1.22,lambda u,s=s:min(s*.22,s*.46),lambda u,s=s:max(s*.22,s*.46),'gold_glow',.06)
            seg(1.42,1.54,lambda u,s=s:min(s*.24,s*(.72+.06*u)),lambda u,s=s:max(s*.24,s*(.72+.06*u)),'gold',.055)
    seg(.34,.52,lambda u:-.24-.06*u,lambda u:.24+.06*u,'red_deep',.055,b.pick(1,4,8,14))
    if b.lv>=1:
        seg(.62,1.3,lambda u:-.05-.06*(1-u),lambda u:.05+.06*(1-u),'gold',.06,2)
    # crest
    b.prism([(-.42,1.86),(.42,1.86),(.3,2.14),(.12,2.06),(0,2.4),(-.12,2.06),(-.3,2.14)],.18,.36,'xz','gold')
    if b.lv>=1: b.ball((0,.37,2.06),.1,'red_bright',sc=(1,.7,1))
    # side ties give the mask its depth
    for s in (-1,1):
        b.tube([(s*.86,mask_y(s*.86,1.2)-.04,1.2),(s*.9,-.2,1.25),(s*.86,-.55,1.2)],.04,'gold' if b.lv else 'red')
        if b.lv>=2:
            b.ball((s*.86,-.55,1.2),.08,'red_bright')
            b.tube([(s*.86,-.55,1.2),(s*.82,-.6,.9),(s*.78,-.56,.6)],.035,'red_bright')
    if b.lv>=2:
        for sgn in (-1,1):
            b.tube([(sgn*hw(z),mask_y(sgn*hw(z),z)-.02,z) for z in sorted(set(zs[::2]+[zs[-1]]))],.032,'gold')
        for x in (-.42,-.21,0,.21,.42): b.ball((x,mask_y(x,1.86)+.02,1.86),.07,'gold_glow')
    if b.lv==3:
        for s in (-1,1):
            for i in range(9):
                z=.55+i*.1; x=s*(hw(z)-.12)
                b.ball((x,mask_y(x,z)+.02,z),.033,'gold',n=8,m=4)
            b.tube([(s*x,mask_y(s*x,z)+.06,z) for x,z in ((.12,1.62),(.34,1.7),(.56,1.64),(.66,1.5))],.025,'red',n=8)

def acc_fan(b):
    pz=.75; R=1.435; A=65
    def P(th,r,y): return (r*math.sin(th),y,pz+r*math.cos(th))
    pleats=b.pick(4,8,14,28)
    def leaf(r0,r1,mat,amp,thick,off=0.0,rsteps=1):
        rings=[]
        for i in range(pleats*1+1):
            th=math.radians(-A+2*A*i/pleats); y=(amp if i%2 else -amp)+off
            front=[P(th,r0+(r1-r0)*j/rsteps,y+thick) for j in range(rsteps+1)]
            back=[P(th,r0+(r1-r0)*j/rsteps,y-thick) for j in range(rsteps+1)]
            rings.append(front+back[::-1])
        b.loft(rings,mat,strip=True)
    rs=b.pick(1,1,2,3)
    if b.lv==0: leaf(.55,R,'orange',.05,.04)
    else:
        leaf(.55,.82,'red',.06,.03,rsteps=rs); leaf(.8,1.12,'gold_glow',.06,.03,rsteps=rs); leaf(1.1,R,'orange',.06,.03,rsteps=rs)
    ribs=b.pick(3,5,9,15)
    for i in range(ribs):
        th=math.radians(-A+2*A*i/(ribs-1))
        idx=round((th+math.radians(A))/math.radians(2*A)*pleats)
        y=(.06 if idx%2 else -.06) if b.lv else (.05 if idx%2 else -.05)
        b.tube([(0,0,pz),P(th,.6,y),P(th,R-.03,y)] if b.lv else [(0,0,pz),P(th,R*.8,0)],.028,'gold',n=b.pick(4,4,6,10))
    b.cyl((0,-.175,pz),(0,.175,pz),.09,'gold',n=b.pick(6,8,16,28))
    b.cyl((0,0,pz),(0,0,.34),.025,'red_bright',n=b.pick(4,4,8,12))
    b.ball((0,0,.34),.09,'jade',n=b.pick(4,6,12,20),m=b.pick(2,3,8,12))
    b.cyl((0,0,.3),(0,0,0),.05,'red_bright',n=b.pick(4,6,14,24),r1=.14 if b.lv else .12)
    if b.lv>=1:
        for s in (-1,1):
            th=math.radians(s*A)
            b.tube([(0,0,pz),P(th,R,(-.06))],.055,'wood_dark',n=b.pick(0,4,8,12))
    if b.lv>=2:
        n=b.pick(0,0,7,13)
        for i in range(n):
            th=math.radians(-A*.86+2*A*.86*i/(n-1))
            h=1.3 if i%2==0 else 1.12
            f=b.prism([(-.1,pz+.84),(0,pz+.8),(.1,pz+.84),(.06,pz+1.0),(.03,pz+h),(-.02,pz+1.04),(-.08,pz+.98)],.02,.11,'xz','red_bright' if i%2 else 'orange')
            f.rotate('y',math.degrees(th),(0,0,pz))
        m=b.pick(0,0,14,28)
        for r in (.82,1.12,R-.01):
            b.tube([P(math.radians(-A+2*A*i/pleats),r,(.06 if i%2 else -.06)+.035) for i in range(pleats+1)],.018,'gold')
    if b.lv==3:
        for i in range(pleats+1):
            th=math.radians(-A+2*A*i/pleats)
            b.ball(P(th,R,(.06 if i%2 else -.06)),.035,'gold_glow',n=8,m=4)
        for i in range(12):
            a=2*PI*i/12
            b.tube([(.04*math.cos(a),.04*math.sin(a),.22),(.12*math.cos(a),.12*math.sin(a),.02)],.012,'gold',n=6)

def acc_crown(b):
    n=b.pick(8,16,32,56)
    band=b.pick([(.82,0),(.95,0),(.95,.34),(.82,.34)],[(.74,0),(.95,0),(.93,.34),(.74,.34)],
        [(.72,.03),(.76,0),(.93,0),(.95,.04),(.91,.17),(.95,.3),(.93,.34),(.74,.34)],
        [(.72,.03),(.76,0),(.91,0),(.95,.025),(.95,.06),(.91,.085),(.9,.17),(.91,.255),(.95,.28),(.95,.32),(.91,.34),(.74,.34)])
    b.lathe(band,'gold',n=n,closed=True)
    dome=b.pick([(.84,.2),(0,.72)],[(.82,.22),(.62,.52),(0,.7)],[(.82,.22),(.75,.4),(.6,.55),(.35,.66),(0,.7)],
                [(.82,.22),(.79,.33),(.72,.44),(.6,.55),(.45,.63),(.27,.685),(0,.7)])
    b.lathe(dome,'red',n=n)
    pts=b.pick(4,8,8,12)
    for i in range(pts):
        a=360*i/pts+90
        h=.72 if i%2 else .84
        if b.lv==0: sp=b.prism([(-.18,.3),(.18,.3),(0,h)],.8,.93,'xz','gold')
        else: sp=b.prism([(-.19,.3),(.19,.3),(.09,.52),(.14,.62),(0,h),(-.14,.62),(-.09,.52)],.8,.92,'xz','gold')
        sp.rotate('z',a-90)
        if b.lv>=2: b.ball((0,.86,h),.065,'gold_glow').rotate('z',a-90)
    b.ball((0,.95,.3),.19,'red_bright',n=b.pick(4,8,14,24),m=b.pick(2,4,8,14),sc=(1,.6,1.1))
    b.cyl((0,0,.66),(0,0,.86),.13,'gold',n=b.pick(5,8,16,28))
    b.ball((0,0,.95),.15,'gold_glow',n=b.pick(5,8,14,24),m=b.pick(2,4,8,14))
    b.lathe([(.06,1.04),(0,1.1)],'gold_glow',n=b.pick(4,6,10,16))
    if b.lv>=1:
        b.torus((0,.93,.3),.21,.035,'gold_glow',(0,1,0),n=b.pick(0,8,16,32),s=b.pick(0,4,6,8))
        for s in (-1,1):
            b.tube([(s*.86,.3,.34),(s*.9,0,.62),(s*.7,-.1,.8)],.06,'gold',r_end=.02)
    if b.lv>=2:
        m=b.pick(0,0,10,24)
        for s in (-1,1):
            coil=[(s*.95*math.sin(PI*(.12+.82*i/m)),.95*math.cos(PI*(.12+.82*i/m)),.17+.07*math.sin(i*PI*8/m)) for i in range(m+1)]
            b.tube(coil,.055,'gold_glow',r_end=.03)
            b.ball(coil[0],.1,'gold',sc=(1.2,1,1))
        b.torus((0,0,.7),.14,.03,'gold',n=b.pick(0,0,16,32))
        for i in range(4):
            b.tube([(0,.8,.36),(0,.55,.62),(0,.12,.72)],.035,'gold').rotate('z',90*i)
    if b.lv==3:
        for i in range(24):
            a=2*PI*(i+.5)/24
            b.ball((.945*math.cos(a),.945*math.sin(a),.06),.036,'white',n=8,m=4)
        for i in range(6):
            a=60*i
            b.ball((0,.93,.19),.07,'jade' if i%2 else 'cyan',n=12,m=8).rotate('z',a+45)

STAFF=[('StaffAnchor_Lv01_Rookie',staff_rookie,(3.0,2.0,5.4)),('StaffAnchor_Lv04_ChefExpert',staff_chef,(3.2,2.2,5.9)),
       ('StaffAnchor_Lv07_MasterBianLian',staff_bianlian,(3.6,2.4,6.4)),('StaffAnchor_Lv10_ImperialEmperor',staff_emperor,(4.0,2.8,6.8))]
ACCESSORIES=[('Acc_SilverServingTray',acc_tray,(2.4,2.4,.8)),('Acc_GoldenWokLadle',acc_ladle,(1.1,1.1,3.4)),
       ('Acc_VIPClipboard',acc_clipboard,(1.4,.35,2.0)),('Acc_BianLianMask',acc_mask,(1.8,1.0,2.4)),
       ('Acc_FireFan',acc_fan,(2.6,.35,2.2)),('Acc_DragonCrownRankBadge',acc_crown,(1.9,1.9,1.1))]
