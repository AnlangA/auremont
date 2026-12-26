"""The western college, armillary court and terraced vine walks.

All scenery uses a local origin at the centre of the island (-136, -29).
The public axes follow +Y to the College and +X to the two causeways.
"""
from atelier import *
import garden as g

_IVY = '#50723b'
_GOLDLEAF = '#ca8524'
_FLOWERS = '#df6175'


def _leaf(x, y, z, a, w, h, m, bend=0.):
    u, v = cos(a)*w/2, sin(a)*w/2
    dx, dy = -bend*sin(a), bend*cos(a)
    face([(x-u, y-v, z), (x+u, y+v, z),
          (x+u+dx, y+v+dy, z+h), (x-u+dx, y-v+dy, z+h)], m)


def _masonry(length, rng):
    # The quay has two independent rock ledges down to the water. Keep the
    # irregular ledges outside the walking edge and clear of the bridge decks.
    box(0, 0, 1.68, length, .91, 3.42, 'stone')
    block(0, 0, length, 1.08)
    for z, w, h, m in [(.23, 1.23, .51, 'rock'), (.58, 1.12, .16, 'light'),
                        (3.09, 1.16, .31, 'shade'), (3.35, 1.29, .21, 'light')]:
        box(0, 0, z, length, w, h, m)
    for i in range(round(length/2.1)):
        x = (i+.5)*length/round(length/2.1)-length/2
        box(x, 0, 3.83, 1.17, .99, .86, 'stone')
        box(x, 0, 4.27, 1.29, 1.07, .15, 'light')
        if i%4 == 1:
            box(x, 0, 1.54, .7, 1.46, 3.02, 'stone')
            box(x, 0, 2.96, .79, 1.56, .21, 'light')
            for j in range(8):
                _leaf(x+rng.uniform(-.92,.92), .57+rng.random()*.16,
                      3.24, rng.uniform(-.47,.47), rng.uniform(.62,1.25),
                      -rng.uniform(.8,3.1), _IVY, rng.uniform(.14,.46))
    for i in range(ceil(length/2.34)):
        x = -length/2 + (i+.5)*2.34
        for tier in range(2):
            n = rng.randint(5, 8)
            z = rng.uniform(-1.5,.06) - 1.94*tier
            y = rng.uniform(-1.56,-.48)-2.14*tier
            r = rng.uniform(1.78,3.26)
            poly = []
            for j in range(n):
                a = tau*(j+rng.uniform(-.23,.23))/n
                poly.append((r*cos(a), r*sin(a)*rng.uniform(.55,1.14)))
            base = [(x+u,y+v,-5.45) for u,v in poly]
            mid = [(x+u*.93,y+v*.96,z-1.13+rng.random()*.75) for u,v in poly]
            cap = [(x+u*.74,y+v*.7+.32,z+.24*v+rng.random()*.32) for u,v in poly]
            for a,b in ((base,mid),(mid,cap)):
                for j in range(n):
                    face([a[j-1],a[j],b[j],b[j-1]],rng.choice(('rock','rock','shade')))
            face(cap,'grass' if tier == 0 and i%3!=1 else 'rock')
            if tier == 0:
                for k in range(5):
                    _leaf(x+rng.uniform(-.8,.8), y-.16, z-.31, rng.random()*pi,
                          rng.uniform(.88,2.21), rng.uniform(.54,1.27), _IVY, -.46)


def _bartizan(x,y,tall):
    with frame(x,y):
        block(0,0,3.98,3.98)
        h = 8.7 if tall else 6.1
        cyl(0,0,(h-5.6)/2,2.74,h+5.6,'rock',16,2.03)
        cyl(0,0,h/2,2.36,h,'stone',16,2.26)
        for z,r,d,m in [(.35,2.56,.45,'rock'),(.68,2.53,.21,'shade'),
                         (3.6,2.47,.24,'shade'),(3.8,2.43,.16,'light'),
                         (h-.18,2.57,.49,'stone'),(h+.14,2.78,.23,'light')]:
            cyl(0,0,z,r,d,m,16)
        for i in range(16):
            with frame(0,0,0,i*pi/8):
                box(0,-2.37,h-.56,.35,.58,.69,'shade')
                if i%2 == 0:
                    box(0,-2.318, h-1.51, .15,.054,1.,'iron')
                    if not tall: box(0,-2.28, h+.69,1.02,.9,.92,'stone')
        if tall:
            cyl(0,0,h+.35,2.98,.32,'timber')
            cyl(0,0,h+1.03,3.05,1.14,'tile',16,2.1)
            cyl(0,0,h+3.74,2.18,4.32,'tile',16,.29)
            cyl(0,0,h+1.61,2.26,.15,'copper',16)
            ball(0,0,h+6.07,.25,.25,.35,'gold')
            flag(0,0,h+6.07,.93)
        else: flag(0,0,h+.24,1.26)


def _triumph(y):
    with frame(50.41,y,0,pi/2):
        portal(0,0,0,7.6,7.1,1.86,'stone',14,8.63)
        trim(0,0,0,7.6,7.1,2.12,.39,'light',18)
        for z,w,d,h,m in [(7.84,14.36,2.4,.34,'shade'),
                          (8.54,14.56,2.56,.26,'light'),(8.79,14.68,2.75,.22,'copper')]:
            box(0,0,z,w,d,h,m)
        for i in range(9):
            box((i-4)*1.58,0,9.18,.83,1.79,.68,'stone')
        for s in (-1,1):
            _bartizan(7.36*s,.1,True)
            for t in (-1,1):
                with frame(0,0,0,pi if t==1 else 0):
                    box(4.77*s,-.96,3.73,.75,.49,7.41,'light')
                    lantern(s*4.74,-1.46,2.69)
                    banner(s*4.68,-1.32,7.37,1.26,3.28)
        box(0,0,7.56,.91,2.3,1.21,'light')
        for s in (-1,1):
            ball(0,s*1.15,7.54,.36,.12,.36,'gold',10)


def _shores(rng):
    group('West / Abbey stone embankments')
    box(0,0,-3.057,102,176,5.912,'rock')
    box(0,0,-.061,101.86,175.8,.102,'paving')
    with frame(-50.45,0,0,-pi/2):
        _masonry(175,rng)
    for gate_x,y,a in [(38,-87.46,0),(6,87.46,pi)]:
        for start,end in [(-50.5,gate_x-3.6),(gate_x+3.6,50.5)]:
            with frame((start+end)/2,y,0,a): _masonry(end-start,rng)
        for s in (-1,1):
            with frame(gate_x+4.68*s,y):
                block(0,0,2,2)
                box(0,0,2.5,2,2,5,'stone')
                box(0,0,5,2.14,2.14,.35,'light')
                cyl(0,0,6.34,1.5,2.43,'copper',4,.16)
                ball(0,0,7.68,.22,.22,.24,'gold')
                flag(0,0,7.81,.91)
    for start,end in [(-87.5,-75.8),(-68.2,20.2),(27.8,87.5)]:
        with frame(50.45,(start+end)/2,0,pi/2): _masonry(end-start,rng)
    group('West / Lion gates')
    for y in (24,-72): _triumph(y)
    for s in (-1,1):
        for t in (-1,1): _bartizan(50.38*s,87.28*t,True)
        for y in (-30,54): _bartizan(50.38*s,y,False)


def _column(x,y,r=.37,h=4.6):
    with frame(x,y):
        block(0,0,2.94*r,2.94*r)
        box(0,0,.13,r*3.14,r*3.14,.25,'shade')
        for z,w,d,m in [(.32,1.53,.18,'light'),(.49,1.29,.17,'shade'),(.61,1.16,.1,'light'),
                        (h-.59,1.05,.12,'gold'),(h-.4,1.19,.23,'light'),(h-.24,1.41,.11,'shade')]:
            cyl(0,0,z,r*w,d,m,10)
        cyl(0,0,(h+.01)/2,r,h-1.17,'light',12,.85*r)
        box(0,0,h-.11,3.07*r,3.07*r,.23,'light')


def _colonnade(x,y):
    with frame(x,y):
        for side in (-1,1):
            v = 2.43*side
            for j in range(9):
                u = -18+4.5*j
                _column(v,u)
                if j in (0,4,8): lantern(v+side*.55,u,2.86)
                if j==8: continue
                with frame(v,u+2.25,0,pi/2):
                    trim(0,0,4.53,3.82,2.03,.73,.32,'light',9)
                    solid([(-2.25,6.97),(2.25,6.97),(2.25,4.57)] +
                          [(2.18*cos(k*pi/10),4.65+2.1*sin(k*pi/10)) for k in range(11)] +
                          [(-2.25,4.57)],-.285,.285,'stone')
                    box(0,0,6.39,.38,.81,.51,'shade')
                if j%2:
                    with frame(v,u,0,side*pi/2):
                        banner(0,-.44,6.38,1.18,2.84)
            box(v,0,6.99,.94,37.39,.28,'light')
            box(v,0,7.24,1.07,37.55,.26,'shade')
            for j in range(38): box(v+side*.45,j-18.5,7.17,.58,.31,.41,'light')
            # Half-gable, overhanging fascia and copper bargeboards.
            with frame(0,0,0,0 if side==1 else pi):
                solid([(0,8.99),(0,9.21),(3.26,7.51),(3.26,7.26)],-19.17,19.17,'tile')
                box(3.18,0,7.39,.23,38.42,.27,'copper')
                for s in (-1,1):
                    bar((0,19.16*s,9.2),(3.25,19.16*s,7.51),.13,.22,'light')
        box(0,0,7.28,6.11,37.57,.19,'timber')
        for j in range(9):
            box(0,j*4.5-18,7.07,5.1,.3,.43,'oak')
        for s in (-1,1):
            with frame(0,18*s,0,0 if s<0 else pi):
                trim(0,0,4.48,4.14,2.22,.82,.34,'light',10)
                solid([(-2.73,7.36),(2.73,7.36),(0,8.88)],-.29,.29,'plaster')
                beam((0,-.32,7.92),(0,-.51,7.92),.46,'gold',16)
                beam((0,-.51,7.92),(0,-.54,7.92),.35,'copper',16)
        beam((0,-19.3,9.23),(0,19.3,9.23),.151,'copper',8)


def _rotunda():
    # Open tempietto, including the underside of the coffered dome.
    group('West / Rotunda of the muses')
    with frame(-35,24):
        n = 12
        for z,r,m in [(.013,8.78,'shade'),(.026,8.48,'light'),(.038,8.29,'paving'),
                        (.05,4.8,'shade'),(.06,4.55,'gravel')]:
            cyl(0,0,z-.026,r,.052,m,48)
        for i in range(n):
            a=(i+.5)*tau/n
            _column(cos(a)*6.84,sin(a)*6.84,.486,7.3)
            with frame(0,0,0,tau*i/n):
                box(0,-6.6,7.56,3.78,1.19,.54,'stone')
                for k in range(5): box((k-2)*.653,-7.15,7.83,.354,.43,.3,'light')
                if i%3==0:
                    banner(0,-7.45,7.98,1.47,3.35)
            with frame(0,0,0,a):
                face([(0,0,.077),(1,3,.077),(0,4.36,.077)],'light')
                face([(0,0,.077),(-1,3,.077),(0,4.36,.077)],'copper')
        for z,r,d,m in [(7.98,7.61,.23,'shade'),(8.24,7.52,.34,'light'),
                        (8.69,7.17,.57,'stone'),(9.06,7.54,.21,'gold'),(9.21,7.66,.2,'copper')]:
            cyl(0,0,z,r,d,m,36)
        profile=[(7.68,9.33),(7.1,9.76),(6.94,11.21),(6.52,12.93),
                 (5.82,14.27),(4.76,15.4),(3.25,16.32),(1.62,16.87)]
        for j,((r,z),(rr,zz)) in enumerate(zip(profile,profile[1:])):
            cyl(0,0,(z+zz)/2,r,zz-z,'copper',36,rr)
            for i in range(12):
                with frame(0,0,0,tau*i/12):
                    beam((r,0,z),(rr,0,zz),.113,'gold',6)
        for i in range(12):
            with frame(0,0,0,tau*(i+.5)/12):
                with frame(0,-6.86,0):
                    window(0,0,9.58,1.27,2.41)
                    bar((-.92,-.14,11.66),(0,-.14,12.63),.14,.21,'light')
                    bar((.92,-.14,11.66),(0,-.14,12.63),.14,.21,'light')
        cyl(0,0,17.04,1.95,.36,'light',16)
        cyl(0,0,18.32,1.52,2.26,'glass',16)
        for i in range(8):
            a=tau*i/8
            cyl(1.5*cos(a),1.5*sin(a),18.26,.15,2.35,'light',8)
        cyl(0,0,19.45,2.03,.24,'gold',16)
        cyl(0,0,20.47,1.92,1.82,'slate',16,.22)
        ball(0,0,21.58,.35,.35,.43,'gold',10)
        flag(0,0,21.9,1.32)
        cyl(0,0,7.74,4.92,.29,'navy',36)
        for i in range(24):
            a=tau*i/24
            ball(4.68*cos(a),4.68*sin(a),7.56,.08,.08,.14,'gold',6)
        # Hanging lamp among the stars.
        cyl(0,0,6.72,.064,1.87,'iron',6)
        for i in range(10):
            with frame(0,0,0,tau*i/10):
                beam((0,0,5.86),(1.81,0,5.52),.054,'gold',6)
                lantern(1.81,0,5.64)


def _armillary():
    # Polar axis, meridian, tropics, ecliptic and the sun.
    with frame(-12,-4):
        for r,z,d,m,t in [(3.71,.31,.64,'shade',3.72),(3.21,.76,.28,'light',3.21),
                          (2.87,1.06,.36,'stone',2.61),(2.79,1.37,.24,'gold',2.81),
                          (2.36,1.85,.78,'copper',1.16),(1.42,2.35,.22,'gold',1.61),
                          (1.07,2.91,.94,'light',.74),(.96,3.48,.28,'gold',1.19)]:
            cyl(0,0,z,r,d,m,24,t)
        center=7.68
        for r,w,t,angle,m in [(4.34,.188,0,pi/2,'gold'),(4.18,.075,pi/2,pi/2,'copper'),
                               (4.17,.101,pi/4,pi/2,'copper'),(4.11,.155,pi/3,.92,'gold'),
                               (4.04,.087,0,.32,'gold')]:
            with frame(0,0,center,t):
                ring=[(r*cos(a),r*sin(a)*cos(angle),r*sin(a)*sin(angle))
                      for a in (k*tau/48 for k in range(48))]
                for i,p in enumerate(ring):
                    beam(ring[i-1],p,w,m,6)
                    if i%4==0 and angle==.92: ball(*p,.23,.23,.23,'light',6)
        for i in range(12):
            a=i*tau/12
            with frame(0,0,center,a):
                beam((1,0,0),(2.15,0,0),.19,'gold',6,0)
            with frame(0,0,0,a):
                beam((2.06,0,1.92),(2.72,0,1.63),.154,'gold',6,.12)
                p=(2.72,0,1.63)
                for j in range(1,6):
                    t=j/5
                    q=(2.72+1.77*t,0,1.625-1.32*t*t)
                    beam(p,q,.054,'#73c5cf',5)
                    p=q
        ball(0,0,center,1.23,1.23,1.23,'gold',16)
        beam((0,1.23,3.64),(0,-1.23,11.72),.084,'gold',8)
        ball(0,-1.23,11.72,.22,.22,.22,'gold',8)


def _pool(x,y,w,d,rng):
    block(x,y,w+.47,d+.47)
    box(x,y,.12,w,d,.27,'water')
    for s in (-1,1):
        for z,h,t,m in [(.168,.34,.43,'stone'),(.39,.14,.65,'light')]:
            box(x+s*w/2,y,z,t,d+t,h,m)
            box(x,y+s*d/2,z,w-t,t,h,m)
        for j in range(16):
            u = x+s*(w/2-rng.uniform(.8,1.88))
            v = y+rng.uniform(-d*.44,d*.44)
            cyl(u,v,.275,rng.uniform(.16,.39),.023,rng.choice(('hedge','leaf')),8)
            if j%3==1:
                for k in range(5):
                    a=tau*k/5
                    face([(u,v,.29),(u+.13*cos(a),v+.13*sin(a),.45),
                          (u+.18*cos(a+.44),v+.18*sin(a+.44),.51),
                          (u+.13*cos(a+.88),v+.13*sin(a+.88),.45)],'linen')


def _lamp(x,y):
    with frame(x,y):
        block(0,0,.46,.46)
        box(0,0,.23,.55,.55,.47,'shade')
        cyl(0,0,.69,.18,.48,'iron',8,.13)
        cyl(0,0,1.81,.088,1.99,'iron',8,.064)
        for z in (.44,.92,2.69): cyl(0,0,z,.16,.076,'gold',8)
        lantern(0,0,2.93)


def _bench(x,y,a):
    with frame(x,y,0,a):
        block(0,0,2.48,.75)
        for side in (-1,1):
            box(side*.88,0,.18,.33,.61,.36,'stone')
            box(side*.88,0,.09,.45,.76,.2,'shade')
            box(side*.88,.28,.67,.14,.13,.73,'iron')
        for i in range(3): box(0,i*.226-.226,.41,2.48,.211,.12,'oak')
        for i in range(2): box(0,.23,.67+.217*i,2.48,.15,.201,'oak')


def _academy(rng):
    group('West / Ambulatory')
    for x in (-30.5,6.5): _colonnade(x,-5)
    group('West / The celestial sphere')
    _pool(-12,-4,18,26,rng)
    _armillary()
    for x in (-24,0):
        for y in (-19,11): _lamp(x,y)
        for y in (-14.5,-3,6.5):
            _bench(x,y,pi/2 if x<0 else -pi/2)
        for y in (-9,2):
            g.bed(x,y,.003,1.66,5.12)
    for x in (-18,-6):
        g.bed(x,11.87,0,7.15,1.81)
        g.bed(x,-19.8,0,7.15,1.81)
    for s in (-1,1):
        for k in range(3):
            x=-22+s*(6.4+k*5.3)
            box(x,25,.005,.16,21,.022,'shade')
        _lamp(-22+s*4.8,35.46)
    for i,y in enumerate((-19,-9,1,11)):
        g.tree(-42.24,y,0,1.42, (1,0,3,1)[i])
        _bench(-38.68,y,pi/2)
    box(-42.32,-4,-.028,5.66,39,.071,'grass')
    _rotunda()


def _vine_walk(rng):
    group('West / Vine walks')
    # The parterre is laid out around a central fountain. Each vineyard row
    # has its own collision volume, leaving the gravel paths open for walking.
    box(-12,-47,-.029,43.8,37,.063,'gravel')
    for s in (-1,1):
        for t in (-1,1):
            x,y=-12+11.96*s,-47+10.54*t
            box(x,y,-.024,17.53,14.43,.079,'grass')
            for j in range(4):
                with frame(x,y+3.52*(j-1.5),0):
                    block(0,0,16.34,1.46)
                    for k in range(6):
                        box(3.24*(k-2.5),0,.92,.123,.154,1.89,'oak')
                    for z in (.79,1.36): box(0,0,z,16.42,.068,.066,'timber')
                    for k in range(22):
                        u=(k-10.5)*.71
                        for v in (-.16,.16):
                            _leaf(u,v,.27,rng.uniform(-.71,.71),rng.uniform(1.17,1.86),
                                  rng.uniform(1.24,1.83),_IVY if (j+k)%5 else _GOLDLEAF,v*1.13)
                        _leaf(u,0,.31,pi/2,1.31,rng.uniform(1.08,1.69),_IVY)
                        if k%5: continue
                        side=(-1 if k%2 else 1)
                        for t0 in range(4):
                            ball(u+rng.uniform(-.09,.09),side*.34,
                                 1.12-t0*.099,.097,.104,.144,'#40314c',4)
    cyl(-12,-47,.001,6.1,.035,'paving',48)
    g.fountain(-12,-47,.018)
    for s in (-1,1):
        for t in (-1,1):
            _lamp(-12+3.26*s,-47+3.21*t)
            g.tree(-12+19.8*s,-47+2.11*t,0,1.03,2)
    g.cart(10,-64,0,-.67)
    g.cart(-36,-26,0,.13)


def _canals(rng):
    group('West / Cypress walk')
    box(15,57.6,-.021,23.74,48.21,.045,'gravel')
    for s in (-1,1):
        _pool(15,57.6+s*12.4,6.82,17.18,rng)
        box(15+s*9.1,57.6,-.023,4.13,47.53,.073,'grass')
        for i in range(4 if s<0 else 6):
            y = 37.66 + i*8.12
            g.tree(15+s*9.1,y,.011,1.37 if i%2 else 1.12,2)
            if i<(3 if s<0 else 5): g.bed(15+s*9.1,y+4.12,.022,2.28,5.16)
            if not i%2: _lamp(15+s*4.56,y)
    for s in (-1,1):
        for y in (-57,-36,-15,6):
            x=18+s*4.36
            g.tree(x,y,0,1.12,rng.choice([0,1,3]))
            cyl(x,y,-.033,1.92,.12,'grass',16)
            _lamp(x,y+3.63)
        box(18+5.99*s,-25,-.013,.21,86,.036,'shade')
        box(18+6.27*s,-25,-.015,.058,86,.039,'light')
    group('West / Scholar lane')
    for s in (-1,1):
        box(.2,-72+s*2.87,-.012,93,.21,.038,'shade')
        box(.2,-72+s*2.87,.007,93,.056,.016,'light')
        box(12.4,24+s*3.74,-.011,60,.25,.038,'shade')
    for x in (-33.5,-12.5,9.5,31.5): _lamp(x,-68.48)
    for y in (-49,-9,47):
        g.bed(45.64,y,0,2.34,6.45)
        _bench(43.36,y,-pi/2)
    g.cart(38,17,0,.38)
    g.cart(14,14,0,-pi/2)
    g.tree(28,17.41,0,1.36,1)
    _lamp(36,30.17)


def build(manor):
    rng=random.Random(1943)
    with frame(-136,-29):
        _shores(rng)
        _academy(rng)
        _vine_walk(rng)
        _canals(rng)
    # House callbacks consume absolute positions for light and shelter metadata.
    positions=[((28.36 if y<15 else 31)+rng.uniform(-.41,.39), y, -pi/2)
               for y in (-57,-46,-35,-24,-13,-2,9,38,49,60,71)]
    positions.extend((x,-76.71+rng.uniform(-.11,.42),pi)
                     for x in (-39,-28,-17,-6,5,16,27))
    positions.extend((-38.95,y,pi/2) for y in (-55,-44,-33))
    for i,(x,y,a) in enumerate(positions,43):
        manor(i,x-136,y-29,a,rng.uniform(7.53,8.93),rng.uniform(7.41,8.54))
