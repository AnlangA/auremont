"""Upper rooms of the Vigil, in the same local frame as the nave."""
from atelier import *
import atelier
from armoury import _crest, _helmet, _sword
from dressing_crown import _chart, _folio, _pen, _sighting_glass

BRASS = '#af824b'
INK = '#1a263c'
TEAL = '#23535c'
WINE = '#762b37'


def _standard():
    """A pair of hooded lamps on a bronze column, free of the vaulted roof."""
    for z,r,h,t,m in [(.096,.39,.192,.34,'rock'),(.24,.295,.11,.23,'gold'),
                      (.46,.22,.35,.1,BRASS),(1.44,.084,1.72,.079,'iron'),
                      (2.252,.156,.114,.18,'gold'),(2.52,.089,.47,.06,BRASS)]:
        cyl(0,0,z,r,h,m,8,t)
    beam((-.64,0,2.29),(.64,0,2.29),.052,BRASS)
    for s in (-1,1):
        beam((0,0,1.8),(.54*s,0,2.29),.036,'gold')
        lantern(.51*s,0,2.56)
    ball(0,0,2.824,.115,.115,.17,'gold',8)
    lights.append((*atelier._world(0,0,2.54),540))


def _runner(colour):
    box(0,0,.012,3.87,4.62,.024,colour)
    for s in (-1,1):
        box(1.78*s,0,.026,.042,4.49,.004,BRASS)
        box(0,2.169*s,.029,3.76,.046,.005,'gold')
        for j in range(-4,5):
            box(.34*j,s*1.992,.03,.105,.105,.008,'gold' if j%2 else 'linen',pi/4)


def _table():
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*1.083,t*.52
            cyl(x,y,.464,.073,.894,'timber',8,.098)
            cyl(x,y,.108,.112,.115,BRASS,8,.092)
            cyl(x,y,.848,.119,.066,'gold',8)
        box(s*1.083,0,.36,.128,1.15,.124,'oak')
        bar((.67*s,0,.365),(1.03*s,0,.866),.108,.095,'oak')
    box(0,0,.36,2.2,.115,.129,'timber')
    box(0,0,.884,2.422,1.24,.096,BRASS)
    box(0,0,.953,2.55,1.34,.12,'oak')
    for s in (-1,1):
        box(0,s*.603,1.015,2.46,.022,.005,'gold')
        box(1.196*s,0,1.015,.022,1.23,.005,'gold')
    # The lamp standards illuminate the aisle, a small taper lights each desk.
    with frame(1.174,-.468,1.016):
        cyl(0,0,.017,.068,.034,BRASS,8)
        cyl(0,0,.085,.038,.108,'gold',6,.017)
        cyl(0,0,.153,.065,.039,BRASS,8)
        cyl(0,0,.254,.037,.166,'linen',8)
        ball(0,0,.385,.026,.026,.065,'glow',6)
        lights.append((*atelier._world(0,0,.432),102))


def _stool(x,y,colour):
    with frame(x,y,.025):
        for k in range(3):
            a=k*tau/3
            beam((.27*cos(a),.27*sin(a),0),(.18*cos(a),.18*sin(a),.48),.046,'oak')
        cyl(0,0,.464,.308,.099,'timber',10)
        cyl(0,0,.538,.29,.065,colour,10,.27)


def _rack():
    """Easel-mounted heater shield and four war swords facing the centre aisle."""
    for s in (-1,1):
        box(1.35*s,0,1.33,.115,.176,2.66,'oak')
        box(1.35*s,0,.118,.296,.83,.18,'timber')
        for t in (-1,1):
            bar((1.35*s,.31*t,.155),(1.35*s,0,.68),.074,.068,'oak')
        cyl(1.35*s,0,2.752,.137,.24,'gold',6,.023)
        box(0,0,1.48+s*.91,2.82,.113,.163,'timber')
        for x in (.845,1.168):
            _sword((x*s,-.159,2.23),pi,1.015)
            box(x*s,-.112,1.876,.178,.193,.055,BRASS)
    box(0,0,1.445,1.364,.16,2.29,'oak')
    _crest(0,-.132,1.584,.644)


def _strategy():
    """Painted relief map of the causeways with a central keep and signal flags."""
    _table()
    with frame(0,0,1.014):
        box(0,0,.026,2.22,1.14,.046,TEAL)
        for x in (-1.08,1.08):
            beam((x,-.58,.079),(x,.58,.079),.04,'gold')
        for i in range(-2,3):
            x=i*.39
            for y in (-.284,.237):
                box(x,y,.082,.301,.339,.076,'pine')
                box(x,y,.124,.188,.21,.021,'shade')
                if i<2:
                    box(x+.19,y,.107,.117,.056,.022,'gold')
                cyl(x,y,.189,.064,.121,'stone',8)
                cyl(x,y,.297,.087,.105,'slate',8,.008)
            box(x,-.028,.099,.056,.212,.017,BRASS)
        for x,y in [(-.69,.28),(.867,-.289),(.10,.29)]:
            cyl(x,y,.352,.009,.47,'timber',5)
            face([(x,y,.584),(x+.168,y,.529),(x,y,.469)],'red' if x>0 else 'navy')


def _scribe(colour):
    _table()
    _stool(0,-1.03,colour)
    _folio(-.141,-.165,1.016,-.094,colour,True)
    _folio(-.796,.247,1.016,.158,'navy')
    _pen(.474,-.212,1.018)
    _chart(.709,.267,1.016,.08)


def _case(rng):
    """Double-sided travelling library, with book spines painted on each shelf."""
    for s in (-1,1):
        x=1.425*s
        box(x,0,1.542,.154,.8,3.084,'oak')
        box(x,0,.137,.227,.91,.274,'timber')
        cyl(x,0,3.198,.124,.234,'gold',8,.028)
    box(0,0,1.526,2.78,.051,2.862,'timber')
    box(0,0,2.982,3.095,.937,.129,'timber')
    box(0,0,2.896,3.05,.873,.047,'gold')
    for row in range(7):
        h=.187+row*.443
        box(0,0,h,2.76,.796,.075,'oak')
        if row==6:
            break
        for side in (-1,1):
            x=-1.32
            while x<1.24:
                end=min(x+rng.uniform(.107,.221),1.32)
                base=h+.039
                top=base+rng.uniform(.245,.392)
                y=side*rng.uniform(.319,.374)
                m=rng.choice((WINE,INK,TEAL,'timber','red','oak'))
                face([(x,y,base),(end,y,base),(end,y,top),(x,y,top)],m)
                face([(x,y,top),(end,y,top),(end,0,top),(x,0,top)],'linen')
                stamp=y+.004*side
                face([(x+.015,stamp,top-t) for t in (.062,.084)]
                     +[(end-.015,stamp,top-t) for t in (.084,.062)],'gold')
                x=end+.006


def _armillary():
    for z,r,h,t,m in [(.149,.74,.298,.699,'marble'),(.344,.644,.108,.514,'gold'),
                      (.609,.367,.461,.228,'timber'),(.897,.262,.134,.462,BRASS)]:
        cyl(0,0,z,r,h,m,12,t)
    with frame(0,0,2.086):
        ball(0,0,0,.52,.52,.52,TEAL,14)
        beam((0,-.62,-1.16),(0,.62,1.16),.048,BRASS)
        for side in (-1,1):
            ball(0,.62*side,1.16*side,.106,.106,.106,'gold')
            beam((0,0,-1.146),(0,.62*side,-.998),.051,BRASS)
        for k,tilt in enumerate((0.,.47,1.57,-.77)):
            r=1.144-.115*k
            def point(i):
                a=i*tau/28
                return (r*cos(a),r*sin(a)*cos(tilt),r*sin(a)*sin(tilt))
            for i in range(28):
                beam(point(i),point(i+1),.047 if k==0 else .027,'gold' if k%2 else BRASS,5)
                if k==1 and i%7==0:
                    ball(*point(i),.109,.109,.109,'gold' if i%2 else 'copper')
        # Three brass claws support the outer equatorial circle.
        for i in range(3):
            a=tau*i/3
            beam((.32*cos(a),.32*sin(a),-1.133),(1.144*cos(a),1.144*sin(a),0),.046,BRASS)
        lights.append((*atelier._world(0,0,.96),205))


def _telescope():
    for j in range(3):
        a=tau*j/3
        beam((.749*cos(a),.749*sin(a),.03),(.127*cos(a),.127*sin(a),1.36),.067,'timber')
        beam((0,0,.57),(.49*cos(a),.49*sin(a),.57),.021,BRASS)
    cyl(0,0,1.401,.182,.223,'gold',10,.098)
    def axis(length):
        return (length,0,1.58+length*.348)
    for start,end,r,m in [(-.864,-.704,.058,'iron'),(-.704,-.38,.071,'gold'),
                          (-.38,.68,.123,'oak'),(.68,.946,.156,BRASS),(.946,.982,.148,'glass')]:
        beam(axis(start),axis(end),r,m,12)
    for t in (-.351,.074,.641):
        beam(axis(t),axis(t+.046),.14,'gold',12)


def build():
    rng=random.Random(1763)
    for z,title,colour in [(22.2,'Sentries',WINE),(27.4,'War council',TEAL),
                           (32.6,'Royal archive','red'),(37.8,'Meridian hall',INK)]:
        group('Citadel • '+title)
        for side in (-1,1):
            # Mirrored bays face the processional aisle. Transverse routes
            # at y=-10 and y=6 connect the tower stairs and the windows.
            with frame(4.16*side,0,z):
                loft = title == 'Meridian hall'
                for y in (-6.81, 15.54 if loft else 3.13):
                    with frame(0,y):
                        _standard()
                for north,y in enumerate((-14.19,13.6 if loft else 11.89)):
                    with frame(0,y):
                        _runner(colour)
                        if title=='Sentries':
                            with frame(1.28*side,0,.025,-side*pi/2):
                                _rack()
                            with frame(-.469*side,0,.025,-side*pi/2):
                                _table()
                                for x in (-.775,.775):
                                    _helmet(x,.136,1.014)
                                _chart(0,-.126,1.015,.09)
                        elif title=='War council':
                            if side==1:
                                _strategy()
                                for end in (-1,1):
                                    _stool(.52*end,-1.16,colour)
                                    _stool(.52*end,1.16,colour)
                            else:
                                _scribe(colour)
                        elif title=='Royal archive':
                            with frame(1.28*side,0,.025,-side*pi/2):
                                _case(rng)
                            with frame(-.47*side,0,.025,-side*pi/2):
                                _scribe(colour)
                        elif north:
                            _armillary()
                        else:
                            with frame(0,0,.025,side*.82):
                                _telescope()
                            _sighting_glass(.577,1.386,1.038,side*.65)
                            box(.577,1.386,.524,.79,.64,1.029,'oak')
