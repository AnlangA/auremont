"""The Bell and Olive • terraced piazza and open coffee loggia."""
from atelier import *
from woodland import fir
from garden import bed


def _loggia():
    roof(0,17,17.2,9.8)
    for j in (-1,1):
        with frame(0,17+j*4.35,0,pi if j>0 else 0):
            for x in (-5.4,0,5.4):
                portal(x,0,0,4.74,5.42,.51,'stone',5.4,5.96)
                trim(x,-.252,.04,4.74,5.42,.29,.244,'light')
                solid([(x-.145,5.343),(x+.145,5.343),(x+.243,5.857),(x-.243,5.857)],-.486,-.309,'shade')
            box(0,0,5.98,16.67,.84,.206,'shade')
            for x in (-8.1,-2.7,2.7,8.1):
                box(x,0,.34,.881,.932,.68,'shade')
                box(x,0,.69,.91,.97,.143,'light')
                cyl(x,-.303,1.84,.31,2.31,'light',10,.257)
                box(x,0,3.098,.996,1.336,.166,'light')
                block(x,-.076,.894,1.08)
                bar((x,0,3.739),(x,-.926,3.739),.068,.068,'iron')
                lantern(x,-.84,3.389)
            for x in range(-8,9):
                box(x,-.308,5.762,.21,.43,.22,'light')
            face([(-8.82,-.58,6.118),(8.82,-.58,6.118),(6.43,4.35,8.46),(-6.43,4.35,8.46)],'tile')
        face([(8.82*j,12.07,6.118),(8.82*j,21.93,6.118),(6.43*j,17,8.46)],'tile')
        box(j*8.2,17,5.836,.393,9.3,.45,'timber')
    box(0,17,6.029,17.63,9.86,.159,'timber')
    for j in (-1,1):
        for k in (-1,1):
            beam((8.82*j,17+4.93*k,6.12),(6.43*j,17,8.46),.117,'copper')
        cyl(j*6.4,17,8.75,.1,.83,'gold',8,.025)
    beam((-6.5,17,8.5),(6.5,17,8.5),.143,'copper',8)
    for i in range(-4,5):
        box(i*1.834,17,5.83,.151,9.7,.298,'oak')
    # The bar, fluted panels, brass rail, clay mugs and bottles.
    box(0,16.1,.52,10.4,1.1,1.04,'oak')
    block(0,16.1,10.6,1.29)
    box(0,16.1,1.08,10.62,1.33,.128,'marble')
    beam((-5.2,15.33,.257),(5.2,15.33,.257),.032,'gold')
    for i in range(-4,5):
        x=i*1.12
        box(x,15.522,.532,.973,.085,.807,'timber')
        box(x,15.462,.532,.86,.06,.699,'oak')
        box(x,15.407,.532,.19,.054,.19,'gold',0)
        beam((x,15.57,.26),(x,15.33,.26),.021,'iron')
        if i%2:
            cyl(x,16.1,1.286,.09,.279,'glass',8)
            cyl(x,16.1,1.477,.09,.113,'glass',8,.032)
            cyl(x,16.1,1.571,.037,.088,'gold',8)
        for a in (-.21,.21):
            cyl(x+a,15.84,1.217,.063,.145,'linen',8,.079)
            cyl(x+a,15.84,1.288,.062,.007,'timber',8)
    for x in (-5.4,0,5.4):
        beam((x,17,4.81),(x,17,5.92),.026,'iron')
        lantern(x,17,4.48)


def _seat(x,y,color):
    with frame(x,y,0,.08*x):
        cyl(0,0,.76,.766,.099,'marble',14)
        cyl(0,0,.687,.729,.052,'copper',14)
        cyl(0,0,.352,.077,.678,'iron',8)
        cyl(0,0,.09,.382,.18,'iron',8,.137)
        block(0,0,1.34,1.35)
        for s in (-1,1):
            with frame(s*.997,0,0,-s*pi/2):
                block(0,0,.52,.57)
                cyl(0,0,.468,.276,.08,'oak',10)
                for k in (-1,1):
                    bar((.22*k,-.195,0),(.159*k,-.143,.46),.046,.049,'iron')
                    bar((.23*k,.186,0),(.202*k,.226,.978),.044,.052,'iron')
                box(0,.221,.885,.482,.065,.118,'oak')
                bar((-.185,.218,.52),(.185,.218,.86),.034,.032,'iron')
                bar((.185,.218,.52),(-.185,.218,.86),.034,.032,'iron')
            cyl(s*.446,0,.828,.145,.031,'linen',8)
            cyl(s*.446,0,.891,.05,.101,'copper',8,.069)
            cyl(s*.446,0,.94,.061,.009,'timber',8)
        cyl(0,0,1.998,.036,3.954,'oak',7)
        cyl(0,0,3.94,.082,.314,'gold',8,.024)
        for i in range(12):
            a,b=i*pi/6,(i+1)*pi/6
            def pt(t,r,h):
                return (r*cos(t),r*sin(t),h)
            c=color if i%2 else 'linen'
            face([pt(a,.025,3.78),pt(a,1.22,3.331),pt(b,1.22,3.331),pt(b,.025,3.78)],c)
            face([pt(a,1.22,3.331),pt(a,2.096,2.876),pt(b,2.096,2.876),pt(b,1.22,3.331)],c)
            face([pt(a,2.096,2.876),pt(a,2.096,2.77),pt((a+b)/2,2.046,2.619),pt(b,2.096,2.77),pt(b,2.096,2.876)],c)
            beam((0,0,2.739),pt(a,1.22,3.308),.022,'oak',4)


def build(manor,start):
    manor(start,-15,13,0,8.6,8.8)
    manor(start+1,15,13,0,8.29,8.14)
    group('Outskirts • The Bell and Olive')
    box(0,-4.026,-.066,39.18,33,.142,'plaza')
    box(0,17.583,-.057,17.71,10.256,.122,'marble')
    box(0,-23.27,-.041,7.514,5.45,.08,'gravel')
    box(0,24.149,-.041,6.3,3.70,.08,'gravel')
    _loggia()
    for s in (-1,1):
        for y in (-15,-5,5):
            _seat(s*7.4,y,'red')
            _seat(s*15.14,y,'sage')
        for y in (-19,-11,-1,9,17,22):
            fir(s*22.346,y,8.42+.92*cos(y))
        for y in (-10,0):
            box(s*21,y,-.05,8,3.84,.094,'gravel')
        for y in (-15,-5,5):
            box(s*19.12,y,.236,.776,6.2,.487,'stone')
            box(s*19.12,y,.518,.895,6.28,.093,'light')
            box(s*19.12,y,.783,.541,5.727,.468,'hedge')
            block(s*19.12,y,.84,6.34)
        bed(s*8,-22,0,6.54,2.1)
        bed(s*15.4,-22,0,6.11,2.1)
        for x in (3.75,10.28):
            box(s*x,-3.862,.012,.101,32.792,.019,'light')
    for r,z,m in [(2.814,.019,'shade'),(2.661,.024,'light'),(2.521,.029,'basalt')]:
        cyl(0,-4,z-.02,r,.04,m,48)
    for i in range(16):
        a=pi*i/8
        def petal(theta,r): return (cos(theta)*r,sin(theta)*r-4,.034)
        face([petal(a,.31),petal(a+pi/16,1.032),petal(a,2.355 if i%2 else 1.83),petal(a-pi/16,1.032)],'light' if i%2 else 'gold')
