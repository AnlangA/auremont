"""Potters' village, the Delft Pitcher and the three bottle ovens."""
from atelier import *
import atelier
import stairs
import garden

AZURE = '#284f91'
CELADON = '#64aaa6'
PORCELAIN = '#e8e6d5'
CLAY = '#a45034'
BRICK = '#80402f'
EMBER = '#e76423'

def _lathe(profile, n):
    # Courses share rings, so narrow painted bands follow the neck and shoulder.
    previous=None
    for r,h,m in profile:
        ring=[(r*cos(i*tau/n),r*sin(i*tau/n),h) for i in range(n)]
        if previous is not None:
            for i,p in enumerate(ring):
                face([previous[i-1],previous[i],p,ring[i-1]],m)
        previous=ring
    face(previous,profile[-1][2])

def _jug(x,y,z,s,style):
    body,paint=[(PORCELAIN,AZURE),(CLAY,'linen'),(CELADON,'gold'),(AZURE,PORCELAIN)][style%4]
    bulb=.356 if style%3 else .408
    lip=.24 if style%2 else .148
    with frame(x,y,z):
        p=[(.221,0,body),(.236,.088,paint),(bulb,.335,body),(bulb,.401,paint),
           (bulb*.964,.564,body),(bulb*.944,.61,paint),(.15,.793,body),
           (.14,.903,body),(lip,.947,paint),(lip,.99,body),(lip-.029,.99,paint),
           (lip-.043,.837,'timber')]
        _lathe([(r*s,h*s,m) for r,h,m in p],12)
        if style%3==0:
            for k in (-1,1):
                a=[(k*r*s,0,h*s) for r,h in ((.14,.853),(.367,.814),(.482,.634),(.388,.467))]
                for q,t in zip(a,a[1:]): beam(q,t,s*.035,paint,5)
        if s>.78:
            for i in range(12):
                with frame(0,0,a=i*pi/6):
                    face([(0,-bulb*s,.42*s),(.054*s,-bulb*s,.5*s),
                          (0,-bulb*s,.555*s),(-.054*s,-bulb*s,.5*s)],paint)

def _kiln(x,y,s,a):
    """Bottle-profile brick firing kiln with wrought iron hoops and glowing firebox."""
    with frame(x,y,0,a):
        for i in range(4): block(0,0,s*6.15,s*2.58,i*pi/4)
        _lathe([(s*r,s*h,m) for r,h,m in [
            (3.26,0,'rock'),(3.23,.75,'rock'),(3.35,.96,'shade'),
            (3.21,1.13,'stone'),(3.06,1.2,BRICK),(3.06,5.03,CLAY),
            (2.7,5.7,BRICK),(1.54,7.5,CLAY),(1.18,8.2,BRICK),
            (.903,12.55,CLAY),(1.016,12.72,'iron'),(1.04,13.06,CLAY),
            (.72,13.06,BRICK),(.73,12.12,'iron')]],24)
        for z,r in [(1.14,3.244),(2.78,3.12),(4.74,3.14),(5.46,2.921),
                    (7.82,1.451),(9.16,1.17),(11.82,1.014),(12.57,.96)]:
            cyl(0,0,z*s,r*s,.109*s,'iron',24)
        for j in range(12):
            with frame(0,0,0,tau*j/12):
                box(0,-3.037*s,3.112*s,.089*s,.128*s,3.902*s,'iron')
                for i in (1,2,4,5,6,8,9,10):
                    box((.27 if i%2 else -.25)*s,-3.031*s,(1.176+i*.35)*s,.562*s,.073*s,.295*s,BRICK)
                if j%3==0:
                    arch(0,-2.677*s,4.93*s,.796*s,.984*s,.125*s,'iron')
        for j in range(2):
            with frame(0,0,0,pi*j):
                arch(0,-3.237*s,.12*s,2.132*s,2.74*s,.988*s,'rock')
                trim(0,-3.66*s,.12*s,1.932*s,2.61*s,.26*s,.296*s,'stone')
                arch(0,-3.731*s,.21*s,1.912*s,2.48*s,.027*s,'iron')
                arch(0,-3.753*s,.23*s,1.646*s,2.17*s,.041*s,EMBER)
                arch(0,-3.79*s,.27*s,1.31*s,1.67*s,.046*s,'glow')
                for k in range(-3,4):
                    box(.222*k*s,-3.84*s,1.21*s,.064*s,.062*s,2*s,'iron')
                for z in (1.97,.583): box(0,-3.86*s,z*s,1.92*s,.089*s,.1*s,'iron')
                block(0,-3.424*s,2.34*s,.981*s)
                if j==0:
                    lights.append((*atelier._world(0,-4.1*s,1.374*s),310*s))

def _workshop():
    with frame(22.5,3.08):
        atelier.roof(0,0,19,8)
        for s in (-1,1):
            for x in (-8.3,-4.15,0,4.15,8.3):
                box(x,s*3.15,2.18,.285,.285,4.4,'timber')
                box(x,s*3.15,.419,.583,.55,.86,'rock')
                block(x,s*3.15,.595,.595)
                for sign in (-1,1):
                    if abs(x+sign)<8.4:
                        bar((x,s*3.15,3),(x+sign,s*3.15,4),.166,.157,'oak')
                bar((x,s*4.1,4),(x,0,6.8),.25,.29,'timber')
            box(0,s*3.15,4.01,18.1,.31,.3,'oak')
            box(0,s*4.08,3.99,18.88,.27,.26,'timber')
            face([(-9.4,s*4.14,4.13),(9.4,s*4.14,4.13),(9.4,0,6.954),(-9.4,0,6.954)],'slate')
            for t in (-1,1):
                bar((9.39*t,s*4.18,4.09),(9.39*t,0,6.958),.23,.23,'copper')
        box(0,0,6.989,19,.284,.23,'copper')
        for j in range(-3,4):
            _jug(1.05*j,2.32,0,1.2-(j%3)*.114,j)
        block(0,2.32,7.53,.986)
        for x in (-6,6):
            box(x,0,.605,2.97,1.15,.165,'oak')
            for t in (-1,1):
                box(x+t*1.21,0,.285,.22,.97,.57,'timber')
            block(x,0,2.96,1.18)
            for j in range(-2,3):
                _jug(x+j*.558,0,.689,.596,j+(1 if x>0 else 0))
        # Kick wheels, with clay waiting on each wheelhead.
        for x in (-2.14,2.14):
            for z,r,h,m in [(.14,.568,.125,'timber'),(.54,.086,.913,'oak'),(.99,.429,.106,'pine')]:
                cyl(x,-.6,z,r,h,m)
            _jug(x,-.6,1.043,.47,1)
            block(x,-.6,1.095,1.11)
            cyl(x,.55,.234,.126,.526,'oak',8)
            cyl(x,.55,.53,.349,.125,'pine',12)
            block(x,.55,.516,.516)

def _inn_table(x,y):
    with frame(x,y):
        box(0,0,.832,3.296,1.29,.145,'floor')
        block(0,0,3.29,2.63)
        for s in (-1,1):
            box(1.22*s,0,.403,.25,1.11,.802,'timber')
            box(0,1.08*s,.512,3.074,.457,.108,'oak')
            for t in (-1,1):
                box(1.14*t,1.08*s,.25,.112,.384,.5,'timber')
                cyl(.875*s,.352*t,.923,.236,.034,PORCELAIN,12,.265)
                cyl(.875*s,.352*t,.948,.207,.021,AZURE,12)
        box(0,0,.918,.638,1.276,.024,'red')
        _jug(0,0,.932,.543,0)

def _inn():
    atelier.roof(0,7.9,21.4,16.6)
    # Open vault and textured fieldstone around a real swinging portal.
    portal(0,0,0,3.6,4.35,.51,'stone',21,5.55)
    door('Potters','The Delft Pitcher',0,0,0,3.6,4.35,True)
    trim(0,-.224,0,3.6,4.35,.378,.328,'light')
    trim(0,-.349,.03,3.982,4.494,.227,.085,AZURE)
    box(0,8,.013,21,16,.045,'floor')
    box(0,16,2.772,21,.51,5.55,'stone')
    block(0,16,21,.51)
    for x in (-10.24,10.24):
        box(x,8,2.775,.52,16.1,5.55,'stone')
        block(x,8,.52,16.1)
    # The tavern stair follows the clear aisle beside the dining tables.
    # Above it two return flights reach the guest rooms and gabled attic.
    for x,start,end,base,top in ((8.53,2,11.5,0,5.65),
                                 (5.8,11.5,5.1,5.65,9.41),
                                 (3.94,5.1,11.5,9.41,12.71)):
        stairs.flight(x,start,base,0 if end>start else pi,1.52,abs(end-start),top-base)
        stairs.slab(0,8,top,21.6,17.1,x,(start+end)/2,1.68,abs(end-start))
        for side in (-1,1):
            edge=x+.84*side
            stairs.rail((edge,start,top),(edge,end,top))
        stairs.rail((x-.84,start,top),(x+.84,start,top))
        lights.append((*atelier._world(0,8,top+2.46),710))
    # The overhanging walls and belt courses only run around the perimeter.
    for side in (-1,1):
        for z,h,m in ((7.357,3.82,'plaster'),(10.962,3.4,'sage')):
            box(10.68*side,8,z,.24,17.1,h,m)
            box(0,8+8.43*side,z,21.12,.24,h,m)
        for z in (5.51,5.83,9.27,12.57):
            box(10.8*side,8,z,.4,17.53,.278,'timber')
            box(0,8+8.57*side,z,21.2,.39,.278,'timber')
    for j,(u,v) in enumerate(((0,-.55),(10.8,8),(0,16.55),(-10.8,8))):
        with frame(u,v,0,j*pi/2):
            extent=10.7 if j%2==0 else 8.41
            n=6 if j%2==0 else 4
            step=extent*2/n
            for i in range(n+1):
                x=i*step-extent
                box(x,0,9,.198,.255,7.2,'timber')
                if i<n:
                    u=x+step*.5
                    for z in (6.46,9.92):
                        window(u,-.097,z,1.17,1.97)
                        for s in (-1,1):
                            box(u+s*.977,-.175,z+.89,.527,.154,1.66,AZURE)
                            bar((u+s*step*.498,-.122,z+.1),(u+s*(step*.5-.919),-.122,z+2.48),.101,.117,'oak')
                    if j%2==1 or j==2 or abs(u)>3.2:
                        window(u,.296,1.41,1.43,2.84)
                        for side in (-1,1):
                            box(u+side*.978,.243,2.783,.213,.271,3.264,'oak')
                            box(u+side*.978,.21,4.393,.324,.379,.187,'timber')
            for x in (-extent+.35,extent-.35):
                box(x,.308,2.718,.446,.491,5.414,'oak')
                for level in (.382,4.831):
                    box(x,.256,level,.556,.547,.63,'shade')
    # Internal oak panelling and porcelain floor inlays.
    for side in (-1,1):
        with frame(side*9.973,8,0,-side*pi/2):
            box(0,0,.674,15.5,.099,1.294,'oak')
            box(0,-.055,1.308,15.63,.147,.139,'pine')
            for j in range(16):
                box(j-.75*10,-.092,.731,.063,.086,1.12,'timber')
            for i in range(4):
                u=(i-1.5)*8.41/2
                trim(u,-.09,1.41,1.43,2.84,.234,.124,'timber')
                box(u,-.111,1.347,2.193,.323,.126,'pine')
        for j in range(14):
            box(1.914*side,j*.706+.332,.049,.303,.303,.019,
                AZURE if j%2 else CELADON,pi/4)
    for x in (-5.6,5.6):
        for side in (-1,1):
            xx=x+side*1.63
            box(xx,-.305,2.737,.256,.242,5.417,'timber')
            box(xx,5.201,2.442,.264,.294,4.83,'timber')
            block(xx,5.2,.283,.314)
        _inn_table(x,2.73)
        _inn_table(x,7.29)
        # Balcony and flower rail
        box(x,-1.181,5.48,9.68,1.57,.266,'oak')
        box(x,-1.921,6.448,9.68,.17,.174,'timber')
        for j in range(20):
            box(x-4.596+j*.483,-1.921,5.978,.116,.132,1.003,'timber')
        for j in range(4):
            u=x-3.61+j*2.41
            box(u,-2.054,6.175,1.81,.487,.415,'oak')
            for k in range(5):
                ball(u-.742+.364*k,-2.044,6.443,.328,.258,.191,'hedge',6)
                ball(u-.742+.364*k,-2.208,6.587,.203,.17,.14,
                     'flower' if (k+j)%2 else 'linen',5)
        lantern(x*.443,-.69,3.14)
        box(x*.443,-.51,3.27,.097,.462,.078,'iron')
    # Roof and two gabled end trusses, traditional scalloped bargeboards.
    for s in (-1,1):
        with frame(0,8+8.703*s,0,0 if s==-1 else pi):
            solid([(-10.76,12.56),(10.76,12.56),(0,20.94)],-.102,.265,'plaster')
            for i in range(-4,5):
                h=7.997-abs(i)*1.677
                box(i*2.12,-.179,12.68+h/2,.218,.188,h,'timber')
            for t in (-1,1):
                bar((0,-.193,12.8),(t*6.1,-.193,16.1),.227,.198,'timber')
                bar((t*10.9,-.2,12.63),(0,-.2,21.11),.314,.369,'timber')
                window(t*2.17,-.277,13.14,1.21,2.32)
            # A blue faience plate on each gable
            for r,y,m in [(1.47,-.426,'gold'),(1.34,-.541,AZURE),(1.15,-.621,PORCELAIN)]:
                beam((0,y,16.84),(0,y+.129,16.84),r,m,32)
            for j in range(10):
                a=j*tau/10
                solid([(r*sin(b),16.84+r*cos(b)) for r,b in
                       ((.019,a),(.64,a-.23),(1.038,a),(.64,a+.23))],-.674,-.619,AZURE)
            box(0,-.19,12.617,21.94,.27,.419,'timber')
        solid([(0,21.024),(11.998*s,11.906),(11.998*s,12.166),(0,21.266)],-1.902,17.89,'tile')
        for y in (-1.923,17.93):
            bar((0,y,21.198),(12*s,y,12.06),.324,.322,'oak')
        box(11.924*s,8,12.11,.244,19.918,.356,'timber')
        for y in (1.5,13.4):
            box(5.517*s,y,17.245,1.187,1.074,6.867,'stone')
            box(5.517*s,y,20.613,1.449,1.311,.304,'light')
            cyl(5.517*s,y,21.212,.419,1.062,CLAY,10)
            cyl(5.517*s,y,21.66,.488,.159,BRICK,10)
    box(0,8,21.269,.35,20.3,.253,'copper')
    # Plastered tavern hall with pendant chandeliers and glazed wares.
    for j in range(4):
        y=2+3.98*j
        stairs.slab(0,y,5.5085,20.77,.297,8.53,6.75,1.68,9.5,'oak',.463)
        if j<3:
            lights.append((*atelier._world(0,y,3.388),850))
            cyl(0,y,4.789,.046,.905,'iron',6)
            cyl(0,y,4.262,1.326,.084,'iron',16)
            for i in range(8):
                a=i*pi/4
                cyl(1.17*cos(a),y+1.17*sin(a),4.493,.074,.413,'glow',6)
    box(0,11.27,.51,13.274,1.236,.994,'oak')
    box(0,11.27,1.079,13.654,1.451,.175,'pine')
    block(0,11.27,13.477,1.349)
    for i in range(-3,4): _jug(i*1.862,11.28,1.175,.597,i)
    for i in range(-4,5):
        x=i*1.722
        box(x,15.218,1.847,1.713,.846,3.659,'timber')
        for j in range(3):
            z=.581+j*1.022
            box(x,14.906,z,1.717,.831,.12,'pine')
            _jug(x,14.699,z+.062,.76,i+j)
    block(0,15.163,15.529,1.33)
    box(0,5.1,.042,3.11,9.371,.012,'red')
    for s in (-1,1):
        box(1.378*s,5.1,.053,.076,9.37,.015,'gold')
        banner(3.167*s,15.527,4.986,1.517,1.268)

def build(manor,start):
    group('March • The Delft Pitcher')
    with frame(-22,4): _inn()
    for i,x in enumerate((-31,-13,22)):
        manor(start+i,x,-26,pi,8.41,8.145)
        group('March • Porcelain Lane')
    box(0,0,-.044,6.1,90,.098,'gravel')
    for s in (-1,1):
        box(3.17*s,0,-.035,.213,90,.088,'shade')
    box(22.67,22.62,-.058,33.6,42.52,.127,'gravel')
    for x,y,scale,angle in ((15,25,1.47,-.25),(29,30,1.86,.088),(32,16,1.05,.242)):
        _kiln(x,y,scale,angle)
    # Firewood rests on short skids, out of the rainwater in the yard.
    for x,y,a in ((14,12,.04),(23,22,-.084),(32,37,.07),(-31.6,21.22,0)):
        with frame(x,y,0,a):
            block(0,0,4.28,1.603)
            for dx in (-1.63,1.63):
                box(dx,0,.118,.198,1.887,.228,'timber')
            for j in range(5):
                for k in range(12-j):
                    u=k*.35+j*.175-1.925
                    z=.375+j*.312
                    beam((u,-.836,z),(u,.841,z),.17,'bark',6)
                    beam((u,-.851,z),(u,-.835,z),.139,'pine',6)
    group('March • The wheelwrights')
    _workshop()
    # Open-air pottery fair with small, displayed amphorae.
    for i in (-1,1):
        for x in (10.719,27.98):
            with frame(x*i,-12.463):
                for s in (-1,1):
                    box(s*2.579,0,1.948,.14,.14,3.917,'oak')
                    box(0,s*.742,.386,5.136,.093,.771,'timber')
                block(0,0,5.413,1.653)
                box(0,0,.856,5.413,1.699,.203,'oak')
                for j in range(8):
                    t=-2.8+j*.7
                    m='linen' if j%2 else AZURE
                    for s in (-1,1):
                        face([(t,0,3.919),(t+.7,0,3.919),(t+.7,s*1.473,3.024),(t,s*1.473,3.024)],m)
                        face([(t,s*1.473,3.024),(t+.7,s*1.473,3.024),
                              (t+.35,s*1.473,2.65)],m)
                    _jug(t+.35,0,.966,.69,j)
                atelier.roof(0,0,5.6,2.9)
    group('March • Kiln gardens')
    for x in (-32.5,-11.5):
        box(x,32,-.041,12.82,18.794,.096,'grass')
        for y in (26.5,36.1): garden.tree(x,y,0,1.38,1 if y<28 else 0)
    for x,y in ((-8,-22),(32,-23),(8,33),(-37,-4)):
        garden.tree(x,y,0,1.21,2)
    for x in (-30,-14,14,30):
        garden.bed(x,-6.872,0,6.214,1.36)
        garden.bed(x,-18.754,0,6.214,1.36)
