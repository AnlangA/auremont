"""Églantine: two nurseries, a long rose bower and paired flower sellers."""
from atelier import *
import garden, woodland


def _blooms(x,y,z,spread,h,rng):
    for i in range(3):
        a=i*pi/3+rng.uniform(-.22,.22)
        u,v=spread*cos(a),spread*sin(a)
        face([(x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h)],'#df6175')


def _pot(x,y,z,r,rng):
    cyl(x,y,z+r*.54,r*.66,r*1.08,'tile',9,r)
    cyl(x,y,z+r*1.04,r*1.085,r*.24,'tile',9)
    cyl(x,y,z+r*1.16,r*.934,r*.022,'timber',9)
    _blooms(x,y,z+r*1.15,r*1.51,r*rng.uniform(1.65,2.35),rng)


def _barrow(x,y,trim,rng):
    with frame(x,y):
        block(0,.09,5.18,2.37)
        for s in [-1,1]:
            for t in [-1,1]:
                box(2.43*s,t+.1,1.54-.16*t,.14,.14,3.08-.32*t,'timber')
                box(2.43*s,t+.1,.306,.225,.225,.64,'shade')
                box(2.43*s,t+.1,2.78-.32*t,.229,.229,.14,'oak')
                bar((2.43*s,t+.1,2.1-.32*t),(1.84*s,t+.1,2.69-.32*t),.096,.12,'pine')
            box(0,s+.1,2.78-.32*s,5.34,.142,.193,'timber')
            box(0,s*.65,.76,5.04,.105,.216,'oak')
        for i in range(8):
            box(0,i*.176-.614,.827,5,.171,.091,'pine')
        for i in range(13):
            u=(i-6)*.43
            m='linen' if i%2==0 else trim
            for a,b in [(-1.47,0),(0,1.74)]:
                def edge(t):return 2.96-.32*t+.04*t*t
                face([(u-.215,a,edge(a)),(u+.215,a,edge(a)),(u+.215,b,edge(b)),(u-.215,b,edge(b))],m)
            face([(u-.215,-1.47,edge(-1.47)),(u-.215,-1.48,3.22),(u,-1.49,3.086),(u+.215,-1.48,3.22),(u+.215,-1.47,edge(-1.47))],m)
        for i in range(8):
            _pot((i-3.5)*.554,rng.uniform(-.24,.08),.874,rng.uniform(.166,.244),rng)
        for s in [-1,1]:
            beam((s*2.15,-.912,3.104),(s*2.15,-.912,2.626),.017,'iron')
            lantern(s*2.15,-.912,2.434)


def _bower(rng):
    # Walkable barrel-vault trellis supported by six pairs of carved oak posts.
    for side in [-1,1]:
        x=side*2.5
        block(x,-8,1.05,18)
        box(x,-8,.17,.982,18,.36,'stone')
        box(x,-8,.388,1.088,18,.121,'light')
        box(x,-8,.457,.899,17.8,.041,'timber')
        for i in range(36):
            _blooms(x,-16.7+i*.49,.47,.465,rng.uniform(.52,.93),rng)
        for k in range(5):
            box(x,-8,.82+.422*k,.065,17.6,.061,'oak')
        for k in range(32):
            box(x,-8.0+(k-15.5)*.557,1.64,.045,.055,2.38,'timber')
        for j in range(6):
            y= -16.75+j*3.5
            box(x,y,1.57,.21,.227,2.92,'timber')
            box(x,y,.612,.36,.36,.396,'light')
            for z,size in [(2.687,.29),(2.88,.4),(.84,.294)]:
                box(x,y,z,size,size,.156,'oak')
            if j%2==0: lantern(x-side*.193,y,2.316)
            for l in range(7):
                _blooms(x+side*.112*sin(l),y+sin(1.9*l)*.22,.48+l*.4,.648,.958,rng)
    for i in range(17):
        a=pi*i/16
        u=2.5*cos(a)
        z=2.98+1.44*sin(a)
        box(u,-8,z,.115,18.5,.135,'oak')
        for j in range(6):
            y= -16.75+3.5*j
            if i>0:
                bar((u,y,z),(v,y,q),.168,.145,'timber')
            if i<5 or i>11:
                for k in range(2):
                    _blooms(u,y-.48+k*.916,z-.25,.84,.889,rng)
        v,q=u,z


def _plots(x,y,rng):
    # Cold frames set in staggered terraces of masonry.
    for j in range(3):
        u=x+(j-1)*2.36
        block(u,y,1.74,9.16)
        box(u,y,.192,1.74,9.16,.41,'stone')
        box(u,y,.399,1.54,8.98,.073,'timber')
        for t in [-1,1]:
            box(u+t*.81,y,.418,.137,9.12,.16,'light')
            box(u,y+t*4.5,.418,1.739,.143,.161,'light')
        for k in range(14):
            for s in [-1,1]:
                _blooms(u+s*.394,y+(k-6.5)*.608,.434,.498,rng.uniform(.44,.77),rng)


def build(manor,start):
    rng=random.Random(88736)
    for i,x in enumerate([-12,12]):
        manor(start+i,x,11.44,0,8.41,8.04)
    group('Outskirts • Églantine flower nurseries')
    box(0,0,-.056,5.13,52,.121,'gravel')
    box(0,7.05,-.05,50,4.57,.114,'plaza')
    box(0,-20.74,-.05,50,5.02,.112,'plaza')
    _bower(rng)
    for s in [-1,1]:
        box(s*12,10.14,-.046,3.995,2.818,.112,'paving')
        box(s*13.18,-15.16,-.06,15.4,7.445,.123,'gravel')
        box(s*13.18,-17.785,-.052,6.519,2.228,.126,'paving')
        _barrow(s*13.18,-15.24,'sage' if s<0 else 'red',rng)
        for j in range(2):
            _plots(s*(9.25+j*9.36),-2.66,rng)
        for j in range(4):
            x=s*(6.2+4.155*j)
            _pot(x,-10.21,0,.581,rng)
            block(x,-10.21,1.22,1.22)
        for x in [4.99,19.22]:
            for y in [12.7,21.8,-14.9,-23.56]:
                woodland.fir(s*x,y,rng.uniform(5.38,8.17))
        garden.tree(s*19.89,10.171,0,1.04,1)
        for j in range(4):
            x=s*(5.57+j*4.93)
            box(x,24.14,.63,4.55,.72,1.24,'hedge')
            block(x,24.14,4.55,.72)
            for k in range(7):
                _blooms(x+(k-3)*.644,24.14,1.12,.664,.53,rng)
