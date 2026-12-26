"""Small working objects for the institutions north of the water gates.

All items rest on existing countertops, plinths and benches, hang from the
structure or remain inside blocked areas. The local coordinate systems match
the original architectural plans, including the seat and bench rotations.
"""
from atelier import *
from expansion import PLOTS


def _vessel(x,y,z,r,profile,n=12):
    """A turned pot, running from the foot to the neck in radius units."""
    for (a,t,_),(b,u,mat) in zip(profile,profile[1:]):
        cyl(x,y,z+r*(a+b)*.5,r*t,r*(b-a),mat,n,r*u)


def _fan(x,y,z,r,material):
    for j in range(8):
        a=tau*j/8
        petals=[]
        for angle,rad in ((0,.16),(.23,.52),(0,1.),(-.23,.52)):
            petals.append((x+r*rad*cos(a+angle),y,z+r*rad*sin(a+angle)))
        face(petals,material)
    beam((x,y-.012,z),(x,y+.012,z),r*.203,'gold',8)


def _bouquet(x,y,z,seed):
    rng=random.Random(seed)
    with frame(x,y,z):
        _vessel(0,0,0,.22,[(0,.84,None),(.2,.87,'gold'),(.68,.41,'copper'),
                            (.94,.39,'gold'),(1.89,1.26,'copper'),(2.01,1.34,'gold'),
                            (2.12,1.29,'copper')])
        for j in range(13):
            a=2.4*j
            d=.38*sqrt(j/13)
            u,v=d*cos(a),d*sin(a)
            top=.995-d*.834+rng.random()*.082
            beam((0,0,.44),(u,v,top),.011,'hedge',3)
            for k in (-1,1):
                face([(u*.38,v*.38,.53), (u-.096*sin(a),v+.096*cos(a),.61),
                      (1.43*u+k*.08,1.43*v,.71), (u+.096*sin(a),v-.096*cos(a),.55)],'leaf' if k==1 else 'hedge')
            mat='linen' if j%4==2 else ('red' if j%3 else 'rose')
            for k in range(5):
                b=1.257*k+a
                def bloom(angle,r,h):
                    return (u+cos(angle)*r,v+sin(angle)*r,top+h)
                face([bloom(b,0,-.043),bloom(b-.72,.069,.029),
                      bloom(b,.091,.051),bloom(b+.72,.069,.029)],mat)
            cyl(u,v,top+.026,.032,.095,'ochre',5,.004)


def _harp(s):
    with frame(s*4.465,7.38,1.264,-.56*s):
        box(0,0,.06,1.025,.48,.12,'timber')
        box(0,0,.14,1.086,.52,.041,'gold')
        beam((-.435,0,.16),(-.435,0,2.18),.081,'oak',10,.063)
        for z in (.2,.34,1.89,2.078):
            beam((-.435,0,z),(-.435,0,z+.082),.107,'gold',10,.085)
        ball(-.435,0,2.293,.092,.088,.162,'gold',10)
        solid([(-.082,.158),(.504,.158),(.631,1.744),(.449,1.665)],-.145,.145,'oak')
        bar((-.075,-.15,.189),(.456,-.15,1.676),.036,.047,'gold')
        for i in range(4):
            x=.237+.062*i
            z=.459+.298*i
            beam((x,-.145,z),(x,-.16,z),.052,'timber',10)
        def neck(t):
            return 2.082-.39*t-.196*sin(tau*t)
        for j in range(23):
            t=j/23
            x=t*1.025-.428
            head=neck(t)
            bar((x,0,head),(x+1.025/23,0,neck((j+1)/23)),.119,.164,'oak')
            bar((x,-.086,head+.034),(x+1.025/23,-.086,neck((j+1)/23)+.034),.023,.011,'gold')
            if 2<=j<20:
                release=max(.165,(x+.075)*2.71+.066)
                beam((x,-.11,head),(x,-.112,release),.005,'gold' if j%4 else 'linen',4)
                beam((x,-.079,head-.015),(x,-.122,head-.015),.022,'gold',6)
        # Turned stool ready beside each instrument.
        cyl(.03,-1.09,.512,.31,.103,'timber',16)
        cyl(.03,-1.09,.583,.295,.084,'red',16,.263)
        for j in range(3):
            a=tau*j/3
            beam((.03+.22*cos(a),-1.09+.22*sin(a),.01),
                 (.03+.175*cos(a),-1.09+.175*sin(a),.515),.034,'oak',6,.052)


def _opera():
    for s in (-1,1):
        _harp(s)
        _bouquet(s*6.016,5.994,1.264,19+s)
        _bouquet(s*2.33,5.834,1.264,27+s)
        for i in range(7):
            for j in range(7):
                x=(2.49+i*.976)*s
                y=j*1.221-5.01
                with frame(x,y,0,.048*x):
                    # Small seat badges in gilt-edged recessed panels.
                    box(0,-.408,.929,.151,.021,.076,'gold')
                    box(0,-.422,.93,.125,.011,.051,'timber')
                    if (i*13+j*17+s)%6==0:
                        with frame(.104,-.011,.55,.19*sin(i*4+j)):
                            box(0,0,.009,.21,.292,.015,'linen')
                            box(0,-.001,.021,.217,.295,.009,'navy')
                            box(0,0,.028,.095,.095,.009,'gold',pi*.25)
        # Gilded stage apron inlay.
        for j in range(1,9):
            _fan(s*j*1.32,5.021,.57,.207,'gold')
        # The rear gallery is visible from the stage and the lateral aisles.
        with frame(s*6.54,-10.007,0,pi):
            for j in (-1,0,1):
                x=j*2.42
                arch(x,-.022,1.23,2.02,4.39,.083,'navy')
                trim(x,-.064,1.23,2.02,4.39,.134,.112,'gold')
                _fan(x,-.091,4.57,.641,'gold')
                for k in range(6):
                    xx=x+(k-2.5)*.299
                    z=2.27+.384*cos(k*1.256)
                    box(xx,-.081,1.23+z/2,.289,.069,z,'red')
                    box(xx,-.123,z+1.24,.284,.037,.071,'gold')


def _cascade_basket(x,y,j):
    rng=random.Random(j)
    # Iron baskets carried on the continuous lower eaves beam.
    with frame(x,y,3.14+.12*(j%3)):
        for k in range(3):
            a=k*tau/3
            beam((.488*cos(a),.488*sin(a),.29),(0,0,1.57-.12*(j%3)),.013,'iron',5)
        _vessel(0,0,0,.48,[(0,.325,None),(.59,1.,'copper'),(.684,1.046,'gold'),
                           (.71,.985,'timber')])
        for k in range(13):
            a=2.4*k
            with frame(0,0,.332,a):
                l=.51+rng.random()*.451
                drop=rng.uniform(.29,.89)
                def frond(t,off=0):
                    return (l*(1.-(1-t)**2),off,1.285*t*(1.-t)-drop*t*t)
                for i in range(6):
                    t=i/6
                    u=(i+1)/6
                    for side in (-1,1):
                        off=side*.121*(1-t*.91)
                        face([frond(t),frond(u),frond(u+.04,off*.56),
                              frond(t+.07,off)],'leaf' if (i+k)%4 else 'moss')
                if k%3==1:
                    end=frond(.79)
                    for t in range(4):
                        u=t*tau/4
                        face([end,(end[0]+.092*cos(u-.87),end[1]+.092*sin(u-.87),end[2]-.122),
                              (end[0]+.102*cos(u),end[1]+.102*sin(u),end[2]-.179),
                              (end[0]+.092*cos(u+.87),end[1]+.092*sin(u+.87),end[2]-.122)],
                             'rose' if j%2 else 'linen')


def _conservatory():
    for s in (-1,1):
        for j in range(4):
            _cascade_basket(s*6,-7.5+5*j,72+j+s*4)
        for j,y in enumerate((-5.73,.11,5.92)):
            with frame(s*9.369,y,.612,-s*pi/2):
                for dx in (-.216,.216):
                    cyl(dx,0,.316,.027,.646,'copper',7)
                box(0,0,.641,.696,.065,.472,'gold')
                box(0,-.036,.641,.638,.027,.418,'navy')
                # Embossed herbarium card with botanical sprig.
                bar((-.224,-.06,.491),(-.124,-.06,.799),.016,.011,'gold')
                for i in range(6):
                    m=(-1)**i
                    x,z=-.211+.013*i,.536+.039*i
                    face([(x,-.063,z),(x+m*.061,-.063,z+.022),
                          (x+m*.085,-.063,z+.089),(x+m*.012,-.063,z+.063)],'gold')
                for i in range(4):
                    box(.111,-.055,.742-.057*i,.261-.026*((i+j)%3),.009,.012,'linen')
        # A visitor's hand-bound folio and magnifier on one of the benches.
        with frame(s*3.54,8.68,.557,-.24*s):
            box(0,0,.043,.399,.45,.086,'linen')
            for h in (.007,.084): box(0,0,h,.422,.476,.018,'timber')
            box(0,0,.094,.235,.256,.009,'gold')
            box(0,0,.102,.194,.221,.01,'navy')
            cyl(.476,0,.022,.125,.033,'gold',16)
            cyl(.476,0,.046,.108,.018,'glass',16)
            beam((.573,0,.026),(.782,-.091,.031),.026,'oak')


def _flask(x,y,z,r,m):
    _vessel(x,y,z,r,[(0,.74,None),(.16,.81,'gold'),(1.46,1,m),
                     (1.99,.39,m),(2.54,.36,'copper'),(2.76,.491,'gold'),(2.94,.38,'timber')],10)


def _baths():
    for s in (-1,1):
        for j,y in enumerate((-6.83,9.31)):
            with frame(11.26*s,y,.605,j*pi):
                # Scent bottles on a polished bronze plate beside linen bundles.
                cyl(-1.52,0,.025,.386,.039,'gold',20,.417)
                cyl(-1.52,0,.047,.364,.02,'copper',20)
                for x,v,r,m in [(-1.654,.144,.113,'glass'),(-1.391,.122,.099,'sage'),
                                (-1.556,-.118,.085,'rose')]:
                    _flask(x,v,.061,r,m)
                for i in range(3):
                    box(-.426,0,.059+.112*i,.78,.59,.113,'linen',.026*i)
                    box(-.426,-.302,.059+.112*i,.777,.02,.022,'sage' if i!=1 else 'gold')
                for angle in (-1,1):
                    with frame(.944+angle*.227,0,0):
                        beam((0,-.327,.186),(0,.317,.186),.183,'linen',16)
                        for v in (-.21,.172):
                            beam((0,v,.186),(0,v+.051,.186),.186,'sage',16)
                        # A fine strip winds around the cut end of the rolled cloth.
                        pts=[(.013*i*cos(i*.77),-.337,.186+.013*i*sin(i*.77)) for i in range(14)]
                        for a,b in zip(pts,pts[1:]): bar(a,b,.009,.008,'shade')
                beam((.944,-.337,.481),(.944,.307,.481),.181,'linen',16)
                for v in (-.25,.181): beam((.944,v,.481),(.944,v+.052,.481),.184,'sage',16)
        # Enamel-scale wainscot and bronze pilasters below the five side windows.
        with frame(15.49*s,1.2,0,-s*pi/2):
            box(0,-.022,1.044,19.094,.108,2.012,'sage')
            for h in (.197,.336,1.755,1.938):
                box(0,-.085,h,19.094,.108,.071,'marble' if h<.8 else 'gold')
            for i in range(-23,24):
                x=.397*i
                for k in (-1,0,1):
                    z=1.044+.397*k
                    face([(x,-.081,z+.191),(x+.191,-.081,z),(x,-.081,z-.191),
                          (x-.191,-.081,z)],'navy' if (i+k)%2 else 'linen')
                    face([(x,-.086,z+.098),(x+.098,-.086,z),(x,-.086,z-.098),
                          (x-.098,-.086,z)],'gold' if (i+k)%2 else 'copper')
            for j in range(-2,3):
                with frame(j*3.94,0):
                    for k in (-1,1):
                        cyl(k*1.739,-.08,3.941,.103,7.882,'marble',10)
                        for z in (.266,1.82,6.44):
                            cyl(k*1.739,-.08,z,.143,.176,'gold',10,.13)
                    _fan(0,-.13,1.036,.428,'gold')
        # An illuminated semicircular niche on the far wall.
        with frame(s*10.48,10.785):
            arch(0,-.036,1.49,4.49,5.693,.103,'marble')
            trim(0,-.158,1.49,4.49,5.693,.205,.148,'gold')
            arch(0,-.133,1.69,4.071,5.117,.11,'navy')
            for i in range(15):
                a=(i+1)*pi/16
                # The gilt shell consists of fifteen raised flutes.
                beam((0,-.242,4.24),(1.784*cos(a),-.242,4.24+1.784*sin(a)),
                     .028,'gold' if i%2 else 'copper',7,.171)
            ball(0,-.261,4.193,.358,.152,.318,'linen',12)
            for k in (-1,1):
                for i in range(3):
                    x=.4+.456*i
                    box(x*k,-.233,2.71,.116,.076,1.8-.21*i,'sage')
                    _fan(x*k,-.29,3.59-.115*i,.192,'gold')
            box(0,-.145,1.43,4.99,.422,.168,'marble')


def _notebook(x,y,z,angle):
    with frame(x,y,z,angle):
        box(0,0,.012,.543,.336,.024,'timber')
        for s in (-1,1):
            box(.129*s,0,.042,.252,.312,.061,'linen')
            for j in range(6):
                box(.125*s,.107-.041*j,.076,.15-.014*((j+s)%3),.009,.003,'iron')
        box(.084,-.049,.079,.024,.29,.005,'red')


def _hammer(x,y,z,angle):
    with frame(x,y,z,angle):
        beam((0,-.249,.041),(0,.142,.051),.031,'oak',7)
        box(0,.109,.052,.206,.091,.104,'iron')
        box(-.091,.109,.052,.037,.104,.112,'copper')


def _light_box(x,y,z,a):
    with frame(x,y,z,a):
        # A bank of drawers cut into the desk apron.
        for j in range(-2,3):
            box(.887*j,-.03,0,.85,.078,.309,'oak')
            box(.887*j,-.088,0,.247,.03,.113,'gold')
            box(.887*j,-.106,0,.199,.018,.07,'linen')
            beam((.887*j,-.109,-.094),(.887*j,-.171,-.094),.047,'gold',8)


def _mint():
    for s in (-1,1):
        # Engravers' punch racks; the die sizes run from denier to florin.
        for j in range(3):
            with frame(s*10.41,-4.257+j*5.084,1.116):
                _light_box(0,-.786,-.399,0)
                if j==0:
                    _notebook(0,-.543,.002,.116)
                    _flask(.535,-.592,.002,.057,'glass')
                    beam((.53,-.59,.116),(.472,-.62,.443),.009,'linen',5)
                    solid([(.482,.322),(.393,.487),(.378,.602),(.466,.517)],-.638,-.633,'pine')
                elif j==1:
                    box(-.874,.634,.072,1.18,.323,.144,'timber')
                    for k in range(6):
                        u=-1.332+.181*k
                        cyl(u,.643,.244,.059,.266,'iron',8,.048)
                        cyl(u,.643,.393,.079,.057,'gold',10)
                    _hammer(.434,-.693,.003,.97)
                    _hammer(-.728,-.666,.003,-1.35)
                else:
                    for k in range(4):
                        with frame(1.484,.07,.033+k*.188,.082*cos(4*k)):
                            box(0,0,.026,.418,.584,.061,'red' if k%2 else 'navy')
                            box(0,0,.103,.392,.537,.108,'linen')
                            box(0,0,.168,.417,.584,.027,'red' if k%2 else 'navy')
                            box(0,-.27,.103,.411,.037,.116,'oak')
                            box(0,-.298,.103,.168,.017,.056,'gold')
        # Gilt-bronze panels and iron ring pulls over the reserve's stone dais.
        for j in range(3):
            with frame((.49+j*1.019)*s,6.76):
                box(0,-.027,.731,.954,.089,1.151,'oak')
                box(0,-.083,.731,.826,.045,1.024,'timber')
                for k in (-1,1):
                    box(k*.412,-.129,.731,.049,.061,1.074,'gold')
                    box(0,-.124,.731+k*.513,.832,.059,.042,'gold')
                _fan(0,-.15,.786,.347,'gold')
                pts=[(.123*cos(a*tau/10),-.213,.654+.126*sin(a*tau/10)) for a in range(10)]
                for k,p in enumerate(pts): beam(pts[k-1],p,.021,'iron',5)
                beam((0,-.141,.782),(0,-.232,.782),.043,'gold',7)
        # Forged wall sconces occupy the narrow piers between mulled windows.
        for j in range(4):
            y=-4.607+j*4.049
            with frame(s*15.316,y,0,-s*pi/2):
                box(0,-.049,3.09,.372,.197,1.394,'oak')
                box(0,-.153,3.09,.238,.061,1.242,'gold')
                beam((0,-.133,2.659),(0,-.628,3.153),.051,'iron')
                beam((0,-.119,3.15),(0,-.649,3.15),.051,'iron')
                cyl(0,-.628,3.219,.102,.123,'copper',10,.211)
                cyl(0,-.628,3.41,.062,.277,'linen',8)
                ball(0,-.628,3.648,.048,.047,.117,'glow',6)


def _astral_dial(seed):
    rng=random.Random(seed)
    # Constellations and signed orbital bands on enamel panels.
    box(0,0,0,5.19,.16,4.74,'timber')
    box(0,-.084,0,4.9,.063,4.42,'navy')
    for k in (-1,1):
        box(2.431*k,-.141,0,.042,.075,4.523,'gold')
        box(0,-.141,2.201*k,4.86,.075,.042,'gold')
        for s in (-1,1): _fan(k*2.067,-.157,s*1.873,.276,'gold')
    for i,r in enumerate((.61,.942,1.312,1.6,1.96)):
        n=32
        def pt(j,t):
            a=tau*j/n
            return (t*cos(a),-.15,t*sin(a))
        for j in range(n):
            face([pt(j,r-.014),pt(j,r+.014),pt(j+1,r+.014),pt(j+1,r-.014)],'gold')
        a=.34*i**2+seed
        ball(r*cos(a),-.177,r*sin(a),.125,.063,.125,'copper' if i%2 else 'linen',9)
    for i in range(48):
        a=tau*i/48
        bar((1.98*cos(a),-.151,1.98*sin(a)),(2.11*cos(a),-.151,2.11*sin(a)),
            .027 if i%4 else .058,.041,'gold')
    for i in range(86):
        x,z=rng.uniform(-2.22,2.22),rng.uniform(-1.85,1.85)
        if hypot(x,z)<.54: continue
        r=rng.uniform(.012,.052)
        face([(x-r,-.148,z),(x,-.148,z+r),(x+r,-.148,z),(x,-.148,z-r)],'linen')
    beam((0,-.096,0),(0,-.206,0),.272,'gold',24)
    _fan(0,-.207,0,.481,'gold')


def _clockworks():
    for side in (-1,1):
        with frame(10.34*side,-6.37,4.027,pi): _astral_dial(side+3)
        for f in (-1,1):
            with frame(side*10.453,f*4.12,1.084,0 if f==1 else pi):
                # A tray of replacement parts arranged by size.
                box(-1.632,-.462,.028,1.396,.516,.054,'timber')
                box(-1.632,-.462,.061,1.295,.441,.023,'navy')
                for k in range(5):
                    x=-2.086+k*.226
                    cyl(x,-.477,.089,.093,.044,'gold',14)
                    cyl(x,-.477,.121,.037,.043,'iron',10)
                    for j in range(7):
                        a=j*tau/7
                        cyl(x+.062*cos(a),-.477+.062*sin(a),.112,.014,.009,'timber',5)
                _notebook(1.043,-.39,.003,.189*f)
                for k in range(3): _flask(.937+k*.22,.483,.004,.065,'glass' if k!=2 else 'copper')
                # Jointers' mallet on one bench, steel files on another.
                if f==1: _hammer(-.95,.389,.003,-.394)
                else:
                    for i in range(3):
                        x=-1.046+i*.096
                        beam((x,.12,.039),(x,.301,.039),.033,'timber',6)
                        beam((x,.3,.039),(x,.629,.039),.022,'iron',4,.016)
                for i in range(11):
                    face([(.723,-.703+.092*i,.008),(.777,-.693+.092*i,.008),
                          (.762,-.684+.092*i,.009),(.718,-.691+.092*i,.009)],'gold')
        # Cast-brass escutcheons in the buttress posts.
        for x in (6.88,13.66):
            for y in (-5.16,5.16):
                with frame(side*x,y,0,pi if y<0 else 0):
                    for z in (1.53,3.111,4.788):
                        box(0,0,z,.559,.56,.148,'copper')
                        box(0,-.296,z,.134,.047,.133,'gold',pi/4)


def _stables():
    for s in (-1,1):
        for j in range(3):
            y=-.45+3*j
            with frame(6.22*s,y,0):
                # Bound wool saddlecloths thrown over the dividers.
                m=('red','navy','sage')[(j+s)%3]
                box(0,0,2.018,1.58,.304,.066,m)
                for t in (-1,1):
                    zz=.77 if t<0 else 1.12
                    for k in range(11):
                        x=(k-5)*.142
                        def point(u,z):
                            return (u,.157*t+.036*t*sin(u*11.9+.91*j)*(2.044-z),z)
                        def panel(z0,z1,material):
                            face([point(x-.071,z0),point(x+.071,z0),
                                  point(x+.071,z1),point(x-.071,z1)],material)
                        panel(zz,zz+.094,m)
                        panel(zz+.094,zz+.135,'gold')
                        panel(zz+.135,zz+.184,m)
                        panel(zz+.184,zz+.215,'linen')
                        panel(zz+.215,2.04,m)
                        if k%2: cyl(x,point(x,zz)[1],zz-.067,.027,.15,'linen',5,.011)
                    _fan(0,t*.226,1.622,.288,'gold')
            # Forage baskets mounted over the existing hay boxes.
            with frame(11.478*s,y+1.503,.316,-s*pi/2):
                _vessel(0,0,0,.33,[(0,.67,None),(.23,.765,'iron'),(.88,.871,'oak'),
                                   (.98,.883,'iron'),(1.31,.94,'oak'),(1.41,.916,'iron')])
                cyl(0,0,.466,.294,.012,'timber',12)
                for k in range(12):
                    a=tau*k/12
                    beam((.242*cos(a),.242*sin(a),.018),(.306*cos(a),.306*sin(a),.445),
                         .013,'pine',4)
                for k in range(11):
                    a=2.4*k
                    r=sqrt(k/11)*.218
                    ball(r*cos(a),r*sin(a),.474,.071,.069,.059,'ochre' if k%3 else 'rose',7)
            # Curved forged horseshoes fixed to each existing post.
            with frame(4.01*s,y,0,-s*pi/2):
                for z in (.591,1.566):
                    points=[(.082*cos(.783+i*.47),-.122,z-.086*sin(.783+i*.47)) for i in range(11)]
                    for a,b in zip(points,points[1:]): beam(a,b,.014,'iron',4)
        # A row of hooked leather reins above the rear tack stands.
        with frame(s*9.27,12.577):
            box(0,-.048,3.46,4.67,.142,.167,'timber')
            for i in range(4):
                x=-1.62+i*1.08
                beam((x,0,3.464),(x,-.336,3.464),.036,'iron')
                ball(x,-.337,3.46,.056,.066,.081,'gold',7)
                for j in range(2):
                    v=-.157-.087*j
                    r=.242-.091*j
                    h=.673+.082*i-.114*j
                    points=[(x+r*cos(tau*t/13),v,3.51-h+h*sin(tau*t/13)) for t in range(13)]
                    for k,p in enumerate(points): bar(points[k-1],p,.037,.026,'oak' if j else 'timber')
                    box(x,v-.025,3.527-2*h,.243,.053,.054,'gold')
        # Polished brass keep plates on the high central rafters.
        for y in (.923,4.05,7.15,10.3):
            box(s*5.9,y,5.783,.35,.173,.23,'iron')
            box(s*5.9,y,5.657,.219,.127,.054,'gold')


def build():
    decor={'opera':_opera,'conservatory':_conservatory,'bathhouse':_baths,
           'mint':_mint,'clockworks':_clockworks,'stables':_stables}
    for name,x,y in PLOTS:
        if name in decor:
            group('District • Details • '+name)
            with frame(x,y): decor[name]()
