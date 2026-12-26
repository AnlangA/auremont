"""The knot garden of the two herbalists, with a pair of honey counters."""
from atelier import *
from woodland import fir


def _ribbon(a,mat):
    # Two lobed hedges weave over and under each other at their crossings.
    prior=None
    for i in range(65):
        t=i*tau/64
        phase=4*t+a
        r=3.35+1.25*cos(phase)
        z=.78+.28*sin(phase)
        row=[((r+u)*cos(t),(r+u)*sin(t),v) for u,v in
             ((-.29,.18),(-.235,z-.09),(-.16,z),(.16,z),(.235,z-.09),(.29,.18))]
        if prior:
            for j in range(5):
                face([prior[j],row[j],row[j+1],prior[j+1]],mat if j==2 else 'hedge')
        prior=row


def _garden(x,y,rng,k):
    with frame(x,y):
        for i in range(4): block(0,0,10.04,4.13,i*pi/4)
        for z,r,h,m in [(.051,5.44,.16,'ashlar'),(.16,5.49,.082,'light'),(.21,5.23,.035,'gravel')]:
            cyl(0,0,z,r,h,m,8)
        _ribbon(0,'leaf')
        _ribbon(pi,'moss')
        for i in range(48):
            t=i*tau/48
            for r in (1.71,3.34):
                if r>2 and abs(cos(4*t))<.49: continue
                with frame(r*cos(t),r*sin(t),.22,t):
                    for j in range(3):
                        a=j*pi/3+.37
                        u,v=.37*cos(a),.37*sin(a)
                        face([(-u,-v,0),(u,v,0),(u,v,.84),(-u,-v,.84)],'#df6175')
                    for j in range(2):
                        z=rng.uniform(.45,.8)
                        u,v=rng.uniform(-.11,.11),rng.uniform(-.1,.1)
                        face([(0,-.02,0),(.03,.02,0),(u,v,z)],'leaf')
                        c=('#9776ad','#f7ce74','#e7e4d2','#805894')[(i//6+k)%4]
                        for l in range(4):
                            a=l*pi/2
                            face([(u,v,z),(u+.116*cos(a-.59),v+.116*sin(a-.59),z+.079),
                                  (u+.116*cos(a+.59),v+.116*sin(a+.59),z+.079)],c)
        for z,r,h,t,m in [(.34,.79,.24,.79,'shade'),(.81,.56,.7,.43,'stone'),
                           (1.22,.69,.14,.69,'light'),(1.49,.27,.42,.81,'copper'),
                           (1.71,.845,.085,.84,'gold'),(1.77,.78,.076,.7,'gravel')]:
            cyl(0,0,z,r,h,m,12,t)
        for i in range(9):
            with frame(0,0,1.8,i*tau/9):
                face([(.11,-.33,0),(.11,.33,0),(1.,.33,1.),(1.,-.33,1.)],'#df6175')


def _counter(x,y):
    with frame(x,y):
        block(0,0,3.8,1.22)
        for s in (-1,1):
            for t in (-1,1):
                box(1.69*s,.45*t,1.32,.119,.119,2.68,'oak')
            box(0,.49*s,.695,3.52,.066,.238,'timber')
            face([(-2,0,3.17),(2,0,3.17),(2,s*.95,2.57),(-2,s*.95,2.57)],'linen')
        beam((-2,0,3.17),(2,0,3.17),.07,'oak')
        box(0,0,.84,3.76,1.12,.108,'oak')
        for i in range(7):
            with frame((i-3)*.437,.08 if i%2 else -.14,.895):
                for z,r,h,t,m in [(.066,.121,.132,.182,'#96511d'),(.187,.182,.112,.167,'#c78123'),
                                    (.274,.167,.062,.105,'#e3a738'),(.319,.143,.042,.146,'linen'),
                                    (.367,.102,.059,.099,'oak')]:
                    cyl(0,0,z,r,h,m,8,t)
                box(0,-.183,.173,.118,.012,.098,'linen')
        for s in (-1,1): lantern(1.67*s,-.65,2.26)


def build(manor,start):
    group('Outskirts • Balm and marjoram')
    rng=random.Random(1405)
    box(0,0,-.017,5.6,51.94,.043,'gravel')
    for y in (-22,-6.5,10):
        box(0,y,-.02,49.86,3.36,.06,'paving')
    for i,s in enumerate((-1,1)):
        x=11*s
        manor(start+i,x,15,0,8.3,8)
        group('Outskirts • Cloister herbs')
        box(x,13.35,-.016,3.45,3.41,.047,'paving')
        for k,y in enumerate((-14.4,1.54)): _garden(x,y,rng,2*i+k)
        _counter(5.29*s,13)
        for j,y in enumerate((-18,-11,-2,6,14,21)):
            fir(21*s,y,6.72+1.86*sin(3*j+i))
        for y in (-14,1,18):
            box(18.89*s,y,.29,.47,7,.64,'hedge')
            block(18.89*s,y,.47,7)
