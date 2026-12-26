"""Lavender Court • two limestone shell fountains under cloistered vines."""
from atelier import *
from woodland import fir

def _basin(x,y,scale):
    with frame(x,y):
        s=scale
        def plate(z,r,h,m,t=None):
            cyl(0,0,z*s,r*s,h*s,m,20,None if t is None else t*s)
        for z,r,h,m,t in [
            (.09,2.1,.18,'shade',2.04),(.205,2,.095,'light',1.95),
            (.396,1.89,.32,'stone',1.96),(.55,1.97,.106,'light',2.02),
            (.62,1.83,.045,'water',None),(.745,.51,.28,'copper',.36),
            (1.07,.34,.49,'light',.24),(1.34,.31,.12,'gold',.38),
            (1.55,.37,.35,'light',1.13),(1.75,1.17,.081,'copper',None),
            (1.79,1.08,.023,'water',None),(2.08,.198,.61,'light',.13),
            (2.44,.15,.23,'copper',.61),(2.57,.62,.065,'gold',None),
            (2.608,.56,.036,'water',None),(2.72,.118,.28,'copper',.061)]:
            plate(z,r,h,m,t)
        for i in range(20):
            with frame(0,0,0,tau*i/20):
                box(0,1.91*s,.661*s,.577*s,.22*s,.115*s,'light')
                if i%2==0:
                    ball(0,1.08*s,1.742*s,.079*s,.12*s,.074*s,'gold',6)
                    for r0,r1,h0,h1 in ((1.149,1.685,1.75,.634),(.61,.925,2.59,1.79)):
                        pts=[(0,(r0+(r1-r0)*t)*s,(h0+(h1-h0)*t*t)*s) for t in [0,.25,.52,.8,1]]
                        for p,q in zip(pts,pts[1:]):
                            beam(p,q,.026*s,'#84c6c5',4)
        block(0,0,3.69*s,3.69*s)
        block(0,0,3.69*s,3.69*s,pi/4)

def _lavender(x,y,rng):
    with frame(x,y):
        box(0,0,.061,1.5,10,.173,'rock')
        box(0,0,.159,1.32,9.83,.054,'timber')
        for d in (-1,1):
            box(.716*d,0,.203,.126,10,.126,'light')
        block(0,0,1.45,9.98)
        for j in range(14):
            u=rng.uniform(-.08,.08)
            v=j*.68-4.44
            ball(u,v,.397,.612,.498,.29,'#455e49',6)
            for k in range(15):
                a=k*2.4
                w=.51*sqrt(k/15)
                xx=u+w*cos(a)
                yy=v+w*sin(a)
                hh=.9+rng.random()*.18-w*.54
                c=rng.choice(('#8074b0','#695699','#897bd4','#584687'))
                for dx,dy in ((.052,.018),(-.018,.052)):
                    face([(xx-dx,yy-dy,hh-.18),(xx,yy,hh-.29),
                          (xx+dx,yy+dy,hh-.16),(xx+.041*cos(a),yy+.041*sin(a),hh)],c)

def _bower(x,y,rng):
    with frame(x,y):
        for sign in (-1,1):
            u=sign*2.62
            for v in (-1.63,1.63):
                box(u,v,.28,.58,.58,.55,'stone')
                box(u,v,1.94,.22,.22,2.88,'oak')
                box(u,v,3.31,.42,.42,.2,'pine')
                block(u,v,.55,.55)
                bar((u,v,2.53),(u-sign*.91,v,3.42),.145,.139,'oak')
                for i in range(7):
                    z=i*.445+.28
                    p=(u+.198*cos(i*1.9),v+.198*sin(i*1.9),z)
                    q=(u+.198*cos((i+1)*1.9),v+.198*sin((i+1)*1.9),z+.445)
                    beam(p,q,.041,'bark',4)
                    for j in range(3):
                        a=rng.uniform(0,tau)
                        dx=.37*cos(a)
                        dy=.37*sin(a)
                        X,Y,H=p
                        face([(X-dx,Y-dy,H),(X+dx,Y+dy,H),(X+dx-.11,Y+dy,H+.75),
                              (X-dx-.11,Y-dy,H+.75)],'#50723b')
            box(u,0,3.435,.25,4.62,.24,'timber')
            for j in range(6):
                v=-2.15+.83*j
                face([(u,v,3.62),(u,v+.92,3.62),(u-.15,v+.73,2.56),
                      (u-.15,v-.24,2.59)],'#50723b')
        for j in range(10):
            v=-2.2+.49*j
            box(0,v,3.66,6.44,.14,.19,'oak')
            for k in range(7):
                u=k*.823-2.5
                z=3.71+rng.random()*.18
                face([(u-.64,v-.27,z),(u+.64,v-.27,z),(u+.61,v+.66,3.771),
                      (u-.52,v+.66,3.813)],'#50723b')
        beam((0,0,3.7),(0,0,3.08),.025,'iron')
        lantern(0,0,2.762)
        roof(0,0,5.4,4.4)

def build(manor,start):
    rng=random.Random(712)
    manor(start,-11.7,5.4,0,8.62,8.4)
    manor(start+1,11.7,5.4,0,8.15,8.42)
    group('Outskirts • Lavender Court')
    box(0,0,-.041,5.32,51.85,.081,'gravel')
    box(0,-2.18,-.035,49.9,5.44,.078,'plaza')
    box(0,18.85,-.035,49.9,4.28,.078,'plaza')
    for sign in (-1,1):
        box(11.7*sign,2.92,-.037,3.94,5.08,.081,'paving')
        for u in (5.76,10.12,14.48,18.84):
            _lavender(u*sign,-12.56,rng)
        for y in (2.51,8.71,14.7):
            fir(20.43*sign,y,rng.uniform(7.,10.8))
        for x in (6,14,22):
            fir(x*sign,23.81,rng.uniform(6.,8.34))
        for u in (4.15,18.23):
            for y in (-5.45,1.38):
                cyl(sign*u,y,.64,.21,1.29,'shade',8,.143)
                lantern(sign*u,y,1.49)
                block(sign*u,y,.4,.4)
    for y,r in ((-2.18,1.13),(18.85,.82)):
        cyl(0,y,-.014,r*4.12,.05,'marble',36)
        _basin(0,y,r)
    _bower(0,8.46,rng)
    _bower(0,-21.34,rng)
