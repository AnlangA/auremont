"""Saint Aurelia • gilded rose, lancet windows, open belfry and ribbed vaults."""
import atelier
import stairs
from atelier import *

_BAYS = [.44 + i*4.34 for i in range(6)]
_PANES = ('#1771a3', '#bc3952', '#278e99', '#695790', '#da663e', '#66bfc0')


def _roundel(x, z, y, r, m, n=24):
    face([(x+r*cos(tau*i/n), y, z+r*sin(tau*i/n)) for i in range(n)], m)


def _wheel(x, z, y, r, t, m, n=24):
    for j in range(n):
        face([(x+k*cos(a), y, z+k*sin(a)) for a,k in (
            (tau*j/n,r-t),(tau*j/n,r),(tau*(j+1)/n,r),(tau*(j+1)/n,r-t))], m)


def _rose(y,z,s):
    # Stone outer courses, luminous central quatrefoil and two rings of petals.
    with frame(0,y,z):
        beam((0,.04,0),(0,-.18,0),s*1.09,'shade',32)
        beam((0,-.18,0),(0,-.26,0),s*1.025,'light',32)
        for i in range(12):
            a=i*pi/6
            _roundel(s*.99*cos(a),s*.99*sin(a),-.315,.035*s,'light',8)
        with sash(0,-.266,-.949*s,1.898*s,1.898*s,round_pane=True):
            _roundel(0,0,-.266,.949*s,'navy',48)
            _wheel(0,0,-.27,.977*s,.035*s,'gold',48)
            _wheel(0,0,-.272,.609*s,.045*s,'light',36)
            for i in range(12):
                a=i*pi/6
                for r,e,h,w,n,m in (
                    (.391, a, .174, .085, 10, _PANES[(i%3)*2+1]),
                    (.763, a, .144, .102, 10, _PANES[(i%3)*2]),
                    (.755, a+pi/12, .146, .083, 8, _PANES[(i+3)%6])):
                    outline=[]
                    for j in range(n):
                        u = r+h*cos(tau*j/n)
                        v = w*sin(tau*j/n)
                        outline.append((s*(u*cos(e)-v*sin(e)), -.29,
                                        s*(u*sin(e)+v*cos(e))))
                    face(outline,m)
                    _roundel(s*r*cos(e),s*r*sin(e),-.299,s*.035, 'glow' if i%3==0 else 'gold',6)
                points=[]
                for r,b in ((.2,-.019),(.9,-.008),(.9,.008),(.2,.019)):
                    points.append((s*r*cos(a+b+pi/24),-.311,s*r*sin(a+b+pi/24)))
                face(points,'gold')
            _roundel(0,0,-.313,s*.235,'light',24)
            _roundel(0,0,-.32,s*.197,'red',24)
            face([(s*r*cos(i*pi/8),-.325,s*r*sin(i*pi/8))
                  for i in range(16) for r in [.19 if i%2==0 else .095]],'gold')
            _roundel(0,0,-.333,s*.073,'glow',12)


def _point(r,b,h):
    # Two circular arcs meeting at a pointed crown.
    arc = [(r*(2*cos(i*pi/12)-1), b+h-r*sqrt(3)+2*r*sin(i*pi/12)) for i in range(5)]
    return [(r,b)]+arc+[(-x,t) for x,t in arc[-2::-1]]+[(-r,b)]


def _lancet(w=2.15,h=5.55,z=1.97):
    r=w*.5
    outer=_point(r+.145,z,h+.225)
    inner=_point(r,z,h)
    solid(outer,-.005,-.123,'light')
    box(0,-.088,z-.036,w+.52,.31,.17,'shade')
    box(0,-.13,z+.045,w+.39,.23,.12,'light')
    with sash(0,-.13,z,w,h,opening=h-r*sqrt(3)):
        face([(x,-.13,t) for x,t in inner],'navy')
        for s in (-1,1):
            with frame(s*.48*r,-.143):
                sm=.423*r
                face([(x,0,t) for x,t in _point(sm,z+.18,h-1.49*r-.14)],
                     _PANES[0 if s==1 else 3])
                dz=(h-1.83*r-.29)/4
                for j in range(4):
                    mid=z+.19+dz*(j+.5)
                    face([(0,-.01,mid-.43*dz),(sm*.88,-.01,mid),(0,-.01,mid+.43*dz),
                          (-sm*.88,-.01,mid)],_PANES[(j+s)%6])
                    _roundel(0,mid,-.02,sm*.21,'glow' if j%2==0 else 'gold',6)
        box(0,-.166,z+(h-1.32*r)/2,.086,.074,h-1.32*r,'light')
        tz=z+h-1.03*r
        _wheel(0,tz,-.165,.414*r,.055*r,'light',12)
        for i in range(4):
            _roundel(.164*r*cos(i*pi/2),tz+.164*r*sin(i*pi/2),-.172,.142*r,'#e69e32',8)
        _roundel(0,tz,-.175,.11*r,'glow',8)


def _finial(x,y,z,s):
    box(x,y,z+.17*s,.7*s,.7*s,.34*s,'light')
    cyl(x,y,z+.425*s,.51*s,.16*s,'shade',4)
    cyl(x,y,z+.984*s,.45*s,.995*s,'slate',4,.06*s)
    cyl(x,y,z+1.54*s,.099*s,.18*s,'gold',6,.032*s)


def _buttress():
    # Local -Y points out from the wall.
    block(0,-.465,1.03,1.02)
    for w,d,h,z,m in ((1.12,1.05,.56,.28,'shade'),(1.16,1.08,.16,.64,'light'),
                      (.94,.96,2.56,1.99,'stone'),(1,.98,.21,3.34,'light'),
                      (.83,.79,2.4,4.61,'stone'),(.89,.85,.21,5.85,'light'),
                      (.69,.58,3.1,7.47,'stone'),(.745,.67,.26,9,'light')):
        box(0,-d/2+.056,z,w,d,h,m)
    _finial(0,-.259,9.1,1.15)


def _cross(x,y,z,s):
    box(x,y,z+.8*s,.134*s,.135*s,1.6*s,'gold')
    box(x,y,z+1.077*s,.94*s,.154*s,.135*s,'gold')
    for u,t in ((-.467,1.077),(.467,1.077),(0,1.6)):
        ball(x+s*u,y,z+s*t,.105*s,.095*s,.103*s,'gold',6)


def _belfry():
    group('Saint Aurelia / Belfry')
    with frame(0,3.02):
        box(0,0,12.562,6.32,6.41,.416,'stone')
        box(0,0,14.29,5.93,6.16,3.04,'stone')
        for z,w,h,m in ((10.84,6.59,.18,'light'),(11.32,6.65,.14,'shade'),
                        (12.77,6.55,.25,'light'),(15.68,6.24,.28,'shade'),
                        (16,6.5,.41,'light'),(19.85,6.42,.27,'light'),
                        (20.04,6.72,.16,'gold')):
            if z<12:
                box(0,-3.146,z,w,.473,h,m)
            else:
                box(0,0,z,w,w+.125,h,m)
        for u in (-1,1):
            for v in (-1,1):
                box(2.92*u,2.92*v,16.156,.44,.44,7.348,'light')
                _finial(2.925*u,2.925*v,20.11,1.57)
        for j in range(4):
            with frame(0,0,a=j*pi/2):
                for s in (-1,1):
                    box(s*2.09,-2.74,17.985,1.68,.51,3.61,'stone')
                    box(s*1.42,-3.002,17.65,.3,.22,3,'light')
                curve=_point(1.27,16.16,3.27)
                solid([(-1.27,19.77),(1.27,19.77)]+curve[1:-1],-3.006,-2.49,'stone')
                for p,q in zip(curve[1:-2],curve[2:-1]):
                    bar((p[0],-3.079,p[1]),(q[0],-3.079,q[1]),.18,.17,'light')
                for k in range(7):
                    box(.813*(k-3),-3.19,15.53,.32,.29,.41,'light')
                if j%2==1:
                    for k in (-1,0,1):
                        with frame(1.27*k,-2.985):
                            _lancet(.85,2.02,13.165)
                elif j==0:
                    for s in (-1,1):
                        with frame(2.061*s,-3.085):
                            _lancet(.742,1.363,13.879)
        # Bronze bell hung above the open arches.
        cyl(0,0,19.11,.097,1.33,'timber')
        cyl(0,0,17.98,.589,1.144,'#a27236',12,.423)
        cyl(0,0,17.25,.912,.45,'gold',12,.584)
        cyl(0,0,17,.949,.147,'#a27236',12)
        ball(0,0,16.87,.183,.183,.19,'iron')
        for z,r,h,r2,m in ((20.08,3.67,1.49,2.91,'blue'),(21.57,2.91,.135,2.91,'gold'),
                           (21.705,2.91,5.16,1.189,'slate'),(26.865,1.306,.179,1.235,'gold'),
                           (27.044,1.234,2.906,.126,'blue')):
            cyl(0,0,z+h*.5,r,h,m,8,r2)
        for i in range(8):
            a=i*pi*.25
            beam((2.934*cos(a),2.934*sin(a),21.657),(1.19*cos(a),1.19*sin(a),26.932),.035,'copper',4)
        ball(0,0,30,.257,.257,.257,'gold')
        _cross(0,0,30,1.165)


def _shell():
    group('Saint Aurelia / Nave')
    portal(0,0,0,2.6,4.1,.56,'stone',13.56,9.1)
    door('Chapel','Saint Aurelia',0,0,0,2.6,4.1,True)
    trim(0,-.31,0,2.6,4.1,.27,.17,'light')
    trim(0,-.315,0,2.96,4.28,.19,.086,'shade')
    trim(0,-.385,0,3.141,4.37,.225,.17,'light')
    trim(0,.29,0,2.6,4.1,.185,.175,'light')
    box(0,22.38,4.55,13.56,.53,9.1,'stone')
    block(0,22.38,13.56,.53)
    for y in (0,22.38):
        solid([(-6.78,9.1),(6.78,9.1),(0,15.03)],y-.265,y+.26,'stone')
    for s in (-1,1):
        bar((7*s,11.2,8.99),(0,11.2,15.14),.35,23.56,'slate')
        box(s*6.532,11.2,4.545,.532,22.39,9.09,'stone')
        block(s*6.532,11.2,.532,22.39)
        for h,t,w,m in ((.37,.74,.8,'shade'),(.8,.16,.85,'light'),
                        (8.55,.26,.82,'shade'),(8.82,.23,.97,'light')):
            box(s*6.56,11.2,h,w,22.45,t,m)
        with frame(4.855*s,-.28):
            _lancet(1.97,5.88,1.89)
        for x in (3.025,6.26):
            with frame(x*s,-.235):
                _buttress()
        for y in _BAYS:
            with frame(6.733*s,y,0,s*pi/2):
                _buttress()
        for i in range(5):
            y=_BAYS[i]+2.17
            with frame(6.8*s,y,0,s*pi/2):
                _lancet(2.285,6.27,1.556)
        with frame(4.738*s,22.656,0,pi):
            _lancet(1.91,5.88,1.92)
        for y in (-.464,22.827):
            bar((s*6.972,y,9.015),(0,y,15.15),.229,.27,'light')
        for z,r,h,m in ((1.435,.176,2.87,'light'),(2.824,.265,.227,'shade'),
                        (.42,.25,.84,'shade')):
            cyl(1.85*s,-.42,z,r,h,m,8)
        lantern(2.416*s,-.567,2.41)
        box(2.416*s,-.384,2.441,.113,.373,.118,'iron')
    cyl(0,22.45,15.564,.14,.93,'light')
    _cross(0,22.45,15.97,.86)
    box(0,11.2,15.158,.28,23.65,.26,'copper')
    _rose(-.28,7.596,2.285)
    with frame(0,0,a=pi):
        _rose(-22.653,7.31,2.81)
    for h,m in ((4.505,'shade'),(4.664,'light')):
        box(0,-.364,h,4.52,.273,.15,m)
    box(0,-.249,10.281,6.52,.42,.18,'light')
    _belfry()


def _vaults():
    group('Saint Aurelia / Vaults')
    # The longitudinal barrel is crossed by paired ribs at every bay.
    points=[(6.283,7.54),(5.809,8.49),(5.082,9.288),(3.953,10.18),
            (2.571,11.01),(1.34,11.62),(0,12.143)]
    for side in (-1,1):
        samples=[(side*x,z) for x,z in points]
        for (x,z),(xx,zz) in zip(samples,samples[1:]):
            face([(x,.265,z+.19),(x,22.124,z+.19),(xx,22.124,zz+.19),(xx,.265,zz+.19)],
                 '#baa787')
        for j,y in enumerate(_BAYS):
            x=side*6.046
            block(x,y,.696,.744)
            for z,r,h,m in [(.244,.523,.413,'shade'),(.545,.461,.176,'light'),
                            (3.927,.329,6.64,'stone'),(7.297,.41,.227,'gold'),
                            (7.536,.535,.232,'light')]:
                cyl(x,y,z,r,h,m,8)
            for v in (-1,1):
                cyl(x-side*.208,y+v*.19,4.008,.137,6.82,'light',6)
            if j==0:
                continue
            for i,((x,z),(xx,zz)) in enumerate(zip(samples,samples[1:])):
                beam((x,y,z),(xx,y,zz),.211,'light',6)
                for s in (-1,1):
                    y0=y-2.17+s*2.17*abs(x)/6.283
                    y1=y-2.17+s*2.17*abs(xx)/6.283
                    beam((x,y0,z),(xx,y1,zz),.142,'shade',5)
        for y in _BAYS[1:-1]:
            bar((side*5.91,y,3.328),(side*5.645,y,3.328),.083,.132,'iron')
            lantern(side*5.659,y,3.043)
    for y in _BAYS[:-1]:
        cyl(0,y+2.17,12.053,.363,.374,'gold',8,.379)
    box(0,11.185,12.034,.277,21.87,.342,'light')


def _candle(x,y,z,h):
    cyl(x,y,z+.067,.119,.079,'gold',7,.087)
    cyl(x,y,z+h*.5+.071,.055,h,'linen',7)
    ball(x,y,z+h+.145,.042,.042,.108,'glow',6)


def _corona(y):
    with frame(0,y,7.355):
        beam((0,0,1.57),(0,0,4.69),.031,'iron',5)
        ball(0,0,1.57,.211,.211,.298,'gold',7)
        for i in range(12):
            with frame(0,0,0,i*pi/6):
                w=1.25*tan(pi/12)
                box(0,1.25,0,w*2,.086,.142,'gold')
                box(0,1.25,.079,w*2,.11,.043,'iron')
                _candle(0,1.25,.08,.206)
                if i%3==0:
                    beam((0,1.25,0),(0,0,1.69),.046,'iron',5)
                ball(0,1.25,-.141,.074,.074,.149,'gold',6)
    lights.append((*atelier._world(0,y,5.15),1000))


def _pew(x,y):
    with frame(x,y):
        block(0,0,2.315,.644)
        box(0,0,.496,2.326,.525,.109,'oak')
        box(0,-.267,.758,2.322,.102,.771,'oak')
        box(0,-.267,1.101,2.357,.13,.112,'timber')
        box(0,-.337,.922,2.365,.035,.033,'pine')
        box(0,-.151,.291,2.171,.117,.185,'timber')
        for s in (-1,1):
            box(s*1.113,0,.436,.125,.537,.789,'timber')
            box(s*1.113,-.245,.961,.142,.179,.558,'timber')
            ball(s*1.113,-.245,1.217,.117,.117,.116,'pine',6)
            box(s*1.113,.012,.813,.174,.58,.078,'oak')
            box(s*1.113,0,.088,.168,.65,.145,'oak')


def _interior():
    group('Saint Aurelia / Choir')
    box(0,11.13,.007,12.539,22.01,.056,'shade')
    for i in range(12):
        for j in range(21):
            m='light' if (i+j)%2 else '#b29172'
            box((i-5.5)*1.041,.731+j*1.041,.036,1.025,1.025,.012,m)
    box(0,9.19,.056,2.57,17.67,.027,'red')
    for s in (-1,1):
        for x in (1.071,1.203):
            box(s*x,9.19,.071,.048,17.67,.008,'gold')
        for j in range(8):
            box(s*.938,1.014+2.17*j,.073,.127,.127,.012,'gold',pi*.25)
        for i in range(7):
            _pew(2.897*s,4.011+i*1.734)
        # Slender standing candlesticks either side of the choir.
        for j in (-1,1):
            u=3.913*s
            v=19+j*1.414
            block(u,v,.554,.554)
            cyl(u,v,.15,.327,.238,'shade',8,.219)
            cyl(u,v,.821,.079,1.154,'gold',8)
            cyl(u,v,1.38,.117,.327,'gold',8,.071)
            for k in (-1,0,1):
                beam((u,v,1.263),(u+k*.287,v,1.52),.036,'gold')
                _candle(u+k*.287,v,1.448,.468 if k==0 else .317)
    block(0,19.958,6.334,4.136)
    for i in range(3):
        box(0,19.93,.098+i*.15,6.43-i*.367,4.247-i*.365,.151,'light')
        box(0,19.93,.154+i*.15,6.49-i*.367,4.28-i*.365,.031,'shade')
    with frame(0,19.698,.471):
        box(0,0,.531,3.142,1.215,1.052,'stone')
        box(0,0,.184,3.317,1.33,.223,'light')
        box(0,0,.999,3.517,1.534,.173,'light')
        box(0,0,1.104,3.578,1.558,.102,'linen')
        box(0,-.796,.781,.832,.052,.746,'red')
        _cross(0,-.841,.463,.37)
        for s in (-1,1):
            for i in range(3):
                _candle(s*(.789+i*.358),.343,1.148,.39+.155*i)
            for j in range(2):
                u=s*(.694+.55*j)
                arch(u,-.631,.28,.391,.63,.104,'shade',6)
                trim(u,-.689,.28,.391,.63,.059,.044,'gold',6)
        cyl(0,1.394,.637,.438,1.261,'light',8,.338)
        cyl(0,1.394,1.313,.438,.154,'gold',8)
        _cross(0,1.394,1.357,1.471)
    for y in (6.95,15.63):
        _corona(y)
    lights.append((*atelier._world(0,18.92,3.88),515))


def _singers_gallery():
    """A timber choir balcony above the door, under the rose window."""
    group('Saint Aurelia / Singers gallery')
    z = 4.78
    stairs.gallery(0,1.75,z,11.74,2.9)
    stairs.rail((-4.17,3.16,z),(4.17,3.16,z))
    box(0,3.16,z-.245,11.74,.185,.19,'timber')
    box(0,3.265,z-.225,11.74,.04,.057,'gold')
    for side in (-1,1):
        stairs.flight(side*4.81,10.6,.042,pi,1.28,7.4,z-.042)
        stairs.rail((side*5.45,3.16,z),(side*5.82,3.16,z))
        x = side*2.71
        block(x,2.97,.36,.36)
        cyl(x,2.97,2.24,.173,4.48,'timber',8)
        cyl(x,2.97,.22,.24,.398,'oak',8,.196)
        for s in (-1,1):
            bar((x,2.97,3.51),(x+.98*s,2.97,4.56),.152,.157,'oak')
        banner(x,3.32,z-.18,.74,1.36)


def build():
    _shell()
    _vaults()
    _interior()
    _singers_gallery()
