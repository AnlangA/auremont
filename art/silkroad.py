"""South road, merchants' exchange and overnight wagon circles."""
from atelier import *
import atelier
import stairs
from woodland import fir


def _wheel(x, y, s):
    """Oak felloe, ten spokes, iron tyre and projecting axle pin."""
    with frame(x,y,.74,s*pi/2):
        n=16
        for i in range(n):
            a=i*tau/n
            b=(i+1)*tau/n
            def pt(k,d,r):
                return (r*cos(k),d,r*sin(k))
            for side in [-1,1]:
                d=side*.076
                face([pt(a,d,.604),pt(b,d,.604),pt(b,d,.744),pt(a,d,.744)],'oak')
            face([pt(a,-.076,.744),pt(b,-.076,.744),pt(b,.076,.744),pt(a,.076,.744)],'iron')
            face([pt(a,.076,.604),pt(b,.076,.604),pt(b,-.076,.604),pt(a,-.076,.604)],'timber')
        for i in range(10):
            a=tau*i/10
            bar((.128*cos(a),0,.128*sin(a)),(.623*cos(a),0,.623*sin(a)),.066,.082,'oak')
        beam((0,-.152,0),(0,.14,0),.149,'timber',10)
        beam((0,-.205,0),(0,-.14,0),.107,'iron',8)


def _trunk(x,y,z,w=.86,m='oak'):
    """Bound hardwood bale chest."""
    box(x,y,z+.29,w,.64,.58,m)
    box(x,y,z+.578,w+.018,.655,.067,'timber')
    for s in [-1,1]:
        box(x+s*w*.37,y,z+.31,.058,.668,.636,'iron')
    box(x,y-.332,z+.48,.118,.046,.189,'iron')


def _wheelcart(x,y,a,goods=False):
    with frame(x,y,0,a):
        block(0,0,2.64,4.47)
        block(0,-2.74,.36,1.27)
        box(0,0,1.063,2.06,4.38,.175,'floor')
        box(0,-1.68,.819,.132,3.38,.168,'oak')
        box(0,-3.29,.809,.68,.127,.124,'iron')
        for s in (-1,1):
            box(s*.683,0,.94,.192,4.44,.187,'timber')
            for i in range(3):
                box(s,0,1.25+i*.184,.107,4.31,.168,'oak')
            for j in range(5):
                box(s*1.057,(j-2)*1.04,1.395,.079,.112,.826,'timber')
            box(0,s*1.443,.74,2.45,.211,.222,'timber')
            box(0,s*2.127,1.412,1.92,.111,.519,'oak')
            for side in (-1,1):
                _wheel(side*1.245,s*1.443,side)
        if goods:
            for j in range(4):
                _trunk(.16*(-1)**j,j-.1-1.43,1.15,1.34)
            _trunk(.07,-.4,1.804,.95,'timber')
            for yy in [-1.28,1.061]:
                for s in [-1,1]:
                    beam((1.033*s,yy,1.61),(.56*s,yy,1.85),.026,'pine',4)
                beam((-.56,yy,1.85),(.56,yy,1.85),.026,'pine',4)
            return
        # Five canvas bays. The spans sag between the transverse bows.
        def bow(i,v,r):
            t=i*pi/12
            return (cos(t)*(r+.06),v,1.62+1.51*sin(t)*r)
        for j in range(8):
            d=-2.207+.552*j
            p=.94 if j%2 else 1
            q=1 if j%2 else .94
            for i in range(12):
                face([bow(i,d,p),bow(i,d+.552,q),bow(i+1,d+.552,q),bow(i+1,d,p)],'linen')
        for y0 in [-2.216,-1.104,.0,1.104,2.216]:
            for i in range(12):
                face([bow(i,y0-.043,1.009),bow(i,y0+.043,1.009),bow(i+1,y0+.043,1.009),
                      bow(i+1,y0-.043,1.009)],'timber')
        for i in range(2):
            _trunk(.05,1.41-i*.92,1.15,1.43)
        solid([(1.031*cos(i*pi/12),1.64+1.49*sin(i*pi/12)) for i in range(13)],2.085,2.111,'linen')
        lantern(-.789,-2.265,1.958)


def _balance():
    """The suspended equal-arm beam balances a merchant's bale against brass weights."""
    block(0,0,5.11,1.64)
    box(0,0,.174,5.22,1.76,.363,'basalt')
    box(0,0,.386,5.312,1.86,.155,'light')
    for s in (-1,1):
        box(.16*s,0,1.964,.257,.29,3.171,'oak')
        bar((s*.13,0,2.33),(s*.752,0,.487),.194,.224,'timber')
    for z in [.658,1.088,2.621,3.537]:
        box(0,0,z,.699,.385,.138,'iron')
        for s in [-1,1]:
            ball(.17*s,-.198,z,.045,.037,.045,'gold',6)
    beam((0,0,3.584),(0,0,4.014),.127,'iron',7,.078)
    ball(0,0,4.094,.133,.133,.187,'gold',8)
    bar((-2.031,-.235,3.28),(2.031,-.235,3.625),.124,.108,'copper')
    bar((0,-.324,3.492),(.037,-.326,2.556),.077,.06,'gold')
    beam((0,-.318,3.45),(0,-.428,3.45),.157,'gold',9)
    for s in (-1,1):
        x=s*1.762
        z=1.232+s*.15
        for i in range(3):
            t=tau*i/3+.36
            beam((x,-.235,z+2.218),(x+.639*cos(t),-.235+.639*sin(t),z+.218),.02,'iron',5)
        cyl(x,-.235,z+.103,.312,.21,'copper',16,.694)
        cyl(x,-.235,z+.222,.721,.04,'gold',16)
        if s<0:
            _trunk(x,-.235,z+.249,.855)
        else:
            for i in range(6):
                t=tau*i/6+.47
                u,v=x+.381*cos(t),-.235+.381*sin(t)
                h=.127+.073*i
                cyl(u,v,z+.25+h/2,.133,h,'gold',8,.111)
                cyl(u,v,z+.257+h,.085,.114,'iron',8,.075)
                cyl(u,v,z+.372+h,.118,.119,'gold',8,.127)


def _market_hall():
    """Weigh-house. Masonry footings carry an open king-post truss hall."""
    atelier.roof(0,0,21,18)
    with frame(0,3.48): _balance()
    box(0,0,-.036,22.4,19.4,.105,'plaza')
    stairs.loft(3.92,-3.91,.016,0,1.3,5.32,3.18,2.46,2.78)
    for s in (-1,1):
        solid([(0,10.555),(10.89*s,5.57),(10.89*s,5.924),(0,10.99)],-9.615,9.615,'slate')
        box(s*10.78,0,5.62,.312,19.33,.421,'timber')
        box(s*9.55,0,6.032,.335,19,.392,'oak')
        for j in range(13):
            y=(j-6)*1.58
            bar((0,y,11.05),(s*10.916,y,5.966),.077,.092,'copper')
        for j in range(5):
            y=(j-2)*4.43
            x=s*9.55
            block(x,y,.87,.87)
            for z,r,d,m in [(.35,.483,.75,'stone'),(.784,.535,.171,'light'),(3.164,.235,4.783,'timber'),
                            (1.038,.291,.233,'iron'),(5.541,.316,.265,'oak'),(5.807,.468,.309,'timber')]:
                cyl(x,y,z,r,d,m,8)
            bar((x,y,4.19),(x-s*1.805,y,5.843),.274,.21,'timber')
            if j<4: bar((x,y,4.24),(x,y+1.667,5.94),.22,.212,'oak')
            if j>0: bar((x,y,4.24),(x,y-1.667,5.94),.22,.212,'oak')
            if j%2==0: lantern(x-s*.33,y,3.153)
        for y in (-9.65,9.65):
            bar((0,y,11),(s*10.969,y,5.925),.251,.278,'oak')
            bar((0,y,10.687),(s*10.969,y,5.613),.104,.302,'copper')
    for j in range(-2,3):
        y=j*4.43
        box(0,y,5.847,19.304,.35,.39,'timber')
        bar((0,y,5.757),(0,y,10.473),.318,.331,'oak')
        for s in (-1,1):
            bar((0,y,10.532),(s*9.603,y,6.051),.342,.325,'timber')
            bar((0,y,6.062),(s*4.745,y,8.155),.226,.263,'oak')
            bar((s*4.755,y,6.073),(s*4.755,y,8.046),.191,.222,'oak')
        if j==0:
            beam((0,0,5.865),(0,0,4.312),.045,'iron',6)
            cyl(0,0,4.112,.62,.71,'glow',8,.407)
            cyl(0,0,3.729,.648,.104,'iron',8,.7)
            cyl(0,0,4.558,.653,.326,'copper',8,.097)
            lights.append((*atelier._world(0,0,3.53),437))
    beam((0,-9.876,11.04),(0,9.876,11.04),.183,'copper',8)
    # Front pediments with scales of trade medallions.
    for a in [0,pi]:
        with frame(0,0,0,a):
            shield=(0,-9.5,7.682)
            beam(shield,(0,-9.765,7.682),1.523,'copper',16)
            beam((0,-9.768,7.682),(0,-9.812,7.682),1.386,'navy',16)
            box(0,-9.833,7.733,.096,.094,1.902,'gold')
            bar((-.977,-9.838,7.985),(.977,-9.838,8.183),.08,.103,'gold')
            for s in (-1,1):
                z=7.382+.098*s
                for e in (-1,1):
                    bar((s*.813,-9.825,z+.687),(s*.813+e*.325,-9.825,z),.027,.03,'gold')
                solid([(s*.813-.362,z),(s*.813,z-.246),(s*.813+.362,z)],-9.9,-9.838,'gold')
            flag(0,-9.623,11.,1.24)
    for s in (-1,1):
        for j in (-1,0,1):
            x=s*6.123
            y=j*5.16
            box(x,y,.94,1.49,3.541,.176,'oak')
            block(x,y,1.49,3.541)
            for ss in (-1,1):
                box(x,y+ss*1.255,.427,1.199,.204,.928,'timber')
            _trunk(x,y+.945,1.036,1.208)
            for i in range(3):
                cyl(x+.184*(i-1),y-.886,1.168,.105,.292,'gold' if i==1 else 'copper',8,.079)
            for k in (-1,1):
                beam((x+.41*k,y-.321,1.193),(x+.41*k,y+.524,1.193),.149,'red' if s>0 else 'navy',8)


def _shade(x,y,a,col):
    """Open, pegged canvas canopy with a draped valance."""
    with frame(x,y,0,a):
        atelier.roof(0,0,6.55,4.79)
        for s in (-1,1):
            beam((s*3.15,-2.315,2.535),(s*3.15,2.315,2.535),.08,'timber',6)
            for yy in [-2.24,2.24]:
                cyl(s*3.17,yy,1.33,.108,2.82,'oak',6)
                block(s*3.17,yy,.198,.198)
            beam((0,2.24,3.93),(s*3.17,2.24,2.51),.083,'timber',6)
            beam((0,-2.24,3.93),(s*3.17,-2.24,2.51),.083,'timber',6)
            for i in range(5):
                def corner(j,k):
                    return (s*3.44*j/5, k*1.314,3.992-1.474*j/5-.197*sin(j*pi/5)-.23*(1-k*k/4))
                for k in range(-2,2):
                    face([corner(i,k),corner(i+1,k),corner(i+1,k+1),corner(i,k+1)],col if i in (0,4) else 'linen')
                x0,y0,z0=corner(i,-2)
                x1,y1,z1=corner(i+1,-2)
                face([(x0,y0,z0),(x1,y1,z1),(x1,y1,z1-.221),((x1+x0)/2,y1,(z1+z0)/2-.355),(x0,y0,z0-.221)],col)
        beam((0,-2.66,3.99),(0,2.66,3.99),.093,'oak',6)
        box(0,0,.78,4.67,1.168,.206,'oak')
        block(0,0,4.67,1.168)
        for i in [-1,1]:
            box(i*1.882,0,.34,.237,.926,.707,'timber')
            _trunk(i*1.62,0,.897,.974)
        for i in range(6):
            beam((-.91+i*.342,-.4,1.049),(-.91+i*.342,.431,1.049),.159,'navy' if i%2 else 'red',8)
        lantern(-2.78,-2.22,2.287)


def _guide(x,y,a):
    with frame(x,y,0,a):
        block(0,0,.391,.391)
        cyl(0,0,.311,.362,.673,'basalt',8,.263)
        cyl(0,0,2.184,.154,3.786,'timber',8,.089)
        for i,sign in enumerate((-1,1,-1)):
            with frame(0,0,3.64-.362*i,i*.816):
                solid([(0,-.135),(1.304*sign,-.135),(1.58*sign,0),(1.304*sign,.135),(0,.135)],-.102,.102,'oak')
                solid([(sign*.915,-.06),(sign*1.21,-.06),(sign*1.38,0),(sign*1.21,.06),(sign*.915,.06)],-.131,-.106,'gold')
        lantern(0,0,4.277)


def _crags(rng,x,y,r):
    for _ in range(10):
        a=rng.random()*tau
        t=rng.uniform(.15,.93)*r
        u,v=x+cos(a)*t,y+sin(a)*t
        rr=rng.uniform(.74,2.58)
        h=rr*rng.uniform(.7,2.3)
        with frame(u,v,-.057,a):
            cyl(0,0,h*.51,rr,h*1.14,'shade',7,rr*.648)
            cyl(0,0,h*1.082,rr*.661,.178,'grass',7,rr*.482)
            block(0,0,rr*1.58,rr*1.58)


def _wagon_circle(x,y,a,n,r):
    with frame(x,y,0,a):
        cyl(0,0,-.052,r+3,.106,'gravel',36)
        for i in range(n):
            t=i*tau/n+.26
            _wheelcart(r*cos(t),r*sin(t),t-.178,i%3==0)
        for s in (-1,1):
            box(0,3.16*s,.459,3.11,.532,.127,'oak')
            block(0,3.16*s,3.11,.532)
            for j in (-1,1):
                box(j*1.16,3.16*s,.201,.221,.463,.436,'timber')
        block(0,0,2.04,2.04)
        cyl(0,0,.11,.966,.22,'basalt',12)
        for j in range(11):
            t=tau*j/11
            box(.914*cos(t),.914*sin(t),.252,.281,.495,.271,'shade',t)
            cyl(.312*cos(t),.312*sin(t),.377+.181*sin(5*t),.149,.684+.268*sin(5*t),'glow',5,.004)
        for j in range(3):
            t=j*tau/3
            beam((1.047*cos(t),1.047*sin(t),0),(0,0,2.23),.049,'iron',4)
        beam((0,0,1.298),(0,0,2.25),.028,'iron',4)
        cyl(0,0,1.166,.281,.463,'iron',12,.414)
        cyl(0,0,1.336,.413,.066,'copper',12)
        lights.append((*atelier._world(0,0,.907),134))


def build(manor,start):
    rng=random.Random(761757)
    for i,x in enumerate((-146,-131,-105,-90)):
        manor(start+i,x,16,0,8.18,8.5)
    group('County • Silk Road / The exchange')
    box(-118,10.2,-.047,71,12.24,.092,'gravel')
    box(-118,-32,-.05,68,55.46,.102,'gravel')
    with frame(-118,-29.51):
        _market_hall()
    for side in (-1,1):
        for j in range(4):
            _shade(-118+side*20.64,-13-j*9.15,-side*pi/2,'navy' if j%2 else 'red')
        _wheelcart(-118+side*29.44,-14.44,.13*side)
        _wheelcart(-118+side*29.44,-29.05,-.14*side,True)
        _guide(-118+side*6.2,-6.26,.16)
        _guide(-118+side*7.32,10.17,1.69)
        for x in (-118+side*16,-118+side*6.38):
            _shade(x,-52,pi,'red' if side<0 else 'navy')
    for label,x,y,n,a,r in [('Oak and flax',-187,30,4,.0,10.2),
                            ('Saffron & indigo',92,-32,6,.36,14.2),
                            ('The cordwainers',183,23,5,1.57,11.6)]:
        group('County • Silk Road / '+label)
        _wagon_circle(x,y,a,n,r)
        side=1 if y>0 else -1
        box(x,(y+side*4.1)/2,-.049,4.34,abs(y)-4.1,.092,'gravel')
        _guide(x+3.5,side*5.19,.18*side)
        for k in [-1,1]:
            _shade(x+k*5.11,y+side*(r+8),0 if side>0 else pi,'red' if k==1 else 'navy')
    group('County • Silk Road / Waymarkers')
    for x in (-211,-69,-36,24,66,142,209):
        for side in [-1,1]:
            _guide(x+side*2.137,side*5.448,.236*x)
    # Clumps track the low moraine, keeping the camp clear of roots.
    group('County • Silk Road / Moraine')
    for x,y,r in [(-188,-46,13),(-44,-37,11),(-85,58,8),(39,-39,9),(89,35,14),(160,-45,14),
                  (214,47,9),(-39,37,8),(-212,61,8)]:
        _crags(rng,x,y,r)
    for idx,(cx,cy,rx,ry,n) in enumerate([
        (-202,-51,25,26,36),(-162,-69,16,10,22),(-84,-70,29,9,33),
        (-37,-33,26,22,30),(-43,-65,28,13,18),(-51,56,37,23,48),
        (-198,66,29,13,29),(-157,54,21,22,25),(-194,11,23,3,13),
        (33,23,21,12,18),(37,-45,25,32,39),(101,31,42,19,50),
        (132,66,73,12,43),(217,37,10,25,13),(179,-50,47,25,51),
        (151,-17,32,6,17),(102,-71,26,7,19),(214,-21,11,9,11),
        (-20,15,10,5,12), (-216,-16,8,6,9)]):
        if idx%4==0:
            group('County • Silk Road / Old growth %02d'%idx)
        planted=[]
        for trial in range(n*9):
            a=rng.uniform(0,tau)
            r=sqrt(rng.random())
            x,y=cx+rx*r*cos(a),cy+ry*r*sin(a)
            if any((x-u)**2+(y-v)**2<6.54 for u,v in planted): continue
            if min(abs(y),abs(x))<8.5 or y>0 and abs(x+118)<9: continue
            if -155<x<-81 and -63<y<28: continue
            if any((x-u)**2+(y-v)**2<r*r for u,v,r in [(-187,30,25),(92,-32,29),(183,23,25)]): continue
            if y>0 and (abs(x+187)<4 or abs(x-183)<4): continue
            if y<0 and abs(x-92)<4: continue
            planted.append((x,y))
            fir(x,y,rng.uniform(5.91,17.719))
            if len(planted)==n: break
