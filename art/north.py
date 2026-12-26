"""Twin civic islands. Plots sit on four quadrants split by the compass walks."""
from atelier import *
import garden


def _quay(span, segment_count, setback):
    """-Y points out over the lake. A dark recessed blind arcade reaches the water."""
    y = .13
    block(0, y, span, .59)
    for z, w, h, m in ((-4.36, .91, .54, 'rock'), (-.56, .78, .33, 'shade'),
                        (-.27, 1.01, .23, 'stone'), (-.125, 1.29, .105, 'light'),
                        (.095, .62, .21, 'shade'), (.73, .33, .11, 'stone'),
                        (.845, .46, .14, 'light')):
        box(0, y, z, span, w, h, m)
    pitch = span / segment_count
    for j in range(segment_count):
        x = (j + .5) * pitch - span/2
        # The size of a bay follows its pier spacing.
        w = min(5.98, pitch - 1.14)
        arch(x, -.065, -4.79, w, 3.71, .16, 'shade', 9)
        trim(x, -.172, -4.79, w, 3.71, .29, .25, 'stone', 9)
        box(x, -.301, -1.008, .39, .19, .56, 'light')
        box(x, .121, .419, pitch-.19, .12, .428, 'iron')
        box(x, .119, .437, pitch-.91, .15, .338, 'copper')
        for s in (-1,1):
            xx=x+s*pitch*.25
            box(xx, .122, .482, .277, .42, .66, 'shade')
            box(xx, .12, .243, .373, .47, .121, 'light')
        xx=x+pitch*.5
        if j+1 != segment_count:
            cyl(xx, -.17, -2.72, .758, 5.29, 'rock', 8, .42)
            cyl(xx, -.17, -.294, .48, .27, 'shade', 8, .61)
            box(xx, .14, .48, .624, .651, 1.14, 'stone')
            box(xx, .14, 1.016, .72, .72, .147, 'light')
            if (j+setback)%3==0:
                cyl(xx, .14, 1.24, .201, .278, 'copper', 6, .129)
                cyl(xx, .14, 1.58, .181, .42, 'glow', 6, .209)
                cyl(xx, .14, 1.94, .322, .331, 'iron', 6, .031)


def _bridge_quay(span, bays):
    """Split the arcade around a 7.20 m landing. Local -Y faces the bridge."""
    wing = span/2-3.6
    for s in (-1,1):
        with frame(s*(3.6+wing/2),0):
            _quay(wing,bays,1)
        # Capped balustrade ends kept outside the edge of the carriageway.
        x=s*4.02
        box(x,.17,.53,.715,.69,1.1,'stone')
        box(x,.17,1.088,.806,.813,.148,'light')
        cyl(x,.17,1.238,.271,.18,'copper',8,.197)
        ball(x,.17,1.435,.17,.17,.179,'gold')
        # Bridge lane markers, picked up again by the compass promenade.
        box(s*3.,.31,.002,.167,.62,.014,'light')
        box(s*2.849,.31,.003,.077,.62,.015,'rock')


def _beacon(x, y, east):
    """Lantern capitals surmount the corner piles."""
    block(x, y, 2.4, 2.4)
    for z,r,h,top,m in ((-2.24,1.95,6.33,1.28,'rock'),(-1.23,1.74,.19,1.71,'stone'),
                        (.17,1.53,.22,1.47,'shade'),(.89,1.44,.33,1.32,'light'),
                        (1.85,1.18,1.78,.93,'stone'),(2.68,1.17,.36,1.35,'shade'),
                        (2.94,1.46,.18,1.44,'light'),(3.12,1.15,.27,1.01,'copper'),
                        (4.13,.52,1.96,.39,'glow'),(5.04,1.29,.3,1.35,'light'),
                        (5.33,1.47,.23,1.51,'gold')):
        cyl(x,y,z,r,h,m,8,top)
    for j in range(8):
        with frame(x,y,0,j*pi/4):
            cyl(0,-.975,4.05,.121,2,'iron',6,.087)
            cyl(0,-.975,4.83,.156,.17,'gold',6,.192)
    if east:
        cyl(x,y,5.98,1.65,1.18,'slate',8,.72)
        cyl(x,y,7.81,.79,2.64,'slate',8,.03)
    else:
        cyl(x,y,5.76,1.58,.82,'copper',12,1.1)
        cyl(x,y,6.38,1.12,.44,'copper',12,.73)
        cyl(x,y,6.68,.67,.24,'gold',12,.29)
    flag(x,y,9.04 if east else 6.8,.84)


def _ceremonial_arch(east):
    """Free-standing triumphal arch framing the central public thoroughfare."""
    with frame(0,-41.95):
        portal(0,0,0,8.36,8.07,1.58,'stone',13.125,9.5)
        for s in (-1,1):
            with frame(0,s*.8,a=pi if s>0 else 0):
                trim(0,-.094,0,8.36,8.07,.27,.425,'shade',16)
                trim(0,-.212,0,8.48,8.13,.17,.082,'gold',16)
                for j in range(17):
                    a,b=pi*(j+.023)/17,pi*(j+.977)/17
                    solid([(r*cos(t),3.89+r*sin(t)) for r,t in
                           ((4.389,a),(4.844,a),(4.844,b),(4.389,b))],
                          -.33,-.16,'light')
                for side in (-1,1):
                    x=side*5.492
                    for z,w,h,m in ((.53,1.64,1.16,'shade'),(1.11,1.79,.16,'light'),
                                     (1.34,1.35,.35,'stone'),(7.91,1.46,.38,'shade'),
                                     (8.24,1.71,.31,'light'),(8.47,1.88,.19,'gold')):
                        box(x,0,z,w,.936,h,m)
                    block(x,-.16,1.68,.61)
                    for d in (-.39,.39):
                        cyl(x+d,0,4.638,.341,6.49,'light',10,.268)
                        for z in (1.59,7.62): cyl(x+d,0,z,.39,.162,'copper',10)
                    banner(x,-.432,7.52,1.01,3.61)
                    lantern(x,-.616,2.611)
                    box(x,-.289,2.311,.413,.933,.157,'light')
                # Keystone carved in two projecting halves.
                solid([(-.47,9.063),(.47,9.063),(.23,7.94),(-.23,7.94)],
                      -.485,-.084,'shade')
                beam((0,-.47,8.65),(0,-.577,8.65),.289,'gold',8)
        for z,w,d,h,m in ((9.06,13.78,2.08,.39,'shade'),(9.42,14.1,2.37,.18,'light'),
                          (9.72,13.38,1.84,.48,'stone'),(10.021,13.78,2.119,.13,'gold')):
            box(0,0,z,w,d,h,m)
        for s in (-1,1):
            cyl(s*5.49,0,10.64,.86,1.29,'stone',8,.59)
            cyl(s*5.49,0,11.39,.728,.292,'copper',8,.617)
            flag(s*5.49,0,11.52,1.12)
        rise=3.36 if east else 2.37
        solid([(-4.565,10.08),(4.565,10.08),(0,10.08+rise)],-.838,.838,'stone')
        for s in (-1,1):
            bar((0,0,10.1+rise),(s*4.91,0,9.948),.29,2.035,'slate' if east else 'copper')
            beam((0,-1.031,10.1+rise),(s*4.91,-1.031,9.948),.041,'gold',6)
        for s in (-1,1):
            beam((0,s*.84,11.05),(0,s*.964,11.05),.797,'gold',16)
            beam((0,s*.96,11.05),(0,s*.99,11.05),.699,'navy',16)
            for i in range(8):
                a=i*pi/4
                bar((0,s*.998,11.05),(.599*cos(a),s*.998,11.05+.599*sin(a)),.083,.055,'gold')
            ball(0,s*1.014,11.05,.202,.101,.202,'gold',8)


def _lamp(x,y):
    block(x,y,.488,.488)
    cyl(x,y,.25,.31,.55,'shade',8,.26)
    cyl(x,y,1.67,.139,2.38,'iron',8,.062)
    for z,r in ((.59,.184),(2.83,.174)):
        cyl(x,y,z,r,.138,'gold',8)
    lantern(x,y,3.164)


def _seat(x,y,a):
    with frame(x,y,0,a):
        block(0,0,2.31,.62)
        for xx in (-.934,.934):
            box(xx,0,.231,.29,.62,.49,'shade')
            box(xx,.26,.681,.13,.105,.71,'iron')
        for k in range(4): box(0,-.232+.158*k,.516,2.37,.14,.083,'oak')
        for k in range(2): box(0,.205,.799+.181*k,2.394,.109,.159,'timber')


def _inlay(east):
    """Two-tone Florentine compass rose in the crossing of the promenades."""
    accent='copper' if east else 'red'
    for s in (-1,1):
        for along in (-1,1):
            box(3.22*s,along*24.5,.004,.314,37.51,.018,'shade')
            box(3.585*s,along*24.5,.005,.089,37.52,.021,'light')
            box(s*30.21,along*3.22,.004,50.91,.309,.021,'shade')
            box(s*30.21,along*3.59,.004,50.91,.081,.019,'light')
            for j in range(19):
                box(3.22*s,along*(6.513+1.95*j),.021,.184,.184,.018,'light',pi*.25)
            for j in range(24):
                box(s*(6.618+2*j),along*3.22,.021,.188,.188,.018,'light',pi*.25)
    for i,(r,m) in enumerate(((6.71,'shade'),(6.56,'light'),(6.48,accent),
                               (6.1,'shade'),(5.95,'gravel'),(4.25,'light'))):
        cyl(0,0,-.008+i*.004,r,.061,m,64)
    for j in range(32):
        a=j*pi/16
        with frame(0,0,.048,a):
            if j%2==0:
                length=5.85 if j%4==0 else 4.208
                for s in (-1,1):
                    face([(0,0,0),(s*.372,2.07,0),(0,length,0)],
                         accent if s<0 else 'shade')
            face([(0,6.18,0),(.12,6.286,0),(0,6.43,0),(-.12,6.286,0)],'light')
    cyl(0,0,.053,.894,.036,'gold',32)
    cyl(0,0,.062,.727,.032,'navy',32)
    for j in range(8):
        with frame(0,0,.087,j*pi/4):
            face([(0,0,0),(.111,.311,0),(0,.611,0),(-.111,.311,0)],'gold')


def _promenade(east):
    _inlay(east)
    for s in (-1,1):
        for d in (-1,1):
            _lamp(s*4.88,d*5.33)
            _lamp(s*4.88,d*32.09)
            _lamp(s*48.81,d*4.91)
            # Keep the two stair mouths behind the Royal Lists clear.
            beside_lists = east and s<0 and d<0
            _seat((42.4 if beside_lists else 39.61)*s,d*5.53,pi if d<0 else 0)
            _seat((13.34 if beside_lists else 15.62)*s,d*5.519,pi if d<0 else 0)
            _seat(5.37*s,d*24.15,-s*pi/2)
            garden.bed(s*19.51,d*5.32,.01,4.11,1.31)
            x,y=s*5.166,d*16.481
            block(x,y,1.74,1.74)
            cyl(x,y,.11,1.074,.256,'light',12)
            cyl(x,y,.26,1.019,.234,'stone',12)
            cyl(x,y,.391,.984,.059,'hedge',12)
            garden.tree(x,y,.384,1.21,2)
        x=s*39.31
        cyl(x,40.77,.19,1.434,.426,'stone',12)
        cyl(x,40.77,.422,1.24,.076,'grass',12)
        block(x,40.77,2.68,2.68)
        garden.tree(x,40.77,.42,1.009,(0 if east else 3))
        for xx in (10.22,42.71):
            _lamp(s*xx,-42.42)
            _lamp(s*xx,42.06)


def build():
    for sign,name in ((-1,'West'),(1,'East')):
        with frame(130*sign,124):
            group('North • '+name+' / Arcaded quay')
            box(0,0,-3.1,112,88,5.74,'rock')
            box(0,0,-.14,112,88,.26,'paving')
            for s in (-1,1):
                with frame(s*29.8,-44): _quay(52.4,7,1)
                with frame(s*56,0,0,s*pi/2):
                    if s==sign:
                        _bridge_quay(88,6)
                    else:
                        _quay(88,12,0)
                for d in (-1,1):
                    _beacon(s*55.36,d*43.36,sign>0)
            with frame(0,44,0,pi): _bridge_quay(112,7)
            group('North • '+name+' / Bridge arch')
            _ceremonial_arch(sign>0)
            group('North • '+name+' / Piazza')
            _promenade(sign>0)
