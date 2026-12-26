"""Thermae of the Seven Springs. The drum is open to the central octagonal hall."""
from atelier import *
import atelier
import stairs

JADE = '#29605c'
BLUE = '#194761'
SKY = '#72c8c3'
CLAY = '#a34932'
MILK = '#ece0c5'
JET = '#283737'
AQUA = '#4caaaf'


def _lathe(profile, sides=24):
    # Skin a succession of radii. The bottom is deliberately left open.
    last = []
    for radius, z, finish in profile:
        ring = [(radius*cos(i*tau/sides),radius*sin(i*tau/sides),z) for i in range(sides)]
        if last:
            for i,p in enumerate(ring):
                face([last[i-1],last[i],p,ring[i-1]],finish)
        last = ring


def _compass(x,y,z,r,n):
    with frame(x,y,z):
        for radius,depth,m in [(1,.002,JET),(.97,.004,'gold'),(.91,.006,JADE),(.84,.008,MILK),(.72,.01,BLUE)]:
            cyl(0,0,depth,r*radius,.004,m,36)
        for i in range(n):
            with frame(0,0,0,i*tau/n):
                a=pi/n
                t=r*(.83 if i%2==0 else .68)
                for s,finish in ((1,'gold'),(-1,CLAY)):
                    face([(0,0,.015),(.38*r*s*sin(a),.38*r*cos(a),.015),(0,t,.015)],finish)
                face([(0,.92*r,.015),(.042*r,.876*r,.015),(0,.84*r,.015),(-.042*r,.876*r,.015)],MILK)
        cyl(0,0,.018,r*.158,.01,'gold',n)
        cyl(0,0,.025,r*.116,.01,JADE,n)


def _pillar(x,y,h,rad,free=True):
    with frame(x,y):
        box(0,0,.24,rad*2.8,rad*2.8,.48,'shade')
        box(0,0,h-.12,rad*3,rad*3,.24,'light')
        _lathe([(rad*1.46,.44,None),(rad*1.46,.56,'light'),(rad*1.15,.72,'light'),
                (rad*1.15,.8,'gold'),(rad,.83,'shade'),(rad*.86,h-1,'light'),
                (rad*1.01,h-.95,'gold'),(rad*1.01,h-.8,'gold'),(rad*1.54,h-.41,'copper'),
                (rad*1.54,h-.27,'light'),(rad*1.16,h-.23,'light')],12)
        if free:
            block(0,0,rad*2.7,rad*2.7)


def _vault(r,cy,length):
    for i in range(14):
        a,b=pi*i/14,pi*(i+1)/14
        def point(u,v):
            return (r*cos(u),cy+v*length,5.12+3.49*sin(u))
        face([point(a,0),point(a,1),point(b,1),point(b,0)],'#efe1c4')
    for j in range(5):
        # Elliptical ribs sit below the pitched eaves at every point.
        y=cy+j*(length/4)
        for s in (-1,1):
            box(s*(r-.085),y,2.56,.19,.29,5.13,'shade')
        for i in range(14):
            def p(t):
                a=t*pi/14
                return ((r-.07)*cos(a),y,5.12+3.42*sin(a))
            bar(p(i),p(i+1),.184,.289,'gold' if i in (6,7) else 'shade')


def _cupola(r,z,h,main):
    n=32 if main else 24
    # Short stepped eave and raised ribs over alternating copper panels.
    _lathe([(r*.956,z-.44,None),(r*1.04,z-.26,'shade'),(r*1.075,z-.24,'gold'),
            (r*1.075,z-.15,'gold'),(r,z,'light')],n)
    for i in range(n):
        def p(i,j,offset=0):
            a,b=tau*i/n,1.394*j/9
            return ((r+offset)*cos(b)*cos(a),(r+offset)*cos(b)*sin(a),z+h*sin(b))
        for j in range(9):
            face([p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],'copper' if i%4 in (0,3) else '#50827c')
            if i%2==0:
                beam(p(i,j,.02),p(i,j+1,.02),r*.010,'gold',5)
    top=z+h*.984
    cyl(0,0,top,r*.214,.21,'gold',n)
    if main:
        for i in range(8):
            a=tau*i/8
            cyl(cos(a),sin(a),top+1.18,.107,2.31,'light',8)
        cyl(0,0,top+1.16,.87,2.21,'glow',8)
        cyl(0,0,top+2.3,1.34,.29,'light',16)
        cyl(0,0,top+3.18,1.5,1.61,'copper',16,.22)
        top+=3.93
    cyl(0,0,top+.29,.177,.69,'gold',8,.076)
    ball(0,0,top+.66,.203,.203,.21,'gold',8)
    cyl(0,0,top+1.09,.098,.61,'gold',8,.013)


def _rotunda():
    # Square roof to a circular opening. Matching perimeters avoid solid caps over the nave.
    with frame(0,1.2):
        for i in range(32):
            def edge(j,a,rect=False):
                u,v=cos(j*tau/32),sin(j*tau/32)
                if rect:
                    a=min(7.14/max(.001,abs(u)),9.9/max(.001,abs(v)))
                return u*a,v*a
            for z,finish in ((9.18,'light'),(9.39,'slate')):
                face([(*edge(i,6.03),z),(*edge(i,0,True),z),(*edge(i+1,0,True),z),(*edge(i+1,6.03),z)],finish)
        _lathe([(6.05,9.16,None),(6.05,12.84,'stone'),(6.34,12.86,'light'),(6.34,9.25,'stone')],32)
        for z,r,h,m in ((9.16,6.17,.24,'gold'),(9.56,6.5,.23,'light'),(12.62,6.48,.19,'light')):
            _lathe([(r-.48,z,None),(r,z,m),(r,z+h,m),(r-.48,z+h,m)],32)
        for i in range(16):
            with frame(0,0,0,(i+.5)*tau/16):
                window(0,-6.334,10.03,1.05,2.12)
                with frame(0,-6.04,0,pi):
                    trim(0,-.032,10.1,1.08,2.13,.15,.11,'gold',8)
        _cupola(6.44,13.13,6.18,True)


def _glass(x):
    with frame(x,0):
        trim(0,-.107,2.28,2.78,4.09,.28,.167,'light',10)
        box(0,-.154,2.18,3.4,.336,.2,'shade')
        with sash(0,-.014,2.28,2.77,4.09,arched=True):
            arch(0,-.014,2.28,2.77,4.09,.096,'glass',10)
            for j in (-1,0,1):
                arch(j*.856,-.081,2.42,.74,3.48 if not j else 3.11,.06,SKY,6)
            for h in (3.18,4.08,4.95):
                box(0,-.134,h,2.53,.06,.051,'gold')


def _frieze(width,opening=0):
    for h,d,t,m in ((.38,.24,.76,'shade'),(.85,.37,.19,'light'),(1.12,.19,.3,JADE),
                    (1.31,.26,.074,'gold'),(6.93,.22,.35,'light'),(7.38,.26,.524,JADE),
                    (7.68,.39,.125,'gold'),(7.91,.77,.3,'light')):
        if opening and h<5.2:
            for s in (-1,1):
                box(s*(width+opening)/4,-d*.5,h,(width-opening)/2,d,t,m)
        else:
            box(0,-d*.5,h,width,d,t,m)
    count=int(width/.72)
    for i in range(count):
        x=((i+.5)/count-.5)*width
        solid([(x-.24,7.37),(x,7.157),(x+.24,7.37),(x,7.58)],-.303,-.24,'gold' if i%3==0 else MILK)


def _shell():
    # Main exterior 32.2 x 20.4 m. Central entrance faces south.
    portal(0,-8.7,0,3.52,5.18,.6,'stone',32.2,8.1)
    door('Baths','Seven Springs',0,-8.7,0,3.52,5.18,True)
    box(0,11.1,4.05,32.2,.6,8.1,'stone')
    block(0,11.1,32.2,.6)
    for s in (-1,1):
        box(s*15.8,1.2,4.05,.6,19.24,8.1,'stone')
        block(s*15.8,1.2,.6,19.24)
        # Lateral pitched roofs, subsidiary domes.
        with frame(s*11.57,1.2):
            for k in (-1,1):
                face([(k*4.81,-10.43,8.09),(0,-10.43,9.36),(0,10.43,9.36),(k*4.81,10.43,8.09)],'slate')
            for y in (-10.24,10.24):
                solid([(-4.62,8.03),(4.62,8.03),(0,9.31)],y-.11,y+.11,'stone')
            with frame(0,2.7):
                cyl(0,0,9.26,3.54,1.94,'light',24)
                cyl(0,0,9.61,3.58,.35,JADE,24)
                _cupola(3.64,10.38,3.93,False)
        with frame(s*11.28,0):
            _vault(4.22,-8.44,19.27)
    for y,a in ((-9,0),(11.4,pi)):
        with frame(0,y,0,a):
            _frieze(32.2,4.32 if a==0 else 0)
            for s in (-1,1):
                for j in (5.35,9.52,13.64):
                    _glass(j*s)
                for j in (3.24,7.39,11.57,15.76):
                    _pillar(s*j,-.23,6.87,.316,False)
                block(s*9.43,-.22,13.53,1.05)
            if a: _glass(0)
    for s in (-1,1):
        with frame(s*16.1,1.2,0,s*pi/2):
            _frieze(20.4)
            for j in range(-2,3):
                _glass(j*3.97)
            for j in range(6):
                _pillar((j-2.5)*3.94,-.22,6.87,.31,False)
            block(0,-.178,20.34,1.09)
    for s in (-1,1):
        box(s*7.05,1.2,8.1,.43,19.79,2.52,'stone')
        box(0,1.2+s*9.9,8.74,14.55,.47,1.23,'stone')
    _rotunda()


def _portico():
    trim(0,-9.16,0,3.54,5.18,.37,.31,'light',16)
    trim(0,-9.28,0,4.16,5.49,.28,.116,'gold',16)
    trim(0,-8.36,0,3.55,5.18,.35,.24,'light')
    for s in (-1,1):
        _pillar(s*3.89,-11.57,6.89,.429)
        _pillar(s*2.73,-11.57,6.89,.366)
        lantern(s*2.61,-9.57,3.22)
    box(0,-10.44,7.06,9.46,3.57,.43,'light')
    box(0,-10.44,7.48,9.62,3.63,.44,JADE)
    box(0,-10.44,7.8,9.93,3.85,.27,'gold')
    solid([(-5.42,7.93),(5.42,7.93),(0,10.83)],-12.57,-8.27,'stone')
    solid([(-4.43,8.18),(4.43,8.18),(0,10.46)],-12.63,-12.55,BLUE)
    for s in (-1,1):
        bar((s*5.53,-12.63,7.91),(0,-12.63,10.9),.32,.54,'light')
        bar((s*5.51,-10.4,8.11),(0,-10.4,11.13),.08,4.79,'copper')
        for j in (1,2,3):
            box(s*j*1.12,-12.72,8.47,.416,.15,.415,'light',pi/4)
    for i in range(13):
        a=(i+1)*pi/14
        beam((0,-12.74,8.36),(1.79*cos(a),-12.74,8.36+1.51*sin(a)),.051,'gold',6,.158)
    ball(0,-12.87,8.48,.32,.19,.33,'linen',10)
    atelier.roof(0,-10.61,9.95,3.62)
    atelier.roof(0,1.2,32.25,20.4)


def _pool(x):
    with frame(x,1.2):
        block(0,0,5.62,11.48)
        for w,d,z,h,m in [(5.66,11.48,.17,.31,JET),(5.53,11.32,.39,.16,JADE),
                          (5.73,11.54,.54,.16,'light'),(5.26,11.12,.627,.08,'gold'),
                          (5.17,11.02,.665,.036,'water')]:
            box(0,0,z,w,d,h,m)
        for s in (-1,1):
            for j in range(20):
                y=(j-9.5)*.548
                box(s*2.701,y,.66,.204,.518,.085,BLUE if j%2==0 else SKY)
            for j in range(10):
                x=(j-4.5)*.544
                box(x,s*5.633,.66,.529,.198,.085,SKY if j%2 else BLUE)
        for s in (-1,1):
            for t in (-1,1):
                cyl(s*2.55,t*5.32,.85,.27,.39,'light',8,.169)
                ball(s*2.55,t*5.32,1.08,.17,.17,.19,'gold')
        # A pair of shell spouts and silvered arcs of water.
        for s in (-1,1):
            with frame(0,s*5.37,0,pi if s==-1 else 0):
                _jet(.672,1.22,1.08,.56)
                cyl(0,0,.971,.295,.62,'copper',10,.165)
                for j in range(7):
                    a=pi*(j+1)/8
                    beam((0,0,1.23),(.78*cos(a),0,1.23+.72*sin(a)),.044,'gold',6,.147)
                ball(0,-.064,1.23,.162,.19,.16,'copper')


def _jet(end,start,reach,raise_by):
    last=(0,-.19,start)
    for i in range(1,10):
        t=i/9
        p=(0,-.19-t*reach,start+t*(end-start)+4*t*(1-t)*raise_by)
        beam(last,p,.03,AQUA,5)
        last=p


def _fountain():
    with frame(0,5.74):
        for i in range(4):
            block(0,0,5.03,2.05,i*pi/4)
        cyl(0,0,.228,2.59,.423,'shade',24)
        cyl(0,0,.484,2.67,.21,'light',24)
        cyl(0,0,.583,2.48,.123,JADE,24)
        cyl(0,0,.62,2.36,.126,'water',24)
        _lathe([(.75,.67,None),(.43,.93,'light'),(.43,1.05,'gold'),(.216,1.28,'copper'),
                (.26,1.53,'copper'),(1.33,1.97,'light'),(1.37,2.13,'gold'),
                (1.22,2.156,JADE),(.2,2.17,'water'),(.186,2.78,'copper'),(.767,3.174,'gold'),
                (.79,3.31,'copper'),(.16,3.34,'water')],20)
        ball(0,0,3.47,.202,.202,.239,'gold',10)
        for i in range(8):
            with frame(0,0,0,tau*i/8):
                with frame(0,-1.31): _jet(.662,2.119,.726,.18)
                with frame(0,-.59): _jet(2.17,3.35,.42,.09)


def _interior():
    box(0,1.2,.01,31.33,19.51,.033,'light')
    for s in (-1,1):
        box(s*5.83,1.2,.032,.41,19.3,.012,JADE)
        box(s*6.18,1.2,.033,.066,19.3,.012,'gold')
        for j in range(24):
            y=1.2+(j-11.5)*.78
            box(s*5.83,y,.044,.24,.24,.014,'gold' if j%2 else MILK,pi/4)
        for y in (-8.29,-3.59,1.2,5.99,10.69):
            _pillar(s*7.05,y,5.04,.44)
            lantern(s*6.48,y,3.08)
        with frame(s*7.05,1.2,0,pi/2):
            for j in range(4):
                x=(j-1.5)*4.77
                solid([(x-2.382,7.81),(x+2.382,7.81),(x+2.382,4.97)]+
                      [(x+2.073*cos(pi*i/12),4.97+2.073*sin(pi*i/12)) for i in range(13)]+
                      [(x-2.382,4.97)],-.29,.29,'stone')
                for t in (-1,1):
                    trim(x,.3*t,4.99,4.08,2.05,.19,.21,'light',12)
                box(x,0,8.02,4.76,.63,.5,JADE)
        _pool(s*11.32)
        with frame(s*15.5,1.2,0,-s*pi/2):
            for j in range(-2,3):
                trim(j*3.97,-.107,2.28,2.78,4.09,.28,.167,'light',10)
                box(j*3.97,-.154,2.18,3.4,.336,.2,'shade')
        for y in (-6.83,9.31):
            box(s*11.26,y,.51,4.74,.863,.187,'light')
            for dx in (-1.81,1.81): box(s*11.26+dx,y,.26,.35,.56,.431,JADE)
            block(s*11.26,y,4.76,.873)
        with frame(0,10.79,0,pi):
            banner(s*4.39,-.17,7.53,1.76,4.16)
    _compass(0,-1.89,.031,4.36,24)
    _fountain()
    for x,y,z,p in [(0,1,9.1,1700),(0,-5.5,4.8,760),(0,5.6,5.89,1200),(-11,1,5.8,970),(11,1,5.8,970)]:
        lights.append((*atelier._world(x,y,z),p))


def _courtyard():
    # Freestanding terracotta vessels holding ornamental agaves, at each end of the loggia.
    for s in (-1,1):
        for x in (7.57,15.24):
            with frame(s*x,-11.81):
                block(0,0,1.48,1.48)
                box(0,0,.203,1.49,1.49,.41,'shade')
                box(0,0,.416,1.63,1.63,.119,'light')
                _lathe([(.51,.472,None),(.54,.56,'gold'),(.342,.689,'tile'),
                        (.538,.813,CLAY),(.721,1.16,'tile'),(.65,1.37,CLAY),
                        (.656,1.41,'gold'),(.513,1.59,'tile'),(.674,1.63,CLAY),
                        (.673,1.72,'gold'),(.59,1.73,'tile')],16)
                cyl(0,0,1.678,.583,.069,'timber',16)
                for i in range(34):
                    with frame(0,0,1.716,i*2.4):
                        w=.089+.047*sin(2*i)
                        t=i/34
                        x0=.31*t
                        tip=(0,.32+.628*t,1.05-.902*t*t)
                        ridge=(0,.26+.485*t,.622-.176*t)
                        for side in (-1,1):
                            edge=(side*w,ridge[1],ridge[2]-.062)
                            finish=('#3b7261' if side==1 else '#678769') if i%3 else 'hedge'
                            face([(0,x0,0),edge,ridge],finish)
                            face([ridge,edge,tip],finish)
    for s in (-1,1):
        with frame(s*11.51,-11.66):
            box(0,0,.21,4.76,1.63,.42,'stone')
            box(0,0,.474,4.94,1.82,.114,'light')
            box(0,0,.554,4.65,1.52,.078,JADE)
            box(0,0,.592,4.46,1.41,.056,'water')
            block(0,0,4.94,1.82)
            for i in (-1,0,1):
                with frame(i*1.28,.64):
                    cyl(0,0,.829,.182,.463,'copper',10,.159)
                    ball(0,0,1.073,.212,.208,.207,'gold',10)
                    _jet(.616,1.084,.812,.217)


def _spring_gallery():
    # Keep the fountain and the south approach to the pools unobstructed.
    z = 4.85
    stairs.gallery(0, 9.43, z, 13.35, 2.14, 'marble')
    stairs.rail((-3.71, 8.36, z), (3.71, 8.36, z))
    box(0, 8.36, z-.16, 13.35, .23, .18, JADE)
    box(0, 8.23, z-.11, 13.35, .042, .043, 'gold')
    for side in (-1, 1):
        stairs.flight(side*4.56, .96, 0, 0, 1.7, 7.4, z, 'marble')
        stairs.rail((5.41*side, 8.36, z), (6.62*side, 8.36, z))
        stairs.rail((6.62*side, 8.36, z), (6.62*side, 10.5, z))
        _pillar(side*6.16, 8.72, z-.15, .21)

def build():
    group('District • Seven Springs')
    _shell()
    _portico()
    _courtyard()
    group('District • Seven Springs interior')
    _interior()
    _spring_gallery()
