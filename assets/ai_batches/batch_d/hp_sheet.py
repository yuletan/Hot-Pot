"""Shared 1920x1080 comparison-sheet layout (numpy only, so Blender's Python can run it)."""
import math
import numpy as np
from hp_common import png_bytes, LODS
TW,TH=476,462
_F=("0000000000 00005F0000 0007000700 147F147F14 242A7F2A12 2313086462 3649552250 0005030000 001C224100 0041221C00 "
"082A1C2A08 08083E0808 0050300000 0808080808 0060600000 2010080402 3E5149453E 00427F4000 4261514946 2141454B31 "
"1814127F10 2745454539 3C4A494930 0171090503 3649494936 064949291E 0036360000 0056360000 0008142241 1414141414 "
"4122140800 0201510906 324979413E 7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090101 3E41415132 "
"7F0808087F 00417F4100 2040413F01 7F08142241 7F40404040 7F0204027F 7F0408107F 3E4141413E 7F09090906 3E4151215E "
"7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 7F2018207F 6314081463 0304780403 6151494543 00007F4141 0204081020 41417F0000 0402010204 4040404040").split()
def text(img,x,y,s,scale,color,anchor='l'):
    s=s.upper(); w=len(s)*6*scale-scale
    if anchor=='c': x-=w//2
    elif anchor=='r': x-=w
    for ch in s:
        k=ord(ch)-32
        if 0<=k<len(_F):
            for cx in range(5):
                bits=int(_F[k][cx*2:cx*2+2],16)
                for cy in range(7):
                    if bits>>cy&1: img[y+cy*scale:y+(cy+1)*scale,x+cx*scale:x+(cx+1)*scale]=color
        x+=6*scale

def camera(cat,asset_id=''):
    yaw,pit={'vehicle':(42,24),'staff':(28,12),'accessory':(30,26)}[cat]
    if asset_id=='Veh_13_CosmicSpaceship': yaw,pit=22,13
    if asset_id in ('Acc_VIPClipboard','Acc_BianLianMask','Acc_FireFan'): yaw,pit=25,14
    y,p=math.radians(yaw),math.radians(pit)
    c=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)])     # towards the camera
    r=np.cross((0,0,1),c); r/=np.linalg.norm(r)
    u=np.cross(c,r)
    return r,u,c

def frame(verts,cat,asset_id=''):
    """Common framing for all four LODs: target point (studs) and ortho width."""
    r,u,c=camera(cat,asset_id); V=np.asarray(verts)
    a=V@r; b=V@u
    centre=r*(a.max()+a.min())/2+u*(b.max()+b.min())/2+c*(V@c).mean()
    width=max(a.max()-a.min(),(b.max()-b.min())*TW/TH)*1.12
    return centre,float(width)

def backdrop(w=TW,h=TH):
    t=np.linspace(0,1,h)[:,None,None]
    return np.repeat((1-t)*np.array((250,244,232.))+t*np.array((222,210,192.)),w,1)

def compose(path,asset_id,target,tris,top,bottom,note):
    img=np.zeros((1080,1920,3)); img[:]=(78,16,10)
    img[0:108]=(139,30,20); img[104:110]=(245,184,65)
    gold=(245,184,65); cream=(255,248,238)
    text(img,28,14,'Imperial Hot Pot Tycoon  -  Batch D  -  4-LOD comparison',2,(255,217,115))
    text(img,28,44,asset_id,6,cream)
    w,d,h=target
    text(img,1892,22,f"{w:g} W x {d:g} D x {h:g} H studs",3,gold,'r')
    text(img,1892,66,note,2,cream,'r')
    for i,lv in enumerate(LODS):
        x=i*480+2
        text(img,x+238,122,f"{lv}  -  {tris[i]:,} tris",3,gold,'c')
        img[150:150+TH,x:x+TW]=top[i]
        img[1080-TH:1080,x:x+TW]=bottom[i]
    text(img,10,158,'lit 3/4',2,(120,60,40)); text(img,10,1080-TH+8,'wireframe',2,(120,60,40))
    open(path,'wb').write(png_bytes(np.clip(img,0,255)))
