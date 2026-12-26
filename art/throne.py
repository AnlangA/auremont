"""The star vault, great banquet table and royal library of Auremont."""
from atelier import *
import stairs

AZURE = '#3675ac'
AQUA = '#58b4c5'
WINE = '#802236'
GILT = '#bd8741'
INK = '#202437'


def rosette(z, r, y):
    """A leaded glass rose set in a carved wheel."""
    def point(a, width, offset):
        return (r * width * cos(a), y - offset, z + r * width * sin(a))

    for t, d, m in ((1.12, 0, 'light'), (1.05, .04, 'shade'), (.99, .07, 'gold')):
        face([point(i*pi/12,t,d) for i in range(24)],m)
    with sash(0,y-.09,z-r*.94,1.88*r,1.88*r,round_pane=True):
        for i in range(12):
            a, b = i * pi / 6, (i + 1) * pi / 6
            c = (a + b) / 2
            for t, d, m in ((.94, .09, INK), (.34, .15, 'gold'),
                            (.29, .17, WINE)):
                face([point(a, t, d), point(c, t, d), point(b, t, d), point(0, 0, d)], m)
            face([point(c, .32, .11), point(a+.027, .67, .11), point(c, .91, .11),
                  point(b-.027, .67, .11)], AZURE if i % 2 else AQUA)
            face([point(c, .45, .12), point(a+.15, .66, .12), point(c, .82, .12),
                  point(b-.15, .66, .12)], 'glow' if i % 2 else 'navy')
            face([point(a, .68, .115), point(a-.16, .89, .115),
                  point(a+.16, .89, .115)], 'red')
            face([point(a, .27, .18), point(c, .125, .18), point(0, 0, .18),
                  point(a-pi/12, .125, .18)], 'glow')


def lancet(x, z, w, h):
    """Stained lancet facing into the room. The crown is narrower than an arch."""
    def layer(inset, y, m):
        a = (.5 - inset) * w
        b, t = z + inset*w, z + h - inset*w
        face([(x+u*a, y, v) for u,v in
              [(-1,b), (1,b), (1,t-1.56*a), (.87,t-.95*a),
               (.51,t-.41*a), (0,t), (-.51,t-.41*a), (-.87,t-.95*a), (-1,t-1.56*a)]], m)

    layer(0, 0, 'light')
    layer(.063, -.025, 'shade')
    with sash(x,-.04,z+.114*w,.772*w,h-.228*w,opening=h-.831*w):
        layer(.114, -.04, INK)
        for j in (-1,1):
            a = .182*w
            mid = x + j*a
            b, t = z+.17*w, z+h-.68*w
            face([(mid+u*a, -.058, v) for u,v in
                  [(-.9,b), (.9,b), (.9,t-.32*w), (0,t), (-.9,t-.32*w)]], AZURE)
            for i in range(3):
                d = (t - b - .22*w) / 3
                p = b + (.5 + i) * d
                face([(mid, -.07, p-.47*d), (mid+.14*w, -.07, p),
                      (mid, -.07, p+.47*d), (mid-.14*w, -.07, p)],
                     ('glow', AQUA, 'glow')[i])
        face([(x, -.07, z+h-.87*w), (x+.16*w, -.07, z+h-.6*w),
              (x, -.07, z+h-.32*w), (x-.16*w, -.07, z+h-.6*w)], 'red')
    box(x, -.03, z, w*1.04, .19, .13, 'light')


def taper(x, y, z, h=.28):
    cyl(x, y, z+h/2, .049, h, 'linen', 6)
    cyl(x, y, z+h+.022, .022, .045, 'glow', 5, top=.041)
    cyl(x, y, z+h+.11, .041, .137, 'glow', 5, top=.003)


def chandelier(z, ceiling, r, count):
    beam((0,0,z-.55*r), (0,0,ceiling), .038, 'gold')
    cyl(0,0,z-.17*r, .21*r, .48*r, GILT, 8, top=.12*r)
    cyl(0,0,z-.48*r, .045*r, .24*r, 'gold', 8, top=.22*r)
    for i in range(count):
        angle = 2*pi*i/count
        with frame(0,0,0,angle):
            w = 2*r*tan(pi/count)
            box(0, -r, z, w, .074, .21*r, GILT)
            box(0, -r, z-.09*r, w+.02, .102, .04, 'gold')
            cyl(0,-r,z+.115*r, .088,.095, 'gold', 6, top=.125)
            taper(0,-r,z+.16*r)
            if i % 2 == 0:
                beam((0,0,z+1.11*r), (0,-r,z), .029, 'gold', n=5)
                beam((0,0,z-.2*r), (0,-r,z), .045, GILT, n=5)
                cyl(0,-r,z-.21*r, .012,.26*r, 'gold', 6, top=.09)


def vault():
    """Build each groin as the intersection of two pointed barrel vaults."""
    radius = 3.95
    bays = (-7.84,-3.74,3.74,7.84)
    ts = [i * acos(1/3) / 7 for i in range(8)]
    profile = [(max(0, 1.5*cos(a)-.5), 6.12+4.5*sin(a)/sin(ts[-1])) for a in ts]
    for bay, (y0, y1) in enumerate(zip(bays, bays[1:])):
        cy = (y1 + y0) * .5
        ry = (y1 - y0) * .5
        for sx in (-1, 1):
            for sy in (-1, 1):
                def p(x,y,z):
                    return (sx*radius*x, cy+sy*ry*y, z)
                for (a,z1), (b,z2) in zip(profile, profile[1:]):
                    u = p(a,a,z1)
                    v = p(b,b,z2)
                    left, right = [u,v,p(1,b,z2)], [v,u,p(b,1,z2)]
                    if a < 1:
                        left.append(p(1,a,z1))
                        right.insert(2, p(a,1,z1))
                    face(left, 'navy')
                    face(right, '#304468')
                    beam(u, v, .107, GILT, n=5)
                    beam(p(1,a,z1), p(1,b,z2), .18, 'light', n=6)
                    if sy == -1 or bay == 2:
                        beam(p(a,1,z1), p(b,1,z2), .17, 'light', n=6)
        cyl(0,cy,10.55, .36,.21, 'gold', 8, top=.43)
        cyl(0,cy,10.37, .08,.2, GILT, 8, top=.29)

    for s in (-1,1):
        for y in bays:
            x = s*radius
            block(x,y,.93,.93)
            cyl(x,y,3.08,.316,6.15,'stone',8)
            for z,r,h,m in ((.18,.53,.36,'shade'),(.42,.455,.14,'light'),(.55,.39,.11,'gold'),
                            (5.56,.416,.18,'gold'),(5.8,.49,.32,'light'),(6.05,.56,.18,'shade')):
                cyl(x,y,z,r,h,m,8)
            for dx,dy in ((0,.29), (0,-.29), (-s*.29,0)):
                cyl(x+dx,y+dy,3.03,.092,4.94,'light',6)
        with frame(7.55*s,0,0,-s*pi/2):
            for k in (-1,1):
                lancet(k*1.65,6.86,1.54,3.68-.34*abs(k))
        stairs.slab(s*5.85,0,10.98,3.8,15.8,s*6.85,0,3.1,1.8,'shade',.2)
        for y in (-3.74,3.74):
            for orientation in (0,pi):
                with frame(s*radius,y,0,orientation):
                    banner(0,-.45,5.77,1.14,3.26)
    chandelier(7.18,10.66,1.31,12)


def runner():
    for y0,y1,z,width in ((-8.35,4.35,.05,2.63), (4.35,7.9,.375,2.63)):
        cy, length = (y0+y1)*.5, y1-y0
        box(0,cy,z-.015,width,length,.03,'red')
        for s in (-1,1):
            for d,w in ((.105,.054),(.235,.024)):
                box(s*(width/2-d),cy,z,w,length,.012,'gold')
        if y0 > 0:
            continue
        for i in range(6):
            y = y0 + 1.1 + 2.06*i
            for r,t,m in ((.97,.004,GILT),(.89,.007,WINE),(.55,.011,'red'),(.31,.015,GILT)):
                face([(0,y-r,z+t), (r,y,z+t), (0,y+r,z+t), (-r,y,z+t)],m)
            for j in range(8):
                with frame(0,y,z+.018,j*pi/4):
                    face([(-.085,.14,0), (.085,.14,0), (0,.62,0)], 'gold')
    for step in range(3):
        y = 3.58 + step*.26
        z = .14 + step*.11
        box(0,y-.013,z/2,2.63,.031,z,'red')
        box(0,y+.12,z+.007,2.63,.27,.017,'red')
        for s in (-1,1):
            box(s*1.21,y+.115,z+.019,.054,.29,.014,'gold')
            box(s*1.21,y-.033,z/2,.054,.01,z,'gold')


def throne():
    rosette(7.68,2.18,8.036)
    for i in range(3):
        y = 3.6 + i*.26
        h = .136 + .11*i
        box(0,(y+7.98)/2,h/2,6.82-.46*i,7.98-y,h,'light')
    runner()
    block(0,6.82,2.18,1.93)
    box(0,6.98,.76,1.82,1.56,.82,'timber')
    box(0,6.95,1.23,1.72,1.56,.22,'red')
    box(0,6.92,.52,1.96,1.64,.19,GILT)
    box(0,6.92,1.06,1.96,1.64,.11,'gold')
    for r,z,y,m in ((1.13,5.59,7.72,'timber'),(.96,5.27,7.57,'gold'),(.81,5.,7.49,WINE)):
        solid([(-r,.45),(r,.45),(r,z-1.53),(.68*r,z-.71),(0,z),(-.68*r,z-.71),(-r,z-1.53)],
              y-.06,y+.06,m)
    for i in range(8):
        angle = i*pi/4
        def starpoint(a,r):
            return (r*cos(a),7.411,3.55+r*sin(a))
        face([starpoint(angle-.37,.23),starpoint(angle,.65),starpoint(angle+.37,.23),
              starpoint(0,0)], 'gold')
    for s in (-1,1):
        x = .97*s
        box(x,6.91,1.416,.24,1.71,.77,'timber')
        box(x,6.94,1.863,.32,1.8,.15,GILT)
        for y,h in ((6.14,1.96),(7.62,4.3)):
            cyl(x,y,(.42+h)/2,.144,h-.42,'gold',8)
            cyl(x,y,h,.20,.21,GILT,8)
            cyl(x,y,h+.285,.183,.39,'gold',8,top=.015)
        banner(2.73*s,7.83,7.12,1.26,4.85)
        x,y = s*2.49,5.22
        block(x,y,.72,.72)
        cyl(x,y,.54,.38,.32,GILT,8,top=.25)
        cyl(x,y,1.64,.107,2.12,'gold',8)
        cyl(x,y,2.72,.132,.256,GILT,8,top=.48)
        for j in range(-1,2):
            taper(x+.25*j,y,2.826,.64-.22*abs(j))


def beams():
    for x in (-4.8, -2.4, 0, 2.4, 4.8):
        box(x,0,6.77,.35,10.35,.44,'oak')
        for s in (-1,1):
            box(x,s*4.98,3.37,.27,.23,6.71,'oak')
            with frame(x,0,0,s*pi/2):
                bar((4.97,0,5.2),(3.59,0,6.75),.2,.18,'oak')
    for y in (-3.6,-1.2,1.2,3.6):
        box(0,y,6.87,12.4,.25,.24,'oak')


def table(length, width, h=1):
    for side in (-1,1):
        x = side*(length/2-.34)
        box(x,0,.15,.26,width*.84,.22,'timber')
        box(x,0,h*.5,.18,width*.54,h-.25,'oak')
        box(x,0,h-.21,.25,width*.87,.19,'timber')
    box(0,0,.34,length-.42,.18,.21,'oak')
    box(0,0,h-.074,length,width,.148,'oak')
    box(0,0,h-.143,length+.04,width+.04,.034,'gold')


def hearth():
    with frame(6.045,0,0,-pi/2):
        block(0,-.48,3.54,1.08)
        box(0,-.532,.132,3.62,1.12,.22,'shade')
        box(0,-.4,2.56,3.6,.94,.28,'light')
        box(0,-.18,4.83,2.74,.47,4.24,'stone')
        arch(0,-.043,.18,2.53,2.14,.14,INK)
        trim(0,-.36,.12,2.45,2.02,.86,.3,'light')
        banner(0,-.48,5.83,1.64,2.66)
        for i in range(6):
            x = (i-2.5)*.335
            h = .52+.19*cos(4*i)
            cyl(x,-.363,.41+h/2,.21,h,'glow',6,top=.026)
        for j in range(4):
            beam((-.98,-.53,.25+j*.063),(.89,-.77,.28+j*.055),.095, 'timber', n=7)
        for s in (-1,1):
            lantern(s*1.29,-.58,3.01)


def banquet():
    beams()
    hearth()
    chandelier(4.32,6.97,1.03,10)
    for s in (-1,1):
        with frame(0,s*5.027,0,0 if s==1 else pi):
            box(-.96*s,0,.69,7.96,.12,1.3,'oak')
            box(-.96*s,0,1.33,7.96,.26,.11,'timber')
    block(0,0,6.28,3.48)
    table(6.18,2.14)
    box(0,0,1.013,6.2,.73,.017,'red')
    for s in (-1,1):
        box(0,.31*s,1.026,6.22,.043,.013,'gold')
        with frame(0,s*1.46):
            table(5.98,.49,.55)
            box(0,0,.592,5.78,.455,.087,'red')
        for i in range(5):
            x = 1.17*(i-2)
            cyl(x,s*.726,1.024,.229,.048,'linen',10,top=.26)
            cyl(x,s*.726,1.052,.225,.012,'gold',10)
            cyl(x,s*.726,1.063,.213,.012,'linen',10)
            for side in (-1,1):
                box(x+side*.341,s*.735,1.015,.035,.312,.024,'iron')
            x += .38*s
            cyl(x,s*.524,1.105,.035,.21,'gold',6)
            cyl(x,s*.524,1.22,.062,.157,'gold',8,top=.123)
            cyl(x,s*.524,1.301,.1,.012,WINE,8)
    for x in (-2.36,0,2.36):
        cyl(x,0,1.111,.141,.186,GILT,8,top=.078)
        taper(x,0,1.193,.63)
    for side in (-1,1):
        x = side*1.15
        cyl(x,0,1.141,.224,.214,'gold',10,top=.355)
        for i in range(7):
            ball(x+.218*cos(i*2*pi/7),.218*sin(i*2*pi/7),1.285,.107,.109,.097,
                 ('red','leaf','autumn')[i%3],6)
        ball(x,0,1.39,.211,.161,.136,'red',6)


def shelf(rng):
    block(0,-.22,2.29,.52)
    box(0,0,1.81,2.17,.11,3.56,'timber')
    for s in (-1,1):
        box(s*1.04,-.238,1.81,.11,.46,3.57,'oak')
    for i in range(6):
        z = .2+i*.66
        box(0,-.246,z,2.24,.497,.093,'oak')
        if i==5:
            break
        x = -.96
        for _ in range(12):
            w = min(.975-x,rng.uniform(.113,.288))
            if w < .056:
                break
            h = rng.uniform(.36,.55)
            color = rng.choice(('red',WINE,'navy','copper','pine','timber','oak'))
            box(x+w/2,-.236,z+.043+h/2,w-.009,.349,h,color)
            box(x+w/2,-.416,z+.14,w-.018,.018,.026,GILT)
            x += w
    box(0,-.233,3.62,2.345,.588,.132,'timber')


def library():
    beams()
    chandelier(4.69,6.97,.94,8)
    rng = random.Random(9816)
    for s in (-1,1):
        with frame(0,s*5.032,0,0 if s==1 else pi):
            for i in (-3.6,-1.2,1.2):
                with frame(i*s,0):
                    shelf(rng)
    box(0,0,.051,5.4,5.8,.025,'navy')
    for s in (-1,1):
        box(0,2.76*s,.068,5.14,.066,.015,'gold')
        box(2.53*s,0,.069,.066,5.48,.015,'gold')
    block(0,0,3.84,1.75)
    table(3.81,1.74,.99)
    for s in (-1,1):
        block(0,1.31*s,.72,.56)
        cyl(0,1.31*s,.34,.122,.6,'oak',8)
        cyl(0,1.31*s,.597,.35,.16,'red',10)
        with frame(s*1.44,.34*s):
            for i in range(4):
                with frame(0,0,1.002+i*.105,.137*i*s):
                    box(0,0,.037,.528,.42,.074,'linen')
                    box(0,0,.086,.56,.43,.035,('red','navy')[i%2])
        box(.59*s,0,1.022,.423,.59,.06,'linen',.16*s)
        taper(s*1.45,-.428*s,1,.62)
    cyl(0,0,1.061,.32,.131,'gold',10,top=.133)
    cyl(0,0,1.254,.071,.34,'timber',8)
    ball(0,0,1.684,.342,.342,.342,'copper',12)
    for j in range(16):
        a,b = j*pi/8,(j+1)*pi/8
        beam((.41*cos(a),0,1.684+.41*sin(a)),(.41*cos(b),0,1.684+.41*sin(b)),.023,'gold',5)
    cyl(0,0,1.68,.35,.032,'gold',12)


def build():
    group('Royal chambers')
    with frame(0,27.5):
        vault()
        throne()
    with frame(14.5,27.5):
        banquet()
    with frame(-14.5,27.5,0,pi):
        library()
