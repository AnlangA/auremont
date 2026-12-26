"""Lyre Green: an eight-sided copper bandstand facing the winged harp."""
from atelier import *
import garden
import atelier
from woodland import fir


def pavilion():
    # Faceted bell roof and an open arcade; ground stays level in all aisles.
    cyl(0,0,-.025,5.25,.10,'marble',8)
    cyl(0,0,.022,4.23,.031,'floor',8)
    for z,r,h,t,m in ((4.47,4.8,.24,5.28,'oak'),(4.67,5.32,.16,5.51,'gold'),
                      (4.94,5.66,.47,4.16,'copper'),(5.58,4.16,.81,2.69,'copper'),
                      (6.58,2.69,1.19,1.38,'copper'),(7.69,1.38,1.03,.74,'copper'),
                      (8.28,.84,.24,.77,'gold'),(8.96,.59,1.2,.59,'navy'),
                      (9.69,1.0,.43,.5,'copper'),(10.46,.50,1.11,.037,'copper')):
        cyl(0,0,z,r,h,m,8,t)
    ball(0,0,11.1,.155,.155,.221,'gold')
    atelier.roof(0,0,8,8)
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            x=4.79
            block(x,0,.62,.62)
            for z,r,h,t,m in ((.3,.37,.61,.35,'light'),(.7,.282,.22,.24,'gold'),
                                (2.4,.183,3.2,.145,'iron'),(4.14,.19,.36,.39,'oak')):
                cyl(x,0,z,r,h,m,8,t)
            rib=[(r,0,z) for r,z in ((5.66,4.72),(4.16,5.18),(2.69,5.99),(1.38,7.18),(.74,8.21))]
            for a,b in zip(rib,rib[1:]):beam(a,b,.055,'gold',5)
            beam((.59,0,8.34),(.59,0,9.6),.102,'light',6)
            beam((0,0,4.89),(x,0,4.21),.144,'oak')
            with frame(0,0,0,pi/8):
                for s in (-1,1):
                    bar((s*1.81,-4.415,3.43),(s*.85,-4.415,4.39),.11,.17,'gold')
                if i%2==0:
                    box(0,-4.42,.937,3.69,.14,.139,'oak')
                    block(0,-4.42,3.62,.185)
                    for j in range(-6,7):box(j*.258,-4.42,.495,.05,.05,.857,'iron')
                else:
                    lantern(0,-4.41,3.936)
    for x in (-2.48,2.48):
        for y in (-1.3,.45,2.2):
            block(x,y,.57,.58)
            cyl(x,y,.47,.29,.096,'red',10)
            for i in range(3):
                a=i*tau/3
                beam((x+.265*sin(a),y+.265*cos(a),0),(x+.174*sin(a),y+.174*cos(a),.45),.033,'oak',5)
    lantern(0,0,3.91)
    lights.append((*atelier._world(0,0,3.57),450))


def lyre():
    # Gilded strings stretch between a bronze yoke and a splayed foot.
    for z,r,h,t,m in ((.12,2.83,.24,2.76,'stone'),(.318,2.74,.16,2.63,'light'),
                       (.422,2.42,.071,2.42,'water'),(.763,1.092,1,.846,'marble'),
                       (1.359,1.06,.20,1.17,'gold')):
        cyl(0,0,z,r,h,m,24,t)
    for i in range(4):block(0,0,5.15,2.22,i*pi/4)
    box(0,0,4.2,2.36,.174,.135,'gold')
    for s in (-1,1):
        chain=[(s*x,0,z) for x,z in ((0,1.51),(.79,1.81),(1.32,2.45),(1.39,3.12),(1.04,4.22),(1.28,4.7),(1.51,4.77))]
        for p,q in zip(chain,chain[1:]):beam(p,q,.172,'copper',8)
        ball(*chain[-1],.208,.214,.205,'gold',8)
        for i in range(9):
            a=i*.132+.14
            solid([(s*x,z) for x,z in ((1.22,2.75),(1.74+1.17*cos(a),2.65+1.83*sin(a)),(2.1+1.6*cos(a),2.83+2.5*sin(a)),(1.81+1.12*cos(a),2.97+1.67*sin(a)))],.02,.145,'gold' if i%3==0 else 'copper')
    for i in range(-5,6):
        x=i*.161
        cyl(x,0,2.865,.022,2.61,'gold',6)
        cyl(x,0,4.295,.051,.152,'gold',6)


def build(manor,start):
    for j,s in enumerate((-1,1)):manor(start+j,s*15.5,12,0,8.44,8.58)
    group('Outskirts • Lyre Green')
    for s in (-1,1):
        box(15.5*s,0,-.045,3.15,25,.1,'gravel')
        box(15.5*s,9,-.039,19,3.9,.1,'gravel')
        garden.bed(10.81*s,-1.98,0,3.48,1.46)
        garden.bed(10.81*s,4.21,0,3.48,1.46)
        garden.tree(s*18.6,-14,0,1.39,1 if s==1 else 0)
        for y in (14,19,23):fir(7.03*s,y,8.2)
        for j in range(4):
            with frame(7.25*s,j*5.71-17,0,-s*pi/2):
                block(0,0,2.45,.67)
                for k in range(4):box(0,.168*k-.25,.474,2.48,.148,.086,'oak')
                for t in (-.936,.936):
                    box(t,0,.236,.137,.607,.485,'iron')
                    box(t,.228,.743,.122,.132,.614,'iron')
                box(0,.166,.861,2.48,.078,.253,'oak')
    box(0,-5.75,-.032,49.98,3.2,.10,'gravel')
    box(0,0,-.038,4,51.95,.104,'paving')
    cyl(0,-13,-.036,5.45,.111,'plaza',32)
    cyl(0,4,-.036,6.45,.11,'plaza',32)
    with frame(0,4,0,pi/8):pavilion()
    with frame(0,-13):lyre()
