"""The hayward's crofts at the western end of the garden suburb."""
from atelier import *
import garden
from woodland import fir

_STRAW=('#b6934b','#ab8039','#d4aa55','#bc984c','#937438')


def _fence(x,y,yaw,width):
    with frame(x,y,0,yaw):
        block(0,0,width+.15,.25)
        count=ceil(width/3.65)
        pitch=width/count
        for i in range(count+1):
            u=pitch*i-width/2
            h=1.48+.046*sin(3*u)
            cyl(u,0,h*.5-.044,.144,h,'bark',7,.118)
            cyl(u,0,h-.024,.114,.048,'oak',7,.094)
            if i==count: break
            for j in range(3):
                z=.36+j*.418
                beam((u-.078,.071,z),(u+pitch+.096,.077,z+.056*cos(5*u+j)),
                     .077,'oak',5,.063)
            if i%4==0:
                beam((u,-.06,.27),(u+pitch,-.06,1.23),.061,'timber',4)


def _truss(x,y,r,h,rng):
    with frame(x,y):
        block(0,0,r*1.78,r*1.78)
        cyl(0,0,h*.37,r*.86,.74*h,'ochre',15,r*.82)
        cyl(0,0,h*.836,r*.823,h*.338,'pine',15,.15*r)
        cyl(0,0,h*.576,.064,1.15*h,'oak',7)
        for j in range(3):
            n=32-j*5
            for i in range(n):
                a=tau*(i+.156*j)/n
                da=pi*1.14/n
                u=r*(1.03-.091*j)*rng.uniform(.958,1.03)
                b=h*(.022+.278*j)+rng.uniform(.02,.129)
                v=r*(.93-.123*j if j<2 else .139)
                t=h*(.388+j*.32)
                def pt(k,w,z):return w*cos(k),w*sin(k),z
                face([pt(a-da,u,b),pt(a+da,u,b+.044),pt(a+da,v,t),pt(a-da,v,t)],
                     rng.choice(_STRAW))
                for k in range(2):
                    c=a+da*rng.uniform(-.7,.7)
                    face([pt(c,.992*u,b-.06),pt(c+.035,u,b+.016),pt(c+.02,v*.52+u*.51,b*.5+t*.5)],
                         rng.choice(_STRAW))
        for i in range(4):
            a=i*pi/2+.34
            p=(0,0,h*1.027)
            for rr,z in ((.72,.71),(.96,.405),(1.071,.031)):
                q=(r*rr*cos(a),r*rr*sin(a),h*z)
                beam(p,q,.025,'timber',5)
                p=q


def _wagon(x,y,angle):
    with frame(x,y,0,angle):
        block(0,0,3.88,2.11)
        block(2.91,0,2.16,1.23)
        box(0,0,.92,3.85,1.74,.21,'oak')
        for side in (-1,1):
            for i in range(4):
                box(0,side*.89,1.1+i*.186,3.82,.076,.143,'oak')
            for x1 in (-1.79,-.61,.61,1.79):
                box(x1,side*.956,1.316,.121,.113,1.19,'timber')
            beam((1.66,side*.631,.844),(4,side*.612,.294),.078,'oak',7)
        for x1 in (-1.145,1.145):
            beam((x1,-1.32,.642),(x1,1.32,.642),.095,'timber')
            for side in (-1,1):
                y1=side*1.145
                hub=(x1,y1,.642)
                for n in range(12):
                    a=n*pi/6
                    p=(x1+.592*cos(a),y1,.642+.592*sin(a))
                    q=(x1+.592*cos(a+pi/6),y1,.642+.592*sin(a+pi/6))
                    beam(hub,p,.036,'oak',5)
                    beam(p,q,.075,'iron',6)
                beam(hub,(x1,side*1.32,.642),.137,'oak')
        for k in range(3):
            for j in range(2):
                ball(1.19*(k-1),.701*(j-.5),1.58,.76,.44,.79,_STRAW[k+j],8)


def build(manor,start):
    for i,x in enumerate((-11,11)):
        manor(start+i,x,10,0,8.67,8.31)
    group('Outskirts • Haywards Lane')
    box(0,0,-.033,49.98,5.81,.074,'gravel')
    box(0,0,-.035,5.02,51.98,.085,'gravel')
    rng=random.Random(971)
    for s in (-1,1):
        box(11*s,6.43,-.03,3.61,7.18,.069,'paving')
        box(s*11,9.37,-.023,8.97,1.59,.059,'paving')
        for xx in (5.86,16.05):
            garden.bed(s*xx,7.36,0,2.61,1.28)
        for x,y,h in ((21,20,11),(16.8,22.7,8),(6.8,22,8.4),(22,15,7)):
            fir(s*x,y,h)
        garden.tree(s*20.42,7.3,0,1.23,0 if s<0 else 1)
        for y in (-22.2,-5.2):
            if y<-20:
                _fence(s*13.6,y,0,18)
            else:
                _fence(s*8.2,y,0,7.2)
                _fence(s*19,y,0,7.2)
        for x in (4.6,22.6):
            _fence(s*x,-13.7,pi/2,17)
        for j in range(480):
            x=s*rng.uniform(5,22)
            y=rng.uniform(-21.8,-6)
            h=rng.uniform(.07,.4)
            face([(x-.084,y,-.01),(x+.102,y,-.01),(x+.119,y+.047,h)],
                 rng.choice(('leaf','grass','moss',_STRAW[3])))
        with frame(s*8.35,-20.2):
            block(0,0,4,1.14)
            box(0,0,.31,4,1.13,.62,'rock')
            box(0,0,.646,3.74,.92,.07,'water')
            for t in (-1,1):
                box(0,t*.52,.712,4,.14,.218,'shade')
                box(t*1.938,0,.721,.139,.937,.22,'shade')
    for x,y,r,h in [(-18.61,-17.65,2.73,5.12),(-8.15,-10.96,2.01,4.26),
                    (-18,-9.77,1.46,3.44),(18.68,-18.27,2.32,4.89),
                    (8.6,-13.54,1.6,3.47)]:
        _truss(x,y,r,h,rng)
    _wagon(14.27,-10.22,-.42)
