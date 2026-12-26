"""Finishing work for seven interiors in the Southern Isles and Western Marches.

All positions are in the architectural plan's native coordinates. Most objects
are hung or placed on counters already protected by their room's collision map.
"""
from atelier import *
from expansion import PLOTS
from marches import NEIGHBOURHOODS

PATINA = 'copper'
CREAM = 'linen'
STEEL = '#93979a'
PORCELAIN = '#dad9c7'
COBALT = '#28455b'
BEESWAX = '#ddb982'


def _band(x, y, z, r, t, m, n=32):
    # A horizontal band inset into a floor, carpet or countertop.
    for i in range(n):
        a, b = i*tau/n, (i+1)*tau/n
        face([(x+k*cos(q), y+k*sin(q), z)
              for q,k in ((a,r),(b,r),(b,r-t),(a,r-t))], m)


def _dial(x,y,z,r,mat,n=12):
    # A cast rim carrying a radiating engraved flower. Normal points south.
    with frame(x,y,z):
        beam((0,0,0),(0,-.045*r,0),r,mat,24)
        beam((0,-.045*r,0),(0,-.069*r,0),.913*r,'gold',24)
        beam((0,-.069*r,0),(0,-.084*r,0),.858*r,mat,24)
        for i in range(n):
            a=tau*i/n
            def point(k,v):
                return (k*r*cos(a+v),-.087*r,k*r*sin(a+v))
            face([point(.16,0),point(.51,-1.59/n),point(.79,0),point(.51,1.59/n)],'gold')
        beam((0,-.087*r,0),(0,-.147*r,0),r*.179,'gold',10,r*.13)


def _star(x,y,z,r,m1,m2,n=8):
    for i in range(n):
        with frame(x,y,z,tau*i/n):
            for s,m in ((-1,m1),(1,m2)):
                face([(0,0,0),(r*.121*s,r*.31,0),(0,r*(1 if i%2==0 else .719),0)],m)


def _bracket(x,y,z,h=1.):
    # Oil-cup, candle and tapered flame. z is the top of the shelf.
    with frame(x,y,z):
        cyl(0,0,.029,.15,.055,'gold',10,.103)
        cyl(0,0,.155*h,.037,.273*h,'iron',7)
        cyl(0,0,.308*h,.041,.082*h,'gold',10,.113)
        cyl(0,0,.449*h,.057,.216*h,CREAM,10)
        cyl(0,0,.576*h,.011,.047*h,'timber',5)
        cyl(0,0,.624*h,.032,.133*h,'glow',6,.004)


def _folio(x,y,z,a=0):
    # Laid-open ledger, leafed cloth boards, and a fine page ruling.
    with frame(x,y,z,a):
        box(0,0,.018,.662,.45,.035,'navy')
        for s in (-1,1):
            box(s*.163,0,.037,.302,.425,.052,'linen')
            for j in range(7):
                w=.142+(.07 if j%3 else .025)
                box(.16*s,.123-j*.043,.064,w,.008,.002,'timber')
        beam((0,-.244,.026),(0,.241,.026),.023,'gold')
        box(.286,.035,.072,.024,.567,.014,'red')


def _crown_panel(x,y,z,r,m='navy'):
    # Low-relief cartouche with chamfered points and a gilt edge.
    with frame(x,y,z):
        for k,t,mat in ((1,0,'timber'),(.96,-.026,'gold'),(.92,-.049,m)):
            solid([(r*k*u,r*k*v) for u,v in ((-.75,-.76),(-.56,-1.),
                   (.56,-1),(.75,-.76),(.75,.76),(.56,1),(-.56,1),(-.75,.76))],
                  t-.027,t+.012,mat)
        _dial(0,-.078,0,.46*r,m,8)


def _vendanges():
    group('Interiors • Vendanges • The private vintage')
    # A deep oak reserve cabinet fills both spaces between the rear windows.
    for side in (-1,1):
        with frame(1.9*side,11.666):
            box(0,-.033,1.999,1.47,.146,2.82,'timber')
            for x in (-.731,.731):
                box(x,-.151,1.977,.119,.325,2.91,'oak')
                for h in (.567,3.36): box(x,-.233,h,.18,.229,.117,'gold')
            for k in range(5):
                z=.518+k*.566
                box(0,-.194,z,1.51,.415,.069,'oak')
                box(0,-.406,z,.245,.014,.052,'gold')
                for i in range(4):
                    with frame((i-1.5)*.319,-.22,z+.036):
                        col=('#2f3e31','#4d3031','#253931')[(i//2+k)%3]
                        cyl(0,0,.121,.082,.241,col,7)
                        cyl(0,0,.279,.082,.079,col,7,.039)
                        cyl(0,0,.371,.034,.113,col,7)
                        cyl(0,0,.414,.038,.062,'red' if i%2 else 'gold',7)
                        box(0,-.08,.16,.113,.012,.089,'linen')
            box(0,-.171,3.42,1.734,.455,.146,'timber')
            _crown_panel(0,-.139,3.86,.387,'red')
        # Serving chargers and actual fruit at each setting.
        with frame(side*4.03,3.11):
            for sx in (-1,1):
                for yy in (-1.46,.11,1.49):
                    cyl(sx*.43,yy,1.02,.109,.023,'pine',9,.093)
                    for j in range(2):
                        ball(sx*.42+.037*j,yy+.079*j,1.062,.05,.055,.04,
                             'rose' if j==1 else 'leaf',6)
            for yy in (-1.087,1.001):
                cyl(0,yy,1.046,.183,.092,'gold',12,.211)
                for j in range(6):
                    a=tau*j/6
                    ball(.124*cos(a),yy+.124*sin(a),1.129,.064,.064,.064,'ochre',6)
                ball(.005,yy,1.159,.09,.09,.079,'rose',7)
        _bracket(side*1.92,9.314,1.186)
        _bracket(side*3.417,9.617,1.186,.77)
        with frame(side*5.83,-1.72,0,pi):
            # Bacchic swag pinned to the inside of the entrance wall.
            box(0,-.028,2.43,5.92,.115,2.816,'timber')
            box(0,-.116,2.43,5.68,.042,2.648,'red')
            for k in range(-4,5):
                u=k*.574
                h=3.573-.514*(1-(k/4)**2)
                _dial(u,-.141,h,.138,'copper',6)
                if k!=-4:
                    p=3.573-.514*(1-((k-1)/4)**2)
                    beam((u,-.146,h),(u-.574,-.146,p),.033,'gold',5)
            for k in (-1,0,1):
                with frame(1.438*k,-.196,2.622+.14*abs(k)):
                    for row in range(4):
                        for j in range(4-row):
                            ball((j-(3-row)*.5)*.178,-.04*(row%2),-.179*row,.095,.068,.118,
                                 'gold' if k else 'copper',6)
                    for s in (-1,1):
                        face([(0,0,.067),(.26*s,0,.313),(.542*s,0,.174),(.348*s,0,.079)],'sage')
            for k in range(21):
                box(0.269*(k-10),-.109,1.036,.028,.04,.135,'gold')
    _folio(.406,9.212,1.185,-.196)
    for j in range(8):
        with frame(0,-.63+1.23*j,.061):
            _star(0,0,0,.352,'gold','linen')
            for s in (-1,1):box(s*1.36,0,0,.251,.251,.009,'gold',pi/4)


def _mill():
    group('Interiors • The mill • Tools of the millwright')
    # Three sieves, each woven in two directions and bound in oak.
    with frame(0,5.394,3.24):
        box(0,-.083,.44,3.83,.13,.168,'timber')
        for j,r in enumerate((.46,.556,.47)):
            with frame((j-1)*1.223,-.124,-.033 if j==1 else .019):
                beam((0,0,.338),(0,-.306,.427),.048,'iron',6)
                for i in range(18):
                    a,b=tau*i/18,tau*(i+1)/18
                    def rim(k,v):return (r*cos(k),v,r*sin(k))
                    bar(rim(a,-.177),rim(b,-.177),.089,.164,'oak')
                    beam(rim(a,-.271),rim(b,-.271),.018,'gold',5)
                for j in range(-5,6):
                    v=r*j/6
                    k=sqrt(r*r-v*v)
                    bar((-k,-.183,v),(k,-.183,v),.024,.022,'pine')
                    bar((v,-.204,-k),(v,-.204,k),.024,.022,'pine')
    # Short and long wooden paddles, pegs and a rack of dried ears of grain.
    for s in (-1,1):
        with frame(s*5.39,.245,0,-s*pi/2):
            for z in (1.94,3.267):
                box(0,-.061,z,3.516,.104,.209,'timber')
            for j in range(5):
                with frame(.698*(j-2),-.173,0):
                    z=.632+.154*(j%3)
                    beam((0,0,z+.537),(0,0,3.641),.056,'oak',7,.043)
                    solid([(-.194,z),(.194,z),(.21,z+.45),(.081,z+.66),(-.081,z+.66),
                           (-.21,z+.45)],-.075,.014,'pine')
                    box(0,-.077,z+.046,.396,.049,.059,'iron')
                    for t in (-1,1):
                        beam((.109*t,0,3.318),(.109*t,-.161,3.318),.037,'iron',6)
            for j in range(5):
                with frame((j-2)*.71,-.249,3.966):
                    cyl(0,0,-.03,.045,.431,'oak',6)
                    for k in range(7):
                        q=(k-3)*.048
                        r=.152*(k%3)/3
                        angle=.84*k
                        p=(q,-r,-.429-.167*cos(angle))
                        beam((0,0,.11),p,.012,'ochre',5)
                        beam(p,(q*1.34,-1.37*r,p[2]-.268),.031,BEESWAX,5,.009)
                    cyl(0,0,-.05,.09,.066,'red',9)
        # Paired hanging rope loops beside the main power transmission.
        with frame(s*3.784,-.89,0):
            for i in range(13):
                t=tau*i/13
                beam((.164*cos(t),.095*sin(t),2.041),(.164*cos(t),.095*sin(t),2.432),
                     .015,'pine',5)
            for z in (2.022,2.441):
                box(0,.152,z,.422,.479,.101,'iron')
            for z in (1.07,1.18,1.29):
                box(0,.151,z,.311,.331,.048,'gold')
    # Woven wheat strip on the entry boards.
    box(0,-3.81,.052,2.09,2.728,.018,'navy')
    for s in (-1,1):
        box(s*.914,-3.81,.067,.039,2.672,.008,'gold')
        box(s*.83,-3.81,.066,.021,2.672,.008,'linen')
        for j in range(8):
            y=-4.68+j*.234
            face([(0,y,.076),(.498*s,y+.146,.076),(.552*s,y+.312,.076),
                  (.161*s,y+.194,.076)],'gold')
    box(0,-3.92,.077,.041,2.224,.009,BEESWAX)


def _mariners():
    group('Interiors • Beacon • Chart room')
    # Full-height portolan chart showing an island chain and its bearings.
    with frame(0,6.698,3.448):
        box(0,-.058,0,6.118,.145,4.726,'oak')
        box(0,-.152,0,5.91,.064,4.53,'gold')
        box(0,-.192,0,5.817,.044,4.405,'navy')
        for k in range(-6,7):box(k*.423,-.218,0,.013,.006,4.29,'copper')
        for k in range(-4,5):box(0,-.219,k*.477,5.724,.007,.013,'copper')
        rng=random.Random(318)
        for (x,z,r,t) in [(-2.23,-.12,.42,1.51),(-1.19,-1.42,.638,.35),
                          (1.91,-.331,.652,.98),(.01,.386,.859,.736),
                          (.529,-1.145,.352,.796),(-1.192,1.19,.344,.318)]:
            points=[(a,r*rng.uniform(.76,1.18)) for a in [i*tau/27 for i in range(27)]]
            for k,y,mat in ((1.086,-.225,'gold'),(1.,-.23,CREAM)):
                face([(x+v*k*cos(a),y,z+t*v*k*sin(a)) for a,v in points],mat)
            for u,v in points[::3]:
                h=x+v*.663*cos(u)
                b=z+t*v*.692*sin(u)
                face([(h-.053,-.232,b),(h,-.232,b+.108),(h+.051,-.232,b)],'shade')
        _dial(1.922,-.242,1.364,.58,'navy',16)
        _dial(-2.041,-.242,-1.42,.274,'copper',8)
        points=[(-2.615,1.377),(-1.24,.333),(-.64,-.81),(.758,-.47),(.778,.94),(1.675,.66)]
        for i,(x,z) in enumerate(points):
            if i:beam((points[i-1][0],-.268,points[i-1][1]),(x,-.268,z),.022,'red',5)
            ball(x,-.275,z,.056,.036,.055,'gold',6)
        for s in (-1,1):
            box(0,-.156,s*2.293,6.252,.259,.137,'timber')
            box(s*3.009,-.173,0,.126,.284,4.66,'timber')
    # A brass chain of maritime signal pennants on the crossing beams.
    for s in (-1,1):
        for i in range(3):
            # Hang the inner pair from the rear beam, above the exhibits
            # and clear of the keeper's stair to the lighthouse.
            with frame(s*(5.16+2.504*i),3.085 if i==0 else -2.915,6.867):
                beam((-.997,0,-.304),(.997,0,-.304),.038,'gold',6)
                for t in (-1,1):beam((t*.674,0,0),(t*.674,0,-.332),.024,'iron',5)
                for j in range(4):
                    u=-.81+.406*j
                    h=-2.18+.09*i
                    mat=('linen','red','navy','ochre')[(i+j)%4]
                    def point(t,k):return (u+.406*t,-.019*sin(k*pi)-.154*k,h*k-.302)
                    face([point(jj,kk) for jj,kk in ((0,0),(1,0),(1,.5),(0,.5))],mat)
                    face([point(jj,kk) for jj,kk in ((0,.5),(1,.5),(1,1),(0,1))],
                         ('red','navy','linen','ochre')[(j-i)%4])
                box(0,-.103,h-.312,1.713,.141,.074,'gold')
        # A shot rack behind the cannon carriages.
        block(s*8.89,-5.625,1.51,.627)
        for i in range(4):
            x=s*(8.34+i*.357)
            for j in range(2):
                box(x,-5.776+j*.308,.072,.29,.209,.071,'timber')
                ball(x,-5.776+j*.308,.233,.148,.148,.146,'iron',8)
        for y in (-5.933,-5.298):box(s*8.89,y,.106,1.516,.087,.125,'oak')
    for y,a in [(6.718,0),(-6.718,pi)]:
        with frame(0,y,0,a):
            box(0,-.026,6.089,25.21,.117,.609,'timber')
            for x in (-10.708,-8.923,-7.011,-5.014,5.014,7.011,8.923,10.708):
                _dial(x,-.085,6.089,.39,'navy' if y>0 else 'copper')
    for x in (-10.417,-7.748,-5.079,5.079,7.748,10.417):
        for y in (-5.39,4.36):
            _star(x,y,.04,.831,'gold','copper')
            _band(x,y,.042,.907,.046,'gold')
    for j in (0,1):
        _band(0,-3.95,.039,2.18+.148*j,.051,'copper' if j else 'gold',64)
    for s in (-1,1):
        # Rich walnut wainscoting and raised panels beneath the casements.
        for y in (-6.671,6.671):
            x=7.416*s
            box(x,y,.547,9.441,.122,1.013,'timber')
            box(x,y,.998,9.561,.189,.101,'oak')
            for i in range(8):
                box(x+(i-3.5)*1.17,y*.987,.543,1.066,.071,.725,'oak')


def _armoury():
    group('Interiors • Armoury • Order of the Forge')
    for side in (-1,1):
        # Hammered shields and axes displayed over the southern racks.
        with frame(side*6.42,-8.674,0,pi):
            box(0,-.094,4.406,6.526,.164,3.712,'timber')
            for j in (-1,0,1):
                with frame(j*2.11,-.199,4.641):
                    box(0,-.014,0,2.019,.056,3.418,'navy' if j else 'red')
                    for dx in (-.927,.927):
                        box(dx,-.068,0,.034,.041,3.312,'gold')
                    for s in (-1,1):
                        beam((s*.796,-.118,1.372),(-s*.779,-.118,-1.381),.053,'oak',7)
                        solid([(s*x,z) for x,z in ((.61,1.14),(.44,1.48),(.021,1.39),
                            (.17,.903),(.399,.78))],-.172,-.094,STEEL)
                    _dial(0,-.193,0,.761,'iron',10)
                    ball(0,-.294,0,.18,.131,.18,STEEL,10)
                    for k in range(12):
                        a=tau*k/12
                        ball(.727*cos(a),-.236,.727*sin(a),.033,.028,.033,'gold',5)
        # Leather aprons with hammer loops, suspended on structural posts.
        for y in (-3.958,.517,4.914):
            with frame(side*9.49,y,0,-side*pi/2):
                box(0,.118,2.113,.713,.21,.188,'oak')
                for s in (-1,1):
                    beam((s*.272,.114,2.137),(s*.272,-.094,2.137),.033,'iron')
                    bar((s*.272,-.043,2.139),(s*.16,-.061,1.844),.057,.023,'oak')
                solid([(-.17,1.868),(.17,1.868),(.3,1.433),(.343,.524),(-.343,.524),(-.3,1.433)],
                      -.086,-.041,'oak')
                box(0,-.109,1.384,.658,.057,.104,'timber')
                box(.091,-.145,1.392,.126,.023,.079,'gold')
                box(0,-.117,1.03,.34,.061,.273,'timber')
                box(0,-.151,1.156,.34,.047,.062,'pine')
                for x in (-.123,.123):ball(x,-.185,1.154,.019,.016,.019,'gold',5)
        for y in (-3.958,.517,4.914):
            with frame(side*6.611,y-.209,5.84):
                box(0,0,.361,.51,.26,1.155,'iron')
                _dial(0,-.136,0,.362,'red')
    # Long iron chain and balancing hanging hooks; forged ring lanterns.
    for y in (-3.958,.517):
        with frame(0,y,4.621):
            beam((0,0,2.01),(0,0,.667),.047,'iron',6)
            for i in range(12):
                with frame(0,0,0,i*tau/12):
                    bar((1.121,-.302,0),(1.121,.302,0),.136,.102,'iron')
                    if i%3==0: beam((1.121,0,0),(0,0,.879),.031,'iron')
                    else: _bracket(1.121,0,.068,.793)


def _ceramics():
    group('Interiors • Delft • Crockery and lace')
    # A display of painted chargers and floral glazed reliefs on the back bar.
    for i in range(-4,5):
        with frame(i*1.722,14.446):
            for j in range(3):
                z=.93+1.02*j
                for side in ((-1,1) if j%2 else ((-1 if i%2 else 1),)):
                    x=side*.558
                    beam((x,.19,z),(x,.114,z),.214,COBALT,14,.251)
                    beam((x,.112,z),(x,.099,z),.219,PORCELAIN,14,.189)
                    for n in range(6):
                        a=n*pi/3
                        face([(x,.094,z),(x+.111*cos(a-.33),.094,z+.111*sin(a-.33)),
                              (x+.167*cos(a),.094,z+.167*sin(a)),
                              (x+.111*cos(a+.33),.094,z+.111*sin(a+.33))],COBALT)
                    box(x,.009,z-.185,.381,.06,.05,'oak')
            box(0,.12,.361,1.615,.128,.121,'gold')
    for s in (-1,1):
        for y in (2.73,7.29):
            with frame(s*5.6,y):
                for x in (-.875,.875):
                    for yy in (-.35,.35):
                        with frame(x,yy,.907):
                            box(.292,0,.022,.121,.26,.022,'linen',.107)
                            box(.292,0,.038,.032,.26,.022,'gold',.107)
                            box(-.321,0,.021,.023,.257,.029,STEEL)
                            ball(-.314,.13,.027,.04,.066,.014,STEEL,6)
                            cyl(-.492,-.01,.146,.084,.292,COBALT,8,.114)
                            cyl(-.492,-.01,.294,.118,.024,'gold',8)
                            cyl(-.492,-.01,.305,.094,.014,'timber',8)
                            ball(0,0,.106,.112,.088,.05,'pine',6)
        with frame(s*5.736,.27,2.84,pi):
            # Upholstered oak panels with hand-laid glazed tiles.
            box(0,-.016,0,5.923,.146,3.291,'timber')
            for j in range(7):
                x=(j-3)*.798
                for k in range(4):
                    z=(k-1.5)*.752
                    box(x,-.11,z,.757,.087,.719,PORCELAIN if (k+j)%2 else COBALT)
                    face([(x,-.156,z+.248),(x+.249,-.156,z),(x,-.156,z-.248),(x-.249,-.156,z)],
                         COBALT if (k+j)%2 else PORCELAIN)
            _dial(0,-.166,0,1.17,'navy')
        _bracket(2.578*s,11.15,1.177)
        _bracket(6.185*s,11.06,1.177,.72)
    _folio(.697,11.205,1.178,.094)


def _spring():
    group('Interiors • Laurel spring • Mosaic and travertine')
    # The niche wall is a raised scallop mosaic under a Roman gilded shell.
    with frame(0,13.467):
        arch(0,0,.281,8.29,7.209,.175,'navy')
        trim(0,-.079,.281,8.29,7.209,.207,.21,'gold')
        for i in range(-9,10):
            with frame(.409*i,-.189):
                h=4.231+2.317*sqrt(1-(i/10)**2)
                bar((0,0,.397),(0,0,h),.102,.076,'copper')
                for j in range(6):
                    z=.498+j*.41
                    face([(0,-.043,z),(.191,-.043,z+.19),(0,-.043,z+.398),(-.191,-.043,z+.19)],
                         'gold' if (i+j)%2 else 'marble')
        for i in range(19):
            a=i*pi/18
            beam((0,-.431,3.456),(3.228*cos(a),-.302,3.456+3.228*sin(a)),.094,
                 'gold' if i%2 else 'marble',8,.157)
        _dial(0,-.447,3.473,1.122,'copper',16)
    for side in (-1,1):
        # Tide-line marquetry and hanging moss beneath the vault.
        for k in range(32):
            with frame(side*4.947,.882+.374*k,.029,pi/4):
                box(0,0,0,.256,.256,.012,'copper' if k%2 else 'marble')
                box(0,0,.009,.119,.119,.012,'gold')
        for y in (1.27,5.11,9.52,13.15):
            with frame(6.551*side,y,0):
                for z in (.274,3.741,3.934):
                    cyl(0,0,z,.332,.094,'copper',12)
                for j in range(9):
                    a=tau*j/9
                    beam((.286*cos(a),.286*sin(a),.416),(.286*cos(a),.286*sin(a),3.8),
                         .044,'light',6)
        for i in range(24):
            x=side*(5.71+.272*sin(7*i))
            y=1.33+i*.46
            top=4.44+sqrt(6.75**2-x*x)*.61
            for j in (0,1):
                cyl(x+j*.173,y+.093*j,top-.285,.017,.91+.431*sin(i*1.23+j),'shade',6,.172)
    for j in range(54):
        with frame(0,9.14,.029,j*tau/54):
            m=('copper','marble','navy')[j%3]
            face([(3.28,-.176,0),(3.67,0,0),(3.28,.176,0)],m)
    for x,y,r in [(0,3.14,1.91),(-4.109,7.288,.551),(4.109,7.288,.551)]:
        _band(x,y,.032,r,.113,'copper')
        _band(x,y,.033,r*.904,.052,'gold')
        _star(x,y,.034,r*.89,'marble','copper',16)


def _laboratory():
    group('Interiors • College of the Azure Star • The Table of Measures')
    # Paired pans and finely engraved beam scales on all six laboratory benches.
    for s in (-1,1):
        for y in (5.79,12.42,19.28):
            with frame(s*5.13,y,0,(1-s)*pi/2):
                with frame(1.179,.563,1.079):
                    cyl(0,0,.044,.206,.078,'oak',12,.163)
                    cyl(0,0,.116,.132,.103,'gold',10,.051)
                    cyl(0,0,.592,.035,.945,'gold',8)
                    ball(0,0,1.088,.071,.067,.103,'gold',8)
                    beam((-.524,0,.939),(.524,0,1.043),.028,'gold',6)
                    for sign in (-1,1):
                        with frame(sign*.49,0,.453+sign*.051):
                            for j in range(3):
                                a=j*tau/3
                                beam((.148*cos(a),.148*sin(a),0),(0,0,.543),.01,'iron',5)
                            cyl(0,0,-.037,.109,.081,'copper',10,.179)
                            cyl(0,0,.005,.184,.023,'gold',10)
                            cyl(0,0,.051,.071,.074,'iron',6,.045)
                _folio(-.861,-.486,1.08,.012)
                for i in (0,1):
                    x=-1.963+i*.158
                    beam((x,-.483,1.162),(x,.33,1.162),.08,'linen',9)
                    beam((x,-.281,1.162),(x,-.24,1.162),.086,'red',9)
        with frame(s*8.937,.342,0,pi):
            for i in range(8):
                x=(i-3.5)*.728
                box(x,-.015,1.238,.692,.11,2.255,'timber')
                box(x,-.1,1.238,.581,.085,2.061,'oak')
                _dial(x,-.155,1.624,.202,'navy',6)
    # A hanging sphere with oblique rings suspended between the two roof beams.
    with frame(0,8,7.511):
        beam((0,0,1.107),(0,0,6.488),.049,'iron',8)
        for j in range(4):
            with frame(0,0,0,j*pi/4):
                def at(i):
                    a=i*tau/24
                    return (1.409*cos(a),0,1.409*sin(a))
                for i in range(24):
                    beam(at(i),at(i+1),.044,'gold' if j%2 else 'copper',5)
                ball(*at(4+j),.155,.155,.155,'glow',7)
        ball(0,0,0,.624,.624,.624,'glass',12)
        beam((0,0,-.619),(0,0,1.477),.055,'gold',7)
    for j in range(24):
        with frame(0,18.48,.047,j*pi/12):
            m='gold' if j%3 else 'copper'
            face([(-.265,3.01,0),(.265,3.01,0),(0,3.557,0)],m)


def build():
    # Each offset below is measured from the current plot's origin, before
    # the world-scale conversion in the export pipeline.
    rooms={
        'winery':(0,0,_vendanges),
        'mill':(0,2,_mill),
        'lighthouse':(0,0,_mariners),
        'armoury':(0,0,_armoury),
        'pottery':(-22,4,_ceramics),
        'aqueduct':(22,0,_spring),
        'college':(-22,7,_laboratory)
    }
    for key,x,y in [*PLOTS,*NEIGHBOURHOODS]:
        if key in rooms:
            dx,dy,decorate=rooms[key]
            with frame(x+dx,y+dy):
                decorate()
