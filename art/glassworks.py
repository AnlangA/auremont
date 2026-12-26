"""The Murano court. Furnace, glassblowing benches, glass market and artist gardens."""
from atelier import *
import atelier, garden
import stairs

RUBY,JADE,BLUE,SKY,PLUM,PEARL='#9d233c','#138578','#295798','#55c1cb','#813e74','#bfebdf'
GLASS=[BLUE,JADE,RUBY,PLUM,SKY,PEARL]
GOLD='gold'


def _turn(x,y,z,rows,n=8):
    prev=None
    for h,r,m in rows:
        ring=[(x+cos(tau*k/n)*r,y+sin(tau*k/n)*r,z+h) for k in range(n)]
        if prev is not None:
            for k in range(n): face([prev[k-1],prev[k],ring[k],ring[k-1]],m)
        else: face(ring[::-1],m)
        prev=ring
    face(prev,'iron' if rows[-1][1]>.1 else 'gold')


def _flask(x,y,z,i,s=1):
    m=GLASS[i%6]
    profile=[(0,.112,GOLD),(.029,.144,GOLD),(.128,.152,m),(.236,.104,m),(.30,.053,m),
             (.42,.052,m),(.429,.071,GOLD)] if i%3 else [
             (0,.132,GOLD),(.035,.17,m),(.16,.109,m),(.27,.184,m),(.375,.164,m),(.41,.19,GOLD)]
    _turn(x,y,z,[(h*s,r*s,b) for h,r,b in profile],7)
    face([(x-.08*s,y-.10*s,z+.121*s),(x-.066*s,y-.12*s,z+.123*s),
          (x-.071*s,y-.11*s,z+.217*s)],PEARL)


def _pane(x,y,z,w,h,seed):
    """Golden Venetian ogive with a small tessellated leadlight fan."""
    with frame(x,y,z):
        radius=w*.5
        rise=h-w*.72
        pts=[(-radius,0),(radius,0),(radius,rise),(radius*.89,rise+w*.20),
             (radius*.55,rise+w*.47),(0,h),(-radius*.55,rise+w*.47),
             (-radius*.89,rise+w*.2),(-radius,rise)]
        for k,(u,v) in enumerate(pts):
            a,b=pts[k-1]
            bar((u,-.094,v),(a,-.094,b),.158,.17,'light')
        box(0,-.2,-.066,w+.58,.44,.162,'shade')
        with sash(0,-.06,0,w,h,opening=rise):
            solid(pts,-.061,.025,'glass')
            for i in range(3):
                q=(i-1)*w*.31
                box(q,-.094,rise/2,w*.291,.021,rise-.11,GLASS[(seed+i)%5])
                for j in range(4):
                    a,b=q,(j+.5)*rise/4
                    face([(a-w*.14,-.116,b),(a,-.116,b-rise*.119),
                          (a+w*.14,-.116,b),(a,-.116,b+rise*.119)],GLASS[(seed+i+j+2)%6] if j!=3 else 'glow')
                if i!=2: box(q+w*.155,-.15,rise/2,.047,.149,rise,GOLD)
            box(0,-.102,rise,w,.102,.119,'light')
            for i in range(5):
                p0,p1=pts[i+2],pts[i+3]
                face([(0,-.106,rise),(p0[0]*.92,-.106,p0[1]),(p1[0]*.92,-.106,p1[1])],
                     GLASS[(seed+i+1)%6] if i%2 else GOLD)
        solid([(0,h+.354),(-.143,h+.102),(0,h-.05),(.143,h+.102)],-.173,-.08,'gold')


def _rose(x,y,z,r):
    with frame(x,y,z):
        beam((0,.06,0),(0,-.09,0),r+.213,'light',32)
        beam((0,-.09,0),(0,-.13,0),r,GOLD,32)
        with sash(0,-.16,-r*.944,1.888*r,1.888*r,round_pane=True):
            beam((0,-.132,0),(0,-.19,0),r*.944,'glass',32)
            for j in range(16):
                a=j*pi/8
                def p(d,t,k=-.22):return (r*d*cos(a+t),k,r*d*sin(a+t))
                face([p(.123,0),p(.51,-.164),p(.899,0),p(.51,.164)],GLASS[j%3])
                face([p(.32,0,-.225),p(.533,-.097,-.225),p(.73,0,-.225),p(.533,.097,-.225)],'glow' if j%2 else PEARL)
                beam(p(.238,.192),p(.954,.192),.028,GOLD,5)
            beam((0,-.20,0),(0,-.24,0),r*.235,GOLD,16)
            beam((0,-.242,0),(0,-.265,0),r*.19,RUBY,16)
            ball(0,-.279,0,r*.12,.074,r*.12,'glow',10)


def _kiln(x,y,height):
    with frame(x,y):
        _turn(0,0,0,[(0,2.5,'rock'),(.51,2.54,'rock'),(.67,2.22,'shade'),(2.74,2.17,'tile'),
                     (2.99,2.25,'iron'),(4.17,1.44,'tile'),(4.46,1.49,'rock'),(5.51,.97,'tile')],14)
        block(0,0,4.72,4.96)
        with frame(0,-2.06):
            arch(0,0,.71,2.26,1.73,.431,'iron',10)
            arch(0,-.236,.763,1.84,1.51,.089,'glow',10)
            trim(0,-.099,.714,2.24,1.71,.389,.194,'shade',10)
            box(0,-.131,.75,2.61,1.023,.142,'iron')
            for i in range(-2,3):
                cyl(.32*i,-.38,1.09,.144,.48+.321*cos(i*7),'glow',7,.013)
            for s in (-1,1):
                beam((s*.47,-.6,.86),(s*1.3,-1.77,1.66),.039,'iron')
                ball(s*.47,-.6,.87,.123,.15,.11,'glow')
            block(0,-.861,2.56,1.45)
            lights.append((*atelier._world(0,-1.12,1.7),354))
        _turn(0,0,5.42,[(0,1.031,'rock'),(height-8.4,.847,'tile'),(height-8.36,.938,'light'),
                         (height-7.92,1.084,'light'),(height-7.8,1.171,'shade'),
                         (height-6.36,1.46,'tile'),(height-6.12,1.531,'light'),
                         (height-5.85,1.307,'shade'),(height-5.72,1.362,'tile')],12)
        for k in range(6):
            c=height-10.98-k*2.61
            cyl(0,0,c,1.03,.141,'shade',12)
        for k in range(12):
            a=tau*k/12
            cyl(cos(a)*1.26,sin(a)*1.26,height-.34,.121,.62,'iron',5,.085)
        cyl(0,0,height+.324,1.63,.783,'slate',12,.277)
        ball(0,0,height+.73,.144,.171,.243,'gold')


def _hall():
    group('March • Fabbrica del Vetro')
    portal(0,-11,0,3.8,5.5,.68,'stone',27,10)
    for x,y,w,d in [(0,11,27,.68),(-13.19,0,.62,21.32),(13.19,0,.62,21.32)]:
        box(x,y,5,w,d,10,'stone')
        block(x,y,w,d)
    door('Glassworks','Venetian Glassworks',0,-11,0,3.8,5.5,True)
    atelier.roof(0,0,28,23.48)
    trim(0,-11.46,0,3.8,5.5,.62,.42,'shade',16)
    trim(0,-11.71,0,4.29,5.745,.29,.125,'light',16)
    trim(0,-10.57,0,3.8,5.5,.32,.23,'light')
    for s in (-1,1):
        box(s*7.92,-11.38,.48,11.26,.37,.93,'shade')
        box(s*7.94,-11.46,.952,11.19,.49,.154,'light')
        for x in (2.68,7.23,12.72):
            box(x*s,-11.48,4.89,.627,.63,9.71,'light')
            block(x*s,-11.38,.661,.8)
            for k in (.42,1.2,4.55,5.13,8.823,9.54):
                box(x*s,-11.5,k,.827,.82,.207,'shade')
        lantern(s*2.72,-11.943,2.97)
        for j,x in enumerate((4.12,5.76,8.764,10.422)):
            _pane(x*s,-11.38,1.477,1.273,2.88,j)
            _pane(x*s,-11.38,5.535,1.29,3.017,3-j)
        box(s*8.64,-11.384,4.952,9.749,.43,.299,'light')
        box(s*8.64,-11.55,5.165,9.727,.28,.127,'copper')
        for i in range(10):
            box(s*(4.2+i*.936),-11.55,9.228,.283,.45,.68,'stone')
        with frame(s*13.5,0,0,s*pi/2):
            for i in range(-2,3):
                _pane(i*3.91,0,2.4,2.274,5.334,i+3)
            box(0,0,.515,22.8,.493,1.013,'shade')
            box(0,0,9.711,22.856,.644,.482,'light')
        with frame(s*12.87,0,0,-s*pi/2):
            for i in range(-2,3):
                box(i*3.91,-.2,2.334,2.854,.44,.162,'shade')
    for y in (-11.54,11.55):
        box(0,y,9.71,27.61,.63,.69,'shade')
        box(0,y,9.94,27.91,.69,.245,'light')
    for s in (-1,1):
        with frame(0,s*11.37,0,pi if s>0 else 0):
            solid([(-5.68,9.83),(0,16.473),(5.68,9.83)],-.182,.068,'stone')
            for k in (-1,1):
                bar((k*6.091,-.27,9.895),(0,-.27,16.967),.39,.661,'light')
                bar((k*6.091,-.27,10.146),(0,-.27,17.241),.295,.703,'copper')
            _rose(0,-.49,10.164,3.19)
            for k in (-1,1):
                for x in (4.39,12.6):
                    with frame(k*x,-.25,9.84):
                        cyl(0,0,.847,.38,1.664,'light',8,.35)
                        cyl(0,0,2.643,.54,2.641,'copper',8,.024)
                        ball(0,0,3.92,.102,.12,.255,GOLD,7)
    with frame(0,11.48,0,pi):
        for i in (-3,-2,-1,0,1,2,3): _pane(i*3.72,0,1.81,2.1,4.51,i)
    # A stepped basilican roof with clerestory glazing.
    with frame(0,0):
        box(0,0,9.91,27.621,22.821,.229,'timber')
        for s in (-1,1):
            solid([(s*13.986,9.924),(s*13.986,10.337),(s*4.67,13.833),(s*4.67,13.267)],-11.658,11.658,'tile')
            box(3.141*s,0,11.922,.317,22.719,3.831,'ochre')
            box(s*3.927,0,13.73,1.95,23.32,.193,'copper')
            for sy in (-1,1):
                solid([(s*13.73,9.751),(s*13.73,10.24),(s*4.66,13.599),(s*2.79,13.599),(s*2.79,9.751)],
                      sy*11.278,sy*11.347,'rose')
                for k in (6,8.1,10.2):
                    with frame(s*k,sy*11.442,11.091,pi if sy>0 else 0):
                        with sash(0,0,-.514,1.028,1.028,round_pane=True):
                            beam((0,.029,0),(0,-.029,0),.514,'glass',12)
                            beam((0,-.032,0),(0,-.056,0),.307,'copper',8)
            bar((0,0,16.81),(s*6.05,0,9.974),.354,22.821,'tile')
            for j in range(-5,6):
                bar((s*13.948,j*2.15,10.379),(s*4.764,j*2.15,13.831),.073,.073,'copper')
            box(13.808*s,0,10.119,.46,23.591,.387,'copper')
        beam((0,-11.74,16.852),(0,11.74,16.852),.172,'copper',10)
        for y in (-11.42,11.42):
            cyl(0,y,17.88,.124,2.224,'iron',8,.073)
            ball(0,y,18.88,.264,.264,.524,GOLD)
    group('March • Gallery of the furnaces')
    box(0,0,.009,25.823,21.46,.046,'floor')
    # Upper display rooms face the paired street windows above the benches.
    for side in (-1,1):
        stairs.flight(10.13*side,3.4,0,pi,1.54,8.28,4.98)
        stairs.gallery(7.9*side,-7.72,4.98,9.84,5.68)
        stairs.rail((2.98*side,-10.56,4.98),(2.98*side,-4.88,4.98))
        stairs.rail((2.98*side,-4.88,4.98),(9.36*side,-4.88,4.98))
        stairs.rail((10.9*side,-4.88,4.98),(12.82*side,-4.88,4.98))
        for x in (3.17,6.4,9.11):
            box(side*x,-5.02,2.42,.24,.24,4.84,'oak')
    for x in (-1.8,1.8):
        box(x,-1.6,.036,.128,17.925,.012,'copper')
    for j in range(-2,3):
        y=j*4.385
        box(0,y,9.657,25.894,.353,.371,'oak')
        for s in (-1,1):
            bar((s*12.82,y,7.85),(s*9.7,y,9.55),.27,.23,'oak')
    _kiln(-6.44,6.783,29.522)
    _kiln(6.44,6.783,25.61)
    _kiln(0,7.83,34.36)
    for s in (-1,1):
        _bench(s*6.24,-1.69,5.644,s)
        _bench(s*7.32,-6.241,7.623,s)
        for i in range(3):
            with frame(12.131*s,i*6.52,0,-s*pi/2):
                box(0,0,1.949,4.88,.31,3.869,'oak')
                block(0,0,4.979,1.47)
                for k in range(4):
                    box(0,-.38,.5+k*.857,4.93,.78,.084,'pine')
                    for j in (-1,0,1): _flask(j*1.202,-.45,.548+k*.857,i+j+k,1.26)
                for q in (-1,1): box(q*2.42,-.321,1.989,.127,.83,3.954,'timber')
    for y in (-6.1,1.03):
        for s in (-1,1): lights.append((*atelier._world(6.13*s,y,5.68),1410))
        beam((0,y,9.861),(0,y,5.743),.054,'iron')
        for j in range(10):
            a=j*tau/10
            p=(1.65*cos(a),y+1.65*sin(a),6.21)
            beam((0,y,5.742),p,.061,'gold')
            ball(*p,.167,.167,.278,'glow')
            ball(p[0],p[1],5.814,.091,.091,.205,GLASS[j%6])


def _bench(x,y,w,k):
    with frame(x,y):
        box(0,0,.921,w,1.376,.184,'oak')
        block(0,0,w,1.464)
        for s in (-1,1):
            for t in (-1,1): box(s*(w*.5-.16),.564*t,.461,.169,.172,.873,'timber')
        for j in range(6):
            _flask((-2.5+j)*.517,0,1.021,j+k,1.457)
        for j in (-1,0,1):
            beam((-w*.5+.223+j*.15,.463,1.079),(-1.847,-.53+j*.107,1.079),.043,'iron')
            ball(-1.846,-.53+j*.107,1.079,.134,.118,.09,GLASS[j+1])


def _stall(x,y,a,m):
    """Curving striped shade held by a central ridge-pole."""
    with frame(x,y,0,a):
        for i in range(10):
            for k in (-1,1):
                u=(i-5)*.701
                prev=(0,4.58)
                for j in range(1,6):
                    q=k*j*.481
                    z=4.58-2.004*(j/5)**.651
                    face([(u,prev[0],prev[1]),(u+.701,prev[0],prev[1]),(u+.701,q,z),(u,q,z)],m if i%2 else 'linen')
                    prev=(q,z)
                face([(u,q,z),(u+.701,q,z),(u+.58,q,z-.272),
                      (u+.35,q,z-.414),(u+.12,q,z-.272)],m if i%2 else 'linen')
        for k in (-1,1):
            beam((k*3.182,0,0),(k*3.182,0,4.715),.113,'oak',8)
            ball(k*3.182,0,4.815,.151,.15,.216,GOLD)
            for v in (-1,1):
                beam((k*3.19,2.228*v,0),(k*3.19,2.228*v,2.609),.107,'oak',7)
                beam((k*3.19,2.228*v,2.56),(k*3.19,0,4.272),.078,'oak',6)
                block(k*3.19,2.224*v,.298,.294)
                lantern(k*3.17,2.445*v,2.131)
        block(0,0,6.71,2.27)
        box(0,0,.48,6.1,2.19,.948,'oak')
        box(0,0,.83,6.192,2.272,.298,m)
        box(0,0,1.011,6.24,2.34,.104,'pine')
        for j in range(-3,4):
            for s in (-1,1):
                _flask(j*.832,s*.678,1.066,j+s,1.088+.342*(j%3))
        beam((-3.658,0,4.553),(3.658,0,4.553),.071,'iron')
        for k in (-1,1):
            beam((-3.414,2.21*k,2.596),(3.414,2.21*k,2.596),.057,'timber')
        atelier.roof(0,0,6.7,4.5)


def _lamp(x,y):
    with frame(x,y):
        _turn(0,0,0,[(0,.39,'light'),(.55,.328,'stone'),(.639,.201,'copper'),(.794,.175,'gold'),
                     (1.187,.108,'iron'),(3.433,.078,'iron'),(3.522,.143,'gold'),(3.679,.106,'copper')],7)
        ball(0,0,3.684,.131,.131,.18,GOLD)
        beam((-.615,0,3.21),(.615,0,3.21),.049,'iron')
        for s in (-1,1):
            beam((0,0,3.497),(s*.58,0,3.21),.034,'copper')
            lantern(.55*s,0,2.818)
        block(0,0,.682,.68)


def _inlay(x,y,r,m):
    with frame(x,y):
        cyl(0,0,-.023,r,.054,'rock',48)
        for i in range(24):
            a=i*tau/24
            def pt(d,t):return (r*d*cos(a+t),r*d*sin(a+t),.008)
            face([pt(.251,0),pt(.74,-.103),pt(.972,0),pt(.74,.103)],m if i%2==0 else 'light')
            face([pt(.465,.13),pt(.848,.064),pt(.814,.182)],GOLD)


def _lagoon(x,y):
    """The glass cattails in the palace fountain."""
    with frame(x,y):
        _inlay(0,0,9.75,'copper')
        for r,z,w,m in [(6.214,.091,.2,'shade'),(5.942,.274,.218,'light'),(5.514,.562,.56,'stone'),
                        (5.324,.837,.136,'copper'),(5.067,.949,.121,'light'),(4.861,1.029,.123,'water')]:
            cyl(0,0,z,r,w,m,48)
        for k in range(4):block(0,0,11.67,4.44,k*pi/4)
        _turn(0,0,1.01,[(0,1.844,'stone'),(.271,1.734,'light'),(.853,1.178,'copper'),
                         (1.072,1.571,'gold'),(1.36,1.459,'copper')],16)
        for k in range(24):
            a=k*tau/24
            h=4.2+3.413*(k%4)*.427
            r=3.847-.872*(k%4)
            prev=None
            for j in range(10):
                t=j/9
                b=a+t*1.128
                d=.53+.457*sin(pi*t)+r*t**1.44
                cx,cy=d*cos(b),d*sin(b)
                z=2.35+h*t+.83*sin(pi*t)
                w=.072+.204*sin(pi*t)-.058*t
                ring=[(cx+w*cos(b+p*pi/3),cy+w*sin(b+p*pi/3),z) for p in range(6)]
                if prev:
                    for i in range(6):
                        face([prev[i-1],prev[i],ring[i],ring[i-1]],
                             PEARL if i==2 and j>4 else GOLD if j in (3,9) else GLASS[k%5])
                prev=ring
        for j in range(8):
            a=j*tau/8
            prev=(cos(a),sin(a),2.21)
            for i in range(1,11):
                t=i/10
                d=1+3.23*t
                p=(d*cos(a),d*sin(a),2.21-1.14*t+1.266*sin(pi*t))
                beam(prev,p,.042,'water',4)
                prev=p


def _arcade(x,y):
    with frame(x,y):
        for i in (-2,-1,0,1,2):
            for s in (-1,1):
                _turn(i*4.22,1.92*s,0,[(0,.557,'stone'),(.42,.521,'shade'),(.553,.432,'light'),
                          (.698,.321,'light'),(3.409,.248,'stone'),(3.554,.328,'copper'),
                          (3.849,.49,'light'),(3.96,.541,'shade')],8)
                block(i*4.22,1.92*s,.94,.94)
        for s in (-1,1):
            for i in range(-2,2):
                u=(i+.5)*4.22
                solid([(u-2.11,6.1),(u+2.11,6.1)]+[(u+1.956*cos(k*pi/12),3.826+1.956*sin(k*pi/12)) for k in range(13)],
                      s*1.71,s*2.14,'stone')
                trim(u,s*1.952,3.522,3.919,2.225,.613,.163,'light')
            box(0,s*1.91,6.116,18.208,.872,.251,'light')
        with frame(0,0,0,pi/2):
            for s in (-1,1):
                solid([(s*2.74,6.216),(s*2.74,6.506),(0,7.963),(0,7.715)],-9.13,9.13,'copper')
            for s in (-1,1):
                solid([(-2.637,6.278),(2.637,6.278),(0,7.905)],s*8.891,s*9.023,'light')
        beam((-9.192,0,7.941),(9.192,0,7.941),.113,GOLD,7)
        for s in (-1,1):flag(s*8.424,0,7.963,1.03)
        atelier.roof(0,0,18,5.32)


def _gardens():
    group('March • The glass cutters gardens')
    _lagoon(22,-29)
    _arcade(22,37)
    for x in (9,35):
        for y in (-29,25):
            box(x,y,-.064,5.041,22.232,.129,'grass')
        for y in (-36,-22,19,33):
            garden.tree(x,y,0,1.059,2)
        for y in (-29,26):
            garden.bed(x,y,0,2.983,7.439)
    for x in (17,27):
        for y in (19.18,30.411):
            garden.bed(x,y,0,6.34,2.936)
        for y in (23.293,26.281):
            _turn(x,y,0,[(0,.718,'light'),(.106,.718,'light'),(.712,.344,'stone'),
                         (.861,.66,'gold'),(1.208,.67,'stone'),(1.47,.471,'shade')],8)
            _flask(x,y,1.47,int(y+x),3.679)
            block(x,y,1.219,1.219)
    _inlay(22,24.94,4.96,'tile')
    _inlay(22,-13.51,3.694,'copper')
    group('March • Venetian glass market')
    for y in (-26,0,26):
        _stall(-13.743,y,pi/2,'copper' if y<0 else 'navy')
        _stall(-22.978,y,-pi/2,'red' if y<0 else 'sage')
    for y in (-39,39):
        box(-23.11,y,-.059,29.74,8.583,.128,'grass')
        for x in (-31,-14): garden.tree(x,y,0,1.063,0 if x==-31 else 1)
        garden.bed(-22.35,y,0,7.935,2.96)
    for s in (-1,1):
        box(s*4.75,0,-.041,.56,89.12,.091,'shade')
        box(s*4.521,0,.008,.079,89.12,.009,'light')
        for y in (-33,0,33): _lamp(s*5.211,y)


def build(manor,start):
    group('March • Murano residences')
    for j,y in enumerate((-18,0,18)):
        manor(start+j,-30,y,pi/2,8.55,8.26)
        group('March • Murano residences')
    with frame(22,2): _hall()
    _gardens()
