"""The Lion's Cut: marble quarries, builders' courts and the Hall of the Muses."""
from atelier import *
import atelier
import garden
import stairs
from woodland import fir



def _statue(x,y,s,finish,a=0):
    """A helmeted guardian with a ribbed mantle and a round shield."""
    with frame(x,y,0,a):
        block(0,0,1.57*s,1.57*s)
        for z,w,h,m in ((.08,1.58,.16,'basalt'),(.225,1.36,.13,'light'),
                        (.358,1.28,.136,'shade'),(.84,1.12,.84,'marble'),
                        (1.29,1.235,.10,'gold'),(1.405,1.346,.135,'light'),
                        (1.50,1.18,.068,'basalt')):
            box(0,0,z*s,w*s,w*s,h*s,m)
        box(0,-.57*s,.88*s,.73*s,.04*s,.43*s,'copper')
        for dz,dx in ((0,.52),(.076,.323),(-.105,.375)):
            box(0,-.6*s,(.88+dz)*s,dx*s,.02*s,.021*s,'gold')
        # Folded peplos. Rotating the ribs gradually lets the folds trail
        # behind the advancing left foot, rather than falling straight down.
        last=None
        for z,r,v,t in ((1.55,.411,.036,0),(1.75,.375,.064,.026),(2.28,.283,.11,.035),
                        (2.58,.225,.208,.052),(2.76,.221,.28,.036),(3.02,.336,.34,.014),
                        (3.19,.38,.29,0),(3.261,.157,.205,-.008)):
            cur=[]
            for i in range(28):
                p=t+i*pi/14
                rr=r*(1.059 if i%2 else .939)
                cur.append((s*(v*.14+rr*cos(p)),s*(.76*rr*sin(p)+.08-v*.365),z*s))
            if last:
                for i in range(28):
                    face((last[i-1],last[i],cur[i],cur[i-1]),finish)
            last=cur
        for q in (-1,1):
            ball(.172*q*s,(-.207-.109*q)*s,1.625*s,.123*s,.198*s,.098*s,finish)
        cyl(.027*s,0,2.694*s,.265*s,.116*s,'gold',12)
        cyl(0,0,3.30*s,.107*s,.194*s,finish,10)
        ball(0,-.068*s,3.519*s,.165*s,.17*s,.239*s,finish,12)
        beam((0,-.216*s,3.595*s),(0,-.264*s,3.484*s),.024*s,finish,5,.043*s)
        ball(0,-.036*s,3.65*s,.22*s,.23*s,.193*s,finish)
        cyl(0,-.056*s,3.594*s,.228*s,.061*s,'gold',12)
        with frame(0,0,0,pi/2):
            solid([(q*s,r*s) for q,r in ((-.15,3.73),(-.179,3.988),(.083,4.032),
                 (.29,3.87),(.313,3.48),(.168,3.707),(.022,3.823))],-.033*s,.033*s,'gold')
        for q in (-1,1):
            elbow=(q*.47*s,0,(2.891+q*.119)*s)
            wrist=(q*.571*s,-.278*s,(3.056+q*.204)*s)
            ball(q*.318*s,0,3.121*s,.133*s,.162*s,.136*s,finish)
            beam((q*.319*s,0,3.151*s),elbow,.132*s,finish,7,.083*s)
            beam(elbow,wrist,.09*s,finish,7,.055*s)
            ball(*wrist,.076*s,.074*s,.091*s,finish)
        cyl(.577*s,-.276*s,2.848*s,.024*s,2.62*s,'gold',7)
        cyl(.577*s,-.276*s,4.28*s,.092*s,.327*s,'gold',5,.002*s)
        for r,y,m in ((.411,-.34,'gold'),(.363,-.38,'copper'),(.277,-.405,finish),(.087,-.455,'gold')):
            beam((-.492*s,(y+.032)*s,2.733*s),(-.492*s,y*s,2.733*s),r*s,m,16)


def _column(x,y,h,flutes):
    block(x,y,1.62,1.62)
    for u,r,k,m in ((.18,1.12,.36,'shade'),(.474,.936,.231,'light'),(.709,.816,.273,'marble'),
                    (.864,.757,.081,'gold'),(h-1.173,.734,.181,'gold'),(h-.854,.884,.523,'light'),
                    (h-.498,1.066,.143,'shade'),(h-.21,1.178,.408,'light')):
        cyl(x,y,u,r,k,m,12)
    cyl(x,y,h*.5-.126,.714,h-1.95,'marble',12,.639)
    if flutes:
        for i in range(9):
            a=i*tau/9
            beam((x+.69*cos(a),y+.69*sin(a),.98),(x+.636*cos(a),y+.636*sin(a),h-1.18),.067,'light',5)
    for a in range(4):
        with frame(x,y,h-.831,a*pi*.5):
            for q in (-1,1):
                beam((q*.78,-.46,0),(q*.78,-.86,0),.232,'marble',8)
                beam((q*.78,-.862,0),(q*.78,-.938,0),.116,'gold',8)


def _gallery():
    group('County • Quarry / Silver Gallery')
    box(32,51.8,-.025,53,42,.053,'plaza')
    box(32,28.5,-.028,14,49,.042,'paving')
    with frame(32,60):
        box(0,0,-.021,50.6,17.4,.058,'marble')
        # Side balconies give a level view of the bronze guardians.
        for side in (-1,1):
            stairs.loft(7.9*side,3.74,.008,-side*pi/2,1.68,10.24,6.45,4.12,4.0,'marble')
        for x in range(-24,25,8):
            _column(x,-7,9,True)
            _column(x,7,9,False)
        for y in (-7,7):
            for x in range(-20,21,8):
                # The hemicycles sit on the carved capitals.
                r=2.96
                solid([(x-r,12.47),(x+r,12.47)]+[(x+r*cos(i*pi/12),9+r*sin(i*pi/12)) for i in range(13)],
                      y-.7,y+.7,'stone')
                box(x-4,y,10.75,2.1,1.4,3.5,'stone')
                for sign in (-1,1):
                    with frame(x,y+sign*.73,0,pi if sign>0 else 0):
                        trim(0,0,8.944,5.913,3.013,.227,.247,'light',12)
                        solid([(-.23,11.819),(.23,11.819),(.33,12.451),(-.33,12.451)],-.248,0,'gold')
            box(24,y,10.75,2.1,1.4,3.5,'stone')
            for h,d,z,m in ((.36,2.21,12.59,'shade'),(.18,2.53,12.802,'light'),(.55,2.16,13.109,'marble'),
                            (.144,2.285,13.43,'gold'),(.241,2.671,13.618,'light')):
                box(0,y,z,50.58,d,h,m)
        # Open sides, coffered soffit and a leaded tiled hip.
        box(0,0,13.207,49.61,14,.681,'navy')
        for x in range(-24,25,4):
            box(x,0,12.802,.176,13,.154,'gold')
        for y in range(-6,7,3):
            box(0,y,12.777,48.42,.163,.145,'gold')
        for q in (-1,1):
            face([(-25.7,8.64*q,13.75),(25.7,8.64*q,13.75),(18,0,17.02),(-18,0,17.02)],'slate')
            face([(25.7*q,-8.64,13.75),(25.7*q,8.64,13.75),(18*q,0,17.02)],'blue')
            for k in range(-18,19,3):
                beam((k,8.64*q,13.76),(k,0,17.043),.061,'copper')
            for t in (-1,1):
                beam((25.7*q,8.64*t,13.76),(18*q,0,17.08),.107,'gold')
            flag(18*q,0,17.04,1.382)
        box(0,0,17.07,36.186,.242,.138,'gold')
        for i in range(-20,21,8):
            beam((i,0,12.798),(i,0,9.31),.031,'iron',5)
            lantern(i,0,9.23)
            _statue(i,0,1.428,'marble' if i%3 else 'copper',.17*sin(i))
            lights.append((*atelier._world(i,-1.36,5),456))
        for x in (-24,-8,8,24): banner(x,-8.353,12.4,1.553,5.36)
        atelier.roof(0,0,49.4,16.3)
    with frame(32,27):
        cyl(0,0,-.021,16.2,.059,'shade',48)
        cyl(0,0,-.021,15.58,.068,'marble',48)
        for i in range(16):
            with frame(0,0,0,i*pi/8):
                face([(-1.6,4,.015),(0,14.7,.015),(1.6,4,.015)],'plaza' if i%2 else 'basalt')
        _statue(0,0,4.78,'copper',.083)
        for q in (-1,1):
            garden.bed(19.8*q,0,0,2.64,20)
            for v in (-9,9):
                garden.tree(23.41*q,v,0,1.063,2)


def _crane():
    group('County • Quarry / Treadwheel')
    # Paired working wheels, axle, gantry and ropes carrying a finished block.
    with frame(-33,36):
        for q in (-1,1):
            y=q*3.23
            box(0,y,.47,11,1.278,.98,'rock')
            block(0,y,11,1.278)
            for r in (-1,1):
                bar((r*4.61,y,.792),(0,y,24.2),.651,.598,'oak')
                bar((r*3.41,y,.792),(0,y,7.74),.369,.385,'timber')
            for h in [5,9,13,17,20,22.42]:
                x0=4.62-(h-.826)*.197
                box(0,y,h,2*x0+1.22,.74,.457,'timber')
                for r in (-1,1):
                    box(x0*r,y,h,.867,.833,.332,'iron')
                if h<19:
                    bar((-x0,y,h),(x0-.71,y,h+3.8),.272,.31,'pine')
            # Trussed horizontal boom with tapered end.
            bar((-7.71,y,16.28),(18.86,y,21.63),.653,.52,'timber')
            bar((-7.71,y,17.94),(18.86,y,23.29),.627,.52,'timber')
            for i in range(18):
                u=-7.68+i*1.47
                z=16.27+i*.2966
                bar((u,y,z+(i%2)*1.66),(u+1.47,y,z+.3+(1-i%2)*1.66),.259,.336,'oak')
                box(u,y,z,.235,.74,.651,'iron')
            beam((-7.53,y,17.94),(0,y,25.66),.082,'pine')
            beam((0,y,25.66),(17.011,y,22.92),.082,'pine')
            bar((0,y,20),(0,y,25.923),.618,.515,'oak')
            for i in range(3): box(-6.114,y,16.55-i*.829,2.614,1.737,.799,'shade')
            # Ground-mounted winding drums.
            with frame(-3.24,5.36*q,4.303):
                block(0,0,7.55,2.52)
                for side in (-1,1):
                    for i in range(24):
                        a=i*tau/24
                        b=(i+1)*tau/24
                        p=(3.73*cos(a),1.084*side,3.73*sin(a))
                        r=(3.73*cos(b),1.084*side,3.73*sin(b))
                        bar(p,r,.35,.217,'oak')
                        if i%3==0:
                            bar((0,p[1],0),p,.287,.212,'timber')
                        if side>0:
                            box(p[0],0,p[2],.175,2.188,.182,'pine')
                beam((0,-1.436,0),(0,1.436,0),.583,'oak',12)
                for s in (-1,1):
                    beam((0,1.31*s,0),(0,1.493*s,0),.413,'iron',12)
                for x in (-.86,.86):
                    bar((x,0,-4.31),(0,0,0),.465,1.54,'timber')
        beam((-3.24,-6.798,4.303),(-3.24,6.798,4.303),.383,'timber',12)
        for z in (6,13,22.47,25.41):
            box(0,0,z,.59,7.37,.521,'oak')
        for i in range(7):
            box(-7.68+i*4.31,0,16.3+i*.869,.494,6.769,.531,'oak')
        for y in (-1.07,1.07):
            beam((-3.238,y,4.73),(0,y,25.41),.07,'pine')
            beam((0,y,25.41),(16.9,y,21.321),.07,'pine')
            for r in (-1,1):
                beam((16.9,y,21.321),(16.9+r*.278,y,6.7),.058,'pine')
            beam((16.9,y-.19,21.321),(16.9,y+.19,21.321),.525,'iron',12)
            for r in (-1,1):
                beam((16.9,y,6.73),(16.9+2*r,y,5.27),.073,'pine')
                box(16.9+2*r,y,4.64,.125,.138,1.694,'iron')
            box(16.9,y,3.863,4.227,.144,.204,'iron')
        box(16.9,0,4.712,4.04,2.893,1.562,'marble')
        flag(0,0,25.681,1.935)


def _cut(rng):
    group('County • Quarry / The Carrara seam')
    box(-32,43,-.04,54,76,.068,'gravel')
    for layer in range(5):
        # Stepped quarry ledges rise in receding benches, exposing cut faces.
        y=60.98+layer*5.17
        for i in range(8):
            x=-56.55+i*6.289
            h=(layer+1)*3.776+rng.uniform(-.61,.61)
            box(x,y,h/2,6.27,5.36,h,rng.choice(('marble','shade','light')))
            if layer==0:
                for j in range(7):
                    box(x-2.5+j*.805,y-2.714,h*.502,.044,.124,h*.938,'shade')
        for i in range(8):
            v=14+i*5.76
            x=-52.91-layer*1.35
            h=(layer+1)*2.872+rng.uniform(-.26,.27)
            box(x,v,h/2,1.53,5.75,h,rng.choice(('marble','shade','light')))
    block(-34.54,71.29,50.6,26.05)
    block(-55.71,34.18,6.88,46.25)
    for j in range(34):
        x=rng.uniform(-49,-15)
        y=rng.uniform(48,57)
        w=rng.uniform(.6,2.6)
        with frame(x,y,0,rng.uniform(-.68,.68)):
            box(0,0,w*.26,w,w*.67,w*.52,'light' if j%2 else 'marble')
            block(0,0,w,w*.67)
    for y in (14,21,44):
        for x in (-46,-36,-24,-13):
            with frame(x,y,0,rng.uniform(-.26,.26)):
                block(0,0,5,3.24)
                for q in (-1,1): box(1.48*q,0,.103,.34,3.367,.22,'oak')
                courses=rng.randrange(1,4)
                for i in range(courses):
                    box(0,.006,.757+i*1.08,4.791,3.064,1.053,'marble')
                for q in (-1,1):
                    for i in range(5):
                        cyl(-1.768+i*.817,q*1.425,.274+1.08*courses,.053,.19,'iron',5)
    _crane()


def _garden():
    group('County • Quarry / Villa gardens')
    box(32,-44,-.034,9,81,.05,'plaza')
    box(32,-44,-.027,52,6.47,.052,'paving')
    with frame(32,-44):
        for z,r,m in ((-.025,17.22,'basalt'),(-.022,16.87,'marble'),(-.02,13.76,'shade'),
                      (-.018,13.55,'plaza')):
            cyl(0,0,z,r,.066,m,56)
        for i in range(12):
            with frame(0,0,0,tau*(i+.5)/12):
                _column(0,15,7,False)
                box(-3.75,14,7.27,7.877,1.748,.61,'marble',pi/12)
                box(-3.75,14,7.68,7.91,1.837,.19,'gold',pi/12)
                ball(0,15,8.36,.41,.41,.636,'copper')
        for z,r,h,m in ((.24,6,.47,'basalt'),(.528,5.67,.11,'gold'),(.631,5.51,.138,'marble'),
                        (.711,5.284,.078,'water'),(1.09,2.16,.73,'shade'),(1.586,1.848,.284,'light'),
                        (1.854,1.764,.256,'gold')):
            cyl(0,0,z,r,h,m,32)
        block(0,0,9.27,9.27)
        block(0,0,9.27,9.27,pi/4)
        cyl(0,0,9.837,1.973,15.8,'marble',4,1.193)
        cyl(0,0,18.46,1.208,1.56,'gold',4,.03)
        for i in range(4):
            with frame(0,0,0,i*pi/2+pi/4):
                for j in range(10):
                    z=2.54+1.481*j
                    y=-1.381+j*.052
                    solid([(0,z+.48),(.256,z),(0,z-.48),(-.256,z)],y-.032,y+.083,'gold')
        for ix in (-1,1):
            for iy in (-1,1):
                x,y=ix*14.31,iy*26.8
                box(x,y,.127,12,11,.303,'stone')
                box(x,y,.301,11.288,10.28,.12,'water')
                block(x,y,12,11)
                with frame(x,y,.365):
                    _statue(0,0,1.75,'marble',-ix*pi*.41)
                for q in (-1,1):
                    box(x+6.345*q,y,.71,1.333,12.727,1.453,'hedge')
                    block(x+6.345*q,y,1.333,12.727)
                    box(x,y+5.763*q,.463,12.052,.938,.946,'hedge')
                    block(x,y+5.763*q,12.052,.938)
                for k in (-1,1):
                    for l in (-1,1):
                        cyl(x+k*6.34,y+l*5.77,1.886,.766,2.082,'hedge',9,.161)
    for q in (-1,1):
        for i in range(4):
            x=32+q*23.57
            y=-16.36-i*18.39
            _statue(x,y,1.095,'marble' if i%2 else 'copper',-q*pi/2)


def _homes(manor,start,rng):
    group('County • Quarry / Mason lane')
    box(-32,-43,-.043,41,61,.077,'gravel')
    box(-32,-44,-.027,8,81,.057,'plaza')
    for i,(x,y,a) in enumerate(((-49.5,-28,pi/2),(-49.5,-55,pi/2),
                                (-14.5,-28,-pi/2),(-14.5,-55,-pi/2))):
        manor(start+i,x,y,a,7.91 if i%2 else 8.7,8.111)
    group('County • Quarry / Carvers')
    for q in (-1,1):
        for i in range(4):
            x=-32+q*9.69
            y=-12.62-18.77*i
            with frame(x,y,0,rng.uniform(-.164,.164)):
                for u in (-1,1):
                    for v in (-1,1):
                        box(u*1.462,v*.676,.446,.249,.265,.903,'timber')
                box(0,0,.953,3.637,1.898,.201,'oak')
                block(0,0,3.637,1.898)
                for j in range(4):
                    v=j*.35-.5
                    box(-1.21,v,1.1,.756,.086,.079,'iron',.14)
                    box(-1.549,v-.063,1.106,.332,.134,.139,'pine',.14)
                if i%2:
                    cyl(.271,0,1.644,.42,1.182,'marble',10)
                    cyl(.271,0,2.254,.576,.237,'marble',10)
                    cyl(.271,0,1.178,.53,.149,'marble',10)
                else:
                    ball(.37,0,1.701,.544,.413,.656,'marble',10)
                    cyl(.37,0,1.19,.552,.307,'marble',10)
                for k in range(14):
                    u,v=rng.uniform(-2.08,2.08),rng.uniform(-1.283,1.283)
                    ball(u,v,.055,.11,.066,.062,rng.choice(('light','marble')),5)
        for y in (-21,-39,-48,-62):
            x=-32+q*8.341
            cyl(x,y,1.83,.104,3.71,'iron',8,.052)
            cyl(x,y,.22,.242,.481,'shade',8)
            lantern(x,y,3.865)
            block(x,y,.352,.352)


def build(manor,start):
    rng=random.Random(49621)
    _cut(rng)
    _gallery()
    _garden()
    _homes(manor,start,rng)
    group('County • Quarry / The marble grove')
    for j in range(24):
        x=rng.uniform(9.65,54.83)
        y=rng.uniform(71.72,83.8)
        fir(x,y,rng.uniform(6.72,12.74))
    for j in range(52):
        x=rng.uniform(-55.73,-7.66)
        y=rng.uniform(-83.8,-76.5)
        if abs(x+32)>4.8: fir(x,y,rng.uniform(5.7,13.4))
    for side in (-1,1):
        for j in (0,1,3,6):
            fir(-32+side*rng.uniform(21.11,24.7),-9.862-j*10.03,rng.uniform(6.4,10.3))
