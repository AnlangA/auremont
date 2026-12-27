"""Fine fittings of the royal and civic chambers, in metres before plan scaling."""
from atelier import *

WAX='#691e20'
VERDIGRIS='#405955'
BRONZE='#9f7448'
UMBER='#4c3526'
LEAD='#2b2b30'


def _folio(x,y,z,angle,clr='red',opened=False):
    with frame(x,y,z,angle):
        if opened:
            box(0,0,.024,.65,.455,.044,clr)
            for s in (-1,1):
                box(s*.151,0,.066,.287,.423,.048,'linen')
                for j in range(10):
                    box(s*.148,.151-j*.034,.092,.16+.065*abs(cos(1.36*j)),.006,.003,UMBER)
                box(.256*s,.158,.092,.033,.033,.004,WAX)
            box(.005,-.137,.087,.021,.242,.004,'red')
        else:
            box(0,0,.056,.304,.429,.075,'linen')
            box(-.153,0,.057,.025,.448,.109,clr)
            for h in (.012,.103):
                box(0,0,h,.331,.457,.023,clr)
            for s in (-1,1):
                box(0,.195*s,.116,.283,.011,.004,'gold')
                box(.136*s,0,.116,.011,.392,.004,'gold')
            box(0,0,.117,.071,.071,.005,'gold',pi/4)
            box(0,0,.12,.054,.054,.005,'navy',pi/4)
            for v in (-.16,.16):
                box(-.166,v,.055,.007,.024,.092,'gold')


def _pen(x,y,z):
    with frame(x,y,z):
        for t,r,h,mat,r1 in ((.017,.087,.034,'gold',.087),(.07,.073,.076,'glass',.073),
                           (.119,.063,.022,'gold',.046),(.133,.039,.014,LEAD,.039)):
            cyl(0,0,t,r,h,mat,10,r1)
        beam((0,0,.131),(.112,.056,.562),.008,'pine',5,.003)
        for s in (-1,1):
            for j in range(7):
                t=.26+j*.037
                w=sin(.39+j*.41)*.039
                face([(.26*(t-.131),.13*(t-.131),t),
                      (.26*(t-.131)+s*w,.13*t,t+.032),
                      (.26*(t-.099)+s*w,.13*(t+.03),t+.06),
                      (.26*(t-.1),.13*(t-.1),t+.031)],'linen')


def _chart(x,y,z,h):
    with frame(x,y,z,h):
        box(0,0,.013,.631,.454,.024,'linen')
        for s in (-1,1):
            beam((s*.312,-.244,.059),(s*.312,.243,.059),.063,'plaster',10)
            for v in (-.242,.242):
                beam((s*.312,v-.008,.059),(s*.312,v+.008,.059),.028,'timber',10)
        for j in range(8):
            box(-.087,.128-.032*j,.027,.221+.06*sin(j),.004,.003,UMBER)
        cyl(.136,-.114,.036,.049,.022,WAX,12)
        cyl(.136,-.114,.048,.031,.005,'gold',8)


def _star(x,y,z,r,n=8):
    for j in range(n):
        a=tau*j/n
        def p(t,d): return (x+r*d*cos(t),y,z+r*d*sin(t))
        face([p(a,0),p(a-.37,.3),p(a,1 if j%2==0 else .68),p(a+.37,.3)],'gold')


def _panel(x,y,z,w,h):
    with frame(x,y,z):
        box(0,0,h/2,w,.098,h,'timber')
        box(0,-.067,h/2,w-.13,.046,h-.17,'oak')
        for s in (-1,1):
            box(s*(w*.5-.096),-.089,h/2,.041,.047,h-.167,'gold')
            box(0,-.091,h/2+s*(h*.5-.094),w-.13,.052,.039,'gold')
            box(0,-.064,h/2+s*(h*.5-.015),w+.043,.179,.092,'timber')
        _star(0,-.096,h*.50,min(w,h)*.28)


def _tapestry(x,y,z,w,h,m,alt):
    """Brocade in converging pleats with a braided edge and crossed bullion cords."""
    with frame(x,y,z):
        beam((-.59*w,0,0),(.59*w,0,0),.047,'gold',8)
        for s in (-1,1):
            ball(.613*s*w,0,0,.076,.076,.106,'gold')
            beam((.552*s*w,0,0),(.552*s*w,.29,0),.038,'iron')
        def drape(i,t):
            u=i/30-.5
            wave=.125*sin(u*7.5*tau)+.023*sin(u*15*tau)
            return (w*(u*(1-.22*sin(pi*t))+.019*sin(t*pi*2)), -.037+(1-.62*sin(t*pi))*wave,
                    -h*t+.023*sin(u*8*tau)*t)
        for i in range(30):
            for j,k in zip((0,.05,.25,.54,.841,.937,.96,.984),(.05,.25,.54,.841,.937,.96,.984,1.)):
                mat='gold' if j in (0,.937,.984) or i in (1,28) else m
                face([drape(i,j),drape(i+1,j),drape(i+1,k),drape(i,k)],mat)
            if not i%2:
                u,v,t=drape(i,1)
                beam((u,v,t),(u+.023,v,t-.112),.021,BRONZE,5,.037)
        for side in (-1,1):
            x=.492*side*w
            for j in range(2):
                beam((x,-.167,-.536*h-j*.038),(x*.21,-.172,-.582*h-j*.038),.015,'gold',5)
            cyl(x*.21,-.174,-.582*h-.112,.038,.21,'gold',7,.05)
            cyl(x*.21,-.174,-.582*h-.284,.092,.196,alt,7,.034)
        ball(0,-.169,-.31*h,.304*w,.047,.303*w,'gold',12)
        ball(0,-.19,-.31*h,.272*w,.055,.272*w,alt,12)
        _star(0,-.248,-.31*h,.223*w)


def _inlaid_sky(y,w,h,seed):
    """Carved landscapes of the lake towns in walnut, gold and marquetry."""
    rng=random.Random(seed)
    with frame(0,y,0):
        box(0,0,0,w+.27,.111,h+.25,'timber')
        box(0,-.058,0,w,.049,h,'navy')
        for s in (-1,1):
            for k,q,m in ((0,.064,'gold'),(.062,.046,'oak'),(.113,.024,'gold')):
                box(s*(w/2+k),-.09,0,q,.093,h+2*k,m)
                box(0,-.09,s*(h/2+k),w+2*k,.095,q,m)
            for t in (-1,1):
                ball(s*(w/2+.054),-.135,t*(h/2+.046),.075,.045,.075,'gold',6)
        cx=rng.uniform(-.32,.32)*w
        face([(cx+.114*h*cos(a*pi/12),-.095,h*(.228+.114*sin(a*pi/12))) for a in range(24)],'gold')
        for j in range(3):
            extent=[(w*(i/24-.5),-.101-j*.004,h*(.043-.086*j+rng.uniform(-.052,.154))) for i in range(25)]
            for a,b in zip(extent,extent[1:]):
                face([a,b,(b[0],b[1],-.484*h),(a[0],a[1],-.484*h)],['copper','timber',VERDIGRIS][j])
        for i in range(10):
            r=w*rng.uniform(.013,.024)
            u=w*(i-4.5)*.074
            v=-h*.218
            y=-.118-i*.001
            top=h*rng.uniform(-.091,.175)
            face([(u-r,y,v),(u+r,y,v),(u+r,y,top),(u-r,y,top)],'pine' if i%2 else 'oak')
            face([(u-r*1.18,y-.001,top),(u+r*1.18,y-.001,top),(u,y-.001,top+3*r)],'red' if i%3 else 'navy')
            for q in (-.41,.41):
                x=u+r*q
                face([(x-r*.118,y-.003,top-r*.96),(x+r*.118,y-.003,top-r*.96),
                      (x+r*.118,y-.003,top-r*.32),(x-r*.118,y-.003,top-r*.32)],'gold')
        for j in range(18):
            box(rng.uniform(-.38,.38)*w,-.146,h*rng.uniform(-.44,-.26),rng.uniform(.023,.13)*w,.007,.01,'gold' if j%3==0 else 'copper')


def _reeds(width,height,count):
    """A choir organ case with individual mouths and lipped flues."""
    box(0,0,.445*height,width,.468,.89*height,'timber')
    box(0,-.24,height*.491,width*.91,.17,height*.76,'oak')
    for side in (-1,1):
        x=side*(width/2-.089)
        for u in (x,x*.42):
            high=height*(.96 if x==u else .852)
            box(u,-.32,high*.5,.127,.36,high,'timber')
            cyl(u,-.34,high+.08,.131,.262,'gold',8,.052)
            cyl(u,-.34,high+.387,.057,.476,'gold',8,.007)
    for z in (.13,.18,.849):
        box(0,-.284,height*z,width+.053,.37,.096,'gold' if z==.18 else 'oak')
    pitch=(width-.322)/count
    for i in range(count):
        f=abs(2*(i+.5)/count-1)
        length=height*(.438+.184*cos(f*6.32)+.118*f)
        r=pitch*.448
        x=(i-(count-1)/2)*pitch
        base=height*.191
        cyl(x,-.413,base+.057,r*.235,.114,'gold',8,r)
        cyl(x,-.413,base+.119+length/2,r,length,'shade' if i%2 else 'gold',10)
        cyl(x,-.413,base+.122+length,r*1.045,.043,'gold',10)
        box(x,-.414-r,base+.3,r*1.36,.015,.74*r,'iron')
        box(x,-.422-r,base+.341,.95*r,.016,.013,'gold')
    for j in range(3):
        _panel((j-1)*(width-.21)/3,-.259,.041,(width-.24)/3,height*.12)


def _royal_chambers():
    group('Crown fittings • The king’s dais')
    with frame(0,27.5,4.5):
        for s in (-1,1):
            with frame(7.561*s,0,0,-s*pi/2):
                for v in (-5.416,5.416):
                    _tapestry(v,-.113,6.08,2.26,4.53,'red','navy')
                    for u in (-1.61,0,1.61):
                        _panel(v+u,-.004,.073,1.56,1.21)
            with frame(s*5.844,8.016,3.14):
                _inlaid_sky(.05,2.58,2.571,15+s)
            # Fluted arm rails, brocade buttons and parchment of office.
            for i in range(8):
                y=6.073+i*.242
                box(s*.97,y,1.96,.172,.148,.053,'gold')
            for i in range(4):
                for j in range(3):
                    ball(s*(.172+j*.219),7.398,1.704+i*.329,.028,.018,.028,BRONZE,6)
            for y in (-7.85,-3.75,3.75,7.85):
                for k in range(4):
                    a=tau*k/4+.785
                    u=3.95*s+.44*cos(a)
                    v=y+.44*sin(a)
                    cyl(u,v,5.478,.094,.449,'marble',8,.158)
                    cyl(u,v,5.718,.169,.061,'gold',8)
        for x in (-.49,.49):
            box(x,6.69,1.354,.077,.922,.036,'gold')
    group('Crown fittings • Banquet service')
    with frame(14.5,27.5,4.5):
        for s in (-1,1):
            with frame(3.618,s*5.059,3.37,pi if s<0 else 0):
                _inlaid_sky(0,1.653,2.534,10+s)
            for i in range(5):
                x=1.17*(i-2)
                with frame(x,s*.726,1.077,.12*sin(i)):
                    # Knotted table linen and apricot preserves on gold-rimmed plates.
                    box(0,0,.034,.328,.121,.057,'linen')
                    box(0,0,.038,.053,.142,.081,'gold')
                    for u in (-.12,.11):
                        box(u,0,.064,.011,.124,.005,'pine')
                        box(.74*u,0,.064,.013,.124,.005,'red')
                box(x+s*.345,s*.727,1.035,.046,.148,.031,'timber')
                for j in (-1,0,1):
                    box(x-s*.341+j*.021,s*.621,1.027,.011,.122,.011,'gold')
            for x in (-1.846,1.846):
                with frame(x,s*.106,1.025):
                    cyl(0,0,.044,.146,.073,'gold',10,.206)
                    for i in range(4):
                        ball(.106*cos(i*1.57),.106*sin(i*1.57),.129,.082,.071,.077,'ochre',7)
                    ball(.015,0,.213,.09,.093,.076,'red',7)
            with frame(0,s*4.955,0,pi if s<0 else 0):
                for k in range(5):
                    _panel(s*((k-2)*1.315-.804),0,.157,1.254,1.023)
        for s in (-1,1):
            with frame(6.047,s*3.32,3.231,-pi/2):
                _inlaid_sky(.022,1.94,2.852,53+s)
        _chart(2.737,-.014,1.03,.039)
    group('Crown fittings • The illuminated manuscript')
    with frame(-14.5,27.5,4.5,pi):
        for s in (-1,1):
            _pen(s*.867,s*.457,1.002)
            _chart(s*.659,0,1.058,s*.163)
            _folio(.745*s,-.535*s,1.001,.14*s,'navy',True)
            with frame(3.618,s*5.059,3.37,pi if s<0 else 0):
                _inlaid_sky(0,1.653,2.534,60+s)
            for k in range(3):
                box(0,s*(2.061+k*.106),.071,4.617,.032,.006,'gold')
            for i in (-1,0,1):
                y=4.535*s
                u=i*2.4-1.2
                for j in (-1,1):
                    x=u+1.035*j
                    for h in (.28,3.51):
                        box(x,y,h,.176,.085,.093,'gold')
        for x in (2.22,-2.22):
            for y in (-2.48,2.48):
                for i in range(8):
                    with frame(x,y,.081,tau*i/8):
                        face([(0,.259,0),(.041,.106,0),(0,0,0),(-.041,.106,0)],'gold')


def _pew_goods(width,back_y,h,seed):
    """An oak rack of gilded psalters underneath the pew rail."""
    rng=random.Random(seed)
    box(0,back_y,h,width,.117,.041,'timber')
    box(0,back_y-.064,h+.064,width+.015,.021,.057,'gold')
    for side in (-1,1):
        box(side*(width/2-.025),back_y,h+.103,.049,.116,.218,'oak')
    for i in range(rng.randint(2,4)):
        x=(i-1.19)*.233+width*.04*cos(seed)
        z=h+.155
        box(x,back_y,z,.196,.081,.273,rng.choice(('red','navy','timber')))
        box(x,back_y,z+.134,.177,.054,.013,'linen')
        box(x,back_y-.043,z+.03,.064,.005,.016,'gold')
        box(x,back_y-.043,z+.023,.014,.005,.108,'gold')


def _lectern(x,y,z):
    with frame(x,y,z):
        for base,r,h,t,m in [(0,.318,.094,.355,'oak'),(.094,.335,.109,.196,'timber'),
                             (.203,.201,.044,.201,'gold'),(.247,.131,.718,.116,'oak'),
                             (.965,.208,.061,.234,'gold'),(1.026,.177,.103,.32,'timber')]:
            cyl(0,0,base+h/2,r,h,m,8,t)
        box(0,0,1.136,.834,.622,.084,'oak')
        box(0,-.286,1.208,.84,.057,.071,'gold')
        _folio(0,0,1.182,0,'red',True)
        block(0,0,.783,.628)


def _crowned_arch():
    # Freestanding carved Gothic frame round the gilded organ.
    for s in (-1,1):
        x=s*1.592
        box(x,-.296,3.924,.21,.467,7.854,'oak')
        for t,r,h,r2,m in ((.263,.284,.522,.239,'timber'),(7.632,.241,.102,.248,'gold'),
                        (7.904,.252,.489,.14,'oak'),(8.79,.152,1.321,.032,'gold')):
            cyl(x,-.31,t,r,h,m,8,r2)
        bar((x,-.615,7.55),(0,-.615,9.792),.288,.24,'timber')
        bar((x,-.753,7.55),(0,-.753,9.792),.041,.04,'gold')
        for j in range(6):
            k=(j+.45)/6
            cyl(x*(1-k),-.617,7.77+k*2.24,.086,.296,'gold',6,.012)
    solid([(-1.529,7.096),(1.529,7.096),(0,9.724)],-.202,.185,'oak')
    _star(0,-.244,8.024,.681,12)


def _citadel():
    group('Crown fittings • Organ lofts and choir')
    with frame(0,139,25):
        for s in (-1,1):
            # Leave a return aisle between the pipe cases and the altar steps.
            with frame(9.14*s,20.556,.051):
                block(0,-.216,3.634,1.174)
                _reeds(3.12,8.131,21)
                _crowned_arch()
            # Small reading tables on the altar step, below the wing span.
            _lectern(3.807*s,15.792,1.338)
            for i in range(9):
                with frame(5.012*s,-13.84+i*2.357):
                    _pew_goods(1.38,-.402,.652,99+i+18*s)
                    if i%2==0:
                        _folio(.833*s,.063,.674,.12*i-.343,'navy' if s<0 else 'red')
            for y in (-20.26,-10.86,-1.46,7.94,17.34):
                with frame(13.773*s,y,.075,-s*pi/2):
                    for k in (-1,0,1):
                        if y == -20.26 and k == s:
                            continue
                        _panel(k*2.204,-.001,0,2.112,1.074)
            with frame(0,-24.928,0,pi):
                beam((7.53*s,-.731,10.226),(7.53*s,.281,10.226),.069,'iron',7)
                _tapestry(7.53*s,-.716,10.226,1.486,6.17,'navy','red')
        # Vertical shafts below the windows align with the gilded clerestory.
        for s in (-1,1):
            for y in (-15.56,-6.16,3.24,12.64):
                with frame(s*8.08,y):
                    for i in range(4):
                        a=tau*i/4+.394
                        x=.837*cos(a)
                        v=.837*sin(a)
                        for h in (2.538,3.466):
                            cyl(x,v,h,.118,.124,'gold',8,.147)
                        cyl(x,v,2.995,.109,.836,'timber',8)
                        cyl(x,v,3.637,.116,.208,'gold',8,.024)


def _chapel():
    group('Crown fittings • Saint Aurelia pipe cases')
    with frame(-18,-118,0,pi/2):
        for s in (-1,1):
            with frame(4.689*s,21.823,.047):
                _reeds(2.005,5.932,13)
                block(0,-.208,2.078,1.068)
            for i in range(7):
                with frame(3.297*s,4.011+i*1.734):
                    _pew_goods(1.407,-.392,.575,144+18*s+i)
                    if i in (0,3,4,6):
                        _folio(.392*s,.021,.559,-.24*i+.58,'red' if i%2 else 'navy')
            for j in range(5):
                with frame(6.235*s,2.61+j*4.34,0,-s*pi/2):
                    for u in (-.822,.822):
                        _panel(u,-.003,.137,1.57,1.25)
            for j in range(17):
                x=.613*s
                y=1.1+j*.93
                a=.169
                face([(x-a,y,.074),(x,y+.232,.074),(x+a,y,.074),(x,y-.232,.074)],'gold')
                face([(x-.093,y,.075),(x,y+.161,.075),(x+.093,y,.075),(x,y-.161,.075)],WAX)
        _folio(0,19.374,1.631,0,'red',True)
        _lectern(2.168,19.489,.472)


def _sighting_glass(x,y,z,tilt):
    # A tapered brass telescope with a tripod, swivel and draw tube.
    with frame(x,y,z,tilt):
        for k in range(3):
            a=tau*k/3
            beam((.113*cos(a),.113*sin(a),0),(0,0,.295),.022,'timber',6,.016)
        cyl(0,0,.312,.047,.051,'gold',9)
        for i,(u,v,r,m) in enumerate([(-.292,-.212,.024,'gold'),(-.216,-.116,.03,'oak'),
                                     (-.116,.21,.04,'gold'),(.211,.261,.051,'iron'),
                                     (.265,.274,.052,'gold'),(.274,.277,.038,'glass')]):
            beam((u,0,.368+.35*u),(v,0,.368+.35*v),r,m,9)
        for x in (-.122,.047,.188):
            beam((x-.011,0,.368+.35*(x-.011)),(x+.012,0,.368+.35*(x+.012)),.047,'gold',9)


def _academy():
    group('Crown fittings • Meridian and scholar desks')
    with frame(-158,32):
        for k in range(4):
            with frame(0,0,0,k*pi/2):
                for s in (-1,1):
                    with frame(s*2.22,-6.47):
                        _pen(-.974,.206,.934)
                        _sighting_glass(.944,.18,.929,1.44)
                    if k%2:
                        with frame(11.9*s,-14.148,0,pi):
                            _pen(.952,.192,.934)
                            _folio(-.98,.021,.934,.034,'navy')
                # Gold meridian symbols in the octagonal pavement.
                for j in range(9):
                    with frame(0,0,.09,j*pi/18):
                        face([(-.058,6.52,0),(.058,6.52,0),(.039,6.74,0),(-.039,6.74,0)],'gold')
        # A hanging model of the celestial spheres in the upper drum.
        for i,(r,z,t) in enumerate(((4.75,13.15,.112),(5.29,14.396,.148),(6.432,15.746,.176))):
            def p(a): return (r*cos(a),r*sin(a),z+r*t*sin(a+i*1.53))
            for j in range(32):
                a=tau*j/32
                x,y,h=p(a)
                beam((x,y,h),p(a+tau/32),.032 if i==1 else .024,'gold',5)
                if j%8==0:
                    beam((x,y,h),(x*.263,y*.263,18.95),.013,'iron',5)
                if j in (1,14,27):
                    radius=(.26,.391,.512)[(j+i)%3]
                    ball(x,y,h,radius,radius,radius,('gold','copper','navy')[(j+i)%3],12)
                    cyl(x,y,h,radius*1.038,.067,'gold',14)
            if i==1:
                x,y,z=p(14*tau/32)
                cyl(x,y,z,.679,.037,'gold',32)


def _wheel(x,y,z):
    with frame(x,y,z):
        for r,m in ((.736,'oak'),(.771,'gold')):
            for k in range(16):
                a=tau*k/16
                b=tau*(k+1)/16
                beam((r*cos(a),0,r*sin(a)),(r*cos(b),0,r*sin(b)),.059 if m=='oak' else .021,m,6)
        for i in range(8):
            a=tau*i/8
            def p(r): return (r*cos(a),0,r*sin(a))
            for u,v,r,m,t in [(.091,.68,.062,'oak',.033),(.68,.837,.05,'gold',.05),
                              (.838,.962,.039,'timber',.068),(.961,1.064,.069,'oak',.047)]:
                beam(p(u),p(v),r,m,7,t)
        beam((0,.112,0),(0,-.103,0),.201,'gold',12)
        beam((0,-.105,0),(0,-.147,0),.126,'timber',12)
        beam((0,-.157,0),(0,-.203,0),.065,'gold',8)


def _guild():
    group('Crown fittings • Cartographers’ bay')
    with frame(158,18):
        for s in (-1,1):
            for j in range(4):
                y=5.964+j*5.37
                with frame(s*12.571,y):
                    _pen(-.869,.823,1.166)
                    _sighting_glass(.689,1.099,1.166,.6)
                    _folio(-.63,1.187,1.166,-.165,'red' if j%2 else 'navy')
                if j in (1,2):
                    with frame(s*17.017,y,0,-s*pi/2):
                        _panel(0,-.018,2.58,2.36,2.36)
                        _wheel(0,-.191,3.76)
            # Paired wall hangings either side of the astronomical clock.
            with frame(14.46*s,27.523,9.234):
                _inlaid_sky(.036,3.471,2.863,54+s)
            for j in (0,3):
                y=5.953+j*5.37
                with frame(9.176*s,y,0,-s*pi/2):
                    bar((-2.655,.173,10.484),(2.655,.173,10.484),.181,.174,'timber')
                    _tapestry(0,-.049,10.478,1.622,4.318,'navy','red')


def build():
    _royal_chambers()
    _citadel()
    _chapel()
    _academy()
    _guild()
