"""Saint Eligius's armoury and the two open smithies."""
from atelier import *
import atelier
import stairs

STEEL = '#8a9aa4'
EDGE = '#d1d6d4'
OXIDE = '#64352e'
SOOT = '#231f23'
BRICK = '#9f5542'
HEAT = '#ec5621'


def _lamp(x, y, z, power):
    lights.append((*atelier._world(x, y, z), power))


def _sword(g, angle=0, length=1., metal='gold'):
    # Pommel is at local z=0. Two chamfers run up the central ridge.
    x, y, z = g
    def point(h, w=0, d=0):
        return (x+length*(sin(angle)*h+cos(angle)*w), y+d*length,
                z+length*(cos(angle)*h-sin(angle)*w))
    ball(*g, .064*length, .06*length, .064*length, metal, 6)
    beam(g, point(.31), .035*length, 'timber')
    for t in (.075,.248):
        beam(point(t), point(t+.023), .045*length, metal, 6)
    beam(point(.31,-.24), point(.31,.24), .033*length, metal)
    for i in (-1,1):
        beam(point(.31,i*.23),point(.365,i*.26),.037*length,metal,5)
        face([point(.31,0,-.033),point(.31,i*.077),point(1.32,i*.044),
              point(1.51),point(1.32,0,-.022)],EDGE if i<0 else STEEL)
    face([point(.31,-.077),point(.31,.077),point(1.32,.044),
          point(1.51),point(1.32,-.044)],STEEL)


def _crest(x,y,z,s):
    with frame(x,y,z):
        for off, radius, mat in ((0,1,'gold'),(-.045,.925,'navy'),(-.085,.79,'red')):
            r=radius*s
            solid([(-r,.87*r),(0,1.07*r),(r,.87*r),(.9*r,-.42*r),
                   (.58*r,-.97*r),(0,-1.39*r),(-.58*r,-.97*r),(-.9*r,-.42*r)],
                  off-.041,off+.043,mat)
        for i in [-1,1]:
            _sword((-.61*s*i,-.165-.078*i*s,-.79*s),.61*i,1.26*s)
            for t in [-.32,.12,.58]:
                ball(.88*i*s,-.06,t*s,.045*s,.05,.045*s,'gold',6)
        ball(0,-.276*s-.12,0,.143*s,.069,.143*s,'gold',8)


def _helmet(x,y,z):
    with frame(x,y,z):
        cyl(0,0,.122,.17,.22,STEEL,12,.18)
        cyl(0,0,.277,.181,.099,STEEL,12,.123)
        cyl(0,0,.347,.123,.05,STEEL,12,.03)
        cyl(0,0,.032,.181,.045,'gold',12)
        box(0,-.157,.203,.248,.048,.067,SOOT)
        bar((0,-.205,.202),(0,-.212,.305),.018,.013,'gold')
        solid([(-.149,.173),(.149,.173),(.12,.042),(0,-.011),(-.12,.042)],-.203,-.141,STEEL)
        for i in range(-3,4): box(i*.032,-.209,.099,.012,.013,.065,'iron')
        for s in (-1,1): ball(s*.176,-.038,.19,.02,.02,.02,'gold',6)
        for i in [-1,0,1]:
            beam((0,0,.37),(.02*i,.155,.48),.035,'red',5,.057)
            beam((.02*i,.155,.48),(.063*i,.312,.29),.057,'red',5,.007)


def _harness():
    # A plate harness on an oak display cross, with articulated faulds.
    block(0,0,1.45,1.1)
    cyl(0,0,.087,.638,.174,'rock',10)
    cyl(0,0,.184,.55,.051,'gold',10)
    cyl(0,0,.228,.534,.064,'timber',10)
    cyl(0,.05,.93,.069,1.41,'oak',8)
    for i in [-1,1]:
        x=.156*i
        ball(x,-.081,.338,.101,.19,.09,STEEL,6)
        cyl(x,0,.581,.071,.388,STEEL,8,.093)
        ball(x,-.065,.785,.1,.113,.104,'iron',8)
        cyl(x,0,.954,.092,.345,STEEL,8,.127)
        ball(i*.346,0,1.716,.155,.207,.17,STEEL,8)
        cyl(i*.354,0,1.625,.144,.05,'gold',8,.159)
        beam((i*.36,0,1.635),(i*.447,.023,1.314),.108,STEEL,8,.079)
        ball(i*.45,.023,1.322,.094,.1,.088,'iron',6)
        beam((i*.45,.02,1.292),(i*.409,-.255,1.184),.104,STEEL,8,.067)
        ball(i*.404,-.27,1.126,.078,.097,.088,'iron',6)
    for k in range(4):
        cyl(0,0,1.022+.076*k,.344-.029*k,.085,STEEL if k%2 else 'iron',10,.308-.029*k)
    cyl(0,0,1.377,.227,.238,STEEL,10,.263)
    ball(0,-.033,1.57,.31,.271,.248,STEEL,10)
    cyl(0,0,1.307,.246,.062,'timber',10)
    box(0,-.247,1.308,.115,.036,.074,'gold')
    cyl(0,0,1.775,.198,.11,'iron',10,.163)
    cyl(0,0,1.824,.175,.029,'gold',10)
    _helmet(0,-.032,1.84)
    _sword((.42,-.38,1.355),pi-.06,.721)


def _anvil(x,y,ang):
    with frame(x,y,0,ang):
        block(0,0,1.12,.812)
        cyl(0,0,.32,.399,.64,'bark',10,.354)
        for z in [.15,.57]: cyl(0,0,z,.409-.064*z,.064,'iron',10)
        solid([(-.438,.62),(.438,.62),(.347,.699),(.192,.748),(.159,.824),
               (.242,.899),(.452,.939),(.452,1.064),(-.452,1.064),(-.452,.923),
               (-.174,.824),(-.208,.733),(-.396,.699)],-.184,.184,'iron')
        box(0,0,1.063,.918,.386,.046,STEEL)
        beam((.426,0,.975),(.814,0,1.025),.11,STEEL,8,.022)
        box(-.55,0,1.005,.269,.298,.119,'iron')
        box(.13,.02,1.121,.863,.081,.055,'glow',.19)
        beam((-.345,-.08,1.169),(-.757,-.412,1.12),.043,'oak',7)
        box(-.342,-.087,1.172,.136,.244,.166,'iron',.507)


def _basin(x,y):
    with frame(x,y):
        block(0,0,1.78,1.78)
        cyl(0,0,.292,.755,.584,'timber',16,.845)
        cyl(0,0,.609,.817,.05,'water',24)
        for i in range(16):
            with frame(0,0,0,tau*i/16):
                box(0,-.823,.37,.314,.117,.738,'oak')
                box(0,-.824,.714,.312,.135,.038,'pine')
                for h in [.139,.565]:
                    box(0,-.887,h,.35,.039,.068,'iron')
                    ball(0,-.915,h,.026,.017,.026,STEEL,5)
        beam((-.368,.38,.609),(.42,-.66,.615),.018,'iron',6)
        box(.41,-.656,.655,.19,.095,.071,'oak',.62)


def _hearth(rng):
    # Face to the south. The chimney stack is continued through the roof separately.
    box(0,.91,2.87,5.47,1.045,5.74,'rock')
    block(0,.03,5.6,3.39)
    box(0,-.902,.39,5.74,2.03,.799,'rock')
    box(0,-.926,.849,5.83,2.122,.166,'shade')
    for s in [-1,1]:
        box(2.24*s,-.349,2.3,1.02,1.65,3.25,'rock')
        box(2.246*s,-.349,2.203,1.168,1.727,.207,'shade')
    arch(0,.279,.927,3.539,3.13,.084,SOOT)
    arch(0,.193,.945,2.88,2.625,.097,OXIDE)
    arch(0,.117,.957,2.373,1.751,.106,'glow')
    solid([(-1.839,4.161),(1.839,4.161)]+[(1.839*cos(i*pi/16),2.167+1.839*sin(i*pi/16)) for i in range(17)],-1.169,.356,'rock')
    for i in range(17):
        a,b=pi*i/17+.009,pi*(i+1)/17-.009
        solid([(r*cos(t),2.167+r*sin(t)) for r,t in [(1.749,a),(2.216,a),(2.216,b),(1.749,b)]],
              -1.354,-1.135,'shade' if i%2 else BRICK)
    box(0,-.153,4.434,5.765,2.608,.325,'shade')
    solid([(-2.744,4.571),(2.744,4.571),(1.59,6.167),(-1.59,6.167)],-1.117,1.464,'rock')
    _crest(0,-1.451,4.48,.54)
    for i in range(54):
        x,y=rng.uniform(-1.55,1.55),rng.uniform(-1.41,.04)
        s=rng.uniform(.12,.286)
        ball(x,y,.968,s*1.39,s,s*.639,rng.choice([HEAT,SOOT,'iron','glow']),6)
    for i in range(24):
        x,y=rng.uniform(-1.43,1.43),rng.uniform(-1.258,-.08)
        h=rng.uniform(.376,1.46)*(1.28-.427*abs(x))
        beam((x,y,.979),(x+.079,y,h*.48+.9),.178,HEAT,6,.223)
        beam((x+.079,y,h*.48+.9),(x-.067,y,.956+h),.224,'glow',6,.002)
    for i in range(9):
        cyl((i-4)*.386,-1.568,1.247,.036,.666,'iron',6)
    box(0,-1.574,1.272,3.778,.088,.087,'iron')
    _lamp(0,-2.06,1.88,700)


def _stack(x,y,base,top,r):
    with frame(x,y):
        box(0,0,(base+top)/2,2*r,2*r,top-base,'rock')
        for z in (base+.231,top-1.676,top-.33):
            box(0,0,z,2.25*r,2.25*r,.26,'shade')
            box(0,0,z+.178,2.236*r,2.236*r,.108,'iron')
        for i in range(4):
            with frame(0,0,0,i*pi/2):
                box(0,-r*.878,top+.099,r*2.329,r*.479,.303,'light')
                box(0,-r*.838,top+.375,2.08*r,.349,.254,'rock')
                for k in (-1,0,1):
                    box(k*.526*r,-r-.026,top-1,.097*r,.076,.64,'iron')
        box(0,0,top+.014,r*1.71,r*1.71,.058,SOOT)


def _weapon_rack():
    block(0,0,3.77,.836)
    for x in (-1.78,1.78):
        box(x,0,.93,.15,.199,1.86,'timber')
        box(x,0,.097,.34,.88,.194,'iron')
        cyl(x,0,1.974,.146,.228,'gold',6,.009)
    for z in (.37,1.43): box(0,0,z,3.7,.199,.16,'oak')
    for i in range(6):
        x=(i-2.5)*.575
        if i<3:
            _sword((x,-.128,.147),0,1+.143*i)
        else:
            h=1.932+i*.119
            cyl(x,-.159,h/2,.042,h,'oak',6)
            cyl(x,-.159,h-.152,.07,.349,'iron',6)
            cyl(x,-.159,h+.233,.107,.496,STEEL,5,.002)
            if i>=4:
                solid([(x,-.275+h),(x+.21,h-.14),(x+.284,h-.481),(x+.172,h-.421),(x,h-.372)],
                      -.19,-.122,STEEL)
    for z in (.403,1.437): box(0,-.249,z,3.457,.045,.046,'iron')


def _grindstone(x,y,a):
    with frame(x,y,0,a):
        block(0,0,1.63,1.27)
        box(0,0,.29,1.605,.81,.21,'oak')
        for side in (-1,1):
            box(.63*side,0,.132,.188,1.09,.264,'timber')
            for foot in (-1,1):
                bar((.58*foot,side*.325,.358),(.13*foot,side*.325,.94),.122,.115,'oak')
            box(0,.33*side,.94,.727,.162,.147,'timber')
            beam((0,.25*side,.977),(0,.415*side,.977),.128,'iron',8)
        beam((0,-.147,.977),(0,.147,.977),.531,'shade',24)
        beam((0,-.161,.977),(0,.161,.977),.475,'stone',24)
        beam((0,-.53,.977),(0,.473,.977),.071,'iron',8)
        bar((0,-.517,.977),(.147,-.517,.731),.049,.056,'iron')
        beam((.147,-.517,.731),(.147,-.737,.731),.041,'oak',7)
        for i in range(14):
            a=tau*i/14.
            beam((.17*cos(a),-.168,.977+.17*sin(a)),(.341*cos(a),-.168,.977+.341*sin(a)),.01,'shade',4)


def _firewood(x,y,angle,rng):
    with frame(x,y,0,angle):
        block(0,0,2.421,1.172)
        for side in (-1,1):
            for end in (-1,1):
                box(side*1.203,end*.435,.506,.132,.129,1.032,'timber')
                box(side*1.203,end*.435,.835,.149,.157,.085,'iron')
        for j in range(5):
            for i in range(8-j):
                cx=(i-(7-j)/2)*.269
                z=.141+j*.236
                length=.635+rng.uniform(-.098,.098)
                beam((cx,-length,z),(cx,length,z),.134,'bark',7)
                for end in (-1,1):
                    beam((cx,end*length,z),(cx,end*(length+.008),z),.115,'pine',7)


def _hall():
    group('District • Guild of Saint Eligius')
    atelier.roof(0,.5,21.1,19.5)
    box(0,.5,.007,21.163,19.02,.051,'paving')
    portal(0,-9,0,3.4,4.2,.64,'rock',21.6,7.4)
    door('Armoury','Royal Armoury',0,-9,0,3.4,4.2,True)
    for y in (-9.36,-8.633):
        trim(0,y,0,3.4,4.2,.34,.368,'light')
        trim(0,y,0,4.119,4.56,.421,.11,'iron')
        for i in range(13):
            a,b=pi*i/13+.01,(i+1)*pi/13-.01
            solid([(r*cos(t),2.5+r*sin(t)) for r,t in [(1.72,a),(2.196,a),(2.196,b),(1.72,b)]],
                  y-.24,y+.24,'light' if i%2 else 'shade')
    box(0,10,3.7,21.6,.642,7.4,'rock')
    block(0,10,21.6,.65)
    for side in (-1,1):
        x=side*10.46
        box(x,.5,3.702,.673,18.363,7.404,'stone')
        block(x,.5,.673,18.363)
        box(side*6.472,-9.372,.413,8.725,.265,.815,'stone')
        for j in range(4):
            with frame(x,-7.025+5.01*j,0,side*pi/2):
                window(0,-.343,2.243,1.809,3.259)
                with frame(0,.367,0,pi):
                    window(0,0,2.243,1.809,3.259)
                    banner(0,-.206,5.356,1.334,2.875)
        for y,a in [(-9.345,0),(10.35,pi)]:
            with frame(0,y,0,a):
                for xc in (4.682,8.673):
                    window(side*xc,0,1.581,1.79,3.639)
                    for j in (-1,0,1):
                        box(side*xc+.345*j,-.14,2.977,.052,.087,2.798,'iron')
                for xc in (2.656,6.7,10.46):
                    u=side*xc
                    box(u,-.212,2.976,.702,.525,5.952,'stone')
                    for height in (.272,1.374,4.643,5.949):
                        box(u,-.236,height,.856,.644,.192,'shade')
                    if xc==2.656:
                        beam((u,-.533,3.409),(u,-1.262,3.422),.046,'iron',5)
                        lantern(u,-1.118,3.067)
                    if xc==6.7:
                        banner(u,-.548,5.872,1.23,3.852)
    for y,a in [(-9.335,0),(10.335,pi)]:
        with frame(0,y,0,a):
            solid([(-10.73,7.387),(10.73,7.387),(0,14.423)],-.066,.638,'plaster')
            for z,h,w,d,m in [(6.119,.267,21.92,.678,'shade'),(6.47,.39,22.17,.695,'stone'),
                              (6.776,.201,22.38,.837,'timber'),(7.357,.226,22.47,.885,'timber')]:
                box(0,-.102,z,w,d,h,m)
            for i in range(-13,14):
                box(.797*i,-.203,7.016,.121,.374,.765,'oak')
                box(.797*i,-.283,6.383,.377,.395,.466,'timber')
            for i in range(-5,6):
                h=7.051-abs(i)*1.282
                box(i*1.936,-.167,7.461+h/2,.218,.245,h,'timber')
            for s in (-1,1):
                for i in range(1,5):
                    x=s*i*1.936
                    bar((x,-.152,7.541),(x+s*1.861,-.152,7.541+(4.99-i)*1.239),.151,.251,'oak')
                for x in (3.91,6.011):
                    window(x*s,-.338,7.901,1.127,2.535 if x<5 else 1.399)
                for dx in (.0,.355):
                    bar((0,-.704,14.55-dx),(11.354*s,-.704,7.055-dx),.231,.35,'timber')
            _crest(0,-.5,10.127,2.222)
    banner(0,10.977,6.565,2.477,4.56)
    for s in (-1,1):
        solid([(0,14.538),(s*11.658,6.866),(s*11.658,7.322),(0,14.994)],-10.244,11.241,'tile')
        box(11.53*s,.49,6.94,.391,21.61,.305,'timber')
        for x in (3.45,7.24,10.67):
            z=14.994-.658*x+.03
            box(s*x,.5,z,.201,21.463,.117,'copper')
        for y in (-10.144,11.044):
            bar((s*11.682,y,7.26),(0,y,15.036),.229,.297,'copper')
    beam((0,-10.303,15.035),(0,11.272,15.035),.164,'copper',8)
    flag(0,-10.166,15.17,1.48)


def _interior(rng):
    group('Armoury • Great rafters')
    # Quartermaster's loft above the spare harness, clear of the forge flue.
    stairs.loft(6.91,-3.22,0,0,1.68,6.64,3.58,4.12,5.53)
    for y in (-8.372,-3.958,.517,4.914,9.423):
        box(0,y,6.765,20.428,.359,.474,'timber')
        box(0,y,10.552,11.62,.315,.335,'timber')
        box(0,y,10.427,.361,.378,7.232,'oak')
        for s in (-1,1):
            x=s*9.855
            box(x,y,3.461,.428,.469,6.917,'timber')
            block(x,y,.471,.493)
            bar((x,y,3.891),(s*6.691,y,6.715),.336,.362,'oak')
            bar((0,y,14.389),(s*10.47,y,7.482),.389,.461,'timber')
            bar((s*4.3,y,6.983),(s*6.87,y,9.938),.24,.25,'oak')
            for z in (.303,1.098,4.03,6.459):
                box(x,y,z,.507,.527,.15,'iron')
        if -7<y<7:
            for x in (-4.6,4.6):
                cyl(x,y,5.724,.024,1.927,'iron',5)
                lantern(x,y,4.574)
                _lamp(x,y,4.23,550)
    group('Armoury • Hearth and fittings')
    with frame(0,7.95):
        _hearth(rng)
    _stack(0,8.097,6.14,19.68,1.598)
    for side in (-1,1):
        _firewood(side*4.352,5.533,side*.077,rng)
    _anvil(-1.883,3.674,.44)
    _basin(2.752,4.198)
    for s in (-1,1):
        for x,y in [(5.833,7.8),(4.808,-5.726),(7.668,-5.726)]:
            with frame(s*x,y,0,-s*.327):
                _harness()
        for y in [-2.64,2.31,6.67]:
            with frame(9.147*s,y,0,-s*pi/2):
                _weapon_rack()
        with frame(s*6.518,-7.632,0,pi):
            _weapon_rack()
        with frame(s*6.77,9.488):
            _crest(0,0,3.52,1.167)
        for side in (-1,1):
            lantern(s*6.77+side*1.487,9.261,3.333)
        box(5.932*s,-5.67,.045,5.631,3.115,.019,'red')
        for y in (-7.046,-4.317):
            box(5.932*s,y,.058,5.539,.061,.017,'gold')


def _workbay(s,rng):
    group('Armoury • '+('Quenching court' if s>0 else 'Furnace court'))
    x=s*14.689
    atelier.roof(x,.74,8.455,16.646)
    with frame(x,.74):
        solid([(-4.339*s,6.365),(4.392*s,3.634),(4.392*s,3.927),(-4.339*s,6.658)],
              -8.391,8.41,'slate')
        for y in (-8.223,8.209,-2.647,2.679):
            with frame(3.88*s,y):
                box(0,0,1.94,.291,.295,3.852,'timber')
                box(0,0,.428,.578,.583,.832,'rock')
                block(0,0,.58,.58)
                for z in (.889,3.52): box(0,0,z,.374,.388,.118,'iron')
                for k in (-1,1):
                    bar((0,0,2.451),(-1.229*s,1.261*k,4.136),.179,.17,'oak')
            bar((-4.133*s,y,6.198),(4.267*s,y,3.567),.188,.257,'timber')
        for y in (-8.326,8.32):
            bar((-4.271*s,y,6.536),(4.423*s,y,3.824),.211,.309,'copper')
        box(4.204*s,0,3.527,.287,16.689,.338,'timber')
        if s<0:
            with frame(0,4.303):
                _hearth(rng)
            _stack(0,4.477,6.043,13.507,1.591)
            _anvil(0,.487,-.18)
            _basin(-1.688,-3.881)
            with frame(.889,-6.268):
                _weapon_rack()
        else:
            for y in (-5.327,5.327):
                with frame(0,y):
                    _weapon_rack()
                    _anvil(0,-1.313,-.069)
            _basin(1.133,.376)
            _basin(-1.613,1.561)
            _grindstone(1.189,-2.558,.312)
            _grindstone(-1.452,-1.214,-.614)
            _lamp(0,-1,3.71,320)
        for y in (-7.889,7.893):
            lantern(3.657*s,y,3.085)


def build():
    rng=random.Random(241)
    _hall()
    _interior(rng)
    for side in (-1,1):
        _workbay(side,rng)
