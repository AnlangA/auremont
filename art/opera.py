"""Théâtre de la Lyre. An Italian opera house with a copper cupola and red velvet loges."""
from atelier import *
import atelier
import stairs

WINE = '#570e20'
EBONY = '#19151b'
CLOTH = '#8e1226'
AZURE = '#102338'


def _column(x,y,z,h,r,mat='light'):
    with frame(x,y,z):
        cyl(0,0,h*.48,r,h*.86,mat,10,r*.83)
        for dz,rad,t,m in ((.035,1.45,.07,'shade'),(.09,1.18,.05,'gold'),
                           (.87,1.06,.034,'gold'),(.91,1.3,.05,mat),(.956,1.5,.042,'gold')):
            cyl(0,0,h*dz,r*rad,h*t,m,10)
        box(0,0,h*.983,r*3.4,r*3.4,h*.034,mat)


def _lyre(x,y,z,s):
    with frame(x,y,z):
        box(0,0,-s*.62,s*1.25,.13,s*.16,'gold')
        box(0,0,s*.53,s*1.36,.11,s*.08,'gold')
        for i in range(-3,4):
            box(i*s*.132,0,-.033*s,.024,.036,1.1*s,'light')
        for sign in (-1,1):
            points=[(sign*a*s,0,b*s) for a,b in ((0,-.7),(.56,-.52),(.72,-.23),(.59,.32),(.69,.65),(.92,.74))]
            for p,q in zip(points,points[1:]): beam(p,q,.078*s,'gold',7)
            ball(*points[-1],.115*s,.09,.115*s,'gold',6)


def _facade():
    portal(0,-10.3,0,4.2,5.6,.58,'stone',31.8,13.2)
    door('Opera','The Lyre Opera',0,-10.3,0,4.2,5.6,True)
    for sign in (-1,1):
        trim(0,-10.3+sign*.36,0,4.2,5.6,.26,.32,'light',16)
        trim(0,-10.3+sign*.48,0,4.38,5.69,.11,.065,'gold',16)
        for x in [3.,8.,12.85]:
            _column(x*sign,-11.04,0,6.18,.407)
            block(x*sign,-11.03,1.19,1.5)
        for x in (5.5,10.45):
            window(x*sign,-10.59,.84,2.45,4.16)
            for i in (-1,1):
                box((x+i*1.55)*sign,-10.8,2.4,.119,.31,4.8,'shade')
            box(x*sign,-10.81,.42,3.29,.39,.68,'shade')
            box(x*sign,-10.96,.64,3.54,.52,.16,'light')
            box(x*sign,-10.96,5.16,3.6,.47,.19,'light')
        for x in (2.66,8.33):
            box(sign*x,-11.82,2.22,.096,.56,.107,'gold')
            lantern(sign*x,-12.,2.5)
        for i in range(6):
            a=pi*(i+.5)/12
            beam((sign*2.125*cos(a),-10.866,3.5+2.125*sin(a)),
                 (sign*2.43*cos(a),-10.866,3.5+2.43*sin(a)),.034,'shade')
        banner(10.55*sign,-11.02,12.08,2.66,4.68)
    for z,d,h,m in ((6.08,1.92,.28,'shade'),(6.31,2.2,.2,'light'),(6.56,2.46,.29,'stone'),
                    (6.77,2.6,.125,'gold'),(12.35,1.67,.37,'shade'),(12.68,2.06,.29,'light'),
                    (12.99,2.29,.31,'stone'),(13.25,2.53,.136,'gold')):
        box(0,-10.5,z,31.96,d,h,m)
    for i in range(-2,3):
        x=i*3.16
        trim(x,-10.77,7.04,2.4,4.56,.21,.21,'light')
        with sash(x,-10.65,7.04,2.4,4.56,arched=True):
            arch(x,-10.65,7.04,2.4,4.56,.12,'glass')
            for j in (-1,0,1):
                arch(x+j*.69,-10.741,7.26,.584,3.75 if j==0 else 3.45,.051,'glow',7)
            for k in (8.21,9.32,10.24):
                box(x,-10.83,k,2.36,.092,.073,'iron')
    for i in range(-3,3):
        _column((i+.5)*3.16,-11.13,6.768,5.68,.269)
    for x in range(-8,9):
        cyl(x,-11.62,7.26,.095,.97,'light',7,.14)
    box(0,-11.62,7.81,17.88,.37,.19,'light')
    box(0,-11.62,7.689,17.88,.24,.085,'gold')
    for i in range(-19,20):
        box(i*.66,-11.42,12.33,.31,.47,.37,'light')
    for y,z,w,h,m in [(-11.73,13.3,9.72,4.36,'stone'),(-11.96,13.56,8.24,3.61,'navy')]:
        solid([(-w,z),(w,z),(0,z+h)],y,y+.27,m)
    for s in (-1,1):
        bar((s*9.91,-11.98,13.19),(0,-11.98,17.74),.31,.48,'light')
        bar((s*8.65,-12.12,13.43),(0,-12.12,17.34),.083,.09,'gold')
        box(s*10.69,-10.34,13.58,1.55,1.52,.66,'light')
        cyl(s*10.69,-10.34,14.16,.28,.69,'gold',10,.57)
        ball(s*10.69,-10.34,14.63,.36,.36,.47,'light',8)
        for j in range(2,6): box(s*j,-12.06,14.4,.061,.096,2.11-.295*j,'gold')
    _lyre(0,-12.16,15.027,1.51)
    # Small projecting carriage canopy above the entrance.
    box(0,-12.65,5.96,5.17,3.48,.141,'copper')
    box(0,-14.36,5.86,5.27,.2,.18,'gold')
    for s in (-1,1):
        _column(2.365*s,-14.08,0,5.91,.216,'iron')
        block(2.365*s,-14.08,.63,.63)
    atelier.roof(0,-12.65,5.21,3.49)


def _shell():
    box(0,1.06,.015,31.6,22.9,.05,'floor')
    box(0,12.46,6.55,31.8,.62,13.1,'stone')
    block(0,12.46,31.8,.62)
    for s in (-1,1):
        box(s*15.6,1.06,6.55,.59,22.2,13.1,'stone')
        block(s*15.6,1.06,.59,22.2)
        with frame(s*15.91,1.06,0,s*pi/2):
            for z,w,h,m in ((.45,.48,.82,'rock'),(5.76,.39,.51,'light'),(6.2,.5,.19,'shade'),
                            (11.9,.54,.22,'shade'),(12.42,.65,.55,'stone')):
                box(0,-.09,z,23.44,w,h,m)
            for j in range(-2,3):
                for z in (1.32,6.98): window(j*4.09,-.03,z,1.71,3.53)
            for j in range(-3,3): box((j+.5)*4.09,-.151,6.56,.64,.35,12.87,'light')
        for y in (-8.96,10.61):
            x=15.02*s
            box(x,y,7.24,4.86,4.86,14.48,'stone')
            block(x,y,4.87,4.87)
            for z,r,h,m in ((.46,5.02,.77,'rock'),(6.19,5.24,.43,'light'),
                            (12.5,5.36,.41,'light'),(14.42,5.42,.47,'shade')):
                box(x,y,z,r,r,h,m)
            for rot in (0 if y<0 else pi,s*pi/2):
                with frame(x,y,0,rot):
                    for z in (1.26,7.19): window(0,-2.45,z,1.65,3.9)
                    for k in (-1,1):
                        box(1.99*k,-2.49,7,.36,.29,13.9,'light')
            cyl(x,y,14.83,3.36,.38,'gold',8,2.89)
            cyl(x,y,15.81,2.91,1.62,'slate',8,2.04)
            cyl(x,y,16.73,2.14,.21,'copper',8,2.06)
            cyl(x,y,18.04,2.05,2.44,'slate',8,.51)
            ball(x,y,19.54,.37,.37,.57,'gold',8)
            flag(x,y,19.84,.94)
    with frame(0,12.79,0,pi):
        for i in range(-3,4):
            window(i*3.19,-.028,6.5,1.81,4.86)
            box(i*3.19,-.13,2.54,.29,.42,5.14,'shade')
        box(0,-.14,5.41,25.28,.52,.62,'light')
    box(0,1.07,12.99,32.6,24.1,.49,'shade')
    box(0,1.07,13.26,32.8,23.99,.17,'slate')
    atelier.roof(0,1.06,32.3,23.99)


def _dome():
    with frame(0,1.18,13.35):
        cyl(0,0,.94,9.46,1.99,'stone',32)
        cyl(0,0,2.04,9.84,.3,'light',32)
        cyl(0,0,2.25,9.68,.11,'gold',32)
        profile=[(9.71,2.27),(9.2,2.81),(8.76,4.58),(7.61,6.49),
                 (6.08,8.15),(4.06,9.36),(2.03,9.92)]
        for (r,z),(t,h) in zip(profile,profile[1:]):
            cyl(0,0,(z+h)/2,r,h-z,'copper',32,t)
        for i in range(16):
            with frame(0,0,0,i*tau/16):
                arch(0,-9.44,.42,1.55,1.33,.11,'glass',7)
                trim(0,-9.54,.42,1.55,1.33,.14,.11,'gold',7)
                for (r,z),(t,h) in zip(profile,profile[1:]):
                    beam((0,-r,z),(0,-t,h),.109,'gold',5)
                if i%2==0:
                    cyl(0,-1.46,11.02,.153,2.02,'light',7)
        cyl(0,0,10.09,2.28,.39,'gold',16)
        lantern_glazing(11.,1.32,1.83)
        cyl(0,0,12.21,2.03,.65,'copper',16,1.35)
        cyl(0,0,12.91,1.36,.8,'copper',16,.19)
        cyl(0,0,13.94,.133,1.92,'gold',8,.049)
        ball(0,0,13.52,.42,.42,.42,'gold',8)


def _loges():
    for s in (-1,1):
        x=s*11.36
        # Stacked flights leave a front passage behind the velvet balustrades.
        for bottom, top in ((0, 4.45), (4.45, 8.4)):
            stairs.slab(13.32*s, -.88, top, 3.92, 16.79, 14*s, -1.65, 1.68, 7)
            stairs.flight(14*s, -5.15, bottom, 0, 1.68, 7, top-bottom)
            for edge in (13.16, 14.84):
                stairs.rail((edge*s, -5.15, top), (edge*s, 1.85, top))
            if top == 8.4:
                stairs.rail((13.16*s, -5.15, top), (14.84*s, -5.15, top))
        for y in (-9.27, 7.51):
            box(13.32*s, y, 6.22, 3.92, .14, 12.41, 'timber')
        with frame(x,-.88,0,-s*pi/2):
            # First bay beside the foyer is a walk-through arch on both sides.
            box(-1.76*s, .08, 2.19, 13.27, .16, 4.38, 'timber')
            block(-1.76*s, .08, 13.27, .16)
            for z in (.48,4.45,8.4):
                for h,m,w in ((z-.23,'gold',.135),(z+3.37,'gold',.17),
                              (z+3.6,'oak',.267),(z+3.78,'gold',.07)):
                    if h < .4:
                        box(-1.76*s, -.154, h, 13.27, .56, w, m)
                    else:
                        box(0,-.154,h,16.81,.56,w,m)
                for i in range(-2,3):
                    xx=i*3.29
                    if z == .48 and i == 2*s:
                        trim(xx, -.172, 0, 2.74, 3.69, .21, .149, 'gold', 8)
                        box(xx, -1.43, .051, 1.86, 4.22, .02, CLOTH)
                        for edge in (-.84, .84):
                            box(xx+edge, -1.43, .063, .036, 4.22, .01, 'gold')
                        continue
                    with frame(xx,0,z):
                        if z == .48:
                            arch(0,-.054,0,2.74,3.21,.17,AZURE,8)
                        trim(0,-.172,0,2.74,3.21,.21,.149,'gold',8)
                        for k in (-1,1):
                            solid([(k*1.31,.18),(k*.75,.18),(k*1.03,1.48),
                                   (k*.46,2.83),(k*1.31,2.13)],-.29,-.183,'red')
                            box(1.2*k,-.282,1.48,.417,.1,.087,'gold')
                        cyl(0,-.223,.64,.092,.74,'gold',7)
                        ball(0,-.223,1.109,.118,.118,.23,'glow',7)
                        for h,mat,t in ((.39,'red',.79),(.79,'gold',.086),(.02,'gold',.094)):
                            box(0,-.29,h,1.92,.386,t,mat)
                            for k in (-1,1):
                                box(k*1.203,-.125,h,.745,.31,t,mat,k*.506)
                        solid([(-.18,.364),(0,.65),(.18,.364),(0,.12)],-.535,-.479,'gold')
                for k in range(-3,3):
                    x0=(k+.5)*3.29
                    cyl(x0,-.242,z+1.68,.177,3.32,'light',7,.113)
                    for h in (.31,3.084): cyl(x0,-.242,z+h,.204,.192,'gold',7)


def _seats():
    for s in (-1,1):
        box(s*1.66,-2.21,.067,.094,14.47,.017,'gold')
        for j in range(7):
            y=j*1.221-5.01
            block(s*5.42,y,6.868,.72)
            for i in range(7):
                x=(2.49+i*.976)*s
                with frame(x,y,0,.048*x):
                    box(0,0,.469,.845,.57,.161,'red')
                    box(0,0,.226,.18,.39,.39,'timber')
                    box(0,-.293,.739,.89,.15,.824,'timber')
                    box(0,-.345,.765,.726,.114,.634,CLOTH)
                    box(0,-.317,1.163,.862,.16,.044,'gold')
                    for k in (-1,1):
                        box(k*.422,.011,.642,.091,.562,.079,'oak')
    box(0,-2.21,.052,3.57,14.47,.024,'red')


def _stage():
    box(0,8.78,.591,26.21,7.18,1.162,'timber')
    box(0,8.75,1.21,26.31,7.31,.102,'floor')
    block(0,8.75,26.32,7.34)
    box(0,5.05,1.071,26.41,.19,.141,'gold')
    for j in range(-8,9):
        x=j*1.32
        box(x,5.144,.577,1.198,.15,.652,'oak')
        box(x,5.069,.577,.984,.083,.479,'timber')
        cyl(x,5.31,1.352,.159,.224,'gold',7,.273)
        ball(x,5.31,1.487,.129,.129,.152,'glow',7)
    # Draped velvet wings with gold tiebacks.
    for s in (-1,1):
        for i in range(13):
            a=6.45+i*.327
            x=s*a
            y=6.12+.167*sin(i*2.)
            middle=s*(8.1+i*.179)
            beam((x,y,1.19),(middle,y,5.1),.313,'red',8,.217)
            beam((middle,y,5.1),(s*(4.11+i*.488),y,10.62),.217,'red',8,.407)
        box(s*9.12,5.75,5.13,2.581,.213,.256,'gold')
        for j in range(2): _column(s*(10.17+j*.925),5.62,1.26,9.71,.34,'light')
    box(0,5.91,11.6,24.18,1.21,2.14,'timber')
    box(0,5.187,10.58,24.35,.415,.279,'gold')
    box(0,5.11,12.49,24.21,.46,.165,'gold')
    for i in range(-2,3):
        center=i*3.85
        for k in range(8):
            def edge(n):
                return (center-1.925+.48125*n,5.66,10.45-1.188*sin(pi*n/8))
            a,b=edge(k),edge(k+1)
            face([a,b,(b[0],5.66,10.62),(a[0],5.66,10.62)],'red')
            beam(a,b,.067,'gold',6)
            if k%2==1: cyl(a[0],5.65,a[2]-.077,.061,.19,'gold',6,.031)
    _lyre(0,5.01,11.58,1.07)
    # Painted scenery behind the piano.
    box(0,11.72,6.63,25,.185,11.03,AZURE)
    beam((-.22,11.43,6.35),(-.22,11.64,6.35),2.13,'gold',48)
    for j in range(15):
        x=(j-7)*1.52
        h=1.5+abs(j-7)*.414+.32*cos(j*13)
        solid([(x-1.87,1.21),(x+1.87,1.21),(x,h+1.62)],11.017+j*.024,11.033+j*.024,'#386178')
    rng=random.Random(421)
    for i in range(53):
        x=rng.uniform(-7.66,7.66)
        z=rng.uniform(4.2,9.84)
        if hypot(x+.22,z-6.35)>2.4:
            solid([(x-.053,z),(x,z+.179),(x+.053,z),(x,z-.179)],11.17,11.26,'glow')
    # Concert grand with tilted lid, brass sustain pedals and a full key bed.
    with frame(-.3,8.18,1.265,-.41):
        for x,y in [(-1.27,-.61),(-1.27,.61),(1.17,.15)]:
            cyl(x,y,.431,.072,.79,EBONY,10,.119)
            cyl(x,y,.057,.074,.101,'gold',10)
        box(-.19,.0,1.007,2.44,1.52,.408,EBONY)
        box(-1.36,0,.82,.65,1.53,.136,EBONY)
        cyl(.96,0,1.007,.744,.394,EBONY,20)
        box(-.22,0,1.22,2.15,1.268,.045,'gold')
        for i in range(52):
            y=(i-25.5)*.0265
            box(-1.568,y,.918,.239,.025,.05,'linen')
            if i%7 not in (1,4): box(-1.525,y+.013,.962,.135,.013,.045,EBONY)
        with frame(0,.718,1.235,pi/2):
            solid([(-1.26,1.17),(.0,.0),(.0,.081),(-1.26,1.26)],-1.55,1.409,EBONY)
        beam((.579,-.461,1.202),(.579,-.461,2.34),.023,'gold')
        box(-2.07,.08,.528,.55,.887,.112,'red')
        for i in (-1,1): box(-2.07,.35*i,.24,.41,.085,.479,EBONY)


def _ceiling():
    box(0,0,12.488,23.24,20.9,.317,'timber')
    for r,z,m in [(9.,12.31,'gold'),(8.76,12.27,'light'),(8.24,12.21,'gold'),
                  (8.12,12.15,AZURE),(4.34,12.06,'gold'),(4.11,12.01,'red')]:
        cyl(0,0,z,r,.104,m,48)
    for i in range(24):
        with frame(0,0,0,i*tau/24):
            face([(0,1.,11.948),(-.33,4.33,11.948),(0,7.89,11.948),(.33,4.33,11.948)],'gold')
            cyl(0,6.11,11.93,.108,.094,'glow',6)
    cyl(0,0,9.419,.122,5.318,'gold',10)
    for r,h,n in ((2.27,8.38,16),(1.41,7.553,12),(.672,6.819,8)):
        cyl(0,0,h-.23,r,.141,'gold',n,r*.893)
        for i in range(n):
            with frame(0,0,0,i*tau/n):
                cyl(0,-r,h+.034,.067,.435,'gold',6)
                ball(0,-r,h+.439,.089,.089,.183,'glow',6)
                cyl(0,-r,h-.561,.119,.468,'glow',6,.028)
                if i%2==0: beam((0,0,h+1.508),(0,-r,h-.233),.041,'gold',5)
    ball(0,0,6.23,.285,.285,.488,'gold',12)
    for x,y,z,p in [(0,0,5.71,1840),(-7,-2,5.1,890),(7,-2,5.1,890),(0,-8.1,4.03,810),
                    (-4.71,7.37,5.41,1090),(3.45,7.69,5.47,1320)]:
        lights.append((*atelier._world(x,y,z),p))


def build():
    group('District • The Lyre')
    _facade()
    _shell()
    _dome()
    group('District • Opéra royal')
    _loges()
    _seats()
    _stage()
    _ceiling()
