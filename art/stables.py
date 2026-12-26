"""The palatine mews, with a ventilated hay loft and two exercise yards."""
from atelier import *
import atelier
import garden
import stairs

_bay = '#773c27'
_hide = '#853e21'
_trim = '#b47337'
_sable = '#402723'
_straw = ('#dfad53', '#c99b41', '#f3c255', '#af7734', '#e8c377')


def _loop(x, y, z, u, v, radius, mat, n=12, gap=0):
    pts = [(x + u*sin(a), y, z + v*cos(a))
           for a in [gap + i*(tau - 2*gap)/n for i in range(n+1)]]
    for p,q in zip(pts,pts[1:]):
        beam(p,q,radius,mat,5)


def _horse_badge(y, z, size):
    # Recessed escutcheon with a gilded horse bust and a forged shoe.
    with frame(0,y,z):
        for r,depth,m in [(1,.086,'gold'),(.933,.103,'navy')]:
            solid([(size*r*x,size*r*h) for x,h in
                   [(-.75,.83),(.75,.83),(.72,.02),(.57,-.48),(0,-.89),
                    (-.57,-.48),(-.72,.02)]],-depth,.0 if r==1 else -.076,m)
        profile = [(.425,-.29),(.314,-.031),(.297,.27),(.162,.491),
                   (.036,.54),(-.073,.718),(-.114,.515),(-.243,.382),
                   (-.273,.291),(-.506,.103),(-.499,-.042),(-.37,-.08),
                   (-.175,.054),(-.071,.044),(-.06,-.12),(-.198,-.338)]
        solid([(size*x,size*h) for x,h in profile],-.178,-.104,'gold')
        for k in range(4):
            dz=.504-.148*k
            dx=.08+.099*k
            solid([(size*x,size*h) for x,h in [(dx,dz),(dx+.225,dz-.077),
                  (dx+.35-.047*k,dz-.242),(dx+.22,dz-.192)]],-.149,-.12,'pine')
        ball(-size*.176,-.177,size*.284,.036*size,.024,.036*size,'iron',6)
        for s in (-1,1):
            ball(.63*size*s,-.157,.69*size,.051,.028,.051,'gold',6)
        _loop(0,-.157,-.162*size,.40*size,.464*size,.026*size,'gold',14,1.34)


def _light(x,y):
    with frame(x,y,0):
        beam((0,0,5.92),(0,0,4.22),.029,'iron',5)
        cyl(0,0,4.42,.185,.21,'gold',10,.06)
        for i in range(6):
            a=i*pi/3
            with frame(0,0,0,a):
                beam((0,0,4.31),(.73,0,3.98),.036,'iron',5)
                beam((.73,0,3.98),(.365,.632,3.98),.042,'gold',5)
                lantern(.73,0,3.81)
    lights.append((*atelier._world(x,y,3.61),1060))


def _cupola():
    with frame(0,5.7):
        for z,r,h,mat,t in [(11.67,1.8,1.65,'timber',1.75),(12.21,2.03,.28,'light',1.9),
                (12.38,1.81,.14,'gold',1.81),(13.48,1.43,2.14,'timber',1.43),
                (14.57,1.81,.3,'oak',2.06),(14.82,2.18,.19,'gold',2.18),
                (15.18,2.25,.66,'copper',1.46),(15.61,1.46,.2,'gold',1.52),
                (16.57,1.56,1.74,'copper',.52),(17.51,.53,.18,'gold',.55),
                (18.09,.55,1.03,'copper',.04)]:
            cyl(0,0,z,r,h,mat,8,t)
        for k in range(8):
            with frame(0,0,0,tau*k/8):
                cyl(1.67,0,13.47,.109,2.04,'light',6)
                cyl(1.67,0,14.32,.145,.18,'gold',6)
                beam((2.25,0,14.87),(1.45,0,15.53),.043,'gold',5)
                beam((1.53,0,15.7),(.55,0,17.48),.03,'gold',5)
                with frame(0,0,0,pi/8):
                    with sash(0,-1.39,12.46,1.04,1.91,arched=True):
                        arch(0,-1.39,12.46,1.04,1.91,.06,'glass',8)
                        for j in range(5):
                            box(0,-1.445,12.76+j*.291,1,.091,.113,'oak')
                    trim(0,-1.44,12.46,1.04,1.91,.135,.101,'light',8)
        ball(0,0,18.67,.18,.18,.18,'gold')
        flag(0,0,18.79,1.05)


def _gable(x, y, scale, badge):
    # Broad entry gable, flanked by small casement dormers.
    with frame(x, y, 6.32):
        r=scale
        z=r*.905
        solid([(-r,0),(r,0),(0,z)],0,z*1.46,'plaster')
        box(0,-.041,.111,r*2,.18,.22,'timber')
        box(0,-.074,z*.51,.13,.18,z,'timber')
        for s in (-1,1):
            bar((0,0,z),(s*(r+.29),0,-.19),.18,.39,'oak')
            bar((0,-.221,z+.06),(s*(r+.28),-.221,-.13),.088,.073,'gold')
            solid([(0,z+.17),(0,z+.034),(s*(r+.31),-.26),(s*(r+.31),-.096)],-.12,z*1.46,'slate')
            bar((0,-.036,.21),(s*.48*r,-.036,.508*z),.107,.159,'timber')
            for j in range(1,4):
                h=z*(1-j*.223)
                box(s*.223*r*j,-.04,h/2,.108,.12,h,'timber')
        beam((0,-.13,z+.162),(0,z*1.46,z+.162),.096,'copper')
        if badge:
            _horse_badge(-.269,1.42,1.25)
            flag(0,-.052,z+.17,.84)
        else:
            window(0,-.133,.14,.69,z*.636)
            cyl(0,0,z+.409,.052,.55,'gold',6,.013)


def _barn():
    group('District • Palatine Mews')
    portal(0,-1.5,0,3.8,4.25,.53,'stone',27.6,4.78)
    door('Stables','Royal Stables',0,-1.5,0,3.8,4.25,True)
    for dy in [-1.81,-1.19]:
        trim(0,dy,0,3.81,4.26,.25,.283,'light',16)
        trim(0,dy-.008,0,4.40,4.55,.213,.095,'shade',16)
    for k in range(13):
        a=k*pi/13+.009
        b=(k+1)*pi/13-.009
        solid([(r*cos(t),2.35+r*sin(t)) for r,t in [(1.914,a),(2.215,a),(2.215,b),(1.914,b)]],
              -2.02 if k!=6 else -2.12,-1.91,'light' if k%2==0 else 'shade')
    box(0,12.9,2.39,27.6,.53,4.78,'stone')
    block(0,12.9,27.6,.53)
    atelier.roof(0,5.7,28.48,15.68)
    for s in (-1,1):
        box(s*13.55,5.7,2.39,.5,13.87,4.78,'stone')
        block(s*13.55,5.7,.5,13.87)
        with frame(s*13.8,5.7,0,s*pi/2):
            solid([(-7.2,4.71),(7.2,4.71),(7.2,6.3),(0,11.96),(-7.2,6.3)],0,.41,'plaster')
            for x in (-5.11,-1.7,1.7,5.11):
                window(x,-.015,1.71,1.2,2.34)
                with frame(x,.5,0,pi):
                    trim(0,-.065,1.71,1.2,2.34,.18,.168,'oak')
                    box(0,-.11,1.65,1.72,.32,.12,'pine')
            for j in range(-4,5):
                u=j*1.56
                top=11.89-abs(u)*.775
                box(u,-.054,(top+4.75)*.5,.214,.22,top-4.75,'timber')
                if j!=4:
                    bar((u,-.03,4.8),(u+1.56,-.03,6.36),.19,.167,'timber')
            box(0,-.082,6.32,14.7,.27,.261,'timber')
            for x in (-1.38,1.38):
                window(x,-.06,7.13,1.41,2.04)
            banner(0,-.182,5.61,1.23,3.52)
            for sign in (-1,1):
                bar((0,-.191,12.16),(sign*8.13,-.191,5.97),.24,.41,'oak')
                bar((0,-.44,12.16),(sign*8.13,-.44,5.97),.078,.08,'gold')
        # The main pitched roof, continuous ashlar base and every truss.
        with frame(0,5.7,0,pi/2):
            solid([(0,12.24),(s*8.13,6.11),(s*8.13,5.88),(0,12.0)],-14.19,14.19,'tile')
        box(0,5.7+s*8.11,5.96,28.48,.246,.215,'timber')
        box(0,5.7+s*7.21,5.54,27.58,.43,1.62,'plaster')
        for z in (4.72,6.25):
            box(0,5.7+s*7.44,z,27.92,.23,.23,'timber')
        for i in range(-6,7):
            x=i*2.14
            y=5.7+s*7.47
            box(x,y,5.47,.184,.215,1.48,'timber')
            if i<6:
                bar((x,y,4.79),(x+1.06,y,6.23),.147,.164,'oak')
                bar((x+1.06,y,6.23),(x+2.14,y,4.79),.147,.164,'oak')
                box(x,y+s*.284,5.89,.16,.86,.208,'timber')
        for i in range(4):
            x=s*(4.03+2.73*i)
            for y,a in ((-1.79,0),(13.188,pi)):
                with frame(x,y,0,a):
                    window(0,0,1.68,1.14,2.18)
                    box(0,-.064,.31,2.71,.13,.55,'rock')
                    box(0,-.101,.628,2.72,.173,.097,'light')
        for x in (2.59,5.39,8.1,10.83,13.52):
            for y in (-1.81,13.211):
                box(x*s,y,2.48,.231,.252,4.53,'timber')
                box(x*s,y,.532,.41,.49,1.061,'shade')
                box(x*s,y,1.081,.445,.524,.159,'light')
                block(x*s,y,.365,.398)
        for x in (2.59,10.83):
            beam((s*x,-1.85,3.07),(s*x,-2.41,3.07),.066,'iron')
            lantern(s*x,-2.36,2.69)
        banner(s*5.39,-2.0,5.72,1.11,3.38)
        _gable(8.09*s,-2.23,1.68,False)
    _gable(0,-2.57,3.81,True)
    beam((-14.33,5.7,12.19),(14.33,5.7,12.19),.146,'copper',8)
    _cupola()


def _hay(x,y,z,rng):
    with frame(x,y,z,rng.uniform(-.036,.036)):
        box(0,0,.305,1.228,.836,.608,rng.choice(_straw))
        for s in (-1,1):
            box(.329*s,0,.306,.044,.862,.623,_sable)
        for i in range(48):
            a=rng.uniform(-.61,.52)
            b=rng.uniform(-.4,.4)
            z=rng.uniform(.0,.59)
            h=rng.uniform(.09,.234)
            if i%3:
                b=(.417+rng.random()*.012)*(-1 if i%2 else 1)
                face(((a,b,z),(a+h,b,z+.019),(a+.043,b*1.059,z+.029)),rng.choice(_straw))
            else:
                face(((a,b,.61),(a+h,b,.611),(a+.076,b+.037,.676)),rng.choice(_straw))


def _stack(x,y,rng):
    with frame(x,y):
        for u in (-.662,.662):
            for v in (-.47,.47):
                _hay(u,v,0,rng)
        _hay(-.582,.378,.62,rng)
        _hay(.651,.378,.62,rng)
        _hay(.04,.406,1.243,rng)
        block(0,0,2.59,1.82)


def _saddle(x,y,accent):
    with frame(x,y):
        box(0,0,.603,.185,.84,1.137,'oak')
        box(0,0,1.215,.32,1.18,.14,'timber')
        for s in (-1,1):
            for h in (-.32,.32):
                beam((s*.38,h,.04),(0,h,1.24),.046,'oak',6)
            # Deeply folded velvet saddle cloth with gold binding.
            for offset,col in ((0,'gold'),(.056,accent)):
                a=.133+offset
                b=.367+offset
                box(s*b,0,.879+offset,.054,.823-offset,.72-offset,col)
                box(s*a,0,1.224+offset,.465,.827-offset,.044,col)
            flap=[(-.425,1.163),(-.361,1.29),(.418,1.32),(.37,.96),(.146,.64),(-.153,.71)]
            with frame(s*.45,0,0,pi/2):
                solid(flap,-.044,.044,_hide)
                box(-.034,-s*.047,.861,.059,.05,.776,_sable)
                _loop(-.036,-s*.081,.516,.109,.116,.022,'gold',8)
                ball(-.176,-s*.087,1.134,.047,.022,.047,'gold',6)
        ball(0,0,1.34,.466,.582,.124,_bay,12)
        ball(0,.414,1.441,.407,.165,.115,_hide,10)
        ball(0,-.383,1.483,.321,.123,.129,_hide,10)
        block(0,0,.967,1.14)


def _stalls():
    group('District • Mews interior')
    box(0,5.7,.01,26.59,13.87,.041,'floor')
    box(0,5.7,.043,6.8,13.88,.021,'paving')
    for i in range(5):
        x=5.9*(i-2)
        box(x,5.7,5.84,.299,14.06,.292,'timber')
        box(x,5.7,8.92,.264,.277,5.97,'oak')
        for s in (-1,1):
            beam((x,5.7,11.879),(x,5.7+s*7.39,6.321),.208,'timber',4)
            beam((x,5.7,6.1),(x,5.7+s*4.321,8.716),.184,'oak',4)
            if i==2: continue  # Span the doorway on the lintel.
            box(x,5.7+s*6.788,2.93,.3,.3,5.84,'timber')
            block(x,5.7+s*6.788,.3,.3)
            box(x,5.7+s*6.788,.362,.457,.457,.73,'shade')
            beam((x,5.7+s*6.788,3.96),(x,5.7+s*5.044,5.819),.187,'timber',4)
    for y in (2.12,8.52): _light(0,y)
    rng=random.Random(163)
    for s in (-1,1):
        _light(8.24*s,5.34)
        for j in range(4):
            y=-.45+3.0*j
            # Open stall ends leave a gap 1.4m wide for each bay.
            box(s*8.53,y,.698,9.07,.166,1.255,'oak')
            block(s*8.53,y,9.081,.2)
            for z in (.16,1.34,1.94):
                box(s*8.53,y,z,9.212,.212,.112,'timber')
            for k in range(23):
                xx=(4.2+k*.398)*s
                cyl(xx,y,1.643,.032,.534,'iron',5)
            for xx in (4.01,8.62,13.03):
                box(xx*s,y,1.122,.221,.223,2.188,'timber')
                cyl(xx*s,y,2.221,.175,.138,'gold',8,.098)
                ball(xx*s,y,2.351,.114,.114,.118,'gold',6)
            if j==3: continue
            with frame(4*s,y+.844,0,-pi*s/2):
                box(0,0,.716,1.58,.138,1.302,'oak')
                block(0,0,1.61,.21)
                for h in (.206,1.27):
                    box(0,-.091,h,1.607,.076,.131,'timber')
                bar((-.713,-.103,.192),(.715,-.103,1.25),.139,.083,'timber')
                box(0,-.171,.756,.593,.07,.256,'gold')
                box(0,-.21,.756,.522,.022,.204,'navy')
                for k in range(j+1):
                    box(.074*(k-j/2),-.222,.756,.029,.013,.128,'gold')
                box(0,-.091,1.374,.136,.167,.198,'gold')
                _loop(0,-.166,.932,.242,.448,.029,_sable)
                _loop(.122,-.179,.702,.098,.206,.023,'gold',9)
            xx=s*9.76
            box(xx,y+1.5,.05,6.8,2.74,.019,'gravel')
            for k in range(153):
                u=xx+rng.uniform(-3.26,3.26)
                v=y+rng.uniform(.24,2.68)
                a=rng.uniform(0,tau)
                face([(u,v,.065),(u+.317*cos(a),v+.317*sin(a),.07),
                      (u-.044*sin(a),v+.044*cos(a),.079)],rng.choice(_straw))
            _hay(s*12.09,y+1.5,.065,rng)
            box(s*12.09,y+1.5,.191,1.51,1.38,.247,'timber')
            block(s*12.09,y+1.5,1.56,1.38)
        # Tack and bridle display across the back wall.
        for j,col in enumerate(('red','navy','#26635a')):
            x=s*(2.286+j*1.438)
            _saddle(x,11.379,col)
            box(x,12.338,2.392,.173,.617,.184,'timber')
            _loop(x,12.133,1.979,.369,.705,.044,_hide)
            _loop(x,12.072,2.013,.279,.556,.021,'gold')
            beam((x-.238,12.023,1.783),(x+.238,12.023,1.783),.04,'iron')
        box(s*3.81,12.453,2.511,5.241,.18,.267,'oak')
        with frame(s*1.159,12.35,0,pi):
            banner(0,0,4.69,.953,2.424)
        _stack(9.74*s,10.922,rng)
    with frame(0,12.517,0,pi):
        _horse_badge(0,3.322,1.112)
    # Hayloft above the end bays. Keep the central bridle path and stall gates clear.
    loft = 3.37
    stairs.flight(2.52,1.31,.054,0,1.54,5.49,loft-.054)
    stairs.gallery(7.5,8.65,loft,11.6,3.7)
    stairs.rail((3.29,6.8,loft),(13.22,6.8,loft))
    stairs.rail((1.7,6.8,loft),(1.7,10.5,loft))
    stairs.rail((1.7,10.5,loft),(13.22,10.5,loft))
    for x in (4.01,8.62,13.03):
        box(x,8.55,2.76,.174,.174,1.08,'oak')
        box(x,8.65,3.12,.216,3.71,.196,'timber')
    for x in (9.74,11.08,12.42):
        _hay(x,9.77,loft,rng)
    _hay(10.42,9.77,loft+.61,rng)


def _fence(x,y,a,length,n):
    with frame(x,y,0,a):
        block(0,0,length+.173,.222)
        for i in range(n+1):
            u=length*(i/n-.5)
            box(u,0,.853,.19,.188,1.69,'timber')
            box(u,0,1.572,.219,.222,.092,'iron')
            cyl(u,0,1.74,.151,.132,'copper',4,.039)
            if i<n:
                for z in (.532,.969,1.392):
                    box(u+length/(2*n),-.099,z,length/n,.09,.129,'oak')
                    beam((u,-.156,z),(u,-.123,z),.036,'gold',6)


def _trough(x,y):
    with frame(x,y):
        for s in (-1,1):
            box(0,.48*s,.472,3.43,.174,.87,'stone')
            box(s*1.669,0,.472,.183,.888,.87,'stone')
            box(0,.48*s,.911,3.56,.248,.128,'shade')
            box(s*1.669,0,.911,.247,.851,.128,'shade')
            box(s*1.181,0,.34,.244,1.332,.68,'timber')
        box(0,0,.791,3.209,.847,.027,'water')
        block(0,0,3.54,1.24)


def _yards():
    group('District • The exercise yards')
    rng=random.Random(8305)
    for s in (-1,1):
        x=s*11.584
        box(x,-8.871,.005,15.44,10.29,.051,'grass')
        box(x,-8.871,.031,13.7,8.72,.018,'gravel')
        for y in (-14.017,-3.725): _fence(x,y,0,15.44,7)
        _fence(s*19.304,-8.871,pi/2,10.292,5)
        for y in (-12.127,-5.615):
            _fence(s*3.864,y,pi/2,3.78,2)
        for y in (-10.206,-7.521):
            x0=s*3.864
            box(x0,y,1.224,.31,.31,2.478,'timber')
            cyl(x0,y,2.476,.233,.166,'gold',8)
            lantern(x0,y,2.759)
        _trough(s*7.417,-5.317)
        _stack(s*16.614,-5.621,rng)
        for i in range(3):
            x0=s*(9.31+3.031*i)
            y=-10.5+i*.124
            # Striped practice cavaletti with crossed oak standards.
            for u in (-1,1):
                for v in (-1,1):
                    bar((x0+.521*v,y+u*1.391,.047),(x0-.24*v,y+u*1.391,1.31),.138,.112,'oak')
            for k in range(8):
                v=y-1.682+k*.42
                beam((x0,v,.926),(x0,v+.421,.926),.077,'linen' if k%2 else 'red',8)
            block(x0,y,.944,3.178)
        garden.tree(s*17.44,3.12,0,1.119,0 if s>0 else 1)
        if s>0: garden.tree(s*17.44,10.51,0,1.178,2)
        garden.bed(s*17.44,6.904,0,3.768,3.29)
        box(s*3.11,-8.299,.013,.162,12.327,.023,'light')
        box(s*2.947,-8.299,.013,.157,12.327,.022,'shade')
    for j in range(5):
        with frame(0,-4.92-j*2.077,0,pi/4):
            box(0,0,.014,.917,.917,.018,'shade')
            box(0,0,.026,.759,.759,.009,'light')
            box(0,0,.033,.517,.517,.009,'rock')


def build():
    _barn()
    _stalls()
    _yards()
