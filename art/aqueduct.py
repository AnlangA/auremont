"""Fontaine des Lauriers. A surviving aqueduct, the spring vault and its pleasure grounds."""
from atelier import *
import atelier, garden
import stairs

_FOAM='#9adce1'
_SPRAY='#50723b'


def _ivy(x,y,z,length,rng):
    for j in (-1,0,1):
        drop=length*rng.uniform(.56,1.13)
        n=max(3,round(drop/.24))
        for i in range(n):
            u=x+.28*j+.142*cos(i*.53+j)
            p=u,y-.03*sin(i),z-i*drop/n
            for a in (.45,-1.93):
                garden._spray(p,a+j*.26,-rng.uniform(.36,1.22),rng.uniform(-.43,.62),
                              rng.uniform(.37,.65),rng.uniform(.49,.76),_SPRAY)


def _ring(x,y,z,r,d,h,m,n=32,start=0,end=tau):
    def p(i,s): return x+s*cos(start+(end-start)*i/n),y+s*sin(start+(end-start)*i/n)
    for i in range(n):
        u,v=p(i,r),p(i+1,r)
        a,b=p(i,r+d),p(i+1,r+d)
        face([(*u,z+h),(*a,z+h),(*b,z+h),(*v,z+h)],m)
        face([(*a,z),(*b,z),(*b,z+h),(*a,z+h)],m)
        face([(*u,z+h),(*v,z+h),(*v,z),(*u,z)],m)
        if i==0 or i==n-1:
            c,e=(a,u) if i==0 else (v,b)
            face([(*c,z),(*e,z),(*e,z+h),(*c,z+h)],m)


def _stream(p,q,r,lift):
    last=p
    for j in range(1,12):
        t=j/11
        a,b,z=[p[i]*(1-t)+q[i]*t for i in range(3)]
        cur=a,b,z+4*t*(1-t)*lift
        beam(last,cur,r,_FOAM if j>9 else 'water',5)
        last=cur


def _voussoirs(x,z,r,t,d,n,rng):
    for j in range(n):
        a,b=pi*(j+.016)/n,pi*(j+.984)/n
        keystone=(j==n//2)
        w=r+t*(1.28 if keystone else 1.0)
        lo=r-(.092 if keystone else .012)
        points=[(x+k*cos(u),z+k*sin(u)) for k,u in ((lo,a),(w,a),(w,b),(lo,b))]
        depth=d+(.21 if keystone else rng.uniform(.07,.135))
        mat='light' if keystone else rng.choice(('shade','light','stone','stone','stone'))
        solid(points,-depth,depth,mat)


def _arcade(rng):
    group('March • Arcus Magnus')
    with frame(0,22):
        # Vary the height of the remaining upper section. The last arch has fallen in.
        for k,(step,n,width,spring,h,dep) in enumerate(((10,7,7.65,7.33,12.6,3.62),
                                                        (5,12,3.68,15.14,17.81,2.04))):
            base=0 if k==0 else 12.58
            start=-35 if k==0 else -25
            t=.634 if k==0 else .403
            for i in range(n):
                u=start+(i+.5)*step
                r=width*.5
                poly=[(u-r,h),(u+r,h)]+[(u+r*cos(pi*j/18),spring+r*sin(pi*j/18)) for j in range(19)]
                solid(poly,-dep/2,dep/2,'stone')
                _voussoirs(u,spring,r,t,dep/2,17 if not k else 13,rng)
            length=n*step
            center=start+.5*length
            for i in range(n+1):
                u=start+i*step
                w=step-width
                box(u,0,(base+h)/2,w,dep,h-base,'stone')
                box(u,0,spring-.16,w+.41,dep+.46,.33,'light')
                box(u,0,spring-.46,w+.216,dep+.23,.26,'shade')
                if not k:
                    block(u,0,w+.63,dep+1.44)
                    box(u,0,.47,w+.62,dep+1.41,.96,'rock')
                    box(u,0,1.02,w+.73,dep+1.55,.21,'shade')
                    box(u,0,1.24,w+.38,dep+1.21,.23,'light')
                    for s in (-1,1):
                        y=s*(dep/2+.16)
                        box(u,y,4.23,1.41,.515,5.78,'shade')
                        box(u,y,4.24,1.16,.59,5.2,'stone')
                        box(u,y,6.84,1.72,.93,.32,'light')
                        box(u,y,7.22,1.92,.76,.365,'shade')
                        for j in range(9):
                            box(u+(-1)**j*.39,y+s*.3,1.776+j*.557,.37,.1,.28,rng.choice(('light','shade')))
                        for t2 in (-1,1):
                            beam((u+t2*.55,y+s*.31,1.56),(u+t2*.55,y+s*.31,6.65),.079,'light',6)
                        lantern(u,y+s*.55,3.01)
                    if i in (2,3,4,5):
                        with frame(u,-2.11,0):
                            banner(0,0,11.41,1.58,3.25)
                    else:
                        _ivy(u,-1.97,12.1,3.72,rng)
                        _ivy(u,-2.55,7.15,3.54,rng)
                else:
                    box(u,0,12.93,w+.28,dep+.32,.51,'shade')
            for dz,m,dt,dw in ((-.43,'shade',.29,.21),(-.153,'light',.283,.67),(.06,'shade',.12,.36)):
                box(center,0,h+dz,length+step-width+.23,dep+dw,dt,m)
            for s in (-1,1):
                for j in range(n*5):
                    u=start+(j+.5)*step/5
                    if rng.random()>.16: box(u,s*dep*.51,h-.74,.326,.42,.34,'shade')
        for s in (-1,1):
            box(5,s*.826,18.29,61.34,.39,.81,'rock')
            box(5,s*.826,18.75,61.72,.51,.15,'light')
            for j in (0,3,7,9,11):
                with frame(0,0,0,0 if s<0 else pi):
                    _ivy((-s)*(-24+5*j),-1.145,18.82,rng.uniform(2.3,4.7),rng)
        box(5,0,18.36,61.39,1.27,.086,'water')
        for k in range(3):
            for l in range(6-2*k):
                box(-25.49-l*.613,0,12.92+k*.492,.615,1.92,.496,rng.choice(('rock','stone','shade')))
        for u in (-35,-25,35):
            for j in range(5):
                x=u+(-1 if u>0 else 1)*rng.uniform(-1,1)
                y=-4+rng.uniform(-.7,.6)
                ball(x,y,.32,rng.uniform(.45,.86),.67,.71,rng.choice(('shade','rock')),6)
                if j%2: ball(x,y,.65,.44,.58,.46,'moss',5)
            block(u,-4,2.91,2.31)


def _vase(x,y,z,s,m):
    with frame(x,y,z):
        for k,(a,b,r,t) in enumerate(((0,.11,.48,.48),(.11,.37,.34,.16),(.37,.81,.19,.53),
                (.81,1.03,.53,.49),(1.03,1.17,.49,.33),(1.17,1.27,.37,.54),(1.27,1.36,.54,.56))):
            cyl(0,0,(a+b)*s/2,r*s,(b-a)*s,'gold' if k in (0,5) else m,10,t*s)
        cyl(0,0,1.363*s,.48*s,.027*s,'timber',10)
        for a in (-1,1):
            bar((a*.51*s,0,.73*s),(a*.69*s,0,1.07*s),.072*s,.088*s,m)
            bar((a*.69*s,0,1.07*s),(a*.395*s,0,1.17*s),.079*s,.088*s,m)


def _lilies(x,y,z,count,rng):
    for j in range(count):
        a=rng.uniform(0,tau)
        u=x+1.47*rng.random()*cos(a)
        v=y+1.47*rng.random()*sin(a)
        r=rng.uniform(.116,.299)
        face([(u,v,z)]+[(u+r*cos(a+i*.58),v+r*sin(a+i*.58),z+.018) for i in range(11)],rng.choice(('leaf','hedge')))
        if j%4==0:
            for k in range(7):
                b=k*tau/7
                face([(u,v,z+.03),(u+.082*cos(b-.44),v+.082*sin(b-.44),z+.07),
                      (u+.163*cos(b),v+.163*sin(b),z+.14),
                      (u+.082*cos(b+.44),v+.082*sin(b+.44),z+.07)],'linen' if j%3==0 else 'flower')


def _vault(rng):
    group('March • Fontaine des Lauriers')
    with frame(22,0):
        portal(0,0,0,3.25,5.1,.86,'rock',15,8.57)
        door('Grotto','Fontaine des Lauriers',0,0,0,3.25,5.1,True)
        trim(0,-.48,0,3.25,5.1,.44,.49,'stone',17)
        _voussoirs(0,3.475,1.638,.55,.65,15,rng)
        atelier.roof(0,6.79,15.29,14.85)
        for s in (-1,1):
            box(7.21*s,7,4.27,.63,13.38,8.54,'rock')
            block(7.21*s,7,.63,13.38)
            box(3.21*s,-.38,3.17,1.16,.99,6.34,'stone')
            block(3.21*s,-.38,1.17,1.06)
            for h in (.31,5.78,6.31):
                box(3.21*s,-.38,h,1.49,1.32,.31,'light')
            lantern(3.21*s,-1.16,2.91)
            _vase(3.21*s,-.524,6.47,1.24,'copper')
            # Pierced interior side niches.
            for j,y in enumerate((2.4,7.,11.6)):
                with frame(s*6.91,y,0,-s*pi/2):
                    arch(0,-.014,.66,2.54,4.16,.11,'glass')
                    trim(0,-.13,.59,2.66,4.31,.31,.248,'stone')
                    box(0,-.21,.59,3.17,.57,.23,'shade')
                    lantern(0,-.32,2.617)
                    block(0,-.19,3.2,.5)
                    _vase(.81,-.246,.71,.81,'gold')
                    _vase(-.81,-.246,.71,.81,'gold')
        box(0,13.81,4.27,15,.61,8.54,'rock')
        block(0,13.81,15,.61)
        box(0,7,8.65,15,14.5,.53,'stone')
        box(0,6.97,.006,14.43,13.94,.032,'paving')
        # Twin stone flights flank the spring, joining above the rear basin.
        for side in (-1,1):
            stairs.flight(4.74*side,3.26,0,0,1.72,8.26,3.38,'stone')
            stairs.rail((5.78*side,11.52,3.38),(5.78*side,13.47,3.38))
            box(4.74*side,13.07,1.62,.66,.82,3.26,'stone')
        stairs.gallery(0,12.5,3.38,11.6,1.96,'light')
        stairs.rail((-3.88,11.52,3.38),(3.88,11.52,3.38))
        # A coffered barrel roof with gilded arch springers.
        for j in range(24):
            a,b=j*pi/24,(j+1)*pi/24
            p=[(r*cos(q),4.41+r*.6*sin(q)) for r,q in ((6.75,a),(6.75,b),(7.13,b),(7.13,a))]
            solid(p,.424,13.63,'stone' if j%2 else 'shade')
            for v in (1.27,5.11,9.52,13.15):
                p=[(r*cos(q),4.34+r*.6*sin(q)) for r,q in ((6.41,a),(6.41,b),(6.79,b),(6.79,a))]
                solid(p,v-.16,v+.16,'light')
        for y in (1.27,5.11,9.52,13.15):
            for s in (-1,1):
                cyl(s*6.56,y,2.16,.286,4.34,'light',12)
                cyl(s*6.56,y,4.31,.437,.27,'gold',12)
                block(s*6.56,y,.59,.59)
        for x in (-3.2,3.2):
            for y in (2.7,6.96,11.54): box(x,y,.033,.11,3.48,.018,'gold')
        for y in (6.8,11.3):
            beam((0,y,8.6),(0,y,5.79),.032,'iron',6)
            lantern(0,y,5.78)
            lights.append((*atelier._world(0,y,5.32),775))
        # Mirror basin in the spring hall.
        for r,z,m in ((3.32,.25,'shade'),(3.06,.42,'light'),(2.85,.45,'water')):
            cyl(0,9.14,z*.5,r,z,m,30)
        _ring(0,9.14,.42,2.78,.29,.18,'stone')
        for j in range(4): block(0,9.14,6.11,2.83,j*pi/4)
        _lilies(0,9.14,.469,23,rng)
        for r,z,h,top,m in ((.78,.53,.37,.61,'light'),(.61,1.48,1.64,.34,'copper'),
                            (.32,2.56,.59,1.63,'light'),(1.62,2.94,.18,1.63,'gold'),
                            (1.51,3.05,.09,1.51,'water')):
            cyl(0,9.14,z,r,h,m,24,top)
        for i in range(8):
            with frame(0,9.14,0,i*pi/4):
                _stream((1.45,0,3.09),(2.21,0,.43),.042,.455)
        # Weathered capstones and hanging fern sprays across the outer spring.
        for i in range(12):
            x=-8.24+i*1.49
            z=8.7+rng.uniform(.37,1.49)
            ball(x,.44,z-.34,1.69,2.23,1.61,'rock',7)
            ball(x,.36,z+.76,1.63,1.77,.76,rng.choice(('grass','moss')),6)
            if i%2==1: _ivy(x,-1.35,z+1.06,1.97,rng)
        for s in (-1,1):
            for i in range(6):
                y=1.2+i*2.13
                x=s*(9.27+rng.uniform(-.31,.25))
                for j in range(3):
                    r=2.45-.22*j
                    z=1.19+j*2.9
                    ball(x,y,z,r,2.24,2.78,'rock',8)
                    ball(x,y-.18,z+2.04,r*.88,2.12,.49,'grass',6)
                block(x,y,4.38,4.18)
            for i in range(7):
                ball(s*10.88,-.26,2.81+i*.28,2.27,2.31,3.07,'rock',6)
            # Water falling through bronze scuppers into long exterior pools.
            x=10.54*s
            beam((x,-.72,6.25),(x,-2.86,6.25),.38,'copper',12)
            for j in range(-3,4):
                _stream((x+j*.075,-2.81,6.23),(x+j*.174,-4.61,.27),.082,.755)
            y=-15.83
            box(x,y,.131,5.56,25.76,.291,'stone')
            box(x,y,.304,5.09,25.32,.071,'water')
            block(x,y,5.74,25.72)
            for j in (-1,1):
                box(x+2.71*j,y,.441,.39,25.96,.282,'light')
                box(x,y+12.76*j,.441,5.07,.41,.282,'light')
            for q in range(17):
                for j in (-1,1):
                    box(x+2.71*j,y-12+q*1.5,.608,.48,1.46,.117,'shade')
            for j in range(2):
                _lilies(x,y-18*rng.random()+9,.346,31,rng)
            for j in range(10):
                y=-4.75-j*2.46
                _stream((x+s*2.72,y,.62),(x+s*1.43,y,.33),.037,.525)
            _ivy(x,-2.614,6.01,2.76,rng)
        box(0,-.52,5.83,6.28,1.01,.42,'shade')
        box(0,-.52,6.29,6.84,1.14,.38,'light')
        solid([(-3.57,6.452),(3.57,6.452),(0,8.334)],-1.016,-.341,'stone')
        for i in (-1,1): bar((i*3.52,-1.012,6.47),(0,-1.012,8.35),.19,.31,'light')
        for j in range(2):
            _ivy(-2+j*4,-1.202,7.01,1.27,rng)
        for j in range(12):
            a=tau*j/12
            solid([(0,7.16),(.62*cos(a),7.16+.62*sin(a)),(.141*cos(a+.26),7.16+.141*sin(a+.26))],-1.078,-1.051,'gold')


def _rotunda(rng):
    group('March • The broken temple of Diana')
    with frame(-21,-10):
        # The southern quadrant has collapsed. Fluted drums remain on the stylobate.
        cyl(0,0,.001,13.36,.033,'paving',64)
        for r,w,m in [(12.63,.43,'shade'),(11.83,.14,'gold'),(8.85,.27,'light'),(4.85,.21,'copper')]:
            _ring(0,0,.018,r,w,.011,m,64)
        for i in range(16):
            a=i*tau/16
            b=a+tau/32
            c=a+tau/16
            face([(4.89*cos(a),4.89*sin(a),.033),(8.41*cos(b),8.41*sin(b),.033),
                  (4.89*cos(c),4.89*sin(c),.033)],'stone')
            face([(4.89*cos(a),4.89*sin(a),.034),(8.41*cos(b),8.41*sin(b),.034),
                  (4.89*cos(b),4.89*sin(b),.034)],'shade')
        for i in range(16):
            a=i*tau/16
            with frame(0,0,0,a):
                x=10.37
                if i==12: continue
                block(x,0,1.89,1.89)
                box(x,0,.41,1.88,1.88,.814,'stone')
                box(x,0,.82,1.945,1.945,.16,'light')
                cyl(x,0,1.02,.855,.33,'shade',16,.604)
                cyl(x,0,1.206,.666,.18,'light',16)
                drums=7 if i not in (10,11,13,14) else (i%4)+1
                for j in range(drums):
                    z=1.31+1.249*j
                    r=.651-j*.017
                    cyl(x,0,z+.623,r,1.244,'stone',16,r-.016)
                    cyl(x,0,z+.016,r+.014,.037,'shade',16)
                for j in range(9):
                    b=j*tau/9
                    beam((x+.624*cos(b),.624*sin(b),1.33),
                         (x+(.624-.017*drums)*cos(b),(.624-.017*drums)*sin(b),1.259+1.249*drums),
                         .073,'light',5,.062)
                if drums<7:
                    for k in range(4):
                        ball(x+rng.uniform(-.36,.36),rng.uniform(-.376,.36),1.28+drums*1.249,.28,.26,.3,
                             rng.choice(('shade','stone','moss')),6)
                    if drums>=3: _ivy(x,-.54,1.28+drums*1.249,3.1,rng)
                    continue
                for h,r,t,w,m in ((10.13,.645,.65,.26,'light'),(10.42,.62,.927,.354,'stone'),
                                  (10.7,.95,.95,.22,'light')):
                    cyl(x,0,h,r,w,m,16,t)
                for s in (-1,1):
                    beam((x-.69,s*.736,10.63),(x+.69,s*.736,10.63),.224,'shade',8)
                    for k in (-1,1):
                        beam((x+.683*k,s*.736,10.63),(x+.803*k,s*.736,10.63),.134,'light',8)
                box(x,0,10.948,2.08,2.03,.292,'light')
                if i in (0,3,6,8,9,15): _ivy(x,-.594,10.86,5.42,rng)
        step=pi/8
        for i in range(-1,9):
            a,b=i*step,(i+1)*step
            with frame(0,0,0,(a+b)/2):
                d=2*sin(step*.5)*10.37
                for z,w,h,m in ((11.22,2.09,.295,'light'),(11.81,1.75,.89,'stone'),
                                (12.32,2.22,.18,'light'),(12.555,2.41,.29,'shade')):
                    box(10.176,0,z,w,d+.12,h,m)
                for j in range(-3,4):
                    box(11.084,j*.54,11.79,.175,.275,.628,'light')
                    box(11.302,j*.54,12.19,.273,.266,.249,'shade')
                if i%3==0: _ivy(10.44,-.93,12.654,2.77,rng)
                # Slowly eroding ribs of the remaining half dome.
                count=(2,3,7,9,8,9,6,4,3,1)[i+1]
                for k in range(count):
                    low=k*.147
                    high=low+.147
                    for j in range(3):
                        u=-step*.5+step*j/3
                        v=u+step/3
                        points=[]
                        for t in (0,.43):
                            coords=[((10.37+t)*cos(ang)*cos(theta),(10.37+t)*sin(ang)*cos(theta),
                                    12.69+(7.61+t)*sin(theta)) for ang,theta in
                                    ((u,low),(v,low),(v,high),(u,high))]
                            face(coords if t else coords[::-1],('rock' if j%2 else 'stone') if t else 'ochre')
                            points.append(coords)
                        for z in range(4):
                            if (k==0 and z==1) or (k==count-1 and z==3) or (j==0 and z==0) or (j==2 and z==2):
                                face((points[0][z-1],points[0][z],points[1][z],points[1][z-1]),'shade')
                    for ang in (-step/2,step/2):
                        bar(*[(10.37*cos(ang)*cos(q),10.37*sin(ang)*cos(q),12.69+7.61*sin(q))
                              for q in (low,high)],.21,.232,'light')
        # Broken masonry and a fallen pair of drums.
        for x,y,a in ((-5.85,-7,.77),(7.72,-9,-.9)):
            with frame(x,y,0,a):
                block(0,0,3.97,1.58)
                beam((-1.78,0,.69),(1.78,0,.69),.706,'stone',14,.598)
                for j in (-1,0,1):
                    beam((j*1.635-.11,0,.69),(j*1.635+.11,0,.69),.713,'shade',14)
                for j in range(4):
                    x0=rng.uniform(-1.7,1.7)
                    ball(x0,.2,1.29,.61,.32,.24,'moss',5)
        # Celestial armillary on the old altar.
        for z,r,t,h,m in ((.21,1.66,1.66,.36,'shade'),(.52,1.57,1.22,.31,'light'),
                          (1.31,1.08,.784,1.36,'stone'),(2.16,.8,1.23,.39,'light'),
                          (2.44,1.23,1.23,.17,'gold'),(2.769,.616,.24,.69,'copper')):
            cyl(0,0,z,r,h,m,16,t)
        for k in (0,pi/4): block(0,0,3.1,1.64,k)
        ball(0,0,4.65,.459,.459,.459,'gold',12)
        for j in range(4):
            a=j*pi/4
            ring=[(1.69*cos(t)*cos(a)-sin(t)*.65*sin(a),1.69*cos(t)*sin(a)+sin(t)*.65*cos(a),
                  4.65+1.55*sin(t)) for t in (k*tau/32 for k in range(32))]
            for k,p in enumerate(ring):
                beam(ring[k-1],p,.055,'copper' if j%2 else 'gold',6)
        beam((0,0,3.052),(0,0,6.51),.052,'gold',6)
        ball(0,0,6.52,.138,.138,.15,'gold',8)


def build(manor,start):
    rng=random.Random(819883)
    group('March • Laurel gardens')
    # Residential approach north of the aqueduct, with a six-metre carriage lane.
    for j,x in enumerate((-31,-14,28)):
        manor(start+j,x,33.26,0,8.35,8.73)
        group('March • Laurel gardens')
    for s in (-1,1):
        box(s*21.72,-9.93,-.028,35.34,67.27,.061,'grass')
        box(s*3.7,0,-.032,.455,88.21,.055,'light')
        box(s*3.35,0,-.029,.113,88.21,.054,'shade')
        for y in (-35.5,-10.3,16):
            box(s*21.76,y,-.022,35.71,3.4,.054,'gravel')
        box(22*s,-18,-.0235,6.49,49.72,.062,'gravel')
    # Southern pools and radial ruins are the two principal landmarks.
    _arcade(rng)
    _rotunda(rng)
    _vault(rng)
    group('March • Cypress promenade')
    for x,y,sz,kind in ((7,-26,1.31,2),(7,-9,1.22,2),(37.1,-26,1.3,2),(37.1,-9,1.33,2),
                        (-33,-29,1.42,0),(-10,7,1.65,1),(-21.7,35,1.31,1),
                        (8,36.5,1.61,0)):
        garden.tree(x,y,0,sz,kind)
    for x in (-32,-12,12,34):
        garden.bed(x,-38.77,.01,7.11,1.82)
    for x in (-19,-9,14,22):
        garden.bed(x,30.22,0,3.25,1.54)
    for x in (-27,-17,17,27):
        with frame(x,-31):
            block(0,0,1.563,1.53)
            box(0,0,.573,1.43,1.43,1.17,'stone')
            box(0,0,1.18,1.61,1.61,.21,'light')
            _vase(0,0,1.28,1.17,'copper')
    for x in (-6,6):
        for y in (-36,-18,3.6,29):
            block(x,y,.641,.63)
            cyl(x,y,.276,.364,.57,'shade',8,.251)
            cyl(x,y,1.44,.126,1.81,'iron',8,.084)
            cyl(x,y,2.396,.17,.16,'gold',8)
            lantern(x,y,2.67)
