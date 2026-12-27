"""Auremont architectural primitives. Coordinates in metres, Y north, Z up."""
from math import *
import random
from contextlib import contextmanager
from functools import lru_cache
from windows import sash

parts = {}
pivots = {}
blocks = []
doors = []
lights = []
cutouts = {'#50723b':'foliage_oak', '#ca8524':'foliage_amber', '#ba4920':'foliage_maple',
           '#224831':'foliage_cypress', '#df6175':'foliage_flowers', '#354930':'fir',
           '#435838':'spruce', '#986332':'larch'}
_pose = (0,0,0,1,0,0)

palette = dict(cliff='796e60',ashlar='887865',oldbrick='844b36',chapelstone='b4a48a',fieldstone='7a6656',mossy='796b54',ceramic='978678',marble='ded0b7',basalt='645e58',plaza='aa9d8b',bark='62452d',stone='d6be99', light='eed9af', shade='a28c76', rock='887d71', plaster='f0d9ad', ochre='db9a50',
    rose='c4775e', sage='72a397', slate='2f4b69', blue='486884', copper='468783', tile='aa4e31', timber='4b3028',
    oak='95603d', pine='c58c52', gold='edb347', iron='302e35', red='ac2133', linen='fff0d2', navy='203651',
    glass='224055', glow='ffb445', grass='83964c', hedge='396049', leaf='639044', moss='839741', autumn='e18b2b',
    scree='68788b', snowfield='e8edef',
    flower='ee4954', water='268f99', paving='b6a995', gravel='ceb893', floor='986439')

def group(name):
    global _current
    _current=parts.setdefault(name,[])
group("Courtyard")

def _world(x,y,z=0):
    u,v,t,c,s,_ = _pose
    return (u+c*x-s*y,v+s*x+c*y,t+z)

@contextmanager
def frame(x,y,z=0,a=0):
    global _pose
    old=_pose
    ang=old[5]+a
    _pose=(*_world(x,y,z),cos(ang),sin(ang),ang)
    try: yield
    finally: _pose=old

def block(x,y,w,d,a=0):
    u,v,_=_world(x,y)
    blocks.append((u,v,w,d,_pose[5]+a))

def face(points,m):
    if m not in palette and not m.startswith('#'): raise ValueError(m)
    u,v,t,c,s,_=_pose
    _current.append((m,[(u+c*x-s*y,v+s*x+c*y,t+z) for x,y,z in points]))

def _link(bot,top,m):
    for i in range(len(bot)): face((bot[i-1],bot[i],top[i],top[i-1]),m)
    face(bot[::-1],m)
    face(top,m)

def box(x,y,z,w,d,h,m,a=0):
    c,s=cos(a)*w*.5,sin(a)*w*.5
    p,q=-sin(a)*d*.5,cos(a)*d*.5
    xy=[(x+i*c+j*p,y+i*s+j*q) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    _link([(u,v,z-h*.5) for u,v in xy],[(u,v,z+h*.5) for u,v in xy],m)

@lru_cache(None)
def _circle(n): return [(cos(i*tau/n),sin(i*tau/n)) for i in range(n)]

def _loft(rings,m,first=None,last=None):
    if first is None: face(rings[0][::-1],m)
    else:
        for i,p in enumerate(rings[0]): face((first,p,rings[0][i-1]),m)
    for a,b in zip(rings,rings[1:]):
        for i in range(len(a)): face((a[i-1],a[i],b[i],b[i-1]),m)
    if last is None: face(rings[-1],m)
    else:
        for i,p in enumerate(rings[-1]): face((last,rings[-1][i-1],p),m)

def cyl(x,y,z,r,h,m,n=16,top=None):
    if top is None: top=r
    rings=[[(x+t*c,y+t*s,k) for c,s in _circle(n)] for k,t in ((z-h/2,r),(z+h/2,top)) if t]
    if rings: _loft(rings,m,None if r else (x,y,z-h/2),None if top else (x,y,z+h/2))

def ball(x,y,z,rx,ry,rz,m,n=8):
    k=max(3,n//2)
    rings=[]
    for i in range(1,k):
        h=-pi/2+pi*i/k
        rings.append([(x+rx*cos(h)*c,y+ry*cos(h)*s,z+rz*sin(h)) for c,s in _circle(n)])
    _loft(rings,m,(x,y,z-rz),(x,y,z+rz))

def _basis(p,q):
    l=dist(p,q)
    x,y,z=((b-a)/max(l,1e-9) for a,b in zip(p,q))
    r=hypot(x,z)
    a,b=(z/r,-x/r) if r>1e-6 else (1,0)
    return (a,0,b),(y*b,z*a-x*b,-y*a)

def beam(p,q,r,m,n=6,r2=None):
    if r2 is None: r2=r
    u,v=_basis(p,q)
    rings=[[tuple(a+t*(c*b+s*f) for a,b,f in zip(pt,u,v)) for c,s in _circle(n)] for pt,t in ((p,r),(q,r2)) if t]
    if rings: _loft(rings,m,None if r else p,None if r2 else q)

def bar(p,q,w,d,m):
    u,v=_basis(p,q)
    rings=[[tuple(a+(w*c*b+d*s*f)*.5 for a,b,f in zip(pt,u,v)) for c,s in ((-1,-1),(1,-1),(1,1),(-1,1))] for pt in (p,q)]
    _link(*rings,m)

def solid(poly,y1,y2,m):
    if y1>y2: y1,y2=y2,y1
    poly=list(poly)
    area=sum(poly[i-1][0]*z-poly[i-1][1]*x for i,(x,z) in enumerate(poly))
    if area>0: poly.reverse()
    _link([(x,y1,z) for x,z in poly],[(x,y2,z) for x,z in poly],m)

def _arc(x,z,r,n): return [(x+r*cos(pi*i/n),z+r*sin(pi*i/n)) for i in range(n+1)]

def arch(x,y,z,w,h,d,m,n=12):
    r=w/2
    profile = [(x-r,z),(x+r,z)]+_arc(x,z+h-r,r,n)
    if m == 'glass':
        with sash(x,y,z,w,h,arched=True):
            solid(profile,y-d/2,y+d/2,m)
    else:
        solid(profile,y-d/2,y+d/2,m)

def trim(x,y,z,w,h,d,t,m,n=12):
    r=w/2
    solid([(x-r-t,z),(x-r,z)]+_arc(x,z+h-r,r,n)[::-1]+[(x+r,z),(x+r+t,z)]+_arc(x,z+h-r,r+t,n),y-d/2,y+d/2,m)

def portal(x,y,z,w,h,d,m,span,height):
    for s in (-1,1):
        u=x+s*(span+w)/4
        box(u,y,z+height/2,(span-w)/2,d,height,m)
        block(u,y,(span-w)/2,d)
    solid([(x-w/2,z+height),(x+w/2,z+height)]+_arc(x,z+h-w/2,w/2,16),y-d/2,y+d/2,m)

def window(x,y,z,w,h):
    t=min(w*.14,.18)
    trim(x,y-.065,z,w,h,.18,t,'light',8)
    box(x,y-.11,z-.04,w+t*3,.36,.135,'shade')
    with sash(x,y-.025,z,w,h,arched=True):
        arch(x,y-.025,z,w,h,.07,'glass',8)
        box(x,y-.07,z+h*.48,.068,.067,h*.96,'light')
        box(x,y-.077,z+h-w*.52,w,.076,.068,'light')
        if h>1.6: box(x,y-.066,z+h*.35,w,.058,.052,'gold')
        if w>.85:
            for s in (-1,1):
                bar((x,y-.073,z+h-w*.5),(x+s*w*.35,y-.073,z+h-w*.15),.046,.036,'gold')

def lantern_glazing(z,r,h):
    """Eight hinged lights between the posts of a rooftop lantern."""
    w = 2*r*sin(pi/8)
    for i in range(8):
        with frame(0,0,z-h/2,(i+.5)*pi/4):
            y = -r*cos(pi/8)
            with sash(0,y,0,w,h,opening=0):
                box(0,y,h/2,w,.036,h,'glass')
                box(0,y,h*.62,w,.055,.034,'gold')

def lantern(x,y,z):
    cyl(x,y,z,.131,.35,'glow',6,.155)
    for h in [-.19,.19]: cyl(x,y,z+h,.18,.044,'iron',6)
    cyl(x,y,z+.27,.23,.14,'iron',6,.054)
    cyl(x,y,z-.24,.056,.074,'gold',6,.17)
    ball(x,y,z+.36,.055,.055,.063,'gold',6)
    for c,s in _circle(3): beam((x+.136*c,y+.136*s,z-.19),(x+.16*c,y+.16*s,z+.19),.018,'iron',4)

def banner(x,y,z,w,h):
    with frame(x,y,z):
        beam((-w*.64,0,0),(w*.64,0,0),.046,'gold')
        def shield(k,u,b,m):
            solid([(-w*k,0),(w*k,0),(w*k,-h*b),(0,-h*u),(-w*k,-h*b)],-.024-(1-u)*.4,.002-(1-u)*.4,m)
        shield(.5,1,.84,'gold')
        shield(.46,.97,.815,'red')
        k=min(w,h*.52)
        for a in range(4):
            ang=a*pi*.5
            solid([(k*(cos(ang)*p-sin(ang)*q),-h*.42+k*(sin(ang)*p+cos(ang)*q)) for p,q in ((0,0),(.095,.15),(0,.355),(-.095,.15))],-.066,-.047,'gold')
        cyl(0,-.025,-h*.68,w*.023,.11*h,'gold',5)

def flag(x,y,z,s=1):
    with frame(x,y,z):
        cyl(0,0,1.43*s,.041*s,2.86*s,'gold',7,.027*s)
        ball(0,0,2.92*s,.085*s,.085*s,.127*s,'gold',7)
        def pt(i,h):
            t=i/10
            return (s*t*2.48,s*(.21*sin(t*8)-.14*t),s*(2.78-.21*sin(pi*t)+.11*sin(t*8)-h*(.89-.36*t)))
        for i in range(10):
            for k,v,m in [(0,.08,'gold'),(.08,.92,'red'),(.92,1,'gold')]:
                face([pt(i,k),pt(i,v),pt(i+1,v),pt(i+1,k)],m)

def door(key,label,x,y,z,w=1.65,h=2.65,double=False):
    """Mesh coordinates relative to the hinge, so both engines rotate around the jamb."""
    global _current,_pose
    old_obj,old_pose=_current,_pose
    u,v,t=_world(x,y,z)
    angle=_pose[5]
    doors.append(dict(key=key,label=label,x=u,y=v,z=t,a=angle,w=w,double=double))
    r=w/2
    width=r if double else w
    for sign in ([1,-1] if double else [1]):
        name='Door_'+key+('_L' if sign==1 else '_R')
        assert name not in pivots
        pivots[name]=(*_world(x-sign*r,y,z),angle,sign)
        group(name)
        _pose=(0,0,0,1,0,0)
        k=width/max(7,round(width/.21))
        def peak(d): return h-r+sqrt(max(0,r*r-(d-r)**2))-.012
        for i in range(round(width/k)):
            a,b=i*k+.006,(i+1)*k-.006
            solid([(a*sign,.01),(b*sign,.01),(b*sign,peak(b)),((a+b)/2*sign,peak((a+b)/2)),(a*sign,peak(a))],-.068,.068,'oak')
        solid([(0,.018),(width*sign,.018)]+[(width*sign*i/16,peak(width*i/16)) for i in range(16,-1,-1)],-.049,.049,'timber')
        for side in (-1,1):
            for height in (.15,.68):
                za=height*(h-r*.92)
                box(.383*width*sign,side*.084,za,width*.766,.038,.058*h,'iron')
                solid([(sign*width*p,za+dz*h) for p,dz in ((.68,0),(.765,.051),(.86,0),(.765,-.051))],side*.103,side*.112,'iron')
                for b in (.08,.29,.54,.76):
                    ball(sign*width*b,side*.113,za,.034,.024,.034,'gold',6)
            kx=sign*(width-.21)
            kz=1.11 if h<3.1 else 1.48
            box(kx,.087*side,kz,.162,.052,.32,'iron')
            ball(kx,.14*side,kz+.035,.073,.068,.079,'gold',8)
            ring=[(kx+c*.091,side*.183,kz-.059+s*.108) for c,s in _circle(10)]
            for i,p in enumerate(ring): beam(ring[i-1],p,.019,'gold',5)
            if double:
                box((width-.055)*sign,.08*side,(h-.04)/2,.086,.044,h-.066,'gold')
        _current,_pose=old_obj,old_pose

roofs=[]
def roof(x,y,w,d):
    roofs.append((*_world(x,y)[:2],w,d,_pose[5]))
