"""The northern march. Banner Hall, the Ordnance Park and a drill ground."""
from atelier import *
import atelier
import garden
import stairs

STEEL = '#758497'
BRONZE = '#b88041'
SAND = '#bd9a5f'
CORD = '#ab8051'


def _badge(x, y, z, s, field='navy'):
    """The shield of the Golden Lance, seen from the south."""
    with frame(x,y,z):
        for i,(a,m) in enumerate(((1,'gold'),(.895,field))):
            shape=[(u*a*s,v*a*s) for u,v in ((-1,1.14),(1,1.14),(.95,-.13),(.78,-.63),(0,-1.39),(-.78,-.63),(-.95,-.13))]
            solid(shape,-s*(i+1)*.063,-s*i*.063,m)
        for p in (-1,1):
            bar((p*.53*s,-.156*s,.79*s),(-p*.48*s,-.156*s,-.53*s),.105*s,.052*s,'gold')
        solid([(u*s,v*s) for u,v in ((-.15,-.12),(0,-.91),(.15,-.12),(.12,.4),(-.12,.4))],-.25*s,-.18*s,'linen')
        box(0,-.219*s,.62*s,.117*s,.1*s,.42*s,'gold')
        box(0,-.225*s,.41*s,.8*s,.125*s,.123*s,'gold')
        ball(0,-.22*s,.81*s,.113*s,.086*s,.113*s,'gold',6)


def _round_block(x,y,r):
    for j in range(3):
        block(x,y,1.73*r,r,j*pi/3)


def _tower(x,y,h,r,tall):
    with frame(x,y):
        _round_block(0,0,r+.32)
        n=20
        cyl(0,0,h*.5,r,h,'stone',n)
        for z,rad,d,m in [(.48,r+.22,.96,'rock'),(1.04,r+.29,.16,'shade'),(4.12,r+.108,.19,'light'),
                          (8.03,r+.11,.21,'shade'),(h-2.72,r+.126,.26,'light'),(h-.1,r+.52,.34,'shade'),
                          (h+.15,r+.55,.21,'light'),(h+.55,r+.39,.78,'stone')]:
            cyl(0,0,z,rad,d,m,n)
        for j in range(n):
            with frame(0,0,0,j*tau/n):
                box(0,-r-.153,h-.53,.328,.56,.712,'light')
                box(0,-r-.095,h-.94,.293,.383,.292,'shade')
                if j%2==0:
                    box(0,-r+.01,h+1.365,.967,.85,.863,'stone')
                    box(0,-r+.01,h+1.823,1.066,.943,.16,'light')
                if j%4==0:
                    for zz in (2.16,5.54,9.72) if h<18 else (2.16,5.54,9.72,13.02,16.52):
                        box(0,-r,zz,.44,.092,1.77,'shade')
                        box(0,-r-.052,zz,.163,.045,1.45,'iron')
                        box(0,-r-.058,zz+.174,.374,.042,.159,'iron')
                        box(0,-r-.14,zz-.89,.63,.43,.116,'light')
                if j%2==1: arch(0,-r+.014,h-2.30,.509,1.11,.16,'glass',6)
        if tall:
            cyl(0,0,h+1.86,r+.21,2.1,'rock',n)
            cyl(0,0,h+2.94,r+.684,.488,'timber',n)
            cyl(0,0,h+3.69,r+.733,1.104,'slate',n,r-.12)
            cyl(0,0,h+4.23,r+.02,.12,'copper',n)
            cyl(0,0,h+7.398,r-.105,6.29,'slate',n,.11)
            for j in range(10):
                a=tau*j/10
                beam(((r-.105)*cos(a),(r-.105)*sin(a),h+4.251),
                     (.11*cos(a),.11*sin(a),h+10.54),.047,'copper',4,.02)
            cyl(0,0,h+10.58,.236,.58,'gold',8,.12)
            ball(0,0,h+10.86,.22,.22,.26,'gold')
            flag(0,0,h+10.98,1.37)
        else:
            cyl(0,0,h+1.02,1.32,.31,'shade',12)
            cyl(0,0,h+2.48,.135,2.82,'timber',10)
            flag(0,0,h+3.72,1.1)
        if y==0:
            banner(0,-r-.187,h-3.22,1.51,4.21)


def _hall_shell():
    portal(0,0,0,3.8,5.55,.83,'stone',22,10.35)
    door('Garrison','Banner Hall',0,0,0,3.8,5.55,True)
    atelier.roof(0,11.5,23.8,24.1)
    box(0,23,5.175,22,.8,10.35,'stone')
    block(0,23,22,.8)
    box(0,11.5,-.064,21.6,23.3,.157,'floor')
    for s in (-1,1):
        box(s*10.66,11.5,5.175,.784,23,10.35,'stone')
        block(s*10.66,11.5,.784,23)
        for y,h,r in ((0,14.7,2.6),(23,20.9 if s==1 else 16.86,3.06)):
            _tower(s*10.57,y,h,r,y>0)
        for j in range(4):
            u=4.76+4.48*j
            with frame(11.04*s,u,0,s*pi/2):
                trim(0,-.05,1.43,2.78,7.23,.249,.19,'light',10)
                for side in (-1,1):
                    window(side*.59,-.06,3.14,1,4.63)
                box(0,-.16,1.12,4.47,.4,.48,'rock')
                box(0,-.189,8.86,4.47,.57,.36,'shade')
            with frame(10.26*s,u,0,-s*pi/2):
                for side in (-1,1):
                    window(side*.58,0,3.17,.938,4.61)
                    for z in (3.91,5.31,6.65):
                        box(side*.58,-.106,z,.91,.08,.084,'gold')
                box(0,-.09,2.83,3.38,.37,.22,'light')
                box(0,-.017,1.11,4.48,.112,2.22,'oak')
                box(0,-.071,2.16,4.49,.21,.177,'timber')
        for y in (2.52,7,11.5,16,20.48):
            box(s*11.23,y,4.79,.85,.79,9.58,'stone')
            box(s*11.35,y,1.22,1.07,1.04,2.44,'rock')
            block(s*11.35,y,1.07,1.04)
            for z in (2.43,6.39,9.16):
                box(s*11.29,y,z,1.08,1.07,.287,'light')
        for z,w,d,m in ((.41,5.66,.52,'rock'),(.89,5.69,.61,'light'),(5.46,5.76,.43,'light'),(9.88,17.83,.42,'shade')):
            if s>0 or z<9:
                box((5.519 if z<9 else 0)*s,-.465,z,w,d,.79 if z<.6 else .213,m)
        for x in (4.63,6.58):
            window(x*s,-.44,1.43,1.23,3.44)
            window(x*s,-.44,6.02,1.31,2.97)
        for x in (2.96,7.82):
            box(s*x,-.584,4.93,.62,.73,9.86,'stone')
            box(s*x,-.728,.594,.88,.896,1.218,'rock')
            block(s*x,-.738,.92,.922)
            for z in (1.24,5.39,9.4):
                box(s*x,-.73,z,.91,.94,.243,'light')
        lantern(s*2.96,-1.218,3.52)
        banner(s*2.96,-1.02,8.94,1.06,4.71)
    for y,span,m in ((-.531,.45,'shade'),(-.706,.223,'light')):
        trim(0,y,0,3.8,5.55,.37,span,m,16)
    def stone(a,r):return (r*cos(a),3.65+r*sin(a))
    for i in range(15):
        t=(i+.5)*pi/15
        a,b=t-.096,t+.096
        r=2.45 if i!=7 else 2.69
        solid([stone(a,1.96),stone(b,1.96),stone(b,r),stone(a,r)],-1,-.754,'light' if i!=7 else 'gold')
    trim(0,.437,0,3.8,5.55,.22,.37,'shade')
    _badge(0,-.926,7.865,1.067,'red')
    # Stepped gable on the parade front.
    for y in (0,23):
        solid([(-11,10.286),(11,10.286),(0,18.54)],y-.39,y+.39,'stone')
        with frame(0,y,0,0 if y==0 else pi):
            for s in (-1,1):
                for j in range(7):
                    zz=18.45-1.115*j
                    xx=s*(.75+1.49*j)
                    box(xx,-.055,zz-.585,1.49,.931,1.333,'stone')
                    box(xx,-.055,zz+.176,1.62,1.061,.22,'light')
                    if j%2==0:
                        cyl(xx,-.095,zz+.687,.146,.88,'copper',6,.029)
            for j in (-1,0,1):
                window(j*1.6,-.417,10.78,1.15,5.92-abs(j)*1.38)
            box(0,-.473,10.31,15.48,.6,.24,'light')
            if y==23:
                for j in range(-3,4):
                    window(j*2.08,-.43,4.74,1.438,4.21)
    # Ridge, overlapping slate slopes, and open hammerbeam trusses.
    for side in (-1,1):
        a,b=(side*11.84,9.814),(0,18.595)
        solid([a,b,(0,18.366),(side*11.84,9.58)],.064,22.936,'slate')
        box(side*11.39,11.5,9.69,.943,22.957,.38,'timber')
        for j in range(8):
            y=1.7+2.79*j
            beam((side*11.735,y,9.945),(0,y,18.65),.064,'copper',6)
        for j in range(19):
            box(side*11.258,1+j*1.163,9.325,.917,.289,.713,'oak')
    beam((0,-.22,18.617),(0,23.18,18.617),.187,'copper',8)
    for y in (2.6,7,11.5,16,20.4):
        box(0,y,9.486,21.91,.422,.51,'timber')
        box(0,y,13.633,.50,.418,8.39,'timber')
        for s in (-1,1):
            box(s*9.85,y,4.88,.589,.71,9.76,'timber')
            block(s*9.85,y,.61,.71)
            bar((s*10,y,10.21),(0,y,17.943),.53,.57,'oak')
            # Raise the front braces above the two gallery landings.
            spring = 8.14 if y == 2.6 else 5.67
            bar((s*9.76,y,spring),(s*5.39,y,9.38),.389,.52,'oak')
            bar((s*6.76,y,12.988),(s*.173,y,9.46),.312,.283,'oak')
            for z in (1.54,5.97,9.4):
                box(s*9.85,y,z,.66,.771,.206,'gold')
            banner(s*8.484,y-.183,9.22,1.248,3.45)


def _armour(x,y,heading):
    """Field plate on an oak stand, including articulated thigh lames."""
    with frame(x,y,0,heading):
        block(0,0,1.16,.696)
        box(0,0,.082,1.19,.67,.164,'oak')
        cyl(0,0,1.07,.063,1.873,'timber',8)
        for s in (-1,1):
            cyl(s*.166,0,.519,.082,.684,STEEL,8,.131)
            box(s*.166,-.09,.227,.197,.349,.136,'iron')
            ball(s*.165,-.085,.757,.126,.138,.156,'iron',6)
            for i in range(3):
                cyl(s*.164,0,.874+i*.104,.18,.117,STEEL,8,.155)
            for i in range(3):
                ball(s*(.356+i*.045),0,1.71-i*.097,.156,.209,.128,'iron' if i==1 else STEEL,6)
            beam((s*.464,0,1.459),(s*.494,-.109,1.066),.097,STEEL,8,.073)
            ball(s*.483,-.134,1.08,.094,.092,.109,'iron',6)
        cyl(0,0,1.228,.31,.189,'iron',10,.255)
        cyl(0,0,1.472,.245,.42,STEEL,10,.351)
        cyl(0,0,1.663,.36,.086,'gold',10,.308)
        ball(0,0,1.92,.212,.241,.292,STEEL,8)
        cyl(0,0,1.961,.235,.084,'iron',10)
        box(0,-.241,1.862,.132,.082,.206,'iron')
        bar((0,-.094,2.149),(0,.047,2.419),.077,.067,'red')
        bar((0,.047,2.419),(0,.342,2.222),.092,.108,'red')


def _hall_interior():
    # Run the gallery stairs between the mess tables and the armour stands.
    stairs.tribune(3.25, 6.02, 16.27, 2.75, 7.32, 1.38, 9.34)
    box(0,11.6,.031,3.687,22.147,.019,'red')
    for s in (-1,1):
        for u in (1.5,1.72):
            box(s*u,11.6,.046,.078,22.01,.021,'gold')
        for y in (4.4,11.5,18.72):
            _armour(s*8.781,y,-s*pi/2)
        for y in (5.735,11.5):
            for b in (-1,1):
                box(s*5+b*1.18,y,.523,.421,4.29,.122,'oak')
                for t in (-1,1):box(s*5+b*1.18,y+t*1.62,.27,.29,.281,.52,'timber')
            box(s*5,y,.967,1.43,4.48,.17,'oak')
            block(s*5,y,2.862,4.51)
            for u in (-1,1):
                for t in (-1,1):
                    box(s*5+u*.517,y+t*1.64,.52,.168,.196,1.04,'timber')
                for j in range(4):
                    yc=y-1.59+1.021*j
                    cyl(s*5+u*.464,yc,1.081,.19,.062,'pine',10,.217)
                    cyl(s*5+u*.259,yc+.327,1.171,.057,.188,'shade',8,.094)
            for t in (-1,0,1):
                cyl(s*5,y+t*1.512,1.251,.087,.415,'gold',8,.046)
                cyl(s*5,y+t*1.512,1.596,.054,.293,'linen',7)
                ball(s*5,y+t*1.512,1.796,.033,.033,.09,'glow',5)
    # Fortress model on a campaign table.
    box(0,18.14,1.034,5.32,2.63,.19,'timber')
    block(0,18.14,5.32,2.63)
    box(0,18.14,1.136,5.03,2.36,.034,'linen')
    for s in (-1,1):
        for t in (-1,1):
            box(2.29*s,18.14+1.12*t,.519,.227,.224,1.001,'oak')
            cyl(.878*s,18.14+.644*t,1.379,.122,.457,'rock',8)
            cyl(.878*s,18.14+.644*t,1.76,.153,.361,'blue',8,.003)
            box(s*1.96,18.14+.57*t,1.191,.269,.172,.112,'red' if t==1 else 'navy',.41)
        box(0,18.14+.644*s,1.311,1.711,.075,.302,'stone')
        box(.878*s,18.14,1.311,.075,1.283,.302,'stone')
        banner(s*5.162,22.429,9.72,2.606,7.271)
        bar((s*2.016,22.352,3.646),(-s*2.016,22.352,8.818),.234,.248,'gold')
    _badge(0,22.055,6.36,1.645,'red')
    for y in (7,16):
        for j in range(12):
            a,b=tau*j/12,tau*(j+1)/12
            p=(1.859*cos(a),y+1.859*sin(a),5.02)
            beam(p,(1.859*cos(b),y+1.859*sin(b),5.02),.094,'iron',5)
            if j%3==0: beam(p,(0,y,9.46),.032,'gold',4)
            cyl(p[0],p[1],5.291,.067,.397,'linen',6)
            ball(p[0],p[1],5.599,.052,.052,.177,'glow',5)
        lights.append((*atelier._world(0,y,5.91),1520))
        for s in (-1,1): lights.append((*atelier._world(s*6.32,y,3.54),506))
    lights.append((*atelier._world(0,19.5,4.9),780))


def _wheel(x,y,z,r):
    """Iron-shod spoked wooden wheel on a Y axis."""
    with frame(x,y,z):
        beam((0,-.26,0),(0,.26,0),r*.22,'oak',10)
        beam((0,-.314,0),(0,.314,0),r*.144,'iron',10)
        for j in range(16):
            a,b=pi*j/8,pi*(j+1)/8
            def at(t,k):return (cos(t)*r*k,sin(t)*r*k)
            for p,q,dep,m in ((.806,.961,.117,'oak'),(.959,1,.136,'iron')):
                solid([at(a,p),at(b,p),at(b,q),at(a,q)],-dep,dep,m)
            if j%2==0:
                bar((0,0,0),(r*.91*cos(a),0,r*.91*sin(a)),.106,.105,'pine')


def _trebuchet(x,y,a):
    with frame(x,y,0,a):
        block(0,0,12.42,5.32)
        for s in (-1,1):
            box(0,s*1.988,1.12,12.407,.491,.55,'oak')
            for t in (-1,1):
                _wheel(t*4.62,s*2.43,.979,.978)
                bar((t*5.726,s*1.983,1.384),(0,s*1.72,9.021),.493,.514,'oak')
                bar((t*2.494,s*1.984,1.31),(0,s*1.872,5.518),.32,.32,'timber')
                box(t*4.61,s*1.983,1.112,.352,.599,.613,'iron')
                box(t*5.485,s*1.983,1.112,.193,.61,.603,'iron')
            box(0,s*1.769,5.165,.489,.48,8.37,'timber')
            for z in (6.88,7.14,8.81,9.12):
                box(0,s*1.769,z,.569,.583,.146,'iron')
            box(0,s*1.862,4.714,6.414,.416,.36,'pine')
            banner(0,s*2.222,4.652,1.125,2.364)
            beam((s*4.62,-2.947,.981),(s*4.62,2.947,.981),.2,'timber',8)
            box(s*5.87,0,1.15,.38,4.232,.409,'oak')
            for k in range(5):
                box(s*(.455+k*1.087),0,.953,1.049,3.589,.177,'timber')
        beam((0,-2.411,8.921),(0,2.411,8.921),.31,'iron',12)
        bar((-2.712,0,6.543),(8.64,0,16.5),.599,.617,'oak')
        for k in (-2.59,-2.31,-.743,-.387,.422,.824,7.77,8.112,8.47):
            bar((k,0,8.921+.877*k),(k+.118,0,8.921+.877*(k+.118)),.672,.696,'iron')
        # Hanging ballast caisson with paired strap irons.
        for s in (-1,1):
            bar((-2.585,s*.4,6.626),(-2.585,s*.981,3.373),.212,.156,'iron')
            box(-2.585+s*.91,0,3.599,.144,2.244,2.648,'iron')
        beam((-2.585,-.57,6.626),(-2.585,.57,6.626),.208,'iron',9)
        for j in range(6):box(-2.585,0,2.613+j*.39,2.591,2.1,.374,'pine')
        for z in (2.52,4.705):box(-2.585,0,z,2.739,2.214,.175,'iron')
        # Sling and windlass.
        for s in (-1,1):
            beam((8.587,s*.187,16.493),(5.63,s*.385,3.276),.054,CORD)
            beam((5.63,s*.385,3.276),(4.596,s*.157,2.36),.095,'timber')
        ball(5.159,0,2.644,.624,.411,.483,'rock',9)
        beam((4.44,-2.846,2.26),(4.44,2.846,2.26),.262,'timber',12)
        for i in range(11):
            j=(i-5)*.112
            beam((4.44,j,2.26),(4.44,j+.089,2.26),.319,CORD,10)
        for s in (-1,1):
            box(4.438,s*1.992,1.737,.33,.38,1.978,'timber')
            box(4.438,s*2.775,2.276,.145,.159,1.603,'iron')
            beam((4.438,s*2.728,2.917),(4.438,s*3.116,2.917),.082,'oak',6)


def _cannon(x,y):
    with frame(x,y,0,-pi/2):
        block(-.456,0,4.562,2.92)
        for s in (-1,1):
            bar((-2.716,s*.571,.24),(.94,s*.571,1.176),.51,.29,'oak')
            _wheel(0,s*1.065,.987,.987)
            for j in range(6):
                box(j*.516-2.371,s*.571,.311+j*.132,.134,.376,.596,'iron')
        beam((0,-1.469,.973),(0,1.469,.973),.15,'iron',10)
        beam((-1.657,0,1.064),(2.06,0,2.042),.546,BRONZE,16,.346)
        for u in (-1.55,-1.272,-.47,-.24,1.58,1.787,1.951):
            r=.539-u*.039
            beam((u,0,1.502+u*.262),(u+.109,0,1.53+u*.262),r,'iron',14)
        beam((2.063,0,2.045),(2.113,0,2.058),.278,'iron',14)
        ball(-1.677,0,1.031,.255,.351,.334,'gold',8)
        for j in range(3):
            for k in range(3-j):ball(1.29+.527*k+.257*j,2,.255+.431*j,.269,.268,.264,'iron',7)
        block(1.774,2,1.58,.52)


def _target(x,y,a):
    with frame(x,y,0,a):
        block(0,.4,1.96,1.86)
        for s in (-1,1):bar((s*.79,0,.012),(0,0,2.59),.129,.122,'oak')
        bar((0,1.256,.013),(0,.037,2.426),.149,.132,'oak')
        for j,(r,m) in enumerate(((1.032,SAND),(.936,'linen'),(.761,'red'),(.587,'navy'),(.349,'linen'),(.209,'red'),(.1,'gold'))):
            d=-.213-j*.018
            beam((0,d,1.857),(0,.15 if j==0 else d+.023,1.857),r,m,16)
        for dx,h in [(.025,1.89),(-.424,2.29),(.26,1.67)]:
            beam((dx,-.285,h),(dx+.134,-1.049,h-.153),.025,'timber',5)
            beam((dx+.134,-1.049,h-.153),(dx+.092,-.913,h-.123),.064,'red',5,.021)


def _pikes(x,y,a):
    with frame(x,y,0,a):
        block(0,0,4.34,1.22)
        for s in (-1,1):
            box(s*2.06,0,.97,.168,.177,1.94,'timber')
            box(s*2.06,0,.135,.281,1.211,.27,'oak')
            ball(s*2.06,0,1.989,.146,.146,.158,BRONZE,6)
        for z in (.36,1.56):box(0,0,z,4.121,.143,.194,'oak')
        for j in range(8):
            q=(j-3.5)*.467
            beam((q,0,.132),(q,-.24,3.448),.047,'oak',6)
            beam((q,-.24,3.421),(q,-.241,3.933),.12,STEEL,4,.003)
            beam((q,-.24,3.355),(q,-.24,3.46),.082,'gold',6)
        for j in range(-1,2):_badge(j*1.22,-.295,.978,.554,'red' if j==0 else 'navy')


def _court():
    group('March • Ordnance Park')
    for x in (-3.391,3.391):
        box(x,0,-.014,.122,89.88,.043,'shade')
        for y in (-39,-19,0,19,39):
            with frame(x*1.501,y):
                cyl(0,0,.439,.38,.878,'stone',8,.292)
                cyl(0,0,1.692,.113,1.83,'iron',8,.068)
                lantern(0,0,2.817)
                block(0,0,.694,.694)
    box(-22.47,-23.84,-.047,34.264,36.15,.093,'gravel')
    for x,y,a in ((-13.816,-22.4,pi*.46),(-29.657,-23.54,pi*.531)):
        _trebuchet(x,y,a)
    for x in (-14,-30):
        _pikes(x,-9,0)
    box(-14.133,16.54,-.038,14.927,33.01,.08,'grass')
    for x in (-18.63,-14.24,-9.856):
        box(x,16.42,-.031,2.24,29.935,.077,'gravel')
        _target(x,29.13,0)
        for t in (3,9,15,21):
            box(x,t,.01,2.71,.082,.02,'light')
    for s in (-1,1):
        x=-14.218+s*6.572
        for y in (4,16,29):
            box(x,y,.764,.206,.213,1.53,'timber')
            block(x,y,.24,.24)
        for h in (.71,1.18):
            box(x,16.52,h,.177,25.16,.152,'oak')
        block(x,16.52,.179,25.152)
    group('March • Tournament Green')
    box(22,-14.66,-.056,32.41,33.1,.111,'gravel')
    cyl(22,-13,-.052,10.438,.117,'light',64)
    cyl(22,-13,-.045,10.12,.122,'gravel',64)
    cyl(22,-13,.009,4.29,.039,'light',48)
    cyl(22,-13,.022,4.06,.022,'gravel',48)
    for i in range(12):
        a=i*pi/6
        u,v=22+11.32*cos(a),-13+11.32*sin(a)
        if i in (3,9):continue
        cyl(u,v,.988,.094,1.976,'timber',8)
        cyl(u,v,1.861,.141,.158,'gold',8,.08)
        block(u,v,.248,.248)
        if i in (0,2,4,6,8,10):
            flag(u,v,1.89,.855)
        else:
            beam((u-1.17*sin(a),v+1.17*cos(a),1.473),(u+1.17*sin(a),v-1.17*cos(a),1.473),.098,'oak',6)
            cyl(u,v,1.445,.304,.92,SAND,10,.22)
            ball(u,v,2.061,.236,.236,.286,'timber')
            block(u,v,.649,2.62,a)
    for c in (10,17,29): _cannon(c,-35.77)
    for s in (-1,1):
        _pikes(22+s*8.35,4,0)
        garden.bed(22+s*8.521,.85,0,6,1.39)
        for t in (3.12,38.26):
            garden.tree(22+s*14.55,t,0,1.312,2)
    for x,y in [(-34,-40),(-26,-40),(-11,-38.29),(-12,38.32),(-26,38.7),(-28,7.62)]:
        garden.tree(x,y,0,1.21,1 if x==-26 else 0)


def build(manor,start):
    group('March • Garrison')
    for j,y in enumerate((0,15,30)):
        manor(start+j,-30,y,pi/2,8.42,8.69)
        group('March • Garrison')
    _court()
    group('March • Banner Hall')
    with frame(22,12):
        _hall_shell()
        _hall_interior()
