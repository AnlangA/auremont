"""Court of the copper well."""
from atelier import *
import garden
from woodland import fir

def well():
    for i in range(4):
        block(0,0,3.20,1.32,pi*i/4)
    cyl(0,0,.13,1.72,.21,'basalt',16)
    for k in range(4):
        for j in range(16):
            with frame(0,0,.224+k*.259,(j+k*.5)*pi/8):
                box(0,1.23,0.125,.46,.34,.25,'stone' if k<3 else 'light')
    cyl(0,0,.71,1.14,.05,'water',24)
    for i in range(12):
        t=2.41*i
        cyl(.78*cos(t),.76*sin(t),.74,.049,.012,'gold',7)
    for s in (-1,1):
        box(1.51*s,0,1.92,.25,.33,3.63,'oak')
        for z in (.36,1.31,2.23,3.42):
            box(1.51*s,0,z,.28,.37,.104,'iron')
            ball(1.51*s,-.19,z,.041,.026,.041,'gold',6)
        bar((s*1.48,0,2.85),(s*.68,0,3.63),.143,.166,'timber')
        box(0,1.17*s,3.57,4.28,.21,.18,'oak')
    beam((-1.84,0,2.4),(1.94,0,2.4),.131,'oak',12)
    for j in range(10):
        beam((j*.05-.25,0,2.4),(j*.05-.211,0,2.4),.153,'pine',12)
    beam((0,-.128,2.42),(0,-.128,1.9),.027,'pine')
    beam((1.89,0,2.4),(1.89,0,1.99),.06,'iron')
    beam((1.89,0,1.99),(2.19,0,1.99),.075,'oak')
    cyl(0,-.128,1.47,.166,.41,'oak',12,.224)
    for h in (1.33,1.61):
        cyl(0,-.128,h,.197+(h-1.33)*.19,.04,'iron',12)
    for s in (-1,1):
        beam((.2*s,-.128,1.67),(0,-.128,1.925),.019,'iron')
    for j in range(8):
        a=tau*j/8
        p=(2.32*cos(a),2.32*sin(a),3.52)
        q=(2.32*cos(a+pi/4),2.32*sin(a+pi/4),3.52)
        tip=(0,0,5.21)
        face([p,q,tip],'slate')
        beam(p,tip,.051,'copper')
        beam(p,q,.099,'copper')
    cyl(0,0,5.4,.156,.66,'gold',8,.02)
    lantern(0,-1.15,3.15)

def archway():
    trim(0,0,0,6,5.92,.608,.55,'stone',24)
    trim(0,-.311,0,6.12,5.98,.18,.146,'light',24)
    for i in range(19):
        a=(i+.5)*pi/19
        solid([(r*cos(t),2.92+r*sin(t)) for t,r in
               ((a-.077,3.26),(a+.077,3.26),(a+.077,3.68),(a-.077,3.68))],
               -.444,-.262,'light' if i%2 else 'stone')
    for s in (-1,1):
        x=s*3.4
        block(x,0,1.2,1.3)
        for z,w,h,m in ((.25,1.21,.56,'rock'),(1.66,.97,2.33,'stone'),(2.93,1.26,.28,'light'),
                        (3.21,1.05,.31,'shade')):
            box(x,0,z,w,w,h,m)
        cyl(x,0,3.83,.33,1.06,'copper',8,.054)
        ball(x,0,4.39,.139,.139,.188,'gold')
        lantern(x,-.667,2.22)
    with frame(0,0,6.28):
        for j in range(8):
            a=j*pi/4
            ball(.26*cos(a),-.477,.26*sin(a),.153,.128,.153,'gold',6)
        ball(0,-.554,0,.207,.17,.207,'copper')

def trellis(rng):
    block(0,0,14.3,.7)
    for j in range(5):
        x=-7+j*3.5
        box(x,0,1.285,.185,.17,2.62,'oak')
        cyl(x,0,.287,.26,.61,'stone',8)
        ball(x,0,2.69,.118,.119,.17,'copper',6)
    for z in (.54,1.55,2.44):
        box(0,0,z,14,.121,.12,'oak')
    for j in range(24):
        x=-6.95+j*.506
        for s in (-1,1):
            bar((x,s*.06,.36),(x+2,s*.06,2.46),.048,.04,'timber')
    for j in range(190):
        x=rng.uniform(-6.9,6.9)
        z=rng.uniform(.21,2.39)
        garden._spray((x,-.11,z),-1.57,rng.uniform(-.8,1.32),rng.uniform(-1.2,1.2),.67,.6,'#50723b')
        garden._spray((x,-.165,z),-1.57,rng.uniform(.51,1.38),rng.uniform(-1.,1.),.479,.461,'#df6175')

def build(manor,start):
    manor(start,-11.,7.,0,8.6,8.6)
    manor(start+1,11.,7.,0,8.1,7.6)
    group('Outskirts • Court of the copper well')
    box(0,0,-.035,6.3,52,.08,'gravel')
    box(0,-3,-.032,50,5.2,.082,'plaza')
    cyl(0,-3,-.013,8.3,.048,'basalt',48)
    cyl(0,-3,-.011,7.97,.052,'paving',48)
    with frame(0,-3): well()
    with frame(0,-18): archway()
    rng=random.Random(418)
    for s in (-1,1):
        box(s*11,2,-.033,4.41,11,.073,'paving')
        with frame(11*s,-18):trellis(rng)
        for y in (-12,2,17):
            garden.bed(s*17.28,y,0,3.24,1.51)
        garden.bed(s*6.58,19,0,3.65,2.31)
        for y in (-22.,-14.6,3,12.,21.):
            fir(s*rng.uniform(20.5,21.57),y,rng.uniform(6.,9.3))
        garden.tree(s*9.4,-10.3,0,.93,0 if s==1 else 1)
        with frame(s*6.39,1.51,0,s*-.747):
            block(0,0,2.36,.69)
            for j in (-1,1):
                for k in (-1,1): box(.94*j,.25*k,.248,.12,.12,.52,'iron')
                box(.94*j,.297,.701,.094,.08,.73,'iron')
            for i in range(4):box(0,i*.17-.249,.494,2.39,.16,.09,'oak')
            for z in (.773,.996):box(0,.289,z,2.39,.08,.16,'oak')
