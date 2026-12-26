"""The Chapter of the White Hart, a forest commandery and its processional way."""
from atelier import *
import atelier
import stairs
from woodland import fir

IVORY='#f1dfaf'
GUN='#55616a'
BRONZE='#896135'
BLOOD='#781e24'
BONE='#d4b687'


def _badge(x,y,z,k=1,m='red'):
    """Enamel escutcheon with a flared cross and rolled rim."""
    with frame(x,y,z):
        def cut(a,b,material):
            solid([(u*a*k,v*a*k) for u,v in ((-.7,.83),(0,.72),(.7,.83),(.66,-.14),(.47,-.63),(0,-1),(-.47,-.63),(-.66,-.14))],
                  -b*k,0,material)
        cut(1,.09,'gold')
        cut(.90,.118,m)
        for i in range(4):
            c,s=cos(i*pi/2),sin(i*pi/2)
            solid([(k*(c*u-s*v),k*(s*u+c*v)) for u,v in ((0,.055),(-.205,.497),(.205,.497))],
                  -.161*k,-.122*k,IVORY)
        ball(0,-.17*k,0,.129*k,.058*k,.129*k,'gold',8)


def _antlers(x,y,z,s):
    with frame(x,y,z):
        # Bronze trophy on a walnut plaque, with scored ivory tines.
        _badge(0,0,0,s*1.1,'timber')
        ball(0,-.24*s,0,.35*s,.283*s,.517*s,BRONZE)
        ball(0,-.409*s,-.285*s,.233*s,.22*s,.333*s,'gold',7)
        ball(0,-.492*s,-.524*s,.13*s,.121*s,.099*s,'iron',7)
        for d in (-1,1):
            def P(u,v): return s*d*u,-s*(.31+v*.08),s*v
            ball(d*s*.193,-.439*s,.008*s,.074*s,.052*s,.05*s,'iron',6)
            beam(P(.16,.08),P(.608,.412),.128*s,'gold',6,.006*s)
            profile=[(.155,.316),(.411,.597),(.803,.676),(1.008,1.195),(.922,1.683),(.656,1.981)]
            for i,(a,b) in enumerate(zip(profile,profile[1:])):
                beam(P(*a),P(*b),(.082-.011*i)*s,BONE,6,(.075-.011*i)*s if i!=4 else .004*s)
                if i:
                    u,v=a
                    beam(P(u,v-.031),P(u+(-.185 if i in [1,3,4] else .355),v+.444),.052*s,BONE,6,.003*s)


def _spire(x,y,z,r):
    with frame(x,y,z):
        cyl(0,0,.36*r,r,.73*r,'shade',8)
        cyl(0,0,.81*r,1.178*r,.181*r,'light',8)
        cyl(0,0,1.02*r,1.276*r,.298*r,'copper',8,.826*r)
        cyl(0,0,2.63*r,.84*r,3.03*r,'slate',8,.115*r)
        for n in range(8):
            a=n*pi/4
            beam((r*.84*cos(a),r*.84*sin(a),1.115*r),(.115*r*cos(a),.115*r*sin(a),4.124*r),.021*r,'copper',4)
        ball(0,0,4.21*r,.154*r,.154*r,.204*r,'gold',8)
        cyl(0,0,4.684*r,.063*r,.849*r,'gold',6,.006*r)


def _glass(x,z,w,h):
    trim(x,-.066,z,w,h,.258,.163,'light',10)
    box(x,-.08,z-.085,w+.57,.37,.167,'shade')
    with sash(x,-.021,z,w,h,arched=True):
        arch(x,-.021,z,w,h,.078,'glass',10)
        for j in (-1,1):
            arch(x+j*w*.24,-.083,z+.11,w*.41,h-w*.458,.077,'glow' if j<0 else IVORY,8)
            box(x+j*w*.24,-.151,z+h*.408,.058,.079,h*.772,'iron')
        for j in range(1,5):
            box(x,-.154,z+j*h*.157,w,.058,.069,'iron')
        with frame(x,-.108,z+h-w*.295):
            r=.194*w
            for i in range(8):
                a=i*pi/4
                beam((0,0,0),(r*cos(a),0,r*sin(a)),r*.245,'gold',4,.034)
            ball(0,-.055,0,.114*w,.054,.114*w,'red',8)


def _exterior():
    portal(0,0,0,4.1,5.91,.71,'stone',27,11.9)
    trim(0,-.461,0,4.11,5.91,.389,.39,'shade',16)
    trim(0,-.668,0,4.49,6.1,.171,.104,'gold',16)
    door('Templars','Chapter of the White Hart',0,0,0,4.1,5.91,True)
    box(0,39,5.95,27,.71,11.9,'stone')
    block(0,39,27,.71)
    box(0,19.5,-.06,26.9,38.9,.173,'floor')
    box(0,19.5,11.605,27.48,39.85,.22,'timber')
    atelier.roof(0,19.5,28,40)
    for t in (-1,1):
        x=13.15*t
        box(x,19.5,5.91,.7,38.3,11.82,'stone')
        block(x,19.5,.7,38.3)
        with frame(x+t*.35,19.5,0,t*pi/2):
            for v in (0,.58,10.6,11.4):
                box(0,-.111,v+.103,39.66,.417,.266,'shade' if v<1 else 'light')
            for j in range(6):
                yy=-15+j*6
                _glass(yy,3.3,2.17,5.574)
            for j in range(7):
                x1=-18+6*j
                box(x1,-.467,5.3,1.018,1.18,10.6,'rock')
                block(x1,-.584,1.068,1.18)
                for v in (1.1,6.5,9.38):
                    box(x1,-.482,v,1.257,1.418,.291,'light')
        # Sloped plates, gilt ridge flashings and green copper cap.
        solid([(0,21.334),(14.378*t,11.782),(14.378*t,11.39),(0,20.938)],
              -1.27,40.27,'slate')
        for j in range(10):
            at=-1.158+4.579*j
            bar((0,at,21.41),(t*14.31,at,11.9),.113,.161,'copper')
        box(t*14.24,19.5,11.643,.299,41.67,.377,'timber')
        # Hexagonal flanking stairs are enclosed in the front corner buttresses.
        cyl(t*12.26,-.391,7.36,1.793,14.72,'stone',8)
        block(t*12.26,-.391,3.39,3.39)
        for v in (.6,1.14,6.5,11.74,14.54):
            cyl(t*12.26,-.391,v,1.982,.249,'shade',8)
        _spire(t*12.26,-.391,14.48,1.752)
        banner(t*12.26,-2.22,11.34,1.689,4.52)
        with frame(0,-.355):
            for i in range(3): _glass(t*(4.23+2.48*i),2.45,1.477,5.91)
        _antlers(6.717*t,-.46,9.11,.847)
        lantern(t*2.746,-.755,2.68)
        box(t*2.746,-.49,2.68,.309,.677,.112,'iron')
    beam((0,-1.34,21.38),(0,40.41,21.38),.181,'copper',8)
    for y,d in ((0,0),(39,pi)):
        with frame(0,y,0,d):
            solid([(-13.5,11.8),(13.5,11.8),(0,21.224)],-.335,.335,'stone')
            for t in (-1,1):
                bar((0,-1.29,21.321),(t*14.4,-1.29,11.692),.298,.257,'copper')
                bar((0,-.363,20.369),(t*12.49,-.363,11.918),.29,.2,'timber')
                for j in (1,2,3): box(2.9*j*t,-.37,16.06-j*1.015,.265,.277,8.295-2.027*j,'timber')
                banner(t*5.5,-.675,14.746,1.241,3.1)
            box(0,-.399,11.58,24.29,.573,.511,'timber')
            _badge(0,-.425,14.712,2.982,'navy')
            with frame(0,-.355):
                _glass(0,7.104,2.319,3.561)
                if d:
                    for t in (-1,1):
                        for i in range(4): _glass(t*(3.387+2.617*i),2.24,1.713,6.516)
    for y in (8.,31.):
        cyl(0,y,21.47,2.22,3.62,'timber',8)
        for i in range(8):
            with frame(0,y,0,i*pi/4):
                with sash(0,-2.123,21.38,.969,1.7,arched=True):
                    arch(0,-2.123,21.38,.969,1.7,.061,'glow',6)
        _spire(0,y,23.156,2.296)
        flag(0,y,34.24,1.27)


def _crossed_swords(x,y,z):
    with frame(x,y,z):
        for t in (-1,1):
            def pt(p,q):return (p*.61*t+q*.795, p*.795-q*.61*t)
            solid([pt(p,q) for p,q in ((-1.09,-.145),(1.656,-.123),(2.187,0),(1.656,.123),(-1.09,.145))],
                  -.1*t-.22,-.1*t-.137,GUN)
            a,b=pt(-1.185,-.432),pt(-1.185,.432)
            bar((a[0],-.1*t-.195,a[1]),(b[0],-.1*t-.195,b[1]),.135,.201,'gold')
            a,b=pt(-1.104,0),pt(-1.938,0)
            beam((a[0],-.1*t-.188,a[1]),(b[0],-.1*t-.188,b[1]),.089,'timber')
            ball(b[0],-.1*t-.188,b[1],.143,.143,.143,'gold',6)
        _badge(0,-.361,.034,.979,'red')


def _chandelier(y):
    with frame(0,y,7.17):
        cyl(0,0,1.89,.042,4.12,'iron',6)
        ball(0,0,0,.226,.226,.271,'gold')
        for i in range(12):
            a,b=i*pi/6,(i+1)*pi/6
            x,t=2.63*sin(a),2.63*cos(a)
            bar((x,t,0),(2.63*sin(b),2.63*cos(b),0),.163,.179,'copper')
            cyl(x,t,.283,.078,.553,'linen',6)
            ball(x,t,.637,.064,.064,.126,'glow',6)
            if i%3==0:
                beam((0,0,3.705),(x,t,0),.043,'iron')
                beam((0,0,0),(x,t,0),.066,'gold',5)
    lights.append((*atelier._world(0,y,6.6),1850))


def _cup(x,y,z):
    cyl(x,y,z+.038,.131,.076,'gold',8,.055)
    cyl(x,y,z+.148,.037,.222,'gold',7)
    cyl(x,y,z+.387,.081,.248,'gold',8,.156)
    cyl(x,y,z+.507,.117,.016,BLOOD,8)


def _table(x,y):
    with frame(x,y):
        box(0,0,.923,1.848,7.25,.187,'oak')
        box(0,0,1.023,.495,7.237,.027,'red')
        block(0,0,1.853,7.249)
        for s in (-1,1):
            box(s*1.43,0,.494,.44,6.67,.137,'oak')
            block(s*1.43,0,.44,6.67)
            for t in (-1,1):
                box(s*1.43,2.609*t,.234,.291,.226,.47,'timber')
                box(s*.596,2.887*t,.47,.235,.232,.882,'timber')
            for q in (-2.33,0,2.33):
                cyl(s*.57,q,1.058,.228,.068,'linen',9,.302)
                ball(s*.57,q,1.159,.203,.132,.076,'pine',7)
                _cup(s*.69,q+.559,1.012)
        for t in (-1,1):
            cyl(0,t*1.21,1.342,.108,.652,'gold',7,.045)
            cyl(0,t*1.21,1.756,.047,.252,'linen',6)
            ball(0,t*1.21,1.94,.046,.046,.089,'glow',6)


def _hearth():
    with frame(0,37.63):
        box(0,0,2.784,8.44,1.818,5.56,'basalt')
        block(0,0,8.44,1.818)
        box(0,-.932,1.615,5.574,.069,3.16,'iron')
        for t in (-1,1):
            box(t*3.346,-1.036,1.998,.822,.788,3.996,'light')
            for z in (.357,3.417):
                box(t*3.346,-1.061,z,1.09,.922,.423,'shade')
        for z,w in ((4.12,8.71),(4.46,9.238),(5.199,8.856)):
            box(0,-.53,z,w,1.874,.295,'rock')
        solid([(-4.06,5.4),(4.06,5.4),(2.19,11.46),(-2.19,11.46)],-1.,.88,'rock')
        _antlers(0,-1.109,7.821,1.778)
        for j in range(9):
            x=(j-4)*.526
            h=.831+.72*sin(j*2)**2
            cyl(x,-1.219,h*.5,.224,h,'glow',6,.004)
            cyl(x+.083,-1.367,h*.35,.143,h*.7,'red',5,.003)
        box(0,-1.729,.349,5.607,.11,.154,'iron')
        block(0,-1.44,5.653,.929)
        for i in range(-4,5):
            box(i*.55,-1.698,.51,.052,.087,.93,'iron')
        lights.append((*atelier._world(0,-2.04,1.06),834))


def _hall():
    stairs.tribune(4.58, 6.54, 22.71, 3.03, 10.02, 1.99, 10.35)
    box(0,19.5,.048,5.089,36.997,.041,'navy')
    for t in (-1,1):
        box(t*2.294,19.5,.071,.087,36.713,.017,'gold')
        with frame(t*12.789,19.5,0,-t*pi/2):
            box(0,-.031,1.14,38.086,.098,2.28,'oak')
            box(0,-.085,2.207,38.08,.159,.142,'pine')
            for j in range(-6,7):
                box(j*2.89,-.104,1.08,.088,.163,2.097,'timber')
            for j in range(6):
                u=-15+j*6
                trim(u,-.066,3.3,2.17,5.574,.258,.163,'light',10)
                box(u,-.08,3.215,2.74,.37,.167,'shade')
                if j%2: _antlers(u,-.31,2.54,.693)
                else: _badge(u,-.223,1.43,.656,'navy')
            for j in range(7):
                xx=-18+j*6
                box(xx,-.287,5.764,.735,.623,11.464,'timber')
                block(xx,-.28,.782,.74)
                bar((xx,-.462,6.7),(xx,-4.228,11.216),.483,.512,'oak')
                box(xx,-.479,6.713,1.012,.744,.345,'gold')
                banner(xx,-.788,8.481,1.237,4.131)
                if t==1: box(xx,-12.787,11.269,.5,25.619,.541,'timber')
        for y in (10,22,31):
            _table(t*6.486,y)
        for y in (5.12,13.92,22.72,31.52):
            box(t*5.974,y,11.278,9.672,.277,.214,'oak')
        with frame(t*7.49,38.602):
            _crossed_swords(0,-.143,5.599)
            banner(0,-.078,9.825,3.438,2.42)
            # Tripod standards and an oak display shelf for the tournament cups.
            box(0,-.492,1.102,4.625,.819,.215,'oak')
            block(0,-.49,4.625,.843)
            for side in (-1,1):
                box(side*1.793,-.498,.49,.343,.646,.986,'timber')
                cyl(side*2.42,-.61,2.669,.064,5.363,'gold',8)
                flag(side*2.42,-.61,5.234,.645)
            for q in range(-3,4): _cup(q*.604,-.526,1.21)
        box(t*6.4,.392,2.14,7.911,.197,4.26,'timber')
        with frame(t*6.4,.59,0,pi):
            _crossed_swords(0,-.138,3.333)
        lights.append((*atelier._world(t*9.16,17.72,5.114),1130))
    for y in (6.22,18.4,30.35): _chandelier(y)
    for y in (3.,8.,13.,18.,23.,28.,33.):
        box(0,y,.081,1.263,1.263,.017,'gold',pi/4)
        box(0,y,.093,1.16,1.16,.017,'red',pi/4)
        box(0,y,.102,.532,.532,.011,'navy',pi/4)
    _hearth()


def _gate():
    for s in (-1,1):
        x=s*5.78
        box(x,0,5.711,3.87,3.37,11.42,'rock')
        block(x,0,4.02,3.58)
        for z in (.4,1.03,6.3,11.204):
            box(x,0,z,4.25,3.771,.493,'light')
        _spire(x,0,11.322,1.52)
        for a in (0,pi):
            with frame(x,0,0,a):
                banner(0,-1.84,10.71,2.36,4.053)
                _badge(0,-1.717,3.97,1.46,'navy')
    trim(0,0,0,7.55,11.046,2.68,.838,'stone',18)
    for j in (-1,1): trim(0,j*1.362,0,7.65,11.096,.19,.307,'light',18)
    box(0,0,11.521,10.37,3.148,1.15,'rock')
    for j in range(-3,4):
        box(j*1.144,0,12.316,.624,2.61,.829,'stone')
    _badge(0,-1.732,11.938,1.182)
    flag(0,0,12.627,1.572)


def _relic():
    cyl(0,0,-.013,15,.043,'plaza',40)
    for j in range(16):
        with frame(0,0,0,j*pi/8):
            if j%4:
                x=13.59
                h=3.8+3.19*cos(j*33)**2
                cyl(x,0,h/2,.817,h,'shade',10,.633)
                block(x,0,1.86,1.86)
                for z in (.52,h):
                    cyl(x,0,z,1.033,.572,'stone',10)
                ball(x,0,h+.512,.48,.48,.39,'moss')
            box(7.7,0,.019,8.27,.136,.023,'gold')
    block(0,0,5.709,5.709)
    for z,r,h,m in ((.286,3.287,.531,'basalt'),(.681,2.788,.325,'stone'),
                    (1.811,2.353,2.177,'shade'),(2.988,2.674,.328,'light')):
        cyl(0,0,z,r,h,m,8)
    for s in (-1,1):
        face([(0,s*.37,3.093),(.827,0,3.093),(.827,0,10.896),(0,s*.37,10.896)],GUN)
        face([(0,s*.37,3.093),(-.827,0,3.093),(-.827,0,10.896),(0,s*.37,10.896)],'copper')
    for t in (-1,1):
        bar((0,0,10.776),(t*2.576,0,11.445),.563,.632,'gold')
        ball(t*2.576,0,11.445,.407,.407,.407,'gold')
    cyl(0,0,12.79,.353,4.5,'timber',10)
    for i in range(9): cyl(0,0,11.33+i*.384,.371,.131,'gold',10)
    ball(0,0,15.083,.625,.625,.765,'gold',10)
    _badge(0,-.404,10.9,1.137,'red')


def build(manor,start):
    group('County • White Hart chapterhouse')
    with frame(-31,28):
        _exterior()
        _hall()
    group('County • White Hart road')
    box(-31,35.5,-.019,38,62,.047,'paving')
    box(-31,16,-.003,7.479,24,.031,'plaza')
    with frame(-31,12): _gate()
    for s in (-1,1):
        for i in range(4):
            x=-31+s*6.077
            y=16.32+2.865*i
            cyl(x,y,1.08,.33,2.16,'shade',8,.13)
            block(x,y,.631,.631)
            lantern(x,y,2.393)
    box(31,35,-.024,8,62,.046,'gravel')
    for i in range(4):
        y=18+30*(i//2)
        s=(-1,1)[i%2]
        manor(start+i,31+s*9.94,y,-s*pi/2,8.12,8.6)
        group('County • White Hart hamlet')
        box(31+s*7.04,y,-.017,14.086,4.72,.047,'paving')
        for j in (-1,1):
            x=31+s*6.71
            cyl(x,y+3.535*j,1.127,.152,2.25,'iron',7,.063)
            block(x,y+3.535*j,.32,.32)
            lantern(x,y+3.535*j,2.453)
    group('County • White Hart sanctuary')
    with frame(-31,-40): _relic()
    for x in (-31,31):
        box(x,-42,-.022,4.2,76,.042,'gravel')
    for y in (-40,-68):
        for s in (-1,1): box(s*29,y,-.014,50,3.5,.041,'gravel')
    # Fallen boundary stones leading to the sanctuary, with intact lanterns
    # on the eastern path and weathered, broken capitals to the west.
    group('County • White Hart vows')
    for t in (-1,1):
        for i in range(9):
            x=31+t*4.1
            y=-7.95-i*7.1
            if abs(y+40)<6 or abs(y+68)<6: continue
            cyl(x,y,.215,.804,.46,'rock',8)
            cyl(x,y,1.28,.544,1.77,'stone',8,.356)
            cyl(x,y,2.207,.683,.272,'light',8)
            block(x,y,1.524,1.524)
            lantern(x,y,2.652)
            for u in (-1,1):
                with frame(x,y,0,u*pi/2):
                    _badge(0,-.491,1.433,.487,'navy' if i%2 else 'red')
        for j in range(4):
            x=-31+t*4.213
            y=-9.38-j*4.43
            h=1.814+1.31*sin(t*j)
            cyl(x,y,h/2,.94,h,'rock',7,.63)
            cyl(x,y,h,.796,.156,'light',7)
            ball(x+.165,y+.118,h+.081,.483,.693,.306,'moss')
            block(x,y,1.853,1.853)
    # Open-air memorials at the ends of the residential lane.
    for x in (22,40):
        cyl(x,33,-.008,6.36,.031,'plaza',32)
        cyl(x,33,.228,2.61,.441,'basalt',12)
        cyl(x,33,.644,2.33,.419,'light',12)
        cyl(x,33,2.691,1.373,3.69,'rock',8)
        cyl(x,33,4.647,1.71,.444,'stone',8)
        cyl(x,33,5.12,1.442,.556,'copper',8,1.107)
        ball(x,33,6.333,1.01,1.01,1.01,'gold',12)
        flag(x,33,7.217,1.281)
        block(x,33,5.163,5.163)
        for j in range(4):
            with frame(x,33,0,j*pi/2):
                _badge(0,-1.398,2.73,1.046,'navy' if j%2 else 'red')
    group('County • White Hart woods')
    rng=random.Random(4421)
    for s in (-1,1):
        for i in range(375):
            x=s*rng.uniform(9,56)
            y=rng.uniform(-82,82)
            if abs(y)<9: continue
            if y>0:
                if y<73 and 8<abs(x)<51: continue
            elif abs(abs(x)-31)<6 or min(abs(y+40),abs(y+68))<6 or hypot(x+31,y+40)<18:continue
            fir(x,y,rng.uniform(6,17))
    for i in range(33):
        x=rng.choice((-1,1))*rng.uniform(11,51)
        y=rng.choice((-21,-54,-76))+rng.uniform(-4,4)
        if abs(abs(x)-31)<9: continue
        r=rng.uniform(1.44,3.28)
        ball(x,y,.164,r,r*.746,r*.992,'shade',7)
        ball(x-.214,y+.105,r*.844,r*.472,r*.43,r*.26,'moss',7)
        block(x,y,r*1.888,r*1.43)
