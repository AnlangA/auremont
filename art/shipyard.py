"""The Shipwrights' Close. A caravel in frame on a shore-side slip."""
from atelier import *
import atelier
import stairs
import garden
from harbor import _cargo, _cask

hemp='#b6955f'
tar='#503932'
oxblood='#782634'


def _cord(p,q,r=.032,sag=.24,m=hemp,n=6):
    prev=p
    for k in range(1,n+1):
        t=k/n
        curr=(p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t,p[2]*(1-t)+q[2]*t-4*t*(1-t)*sag)
        beam(prev,curr,r,m,5)
        prev=curr


def _rope_coil(x,y,z,size=.54,layers=2):
    with frame(x,y,z):
        p=None
        for j in range(layers*9+1):
            a=tau*j/9
            q=(size*cos(a),size*sin(a),.05+j*.011)
            if p: beam(p,q,.055,hemp,4)
            p=q
        beam(q,(size*1.58,size*.59,.052),.054,hemp,5)


def _wheel(x,y,z,r,n=20):
    # Treadwheel seen in elevation, with open spokes and pintle-banded hubs.
    with frame(x,y,z):
        beam((0,-.82,0),(0,.82,0),r*.112,'iron',10)
        for side in (-1,1):
            d=side*r*.179
            for k in range(n):
                a,b=k*tau/n,(k+1)*tau/n
                solid([(rr*cos(t),rr*sin(t)) for rr,t in
                      ((r,a),(r,b),(.90*r,b),(.90*r,a))],d-.092,d+.092,'timber')
                if k%3==0:
                    bar((0,d,0),(.948*r*cos(a),d,.948*r*sin(a)),.071*r,.151,'oak')
                    beam((.947*r*cos(a),d-.14,.947*r*sin(a)),
                         (.947*r*cos(a),d+.14,.947*r*sin(a)),.065,'iron',6)
                if side==1:
                    beam((.91*r*cos(a),-d,.91*r*sin(a)),(.91*r*cos(a),d,.91*r*sin(a)),r*.043,'pine',5)
            beam((0,d,0),(0,d+.14*side,0),.166*r,'oak',12)


def _dock():
    # Reconstruction marks: lines generated from a common frame station table.
    # Stern to port is already planked. The near side reveals limbers and floors.
    group('March • Frames of the Morning Star')
    stations=29
    def rib(i,j,s,e=0):
        t=i/(stations-1)
        x=-13.4+26.8*t
        a=j*pi/20.5
        half=4.29*(.6+.62*sin(t*pi*.91))*sqrt(1-t**3.6)+.08
        y=.07+half*(sin(a)**.84)+e
        keel=1.52+.027*x+1.26*(1-t)**6+2.26*t**8
        rail=7.78+2.15*(1-t)**4+1.62*t**6
        rise=(1-cos(a))/(1-cos(pi*12/20.5))
        return (x,s*y,keel+(rail-keel)*rise)
    block(0,0,30.54,15.55)
    box(0,0,.109,30.54,15.55,.21,'rock')
    for s in (-1,1):
        for step in (1.1,4.4,6.5):
            bar((-15,s*step,.39),(15,s*step,1.2),.4,.52,'timber')
    for i in range(stations):
        p=rib(i,0,1)
        x=p[0]
        box(x,0,.82+x*.027,.59,14.68,.28,'oak' if i%4 else 'pine')
        box(x,0,(p[2]+.82+x*.027)/2,.64,1.22,p[2]-.82-x*.027,'timber')
        if i:
            bar(rib(i-1,0,1),p,.49,.62,'timber')
        for s in (-1,1):
            for j in range(12):
                bar(rib(i,j,s),rib(i,j+1,s),.209,.23,'pine' if i%5==0 else 'oak')
                planked=(s==1 or j<=3 or i<=5 or i>=24 or j==8)
                if i and planked:
                    # Flat strake boards, alternating runs, with caulk gaps.
                    e=.142 if j!=8 else .199
                    coords=[rib(u,v,s,e) for u,v in ((i-1,j+.015),(i,j+.015),(i,j+.981),(i-1,j+.981))]
                    face(coords, 'timber' if j==8 else (('oak','oak','pine','oak')[j%4] if j>=4 else 'copper'))
                    if j in (3,8,11):
                        beam(coords[-1],coords[-2],.071,'gold' if j==11 else 'timber',6)
            if i:
                for j in (5,8.6,12):
                    beam(rib(i-1,j,s),rib(i,j,s),.135,'timber',6)
            if not i%3:
                bar((x,s*6.41,.85+x*.027),rib(i,7,s),.218,.229,'timber')
                bar((x,s*4.57,.88+x*.027),rib(i,4,s),.203,.208,'pine')
                for d in (5.88,7.13):
                    box(x,s*d,2.62,.206,.206,4.86,'timber')
                beam((x,s*5.75,4.22),(x,s*7.29,4.22),.125,'oak',6)
        if i%3==0:
            u,v,h=rib(i,10,1)
            beam((x,-v,h),(x,v,h),.151,'timber')
    for side in (-1,1):
        for i in range(6):
            box(-.38,side*(5.845+i*.23),4.39,27.16,.215,.152,'pine' if i%2 else 'oak')
        for i in range(8):
            x=-13.4+2.8714*i
            bar((x,side*7.14,1.09),(x+2.8714,side*7.14,4.18),.161,.172,'oak')
        # Mooring and support stays around the temporary tower.
        for h in (5.21,5.48):
            box(-.42,side*7.13,h,26.12,.076,.087,'timber')
    for j in range(1,13):
        for s in (-1,1):
            p0,p1=rib(0,j-1,s),rib(0,j,s)
            face([(-13.45,0,p0[2]),(-13.45,p0[1],p0[2]),(-13.45,p1[1],p1[2]),(-13.45,0,p1[2])],
                 'copper' if j<5 else 'navy')
    with frame(-13.5,0,0,-pi/2):
        for k in range(-2,3):
            window(k*.87,0,7.81,.639,1.12)
        for h in (7.57,9.08,9.47): box(0,-.09,h,5.25,.18,.128,'gold')
        for s in (-1,1):
            lantern(s*2.21,-.33,9.88)
        banner(0,-.17,7.4,1.6,2.3)
        box(0,-.17,3.78,.36,.33,5.1,'timber')
    bar((13.23,0,3.84),(13.46,0,9.63),.32,.44,'oak')
    beam((11,0,7.87),(17.32,0,11.32),.241,'pine',10,.13)
    for x,z in ((-9.1,16.4),(-1.41,25.3),(8.86,16.72)):
        beam((x,0,2.65),(x-.34,0,z),.368,'pine',12,.165)
        for f in (.52,.63,.77,.89,.947):
            cyl(x-.34*f,0,2.65+(z-2.65)*f,.40-.193*f,.11,'iron',10)
        if x<0:
            beam((x-.29,-3.78,z-3),(x-.29,3.78,z-3),.15,'oak',9)
            for s in (-1,1):
                _cord((x-.3,0,z-.24),(x-.29,s*3.78,z-3),.024,.12)
        for s in (-1,1):
            for q in (-1,1):
                _cord((x-.31,0,z-1.5),(x+q*2.86,s*6.45,1.36),.043,.37,tar)
    _cord((-9.41,0,16.2),(-1.75,0,24.95),.067,.38,tar)
    _cord((-1.75,0,24.95),(17.19,0,11.26),.055,.46,tar)
    flag(-1.75,0,25.22,1.46)
    for i in range(8):
        t=i/7
        beam((-8.23,-7.41-1.07*(1-t),4.41*t),(-7.33,-7.41-1.07*(1-t),4.41*t),.049,'pine')
    for q in (-8.23,-7.33):bar((q,-8.48,0),(q,-7.28,5.12),.124,.122,'oak')
    block(-7.78,-7.99,1.01,1.2)


def _derrick():
    group('March • Crown mast crane')
    block(0,0,7.46,7.46)
    for z,r,h,m in ((.38,3.61,.76,'rock'),(.95,3.74,.38,'light'),(1.4,3.21,.68,'timber'),(1.78,3.31,.194,'iron')):
        cyl(0,0,z,r,h,m,12)
    for t in (-1,1):
        for h in (2.4,8.6,11.98,14.14):
            box(0,t*(2.168-.63*(h-1.77)/13.13),h,4.38-.09*h,.375,.329,'oak')
    for h in (9,12.2):
        box(0,0,h,4.91,4.55,.26,'floor')
    for s in (-1,1):
        for t in (-1,1):
            bar((s*1.95,t*2.16,1.77),(s*1.26,t*1.52,14.9),.505,.49,'timber')
            for h in (2.76,8.86):
                bar((s*1.78,t*1.91,h),(-s*1.54,t*1.7,h+5.49),.29,.29,'pine')
        bar((s*1.48,-1.47,8.78),(s*.41,-12.07,16.1),.347,.377,'oak')
        bar((s*1.29,1.49,13.69),(s*.41,-12.07,16.1),.254,.28,'timber')
        beam((s*1.34,2.06,14.99),(s*.42,-12.07,16.26),.075,tar)
        with frame(s*2.45,0,5.6,pi/2):
            _wheel(0,0,0,2.86,30)
        beam((s*1.37,0,5.6),(s*3.32,0,5.6),.39,'iron',10)
        face([(s*2.64,-2.18,14.4),(s*2.64,2.18,14.4),(0,2.18,17.02),(0,-2.18,17.02)],'tile')
        for t in (-1,1):
            bar((s*2.68,t*2.22,14.34),(0,t*2.22,17.12),.23,.26,'oak')
        beam((s*.42,-12.07,16.15),(s*.42,-12.07,11.46),.049,hemp,5)
        beam((0,-12.07,11.53),(s*1.8,-12.07,9.3),.049,hemp,5)
    beam((-.73,-12.07,16.15),(.73,-12.07,16.15),.25,'iron',10)
    for j in range(4): box(0,-12.07,9.16+j*.14,6.34,.49,.127,'pine' if j%2 else 'oak')
    for i in (-1,1): box(1.8*i,-12.07,9.36,.125,.526,.615,'iron')
    flag(0,0,17.04,1.25)
    banner(0,-2.02,13.83,1.12,3.19)
    for s in (-1,1):
        solid([(-2.34,14.46),(2.34,14.46),(0,16.72)],s*1.81-.09,s*1.81+.09,'plaster')
        beam((0,s*1.97,14.4),(0,s*1.97,16.8),.14,'oak')
        banner(0,s*1.66,8.41,1.91,4.2)


def _anchor(x,y,z,s):
    with frame(x,y,z):
        def pt(i,r):
            return (s*r*cos(tau*i/15),0,s*r*sin(tau*i/15)+s*.87)
        for i in range(15): beam(pt(i,.182),pt(i+1,.182),.044*s,'gold',6)
        beam((0,0,s*.738),(0,0,-s*.932),.079*s,'gold',8)
        beam((-.52*s,0,s*.525),(.52*s,0,s*.525),.075*s,'gold',8)
        for t in (-1,1):
            for a,b,c,d in [(0,-.936,.427,-.816),(.427,-.816,.695,-.432)]:
                beam((a*s*t,0,b*s),(c*s*t,0,d*s),.069*s,'gold')
            solid([(u*s*t,v*s) for u,v in ((.707,-.233),(.472,-.41),(.768,-.541))],-.062*s,.062*s,'gold')


def _bench(x,y,a,kind):
    with frame(x,y,0,a):
        block(0,0,3.83,1.39)
        for s in (-1,1):
            for t in (-1,1): box(1.68*s,.51*t,.46,.163,.173,.92,'timber')
            box(0,.51*s,.29,3.61,.124,.129,'timber')
        box(0,0,.936,3.92,1.39,.151,'oak')
        if kind==0:
            box(0,0,1.024,3.17,1.109,.02,'linen')
            for s in (-1,1):
                beam((s*1.6,-.64,1.11),(s*1.6,.64,1.11),.074,'pine',8)
                for j in range(10):
                    def p(i):
                        return ((i-5)*.26,.413*s*sin(i*pi/10)**.63,1.04)
                    beam(p(j),p(j+1),.014,'navy',4)
                for j in range(int(s>0),6):
                    box(0,.047*j*s,1.041,2.71-.12*j,.012,.01,'iron')
            for j in range(11): box((j-5)*.26,0,1.044,.011,.86,.012,'navy')
            cyl(-1.74,.41,1.21,.095,.35,'iron',8)
            beam((-1.74,.41,1.27),(-1.58,.47,1.854),.029,'linen')
        elif kind==1:
            for j in (-1,1):
                box(j*1.06,0,1.157,.092,.766,.296,'timber')
            for i in range(14):
                x0=(i-7)*.243
                x1=x0+.243
                for s in (-1,1):
                    w0=sin((i+.4)/14.8*pi)**.755*.506
                    w1=sin((i+1.4)/14.8*pi)**.755*.506
                    z0=1.636+.31*(x0/1.72)**4
                    z1=1.636+.31*(x1/1.72)**4
                    face([(x0,0,1.211),(x1,0,1.211),(x1,s*w1,z1),(x0,s*w0,z0)],'oak')
                    beam((x0,s*w0,z0),(x1,s*w1,z1),.023,'gold')
            for x0,h in ((-.76,2.8),(.36,3.22),(1.04,2.57)):
                cyl(x0,0,(1.213+h)*.5,.035,h-1.213,'oak',6)
                face([(x0,0,h-.1),(x0,0,1.766),(x0-.64,0,1.799)],'linen')
                beam((x0,0,h),(1.62 if x0>0 else -1.62,0,1.852),.011,'timber',4)
        else:
            _rope_coil(1.08,0,1.02,.49,2)
            for i in range(3):
                x0=-1.53+i*.522
                box(x0,-.17,1.056,.053,.79,.082,'pine')
                box(x0,.21,1.084,.316,.131,.14,'iron')
            cyl(1.62,.4,1.26,.05,.47,'glow',6)


def _guild():
    group('March • Shipwright hall')
    # Massive limestone arcade and gabled timber roof. All eight bays are one room.
    portal(0,0,0,3.6,5.32,.64,'stone',25.4,8.03)
    door('Shipwright','Royal Shipwrights',0,0,0,3.6,5.32,True)
    trim(0,-.39,0,3.6,5.32,.38,.392,'light',16)
    trim(0,-.388,0,4.42,5.746,.354,.132,'shade',16)
    box(0,17.91,4.01,25.4,.56,8.02,'stone')
    block(0,17.91,25.4,.56)
    box(0,8.96,.001,25.01,17.54,.049,'floor')
    atelier.roof(0,9,26.1,19.06)
    for s in (-1,1):
        box(12.41*s,9,4.01,.58,17.89,8.02,'stone')
        block(12.41*s,9,.58,17.89)
        for i in (1,2):
            with frame(0,0 if i==1 else 18,0,0 if i==1 else pi):
                for j in (4.54,8.01,10.93):
                    window(s*j,-.327,1.75,1.53,4.36)
                for h,m in ((.31,'rock'),(.628,'light'),(6.62,'light'),(7.85,'timber')):
                    box(7.4*s,-.366,h,10.47,.372,.432 if h==.31 else .214,m)
        with frame(12.7*s,9,0,s*pi/2):
            for x in (-6.56,-3.28,0,3.28,6.56):
                window(x,0,1.72,1.35,4.29)
                with frame(x,.62,0,pi):
                    window(0,0,1.76,1.39,4.21)
                box(x,.494,1.74,1.78,.28,.145,'shade')
            solid([(-9.54,8),(0,15.5),(9.54,8)],-.02,.58,'plaster')
            box(0,-.118,8.24,19.11,.27,.3,'timber')
            for x in range(-7,8):
                h=6.7-.801*abs(x)
                box(x,-.098,8.1+h*.5,.129,.24,h,'timber')
            window(0,-.225,9.17,2.66,3.51)
        for x in (2.92,6.24,9.49,12.4):
            for y in (-.504,18.37):
                box(s*x,y,3.9,.432,.517,7.81,'stone')
                block(s*x,y,.48,.589)
                for z in (.33,.755,5.8,6.98,7.47):
                    box(s*x,y,z,.642,.71,.299,'light' if z>.5 else 'shade')
        for j in (3,6.24,9.49,12.34):
            box(j*s,-.564,7.4,.234,.233,1.4,'timber')
        for j in (2.91,9.48):
            lantern(j*s,-.917,3.16)
        for j in (6.24,12.44):
            banner(j*s,-.813,6.86,1.29,3.44)
        # Exterior posts and telltales for the main working loft.
        for j in range(7):
            x=s*(3.83+1.343*j)
            bar((x,-.31,6.6),(x,-1.288,8.177),.15,.153,'oak')
        # Sail loft roof, tiled slopes, purlins, and projecting eaves.
        y0=9+s*9.94
        side=[(-13.36,y0,7.83),(13.36,y0,7.83),(13.36,9,15.61),(-13.36,9,15.61)]
        face(side,'slate')
        box(0,y0,7.74,26.97,.23,.35,'timber')
        for j in range(1,13):
            f=j/13
            box(0,9+s*9.94*f,15.61-7.78*f,26.85,.19,.105,'blue')
        for x in (-13.27,-9.21,-4.61,0,4.61,9.21,13.27):
            bar((x,y0,7.78),(x,9,15.62),.235,.238,'copper' if abs(x)>13 else 'timber')
        # Two rows of dormers back and front.
        for u in (-9.03,-5.53,5.53,9.03):
            with frame(u,9+s*8.84,8.48,pi if s>0 else 0):
                solid([(-1.13,0),(-1.13,2.14),(0,3.34),(1.13,2.14),(1.13,0)],0,2.84,'oak')
                window(0,-.028,.241,1.184,1.702)
                for k in (-1,1):
                    face([(k*1.319,-.31,2.074),(k*1.319,3.94,2.074),(0,3.94,3.509),(0,-.31,3.509)],'copper')
                    bar((0,-.36,3.519),(k*1.343,-.36,2.054),.133,.142,'gold')
        for j in range(4):
            y=2.86+j*3.97
            box(11.84*s,y,3.8,.331,.43,7.6,'timber')
            block(11.84*s,y,.42,.51)
            bar((11.83*s,y,5),(9.39*s,y,7.81),.222,.291,'oak')
        with frame(0,17.612):
            for j in (4.54,8.01,10.93):
                trim(j*s,-.06,1.75,1.53,4.36,.18,.16,'light')
        for x in (4.03,8.21):
            for y in (4.45,12.8):
                _bench(s*x,y,0,(int(x)+int(y)+(s>0))%3)
        for y in (7.5,9.48):
            _cask(s*10.52,y,.03)
            block(s*10.52,y,.94,.94)
    beam((-13.53,9,15.64),(13.53,9,15.64),.199,'copper',9)
    for i in range(7):
        x=(i-3)*3.91
        box(x,9,7.59,.31,18.02,.271,'timber')
        for s in (-1,1):
            bar((x,9+s*8.83,7.71),(x,9,15.34),.33,.31,'oak')
            bar((x,9,7.76),(x,9+s*4.27,11.54),.21,.219,'timber')
        box(x,9,11.46,.248,.302,7.43,'timber')
    for x in (-7.81,0,7.81):
        beam((x,9,7.42),(x,9,5.69),.042,'iron',6)
        for i in range(8):
            p=i*pi/4
            q=p+pi/4
            beam((x+1.32*cos(p),9+1.32*sin(p),5.63),(x+1.32*cos(q),9+1.32*sin(q),5.63),.075,'gold')
            beam((x,9,6.35),(x+1.32*cos(p),9+1.32*sin(p),5.63),.039,'iron',5)
            cyl(x+1.32*cos(p),9+1.32*sin(p),5.83,.069,.361,'glow',6)
        lights.append((*atelier._world(x,9,4.71),1580))
    # Compass rose on a blue sail and model anchor to the rear.
    # Sail loft over the drafting benches, looking across the open nave.
    stairs.flight(2.47,6.8,0,0,1.56,7.25,4.24)
    stairs.gallery(6.41,15.36,4.24,9.68,2.62)
    stairs.rail((1.57,14.05,4.24),(1.57,16.67,4.24))
    stairs.rail((3.25,14.05,4.24),(11.25,14.05,4.24))
    stairs.rail((11.25,14.05,4.24),(11.25,16.67,4.24))
    stairs.rail((1.57,16.67,4.24),(11.25,16.67,4.24))
    for x in (3.48,7.42,11.18):
        box(x,15.36,2.05,.26,.28,4.1,'timber')
    box(0,17.45,4.54,4.18,.17,5.38,'navy')
    box(0,17.522,4.54,4.45,.139,5.69,'gold')
    _anchor(0,17.272,4.47,1.922)
    _bench(0,15.61,0,1)
    for k in (-1,1):
        for j in range(4):
            x=k*(3+j*2.52)
            banner(x,17.433,7.39,.97,2.1)
    # Front pavilion with Dutch gable, terraced belfry and crown.
    solid([(-3.94,7.3),(3.94,7.3),(3.94,9.85),(0,14.48),(-3.94,9.85)],-1.32,5.31,'stone')
    for s in (-1,1):
        bar((0,-1.53,14.7),(s*4.318,-1.53,9.633),.247,.379,'light')
        face([(s*4.318,-1.53,9.64),(0,-1.53,14.71),(0,5.48,14.71),(s*4.318,5.48,9.64)],'slate')
        box(s*3.28,-1.424,8.63,.363,.276,2.77,'shade')
        banner(s*2.81,-1.683,9.56,1.14,2.72)
    for h in (7.38,9.85): box(0,-1.418,h,8.29,.39,.26,'light')
    beam((0,-1.45,9.71),(0,-1.58,9.71),2.05,'gold',28)
    beam((0,-1.58,9.71),(0,-1.65,9.71),1.91,'navy',28)
    _anchor(0,-1.772,9.71,1.572)
    for i in range(16):
        a=tau*i/16
        ball(1.71*cos(a),-1.67,9.71+1.71*sin(a),.078,.07,.078,'gold',6)
    for z,r,h,m in ((15.72,2.42,.71,'stone'),(16.24,2.54,.26,'light'),(18.84,2.41,.35,'light')):
        cyl(0,9,z,r,h,m,12)
    for i in range(12):
        a=tau*i/12
        cyl(2.03*cos(a),9+2.03*sin(a),17.58,.129,2.71,'light',8)
    cyl(0,9,17.93,.52,1.066,'gold',14,top=.38)
    cyl(0,9,17.31,.754,.24,'gold',14,top=.533)
    for z,r,h,t,m in ((19.4,2.62,.79,1.72,'copper'),(20.28,1.72,.97,1.2,'copper'),
                        (21.03,1.21,.53,1.32,'gold'),(23.19,1.38,3.82,.056,'copper')):
        cyl(0,9,z,r,h,m,12,t)
    flag(0,9,25.06,1.266)


def _ropewalk():
    # Open spinning-gallery. Each length is tensioned at the capstan and
    # supported by a string of adjustable tressels.
    group('March • Cables and cordage')
    for row in (-1,1):
        y=row*3.35
        block(0,y,29.46,2.8)
        for k in range(7):
            x=(k-3)*4.25
            for s in (-1,1):
                bar((x,y+.88*s,.062),(x,y+.151*s,1.86),.155,.176,'oak')
            box(x,y,.13,.52,2.04,.233,'timber')
            box(x,y,1.571,.163,2.11,.164,'oak')
            for a in (-1,0,1):
                cyl(x,y+a*.822,1.727,.054,.265,'timber',6)
            if k<6:
                for a in (-1,1):
                    _cord((x,y+a*.512,1.714),(x+4.25,y+a*.512,1.714),.069,.091,hemp,5)
        for s in (-1,1):
            x=s*13.56
            cyl(x,y,.898,.418,1.786,'oak',9)
            for h in (.071,.951,1.81): cyl(x,y,h,.698,.136,'timber',12)
            for h in range(7): cyl(x,y,1.071+h*.099,.552,.092,hemp,12)
            for i in range(2):
                box(x,y,1.893,2.15,.106,.127,'iron',pi/4+pi*i/2)
            for h in (.15,.94):cyl(x,y,h,.736,.115,'iron',12)
    for i in range(4):
        x=(i-1.5)*8.54
        for s in (-1,1):
            box(x,s*5.02,3.796,.286,.318,7.62,'timber')
            block(x,s*5.02,.4,.4)
            box(x,s*5.02,.48,.591,.58,.96,'stone')
            box(x,s*5.02,1.036,.68,.677,.173,'shade')
            bar((x,s*5.02,5.04),(x,s*3.81,6.34),.16,.21,'oak')
            box(x,s*5.02,7.66,.534,.536,.21,'pine')
            if i in (0,3): flag(x,s*5.02,7.72,.83)
        box(x,0,6.31,.287,10.99,.346,'oak')
        for y in (-4.064,4.064): lantern(x,y,5.788)
        if i<3:
            for s in (-1,1):
                _cord((x,s*5.02,7.41),(x+8.54,s*5.02,7.41),.052,.33,tar)
                # Hanging sails, reefed at a different level on each frame.
                free=1.24 if (i+s)%3==0 else 3.42
                def cloth(u,v):
                    return (x+.124+u*8.281,s*(5.02-.65*sin(pi*v)*sin(pi*u)),
                            7.399-1.32*u*(1-u)-free*v*(.93+.129*sin(u*5+i)))
                for j in range(13):
                    u=j/13
                    for k in range(4):
                        v=k/4
                        face([cloth(u,v),cloth(u+1/13,v),cloth(u+1/13,v+.25),cloth(u,v+.25)],
                             oxblood if j in (0,12) else 'linen')
                    if j%3==0:
                        beam(cloth(u,0),cloth(u,1),.037,'oak')
                _cord((x,s*5.02,5.97),(x+8.54,s*5.02,5.97),.047,.41,hemp)


def _sawpit():
    group('March • Saw pits')
    atelier.roof(0,0,29.86,10.57)
    for s in (-1,1):
        face([(-14.91,s*5.43,5.25),(-14.91,0,8.64),(14.91,0,8.64),(14.91,s*5.43,5.25)],'tile')
        box(0,s*5.421,5.233,30.074,.172,.27,'oak')
        box(0,s*4.63,5.041,29.352,.311,.337,'timber')
        for j in range(7):
            x=(j-3)*4.739
            block(x,s*4.63,.521,.521)
            box(x,s*4.63,.531,.65,.65,1.078,'stone')
            box(x,s*4.63,3.077,.392,.392,4.632,'timber')
            for z in (.946,4.663): box(x,s*4.63,z,.62,.621,.154,'iron')
            bar((x,s*4.619,3.378),(x,s*2.833,5.19),.223,.257,'oak')
            bar((x,s*5.47,5.23),(x,0,8.65),.26,.26,'timber')
            if s==1:
                box(x,0,5.12,.317,9.85,.331,'timber')
                bar((x,0,5.062),(x,0,8.596),.225,.258,'pine')
            if j%2==1: lantern(x,s*4.173,4.419)
        _bench(0,s*2.9,0,2)
        for x in (6.16,-6.16):
            for j in (-1,1):
                box(x+j*1.61,s*2.9,.484,.364,1.46,.968,'oak')
            box(x,s*2.9,1.15,5.131,1.26,.268,'pine')
            block(x,s*2.9,5.14,1.288)
            for j in range(4):
                box(x,s*2.9-.331+j*.21,1.308,2.27,.032,.062,'iron')
    beam((-15.01,0,8.63),(15.01,0,8.63),.163,'copper',8)
    for j in (-1,1):
        _timbers(11.7*j,2.7,3.55,False)
        _cargo(11.7*j,-2.84,j*.101,j+3)


def _timbers(x,y,n,logs):
    with frame(x,y):
        block(0,0,n+.41,2.8)
        for s in (-1,1):
            box(s*n*.376,0,.12,.422,2.642,.245,'timber')
        if logs:
            for k in range(3):
                for j in range(5-k):
                    u=(j-2+.5*k)*.53
                    z=.493+k*.45
                    r=.25-.003*((k*7+j)%5)
                    end=(n-.27*(j%2))*.5
                    beam((-end,u,z),(end,u,z),r,'bark',9)
                    for s in (-1,1):
                        face([(s*(end+.006),u+r*.89*cos(tau*v/9),z+r*.89*sin(tau*v/9)) for v in range(9)],'pine')
        else:
            for k in range(5):
                for j in range(5):
                    box((j%2)*.201,(j-2)*.444,.347+k*.211,n,.411,.182,'pine' if (j+k)%2 else 'oak')
                if k%2==0:
                    for s in (-1,1):
                        box(s*n*.285,0,.447+k*.211,.133,2.391,.052,'timber')


def build(manor,start):
    group('March • Royal yards')
    box(-22,0,-.061,35.91,86.25,.138,'gravel')
    box(22,-14,-.056,36.91,18.56,.127,'gravel')
    box(22,34,-.056,34.65,15.47,.126,'grass')
    box(-22,32,-.055,34.32,19.45,.132,'grass')
    for x in (-4.9,4.9):
        box(x,0,-.025,.158,86,.091,'rock')
        for y in (-39,-26,-14,1,15,30,40):
            cyl(x,y,.306,.267,.617,'shade',8,.202)
            cyl(x,y,1.412,.092,1.894,'iron',8)
            lantern(x,y,2.554)
            block(x,y,.496,.496)
    with frame(-22.5,-2.9): _dock()
    with frame(-18.8,10.52): _derrick()
    with frame(22,7): _guild()
    with frame(-22,-29): _ropewalk()
    with frame(22,-13): _sawpit()
    for i,x in enumerate((10.81,22,33.19)):
        manor(start+i,x,-32,pi,8.04,8.02)
        group('March • Sailmakers close')
        if i<2:
            garden.tree(x+5.52,-32.46,0,1.17,i)
            garden.bed(x+5.52,-36.73,0,1.74,4.61)
    for i,y in enumerate((8,12.36,16.72)):
        _timbers(-31,y,13.27-i,i%2==0)
        _cargo(-10,y,.147*i,i)
    for x,y,s,k in [(-32,31.7,1.58,1),(-10,32.5,1.5,3)]:
        garden.tree(x,y,0,s,k)
    group('March • Mast seasoning court')
    for x in (-26,-18):
        for y in (24.32,32,39.68):
            _timbers(x,y,6.52,y==32)
    for i in range(3):
        _rope_coil(-29+i*1.55,-14.64,.017)
    block(-27.38,-14.64,4.69,1.37)
    _timbers(-14,-15,10,False)
    for x in (9,35):
        _cargo(x,2.21,.187,1)
        _timbers(x,37.8,4.8,False)
    for y in (29.93,37.04):
        for s in (-1,1): garden.bed(22+s*4.4,y,0,6.64,1.46)
    with frame(22,33.48):
        cyl(0,0,.24,1.54,.46,'rock',12)
        cyl(0,0,.521,1.207,.19,'light',12)
        cyl(0,0,1.881,.921,2.661,'stone',12,.651)
        cyl(0,0,3.27,1.076,.233,'light',12)
        ball(0,0,3.985,.663,.663,.663,'copper',12)
        flag(0,0,4.61,1.71)
        block(0,0,2.723,2.723)
