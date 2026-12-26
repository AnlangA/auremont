"""The Poirier valley. Open cider hall, double mill crossing and orchard market."""
from atelier import *
import atelier
import stairs
from woodland import fir
from garden import _spray, bed

OAK='#50723b'
FLOWER='#df6175'
FRUIT=('#e9bf4a','#cfab31','#df9944','#b4b634')

def _pear(x,y,z,r,m):
    # A pear with a short neck and a slightly tilted stalk.
    a=[(x+r*cos(i*tau/5),y+r*sin(i*tau/5),z) for i in range(5)]
    b=[(x+.37*r*cos(i*tau/5),y+.37*r*sin(i*tau/5),z+1.35*r) for i in range(5)]
    for i in range(5):
        face([a[i-1],a[i],b[i],b[i-1]],m)
        face([a[i],a[i-1],(x,y,z-.69*r)],m)
    face(b,m)
    face([(x-.115*r,y,z+r),(x+.32*r,y,z+2*r),(x+.13*r,y,z+r)],'bark')

def _tree(x,y,rng):
    u=rng.uniform
    with frame(x,y,0,u(0,tau)):
        block(0,0,.52,.52)
        h=u(3.38,4.77)
        beam((0,0,-.04),(.09,0,h*.66),.197,'bark',6,.097)
        for j in range(7):
            a=j*tau/7
            b=(.1,0,h*(.34+j*.043))
            c=(cos(a)*.87,sin(a)*.87,b[2]+.47)
            d=(cos(a)*1.29,sin(a)*1.29,c[2]+.63)
            beam(b,c,.104,'bark',4,.065)
            beam(c,d,.069,'bark',4,.031)
            for k in range(6):
                p=c if k<3 else d
                _spray(p,a+u(-1.54,1.54),u(-.41,1.23),u(-1.36,1.36),1.68,1.44,OAK)
            if j<4:
                _pear(c[0],c[1],c[2]-.173,.112,rng.choice(FRUIT))
            _spray((0,0,h*.635),a+.37,1.036,u(-1.4,1.4),1.74,2.16,OAK)
        for i in range(5):
            a=tau*i/5
            _spray((.22*cos(a),.22*sin(a),-.022),a,.38,u(-1.36,1.36),.67,.63,FLOWER)

def _rail(x,y,w,a):
    with frame(x,y,0,a):
        n=ceil(w/3.5)
        block(0,0,w,.21)
        for i in range(n+1):
            u=w*(i/n-.5)
            box(u,0,.63,.183,.19,1.306,'timber')
            cyl(u,0,1.351,.164,.148,'oak',4,.056)
        for h in (.42,.962):
            box(0,-.103,h,w,.096,.143,'oak')

def _wood(x,y,w,d,n,rng):
    for _ in range(n):
        a,b=rng.uniform(-.5,.5),rng.uniform(-.5,.5)
        fir(x+a*w,y+b*d,rng.uniform(6.1,13.48))

def _barrel(x,y):
    with frame(x,y):
        block(0,0,1.06,1.06)
        cyl(0,0,.361,.49,.68,'oak',12,.579)
        cyl(0,0,1.04,.579,.68,'oak',12,.49)
        for i in range(12):
            a=tau*i/12
            for k in (0,1):
                bar((cos(a)*.49,sin(a)*.49,.02+1.36*k),
                    (cos(a)*.58,sin(a)*.58,.7),.022,.022,'timber')
        for z in (.12,.504,.875,1.304):
            cyl(0,0,z,.596-.129*abs(z-.697),.072,'iron',12)
        cyl(0,0,1.41,.48,.069,'pine',12)

def _bin(x,y):
    with frame(x,y):
        block(0,0,1.51,1.04)
        box(0,0,.566,1.421,.921,.101,'pine')
        for s in (-1,1):
            for z in (.151,.395,.639):
                box(0,s*.506,z,1.502,.063,.21,'oak')
                box(s*.701,0,z,.09,.972,.21,'pine')
            for t in (-1,1):
                box(s*.674,t*.44,.394,.089,.078,.801,'iron')
        for i in range(6):
            for j in range(4):
                _pear(-.544+.216*i,-.319+j*.211,.68+.019*sin(i*3+j),.112,FRUIT[(i+j*3)%4])

def _millwheel():
    with frame(0,12.58,3.564):
        beam((0,-3.76,0),(0,1.42,0),.353,'timber',12)
        beam((0,.73,0),(0,1.06,0),.678,'iron',12,.545)
        beam((0,1,0),(0,1.34,0),.364,'gold',10,.217)
        for j in range(32):
            a=j*tau/32
            def p(r,i,y):
                return r*cos(a+i*tau/32),y,r*sin(a+i*tau/32)
            bar(p(3.244,0,0),p(3.742,0,0),.165,2.012,'pine')
            for y in (-.841,.841):
                bar(p(3.14,0,y),p(3.14,1,y),.338,.229,'timber')
                bar(p(3.28,0,y),p(3.28,1,y),.066,.266,'iron')
                if j%4==0:
                    bar(p(.21,0,y),p(3.11,0,y),.306,.186,'oak')
                    beam(p(3.13,0,y-.16),p(3.13,0,y+.16),.086,'gold')
        block(0,0,7.3,2.1)

def _press(x,y):
    with frame(x,y):
        block(0,0,4.65,2.52)
        for s in (-1,1):
            box(s*2,0,2.19,.373,.43,4.36,'oak')
            box(s*2,0,.37,.52,2.39,.723,'timber')
            bar((s*2,0,2.59),(s*1.037,0,3.62),.212,.21,'timber')
            for j in (-1,1):
                bar((s*2,j,0),(s*2,0,1.54),.14,.14,'timber')
        for h in (.637,3.909): box(0,0,h,4.6,.606,.485,'timber')
        cyl(0,0,.934,1.324,.22,'oak',16)
        for j in range(24):
            with frame(0,0,0,tau*j/24):
                box(1.063,0,1.61,.164,.249,1.301,'pine' if j%4==0 else 'oak')
        for h in (1.21,1.994):
            cyl(0,0,h,1.159,.116,'iron',24)
        cyl(0,0,2.287,1.04,.152,'timber',18)
        cyl(0,0,3.669,.173,2.96,'iron',9)
        for j in range(13): cyl(0,0,2.572+j*.16,.24,.079,'gold',9,.193)
        cyl(0,0,4.955,.39,.235,'oak',10)
        beam((-1.8,0,4.923),(1.8,0,4.923),.082,'iron')
        for s in (-1,1): ball(1.823*s,0,4.92,.132,.156,.156,'gold',6)

def _hall():
    group('County • Poirier cider hall')
    with frame(31,28):
        atelier.roof(0,0,22,23.8)
        box(0,0,-.058,22.1,23.54,.151,'floor')
        # Overlook beside the winding press, with the loading lane left open.
        stairs.loft(3.17,-2.1,.018,0,1.38,7.7,4.25,3.1,2.05)
        for y in (-11,-5.5,0,5.5,11):
            for s in (-1,1):
                x=s*10
                block(x,y,.893,.91)
                box(x,y,3.55,.48,.48,7.14,'timber')
                for z,w,d,m in ((.398,.87,.809,'basalt'),(.876,.713,.199,'light'),(5.98,.571,.129,'gold'),
                                (6.53,.737,.564,'oak'),(6.896,.884,.178,'gold')):
                    box(x,y,z,w,w,d,m)
                for j in (-1,1):
                    if abs(y+j*1.89)<=11:
                        beam((x,y,4.54),(x,y+2.2*j,6.974),.158,'oak',4)
                bar((x,y,4.61),(s*7.565,y,7),.259,.27,'oak')
                bar((s*11.47,y,6.831),(0,y,14.145),.499,.342,'timber')
                bar((s*6.68,y,7.297),(0,y,11.073),.247,.269,'oak')
                bar((s*5.36,y,10.81),(0,y,7.359),.197,.202,'oak')
            box(0,y,7.093,22.74,.426,.416,'timber')
            box(0,y,10.47,.346,.394,7.31,'timber')
            box(0,y,11.011,10.32,.279,.226,'oak')
            beam((0,y,7),(0,y,5.815),.041,'iron')
            lantern(0,y,5.677)
            lights.append((*atelier._world(0,y,5.38),550))
        for s in (-1,1):
            solid([(0,14.08),(s*11.68,6.704),(s*11.68,7.084),(0,14.46)],-12.1,12.1,'tile')
            box(s*11.685,0,6.941,.241,24.28,.532,'timber')
            box(s*11.68,0,7.195,.34,24.41,.143,'copper')
            for f in (-1,1):
                bar((s*11.799,f*12.13,6.995),(0,f*12.13,14.538),.296,.242,'oak')
                bar((s*11.799,f*12.18,7.178),(0,f*12.18,14.72),.122,.296,'gold')
            banner(s*8.29,-11.397,7.027,1.84,3.482)
            _press(5.78*s,-2.6)
            for y in (2.63,4.2,5.77):
                _barrel(s*7.35,y)
                _barrel(s*5.913,y)
            _barrel(s*7.22,-8.12)
            for x,y in [(4.837,-7.981),(4.837,-6.751),(7.62,-5.747)]:
                _bin(s*x,y)
            box(s*5.727,8.532,1.196,.122,.105,2.36,'oak')
            for j in range(3):
                with frame(s*5.727,8.532,.018,j*pi/3):
                    box(0,0,2.04,1.52,.146,.254,'oak')
                    for t in (-1,1):
                        beam((0,0,1.604),(t*.548,0,2.05),.053,'gold')
            block(s*5.727,8.532,1.52,1.52)
            cyl(s*5.727,8.532,1.077,.86,1.264,'pine',18,.616)
            for y in (-7.462,7.462):
                beam((s*10,y,6.741),(s*10,y,4.03),.038,'iron')
                lantern(s*10,y,3.909)
        box(0,0,14.444,.455,24.765,.434,'copper')
        for f in (-1,1):
            beam((0,f*12.003,14.4),(0,f*12.003,15.726),.059,'gold')
            flag(0,f*12.003,15.421,.902)
        # Gilded pear emblem.
        with frame(0,-11.41,9.53):
            beam((0,-.11,0),(0,.193,0),1.66,'gold',24)
            beam((0,-.17,0),(0,-.104,0),1.526,'navy',24)
            _pear(0,-.294,-.426,.746,'gold')
            solid([(0,.644),(-.87,.68),(-1.067,1.093),(-.31,1.041)],-.367,-.208,'leaf')
        _millwheel()

def _bridge(x):
    with frame(x,49):
        for j in range(45):
            box(0,(j-22)*.481,.031,4.72,.461,.119,'oak' if j%5 else 'pine')
        for s in (-1,1):
            x=s*2.31
            block(x,0,.23,21.82)
            for i in range(-5,6):
                y=i*2.115
                box(x,y,.566,.186,.208,1.26,'timber')
                cyl(x,y,1.267,.192,.186,'copper',4,.028)
                if i in (-5,5): lantern(x,y,1.594)
            for h in (.413,1.031): box(x,0,h,.181,21.56,.122,'timber')

def _pond(rng):
    group('County • Poirier mill crossing')
    box(31,49,.009,50,18,.037,'water')
    for x,w in [(9.6,7.2),(30,24.4),(51.4,9.2)]:
        block(x,49,w,18)
        for y in (40,58):
            if x==30 and y==40: continue
            box(x,y,.144,w,.48,.34,'rock')
            box(x,y,.332,w,.559,.078,'shade')
    for x in (6,56): box(x,49,.191,.429,18.12,.383,'stone')
    for x in (15.5,44.5):
        _bridge(x)
        box(x,66,-.01,4.57,14,.045,'gravel')
    for i in range(86):
        x=rng.choice((rng.uniform(7,12),rng.uniform(19,24),rng.uniform(36,40),rng.uniform(48,55)))
        y=rng.choice((41,57))+rng.uniform(-.163,.26)
        for j in range(4):
            _spray((x,y,.035),j*pi/2,rng.uniform(.84,1.5),rng.random()-.5,.22,.75,OAK)
        for j in range(2):
            u,v=x+rng.uniform(-.41,.41),y+rng.uniform(-.73,.76)
            cyl(u,v,.043,.17,.024,'hedge' if j else 'leaf',7)
    for i in range(154):
        x=rng.uniform(6.51,55.52)
        y=rng.uniform(40.437,57.539)
        if min(abs(x-15.5),abs(x-44.5))<2.42: continue
        face([(x-.64,y,.031),(x,y-.042,.031),(x+.73,y,.031),(x+.18,y+.03,.031)],'#83c3c2')

def _stall(x,y,a,m):
    with frame(x,y,0,a):
        block(0,0,4.84,2.05)
        for u in (-2.261,2.261):
            box(u,0,1.54,.119,.119,3.08,'oak')
            box(u,0,.077,.306,1.95,.164,'timber')
            ball(u,0,3.124,.098,.098,.185,'gold',6)
        box(0,0,.389,4.49,1.658,.784,'oak')
        box(0,0,.827,4.751,1.813,.193,'pine')
        for i in range(11):
            u=(i-5)*.452
            tint='linen' if i%2 else m
            for s in (-1,1):
                face([(u-.226,0,3.06),(u+.226,0,3.06),(u+.226,s*1.331,2.61),(u-.226,s*1.331,2.61)],tint)
                solid([(u-.226,2.61),(u-.226,2.49),(u,2.216),(u+.226,2.49),(u+.226,2.61)],
                      s*1.334,s*1.361,tint)
        for j in range(7):
            u=(j-3)*.607
            cyl(u,-.24,1.141,.177,.47,'tile',9,.251)
            for i in range(8):
                _spray((u,-.24,1.31),tau*i/8,.813+(i%3)*.143,i*.532,.573,.62,FLOWER)
        for s in (-1,1): lantern(s*2.212,-.153,2.21)

def _village(manor,start):
    group('County • Poirier market')
    box(-29,-33.5,-.034,48,49,.076,'plaza')
    for i,(x,y,a) in enumerate(((-17,-19,pi),(-41,-19,pi),(-17,-48,0),(-41,-48,0))):
        manor(start+i,x,y,a,7.881+i*.18,8.114)
    group('County • Poirier flowers')
    for y in (-17.1,-49.9):
        for x in (-9.7,-48.3): bed(x,y,0,1.8,5.4)
    for s in (-1,1):
        for i in range(3):
            _stall(-29+17.25*s,-33.5+i*6.15-6.15,-s*pi/2,['red','sage','navy'][i])
        _stall(-29,-33.5+11*s,0 if s>0 else pi,'ochre')
    for y in (-12,-33.5,-55):
        box(-4.54,y,-.023,1.912,4.19,.07,'gravel')
    for r,z,m in [(6.37,.016,'shade'),(6.06,.026,'marble'),(5.82,.036,'paving'),(2.61,.049,'gold')]:
        cyl(-29,-33.5,z-.022,r,.044,m,48)
    with frame(-29,-33.5):
        block(0,0,3.83,3.83)
        for z,r,h,m in ((.174,2.31,.271,'basalt'),(.379,1.92,.161,'light'),(1.178,1.573,1.446,'stone'),
                        (1.956,1.74,.226,'light'),(5.329,.542,6.85,'marble'),(8.868,.83,.369,'gold'),
                        (9.176,.991,.254,'copper')):
            cyl(0,0,z,r,h,m,12)
        _pear(0,0,10.246,1.245,'gold')
        for j in range(4):
            with frame(0,0,0,j*pi/2):
                box(0,-1.12,2.394,.155,1.66,.163,'iron')
                lantern(0,-1.714,2.677)
        for j in range(16):
            with frame(0,0,0,j*pi/8):
                face([(-.32,3,.062),(.32,3,.062),(0,5.74 if j%2 else 4.822,.062)],'light' if j%2 else 'shade')

def build(manor,start):
    rng=random.Random(12447)
    _village(manor,start)
    _pond(rng)
    _hall()
    group('County • Poirier orchards')
    for x0,y0,n in ((-32,6,9),(32,-79,9)):
        box(x0,y0+36,-.013,4.16,72,.036,'gravel')
        box(x0,y0+36,-.011,51.27,3.71,.054,'gravel')
        for s in (-1,1):
            for i in range(3):
                x=x0+s*(7.4+i*7.07)
                for j in range(n):
                    if j==4: continue
                    y=y0+j*8.06+3.825
                    _tree(x+rng.uniform(-.35,.35),y+rng.uniform(-.31,.31),rng)
            for h in (17.92,54.08): _rail(x0+s*24.3,y0+h,31.34,pi/2)
            for h in (.54,71.34): _rail(x0+s*13.17,y0+h,19.88,0)
    group('County • Poirier grove')
    box(31,9.95,-.014,7.54,12.43,.038,'gravel')
    box(31,13,-.014,36.32,3.995,.05,'gravel')
    for x in (15.5,44.5): box(x,26,-.01,4.62,26,.026,'gravel')
    for x in (8.653,53.2): _wood(x,25,2.36,18,14,rng)
    _wood(31,79.14,46,9.36,59,rng)
    _wood(-31,-72.71,47,20.51,96,rng)
    _wood(-32,82.11,44,3.622,27,rng)
    for x,y,w in ((-32,4.79,3.96),(32,-5.09,3.98),(-5.38,42,4.11),(5.794,-43,4.11)):
        box(x,y,-.011,w,2.578,.036,'gravel')
