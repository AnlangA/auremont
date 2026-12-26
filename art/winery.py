"""Château des Vendanges. A working press hall, tasting room and double cordon vines."""
from atelier import *
import atelier
import stairs
from garden import _spray


def _chateau():
    group('District • Château des Vendanges')
    portal(0,-2,0,3.1,3.95,.56,'stone',19.8,8.6)
    door('Winery','Château des Vendanges',0,-2,0,3.1,3.95,True)
    for x,y,w,d in [(0,12,19.8,.56),(-9.62,5,.56,13.44),(9.62,5,.56,13.44)]:
        box(x,y,4.3,w,d,8.6,'stone')
        block(x,y,w,d)
    atelier.roof(0,5,20.67,15.1)
    box(0,5,.006,18.75,13.55,.041,'floor')
    # Twin mouldings and a balcony, below the high pediment.
    for y in (-2.315,-1.68):
        trim(0,y,0,3.1,3.95,.23,.26,'light')
        trim(0,y,0,3.62,4.21,.27,.081,'shade')
    solid([(-.11,3.86),(.11,3.86),(.24,4.32),(-.24,4.32)],-2.54,-2.26,'light')
    for sign in (-1,1):
        with frame(9.9*sign,5,0,sign*pi/2):
            for z,h,mat in ((.38,.76,'rock'),(.78,.14,'shade')):
                box(0,0,z,14.64,.25,h,mat)
            for x in (-5.16,-1.72,1.72,5.16):
                for z in (1.06,5.18):
                    window(x,-.01,z,1.64,2.63)
                with frame(x,.59,0,pi):
                    _inside_light(1.06,1.64,2.63)
        for z,h,m in ((.38,.76,'rock'),(.78,.14,'shade')):
            box(sign*5.96,-2.27,z,8.04,.32,h,m)
        for x in (2.35,5.17,8.05):
            block(sign*x,-2.35,.42,.33)
            box(sign*x,-2.27,2.67,.42,.41,3.81,'light')
            box(sign*x,-2.34,.74,.65,.51,.31,'shade')
            box(sign*x,-2.34,4.28,.65,.51,.31,'shade')
        box(sign*2.31,-2.69,2.86,.12,.55,.11,'iron')
        lantern(2.31*sign,-2.89,2.49)
        for x in (3.79,6.62):
            for z in (1.1,5.22):
                window(x*sign,-2.29,z,1.44,2.69)
                for q in (-1,1):
                    u=x*sign+q*1.06
                    box(u,-2.33,z+.97,.38,.095,1.98,'copper')
                    for j in range(3):
                        box(u,-2.383,z+.19+.78*j,.41,.064,.074,'iron')
        for x in (2.15,1.42,.7):
            bar((sign*x,-2.33,3.96),(sign*x,-3.06,4.5),.16,.173,'light')
        banner(sign*2.3,-2.54,8.14,.89,2.97)
    with frame(0,12.28,0,pi):
        for x in range(-8,9,4):
            window(x,0,1.05,1.8,2.8)
            window(x,0,5.14,1.8,2.8)
            with frame(x,.59,0,pi):
                _inside_light(1.05,1.8,2.8)
        box(0,0,.32,19.88,.23,.66,'shade')
    for z,h,step,m in [(4.54,.22,.5,'shade'),(4.76,.21,.35,'light')]:
        stairs.slab(0,5,z+h/2,19.8+step,14.56+step,1.56,5.75,1.74,4.9,m,h)
    for z,h,step,m in [(8.26,.13,.56,'light'),(8.4,.21,.39,'shade'),(8.62,.26,.76,'light')]:
        box(0,5,z,19.8+step,14.56+step,h,m)
    # Forged rail with brass lozenges.
    box(0,-2.84,4.62,5.61,1.52,.26,'light')
    box(0,-2.84,4.77,5.72,1.61,.084,'shade')
    for x,y,a,w in [(0,-3.52,0,5.27),(-2.635,-2.87,pi/2,1.3),(2.635,-2.87,pi/2,1.3)]:
        with frame(x,y,0,a):
            for z in (4.99,5.74):
                box(0,0,z,w+.04,.089,.084,'iron')
            n=round(w/.32)
            for i in range(n+1):
                q=w*(i/n-.5)
                box(q,0,5.3,.039,.04,1,'iron')
                if i%2==0:
                    solid([(q,5.51),(q+.088,5.37),(q,5.23),(q-.088,5.37)],-.047,.039,'gold')
    window(0,-2.29,4.85,2.37,3.32)
    for j in (-1,1):
        for i in range(11):
            x=j*(.45+i*.88)
            box(x,-2.35,8.11,.23,.46,.25,'light')
        _turret(9.19*j,-1.63)
    _roof()


def _inside_light(z,w,h):
    trim(0,-.04,z,w,h,.155,.17,'shade')
    box(0,-.079,z-.07,w+.44,.34,.14,'pine')


def _turret(x,y):
    with frame(x,y):
        for lo,hi,r,t,m in [(3.64,4.43,.18,1.49,'shade'),(4.43,4.89,1.49,1.68,'light'),
                (4.89,5.23,1.69,1.43,'shade'),(5.23,9.63,1.45,1.45,'stone'),
                (9.63,9.94,1.47,1.7,'light'),(9.94,10.23,1.73,1.86,'shade'),
                (10.23,10.32,1.93,1.93,'copper'),(10.32,11.52,1.93,1.18,'blue'),
                (11.52,14.42,1.22,.39,'slate'),(14.42,14.57,.44,.44,'gold'),
                (14.57,15.43,.43,.045,'blue')]:
            cyl(0,0,(lo+hi)/2,r,hi-lo,m,16,t)
        ball(0,0,15.56,.19,.19,.24,'gold',10)
        cyl(0,0,15.99,.057,.77,'gold',8,.01)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                window(0,-1.447,6.14,.62,2.26)
                box(0,-1.487,9.47,.32,.31,.43,'light')
                beam((0,-1.96,10.32),(0,-1.19,11.52),.028,'copper',4)
                beam((0,-1.23,11.52),(0,-.4,14.42),.028,'copper',4)


def _roof():
    # Steep hipped lower planes with separate cap and lead seams.
    for a,b,z,c,d,t,m in [(10.59,7.82,8.75,8.38,5.6,12.75,'slate'),
                           (8.5,5.72,12.78,6.5,0,14.79,'blue')]:
        for s in (-1,1):
            face([(-s*a,5-s*b,z),(s*a,5-s*b,z),(s*c,5-s*d,t),(-s*c,5-s*d,t)],m)
            end=[(s*a,5-s*b,z),(s*a,5+s*b,z),(s*c,5+s*d,t)]
            if d:end.append((s*c,5-s*d,t))
            face(end,m)
            for p in (-1,1):
                beam((s*a,5+p*b,z),(s*c,5+p*d,t),.095,'copper')
    box(0,5,12.75,17.07,11.48,.14,'copper')
    beam((-6.65,5,14.79),(6.65,5,14.79),.15,'copper',8)
    for s in (-1,1):
        cyl(s*6.53,5,15.22,.11,1.15,'gold',8,.031)
        ball(s*6.53,5,15.48,.18,.18,.18,'gold')
        x=s*7
        box(x,8,13.52,1.33,.91,4.5,'stone')
        box(x,8,15.83,1.53,1.12,.27,'light')
        for q in (-1,1):
            cyl(x+q*.32,8,16.17,.24,.55,'tile',8,.217)
            cyl(x+q*.32,8,16.44,.27,.11,'shade',8)
        with frame(0,5,0,0 if s==-1 else pi):
            for x in (-6.21,-3.42,3.42,6.21):
                box(x,-6.37,10.18,1.63,1.93,2.37,'stone')
                window(x,-7.39,9.27,.85,1.72)
                solid([(x-1.06,11.25),(x+1.06,11.25),(x,12.51)],-7.61,-5.53,'blue')
                for q in (-1,1):
                    bar((x+q*1.06,-7.64,11.25),(x,-7.64,12.51),.14,.11,'light')
    solid([(-2.65,8.72),(2.65,8.72),(0,12.23)],-2.72,-.07,'stone')
    for s in (-1,1):
        bar((2.77*s,-2.86,8.66),(0,-2.86,12.31),.26,.34,'light')
    beam((0,-2.76,9.92),(0,-2.93,9.92),.93,'gold',20)
    beam((0,-2.93,9.92),(0,-2.97,9.92),.79,'#58233b',20)
    for i in range(4):
        for j in range(4-i):
            ball((j-1.5+i*.5)*.24,-3,10.17-i*.22,.113,.07,.11,'gold',6)
    for s in (-1,1):bar((0,-3,10.27),(s*.33,-3,10.54),.12,.1,'copper')


def _cask(x,y,z):
    # A horizontal oak tun. Its forward bung and iron strakes face the room.
    def body(a,b,r,t,m):
        beam((x,y+a,z),(x,y+b,z),r,m,14,t)
    body(-.81,0,.51,.63,'oak')
    body(0,.81,.63,.51,'oak')
    for u in (-.72,-.38,.38,.72):
        r=.646-abs(u)*.149
        body(u-.042,u+.042,r,r,'iron')
    body(-.822,-.808,.454,.454,'pine')
    body(-.839,-.82,.411,.411,'oak')
    beam((x,y-.838,z-.15),(x,y-.972,z-.15),.066,'gold',7)
    cyl(x,y-.944,z-.197,.034,.21,'gold',6)


def _press(x):
    with frame(x,8.16):
        block(0,0,2.95,2.26)
        box(0,0,.29,2.91,2.11,.49,'rock')
        cyl(0,0,.61,1.12,.23,'timber',16)
        for i in range(22):
            a=i*tau/22
            box(.893*cos(a),.893*sin(a),1.278,.12,.232,1.15,'oak' if i%2 else 'pine',a)
        for z in (.91,1.67):cyl(0,0,z,.98,.09,'iron',22)
        cyl(0,0,1.98,.83,.22,'timber',16)
        cyl(0,0,3,.22,2.13,'oak',10)
        for i in range(17):
            cyl(0,0,2.2+.112*i,.28,.048,'pine',11,.23)
        for s in (-1,1):
            box(s*1.29,0,1.93,.29,.39,3.61,'timber')
            bar((s*1.29,0,2.63),(s*.51,0,3.45),.17,.23,'oak')
            box(s*1.29,0,3.37,.37,.44,.21,'iron')
        box(0,0,3.54,3.19,.52,.42,'timber')
        beam((-1.49,-.49,2.42),(1.49,.49,2.42),.075,'oak',8)


def _bottle(x,y,z,colour):
    cyl(x,y,z+.114,.073,.23,colour,7)
    cyl(x,y,z+.245,.074,.068,colour,7,.033)
    cyl(x,y,z+.328,.033,.12,colour,7)
    cyl(x,y,z+.129,.074,.077,'linen',7)
    cyl(x,y,z+.381,.038,.08,'red',7)


def _room():
    group('District • Vendanges tasting room')
    box(0,5,.038,3.5,12.8,.018,'red')
    # A stair in the centre aisle leads to the tasting salon above the presses.
    top = 5.092
    stairs.slab(0,5,top,18.75,13.54,1.56,5.75,1.74,4.9,'floor',.21)
    stairs.flight(1.56,.43,.047,0,1.62,7.77,top-.047)
    for x in (.69,2.43):
        stairs.rail((x,3.3,top),(x,8.2,top))
    stairs.rail((.69,3.3,top),(2.43,3.3,top))
    for x in (-7,-5,-3):
        _cask(x,10.62,top+.64)
    box(-4,5,top+.012,3.5,7,.024,'red')
    for x in (-5.57,-2.43):
        box(x,5,top+.03,.06,6.84,.012,'gold')
    lights.append((*atelier._world(-1,5,7.7),700))
    for x in (-1.6,1.6):box(x,5,.052,.052,12.8,.012,'gold')
    for y in (-.64,2.98,6.6,10.22):
        if y == 6.6:
            for lo,hi in ((-9.44,.69),(2.43,9.44)):
                box((lo+hi)/2,y,4.691,hi-lo,.39,.51,'timber')
        else:
            box(0,y,4.691,18.88,.39,.51,'timber')
        for s in (-1,1):
            box(s*9.16,y,2.32,.37,.37,4.67,'timber')
            block(s*9.16,y,.37,.37)
            bar((s*9.13,y,3.27),(s*7.28,y,4.51),.32,.31,'oak')
    for x in (-6,-3,0,3,6):
        box(x,5,4.806,.17,13.52,.19,'oak')
    for s in (-1,1):
        with frame(8.35*s,2.89,0,-s*pi/2):
            block(0,0,6.78,1.96)
            for z in (.15,1.53):
                box(0,0,z,6.79,1.41,.171,'timber')
            for i in range(-2,3):_cask(i*1.32,0,.88)
            for i in range(-1,2):_cask(i*1.32,0,2.25)
            for x in (-3.32,3.32,-1.96,1.96):
                box(x,0,.79,.114,1.31,1.39,'timber')
        _press(s*6.52)
        with frame(s*4.03,3.11):
            box(0,0,.886,1.29,4.72,.168,'oak')
            block(0,0,1.29,4.72)
            box(0,0,.979,.54,4.74,.039,'red')
            for p in (-1,1):
                box(p*1.12,0,.49,.43,4.53,.103,'pine')
                block(p*1.12,0,.43,4.53)
                for q in (-1,1):
                    box(p*.48,q*2,.44,.16,.16,.81,'timber')
                    box(p*1.12,q*1.82,.247,.17,.33,.48,'oak')
                for y in (-1.46,.11,1.49):
                    cyl(p*.43,y,.989,.16,.041,'linen',10,.19)
                    cyl(p*.31,y+.26,1.06,.021,.193,'gold',6)
                    cyl(p*.31,y+.26,1.188,.041,.112,'gold',8,.082)
                    cyl(p*.31,y+.26,1.245,.076,.008,'#682636',8)
            for y in (-1.82,-.58,.62,1.65):_bottle(0,y,1,'#224931')
    box(0,9.49,.56,7.12,1.12,1.07,'oak')
    box(0,9.49,1.122,7.31,1.21,.121,'timber')
    block(0,9.49,7.3,1.18)
    for i in range(-4,5):
        box(i*.78,8.918,.58,.67,.076,.79,'timber')
        box(i*.78,8.869,.58,.49,.066,.61,'oak')
        box(i*.78,8.831,.58,.18,.044,.18,'gold',pi/4)
        _bottle(i*.78,9.48,1.185,'#401e2c' if i%2 else '#264332')
    for x in (-4.03,0,4.03):
        for y in (3.27,8.05):
            beam((x,y,4.86),(x,y,3.39),.03,'iron')
            lantern(x,y,3.24)
            lights.append((*atelier._world(x,y,3.08),320))


def _vine(rng,x,lo,hi):
    cy=(hi+lo)/2
    length=hi-lo
    box(x,cy,.023,1.22,length+.27,.11,'#503620')
    block(x,cy,1.09,length+.28)
    for s in (-1,1):
        box(x+s*.64,cy,.083,.084,length+.47,.122,'oak')
    bays=round(length/2.55)
    for i in range(bays+1):
        y=lo+length*i/bays
        box(x,y,.886,.132,.139,1.73,'oak')
        box(x,y,1.66,.521,.113,.1,'pine')
    for k in (.76,1.2,1.6):box(x,cy,k,.028,length,.028,'iron')
    for i in range(bays*2):
        y=lo+(i+.5)*length/(bays*2)
        bend=rng.uniform(-.19,.19)
        beam((x,y,.072),(x+bend,y,.89),.061,'bark',4,.039)
        for s in (-1,1):
            base=(x+bend,y,.83)
            end=(x+s*.075,y+s*.53,1.29)
            beam(base,end,.038,'bark',4,.022)
            for j in range(6):
                az=rng.uniform(-2.,2.)+s*pi*.5
                p=(x+bend*(1-j/6),y+s*.09*j,.83+.077*j)
                _spray(p,az,rng.uniform(.3,1.51),rng.uniform(-1.07,1.07),.79,.88,
                       '#50723b' if rng.random()<.89 else '#ca8524')
            if i%2==0:
                levels=2 if i%4 else 3
                for j in range(levels):
                    for k in range(levels-j):
                        ball(x+.255*s,y+.18*s+(k-1+j*.5)*.081,1.163-j*.083,.054,.053,.058,
                             '#562d56' if k%2 else '#392849',4)


def build():
    _chateau()
    _room()
    group('District • Trellises of Vendanges')
    rng=random.Random(94)
    for s in (-1,1):
        box(15.76*s,.16,.002,8.78,26.52,.041,'grass')
        box(7.61*s,-8.49,.002,7,9.22,.041,'grass')
        for x in (12.66,15.72,18.79):_vine(rng,s*x,-12.52,12.38)
        for x in (5.41,7.51,9.61):_vine(rng,s*x,-12.52,-4.76)
        box(s*3.67,-8.89,.028,.23,11.21,.04,'shade')
        for y in (-13.03,-4.87):
            x=3.61*s
            block(x,y,.71,.71)
            box(x,y,.84,.55,.55,1.68,'stone')
            box(x,y,1.62,.73,.73,.21,'light')
            cyl(x,y,1.86,.27,.28,'iron',8,.14)
            lantern(x,y,2.23)
