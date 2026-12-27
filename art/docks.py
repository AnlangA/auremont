"""Oak swimming landings, measured at the deck edge above each ladder."""
import json
from pathlib import Path

from atelier import *

# Same unscaled site metres as highroad.span. Blender angles turn CCW from south.
PIERS = json.loads(Path(__file__).with_name('piers.json').read_text())


def bank_mouths(x, y, angle, length):
    """Project the landward ends onto a matching stretch of quay."""
    c, s = cos(angle), sin(angle)
    for u, v, a in PIERS:
        along = (u-x)*c + (v-y)*s
        out = (u-x)*s - (v-y)*c
        if abs(along) < length/2 and abs(out-8) < .001 and cos(a-angle) > .999:
            yield along


def _hawser(a,b,sag,r,m):
    prev=a
    for i in range(1,9):
        t=i/8
        pt=(a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t,
            a[2]+(b[2]-a[2])*t-4*sag*t*(1-t))
        beam(prev,pt,r,m,6)
        prev=pt


def _lamp_post(x,y):
    cyl(x,y,1.475,.084,.865,'iron',8,.057)
    for z in (1.227,1.799):
        cyl(x,y,z,.114,.067,'gold',8)
    cyl(x,y,1.908,.102,.139,'copper',8,.253)
    lantern(x,y,2.198)


def _lashing(x,y,z):
    for j in range(4):
        cyl(x,y,z+j*.052,.202,.049,'#c89343',10)


def _marker(x,y):
    # Traditional swallowtail, warm ochre to distinguish swimming landings.
    cyl(x,y,2.47,.059,2.98,'oak',8,.035)
    for h in (1.42,2.985,3.883):
        cyl(x,y,h,.072,.054,'gold',8)
    ball(x,y,4.032,.076,.076,.137,'gold')
    with frame(x,y,0,0 if x>0 else pi):
        def point(t,k):
            return (1.46*t, .117*sin(8.4*t), 3.866-.12*sin(4*t)-k*(.899-.27*t))
        for j in range(10):
            a=j/10
            b=(j+1)/10
            for h1,h2,m in ((0,.105,'navy'),(.105,.895,'#ce923b'),(.895,1,'navy')):
                face([point(a,h1),point(a,h2),point(b,h2),point(b,h1)],m)
        for edge in (0,1):
            face([point(1,edge),point(1,.5),point(1.27,edge)],'navy')
        for j in range(5):
            a=.14+j*.076
            b=a+.076
            for h in (.381,.606):
                level=lambda t:h+.056*cos(25*t)
                face([point(a,level(a)),point(a,level(a)+.076),
                      point(b,level(b)+.076),point(b,level(b))],'linen')


def _piles():
    stations=(4.58,6.36,8.14,9.92,11.70)
    for s in (-1,1):
        x=s*2.335
        block(x,-7.82,.366,8.45)
        box(x,-7.89,.077,.235,8.1,.164,'timber')
        box(x,-7.89,1.014,.181,8.083,.121,'oak')
        for i,t in enumerate(stations):
            y=-t
            if i%2==0:
                cyl(x,y,-2.364,.201,6.967,'timber',10,.162)
                cyl(x,y,-4.11,.218,.22,'iron',10)
                cyl(x,y,-.514,.206,.14,'iron',10)
                for z in (.59,.912):
                    _lashing(x,y,z)
                cyl(x,y,1.19,.215,.16,'copper',10,.114)
            else:
                cyl(x,y,.534,.114,1.13,'timber',8)
                _lashing(x,y,.704)
                cyl(x,y,1.105,.159,.103,'iron',8,.13)
            if i<4:
                for h in (.44,.721):
                    _hawser((x,y,h),(x,-stations[i+1],h),.105,.026,'pine')
        for a,b in ((4.58,8.14),(8.14,11.7)):
            # Diagonal braces are all above water, outside the swimming lane.
            with frame(x,-a,0,-pi/2):
                bar((0,0,-3.14),(b-a,0,-.443),.226,.192,'oak')
                bar((0,.213,-.443),(b-a,.213,-3.14),.226,.192,'timber')
                beam(((b-a)*.5,-.173,-1.79),((b-a)*.5,.368,-1.79),.099,'iron',8)
        _lamp_post(x,-4.58)
        _marker(x,-8.14)
        _lamp_post(x,-11.7)
        # Guide rails and gold-painted caps are visible from water level.
        for z in (-.08,-.33):
            box(s*2.463,-7.991,z,.084,8.055,.201,'timber')
        for z in (-.08,-.327):
            box(s*2.51,-7.991,z,.018,8.023,.031,'gold')
    for y in (-4.58,-8.14,-11.7):
        box(0,y,-.422,5.045,.289,.24,'timber')
        for s in (-1,1):
            bar((s*2.27,y,-2.351),(s*.39,y,-.508),.241,.239,'oak')
            beam((s*2.31,y-.203,-2.25),(s*2.31,y+.211,-2.25),.082,'iron',8)


def _planking(rng):
    for x in (-2.,-1.,0.,1.,2.):
        box(x,-7.876,-.219,.251,8.134,.265,'timber')
    box(0,-7.806,-.124,4.977,8.336,.085,'timber')
    n=32
    length=8.39/n
    for i in range(n):
        y=-3.60-(i+.5)*length
        z=-.056+rng.uniform(-.002,.002)
        box(0,y,z,4.971,length-.01,.122,rng.choice(('oak','oak','oak','floor')))
        if i%2==0:
            for x in (-1.892,-.97,.97,1.892):
                cyl(x,y,.011,.022,.013,'iron',6)
    # Three guide bands on the coping align precisely with the ladder.
    for s in (-1,1):
        box(s*.681,-11.651,.016,.062,.657,.012,'gold')
    box(0,-11.964,.016,1.382,.061,.012,'gold')
    box(0,-11.926,-.274,4.994,.157,.424,'timber')
    for s in (-1,1):
        box(1.53*s,-12.011,-.183,1.719,.023,.085,'#daa042')
    block(0,-12,5,.12)


def _ladder():
    for s in (-1,1):
        x=.498*s
        box(x,-12.115,-2.496,.104,.125,5.019,'oak')
        box(x,-12.182,-2.467,.053,.026,4.919,'#dbac49')
        for z in (-.094,-.431,-1.846,-3.327,-4.883):
            cyl(x,-12.112,z,.101,.102,'iron',8)
        box(x,-12.054,-.251,.141,.221,.095,'iron')
        for z in (-.082,-.404,-1.841,-3.323):
            beam((x,-12.191,z),(x,-12.226,z),.034,'gold',6)
    for j in range(16):
        z=-.218-j*.297
        beam((-.515,-12.109,z),(.515,-12.109,z),.047,'pine',8)
        for s in (-1,1):
            beam((s*.402,-12.109,z),(s*.467,-12.109,z),.055,'iron',8)
    # Matching little landing cleats stop below the deck surface.
    for s in (-1,1):
        for i in range(4):
            box(s*.501,-12.021,-.031-i*.048,.133,.331,.026,'gold')


def build():
    rng=random.Random(4914)
    viaducts=('East • Guilds', 'West • Guilds', 'East • Valley', 'West • Valley')
    for i,(x,y,a) in enumerate(PIERS):
        district=viaducts[i] if i<len(viaducts) else f'Quay {x} {y}'
        # Deck geometry extends to local y=-12, eight metres past the bank.
        with frame(x-12*sin(a),y+12*cos(a),0,a):
            group('Bathing pier • '+district)
            if i>=len(viaducts):
                box(0,-2.78,-.045,4.90,1.72,.14,'paving')
                for side in (-1,1):
                    box(2.24*side,-2.78,.03,.14,1.72,.025,'light')
                    box(.68*side,-2.78,.03,.06,1.72,.024,'gold')
            _piles()
            _planking(rng)
            group('Swim ladder • '+district)
            _ladder()
