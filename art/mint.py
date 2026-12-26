"""The Ducal Zecca. A Venetian counting hall and its two-storeyed marble loggia."""
from atelier import *
import atelier
import stairs

IVORY = 'light'
PORPHYRY = '#883e36'
MALACHITE = '#305351'


def _gothic(x, y, z, w, h, t, m=IVORY, filled=False):
    """Paired ogees with the same impost line as the upper loggia."""
    r = w / 2
    base = z+h-1.08*r
    def edge(k):
        return [(x + a*k, base+b*k) for a,b in
                [(-1,0),(-.93,.33),(-.77,.57),(-.42,.79),(0,1.08),
                 (.42,.79),(.77,.57),(.93,.33),(1,0)]]
    if filled:
        with sash(x,y,z,w,h,opening=base-z):
            solid([(x-r,z),*edge(r),(x+r,z)],y-.02,y+.04,'glass')
            box(x,y-.076,z+(base-z)/2,w*.048,.08,base-z,'gold')
            box(x,y-.077,z+(base-z)*.61,w,.073,.072,'gold')
    solid([(x-r-t,z),*edge(r+t),(x+r+t,z),(x+r,z),
           *reversed(edge(r)),(x-r,z)],y-.14,y+.10,m)


def _oculus(x,y,z,r,coin=False):
    def octo(a,dep,m,k=16):
        face([(x+a*cos(j*tau/k),y-dep,z+a*sin(j*tau/k)) for j in range(k)],m)
    octo(r,0,'gold' if coin else IVORY)
    octo(.834*r,.015,PORPHYRY if coin else 'navy')
    for k in range(4):
        t=pi*k/2
        a,b=x+r*.3925*cos(t),z+r*.3925*sin(t)
        face([(a+r*.325*cos(j*tau/8),y-.026,b+r*.325*sin(j*tau/8))
              for j in range(8)],'gold' if coin else 'copper')
    octo(.242*r,.034,'gold' if coin else IVORY,8)


def _column(x,y,z,h,r,collide=False):
    box(x,y,z+h*.041,r*3.22,r*3.22,h*.082,'shade')
    cyl(x,y,z+h*.134,r*1.4,h*.105,'light',8,r*1.14)
    cyl(x,y,z+h*.503,r,h*.652,IVORY,12,r*.87)
    for k in (.182,.825):
        cyl(x,y,z+h*k,r*1.12,h*.025,'gold',10)
    cyl(x,y,z+h*.894,r*.97,h*.115,'copper',8,r*1.61)
    box(x,y,z+h*.972,r*3.41,r*3.41,h*.056,'light')
    if collide:
        block(x,y,r*3.16,r*3.16)


def _loggia():
    group("District • Zecca • Marble loggia")
    # Seven lower bays, fourteen smaller arches in the upper register.
    y=-11.72
    span=4.5
    for j in range(8):
        x=(j-3.5)*span
        _column(x,y,0,3.65,.332,True)
        for s in (-1,1):
            box(x+s*.24,y-.32,3.26,.092,.19,.38,'gold',.13*s)
    for j in range(-3,4):
        x=j*span
        trim(x,y,3.49,3.79,2.14,.56,.34,'stone',12)
        trim(x,y-.29,3.48,3.73,2.12,.128,.115,IVORY,10)
        # Triangular haunch on either side of the arch intrados.
        for s in (-1,1):
            solid([(x+s*a,z) for a,z in [(2.25,3.63),(1.888,4.83),(.97,5.615),
                    (.19,5.91),(2.25,5.91)]],y-.195,y+.22,'stone')
        box(x,y-.36,5.756,.37,.243,.48,'gold')
        if abs(j)%2==1:
            beam((x,y,4.86),(x,y,5.57),.035,'iron')
            lantern(x,y,4.54)
    for z,h,m,d in [(5.93,.24,'shade',.91),(6.14,.25,IVORY,4.58),
                    (6.32,.099,'gold',.97),(7.14,.15,IVORY,.75)]:
        box(0,y+(1.83 if d>3 else 0),z,32.68,d,h,m)
    for j in range(15):
        x=(j-7)*2.25
        _column(x,y,6.23,2.25,.15)
        if j==14: break
        u=x+1.125
        _gothic(u,y-.085,8.345,1.978,1.328,.168)
        box(u,y,9.974,2.25,.45,1.067,'rose')
        _oculus(u,y-.251,9.985,.512)
        for i in range(5):
            cyl(x+.334+i*.394,y,6.75,.071,.717,IVORY,6,.095)
    for j in (-1,1):
        box(j*15.87,y+1.93,8.33,.46,3.94,4.19,'stone')
        box(j*15.87,y+1.93,5.75,.44,3.94,.37,'light')
        banner(j*14.65,y-.41,9.57,1.18,2.81)
    for z,m in [(10.433,'shade'),(10.627,'light'),(10.791,'gold')]:
        box(0,y+1.93,z,32.48,4.54,.145,m)
    for j in range(-4,5):
        x=j*3.58
        window(x,-8.185,6.59,1.35,2.98)


def _outer():
    group("District • Zecca • Treasury")
    portal(0,-7.8,0,3.6,4.85,.72,'stone',32,5.91)
    # Paired passages from the accounting galleries into the existing loggia.
    for lo,hi in ((-16,-9.88),(-8.02,8.02),(9.88,16)):
        box((lo+hi)/2,-7.8,11.705,hi-lo,.72,11.59,'stone')
    for s in (-1,1):
        box(s*8.95,-7.8,13.37,1.86,.72,8.26,'stone')
        box(s*8.95,-7.8,6.0875,1.86,.72,.355,'stone')
        stairs.flight(s*8.95,-6.78,5.91,pi,1.74,.66,.355,'light',rails=())
    door('Mint','Royal Mint',0,-7.8,0,3.6,4.85,True)
    trim(0,-8.17,0,3.6,4.85,.345,.37,'light')
    trim(0,-8.338,.007,3.69,4.895,.096,.089,'gold')
    atelier.roof(0,-.34,32.6,23.9)
    for s in (-1,1):
        box(s*15.675,1.515,8.75,.65,17.91,17.5,'stone')
        block(s*15.675,1.515,.65,17.91)
        for j in range(3):
            x=s*(4.53+j*4.51)
            window(x,-8.163,1.19,2.13,3.36)
            for i in (-1,0,1):
                box(x+i*.472,-8.298,2.642,.029,.057,2.87,'iron')
        for x in (2.69,7.28,11.69):
            box(s*x,-8.235,2.78,.55,.376,5.56,'shade')
            for z in (.425,5.21): box(s*x,-8.32,z,.697,.46,.32,'light')
    box(0,10.827,8.75,32,.71,17.5,'stone')
    block(0,10.827,32,.71)
    for side in (-1,1):
        with frame(16*side,1.5,0,side*pi/2):
            for i in (-2,-1,0,1,2):
                x=i*3.803
                window(x,0,1.49,1.84,3.55)
                _gothic(x,-.066,7.04,1.77,2.765,.175,filled=True)
                window(x,0,12.55,1.916,3.14)
            for i in (-2,-1,0,1,2,3):
                x=(i-.5)*3.803
                box(x,-.076,8.64,.531,.292,17.24,'shade')
            for z,d,h in [(1,.49,.25),(5.94,.523,.55),(10.63,.787,.39)]:
                box(0,-.123,z,19.62,d,h,'light')
    with frame(0,11.181,0,pi):
        for i in range(-3,4):
            x=i*4.472
            for z in (1.62,7.031,12.29):
                _gothic(x,-.065,z,1.804,3.498,.223,filled=True)
        for z in (1.07,5.93,10.68,16.39):
            box(0,-.153,z,32.48,.51,.36,IVORY)
    _loggia()
    _ducal_crest()


def _ducal_crest():
    group('District • Zecca • Ducal screen')
    box(0,-10.1,14.084,32.24,3.781,6.55,'rose')
    # Rhombic polychrome marble revetment over the loggia.
    for i in range(-23,24):
        for j in range(4):
            x=i*.68
            z=11.28+j*1.51+(i%2)*.754
            if z>16.72:continue
            face([(x+.646,-12.001,z),(x,-12.001,z+.733),
                  (x-.646,-12.001,z),(x,-12.001,z-.733)],
                 'plaster' if (i+2*j)%4 else PORPHYRY)
    for j in (-3,-2,-1,1,2,3):
        u=j*4.517
        for s in (-1,1):
            _gothic(u+s*.656,-12.12,11.863,1.157,2.969,.139,filled=True)
        _gothic(u,-12.08,11.77,2.89,4.273,.137)
        box(u,-12.149,11.708,3.168,.556,.17,'light')
        _oculus(u,-12.21,15.166,.472,True)
    for x in (-2.227,2.227):
        _column(x,-12.269,11.184,4.886,.178)
    solid([(-2.38,15.893),(0,17.842),(2.38,15.893)],-12.15,-11.277,'light')
    _oculus(0,-12.291,13.823,1.914,True)
    for s in (-1,1):
        bar((0,-12.302,17.759),(s*2.47,-12.302,15.803),.258,.294,'gold')
    for i in range(64):
        box((i-31.5)*.507,-12.121,16.932,.244,.541,.317,IVORY)
    for z,w,d,h,m in [(17.08,32.61,23.61,.288,'shade'),
                     (17.31,33.026,23.87,.235,'gold'),(17.54,33.36,24,.34,'light')]:
        box(0,-.472,z,w,d,h,m)
    # Terracotta hipped roof with a narrow copper ridge.
    for s in (-1,1):
        face([(-16.49,11.82*s-.5,17.692),(16.49,11.82*s-.5,17.692),
              (8.79,-.5,22.01),(-8.79,-.5,22.01)],'tile')
        face([(16.49*s,-12.32,17.692),(16.49*s,11.32,17.692),(8.79*s,-.5,22.01)],'tile')
        for t in (-1,1):
            beam((s*16.49,t*11.82-.5,17.712),(s*8.79,-.5,22.01),.098,'copper')
            x,y=s*13.84,t*8-.5
            cyl(x,y,20.21,.598,4.79,'stone',8)
            cyl(x,y,22.26,.921,.734,'light',8,.585)
            cyl(x,y,22.9,.477,.644,'copper',8,.79)
            cyl(x,y,23.241,.868,.127,'gold',8)
            cyl(x,y,23.31,.735,.024,'iron',8)
    for i in range(-19,20):
        x=i*.84
        solid([(x-.28,17.65),(x-.346,18.321),(x,18.062),
               (x+.346,18.321),(x+.28,17.65)],-12.358,-12.061,'light')
    beam((-8.8,-.5,22.044),(8.8,-.5,22.044),.184,'copper',8)
    for x in (-8.79,8.79):
        cyl(x,-.5,22.517,.232,1.17,'gold',8,.146)
        flag(x,-.5,23.1,1.471)
    # Octagonal octroi lantern.
    cyl(0,-.5,22.,2.24,3.26,'stone',8)
    for i in range(8):
        with frame(0,-.5,0,(i+.5)*pi/4):
            arch(0,-2.083,21.92,.83,1.35,.097,'glass',6)
            trim(0,-2.122,21.92,.83,1.35,.152,.143,IVORY,6)
            box(0,-2.159,22.59,.086,.069,1.324,'gold')
    for z,r,H,t,m in [(23.727,2.49,.314,2.52,'gold'),(24.104,2.799,.51,2.42,'copper'),
                   (25.205,2.42,1.692,1.748,'copper'),(26.433,1.748,.765,.587,'copper'),
                   (26.908,.68,.192,.71,'gold'),(27.81,.273,1.86,.017,'gold')]:
        cyl(0,-.5,z,r,H,m,8,t)
    ball(0,-.5,27.68,.303,.303,.332,'gold')


def _vault():
    group("District • Zecca • Hall of balances")
    box(0,1.517,.003,30.73,17.915,.022,'shade')
    for i in range(-13,14):
        for j in range(-7,8):
            x,y=1.121*i,1.137*j+1.516
            if i%5==0 or (i+j)%2==0:
                box(x,y,.017,1.09,1.103,.012,'light' if (i+j)%2 else 'stone')
    for s in (-1,1):
        box(s*3.18,1.515,.03,.164,17.91,.015,'gold')
        box(s*3.38,1.515,.026,.217,17.91,.015,PORPHYRY)
        # The coin presses leave a narrow aisle against each outside wall.
        stairs.flight(14.29*s,-4.36,.023,0,1.52,10.36,5.887,'light')
        stairs.slab(10.86*s,1.51,5.91,9.22,17.9,14.29*s,3.5,1.66,5,'timber',.212)
        for x in (13.46,15.12):
            stairs.rail((x*s,1,5.91),(x*s,6,5.91))
        stairs.rail((13.46*s,1,5.91),(15.12*s,1,5.91))
        # A second flight returns toward the upper register of gothic windows.
        stairs.flight(8.36*s,7.46,5.91,pi,1.68,9.26,5.34,'light')
        stairs.gallery(11.05*s,-4.62,11.25,8.6,5.64,'marble')
        stairs.rail((6.75*s,-7.44,11.25),(6.75*s,-1.8,11.25))
        stairs.rail((6.75*s,-1.8,11.25),(7.52*s,-1.8,11.25))
        stairs.rail((9.2*s,-1.8,11.25),(15.35*s,-1.8,11.25))
        for y in (-6.3,-2.32):
            _column(7.04*s,y,5.91,5.19,.19)
        for z in (8.94,14.28):
            lights.append((*atelier._world(11.2*s,-3.65,z),760))
        for j in range(5):
            y=-6.64+j*4.049
            if 1 < y < 6:
                box(9.975*s,y,5.493,6.97,.36,.42,'oak')
            else:
                box(10.93*s,y,5.493,8.88,.36,.42,'oak')
            _column(6.42*s,y,0,5.98,.368,True)
            with frame(s*15.34,1.5+(j-2)*3.803,0,-s*pi/2):
                trim(0,0,1.49,1.84,3.55,.21,.18,'shade')
            if j in (1,3):
                banner(s*6.421,y-.58,5.38,1.102,2.359)
    # Polychrome opus sectile: a compass rose gives the gilded vault its axis.
    with frame(0,1.517):
        for r,z,m in [(2.884,.028,'gold'),(2.743,.031,MALACHITE),(2.28,.034,'light'),
                      (2.114,.037,PORPHYRY),(.438,.045,'gold')]:
            face([(r*cos(k*tau/48),r*sin(k*tau/48),z) for k in range(48)],m)
        for i in range(16):
            with frame(0,0,0,tau*i/16):
                l=2.012 if i%2==0 else 1.327
                for s in (-1,1):
                    face([(0,0,.041),(.719,s*.145,.041),(l,0,.041)],'light' if s==1 else 'gold')
                for dy in (-.211,.211): box(2.493,dy,.035,.183,.184,.007,IVORY,pi/4)
    for j in range(-3,4):
        _gothic(4.472*j,10.434,1.62,1.804,3.498,.111)
    # A coffered vault, each bay ribbed with brass leaf.
    for i in range(24):
        a,b=i*pi/24,(i+1)*pi/24
        def p(u,r): return r*cos(u),5.68+r*sin(u)
        x,z=p(a,6.5)
        X,Z=p(b,6.5)
        face([(x,-7.442,z),(X,-7.442,Z),(X,10.473,Z),(x,10.473,z)],'navy' if i%3 else MALACHITE)
        if i%3==0:
            x,z=p(a,6.49)
            box(x,1.52,z,.087,17.914,.087,'gold')
        for j in range(5):
            y=-6.64+j*4.049
            solid([p(a,6.53),p(a,6.193),p(b,6.193),p(b,6.53)],y-.209,y+.209,'light')
            solid([p(a,6.21),p(a,6.123),p(b,6.123),p(b,6.21)],y-.067,y+.067,'gold')
    # Rear mint mark in relief over a secured treasure reserve.
    _oculus(0,10.396,8.914,1.977,True)
    with frame(0,-7.395,0,pi): _oculus(0,0,8.54,1.779,True)
    for s in (-1,1):
        box(s*4.356,10.39,3.1,.47,.38,6.27,IVORY)
        banner(s*4.353,10.14,6.61,1.92,4.204)
        for j in range(5):
            x=(7.776+1.5*j)*s
            box(x,10.262,2.557,.138,.535,5.328,'timber')
        for i in range(6):
            box(10.767*s,10.183,.669+i*.826,6.211,.698,.136,'oak')
            for j in range(4):
                x=(8.51+j*1.49)*s
                h=.389+.173*sin(i*j)
                box(x,10.062,.733+i*.826+h*.5,1,.47,h,'timber')
                box(x,9.821,.779+i*.826+h*.5,.36,.03,.113,'gold')
        block(s*10.76,10.176,6.21,.87)
    box(0,8.251,.745,6.138,2.95,1.44,'rock')
    box(0,8.251,1.474,6.267,3.099,.16,'gold')
    box(0,8.251,1.578,6.271,3.108,.076,'copper')
    block(0,8.251,6.27,3.1)
    for n in range(3):
        with frame(1.773*(n-1),8.335,1.617,(n-1)*-.049):
            box(0,0,.352,1.43,1.017,.698,'oak')
            box(0,0,.709,1.525,1.114,.161,'timber')
            for x in (-.62,.62):
                box(x,0,.413,.135,1.139,.81,'iron')
                for z in (.173,.531,.734):
                    ball(x,-.581,z,.039,.024,.043,'gold',6)
            box(0,-.566,.617,.212,.07,.277,'gold')
    for i in range(7):
        for j in range(7-i):
            x=(j-(6-i)*.5)*.442
            box(x,7.12,1.697+i*.155,.417,.559,.148,'gold')
    for y in (-3.04,3.95):
        cyl(0,y,9.563,.036,4.892,'iron',6)
        cyl(0,y,7.571,.147,.614,'copper',8)
        for k in range(8):
            with frame(0,y,7.22,k*pi/4):
                beam((0,0,0),(1.595,0,.206),.048,'gold',5)
                cyl(1.604,0,.286,.144,.144,'gold',8,.182)
                cyl(1.604,0,.533,.124,.427,'glow',8,.081)
                beam((1.604,0,.122),(0,0,1.64),.027,'iron',4)
                beam((1.604,0,.122),(1.604*cos(pi/4),1.604*sin(pi/4),.122),.073,'copper',5)
        lights.append((*atelier._world(0,y,6.681),1460))


def _press():
    # A screw press, steel flybar, paired counterweights and a brass die.
    for s in (-1,1):
        box(s*.77,0,.974,.203,.52,1.924,'iron')
        box(s*.77,0,.221,.331,.678,.37,'copper')
        ball(2.023*s,0,2.674,.21,.209,.277,'iron',8)
        box(s*.77,0,1.717,.287,.577,.167,'gold')
    box(0,0,1.908,1.914,.628,.277,'iron')
    box(0,0,.086,1.889,.86,.163,'iron')
    beam((-2.074,0,2.674),(2.074,0,2.674),.066,'oak',8)
    cyl(0,0,1.731,.139,2.099,'iron',10)
    for j in range(12):
        cyl(0,0,.962+j*.125,.185,.073,'copper',8,.161)
    cyl(0,0,.633,.313,.218,'iron')
    cyl(0,0,.499,.224,.068,'gold')
    cyl(0,0,.287,.345,.249,'copper')
    cyl(0,0,.438,.215,.044,'gold')


def _balance():
    cyl(0,0,.081,.387,.162,'copper',8,.31)
    cyl(0,0,.944,.116,1.694,'gold',8,.061)
    beam((-1.102,0,1.687),(1.102,0,1.687),.059,'copper',8)
    ball(0,0,1.854,.117,.117,.114,'gold')
    for x in (-.949,.949):
        cyl(x,0,.54,.123,.16,'gold',12,.425)
        for k in range(3):
            a=tau*k/3
            beam((x+.412*cos(a),.412*sin(a),.602),(x,0,1.679),.016,'iron',4)
        cyl(x,0,.689,.129,.139,'gold',8)


def _workshop():
    group("District • Zecca • Coining tables")
    rng=random.Random(644)
    for side in (-1,1):
        for j in range(3):
            with frame(10.41*side,-4.257+j*5.084):
                box(0,0,1.03,5.681,1.893,.167,'oak')
                block(0,0,5.68,1.89)
                for s in (-1,1):
                    box(2.36*s,0,.478,.219,1.584,.96,'timber')
                    box(0,s*.702,.773,5.051,.127,.436,'timber')
                    box(0,s*.781,.866,5.051,.063,.063,'gold')
                with frame(0,0,1.116):
                    if j==1: _press()
                    elif j==0: _balance()
                    else:
                        for s in (-1,1):
                            box(s*.61,0,.107,.957,1.38,.214,'red')
                            box(s*.61,0,.229,.91,1.309,.042,'linen')
                            for k in range(7):
                                box(s*.61,-.49+k*.14,.253,.59,.024,.008,'timber')
                    for s in (-1,1):
                        for i in range(7):
                            x,y=(1.713+(i%3)*.337)*s,-.416+(i//3)*.337
                            height=rng.uniform(.085,.424)
                            cyl(x,y,height/2,.134,height,'gold',10)
                            for u in (height*.51,height*.927):
                                cyl(x,y,u,.139,.012,'copper',10)
        lights.append((*atelier._world(side*10.41,1.16,4.264),1150))


def build():
    _outer()
    _vault()
    _workshop()
