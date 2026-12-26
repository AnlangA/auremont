"""The Lantern Walk and Vine Quay. The southern shore is a timber promenade."""
from atelier import *
import garden


def _marker(x,y,high=False):
    with frame(x,y):
        block(0,0,.68,.68)
        h=3.2 if high else 1.95
        box(0,0,.11,.72,.72,.27,'shade')
        box(0,0,.3,.56,.56,.12,'light')
        cyl(0,0,.55,.27,.39,'stone',8,.21)
        cyl(0,0,.72,.24,.115,'copper',8,.18)
        cyl(0,0,(h+.72)/2,.108,h-.72,'iron',8,.077)
        cyl(0,0,h,.13,.14,'gold',8,.24)
        if high:
            for s in (-1,1):
                bar((.08*s,0,h-.15),(.74*s,0,h+.35),.067,.075,'iron')
                bar((.08*s,0,h-.72),(.59*s,0,h+.23),.057,.06,'iron')
                lantern(.72*s,0,h+.56)
            cyl(0,0,h+.25,.14,.45,'iron',8,.047)
            flag(0,0,h+.43,.83)
        else:
            lantern(0,0,h+.25)


def _parapet(length):
    """Masonry sea wall with battered piers. The water is on the -Y side."""
    box(0,.17,-.31,length,.94,.51,'shade')
    box(0,.18,.023,length,1.04,.19,'light')
    box(0,.14,.31,length,.56,.47,'stone')
    box(0,.14,.625,length,.74,.19,'light')
    box(0,.19,-3.75,length,.92,.57,'rock')
    block(0,.15,length,.63)
    count=ceil(length/6.)
    step=length/count
    for i in range(count):
        x=(i+.5)*step-length/2
        box(x,-.21,-2.48,.8,.89,3.97,'stone')
        box(x,-.26,-3.97,1.13,1.14,.91,'rock')
        box(x,-.26,-.87,1.,1.,.24,'light')
        box(x,.16,.52,.88,.89,.83,'shade')
        box(x,.16,.953,.95,.95,.12,'light')
        cyl(x,.16,1.103,.315,.18,'copper',6,.13)
        box(x,.28,.005,1.1,.84,.113,'light')


def _outer_landing(side,metal):
    """The outer viaduct meets the quay only four metres from its north end."""
    # Carry the parapet up to the southern jamb, then turn the return wall
    # into a narrow approach rail, preserving all 7.20 m to the north jamb.
    with frame(side*53,-156.3,0,side*pi/2):
        _parapet(41.4)
    with frame(side*35,-128):
        box(0,0,-.293,36,.846,.49,'shade')
        box(0,-.026,.043,36,.74,.176,'light')
        box(0,-.04,.327,36,.54,.44,'stone')
        box(0,-.036,.633,36,.695,.19,'light')
        block(0,-.1,36,.6)
        for u in (-17.59,-13.2,-8.8,-4.4,0,4.4,8.8,13.2,17.59):
            box(u,0,-2.73,.79,.94,4.65,'rock')
            box(u,0,.55,.73,.741,1.151,'shade')
            box(u,0,1.123,.78,.786,.126,'light')
            cyl(u,0,1.31,.261,.26,metal,8,.131)
    box(side*52.55,-136.036,.537,.84,.812,1.061,'shade')
    box(side*52.55,-136.036,1.086,.88,.85,.151,'light')
    cyl(side*52.55,-136.036,1.287,.261,.26,metal,8,.131)
    # Flush bands continue the bridge deck onto the paved street.
    for s in (-1,1):
        box(side*48.5,-132+s*3,.004,9,.167,.018,'light')
        box(side*48.5,-132+s*2.849,.005,9,.077,.018,'rock')


def _inlay(x,y,r,small=False):
    # A mariner's rose inlaid flush with the square.
    with frame(x,y):
        for radius,z,m in [(1.,.001,'rock'),(.937,.003,'light'),(.898,.005,'paving')]:
            cyl(0,0,z-.021,r*radius,.042,m,32)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                for s,mat in ((-1,'shade'),(1,'light')):
                    face([(0,0,.008),(s*r*.143,r*.26,.008),
                          (0,r*(.83 if i%2==0 else .56),.008)],mat)
        cyl(0,0,.006,r*.144,.012,'copper' if small else 'gold',12)


def _boardwalk(rng,accent):
    # Several long spans over a crib of square-cut piles.
    box(0,-174.74,-.28,106.14,5.14,.5,'timber')
    box(0,-174.74,.002,105.81,4.96,.027,'floor')
    box(0,-172.24,.021,106,.21,.044,'oak')
    # Leave 7.2 m between the terminal posts for the southbound viaduct.
    for side in (-1,1):
        box(28.3*side,-176.88,.024,49.4,.21,.048,'oak')
        block(28.3*side,-176.85,49.4,.41)
    for i in range(27):
        x=(i-13)*4.
        box(x,-174.65,.015,.116,4.63,.038,'timber')
        if x==0:
            continue
        box(x,-177.16,-1.76,.37,.52,5.36,'timber')
        box(x,-177.16,.848,.41,.557,.104,'iron')
        box(x,-177.16,.981,.46,.57,.128,accent)
        box(x,-176.99,-3.45,.54,.99,.191,'iron')
        for side in (-1,1):
            bar((x,-177.17,-2.38),(x+side*1.54,-177.17,-.37),.18,.22,'oak')
        if x==-4 or i==26:
            continue
        # Shallow catenary and a sturdy handrail.
        box(x+2,-177.075,.85,4,.152,.121,'oak')
        for j in range(5):
            def point(k):
                a=k/5
                return x+4*a,-177.07,.69-1.32*a*(1.-a)
            beam(point(j),point(j+1),.034,'pine',4)
        for j in range(3):
            u=x+.52+rng.uniform(.06,1.23)*2
            cyl(u,-177.5,-4.45,.16,.84,'rock',6,.23)
    for u in (-48,-34,-18,-7,7,18,34,48):
        _marker(u,-176.41)
    for x in (-41,-12,12,41):
        with frame(x,-176.13):
            block(0,0,2.5,.55)
            for u in (-.98,.98):
                for v in (-.21,.21):
                    box(u,v,.296,.108,.1,.53,'iron')
                box(u,-.21,.697,.121,.099,.62,'iron')
            for j in range(4):
                box(0,-.21+.14*j,.52,2.57,.126,.081,'oak')
            for j in range(2):
                box(0,-.16,.78+.156*j,2.54,.082,.122,'oak')


def _arbor(y,m):
    # Two wrought-iron hoops joined by a fan of slender ribs and vine sprays.
    with frame(0,y):
        for s in (-1,1):
            garden.bed(s*3.51,0,0,1.49,5.6)
        for yy in (-1.75,1.75):
            trim(0,yy,.21,6.97,5.68,.125,.092,'iron',18)
            trim(0,yy,1.57,6.96,4.18,.083,.063,m,18)
            for s in (-1,1):
                cyl(s*3.53,yy,1.34,.092,1.75,'copper',6,.074)
                cyl(s*3.53,yy,2.36,.16,.29,'gold',6,.123)
        for j in range(13):
            a=j*pi/12
            x=3.53*cos(a)
            h=2.396+3.53*sin(a)
            box(x,0,h,.081,3.85,.085,'iron')
            for s in (-1,1):
                w=s*.33
                face([(x-w,s*1.94,h-.125),(x+w,s*1.94,h-.125),
                      (x+w*1.16,s*1.84,h+.68),(x-w*1.16,s*1.84,h+.68)],'#50723b')
                face([(x-w,s*1.83,h+.17),(x+w,s*1.83,h+.17),
                      (x+w,s*1.94,h-.55),(x-w,s*1.94,h-.55)],'#df6175')
        cyl(0,0,5.23,.028,1.37,'iron',4)
        lantern(0,0,4.48)


def _build(side):
    cx=side*122
    gate=(-98 if side<0 else 119)-cx
    title='Vine Quay' if side<0 else 'Lantern Walk'
    metal='copper' if side<0 else 'gold'
    with frame(cx,0):
        group('South • '+title)
        box(0,-152.5,-3.08,106,49,5.84,'rock')
        box(0,-152.5,-.095,106,49,.17,'paving')
        with frame(-side*53,-152.5,0,-side*pi/2):
            _parapet(49)
        _outer_landing(side,metal)
        west,east=(-17,53) if side<0 else (-53,17)
        for lo,hi in ((west,gate-3.6),(gate+3.6,east)):
            with frame((lo+hi)/2,-128,0,pi):
                _parapet(hi-lo)
        for k in (-1,1):
            _marker(gate+4.84*k,-130.47,True)
        _inlay(gate,-132.5,2.91)
        _boardwalk(random.Random(926+side),metal)
        group('South • '+title+' • Promenade')
        # Both principal axes and the four approach avenues are flush with the quay.
        box(0,-152,-.018,5.74,29.97,.031,'gravel')
        for s in (-1,1):
            box(s*2.955,-152,-.011,.17,29.97,.032,'shade')
            for y in (-169.51,-132.99):
                box(s*26,y,-.003,5.25,.158,.013,'light')
            for t in (-1,1):
                box(s*26+t*2.74,-169.6,-.006,.13,4.97,.02,'shade')
            _inlay(s*26,-169.57,2.13,True)
        _arbor(-143,metal)
        _arbor(-161,metal)
        for s in (-1,1):
            for x in (s*40,s*12):
                garden.bed(x,-171.06,0,6.37,1.19)
            for y in (-140,-164):
                _marker(s*50.42,y)
            garden.bed(s*3.46,-152,0,1.67,7.23)
            garden.tree(s*3.46,-152,.25,1.13,2)
            if s==side:
                garden.bed(s*49,-146.48,0,1.53,6.23)
                garden.tree(s*49,-146.48,.28,.9,2)
            else:
                garden.tree(s*38,-130.9,0,1.13,1 if side<0 else 0)
                garden.bed(s*38,-130.9,0,6.23,1.52)
            _marker(s*7.1,-168.6)
            _marker(s*46.12,-168.6)


def build():
    for s in (-1,1):
        _build(s)
