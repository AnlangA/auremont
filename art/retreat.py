"""Château des Mélèzes, an alpine summer retreat and its fishing lakes."""
from atelier import *
import atelier
import stairs
from woodland import fir

def _lamp(x,y,z,w):
    lights.append((*atelier._world(x,y,z),w))

def _helm(x,y,r,z,scale):
    # Swept patinated copper cupola and weather vane
    with frame(x,y,z):
        for lo,hi,r0,r1,mat in ((0,.42,1,.92,'gold'),(.42,1,.92,1.24,'copper'),
                (1,2.7,1.24,.91,'copper'),(2.7,3.24,.91,.59,'copper'),
                (3.24,4.35,.59,.25,'copper'),(4.35,4.61,.25,.32,'gold'),
                (4.61,5.2,.32,.06,'copper')):
            cyl(0,0,(lo+hi)*scale/2,r*r0,(hi-lo)*scale,mat,16,r*r1)
        for i in range(8):
            c,s=cos(i*pi/4),sin(i*pi/4)
            for a,b,u,v in [(1,2.7,1.24,.91),(2.7,3.24,.91,.59),(3.24,4.35,.59,.25)]:
                beam((c*r*u,s*r*u,a*scale),(c*r*v,s*r*v,b*scale),.054,'gold',4)
        ball(0,0,5.26*scale,.27,.27,.34,'gold',8)
        cyl(0,0,5.9*scale,.057,1.41*scale,'gold',6,.015)
        bar((-.56,0,6.07*scale),(.63,0,6.07*scale),.082,.09,'gold')
        solid([(-.58,6.07*scale),(-1,6.32*scale),(-1,5.82*scale)],-.062,.062,'gold')


def _arcade(x,y,length,n,angle,front=False):
    with frame(x,y,0,angle):
        for i in range(n+1):
            u=(i-n/2)*length/n
            if front and i in (4,5): u+=.61*(-1 if i==4 else 1)
            box(u,-.155,5.65,.53,.34,10.68,'light')
            for k in (0.39,5.83,10.73):
                box(u,-.23,k,.83,.58,.513,'shade')
                box(u,-.25,k+.31,.94,.65,.167,'light')
            if i==n or (front and i==n//2): continue
            u+=length/n*.5
            for z in (1.24,6.63):
                window(u,0,z,1.55,3.44)
                box(u,-.197,z-.13,2.24,.467,.146,'light')
                for s in (-1,1):
                    bar((u+s*1.07,-.135,z+3.39),(u,-.135,z+3.87),.137,.274,'light')
            if i%2:
                box(u,-.41,6.46,2.58,.91,.21,'shade')
                box(u,-.849,7.31,2.58,.069,.086,'gold')
                for j in range(9):
                    cyl(u+(j-4)*.307,-.834,6.91,.056,.812,'iron',5)
        for z,d,h,m in ((.3,.28,.54,'shade'),(5.86,.31,.4,'light'),(10.95,.55,.38,'light'),
                         (11.24,.61,.11,'gold'),(11.39,.76,.17,'shade')):
            if front and z<1:
                for s in (-1,1): box(s*(length/4+1.1),-.1,z,length/2-2.2,d,h,m)
            else: box(0,-.105,z,length+.66,d,h,m)


def _stag(x,y,z):
    with frame(x,y,z):
        arch(0,0,-1.1,1.41,2.31,.15,'oak')
        trim(0,-.09,-1.1,1.41,2.31,.11,.073,'gold',8)
        ball(0,-.38,-.09,.415,.526,.763,'pine')
        ball(0,-.776,-.39,.311,.389,.37,'pine')
        ball(0,-1.073,-.42,.206,.137,.17,'iron')
        for s in (-1,1):
            ball(s*.294,-.729,.123,.082,.067,.082,'iron',6)
            beam((s*.25,-.43,.3),(s*.769,-.42,.625),.167,'oak',6,.018)
            p=(s*.225,-.477,.419)
            for a,b in [(0.347,.961),(.912,1.32),(1.24,1.87),(1.32,2.34)]:
                q=(a*s,-.41,b)
                beam(p,q,.059,'light',5,.043)
                beam(p,(p[0]-s*.02,-.568,p[2]+.63),.053,'light',5,.006)
                p=q


def _stove():
    box(0,0,3.1,4.9,1.1,6.2,'rock')
    arch(0,-.551,.18,2.59,2.51,.094,'iron')
    trim(0,-.68,.18,2.59,2.51,.412,.242,'light')
    for s in (-1,1):
        cyl(s*2,-.7,1.36,.215,2.7,'marble',10)
        box(s*2,-.7,2.76,.6,.58,.25,'light')
    for z,h,w,m in ((.163,.354,5,'basalt'),(2.985,.185,5.4,'gold'),(3.174,.177,5.2,'light')):
        box(0,-.6,z,w,1.2,h,m)
    for i in range(-5,6):
        x=i*.174
        beam((x,-.77,.37),(x+.09,-.8,1.18+.354*cos(12*i)) ,.131,'glow',6,.007)
        cyl(x,-1.07,.63,.028,.65,'iron',4)
    _lamp(0,-1.66,1.03,280)
    for x in (-1.8,1.8): lantern(x,-.823,3.648)
    _stag(0,-.693,4.44)
    block(0,-.51,5.27,1.44)


def _chair(x,y,a):
    with frame(x,y,0,a):
        box(0,0,.49,.816,.761,.146,'oak')
        box(0,0,.617,.761,.73,.128,'red')
        box(0,.345,1.01,.815,.104,1.01,'oak')
        arch(0,.276,.792,.67,.669,.037,'red',6)
        for s in (-1,1):
            for t in (-1,1):
                box(s*.321,t*.311,.223,.094,.086,.47,'timber')
            ball(s*.347,.347,1.55,.065,.065,.111,'gold',6)
        block(0,0,.77,.761)


def _dining():
    box(0,0,.068,4.9,10.98,.035,'red')
    for s in (-1,1):
        box(s*2.294,0,.092,.075,10.5,.012,'gold')
        box(0,s*5.24,.092,4.65,.075,.012,'gold')
        for y in (-3.3,3.3):
            cyl(s*.87,y,.564,.121,.935,'timber',6,.216)
    block(0,0,2.36,8.12)
    box(0,0,1.086,2.38,8.19,.175,'oak')
    box(0,0,1.181,.651,8.14,.026,'linen')
    for i in range(5):
        y=(i-2)*1.58
        for s in (-1,1):
            _chair(1.65*s,y,-s*pi/2)
            cyl(s*.785,y,1.196,.289,.04,'gold',12)
            cyl(s*.785,y,1.225,.248,.032,'linen',12)
            cyl(s*.613,y+.413,1.283,.038,.201,'gold',6)
            cyl(s*.613,y+.413,1.415,.048,.151,'copper',7,.118)
        cyl(0,y,1.256,.15,.138,'gold',8,.076)
        cyl(0,y,1.534,.061,.556,'linen',6)
        ball(0,y,1.874,.042,.042,.105,'glow',6)


def _hall():
    group('County • Mélèzes / Salle des Cerfs')
    box(0,10,.001,39.53,19.36,.076,'marble')
    # Leave a full stairwell through the oak joists up to the dormitory.
    opening = (8.08, 12.13, 2.22, 5.32)
    stairs.slab(0,10,8.075,39.55,19.56,*opening,'floor',.25)
    stairs.well(opening, 8.075, 12.31)
    with frame(0,10,8.075):
        box(0,0,.016,4.2,18.02,.031,'red')
        for s in (-1,1):
            box(s*1.94,0,.04,.084,17.99,.017,'gold')
            _lamp(s*10,0,2.58,866)
            for y in (-5,0,5):
                with frame(s*15.39,y,0,-s*pi/2):
                    box(0,0,.29,2.19,3.39,.52,'oak')
                    box(0,0,.63,2.11,3.28,.21,'linen')
                    box(0,-.48,.775,2.17,2.32,.16,'navy')
                    box(0,1.14,.82,1.62,.72,.23,'linen')
                    box(0,1.61,.69,2.24,.16,1.34,'timber')
    box(0,9.54,.05,4.15,18.18,.019,'red')
    for s in (-1,1):
        box(s*1.93,9.54,.066,.081,18.1,.011,'gold')
        for y in (2.1,6,10,14,17.88):
            x=s*5.93
            cyl(x,y,3.91,.337,7.8,'stone',12,.279)
            block(x,y,.779,.779)
            for z,m in ((.31,'timber'),(.6,'gold'),(7.24,'gold'),(7.54,'light')):
                cyl(x,y,z,.487,.253,m,12)
        with frame(s*12.58,10): _dining()
        with frame(s*12.58,19.22): _stove()
        for j in range(5):
            y=j*3.69+2.6
            with frame(s*19.65,y,0,-s*pi/2):
                box(0,-.089,1,3.56,.22,1.9,'oak')
                box(0,-.246,1.95,3.49,.19,.16,'gold')
                window(0,-.03,2.3,2.15,4.15)
                for k in (-1,1):
                    cyl(k*1.32,-.254,4.41,.224,5.11,'red',8,.334)
                    cyl(k*1.32,-.254,3.32,.292,.137,'gold',8)
        for y in (6,14):
            _lamp(s*11,y,4.96,1850)
        for x in (3.84,8.81,16.72):
            banner(s*x,19.505,6.7,1.46,4.4)
        with frame(s*3.8,19.39): _stag(0,-.18,2.98)
    for j in range(6):
        y=1.1+j*3.55
        stairs.slab(0,y,7.8525,39.59,.445,*opening,'oak',.325)
        stairs.slab(0,y,7.541,39.59,.269,*opening,'gold',.062)
    for y in (5,13):
        cyl(0,y,6.94,.049,1.8,'iron',6)
        for i in range(12):
            a=i*pi/6
            p=(1.465*cos(a),y+1.465*sin(a),5.691)
            q=(1.465*cos(a+pi/6),y+1.465*sin(a+pi/6),5.691)
            beam(p,q,.058,'gold',6)
            if i%3==0: beam((0,y,6.4),p,.041,'gold',5)
            cyl(p[0],p[1],5.89,.085,.468,'linen',6)
            ball(p[0],p[1],6.208,.058,.058,.118,'glow',6)
        _lamp(0,y,5.06,1900)
    with frame(0,19.42):
        box(0,-.25,2.7,4.81,.44,5.3,'oak')
        box(0,-.495,2.69,4.49,.097,5.17,'gold')
        box(0,-.581,2.69,4.23,.093,4.97,'navy')
        _stag(0,-.673,2.39)
        block(0,-.29,4.88,.87)
    _lamp(0,17.4,4.43,745)


def _lodge():
    group('County • Mélèzes / Façade')
    portal(0,0,0,4.2,5.4,.58,'ochre',40,11.3)
    door('Retreat','Château des Mélèzes',0,0,0,4.2,5.4,True)
    trim(0,-.37,0,4.2,5.4,.41,.233,'light',16)
    for x,y,w,d in [(0,20,40,.57),(-20,10,.565,20),(20,10,.565,20)]:
        box(x,y,5.65,w,d,11.3,'ochre')
        block(x,y,w,d)
    atelier.roof(0,10,40.6,20.7)
    _arcade(0,-.29,40,9,0,True)
    _arcade(0,20.29,40,9,pi)
    for s in (-1,1):
        _arcade(20.29*s,10,20,5,s*pi/2)
        for x in (2.78,5.04):
            cyl(s*x,-.924,5.6,.348,11.2,'marble',12,.277)
            for z,h,r,m in ((.47,.94,.51,'stone'),(1.02,.22,.43,'gold'),(5.71,.167,.39,'gold'),(10.62,.61,.503,'light')):
                cyl(s*x,-.924,z,r,h,m,12)
            block(s*x,-.924,.786,.826)
        lantern(s*3.88,-.9,3.36)
        banner(s*3.88,-.994,10.3,1.54,3.84)
    # Broken pediment and sweeping mansard.
    for s in (-1,1):
        solid([(s*6.6,11.42),(0,15.84),(0,11.42)],-1.18,.63,'light')
        bar((s*6.67,-1.13,11.59),(0,-1.13,15.99),.338,.641,'gold')
        bar((s*6.58,-1.13,11.92),(0,-1.13,16.32),.392,.815,'light')
    _stag(0,-1.38,12.86)
    box(0,-.27,11.28,13.36,2.57,.52,'light')
    box(0,10,11.51,41.82,21.94,.284,'timber')
    low=[(-20.9,-.99),(20.9,-.99),(20.9,20.99),(-20.9,20.99)]
    z0=11.63
    for w,d,z1,m in [(19.16,8.6,15.81,'slate'),(19,8.4,15.99,'gold'),(16.56,4.92,17.33,'blue')]:
        high=[(-w,10-d),(w,10-d),(w,10+d),(-w,10+d)]
        for i in range(4):
            face([(*low[i-1],z0),(*low[i],z0),(*high[i],z1),(*high[i-1],z1)],m)
        low,z0=high,z1
    box(0,10,17.33,33.38,10.13,.27,'copper')
    for s in (-1,1):
        for y in (1.1,18.9):
            cyl(s*18.83,y,13.51,2.339,4.4,'stone',16)
            for j in range(8):
                with frame(s*18.83,y,0,pi*j/4):
                    window(0,-2.32,12.24,.746,2.1)
            _helm(s*18.83,y,2.69,15.61,1.41)
    cyl(0,10,17.46,6.37,3.26,'stone',20)
    for j in range(12):
        with frame(0,10,0,j*pi/6):
            window(0,-6.33,16.62,1.34,2.31)
    _helm(0,10,6.49,19.17,2.36)
    _hall()


def _pond(x,y,rx,ry,rng):
    with frame(x,y):
        # A narrow stone shelf and variable reeds break up the shoreline.
        rings=[]
        for k,z in ((1.095,.018),(1,.026),(.91,.034)):
            rings.append([(rx*k*cos(i*pi/30),ry*k*sin(i*pi/30),z) for i in range(60)])
        for i in range(60):
            for j,m in enumerate(('gravel','#609893')):
                face([rings[j][i-1],rings[j][i],rings[j+1][i],rings[j+1][i-1]],m)
            if i%2==0:
                u,v,_=rings[1][i]
                r=rng.uniform(.21,.64)
                ball(u,v,.14,1.39*r,r,r*.75,'rock',6)
            if i%3==0:
                for j in range(5):
                    u,v,_=rings[2][i]
                    a=rng.uniform(-.81,.81)
                    h=rng.uniform(.27,1.43)
                    face([(u+a-.12,v,.03),(u+a+.12,v,.03),(u+.14+a,v+.09,h)],'leaf')
        face(rings[2],'water')
        for i in range(-9,10):
            a=i*.101
            block(0,ry*a,rx*2*sqrt(1-a*a),ry*.104)
        for i in range(7):
            u=rx*rng.uniform(-.66,.66)
            v=ry*rng.uniform(-.5,.5)
            for j in range(4):
                cyl(u+.57*cos(j*2.16),v+.57*sin(j*2.16),.047,.291,.036,'leaf',8)
            for j in range(5):
                a=j*tau/5
                face([(u,v,.06),(u+.28*cos(a),v+.28*sin(a),.12),(u+.24*cos(a+.92),v+.24*sin(a+.92),.239)],'linen')


def _path(nodes,w,m,z):
    for (x,y),(u,v) in zip(nodes,nodes[1:]):
        a=atan2(v-y,u-x)
        box((x+u)/2,(y+v)/2,z-.057,hypot(u-x,v-y)+.25,w,.114,m,a)
    for x,y in nodes[1:-1]:
        cyl(x,y,z-.054,w*.51,.11,m,10)


def _dry_brook(rng):
    nodes=[(14+i*5.16,-32.3+5.24*sin(.456*i)+2.65*cos(i*.732)) for i in range(28)]
    _path(nodes,4.31,'gravel',.005)
    for x,y in nodes:
        for j in range(8):
            a=rng.uniform(-1.93,1.93)
            r=rng.uniform(.17,.728)
            ball(x+a,y+rng.uniform(-1.64,1.64),.032,r,.81*r,.27*r,rng.choice(['basalt','shade','rock']),5)


def _seats(x,y,a):
    with frame(x,y,0,a):
        for s in (-1,1):
            box(s*1.12,0,.24,.24,.66,.5,'shade')
            box(s*1.12,.261,.739,.123,.134,.74,'iron')
        for z in (.731,.954): box(0,.261,z,2.716,.11,.17,'oak')
        for i in (-1,0,1): box(0,.196*i,.499,2.74,.178,.088,'oak')
        block(0,0,2.64,.655)


def build(manor,start):
    rng=random.Random(9237)
    group('County • Mélèzes / Estate')
    with frame(65,15):
        _lodge()
    group('County • Mélèzes / Fishing lakes')
    lakes=((-145,24,32,12),(-67,30,20,10),(175,-29,26,11),(152,24,15,8))
    for p in lakes: _pond(*p,rng)
    _dry_brook(rng)
    group('County • Mélèzes / Alpine walks')
    box(65,10.08,-.053,49.42,12.61,.114,'plaza')
    for s in (-1,1):
        for j in range(4):
            with frame(65+(8.7+4.44*j)*s,8):
                cyl(0,0,.324,.841,.667,'light',8,.659)
                cyl(0,0,1.097,.043,.94,'gold',8)
                lantern(0,0,1.652)
                block(0,0,1.366,1.366)
        with frame(65+s*33.8,24):
            box(0,0,-.064,15.71,29.11,.146,'gravel')
            for u in (-1,1):
                for v in (-1,1):
                    box(3.59*u,6.94*v,.11,5.33,11.16,.24,'light')
                    box(3.59*u,6.94*v,.319,5.08,10.94,.41,'hedge')
                    for i in range(7):
                        box(3.59*u,6.94*v+(i-3)*1.354,.562,4.33,.196,.107,'flower' if i%2 else 'linen')
                    block(3.59*u,6.94*v,5.27,11.07)
            _seats(0,12.74,0)
    west=[(-220,-37),(-195,-28),(-174,-35),(-143,-30),(-98,-36),(-59,-31),(-34,-17),(-13,-14)]
    east=[(14,33),(32,43),(108,43),(126,33),(155,39),(182,29),(211,36),(222,18)]
    for way in (west,east):
        _path(way,3.91,'gravel',.006)
        for x,y in way[1:-1]: _seats(x,y+3.06,0)
    for x,y,r,h in lakes:
        _seats(x-r-4,y,pi/2)
        _seats(x+r+4,y,-pi/2)
    for i,x in enumerate((-151,-123,-88,-64)):
        box(x,-8.464,-.065,4.65,10.62,.151,'gravel')
        manor(start+i,x,-13.65,pi,8.48,8.24)
        group('County • Mélèzes / Village '+str(i+1))
        for s in (-1,1):
            lantern(x+5.61*s,-11.31,1.87)
            cyl(x+5.61*s,-11.31,.871,.11,1.742,'iron',7)
            block(x+5.61*s,-11.31,.26,.26)
    # Tree stands frame the chalet; keep the public axes, paths and porches clear.
    def close_to_trail(x,y):
        for way in (west,east):
            for (p,q),(u,v) in zip(way,way[1:]):
                if p-3<=x<=u+3:
                    t=min(1,max(0,((x-p)*(u-p)+(y-q)*(v-q))/((u-p)**2+(v-q)**2)))
                    if hypot(x-p-(u-p)*t,y-q-(v-q)*t)<4.16:return True
        return False
    for i in range(6):
        group('County • Mélèzes / Wood '+str(i+1))
        placed={}
        for _ in range(3100):
            x=rng.uniform(-227+i*75.6,-227+(i+1)*75.6)
            y=rng.uniform(-46.4,46.4)
            if abs(x)<8 or abs(y)<8 or y<0 and abs(x+110)<6:continue
            if (x>18 and x<111 and y>0) or (-161<x<-53 and -25<y<0):continue
            if x>0 and y<0 and (y> -24 or (x<154 and -41<y< -21)):continue
            if x<0 and y>0 and abs(x+145)<48 and y<8:continue
            if any(((x-u)/(r+5.7))**2+((y-v)/(h+4))**2<1 for u,v,r,h in lakes):continue
            if close_to_trail(x,y):continue
            k=(int(x//3.55),int(y//3.55))
            if k in placed:continue
            if min((hypot(x-u,y-v) for u,v in placed.values()),default=10.)<2.771:continue
            placed[k]=(x,y)
            fir(x,y,rng.uniform(6.25,16.83))
            if len(placed)>=125:break
