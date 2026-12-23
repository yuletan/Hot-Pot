"""13 supplier delivery vehicles. +Y is forward. Dimensions are Roblox studs."""
import math
from hp_geo import *
from hp_parts import *

PI=math.pi

def veh01_walker(b):
    P=b.pick
    for s in (-1,1): spoked(b,s*1.2,-.2,.9,.24)
    b.cyl((-1.2,-.2,.9),(1.2,-.2,.9),.1,'charcoal',n=P(6,6,8,14))
    for s in (-1,1): b.box((s*.75,-.2,1.12),(.18,.3,.46),'wood_dark')
    b.box((0,0,1.38),(2.1,3.0,.2),'wood',.06)
    rt=2.15
    for s in (-1,1):
        b.box((s*1.0,0,rt),(.14,3.0,.14),'red_bright',.04)
        for y in P((-1.42,1.42),(-1.42,0,1.42),(-1.42,-.7,0,.7,1.42),(-1.42,-.95,-.47,0,.47,.95,1.42)):
            b.box((s*1.0,y,1.78),(.12,.12,.8),'red')
    b.box((0,1.45,1.75),(2.0,.12,.5),'red',.04)
    for s in (-1,1):
        b.tube([(s*.72,-1.3,1.38),(s*.72,-1.8,1.48),(s*.72,-2.15,1.92),(s*.72,-2.4,1.95)],.09,'wood_dark')
        b.cyl((s*.72,-2.05,1.87),(s*.72,-2.55,1.97),.13,'gold',n=P(6,8,12,20))
        b.box((s*.75,1.2,.68),(.14,.14,1.32),'wood_dark')
        if b.lv>=1: b.box((s*.75,1.2,.06),(.26,.26,.12),'gold',.03)
    if b.lv>=1: b.cyl((-.78,-2.17,1.92),(.78,-2.17,1.92),.08,'gold')
    crate(b,(-.45,.7,1.85),(.9,1.0,.78),'veg')
    crate(b,(.5,.65,1.77),(.86,1.0,.62),'tofu')
    crate(b,(0,-.55,1.9),(1.55,1.05,.88),'carrot')
    crate(b,(-.1,-.45,2.53),(.85,.8,.76),'veg')
    if b.lv>=2:
        for s in (-1,1):
            for y in (-1.42,1.42): b.ball((s*1.0,y,2.27),.12,'gold')
        emblem(b,(0,1.5,1.75),.22,'y',1)
    if b.lv==3:
        for i in range(8): b.box((-.91+i*.26,0,1.49),(.22,2.96,.05),'wood_light',.015,k=1)
        for s in (-1,1):
            studs(b,(s*1.07,-1.4,2.15),(s*1.07,1.4,2.15),12,.035)
            studs(b,(s*1.06,-1.4,1.38),(s*1.06,1.4,1.38),12,.04)
            for i in range(5): b.torus((s*.72,-2.12-i*.085,1.885+i*.017),.14,.022,'gold_glow',(0,1,-.2),n=16,s=4)
        for y in (-.9,-.2,1.1): b.torus((0,y,1.5),.12,.035,'cream',(1,0,0),n=12,s=4)
        b.tube([(-.82,-.55,2.3),(-.5,-.55,2.38),(0,-.55,2.36),(.5,-.55,2.38),(.82,-.55,2.3)],.03,'cream')

def veh02_bicycle(b):
    P=b.pick
    for s in (-1,1): spoked(b,s*1.05,-1.7,.82,.24,'charcoal')
    spoked(b,0,1.75,.85,.24,'charcoal')
    fr=P(4,5,8,14); R=.09
    T=lambda a,c,r=R,m='red_bright': b.cyl(a,c,r,m,n=fr)
    b.cyl((-1.05,-1.7,.82),(1.05,-1.7,.82),.08,'silver',n=fr)
    bb=(0,-.3,.78); seat=(0,-.55,1.95); head=(0,1.22,2.25)
    T((0,-1.7,.82),bb); T(bb,(0,-.62,2.12)); T(seat,head); T(bb,head,.11); T((0,-1.7,.82),seat,.07)
    T((0,1.28,2.02),(0,1.18,2.82),.1,'gold')
    for s in (-1,1):
        if b.lv: b.tube([(s*.04,1.24,2.2),(s*.22,1.42,1.7),(s*.22,1.75,.85)],.07,'gold')
        elif s>0: b.cyl((0,1.25,2.2),(0,1.75,.85),.1,'gold',n=4)
    b.cyl((-.3,1.75,.85),(.3,1.75,.85),.07,'silver',n=fr)
    b.box((0,-.65,2.17),(.48,.78,.2),'charcoal',.08)
    b.tube([(-.8,.98,2.86),(-.55,1.16,2.92),(0,1.18,2.8),(.55,1.16,2.92),(.8,.98,2.86)],.07,'gold')
    for s in ((-1,1) if b.lv else ()): b.cyl((s*.62,1.11,2.91),(s*.96,.87,2.85),.11,'red_deep',n=P(6,8,12,20))
    b.cyl((0,1.25,2.45),(0,1.62,2.45),.06,'gold',n=fr); lamp(b,(0,1.62,2.45),.2)
    # drivetrain
    b.cyl((-.34,-.3,.78),(.34,-.3,.78),.07,'silver',n=fr)
    b.cyl((.12,-.3,.78),(.19,-.3,.78),.36,'gold',n=P(8,10,18,32))
    for s,a in (((-1,.7),(1,.7+PI)) if b.lv else ()):
        end=(s*.34,-.3+.34*math.cos(a),.78+.34*math.sin(a))
        b.cyl((s*.34,-.3,.78),end,.05,'silver',n=fr)
        b.box((end[0]+s*.13,end[1],end[2]),(.3,.3,.1),'charcoal',.02)
    if b.lv>=1:
        T((.15,-.3,1.12),(.15,-1.7,.95),.03,'charcoal'); T((.15,-.3,.44),(.15,-1.7,.7),.03,'charcoal')
        for s in (-1,1): b.box((s*.6,-1.7,1.12),(.14,.5,.62),'gold',.03)
    else:
        b.box((0,-1.7,1.1),(1.3,.2,.6),'gold')
    b.box((0,-1.7,1.42),(1.6,1.6,.16),'charcoal',.04)
    b.box((0,-1.74,2.2),(1.8,1.55,1.45),'red',.16)
    b.box((0,-1.74,2.98),(1.9,1.65,.2),'gold',.08)
    b.box((0,-1.74,3.15),(1.4,1.2,.16),'red_deep',.06)
    if b.lv: b.ball((0,-1.74,3.28),.16,'gold_glow')
    else: b.box((0,-1.74,3.31),(.3,.3,.18),'gold_glow')
    if b.lv>=1:
        for z in (1.56,2.82): b.box((0,-1.74,z),(1.86,1.61,.1),'gold',.02)
    for s in ((-1,1) if b.lv>=2 else ()): emblem(b,(s*.9,-1.74,2.2),.46,'x',s)
    emblem(b,(0,-2.515,2.2),.42,'y',-1)
    if b.lv>=2:
        for s in (-1,1):
            for y in (-2.45,-1.03): b.box((s*.86,y,2.2),(.14,.14,1.4),'gold',.03)
        for s in (-1,1):
            b.tube([(s*1.05,-2.6+.0,1.35),(s*1.05,-2.3,1.73),(s*1.05,-1.7,1.86),(s*1.05,-1.1,1.73),(s*1.05,-.82,1.35)],.07,'red')
            b.tube([(s*1.05,-1.7,1.86),(s*.7,-1.7,1.6),(s*.6,-1.7,1.35)],.05,'gold')
    if b.lv==3:
        b.ball((.55,1.07,3.0),.12,'gold',n=14,m=8); b.box((.55,1.09,2.93),(.07,.07,.12),'silver')
        for s in (-1,1):
            for z in (1.56,2.82):
                studs(b,(s*.93,-2.4,z),(s*.93,-1.08,z),9,.032)
                studs(b,(-.85,-1.74+s*.805,z),(.85,-1.74+s*.805,z),10,.032)
        for i in range(10): b.ball((.19,-.3+.29*math.cos(i*PI/5),.78+.29*math.sin(i*PI/5)),.045,'charcoal',n=8,m=4)
        b.tube([(0,1.32,2.3),(.12,1.0,1.9),(.1,.2,1.3),(.06,-.25,1.0)],.025,'charcoal')

def windows_side(b,x,panels,z0,z1,s):
    for y0,y1,y0t,y1t in panels:
        b.prism([(y0,z0),(y1,z0),(y1t,z1),(y0t,z1)],min(x*s,(x+.06)*s),max(x*s,(x+.06)*s),'yz','glass')

def veh03_car(b):
    P=b.pick
    for y in (-2.85,2.85): axle(b,y,.86,2.08,.6)
    b.box((0,0,1.55),(4.15,8.9,1.45),'red',.45)
    b.prism([(-4.3,2.2),(2.0,2.2),(.95,3.34),(-3.95,3.34)],-1.9,1.9,'yz','cream')
    b.box((0,-1.5,3.36),(3.9,5.1,.18),'red_bright',.08)
    for s in (-1,1):
        windows_side(b,1.89,P([(-3.85,1.5,-3.6,.75)],[(-3.85,-1.45,-3.6,-1.45),(-1.2,1.55,-1.2,.75)],
            [(-3.85,-2.45,-3.6,-2.45),(-2.25,-.6,-2.25,-.6),(-.4,1.55,-.4,.75)],
            [(-3.85,-2.45,-3.6,-2.45),(-2.25,-.6,-2.25,-.6),(-.4,1.55,-.4,.75)]),2.4,3.18,s)
    b.prism([(1.9,2.4),(1.99,2.45),(1.1,3.22),(1.0,3.16)],-1.65,1.65,'yz','glass')
    b.box((0,-4.14,2.75),(3.1,.1,.7),'glass').rotate('x',-17,(0,-4.14,2.75))
    for y in (-4.45,4.45):
        b.box((0,y,1.08),(4.3,.34,.42),'gold',.14)
    for s in (-1,1):
        lamp(b,(s*1.45,4.43,1.78),.36)
        b.box((s*1.55,-4.47,1.75),(.62,.14,.4),'red_bright',.04)
        if b.lv>=1:
            b.tube([(s*1.9,1.7,2.25),(s*2.28,1.75,2.42)],.07,'charcoal')
            b.box((s*2.3,1.75,2.52),(.2,.36,.3),'red_deep',.07)
    b.box((0,4.46,1.62),(1.5,.1,.62),'charcoal',.02)
    if b.lv>=2:
        for i in range(P(0,0,4,7)):
            x=-.62+1.24*i/(P(1,1,3,6)); b.box((x,4.52,1.62),(.07,.06,.54),'silver',k=0)
        for y in (-2.85,2.85):
            for s in (-1,1):
                arc=[(s*2.1,y+1.08*math.cos(PI*i/P(1,1,8,16)),.86+1.08*math.sin(PI*i/P(1,1,8,16))) for i in range(P(1,1,8,16)+1)]
                b.tube(arc,.13,'red_deep')
        emblem(b,(2.075,-1.0,1.52),.45,'x',1); emblem(b,(-2.075,-1.0,1.52),.45,'x',-1)
    # roof rack and cargo
    for s in (-1,1):
        b.box((s*1.5,-1.5,3.62),(.13,4.6,.13),'gold',.03)
        for y in P((-3.6,.6),(-3.6,.6),(-3.6,-1.5,.6),(-3.6,-2.2,-.8,.6)): b.box((s*1.5,y,3.5),(.13,.13,.26),'gold')
    for y in P((-2.55,-.5),(-2.55,-1.0,0.0),(-3.6,-2.55,-1.0,0.0,.6),(-3.6,-2.55,-1.75,-1.0,0.0,.6)): b.box((0,y,3.62),(3.05,.12,.1),'gold')
    b.box((-.62,-2.55,3.82),(1.5,1.6,.36),'wood',.08)
    b.box((.85,-1.0,3.8),(1.25,1.5,.32),'cream',.1)
    b.box((-.6,.0,3.79),(1.3,1.1,.3),'veg',.1)
    if b.lv>=1:
        for c,s in (((-.62,-2.55,3.82),(1.5,1.6,.36)),((.85,-1.0,3.8),(1.25,1.5,.32)),((-.6,0,3.79),(1.3,1.1,.3))):
            b.box((c[0],c[1],c[2]),(s[0]+.05,.12,s[2]+.04),'red_bright'); 
            if b.lv>=2: b.box(c,(.12,s[1]+.05,s[2]+.04),'red_bright')
    if b.lv==3:
        for s in (-1,1):
            for y in (-.3,-2.35): b.box((s*2.07,y,1.8),(.09,.36,.09),'gold',.02,k=2)
            for y in (.3,-1.75): b.box((s*2.075,y,1.45),(.03,.04,.8),'red_deep',k=0)
            b.box((s*2.075,0,1.86),(.05,8.0,.09),'gold',.02,k=1)
            b.box((s*1.7,0,.9),(.55,3.3,.18),'charcoal',.07)
            b.tube([(s*.3,2.0,2.3),(s*1.15,1.55,2.75)],.03,'charcoal')
        studs(b,(-1.9,4.62,1.08),(1.9,4.62,1.08),14,.045,'gold_glow',8)
        studs(b,(-1.9,-4.62,1.08),(1.9,-4.62,1.08),14,.045,'gold_glow',8)
        b.box((0,-4.5,1.45),(1.2,.08,.36),'white',.02)
        b.cyl((1.3,-4.3,.95),(1.3,-4.65,.95),.15,'silver',n=20)
        for i in range(12): b.box((-1.65+i*.3,1.0-5.0*0,3.47),(.12,.12,.05),'gold_glow',.02,k=1)

def chassis(b,y0,y1,w,z,axles):
    b.box((0,(y0+y1)/2,z),(w,y1-y0,.45),'charcoal',.08)
    for y,r in axles if b.lv else []:
        b.box((0,y,(z+r)/2),(w*.55,.4,abs(z-r)+.2),'charcoal')

def cab(b,y0,y1,w,z0,z1,body,band,slope=.35,nose=True):
    b.box((0,(y0+y1)/2,(z0+z1)/2-.35),(w,y1-y0,z1-z0-.7),body,.35)
    b.prism([(y0,z1-.9),(y1-.02,z1-.9),(y1-slope-.02,z1),(y0,z1)],-w/2+.12,w/2-.12,'yz',body)
    g0=z0+(z1-z0)*.48; g1=z1-.3
    b.box((0,y1+.0,(g0+z1-.9)/2),(w*.82,.1,z1-.9-g0),'glass')
    b.prism([(y1-.04,z1-.9),(y1+.05,z1-.87),(y1-slope*.62+.05,g1),(y1-slope*.62-.04,g1)],-w*.4,w*.4,'yz','glass')
    for s in (-1,1):
        x=s*(w/2)
        b.box((x,y1-1.0,(g0+z1-.8)/2),(.09,1.4,z1-.8-g0),'glass')
        if b.lv or nose: b.box((x,(y0+y1)/2,z0+.95),(.1,y1-y0-.3,.45),band)
        if nose: lamp(b,(s*w*.33,y1+.02,z0+.55),.3,ln=6)
        if b.lv>=1:
            b.tube([(x-s*.1,y1-.25,g0+.2),(x+s*.3,y1-.05,g0+.3)],.07,'charcoal')
            b.box((x+s*.34,y1-.05,g0+.5),(.18,.28,.8),'charcoal',.06)
        if b.lv>=2:
            b.box((x+s*.01,y1-1.75,g0-.4),(.1,.34,.1),'gold',.02)
            b.box((x,y1-1.95,(z0+z1)/2-.2),(.05,.05,z1-z0-1.1),'charcoal',k=0)
    if nose: b.box((0,y1+.0,z0+.55),(w*.42,.12,.55),'charcoal',.02)
    if b.lv>=2 and nose:
        for i in range(P_(b,0,0,3,5)): b.box((0,y1+.07,z0+.36+i*.38/(P_(b,1,1,2,4))),(w*.4,.05,.06),'silver',k=0)
        b.box((0,y1-slope-.05,z1),(w*.75,.45,.16),band,.06)
    if b.lv==3:
        for s in (-1,1):
            b.tube([(s*w*.12,y1+.1,g0+.05),(s*w*.3,y1-.12,g0+.75)],.035,'charcoal')
            b.cyl((s*w*.33,y1-slope-.2,z1-.02),(s*w*.33,y1-slope-.2,z1+.14),.11,'gold_glow',n=14)

def P_(b,*a): return a[b.lv]

def bumper(b,y,w,z,h=.55):
    b.box((0,y,z),(w,.45,h),'gold',.16)
    if b.lv==3:
        studs(b,(-w/2+.2,y+(.23 if y>0 else -.23),z),(w/2-.2,y+(.23 if y>0 else -.23),z),12,.065,'silver',8)

def veh04_smalltruck(b):
    ax=[(3.7,1.05),(-3.3,1.05)]
    for y,r in ax: axle(b,y,r,2.4,.7)
    chassis(b,-5.3,5.3,3.4,1.35,ax)
    cab(b,2.35,5.4,5.0,1.35,4.95,'white','red_bright',.45)
    bumper(b,5.38,5.2,1.3)
    b.box((0,-1.65,3.75),(5.15,7.6,4.1),'white',.22)
    for s in (-1,1):
        b.box((s*2.58,-1.65,3.45),(.08,7.3,.95),'red',.02,k=0)
        if b.lv>=1:
            for z in (2.86,4.04): b.box((s*2.59,-1.65,z),(.08,7.3,.14),'gold',k=0)
        emblem(b,(s*2.61,-1.65,3.55),1.1,'x',s,'red_deep')
        b.box((s*1.9,-5.42,1.95),(.6,.14,.35),'red_bright',.04)
    b.box((0,-5.45,1.3),(4.8,.3,.35),'gold',.1)
    if b.lv>=1:
        b.box((0,-5.45,3.7),(4.3,.08,3.5),'silver')
        b.box((0,-5.5,3.7),(.1,.06,3.5),'charcoal')
    if b.lv>=2:
        for s in (-1,1):
            for y in (-5.42,2.12):
                b.box((s*2.55,y,3.75),(.16,.16,4.12),'silver',.04)
            b.box((s*2.55,-1.65,5.72),(.18,7.6,.18),'silver',.04)
            b.box((s*2.55,-1.65,1.76),(.18,7.6,.18),'silver',.04)
            for y in (3.7,-3.3):
                arc=[(s*2.4,y+1.3*math.cos(PI*i/P_(b,1,1,8,16)),1.05+1.3*math.sin(PI*i/P_(b,1,1,8,16))) for i in range(P_(b,1,1,8,16)+1)]
                b.tube(arc,.14,'charcoal')
            b.box((s*1.0,-5.55,3.4),(.12,.14,1.1),'gold',.03)
    if b.lv==3:
        for s in (-1,1):
            studs(b,(s*2.575,-5.2,1.98),(s*2.575,1.9,1.98),22,.05,'silver',8)
            studs(b,(s*2.575,-5.2,5.52),(s*2.575,1.9,5.52),22,.05,'silver',8)
            for y in (-4.2,.9): b.tube([(s*2.62,y,3.05),(s*2.63,y+.2,3.5),(s*2.62,y,3.95)],.05,'gold_glow')
            b.cyl((s*1.55,-1.4,1.3),(s*1.55,.4,1.3),.45,'silver',n=28)
        for x in (-1.4,0,1.4): b.ball((x,4.55,4.96),.12,'orange',n=14,m=8)

def snowflake(b,x,y,z,r,s):
    if b.lv==0: return
    for i in range(3):
        a=i*PI/3
        d=(math.cos(a),math.sin(a))
        b.cyl((x,y-r*d[0],z-r*d[1]),(x,y+r*d[0],z+r*d[1]),.08,'cyan',n=P_(b,0,4,8,10))
    if b.lv==3:
        for i in range(6):
            a=i*PI/3; c=(y+r*.6*math.cos(a),z+r*.6*math.sin(a))
            for d in (-1,1):
                t=a+d*.8
                b.cyl((x,c[0],c[1]),(x,c[0]+r*.3*math.cos(t),c[1]+r*.3*math.sin(t)),.055,'cyan',n=P_(b,0,0,6,8))
        b.cyl((x-s*.02,y,z),(x+s*.08,y,z),r*.18,'white',n=P_(b,0,0,10,18))

def veh05_reefer(b):
    ax=[(4.95,1.15),(-3.3,1.15),(-5.5,1.15)]
    for y,r in ax: axle(b,y,r,2.6,.8,heavy=1,hub=b.lv>0)
    chassis(b,-6.5,6.4,3.7,1.55,ax)
    cab(b,3.25,6.55,5.5,1.5,5.4,'white','cyan',.85)
    bumper(b,6.52,5.7,1.45)
    b.box((0,-1.85,4.15),(5.8,9.6,4.6),'white',.35)
    b.box((0,2.05,6.35),(4.4,1.8,.9),'silver',.22)
    b.box((0,2.93,6.35),(3.6,.12,.55),'cyan')
    for s in (-1,1):
        if b.lv: b.box((s*2.22,2.05,6.35),(.1,1.3,.5),'cyan')
        b.box((s*2.91,-1.85,2.65),(.08,9.2,.6),'cyan',k=0)
        snowflake(b,s*2.93,-1.85,4.5,1.25,s)
        if b.lv==0: b.box((s*2.92,-1.85,4.5),(.08,1.6,1.6),'cyan')
        b.box((s*2.1,-6.7,2.3),(.6,.14,.36),'red_bright',.04)
    b.box((0,-6.67,4.15),(5.0,.12,4.0),'silver')
    for i in range(P_(b,0,4,9,14)):
        b.box((0,-6.75,2.3+i*3.7/P_(b,1,4,9,14)),(4.9,.08,.09),'charcoal',k=0)
    b.box((0,-6.68,1.55),(5.4,.3,.35),'gold',.1)
    if b.lv>=2:
        for x in (-1.0,1.0):
            b.cyl((x,2.05,6.75),(x,2.05,6.86),.62,'charcoal',n=P_(b,0,0,14,28))
            for i in range(P_(b,0,0,4,7)):
                b.box((x+.3,2.05,6.88),(.55,.16,.04),'silver',k=0).rotate('z',360*i/P_(b,1,1,4,7),(x,2.05,6.88))
            b.cyl((x,2.05,6.85),(x,2.05,6.92),.13,'cyan',n=P_(b,0,0,8,16))
        for s in (-1,1):
            for z in (1.95,6.37): b.box((s*2.86,-1.85,z),(.18,9.6,.18),'silver',.05)
            for y in (-6.6,2.9): b.box((s*2.86,y,4.15),(.18,.18,4.55),'silver',.05)
            for y,r in ax:
                m=P_(b,1,1,6,11)
                b.tube([(s*2.6,y+1.32*math.cos(PI*i/m),r+1.32*math.sin(PI*i/m)) for i in range(m+1)],.13,'silver')
        b.box((0,-6.82,2.35),(.5,.14,.14),'gold',.03)
    if b.lv==3:
        for s in (-1,1):
            for z in (2.0,6.3): studs(b,(s*2.94,-6.3,z),(s*2.94,2.6,z),18,.05,'silver',8)
            for i in range(14): b.box((s*2.92,-6.1+i*.62,5.95),(.07,.22,.12),'cyan',.02,k=0)
            b.cyl((s*1.7,.0,1.5),(s*1.7,2.2,1.5),.5,'silver',n=28)
            for y in (.35,1.85): b.torus((s*1.7,y,1.5),.5,.06,'charcoal',(0,1,0),n=28,s=6)
        for i in range(8): b.box((-1.6+i*.46,2.97,6.35),(.08,.07,.56),'white',.02,k=1)
        for x in (-1.6,0,1.6): b.ball((x,5.3,5.42),.12,'cyan',n=14,m=8)

def veh06_container(b):
    ax=[(6.6,1.25),(2.3,1.25),(-4.4,1.25),(-6.95,1.25)]
    for y,r in ax: axle(b,y,r,2.85,.9,heavy=2 if b.lv==3 else 1,hub=b.lv>0)
    chassis(b,-8.2,8.0,3.8,2.15,ax)
    cab(b,4.0,8.05,6.2,2.0,6.7,'red','gold',.55)
    bumper(b,8.0,6.4,1.85,.7)
    b.box((0,-2.55,5.1),(6.1,11.3,5.4),'gold',.12,k=P_(b,0,0,1,2))
    n=P_(b,0,2,8,18)
    for i in range(n):
        y=-8.2+11.3*(i+.5)/n
        for s in (-1,1): b.box((s*3.07,y,5.1),(.12,11.3/n*.5,5.0),'gold_dark',.04,k=0)
        if b.lv==3: b.box((0,y,7.79),(5.6,11.3/n*.5,.07),'gold_dark',k=0)
    for s in (-1,1):
        emblem(b,(s*3.14,-2.55,5.1),1.55,'x',s)
        if b.lv==0: b.box((s*3.08,-2.55,5.1),(.1,2.6,2.6),'red')
        b.box((s*2.2,-8.22,2.2),(.8,.2,.4),'red_bright',.05)
        if b.lv>=1:
            b.cyl((s*2.3,3.55,2.0),(s*2.3,3.55,7.2),.28,'silver',n=P_(b,0,8,14,24))
            b.box((s*2.0,3.55,2.2),(.65,.4,.34),'charcoal')
    b.box((0,-8.22,1.95),(5.4,.2,.3),'charcoal',.05)
    if b.lv>=2:
        for x in (-1.5,1.5): b.box((x,-8.23,5.1),(.14,.1,5.1),'silver')
    if b.lv>=2:
        for s in (-1,1):
            for y in (-8.18,3.08): b.box((s*3.02,y,5.1),(.26,.26,5.45),'red_deep',.06)
            for z in (2.45,7.72): b.box((s*3.02,-2.55,z),(.24,11.35,.2),'red_deep',.05)
            b.cyl((s*2.45,3.2,1.85),(s*2.45,5.2,1.85),.62,'silver',n=P_(b,0,0,12,28))
            b.box((s*2.55,5.2,1.55),(.9,.7,.16),'silver',.04)
    if b.lv==3:
        for s in (-1,1):
            for x in (.7,2.2): b.cyl((s*x,-8.24,2.7),(s*x,-8.24,7.5),.07,'silver',n=12)
            for z in (3.4,4.8): b.box((s*.9,-8.3,z),(.6,.1,.12),'charcoal',.03,k=2)
            for i in range(3): b.torus((s*2.3,3.55,6.0+i*.4),.3,.045,'charcoal',n=24,s=6)
            studs(b,(s*3.16,-7.9,2.45),(s*3.16,2.8,2.45),18,.06,'gold',8)
            studs(b,(s*3.16,-7.9,7.72),(s*3.16,2.8,7.72),18,.06,'gold',8)
            for y in (3.6,4.9): b.torus((s*2.45,y,1.85),.62,.06,'gold',(0,1,0),n=28,s=6)
        b.box((0,6.0,6.75),(3.6,1.2,.35),'red_deep',.14)
        for x in (-2,-1,0,1,2): b.ball((x,7.4,6.72),.14,'orange',n=14,m=8)

def veh07_18wheeler(b):
    ax=[(9.3,1.35),(4.6,1.35),(1.75,1.35),(-6.9,1.35),(-9.7,1.35)]
    for y,r in ax:
        if b.lv==1 and y<9:          # rear axles: plain 12-seg tyres
            b.cyl((-3.1,y,r),(3.1,y,r),.2,'silver',n=6)
            for s in (-1,1): b.cyl((s*3.1-.5,y,r),(s*3.1+.5,y,r),r,'charcoal',n=12)
        else: axle(b,y,r,3.1,1.0,heavy=2,hub=(b.lv>0 or y>9))
    chassis(b,-10.8,10.6,3.9,2.35,ax)
    cab(b,3.6,7.5,6.3,2.3,7.4,'red','gold',.5,nose=False)
    b.box((0,8.95,3.5),(4.3,3.1,2.3),'red',.55)
    b.box((0,10.52,3.4),(3.1,.14,1.9),'silver',.04)
    for i in range(P_(b,0,3,7,11)):
        b.box((-1.3+2.6*i/(P_(b,2,3,7,11)-1),10.6,3.4),(.11,.1,1.75),'charcoal',k=0)
    bumper(b,10.75,6.6,2.0,.7)
    if b.lv: b.box((0,10.55,1.95),(3.0,.3,.4),'charcoal')
    for s in (-1,1):
        if b.lv:
            b.box((s*2.55,9.3,3.0),(1.0,3.0,.4),'red_deep',.15)
            b.box((s*2.1,9.3,3.0),(.5,2.6,.3),'red_deep')
            b.box((s*2.6,10.6,2.9),(.3,.4,.3),'charcoal')
        if b.lv in (1,2): b.box((s*2.6,10.75,2.9),(.55,.2,.55),'lamp')
        else: lamp(b,(s*(2.6 if b.lv else 1.7),10.75 if b.lv else 10.45,2.9),.34,ln=6)
        b.cyl((s*3.05,3.6,2.3),(s*3.05,3.6,8.25),.3,'silver',n=P_(b,6,6,14,24))
        if b.lv: b.box((s*2.65,3.6,3.0),(.8,.3,.3),'charcoal')
    # mega trailer
    b.box((0,-4.1,5.95),(6.6,14.6,5.3),'red',.3)
    b.box((0,2.3,2.98),(2.6,1.4,1.0),'charcoal')
    for s in (-1,1):
        if b.lv: b.box((s*3.32,-4.1,4.1),(.1,14.0,.5),'gold',k=0)
        if b.lv>=2: b.box((s*3.32,-4.1,7.9),(.1,14.0,.3),'gold',k=0)
        if b.lv>=2: emblem(b,(s*3.36,-4.1,6.1),1.6,'x',s,'red_deep')
        if b.lv==1: b.box((s*3.34,-4.1,6.0),(.1,2.8,2.8),'gold')
        if b.lv==0: b.box((s*3.34,-4.1,6.0),(.1,2.8,2.8),'gold')
        if b.lv: b.box((s*2.3,-11.42,3.7),(.8,.2,.45),'red_bright',.05)
    if b.lv:
        b.box((0,-11.3,2.5),(5.8,.3,.4),'charcoal',.08)
        b.box((0,-11.22,3.0),(4.2,.22,.85),'charcoal')
    if b.lv>=1:
        b.box((0,-11.42,6.0),(.14,.1,4.9),'gold')
        for x in (-2.6,2.6): b.box((x,10.95,2.65),(.22,.22,1.4),'silver',.05)
        b.box((0,10.95,3.25),(5.4,.2,.22),'silver',.05)
    if b.lv>=2:
        for x in (-1.6,0,1.6): b.box((x,10.95,2.65),(.16,.16,1.25),'silver',.04)
        for s in (-1,1):
            for y in (-11.3,3.1): b.box((s*3.22,y,5.95),(.3,.3,5.35),'gold',.08)
            for z in (3.4,8.52): b.box((s*3.22,-4.1,z),(.22,14.5,.18),'gold_dark',.05)
            for y in ((-9.0,.0) if b.lv==2 else (-9.0,-6.6,.0,1.0)):
                b.box((s*3.32,y,6.0),(.08,.2,3.2),'gold_dark',.02,k=0)
            b.cyl((s*2.6,5.8,2.0),(s*2.6,8.0,2.0),.6,'silver',n=P_(b,0,0,14,24))
            b.box((s*1.95,6.9,2.15),(.9,.4,.3),'charcoal')
            b.box((s*1.6,-.6,2.0),(.3,.3,1.0),'silver',.05)
    if b.lv==3:
        for s in (-1,1):
            studs(b,(s*3.3,-10.9,3.7),(s*3.3,2.7,3.7),20,.06,'gold',6)
            for i in range(3): b.torus((s*3.05,3.6,6.6+i*.4),.32,.05,'charcoal',n=20,s=4)
            b.tube([(s*1.0,10.5,4.6),(s*1.05,9.0,4.72),(s*.9,7.6,4.7)],.06,'gold')
        b.box((0,5.2,7.55),(4.2,1.8,.35),'red_deep',.14)
        for x in (-2.2,-1.1,0,1.1,2.2): b.ball((x,6.9,7.42),.13,'orange',n=10,m=6)
        b.ball((0,10.0,4.7),.22,'gold_glow',n=16,m=10)

def hull(b,sections,mat,npts):
    """sections: (y, half_width, z_keel, z_deck). Deck closed, sides flare, keel narrow."""
    rings=[]
    for y,hw,z0,z1 in sections:
        prof=[(1.0,1.0),(.97,.62),(.82,.25),(.5,0),(-.5,0),(-.82,.25),(-.97,.62),(-1.0,1.0)]
        if npts==6: prof=[(1,1),(.9,.45),(.5,0),(-.5,0),(-.9,.45),(-1,1)]
        if npts==12: prof=[(1,1),(1.0,.82),(.97,.62),(.91,.42),(.82,.25),(.5,0),(-.5,0),(-.82,.25),(-.91,.42),(-.97,.62),(-1.0,.82),(-1,1)]
        rings.append([(a*hw,y,z0+(z1-z0)*c) for a,c in prof])
    return b.loft(rings,mat)

def interp(tab,y):
    if y<=tab[0][0]: return tab[0][1:]
    for p,q in zip(tab,tab[1:]):
        if y<=q[0]:
            t=(y-p[0])/(q[0]-p[0]); return tuple(p[i]+(q[i]-p[i])*t for i in range(1,len(p)))
    return tab[-1][1:]

def smooth_secs(keys,n):
    y0,y1=keys[0][0],keys[-1][0]
    ys=sorted(set([k[0] for k in keys]+[y0+(y1-y0)*i/n for i in range(n+1)])) if n else [k[0] for k in keys]
    return [(y,*interp(keys,y)) for y in ys]

def deck_rail(b,keys,inset,h,mat,posts):
    if b.lv==0:
        b.loft([[(hw*1.03,y,z1-.12),(hw*1.03,y,z1+h*.8),(-hw*1.03,y,z1+h*.8),(-hw*1.03,y,z1-.12)] for y,hw,z0,z1 in keys],mat); return
    pts=[]
    ys=[keys[0][0]+(keys[-1][0]-keys[0][0])*i/posts for i in range(posts+1)]
    for s in (-1,1):
        side=[]
        for y in ys:
            hw,z0,z1=interp(keys,y); side.append((s*max(hw-inset,.04),y,z1))
        for a,c in zip(side,side[1:]):
            b.cyl((a[0],a[1],a[2]+h),(c[0],c[1],c[2]+h),.07,mat,n=P_(b,4,5,6,8))
        for p in side:
            b.cyl((p[0],p[1],p[2]-.1),(p[0],p[1],p[2]+h+.06),.06,mat,n=P_(b,4,5,6,8))

def veh08_riverboat(b):
    keys=[(-6.25,1.5,.55,2.1),(-4.8,2.45,.1,1.6),(-2.0,2.85,0,1.4),(1.5,2.85,0,1.4),(3.8,2.25,.15,1.65),(5.3,1.1,.75,2.35),(6.25,.16,2.2,3.15)]
    hull(b,smooth_secs(keys,P_(b,0,0,14,30)),'wood',P_(b,6,8,8,12))
    deck_rail(b,keys,.1,.14 if b.lv==0 else .18,'red_bright',P_(b,5,5,9,14))
    b.tube([(0,5.5,2.3),(0,6.0,2.95),(0,6.2,3.45)],.2,'red_bright',r_end=.09)
    b.ball((0,6.18,3.48),.18,'gold')
    # canopy
    m=P_(b,4,6,12,20)
    arch=[(2.25*math.cos(PI*i/m),2.55+1.25*math.sin(PI*i/m)) for i in range(m+1)]
    arch+=[(2.07*math.cos(PI*i/m),2.55+1.08*math.sin(PI*i/m)) for i in range(m,-1,-1)]
    b.prism(arch,-3.7,.5,'xz','bamboo')
    for s in (-1,1):
        for y in (-3.5,.3): b.cyl((s*2.16,y,1.3),(s*2.16,y,2.62),.11,'wood_dark',n=P_(b,4,6,10,14))
    ribs=P_(b,0,2,4,7)
    for i in range(ribs):
        y=-3.7+4.2*i/(ribs-1)
        b.tube([(2.27*math.cos(PI*k/m),y,2.55+1.27*math.sin(PI*k/m)) for k in range(m+1)],.08,'wood_dark')
    if b.lv==3:
        for i in range(1,12):
            a=PI*i/12
            b.cyl((2.27*math.cos(a),-3.7,2.55+1.27*math.sin(a)),(2.27*math.cos(a),.5,2.55+1.27*math.sin(a)),.035,'gold_dark',n=8)
    # bow lantern
    b.cyl((0,4.55,1.5),(0,4.55,4.45),.09,'wood_dark',n=P_(b,4,6,10,14))
    b.cyl((0,4.55,4.35),(0,5.15,4.35),.06,'wood_dark',n=P_(b,4,5,8,10))
    b.cyl((0,5.08,4.4),(0,5.08,4.0),.03,'gold',n=4)
    b.ball((0,5.08,3.72),.36,'red_bright',n=P_(b,6,8,14,24),m=P_(b,3,4,8,14),sc=(1,1,.95))
    for z in ((4.04,3.4) if b.lv else ()): b.cyl((0,5.08,z-.06),(0,5.08,z+.06),.2,'gold',n=P_(b,6,8,12,20))
    b.cyl((0,4.55,4.42),(0,4.55,4.6),.14,'gold',n=P_(b,6,8,12,20))
    crate(b,(-.9,1.6,1.85),(1.5,1.3,.95),'veg')
    crate(b,(.9,1.7,1.8),(1.4,1.3,.85),'sea')
    crate(b,(0,3.0,1.95),(1.5,1.0,.8),'carrot')
    if b.lv: crate(b,(-.1,1.65,2.65),(1.2,1.0,.7),'meat')
    b.tube([(.6,-5.2,2.05),(1.3,-5.9,1.5),(2.2,-6.2,.6)],.09,'wood_dark')
    b.box((2.3,-6.2,.45),(.34,.12,.7),'wood_dark',.04)
    if b.lv>=2:
        for s in (-1,1):
            for y in (-3.4,-1.6,.2,2.0):
                hw,z0,z1=interp(keys,y); b.box((s*(hw-.02),y,z1-.35),(.12,1.1,.2),'gold',.04)
        emblem(b,(2.84,-.3,.95),.4,'x',1); emblem(b,(-2.84,-.3,.95),.4,'x',-1)
        b.tube([(0,5.08,3.42),(0,5.08,3.0)],.07,'gold')
    if b.lv==3:
        for i in range(9): b.box((0,-5.4+i*.2+ (i>4)*5.6,interp(keys,-5.4+i*.2+(i>4)*5.6)[2]),(interp(keys,-5.4+i*.2+(i>4)*5.6)[0]*1.6,.14,.08),'wood_light',k=0)
        for i in range(8):
            a=i*PI/4
            b.tube([(.37*math.cos(a)*math.cos(t),5.08+.37*math.sin(a)*math.cos(t),3.72+.35*math.sin(t)) for t in (-1.0,-.5,0,.5,1.0)],.02,'gold_glow')
        for s in (-1,1):
            for y in (-2.6,-.9,.9):
                hx=interp(keys,y)[0]*.975+.03
                b.torus((s*hx,y,.95),.3,.09,'charcoal',(1,0,0),n=20,s=8)
                b.cyl((s*hx,y,1.2),(s*(hx-.12),y,interp(keys,y)[2]-.05),.035,'cream',n=6)

def rails_box(b,x,y0,y1,z,h,posts,mat='silver'):
    for s in (-1,1):
        rail(b,[(s*x,y0+(y1-y0)*i/posts) for i in range(posts+1)],z-.1,z+h,.055,mat)

def portholes(b,x,ys,z):
    for s in (-1,1):
        for y in ys:
            b.cyl((s*(x-.25),y,z),(s*(x+.05),y,z),.24,'gold',n=P_(b,6,8,8,20))
            if b.lv>=1: b.cyl((s*x,y,z),(s*(x+.09),y,z),.16,'glass',n=P_(b,6,8,8,20))

def window_row(b,w,y0,y1,z,h,cols_front,cols_side):
    for i in range(cols_front):
        x=-w/2+w*(i+.5)/cols_front
        b.box((x,y1,z),(w/cols_front*.72,.1,h),'glass')
    for s in (-1,1):
        for i in range(cols_side):
            y=y0+(y1-y0)*(i+.5)/cols_side
            b.box((s*w/2,y,z),(.1,(y1-y0)/cols_side*.7,h),'glass')

def veh09_trawler(b):
    keys=[(-7.75,2.5,.5,2.8),(-6.0,3.1,.05,2.6),(-2.0,3.35,0,2.5),(2.5,3.3,0,2.55),(5.2,2.45,.2,2.95),(6.8,1.3,.8,3.35),(7.75,.15,1.7,3.7)]
    hull(b,smooth_secs(keys,P_(b,0,0,14,28)),'navy',P_(b,6,8,8,12))
    band=[(y,hw*1.012,z0+(z1-z0)*.64,z0+(z1-z0)*.86) for y,hw,z0,z1 in smooth_secs(keys,P_(b,0,0,14,28))]
    b.loft([[(hw,y,a),(hw,y,c),(-hw,y,c),(-hw,y,a)] for y,hw,a,c in band],'orange')
    deck_rail(b,keys,.14,.62,'white',P_(b,4,6,11,18))
    b.box((0,-3.3,3.95),(4.3,3.7,3.0),'white',.25)
    b.box((0,-3.3,5.55),(4.7,4.1,.3),'orange',.12)
    window_row(b,4.3,-4.9,-1.45,4.5,.95,P_(b,1,3,3,4),P_(b,1,2,3,3))
    b.cyl((0,-4.4,5.5),(0,-4.4,7.6),.62,'red_bright',n=P_(b,8,12,18,32))
    b.cyl((0,-4.4,7.35),(0,-4.4,7.7),.7,'charcoal',n=P_(b,8,12,18,32))
    b.cyl((0,-2.4,5.6),(0,-2.4,8.2),.1,'silver',n=P_(b,4,6,10,14))
    b.cyl((-1.1,-2.4,7.4),(1.1,-2.4,7.4),.07,'silver',n=P_(b,4,5,8,10))
    for i,(x,y,m) in enumerate(((-1.3,.6,'white'),(1.3,.6,'cyan'),(-1.2,3.0,'cyan'),(1.2,3.0,'white'))):
        z=interp(keys,y)[2]+.65
        b.box((x,y,z),(1.9,1.9,1.4),m,.14)
        if b.lv>=1: b.box((x,y,z+.74),(1.96,1.96,.14),'silver',.04)
        if b.lv>=2:
            for d in (-.6,0,.6): b.box((x+d,y,z),(.16,1.98,1.2),'silver',.03,k=0)
    if b.lv>=2:
        portholes(b,3.26,(-4.5,-2.5,-.5,1.5),1.45)
        for s in (-1,1):
            b.torus((s*2.2,-3.0,3.55),.46,.13,'orange',(1,0,0),n=P_(b,0,0,14,28),s=P_(b,0,0,6,8))
        b.cyl((0,5.6,2.9),(0,5.6,4.3),.14,'charcoal',n=12)
        b.cyl((0,5.6,4.2),(0,3.6,4.9),.1,'gold',n=10)
        emblem(b,(0,-1.45,3.25),.5,'y',1)
        b.box((0,-4.4,6.6),(1.3,1.3,.28),'gold',.1)
        b.ball((0,-2.4,8.15),.14,'gold_glow')
    if b.lv==3:
        for s in (-1,1):
            for y in (-5.6,-3.6,-1.6,.4,2.4):
                hw=interp(keys,y)[0]
                b.torus((s*(hw+.06),y,1.45),.42,.14,'charcoal',(1,0,0),n=24,s=8)
                b.cyl((s*(hw+.02),y,1.85),(s*(hw-.05),y,2.6),.04,'cream',n=8)
            b.tube([(s*1.0,-2.4,7.4),(s*2.0,-3.3,5.65)],.022,'charcoal')
            studs(b,(s*2.19,-4.9,2.75),(s*2.19,-1.7,2.75),10,.06,'gold',8)
        b.tube([(0,-2.4,8.0),(0,1.0,5.9),(0,3.6,4.9)],.022,'charcoal')
        b.cyl((0,-2.4,7.8),(0,-1.9,7.8),.05,'silver',n=8)
        b.box((0,-1.9,7.8),(.9,.2,.16),'white',.05)
        b.torus((0,6.3,3.45),.45,.09,'silver',n=24,s=8)
        for i in range(4): b.cyl((0,6.3,3.45),(.45*math.cos(i*PI/2),6.3+.45*math.sin(i*PI/2),3.45),.05,'silver',n=8)
        b.cyl((0,6.3,3.0),(0,6.3,3.5),.1,'charcoal',n=12)

def veh10_oceanship(b):
    keys=[(-10.0,3.2,.7,4.0),(-8.5,4.0,.15,3.8),(-5.0,4.2,0,3.7),(3.0,4.2,0,3.7),(6.5,3.5,.1,3.9),(8.8,1.9,.5,4.25),(10.0,.2,1.6,4.6)]
    secs=smooth_secs(keys,P_(b,0,0,14,30))
    hull(b,secs,'red_deep',P_(b,6,8,8,12))
    b.loft([[(hw*1.014,y,z0+(z1-z0)*.3),(hw*1.014,y,z0+(z1-z0)*.45),(-hw*1.014,y,z0+(z1-z0)*.45),(-hw*1.014,y,z0+(z1-z0)*.3)] for y,hw,z0,z1 in secs],'gold')
    b.box((0,-7.35,5.0),(5.6,2.7,2.7),'white',.22)
    b.box((0,-7.55,7.2),(4.6,2.2,1.8),'white',.2)
    b.box((0,-7.2,8.4),(7.6,1.8,.7),'white',.16)
    b.box((0,-7.2,8.85),(5.0,2.0,.25),'red',.08)
    window_row(b,7.6,-8.1,-6.3,8.45,.38,P_(b,1,4,7,9),P_(b,1,1,2,3))
    window_row(b,5.6,-8.7,-6.0,5.6,.55,P_(b,0,3,5,7),P_(b,0,2,3,4))
    window_row(b,4.6,-8.65,-6.45,7.3,.55,P_(b,0,3,4,6),P_(b,0,1,3,3))
    b.cyl((0,-9.05,3.8),(0,-9.05,8.9),.62,'red_bright',n=P_(b,8,12,18,32))
    if b.lv: b.cyl((0,-9.05,8.6),(0,-9.05,9.2),.7,'gold',n=P_(b,8,12,18,32))
    b.cyl((0,-7.2,8.9),(0,-7.2,10.5),.11,'silver',n=P_(b,4,6,10,14))
    cols=[['red','orange','cyan'],['green','gold','purple']]
    for i,y in enumerate((-3.6,.6,4.8)):
        for j in (0,1):
            for k,x in enumerate(((0,) if b.lv==0 else (-1.75,1.75))):
                z=4.76+2.2*j; m=cols[(j+k)%2][(i+k)%3]; w=6.9 if b.lv==0 else 3.35
                b.box((x,y,z),(w,3.9,2.2),m,.08,k=P_(b,0,0,0,1))
                if b.lv>=2:
                    nr=P_(b,0,0,4,11)
                    for t in range(nr):
                        yy=y-1.75+3.5*t/(nr-1)
                        b.box((x+(1.68 if x>0 else -1.68),yy,z),(.09,.16,1.9),m,k=0)
                        if j==1 and b.lv==3: b.box((x,yy,z+1.11),(3.0,.16,.07),m,k=0)
                    for d in (-.7,.7): b.box((x+d,y+1.97,z),(.09,.07,1.9),'silver',k=0)
    deck_rail(b,keys,.12,.5,'silver',P_(b,4,6,8,18))
    if b.lv>=2:
        portholes(b,4.14,(-4,-2,0,2),2.75)
        for s in (-1,1):
            b.box((s*3.6,-7.2,8.05),(.3,1.6,.2),'silver',.05)
            emblem(b,(s*2.81,-7.35,4.6),.7,'x',s)
        b.cyl((-1.5,-7.2,9.6),(1.5,-7.2,9.6),.07,'silver',n=10)
        b.cyl((0,9.0,4.0),(0,9.0,6.0),.1,'silver',n=10)
        b.ball((0,-7.2,10.45),.16,'gold_glow')
        for s in (-1,1): b.torus((s*.0,10.0-1.0,4.45),.3,.08,'gold',(1,0,0),n=16,s=6) if s>0 else None
    if b.lv==3:
        for s in (-1,1):
            for y in (-1.5,2.7,-5.7):
                for x in (.25,3.45): b.cyl((s*x,y,3.5),(s*x,y,8.3),.07,'gold_dark',n=10)
            b.ball((s*3.6,-8.0,8.75),.28,'white',n=20,m=12)
            b.box((s*3.25,-9.2,4.35),(.9,1.5,.6),'orange',.24)
            b.cyl((s*3.25,-9.2,3.7),(s*3.25,-9.2,4.1),.09,'silver',n=10)
            studs(b,(s*4.27,-4.8,1.35),(s*4.27,2.8,1.35),20,.07,'gold',8)
        b.torus((0,-7.2,10.0),.45,.06,'silver',n=24,s=6)
        b.box((0,-7.2,10.0),(1.0,.1,.1),'silver')
        for z in (5.6,6.8,8.0): b.torus((0,-9.05,z),.64,.05,'gold',n=32,s=6)

def superellipse(y,cx,cz,rx,rz,n,e=1.0):
    out=[]
    for i in range(n):
        t=2*PI*i/n; c,s=math.cos(t),math.sin(t)
        out.append((cx+rx*math.copysign(abs(c)**e,c),y,cz+rz*math.copysign(abs(s)**e,s)))
    return out

def fuselage(b,keys,mat,n,sub):
    if b.lv==0 and len(keys)>6: keys=keys[:4]+keys[5:]
    if b.lv==0 and mat=='silver': keys=keys[:2]+keys[3:]
    b.loft([superellipse(y,0,cz,r,r,n) for y,r,cz in smooth_secs(keys,sub)],mat)

def gear(b,x,y,r,top,w=.3,pair=0.0,topx=None):
    """Solid strut + axle + wheel(s); strut top ends inside the airframe."""
    tx=x if topx is None else topx
    b.cyl((tx,y,top),(x,y,r),.13,'silver',n=P_(b,4,6,10,16))
    ws=[-pair/2,pair/2] if pair else [0]
    if pair or b.lv>0: b.cyl((x-pair/2,y,r),(x+pair/2+.0001,y,r),.09,'silver',n=P_(b,4,5,8,12)) if pair else None
    for d in ws:
        b.cyl((x+d-w/2,y,r),(x+d+w/2,y,r),r,'charcoal',n=P_(b,8,12,18,24))
        if b.lv>=1: b.cyl((x+d-w/2-.04,y,r),(x+d+w/2+.04,y,r),r*.45,'gold',n=P_(b,6,6,10,20))
        if b.lv==3:
            for s in (-1,1): b.torus((x+d+s*w/2,y,r),r*.72,r*.07,'silver',(1,0,0),n=32,s=6)
    if b.lv>=2: b.cyl((tx,y,top-.25),((tx+x)/2,y+.55,(top+r)/2),.06,'silver',n=8)

def blades(b,x,y,z,r,cnt):
    for i in range(cnt):
        b.box((x,y,z+r*.52),(.3,.09,r*.98),'charcoal',.03,k=P_(b,0,0,1,2)).rotate('y',360*i/cnt+15,(x,y,z))
        if b.lv>=2: b.box((x,y,z+r*.9),(.32,.11,r*.16),'gold_glow',k=0).rotate('y',360*i/cnt+15,(x,y,z))

def veh11_propplane(b):
    keys=[(-6.0,.12,2.75),(-4.5,.6,2.55),(-2.2,1.15,2.25),(1.5,1.3,2.25),(4.0,1.22,2.2),(5.2,.85,2.1),(6.0,.18,2.0)]
    fuselage(b,keys,'silver',P_(b,6,12,20,32),P_(b,0,0,10,24))
    b.prism(P_(b,[(-7.25,.3),(0,-.7),(7.25,.3),(7.0,.8),(0,1.6),(-7.0,.8)],*[[(-7.25,.3),(-7.0,-.3),(-1.0,-.7),(1.0,-.7),(7.0,-.3),(7.25,.3),(7.0,.8),(1.2,1.6),(-1.2,1.6),(-7.0,.8)]]*3),3.3,3.58,'xy','silver')
    for s in (-1,1):
        b.lathe(P_(b,[(.4,0),(.58,1.6),(.34,2.6)],[(.3,0),(.56,.5),(.6,1.6),(.56,2.3),(.34,2.6)],[(.22,0),(.45,.25),(.57,.7),(.6,1.6),(.6,2.2),(.52,2.45),(.34,2.6)],
            [(.22,0),(.4,.18),(.5,.4),(.57,.7),(.6,1.1),(.6,1.6),(.63,2.05),(.6,2.3),(.52,2.45),(.34,2.6)]),'gold',(s*3.6,.1,3.2),(0,1,0),n=P_(b,6,12,20,32))
        b.lathe([(.3,0),(.26,.22),(.13,.4),(0,.48)],'red',(s*3.6,2.65,3.2),(0,1,0),n=P_(b,5,8,14,24))
        blades(b,s*3.6,2.82,3.2,1.35,P_(b,2,3,4,4))
        if b.lv: b.box((s*7.15,.25,3.45),(.25,.95,.34),'red_bright',.08)
        if b.lv: b.box((s*1.2,-5.0,2.95),(2.4,1.1,.16),'red',.05)
        elif s>0: b.box((0,-5.0,2.95),(4.8,1.1,.16),'red')
        gear(b,s*1.75,-.2,.52,1.9,.34,topx=s*.85)
    b.prism([(-6.0,2.7),(-4.2,2.95),(-5.2,5.6),(-6.0,5.6)],-.13,.13,'yz','red')
    gear(b,0,4.3,.4,1.35,.28)
    if b.lv: b.prism([(4.15,2.65),(5.45,2.45),(5.0,3.02),(4.25,3.3)],-.72,.72,'yz','glass')
    for s in (-1,1):
        if b.lv: b.box((s*1.22,.6,2.05),(.1,6.2,.26),'red_bright',k=0)

        for y in P_(b,(),(-1,1,3),(-1.6,-.4,.8,2.0,3.2),(-1.8,-.9,0,.9,1.8,2.7,3.6)):
            b.cyl((s*1.05,y,2.55),(s*1.3,y,2.55),.2,'glass',n=P_(b,6,8,12,20))
            if b.lv==3: b.torus((s*1.29,y,2.55),.21,.035,'gold',(1,0,0),n=20,s=6)
    if b.lv>=2:
        b.box((0,.45,3.64),(1.6,1.9,.16),'red',.06)
        for s in (-1,1):
            b.box((s*5.3,-.35,3.44),(3.0,.3,.2),'red',.05)
            b.cyl((s*3.6,.9,2.9),(s*1.1,.9,1.6),.09,'silver',n=10)
            b.ball((s*7.28,.55,3.45),.13,'cyan')
            emblem(b,(s*1.27,-2.2,2.25),.55,'x',s)
    if b.lv==3:
        for s in (-1,1):
            for i in range(8): b.box((s*(1.6+i*.66),1.05-i*.1,3.59),(.04,.8,.03),'charcoal',k=0)
            for i in range(22):
                y=-1.8+5.4*(i+.5)/22; r,cz=interp(keys,y)
                b.ball((s*(math.sqrt(r*r-(cz-1.9)**2)*.99),y,1.9),.045,'gold',n=6,m=2)
            for i in range(10):
                a=i*PI/5
                b.ball((s*3.6+.61*math.cos(a),1.9,3.2+.61*math.sin(a)),.05,'silver',n=8,m=4)
            b.torus((s*3.6,2.38,3.2),.57,.07,'silver',(0,1,0),n=32,s=8)
            b.cyl((s*3.6,.2,3.0),(s*3.6,-.5,2.95),.16,'charcoal',n=20)
        b.tube([(0,-1.0,3.55),(0,-2.5,3.9),(0,-5.5,5.4)],.022,'charcoal')
        b.cyl((0,-.2,3.55),(0,-.2,3.95),.07,'silver',n=10); b.ball((0,-.2,4.0),.12,'red_bright',n=14,m=8)

def veh12_freighter(b):
    keys=[(-7.75,.15,4.3),(-6.0,.85,3.9),(-3.5,1.7,3.35),(3.5,1.75,3.35),(5.8,1.5,3.3),(7.1,.9,3.15),(7.75,.2,3.0)]
    fuselage(b,keys,'white',P_(b,6,10,16,32),P_(b,0,0,10,24))
    if b.lv==0: b.box((0,3.9,5.0),(1.6,3.0,.5),'gold')
    else: b.loft([superellipse(y,0,cz,r,r*.9,P_(b,6,8,16,24)) for y,r,cz in ((1.5,.3,4.4),(2.8,1.15,4.45),(5.0,1.15,4.4),(6.6,.25,3.8))],'gold')
    wing=[(-8.75,-3.6),(-1.3,.2),(-.6,2.3),(.6,2.3),(1.3,.2),(8.75,-3.6),(8.6,-4.4),(2.0,-1.9),(-2.0,-1.9),(-8.6,-4.4)]
    if b.lv==0: wing=[(-8.75,-3.6),(0,2.0),(8.75,-3.6),(8.6,-4.4),(0,-1.9),(-8.6,-4.4)]
    b.prism(wing,2.45,2.75,'xy','white')
    for s in (-1,1):
        for x,y in ((3.3,-.9),(5.8,-2.2)):
            n=P_(b,6,8,16,24)
            if b.lv==0:
                b.cyl((s*x,y-.6,1.82),(s*x,y+1.5,1.82),.8,'gold',n=6)
                b.cyl((s*x,y-.75,1.82),(s*x,y+1.58,1.82),.4,'cyan',n=4)
                continue
            b.lathe(P_(b,[(.55,0),(.75,.7),(.75,2.0)],[(.45,0),(.78,1.3),(.68,2.1)],[(.42,0),(.74,.8),(.78,1.8),(.68,2.15)],
                [(.42,0),(.55,.2),(.66,.45),(.74,.8),(.77,1.15),(.78,1.5),(.8,1.82),(.78,1.98),(.68,2.15)]),'gold',(s*x,y-.6,1.55),(0,1,0),n=n)
            b.cyl((s*x,y+1.45,1.55),(s*x,y+1.57,1.55),.56,'cyan',n=n)
            b.cyl((s*x,y-.8,1.55),(s*x,y-.55,1.55),.34,'cyan',n=n)
            b.box((s*x,y+.3,2.35),(.24,1.2,.55),'silver',.08)
            if b.lv==3: b.lathe([(0,.0),(.16,.0),(.09,.3),(0,.4)],'silver',(s*x,y+1.55,1.55),(0,1,0))
            if b.lv>=2:
                for i in range(P_(b,0,0,6,12)):
                    b.box((s*x,y+1.55,1.88),(.09,.04,.42),'charcoal',k=0).rotate('y',360*i/P_(b,1,1,6,12),(s*x,y+1.55,1.55))
            if b.lv==3:
                b.torus((s*x,y+1.55,1.55),.64,.1,'silver',(0,1,0),n=24,s=5)
                b.torus((s*x,y+.45,1.55),.79,.045,'red',(0,1,0),n=24,s=4)
        if b.lv: b.box((s*8.68,-4.0,2.95),(.16,.85,.75),'red',.05)
    b.prism([(-7.6,4.2),(-4.6,4.4),(-6.7,8.65),(-7.7,8.65)],-.18,.18,'yz','red')
    b.prism([(-3.9,-7.75),(-3.9,-7.2),(0,-5.9),(3.9,-7.2),(3.9,-7.75),(0,-7.3)],8.56,8.8,'xy','red')
    if b.lv: b.ball((0,-6.6,8.55),.28,'gold',sc=(1,2.6,.8))
    for s in (-1,1): gear(b,s*1.55,-.9,.62,2.6,.4,pair=.55 if b.lv>=2 else 0,topx=s*1.1)
    gear(b,0,5.6,.52,2.4,.34,pair=.45 if b.lv>=2 else 0)
    if b.lv: b.prism([(6.35,3.85),(7.2,3.55),(6.7,4.15),(6.2,4.4)],-.85,.85,'yz','glass')
    for s in (-1,1):
        if b.lv: b.box((s*1.68,.0,3.15),(.1,7.0,.36),'red',k=0)
        if b.lv==1: b.box((s*1.66,0,3.8),(.1,6.6,.24),'glass',k=0)
        if b.lv>=2: b.box((s*1.62,0,2.82),(.1,7.0,.14),'gold',k=0)
        cnt=P_(b,0,0,8,20)
        for i in range(cnt):
            y=-3.1+6.4*i/max(cnt-1,1)
            b.box((s*1.65,y,3.8),(.1,.2,.3),'glass',.04,k=0)
        emblem(b,(s*1.71,-2.0,3.45),.75,'x',s)
    if b.lv>=2:
        for s in (-1,1):
            for x,y in ((2.6,-1.2),(4.6,-2.2),(7.0,-3.3)):
                b.box((s*x,y,2.45),(.35,1.1,.3),'silver',.1)
            b.cyl((s*.4,6.2,2.3),(s*1.0,5.2,2.0),.07,'silver',n=8)
            b.ball((s*8.72,-3.7,2.7),.13,'cyan')
        b.box((0,-.4,1.65),(2.2,3.6,.4),'silver',.18)
    if b.lv==3:
        for s in (-1,1):
            for i in range(9): b.box((s*(2.0+i*.72),-.15-i*.415,2.76),(.04,.9,.03),'charcoal',k=0)
            for i in range(24):
                y=-3.3+6.7*(i+.5)/24; r,cz=interp(keys,y)
                b.ball((s*(math.sqrt(r*r-(cz-2.55)**2)*.985),y,2.55),.05,'gold',n=6,m=2)
            for x in (1.9,3.9): b.box((s*x,-7.0,8.82),(.9,.12,.04),'gold_glow',k=0)
        for y in (-2.0,1.0): b.box((0,y,5.12),(.1,.5,.3),'silver',.03,k=2)
        b.ball((0,3.8,5.47),.14,'red_bright',n=16,m=10)

def veh13_spaceship(b):
    P=b.pick; n=P(8,12,24,48)
    b.lathe(P([(1.6,2.0),(6.2,3.0),(3.0,3.9)],[(1.6,2.0),(4.6,2.45),(6.2,3.0),(5.0,3.5),(3.0,3.9)],[(1.6,2.0),(3.2,2.15),(4.8,2.5),(6.2,3.0),(5.6,3.35),(4.4,3.7),(3.0,3.9)],
        [(1.6,2.0),(2.4,2.05),(3.2,2.15),(4.0,2.3),(4.8,2.5),(5.6,2.75),(6.2,3.0),(5.9,3.22),(5.6,3.35),(5.0,3.55),(4.4,3.7),(3.0,3.9)]),'gold',n=n)
    b.lathe(P([(3.6,3.6),(2.4,4.6)],[(3.6,3.65),(3.3,4.2),(2.4,4.6)],[(3.7,3.6),(3.55,4.0),(3.0,4.45),(2.4,4.65)],[(3.8,3.55),(3.75,3.85),(3.55,4.1),(3.2,4.4),(2.8,4.55),(2.4,4.68)]),'purple',n=n)
    b.lathe(P([(2.2,4.4),(1.8,5.5),(0,6.2)],[(2.2,4.45),(2.0,5.3),(1.3,5.95),(0,6.2)],[(2.2,4.5),(2.15,5.0),(1.85,5.55),(1.2,6.0),(.6,6.17),(0,6.22)],
        [(2.2,4.5),(2.2,4.8),(2.12,5.1),(1.95,5.42),(1.65,5.75),(1.2,6.0),(.7,6.16),(.3,6.21),(0,6.23)]),'crystal',n=n)
    b.torus((0,0,3.0),6.45,.4,'cyan',n=P(8,16,32,48),s=P(3,4,6,10))
    if b.lv==0: b.cyl((0,0,6.0),(0,0,7.6),.5,'gold_glow',n=5,r1=0)
    else:
        b.cyl((0,0,6.1),(0,0,6.9),.22,'gold',n=P(5,8,12,20))
        b.ball((0,0,7.1),.5,'gold_glow',n=P(6,8,14,24),m=P(2,4,8,12))
        b.lathe([(.18,7.45),(0,7.62)],'gold',n=8)
    for i in range(4):
        c=(0,0,0)
        fin=b.prism(P([(4.6,2.9),(7.0,2.5),(7.0,5.3),(5.0,3.6)],*[[(4.6,2.9),(5.6,2.5),(7.0,2.6),(7.0,5.0),(6.3,4.6),(5.0,3.6)]]*3),-.18,.18,'yz','red'); fin.rotate('z',90*i,c)
        if b.lv==0:
            b.cyl((0,5.75,2.35),(0,7.0,2.35),.46,'cyan',n=5,r1=.55).rotate('z',90*i,c); continue
        b.prism([(6.3,4.5),(7.0,4.95),(7.0,5.3),(6.6,5.0)],-.2,.2,'yz','gold').rotate('z',90*i,c)
        nz=b.cyl((0,5.75,2.35),(0,7.0,2.35),.46,'gold_dark',n=P(6,8,16,28),r1=.55); nz.rotate('z',90*i,c)
        if b.lv>=2: b.cyl((0,6.85,2.35),(0,7.04,2.35),.4,'cyan',n=P(6,8,16,28)).rotate('z',90*i,c)
        else: b.cyl((0,6.9,2.35),(0,7.04,2.35),.4,'cyan',n=4).rotate('z',90*i,c)
    for i in range(4):
        a=45+90*i
        if b.lv==0:
            b.cyl((3.0,0,2.45),(4.45,0,.36),.25,'gold',n=5,r1=.75).rotate('z',a); continue
        leg=b.cyl((3.0,0,2.45),(4.4,0,.25),.22,'silver',n=P(4,6,10,18)); leg.rotate('z',a)
        pad=b.cyl((4.45,0,0),(4.45,0,.34),.75,'gold',n=P(6,10,18,30),r1=.5); pad.rotate('z',a)
        if b.lv>=2:
            b.cyl((1.8,0,2.05),(3.9,0,1.05),.1,'gold',n=8).rotate('z',a)
    b.lathe(P([(.7,1.0),(1.8,2.15)],[(.7,1.0),(1.0,1.5),(1.8,2.15)],[(.8,1.0),(.95,1.25),(.75,1.45),(1.3,1.8),(1.85,2.15)],[(.8,1.0),(.98,1.1),(.95,1.25),(.72,1.38),(.75,1.5),(1.1,1.62),(1.3,1.8),(1.85,2.15)]),'purple',n=P(6,10,20,36))
    b.cyl((0,0,.86),(0,0,1.06),.6,'cyan',n=P(6,10,20,36))
    if b.lv>=1:
        for i in range(P(0,4,12,20)):
            a=360*i/P(1,4,12,20)+P(0,45,15,9)
            b.ball((5.55,0,3.34),.2,'gold_glow',n=P(0,6,8,10),m=P(0,2,2,6)).rotate('z',a)
        b.torus((0,0,4.55),2.3,.14,'gold',n=P(0,12,24,48),s=P(0,3,6,8))
    if b.lv>=2:
        b.torus((0,0,3.72),4.3,.12,'red_bright',n=P(0,0,32,48),s=6)
        for i in range(P(0,0,4,8)):
            m=P(1,1,5,8)
            b.tube([(2.2*math.cos(t),0,4.5+1.75*math.sin(t)) for t in [PI/2*k/m for k in range(m+1)]],.06,'gold').rotate('z',(90 if b.lv==2 else 45)*i)
        b.ball((0,0,4.9),.9,'purple',sc=(1,1,.6))
        b.cyl((0,0,4.0),(0,0,4.8),.7,'gold',n=P(0,0,14,24))
    if b.lv==3:
        path=[]
        for k in range(73):
            t=k/72; a=t*2*PI*1.6; r=3.95-.9*t
            path.append((r*math.cos(a),r*math.sin(a),3.95+1.0*t+.16*math.sin(t*20)))
        b.tube(path,.3,'gold_glow',n=10,r_end=.12)
        b.tube([path[0],(4.15,-.5,4.0),(4.1,-1.0,4.2)],.34,'gold_glow',n=12,r_end=.18)
        for s in (-1,1):
            b.tube([(4.1,-.8,4.15),(3.9,-.6,4.85),(3.7,-.4,5.05)],.09,'red_bright',n=8,r_end=.03)
            b.ball((4.1+s*.12,-.95,4.32),.09,'cyan',n=10,m=6)
        for k in range(4,70,4):
            p=path[k]; b.lathe([(.11,0),(0,.36)],'red_bright',(p[0],p[1],p[2]+(.3-.18*k/72)*.6),n=6)
        for i in range(32):
            b.box((4.9,0,2.62),(.7,.12,.1),'gold_dark',k=0).rotate('y',-12,(4.9,0,2.62)).rotate('z',360*i/32)
        for i in range(16):
            b.cyl((6.45,0,3.3),(6.45,0,3.55),.16,'gold',n=10).rotate('z',360*i/16+11.25)
        b.torus((0,0,1.95),2.6,.1,'cyan',n=40,s=6)
        for i in range(8): b.cyl((1.2,0,1.9),(2.62,0,1.98),.07,'silver',n=8).rotate('z',45*i)

VEHICLES=[
 ('Veh_01_WalkerCart',veh01_walker,(2.8,4.2,3.2)),
 ('Veh_02_Bicycle',veh02_bicycle,(2.4,5.2,3.4)),
 ('Veh_03_Car',veh03_car,(4.8,9.2,4.0)),
 ('Veh_04_SmallTruck',veh04_smalltruck,(5.6,11.2,5.8)),
 ('Veh_05_RefrigeratedTruck',veh05_reefer,(6.2,13.5,6.8)),
 ('Veh_06_ContainerTruck',veh06_container,(6.8,16.5,7.8)),
 ('Veh_07_18WheelerRig',veh07_18wheeler,(7.4,22.0,8.6)),
 ('Veh_08_RiverBoat',veh08_riverboat,(5.8,12.5,4.6)),
 ('Veh_09_CargoTrawler',veh09_trawler,(6.8,15.5,8.2)),
 ('Veh_10_OceanContainerShip',veh10_oceanship,(8.5,20.0,10.5)),
 ('Veh_11_CargoPropPlane',veh11_propplane,(14.5,12.0,5.6)),
 ('Veh_12_HeavyAirFreighter',veh12_freighter,(17.5,15.5,8.8)),
 ('Veh_13_CosmicSpaceship',veh13_spaceship,(14.0,14.0,7.6)),
]
