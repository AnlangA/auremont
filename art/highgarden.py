"""The royal orange gardens. Four courts on the two public promenades."""
from atelier import *
import atelier
import garden
import stairs
from woodland import fir

CITRUS = '#f78a24'
ROSE = '#bc3059'


def _border(x,y,w,d,m='hedge',h=.68):
    box(x,y,h*.5,w,d,h,m)
    box(x,y,h-.022,w+.035,d+.035,.083,'leaf')
    block(x,y,w,d)


def _ground(x,y,w,d,m,z=-.003):
    box(x,y,z-.045,w,d,.09,m)


def _pillar(x,y):
    block(x,y,1.14,1.14)
    for z,r,h,m in ((.31,1.35,.64,'stone'),(.71,1.53,.16,'light'),
                    (6.86,1.4,.28,'stone'),(7.1,1.65,.21,'light')):
        box(x,y,z,r,r,h,m)
    cyl(x,y,3.7,.538,5.92,'light',12,.412)
    for z,r,h,m in ((.97,.643,.36,'shade'),(1.2,.597,.118,'gold'),
                    (6.28,.565,.123,'gold'),(6.535,.67,.381,'light')):
        cyl(x,y,z,r,h,m,12)


def _orangetub(x,y,k):
    with frame(x,y):
        box(0,0,.41,1.37,1.37,.86,'copper')
        block(0,0,1.4,1.4)
        for z in (.1,.79): box(0,0,z,1.41,1.41,.084,'gold')
        box(0,0,.866,1.23,1.23,.035,'timber')
        for i in (-1,1):
            for j in (-1,1):
                box(.63*i,.63*j,.474,.126,.126,1.,'pine')
                ball(.63*i,.63*j,1.,.087,.087,.088,'gold',6)
        cyl(0,0,1.751,.109,1.86,'bark',7,.058)
        for i in range(6):
            a=i*pi/3+k*.211
            cx,cy=cos(a)*.54,sin(a)*.54
            ball(cx,cy,2.67+.165*sin(3*a),.68,.72,.686,
                 ('leaf','hedge','moss')[i%3],6)
            ball(cx*2.08,cy*2.08,2.507+.237*sin(i*7),.137,.137,.134,CITRUS,6)
        ball(0,0,3.192,.822,.826,.684,'leaf',8)


def _vault():
    # Four open arcades carry a glazed lantern and copper ribbed cupola.
    group('County • Highgarden / Orangery')
    _ground(0,0,47.9,20.7,'marble',.016)
    atelier.roof(0,0,43,15.2)
    # A side flight rises between the citrus planters and into the cupola.
    well = (4.14, .57, 1.68, 6.2)
    stairs.well(well, 9.23, 9.75, 'marble')
    for s in (-1,1):
        for x in range(-21,22,6):
            _pillar(x,s*7.5)
            if x not in (-3,3):
                cyl(x,s*7.5,8.46,.51,1.19,'stone',8,.33)
                cyl(x,s*7.5,9.33,.41,.97,'copper',8,.018)
        for x in range(-18,19,6):
            trim(x,s*7.5,0,5,7.16,.79,.17,'light')
            if x%12==0: lantern(x,s*7.5,6.78)
        for y in (-2.5,2.5): _pillar(s*21,y)
        with frame(s*21,0,0,pi/2):
            for y in (-5,0,5):
                trim(y,0,0,4,7.16,.76,.17,'stone')
        for x in (-18,-12,-6,6,12,18):
            _orangetub(x,s*4.92,x+s)
        for x in (-15,15):
            lights.append((*atelier._world(x,s*4,5.47),380))
        for j in range(3):
            w=15.18+j*.38
            box(s*13.5,0,7.97+.21*j,15.23,w,.25,('shade','light','copper')[j])
        # Two hipped conservatory roofs with glazed dormer ribs.
        with frame(s*13.5,0):
            for t in (-1,1):
                face([(-7.52,8*t,8.52),(7.52,8*t,8.52),(4.6,0,12.34),(-4.6,0,12.34)],'copper')
                face([(7.52*t,-8,8.52),(7.52*t,8,8.52),(4.6*t,0,12.34)],'copper')
                for i in range(-2,3):
                    beam((i*3.7,t*8,8.56),(i*2.26,0,12.38),.079,'gold',5)
            box(0,0,12.44,9.66,.38,.22,'gold')
    for z,w,d,m in ((7.16,43.2,16.47,'shade'),(7.45,43.9,17.07,'light'),
                    (7.74,43.52,16.54,'stone'),(7.96,44.16,17.2,'light')):
        stairs.slab(0,0,z+.15,w,d,*well,m,.3)
    # Parcel the arcade soffit into gold-rimmed coffers. Three hanging
    # sunbursts echo the pierced central pediments.
    for j in range(-3,4):
        stairs.slab(6*j,0,7.048,5.54,14.13,*well,'copper',.086)
        for s in (-1,1):
            stairs.slab(6*j+s*2.54,0,6.977,.095,13.77,*well,'gold',.076)
        for q in (-6.65,-2.3,2.3,6.65):
            stairs.slab(6*j,q,6.9775,5.02,.096,*well,'gold',.075)
        if abs(j) in (0,2):
            cyl(6*j,0,6.38,.054,1.18,'gold',8)
            ball(6*j,0,5.68,.416,.416,.526,'glow',10)
            cyl(6*j,0,5.21,.294,.186,'gold',10,.091)
            for n in range(12):
                with frame(6*j,0,0,n*pi/6):
                    beam((.44,0,5.64),(1.07,0,5.637),.138,'gold',5,.008)
                    beam((0,0,6.145),(.45,0,5.68),.047,'gold',5)
                    beam((.46,0,5.68),(0,0,5.239),.047,'gold',5)
            lights.append((*atelier._world(6*j,0,5.13),435))
    stairs.slab(0,0,9.23,14.12,16.41,*well,'stone',1.22)
    for s in (-1,1):
        solid([(-7.54,8.72),(7.54,8.72),(0,13.42)],s*8.69,s*7.17,'light')
        solid([(-6.18,9.09),(6.18,9.09),(0,12.9)],s*8.72,s*8.71,'navy')
        for t in (-1,1):
            bar((t*7.54,s*8.8,8.81),(0,s*8.8,13.54),.224,.42,'gold')
        for i in range(16):
            a=i*pi/8
            beam((.8*cos(a),s*8.85,10.67+.8*sin(a)),
                 (1.45*cos(a),s*8.85,10.67+1.45*sin(a)),.14,'gold',5,.013)
        ball(0,s*8.82,10.67,.79,.225,.79,'gold',12)
    for i in range(32):
        with frame(0,0,0,tau*(i+.5)/32):
            box(0,-6.72,10.59,1.35,.22,2.92,'stone')
    cyl(0,0,9.24,2.23,.02,'marble',32)
    cyl(0,0,9.257,1.98,.016,'gold',32)
    cyl(0,0,9.27,1.90,.016,'navy',32)
    for i in range(16):
        with frame(0,0,0,tau*i/16):
            arch(0,-6.874,9.49,1.39,2.35,.151,'glass',8)
            trim(0,-6.92,9.49,1.39,2.35,.24,.12,'light',8)
            box(0,-6.984,10.58,.07,.081,2.14,'gold')
    profile=[(6.92,11.96),(7.41,12.2,'light'),(7.54,12.53,'gold'),(7.41,12.84,'shade'),
             (6.74,13.57,'copper'),(6.04,15.77,'copper'),(4.99,17.48,'copper'),(3.59,18.77,'copper'),
             (1.94,19.63,'copper'),(1.69,19.91,'gold'),(1.58,20.21,'light')]
    garden._lathe(profile,32)
    for i in range(16):
        with frame(0,0,0,i*pi/8):
            for a,b in zip(profile[3:],profile[4:]):
                beam((a[0],0,a[1]),(b[0],0,b[1]),.083,'gold',5)
    cyl(0,0,21.32,1.1,2.32,'glow',12)
    for i in range(8):
        a=pi*i/4
        cyl(1.355*cos(a),1.355*sin(a),21.28,.12,2.45,'light',6)
    cyl(0,0,22.59,1.79,.315,'gold',12)
    cyl(0,0,24.12,1.91,2.85,'copper',12,.18)
    ball(0,0,25.58,.36,.36,.45,'gold')
    flag(0,0,25.92,1.45)


def _dial(x,y):
    with frame(x,y):
        for a in (0,pi/4): block(0,0,2.22,2.22,a)
        cyl(0,0,.11,1.81,.27,'light',16,1.69)
        cyl(0,0,.39,1.22,.31,'stone',16,.97)
        cyl(0,0,.88,.92,.86,'marble',16,.54)
        cyl(0,0,1.34,1.04,.24,'gold',24,1.34)
        cyl(0,0,1.5,1.34,.114,'navy',32)
        for i in range(48):
            with frame(0,0,0,tau*i/48):
                box(0,1.09,1.57,.032,.38 if i%4==0 else .145,.036,'gold')
        solid([(-.88,1.6),(.835,1.6),(.835,2.87)],-.045,.045,'gold')
        ball(.835,0,2.89,.103,.103,.103,'gold',6)


def _floral_scroll(x,y,a,hue):
    # Four beds flank a cross walk. Keep every gate aligned with its opposite
    # so a visitor can enter from the promenade and continue into the grove.
    with frame(x,y,0,a):
        _ground(0,0,15.12,13.2,'grass',.009)
        _ground(0,0,15.66,2.18,'gravel',.015)
        _ground(0,0,2.18,13.65,'gravel',.017)
        cyl(0,0,.008,2.19,.023,'plaza',24)
        cyl(0,0,.116,.78,.207,'light',12)
        cyl(0,0,.271,.71,.112,'copper',12)
        cyl(0,0,1.57,.672,2.54,'leaf',10,.07)
        block(0,0,1.47,1.47)
        for s in (-1,1):
            for t in (-1,1):
                _border(s*7.45,t*3.96,.47,5.32,h=.52)
                _border(t*4.275,s*6.42,5.95,.39,h=.52)
                for u,v in ((s*7.45,t*1.32),(t*1.32,s*6.42)):
                    box(u,v,.308,.49,.49,.63,'stone')
                    box(u,v,.653,.54,.54,.094,'light')
                    ball(u,v,.797,.146,.146,.156,'gold',6)
        for i in range(4):
            x_bed = 4.08 if i in (0,3) else -4.08
            y_bed = 3.67 if i < 2 else -3.67
            with frame(x_bed,y_bed,0,pi/2*i):
                block(0,0,4.53,4.53)
                for j in range(16):
                    t=j/15
                    a=1.12*t*tau
                    r=1.87-1.5*t
                    u=r*cos(a)
                    v=r*sin(a)
                    box(u,v,.348,.362,r*.49+.24,.677,'hedge',a+.17)
                    ball(u-.45*cos(a),v-.45*sin(a),.491,.31,.308,.207,hue if j%3 else 'linen',5)


def _manor_court(manor,start):
    for n in range(2):
        manor(start+n,(2*n-1)*13,21,0,8.6,8.42)
    group('County • Highgarden / Promenade '+str(start))
    _ground(0,0,48,72,'gravel')
    _ground(0,-38,6,5,'plaza',.001)
    _ground(0,0,6,72,'plaza',.002)
    _ground(0,14.61,44,5.19,'plaza',.005)
    for s in (-1,1):
        _floral_scroll(12*s,-23,0,ROSE)
        _floral_scroll(12*s,-4,pi,'autumn')
        _border(12*s,6.48,14.2,.765,h=.78)
        for y in (-31,-14,5.72,20):
            _orangetub(s*4.09,y,s+y)
    cyl(0,14.59,.019,4.3,.04,'light',32)
    _dial(0,14.59)


def _grand_eau():
    group('County • Highgarden / Neptune')
    _ground(0,0,46.2,76.5,'plaza')
    _ground(0,39.59,6.82,2.82,'gravel')
    # Terrace seats face the main display. Leave broad bypasses behind.
    for s in (-1,1):
        for t in (-1,1):
            with frame(17.28*s,10.77*t,0,atan2(t*10.77,s*17.28)-pi/2):
                block(0,0,3.31,.831)
                for u in (-1.14,1.14):
                    box(u,0,.241,.46,.71,.486,'stone')
                    bar((u,.33,.44),(u,.42,1.27),.21,.226,'light')
                    ball(u,.418,1.365,.157,.157,.193,'gold')
                box(0,0,.57,3.38,.854,.168,'light')
                for z in (.88,1.153):
                    box(0,.391,z,3.257,.151,.223,'marble')
    for s in (-1,1):
        _border(s*21.33,0,.945,64.41,h=1.32)
        for j in (-1,1):
            _border(s*12,j*34.48,15.37,.8,h=.92)
            with frame(s*15.5,j*23):
                garden.bed(0,0,0,5.85,4.7)
                cyl(0,0,5,.83,9.17,'light',4,.45)
                cyl(0,0,10,.71,1.15,'gold',4,.03)
    for r,z,h,m in ((18.7,-.022,.062,'basalt'),(18.19,-.01,.09,'light'),(17.81,.001,.081,'marble'),
                    (14.73,.22,.44,'shade'),(14.41,.44,.19,'light'),(14.11,.52,.099,'gold'),
                    (13.94,.58,.08,'stone'),(13.51,.63,.03,'water')):
        cyl(0,0,z,r,h,m,72)
    for i in range(12):
        with frame(0,0,0,i*pi/6):
            block(0,0,28.86,6.79)
            garden._jet((12.15,.84),(7.51,.65),2.76,.14)
            cyl(12.15,0,.72,.36,.37,'copper',8,.21)
            garden._jet((2.47,1.48),(9.54,.65),3.07,.09)
    cyl(0,0,.89,4.34,.78,'marble',32,3.93)
    garden.fountain(0,0,1.28)
    for j in (-1,1):
        cyl(0,j*25,.036,5.1,.12,'light',32)
        cyl(0,j*25,.121,4.67,.162,'water',32)
        for i in range(4):
            with frame(0,j*25,0,i*pi/2):
                block(0,0,9.22,4.05)
                garden._jet((3.67,.23),(.54,.21),2.08,.105)


def _avenue():
    group('County • Highgarden / Belle allée')
    _ground(0,0,48,71,'gravel')
    _ground(0,-20,6,40,'plaza',.002)
    for s in (-1,1):
        for j in (-1,1):
            x,y=12.48*s,-16+9*j
            _ground(x,y,13.5,14.3,'marble',.004)
            box(x,y,.135,12.35,12.82,.26,'light')
            box(x,y,.277,11.74,12.21,.079,'water')
            block(x,y,12.35,12.82)
            for t in (-1,1):
                cyl(x+4.94*t,y,.98,.61,1.85,'light',8,.35)
                ball(x+4.94*t,y,2.1,.39,.39,.405,'gold')
        for j in range(6):
            _orangetub(s*22.21,6.49*j-33.65,j)
    with frame(0,18.52): _vault()


def build(manor,start):
    with frame(31.8,44.5): _manor_court(manor,start)
    with frame(-31.8,-44.5,0,pi): _manor_court(manor,start+2)
    with frame(-31.8,44.5): _avenue()
    with frame(31.8,-44.5): _grand_eau()
    group('County • Highgarden / Perimeter groves')
    rng=random.Random(103)
    for sign in (-1,1):
        for sy in (-1,1):
            for j in range(16):
                fir(sign*58.7,sy*(9+4.55*j),rng.uniform(5.8,8.29))
            for j in range(8):
                fir(sign*(12.55+5.41*j),sy*85.34,rng.uniform(6.5,9.05))
