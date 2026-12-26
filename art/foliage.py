"""Leaf and branch maps for garden.py. Run once with python3 art/foliage.py."""
from pathlib import Path
from math import pi, sin, cos, atan2, hypot
import random
from PIL import Image, ImageDraw
import numpy as np


out = Path(__file__).resolve().parent / 'maps'
rng = random.Random(33479)
rand = rng.uniform
res = 3072
palettes = {
    'amber': ('97461c','c9671a','e89222','edac2f','ffcb58','ffdc72'),
    'oak': ('254323','445d22','667d25','789434','91ae3b','aec553'),
    'maple': ('78261b','a52e12','c94313','df5b10','ed7622','f29328'),
    'cypress': ('132f24','21442d','305f3f','447047','588245','719a4f'),
    'flowers': ('142f1c','254f25','356a27','507c36','6e9637','91ab42')}


def tint(rgb, factor=1):
    if isinstance(rgb, str):
        rgb = bytes.fromhex(rgb)
    return tuple(min(255, max(0, round(factor*q))) for q in rgb)


def p(x,y):
    return (round(x*res), round((1-y)*res))


def along(a,b,t):
    return (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]))


def line(a,b,width,color):
    brush.line([p(*a),p(*b)],fill=color,width=max(1,round(width*res)))


def at(a,rad,d):
    return (a[0]+cos(rad)*d, a[1]+sin(rad)*d)


def leaf(base, angle, length, idx):
    """A curved leaf blade with a folded ridge, side veins and eroded margins."""
    width = rand(.17,.35)*length
    curve = rand(-.16,.16)
    def blade(t,h):
        return at(at(base,angle,t*length),angle+pi/2,(h+curve*t*t)*width)
    mid = [blade(t/10,0) for t in range(11)]
    leafcolor = palettes[species][max(0,min(5,int(idx)))]
    for sign in (-1,1):
        edge=[]
        if species=='maple':
            shape = ((0,0),(-.07,.28),(-.11,.83),(.03,.69),(.08,.84),
                     (.18,.61),(.12,1.08),(.26,1),(.35,1.35),(.39,1.06),
                     (.54,1.15),(.46,.49),(.68,.65),(.67,.42),(.83,.38),(1,0))
        else:
            shape=[]
            for i in range(24):
                t=i/23
                k=sin(pi*t)**.77
                if species=='oak':
                    k*=.85-.17*cos(t*10*pi)
                else:
                    k*=1 if i%2 else .81
                shape.append((t,k))
        edge=[blade(t,h*sign*rand(.9,1.05)) for t,h in shape]
        color=tint(leafcolor,rand(.92,1.09)+sign*.069)
        brush.polygon([p(*q) for q in edge+mid[::-1]],color)
        for j in range(4):
            t=.1+.166*j
            end=edge[round((.25+.17*j)*(len(edge)-1))]
            line(blade(t,0),along(blade(t,0),end,.83),.00044,tint(color,1.19))
    brush.line([p(*q) for q in mid],tint(leafcolor,1.24),max(1,round(length*.012*res)))


def broadleaf():
    origin=(.5,.001)
    branches=[]
    for j in range(13):
        f=j/12
        sign=1 if j%2 else -1
        start=(.5+.041*sin(6*f),f*.648+.023)
        line(origin,start,.011*(1-.79*f),tint('553422',1+.54*f))
        origin=start
        reach=(.245+.135*sin(pi*f))*(1-.68*f**2.5)
        dest=(.5+sign*reach*rand(.77,1.08),.251+.59*f+rand(-.066,.055))
        if j==12: dest=(.52,.89)
        mid=along(start,dest,.48)
        mid=(mid[0],mid[1]+rand(-.095,.031))
        hue=1.3+f*1.41+rand(-.82,.64)
        line(start,mid,.006,tint('784921',rand(.85,1.23)))
        line(mid,dest,.0035,tint('96672d',rand(.85,1.23)))
        for k in range(6):
            a=along(start,mid,.25+k*.24) if k<3 else along(mid,dest,.19+(k-3)*.403)
            angle=atan2(dest[1]-start[1],dest[0]-start[0])+(-1 if k%2 else 1)*rand(.47,1.1)
            b=at(a,angle,rand(.054,.109))
            if b[0]<.116 or b[0]>.884 or b[1]>.9: b=along(a,b,.32)
            line(a,b,.002,tint('9b702f'))
            for q in (-1,0,1):
                tipangle=angle+q*rand(.59,1.31)
                if not q:
                    tipangle=angle+rand(-.32,.32)
                tip=at(b,tipangle,.096)
                if not (.052<tip[0]<.948 and .08<tip[1]<.963):
                    tipangle=atan2(.54-b[1],.52-b[0])+rand(-1.37,1.37)
                base=along(a,b,1 if not q else rand(.36,.81))
                branches.append((base,tipangle,rand(.068,.128),hue+rand(-.92,1.91)))
    rng.shuffle(branches)
    for args in branches:
        leaf(*args)


def needles(a,ang,length,n,shade):
    dst=at(a,ang,length)
    line(a,dst,.0009+n**2*.0014,tint(palettes['cypress'][min(5,max(0,round(shade)))],rand(.85,1.08)))
    if n==0:
        return
    for j in range(13 if n==2 else 9):
        t=.1+j*(.065 if n==2 else .096)
        add=rand(.28,.91)*(1 if j%2 else -1)
        needles(along(a,dst,t),ang+add,length*rand(.36,.59)*(1-.51*t),n-1,shade+rand(-.54,1.32))


def cypress():
    a=(.5,0)
    for j in range(32):
        t=j/32
        b=(.5+.038*sin(5*t),.054+.837*t)
        line(a,b,.023*(1-.9*t),tint('423c24'))
        a=b
        sign=1 if j%2 else -1
        angle=pi/2+sign*rand(.49,1.08)
        needles(a,angle,rand(.272,.35)*(1-.95*t**2),2,rand(.3,2.4)+.88*t)
    for j in range(24):
        t=(j+.5)/24
        needles((.5+.038*sin(5*t),.04+.86*t),pi/2+rand(-.78,.78),.23*(1-.73*t),2,rand(.5,2.7))


def flowers():
    for j in range(27):
        a=(rand(.32,.68),rand(-.018,.01))
        dest=(rand(.093,.91),rand(.4,.931))
        theta=atan2(dest[1]-a[1],dest[0]-a[0])
        line(a,dest,rand(.003,.007),tint('486325'))
        for k in range(9):
            b=along(a,dest,k*.1)
            angle=theta+(-1 if k%2 else 1)*rand(.48,1.34)
            leaf(b,angle,rand(.048,.143),rand(1.2,4.6))
        if j%3==0: continue
        palette=rng.choice(('d03e59','cc1139','f28489','ffbb46','fff6dd','ed7397'))
        for k in range(4):
            c=at(dest,k*2.4,.044 if k else 0)
            line(dest,c,.002,tint('9f942f'))
            r=rand(.025,.047)
            for u in range(7):
                angle=u*2*pi/7
                verts=[p(*c)]+[p(*at(at(c,angle,.62*r),2*pi*t/13,.49*r)) for t in range(13)]
                brush.polygon(verts,tint(palette,rand(.77,1.24)))
            center=p(*c)
            dot=r*res*.36
            brush.ellipse([center[0]-dot,center[1]-dot,center[0]+dot,center[1]+dot],tint('efb33d'))


def build():
    global brush,species
    out.mkdir(parents=True,exist_ok=True)
    for species in palettes:
        sheet=Image.new('RGBA',(res,res))
        brush=ImageDraw.Draw(sheet)
        {'cypress':cypress,'flowers':flowers}.get(species,broadleaf)()
        sheet=sheet.resize((1024,1024),Image.Resampling.LANCZOS)
        px=np.asarray(sheet).copy()
        noise=np.random.default_rng(686).normal(1,.033,(1024,1024,1))
        px[:,:,:3]=np.clip(px[:,:,:3]*noise,0,255)
        # Leave a coloured bleed under transparent texels for mipmaps.
        px[px[:,:,3]==0,:3]=tint(palettes[species][2])
        Image.fromarray(px).save(out/f'foliage_{species}.png',compress_level=5)
        print(species,'coverage',round((px[:,:,3]>=80).mean(),3))
if __name__=='__main__':
    build()
