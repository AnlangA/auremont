"""Hippodrome des Aigles • racing green, conservatory and Grand Prix salon."""
from atelier import *
import atelier
from woodland import fir

VERD = '#245559'
LIVERY = '#71304a'
LIME = '#cbd4a0'
DUST = '#ae7952'
BRONZE = '#594331'

def _lane(x,y,w,d,m='gravel',z=.0):
    box(x,y,z-.033,w,d,.066,m)

def _cup(x,y,z,k,metal='gold'):
    with frame(x,y,z):
        for a,b,r,t,m in [(0,.11,.4,.4,'basalt'),(.11,.16,.429,.429,'gold'),
                           (.16,.3,.4,.28,'oak'),(.3,.42,.31,.105,metal),
                           (.42,.76,.105,.088,metal),(.76,.88,.088,.254,metal),
                           (.88,1.04,.254,.34,metal),(1.04,1.37,.34,.405,metal),
                           (1.37,1.436,.432,.436,metal),(1.436,1.53,.44,.19,metal),
                           (1.53,1.623,.19,.042,metal)]:
            cyl(0,0,k*(a+b)/2,r*k,(b-a)*k,m,10,t*k)
        box(0,-k*.35,k*.207,k*.32,k*.034,k*.098,'gold')
        ball(0,0,k*1.67,.092*k,.092*k,.102*k,metal,6)
        for side in (-1,1):
            points=[(side*u*k,0,v*k) for u,v in ((.377,1.28),(.52,1.414),(.655,1.35),(.652,1.18),(.47,1.035),(.276,.976))]
            for a,b in zip(points,points[1:]): beam(a,b,.045*k,metal,5)

def _steed(x,y,z,k):
    # Cast-bronze galloping racehorse, set on the two rear hooves.
    def at(x,z,t=0): return (x*k,t*k,z*k)
    def mass(x,z,rx,rz,ry,m=BRONZE,t=0):
        ball(x*k,t*k,z*k,rx*k,ry*k,rz*k,m,10)
    def line(path,m=BRONZE,t=0):
        for (a,b,r),(c,d,u) in zip(path,path[1:]):
            beam(at(a,b,t),at(c,d,t),k*r,m,9,k*u)
    with frame(x,y,z):
        mass(-.05,1.43,.788,.361,.298)
        mass(-.57,1.379,.367,.392,.314)
        mass(.449,1.57,.33,.402,.312)
        line([(.361,1.55,.32),(.686,1.98,.236),(.986,2.273,.152)])
        mass(.988,2.205,.2,.236,.18)
        line([(1.028,2.28,.148),(1.407,2.018,.098)])
        mass(1.418,2.02,.115,.1,.122)
        line([(-.784,1.514,.087),(-1.1,1.414,.116),(-1.44,1.44,.089),(-1.798,1.688,.045),(-2,1.656,.005)])
        for t in [-1,1]:
            mass(1.088,2.267,.036,.036,.025,'gold',.144*t)
            line([(.951,2.345,.058),(.885,2.587,.005)],t=.088*t)
            line([(.482,1.59,.151),(.838,1.162,.092),(1.041,.993,.072),
                  (1.38,.98,.04),(1.555,.933,.061)] if t<0 else
                 [(.472,1.638,.123),(.655,1.33,.112),(.848,1.242,.071),
                  (.646,.86,.049),(.713,.751,.065)],t=.164*t)
            line([(-.541,1.398,.2),(-.486,.962,.126),(-.847,.596,.072),
                  (-.961,.16,.042),(-.911,.028,.076)] if t<0 else
                 [(-.506,1.412,.185),(-.745,.942,.097),(-1.131,.71,.07),
                  (-1.343,.25,.045),(-1.40,.022,.079)],t=.168*t)
            for u in range(5):
                line([(-.808,1.52,.024),(-1.26,1.474-u*.048,.019),
                      (-1.68-u*.035,1.62-u*.082,.007)],t=.043*t)
            for u in range(9):
                a=.255+u*.069
                line([(a,1.98+u*.047,.072),(a-.231,1.931+u*.045,.009)],t=.04*t)
            beam(at(1.29,2.197,.119*t),at(.53,1.766,.289*t),k*.012,'gold',4)
        beam(at(1.343,2.158,-.114),at(1.326,2.146,.114),.019*k,'gold',5)

def _pavilion():
    group('County • Equestrian • Grand Prix gallery')
    W=14
    D=18
    atelier.roof(0,D/2,29,19)
    portal(0,0,0,4,5.36,.54,'stone',28,8.8)
    door('GrandPrix','Grand Prix Salon',0,0,0,4,5.36,True)
    trim(0,-.29,0,4,5.36,.42,.31,'light')
    trim(0,-.49,0,4.08,5.4,.129,.069,'gold')
    trim(0,.26,0,4,5.36,.26,.23,'oak')
    box(0,18,4.4,28,.57,8.8,'stone')
    block(0,18,28,.57)
    for s in [-1,1]:
        box(s*14,9,4.4,.55,18,8.8,'stone')
        block(s*14,9,.55,18)
    _lane(0,9,28,18,'marble',.024)
    _lane(0,9,3.12,17.86,'red',.042)
    for s in [-1,1]: _lane(s*1.42,9,.069,17.8,'gold',.05)
    box(0,9,8.83,30,20,.48,'light')
    box(0,9,8.48,29.2,19.2,.3,VERD)
    box(0,9,8.25,29,19,.159,'gold')
    box(0,9,9.156,30.42,20.42,.23,VERD)
    # High four-sided Mansard and looped copper mullions.
    for j,(w,d,z,t,u,h,m) in enumerate(((15,10,9.22,12.4,7.4,13.61,'slate'),
                                          (12.4,7.4,13.61,8.8,3.8,14.6,'copper'))):
        ring=[(a*w,9+b*d,z) for a,b in ((1,-1),(1,1),(-1,1),(-1,-1))]
        roof=[(a*t,9+b*u,h) for a,b in ((1,-1),(1,1),(-1,1),(-1,-1))]
        for i in range(4):
            face([ring[i-1],ring[i],roof[i],roof[i-1]],m)
            beam(ring[i],roof[i],.17,VERD,6)
            beam(roof[i-1],roof[i],.112,'gold',6)
        if j: face(roof,'copper')
    for x,y,a,span,panels in ((0,0,0,28,7),(14,9,pi/2,18,5),
                               (0,18,pi,28,7),(-14,9,-pi/2,18,5)):
        with frame(x,y,0,a):
            dx=span/panels
            for j in range(panels+1):
                u=dx*(j-panels*.5)
                if a==0 and abs(u)<2.5: u=copysign(2.72,u)
                box(u,-.302,4.23,.482,.534,8.46,'light')
                box(u,-.604,4.343,.108,.119,6.54,'shade')
                for z,w in ((.54,.99),(1.22,.793),(7.63,.744),(8,.932)):
                    box(u,-.33,z,w,w,.349,VERD if z==1.22 else 'light')
                if j==panels: continue
                xx=dx*(j-panels*.5+.5)
                if a==0 and abs(xx)<1.: continue
                window(xx,-.312,1.38,2.237,5.38)
                trim(xx,-.392,1.311,2.58,5.656,.119,.117,VERD)
                box(xx,-.408,.71,dx,.33,.32,'shade')
                ball(xx,-.422,7.408,.23,.151,.342,'gold',6)
                # Second, softly backlit, leaded window on the interior side.
                with frame(xx,.315,0,pi):
                    arch(0,0,2.228,2.28,4.807,.07,'#d2dad4')
                    trim(0,-.06,2.228,2.28,4.807,.168,.159,'oak')
                    for m in (-.678,0,.678): box(m,-.063,4.483,.073,.07,4.363,VERD)
                    for z in (3.4,4.58,5.844): box(0,-.081,z,2.284,.08,.069,VERD)
            if a: box(0,.326,1.11,span,.081,.167,'timber')
    # Triple pediment, flying ribbons and central bronze cup.
    for x in [-10.,0.,10.]:
        w=4.96 if x==0 else 3.11
        zz=12.69 if x==0 else 11.31
        solid([(-w+x,8.75),(w+x,8.75),(x,zz)],-1.05,2.03,'stone')
        for s in [-1,1]:
            bar((x+s*w,-1.176,8.8),(x,-1.176,zz),.343,.436,'light')
            bar((x+s*w*.819,-1.31,9.044),(x,-1.31,zz-.52),.091,.21,'gold')
        with frame(x,-1.176,10.18 if x==0 else 9.85):
            for r,d,m in [(1.082,.23,VERD),(.949,.255,'gold'),(.786,.27,LIVERY)]:
                beam((0,0,0),(0,-d,0),r if x==0 else r*.64,m,16)
            if x==0:
                for j in range(12):
                    a=j*pi/6
                    ball(.655*cos(a),-.292,.655*sin(a),.041,.032,.041,'gold',5)
                beam((0,-.308,0),(0,-.308,.55),.035,'gold',5)
                beam((0,-.308,0),(.32,-.308,-.119),.035,'gold',5)
            else: ball(0,-.311,0,.257,.102,.26,'gold')
        flag(x,0,zz+.78)
    for s in (-1,1):
        for y in [1,17]:
            x=13*s
            cyl(x,y,10.1,1.599,2.41,'stone',10)
            cyl(x,y,11.23,1.844,.29,'light',10)
            cyl(x,y,11.48,1.713,.24,VERD,10)
            cyl(x,y,13.874,1.839,4.808,'copper',10,.118)
            ball(x,y,16.27,.209,.209,.288,'gold',8)
        for x in (2.811,9.921):
            banner(x*s,-.716,7.501,.972,3.03)
        lantern(2.728*s,-.89,3.057)
    # The pavilion's raised cupola.
    cyl(0,9,15.727,3.58,3.024,'sage',16)
    for j in range(12):
        with frame(0,9,0,j*pi/6):
            window(0,-3.55,14.834,.93,2.027)
            cyl(.944,-3.485,15.983,.112,3.146,'light',8)
    for z,h,r,t,m in [(17.39,.41,3.991,4.19,'light'),(17.728,.27,4.163,4.08,'gold'),
                      (18.21,.738,4.161,3.458,'copper'),(19.24,1.343,3.458,3.148,VERD),
                      (20.447,1.119,3.148,2.633,'copper'),(21.44,.982,2.633,1.374,VERD),
                      (22.424,1.04,1.374,.2,'gold')]:
        cyl(0,9,z,r,h,m,16,t)
    flag(0,9,22.893,1.65)
    _salon()

def _salon():
    group('County • Equestrian • Salon des victoires')
    # Tall wall display displaying the Gold Cup.
    box(0,17.436,4.126,7.71,.441,8.031,'timber')
    arch(0,17.093,.28,6.184,7.79,.266,LIVERY)
    trim(0,16.936,.28,6.184,7.79,.12,.154,'gold')
    # High-relief champion over a green enamel cartouche.
    beam((0,16.89,5.812),(0,16.72,5.812),1.705,'gold',24)
    beam((0,16.713,5.812),(0,16.692,5.812),1.612,VERD,24)
    _steed(.184,16.435,4.701,.83)
    for j in range(16):
        a=j*pi/8
        ball(1.55*cos(a),16.65,5.812+1.55*sin(a),.046,.053,.046,'gold',6)
    _cup(0,15.492,1.312,2.08)
    block(0,15.492,2.35,2.35)
    for z,h,r,t,m in [(.144,.24,1.46,1.364,'basalt'),(.29,.088,1.4,1.41,'gold'),
                      (.748,.841,1.243,1.179,'oak'),(1.223,.172,1.34,1.34,'marble')]:
        cyl(0,15.492,z,r,h,m,12,t)
    for s in (-1,1):
        banner(s*2.22,16.74,6.53,1.03,3.16)
        for u in range(3):
            y=4+u*5
            with frame(8.99*s,y):
                block(0,0,2.95,1.45)
                for z,w,d,h,m in ((.097,3.22,1.61,.194,'timber'),(.583,2.851,1.32,.94,'oak'),
                                  (1.081,3.162,1.556,.134,'marble'),(1.161,3.223,1.588,.044,'gold')):
                    box(0,0,z,w,d,h,m)
                for r in [-1,1]: box(0,r*.671,.674,1.053,.049,.354,LIVERY)
                _cup(-.67,0,1.203,.731+u*.113,'gold')
                _cup(.714,0,1.203,.57+u*.126,'copper')
                for x in (-1.45,1.45):
                    for y0 in (-.676,.676):
                        cyl(x,y0,2.396,.039,2.422,'gold',6)
                box(0,0,3.64,3.298,1.615,.094,'timber')
                box(0,0,3.75,3.377,1.674,.129,'gold')
            lights.append((*atelier._world(s*6.56,y,4.52),535))
        for y in (5.45,12):
            x=s*4.34
            block(x,y,.843,3.276)
            for v in (-1.38,1.38):
                for w in (-.32,.32): cyl(x+w,y+v,.292,.073,.564,'oak',6)
            box(x,y,.617,.86,3.378,.156,'red')
            box(x,y,.543,.889,3.389,.061,'gold')
    for z in (7.896,8.28):
        for s in (-1,1):
            for x in (4.35,9.05):
                box(x*s,9,z,.263,17.634,.319,'timber' if z<8 else 'gold')
    for y in (4.5,11.42):
        lights.append((*atelier._world(0,y,5.88),960))
        cyl(0,y,7.31,.076,2.34,'gold',8)
        for i in range(10):
            a=i*pi/5
            x,z=1.526*cos(a),y+1.526*sin(a)
            beam((0,y,6.268),(x,z,6.234),.061,'gold',6)
            beam((x,z,6.232),(0,y,8.47),.028,'iron',4)
            cyl(x,z,6.354,.12,.14,'gold',7,.167)
            cyl(x,z,6.605,.083,.421,'glow',7,.055)

def _track():
    group('County • Equestrian • Autumn cup')
    # One continuous oval. Breaks in both inner and outer rail admit pedestrians.
    def rim(r):
        points=[]
        for s in (1,-1):
            for j in range(17):
                points.append((r*s*cos(pi*j/16),s*(18+r*sin(pi*j/16))))
            points.extend([(-s*r,s*(18-3*j)) for j in range(1,12)])
        return points
    for r,t,m in [(12,18,DUST),(11.653,12,'gravel'),(18,18.34,'gravel')]:
        a,b=rim(r),rim(t)
        for i in range(len(a)):
            face([(*a[i-1],.007),(*b[i-1],.007),(*b[i],.007),(*a[i],.007)],m)
    for r in (12,18):
        a=rim(r)
        for i,(x,y) in enumerate(a):
            u,v=a[i-1]
            if abs((v+y)/2)<2.918: continue
            box(x,y,.56,.156,.166,1.204,'linen')
            box(x,y,1.167,.189,.184,.078,VERD)
            for z in (.566,1.063): beam((x,y,z),(u,v,z),.068,'linen',4)
            block((x+u)/2,(y+v)/2,dist((u,v),(x,y))+.1,.217,atan2(y-v,x-u))
    box(15,0,.018,6,.65,.026,'linen')
    for i in range(10):
        box(12.302+i*.6,-.164 if i%2 else .164,.039,.59,.313,.027,'iron')
    for s in (-1,1):
        x=15+s*3.283
        cyl(x,0,2.6,.165,5.2,'linen',8,.109)
        block(x,0,.411,.411)
        flag(x,0,5.22,.81)
    box(15,0,5.018,6.65,.417,.653,VERD)
    for i in range(-6,7): box(15+i*.456,-.234,5.02,.278,.041,.279,'gold')
    for s in (-1,1):
        for j in range(4):
            u=s*(7+j*5)
            _jump(0,u,.1*((j%2)-.5),j)
    for j in range(-5,6,2):
        for s in (-1,1):
            box(s*8.28,j*3,.453,1.091,4.16,.899,'hedge')
            block(s*8.28,j*3,1.091,4.16)

def _jump(x,y,a,i):
    m=(LIVERY,VERD,'red','navy')[i%4]
    with frame(x,y,0,a):
        block(0,0,5.224,.511)
        for s in [-1,1]:
            box(2.444*s,0,.2,.653,.703,.398,'light')
            box(2.444*s,0,1.213,.271,.279,2.001,'linen')
            for z in (.5,1.588,2.21):
                box(2.444*s,0,z,.395,.392,.127,m)
            cyl(2.444*s,0,2.472,.27,.44,m,6,.07)
            if i%2:
                box(2.063*s,0,.681,.633,.411,1.358,m)
        for z in (.61,1.153,1.726):
            for j in range(9):
                u=(j-4.5)*.515
                beam((u,0,z),(u+.515,0,z),.071,m if j%2 else 'linen',6)

def _stand():
    group('County • Equestrian • The iron tribune')
    atelier.roof(0,0,38,10)
    for i in range(6):
        y=-1.945+i*1.047
        top=.361+i*.613
        box(0,y,top/2,35.54,1.055,top,'stone')
        box(0,y-.147,top+.069,35.58,.751,.151,'oak')
        for j in range(-4,5):
            box(j*3.911,y-.123,top+.232,3.268,.732,.231,LIVERY)
            box(j*3.911,y+.152,top+.535,3.29,.188,.846,VERD)
            box(j*3.911,y+.152,top+.972,3.307,.224,.053,'gold')
    block(0,.737,35.5,6.485)
    box(0,0,9.196,38.61,10.245,.37,VERD)
    box(0,0,9.05,38.76,10.368,.095,'gold')
    for j in range(-4,5):
        u=j*4.54
        for y in (-4.345,4.345):
            block(u,y,.688,.688)
            cyl(u,y,.564,.435,1.128,'stone',8,.396)
            cyl(u,y,4.71,.188,7.375,VERD,8,.126)
            for z in (1.088,1.36,7,8.654):
                cyl(u,y,z,.272,.113,'gold',8)
            cyl(u,y,8.506,.181,.991,VERD,8,.448)
            for s in [-1,1]:
                beam((u,y,7.116),(u+s*1.275,y,8.981),.091,VERD,6)
            if j!=4:
                trim(u+2.27,y,7.051,3.654,1.938,.189,.156,VERD,9)
            if j%2==0 and y<0:
                banner(u,y-.262,7.074,.723,2.3)
        for y in (-4,4):
            beam((u,0,7.503),(u,y,8.93),.1,VERD)
        box(u,0,8.925,.181,10.127,.122,'gold')
        box(u,0,7.474,.171,8.89,.145,VERD)
        for s in (-1,1): beam((u,s*4.34,7.479),(u,s*4.34,9.053),.118,VERD,6)
    for s in [-1,1]:
        face([(-19.502,5.34*s,9.382),(19.502,5.34*s,9.382),(15.753,0,12.93),(-15.753,0,12.93)],'copper')
        face([(19.502*s,-5.34,9.382),(19.502*s,5.34,9.382),(15.753*s,0,12.93)],'blue')
        for j in range(-8,9):
            beam((j*1.906,s*5.34,9.388),(j*1.906,0,12.934),.094,VERD,5)
    beam((-16,0,12.97),(16,0,12.97),.156,'gold')
    for x in [-15,0,15]:
        cyl(x,0,12.579,2.14,3.51,'stone',8)
        for j in range(8):
            with frame(x,0,0,pi*(j+.5)/4): window(0,-1.983,12.19,.686,1.56)
        cyl(x,0,14.53,2.51,.427,VERD,8)
        cyl(x,0,16.448,2.639,3.41,'slate',8,.162)
        flag(x,0,18.16)

def build(manor,start):
    rng=random.Random(506)
    with frame(-36.9,46):
        _track()
    with frame(-11.82,46,0,-pi/2):
        _stand()
    with frame(31,45): _pavilion()
    group('County • Equestrian • Winners walk')
    _lane(31,25.11,19.4,40.12,'plaza')
    _lane(16.905,23,25.17,5.068,'gravel',-.009)
    _lane(31,4.49,7.54,1.9,'gravel',-.008)
    _lane(31,65.6,48,3.64)
    for s in [-1,1]:
        x=31+s*8.39
        for y in (9.55,24.55,39.55):
            block(x,y,.63,.63)
            cyl(x,y,.273,.41,.54,'stone',8)
            cyl(x,y,1.647,.097,2.403,VERD,8)
            lantern(x,y,3.044)
        for y in (15.2,31.6):
            xx=31+s*15.34
            box(xx,y,.54,6.025,11.52,1.067,'hedge')
            block(xx,y,6.025,11.52)
            box(xx,y,1.041,5.271,10.71,.123,'leaf')
            for j in range(3):
                cyl(xx,y-3.1+j*3.1,2.711,1.281,3.625,'hedge',8,.046)
    with frame(31,23):
        block(0,0,7.89,3.771)
        for z,w,d,h,m in ((.148,8.182,4.072,.28,'basalt'),(.422,7.836,3.711,.27,'light'),
                           (1.476,7.361,3.362,1.919,'stone'),(2.396,7.721,3.539,.153,'gold'),
                           (2.585,8.01,3.89,.238,'basalt')):
            box(0,0,z,w,d,h,m)
        box(0,-1.707,1.399,4.155,.153,1.102,VERD)
        for x in (-1.812,1.812):
            for z in (1.1,1.687): ball(x,-1.795,z,.084,.089,.084,'gold',6)
        _steed(.5,0,2.7,2.03)
    group('County • Equestrian • Jumping meadow')
    _lane(-31,-42,42,59,'grass')
    _lane(-31,-8,54,3.78,'gravel')
    _lane(-7.16,-42,3.6,72,'gravel')
    _lane(-55.24,-43,3.62,70,'gravel')
    _lane(-31,-75,53,3.62,'gravel')
    for j in range(3):
        for i in range(5):
            _jump(-46+j*15,-67+i*12+j*.87,rng.uniform(-.67,.67),i+j)
    for s in [-1,1]:
        x=-31+s*21
        for y in (-59,-25):
            block(x,y,.168,24.2)
            for i in range(9):
                box(x,y-12+i*3,.634,.168,.168,1.266,'linen')
            for z in (.52,1.154):box(x,y,z,.086,24.12,.112,'linen')
    for y in (-71.4,-12.6):
        for s in [-1,1]:
            x=-31+s*12
            block(x,y,17.3,.271)
            for i in range(7):box(x-8.58+i*2.86,y,.634,.168,.168,1.266,'linen')
            for z in (.52,1.154):box(x,y,z,17.32,.086,.112,'linen')
    group('County • Equestrian • Pine alleys')
    for x,n in [(-58,26),(58,29)]:
        for i in range(n):
            y=-84+i*168/(n-1)+rng.uniform(-1.38,1.38)
            if abs(y)>6.4:
                fir(x+rng.uniform(-.521,.521),y,rng.uniform(6.22,9.08))
    for x in (-51,-43,-36,-28,-20,-11,12,21,29,37,45,51):
        for i in range(3):
            fir(x+rng.uniform(-2,2),rng.uniform(72 if x>0 else 82.71,84.91),rng.uniform(6,10.239))
            fir(x+rng.uniform(-2,2),rng.uniform(-84.4,-78.74),rng.uniform(6,10.239))
    for x in (9,53):
        for j in range(7): fir(x+rng.uniform(-.55,.55),9.67+j*8.7,rng.uniform(7.3,11.2))
    group('County • Equestrian • Jockeys mews')
    _lane(31,-38,5.91,68)
    for j in range(2):
        y=-18.75-j*34
        _lane(31,y,29.1,5.72,'paving',.009)
        for i,s in enumerate((-1,1)):
            xx=31+s*13.49
            manor(start+2*j+i,xx,y,-s*pi/2,8.66,8.32)
            group('County • Equestrian • Jockeys mews')
            for t in [-1,1]:
                yy=y+t*8.68
                box(xx,yy,.543,10.21,2.216,1.073,'hedge')
                block(xx,yy,10.21,2.216)
                for a in [-1,0,1]:
                    fir(xx+3.61*a,yy,rng.uniform(6,8))
    for s in [-1,1]:
        x=31+s*4.98
        for j in range(6):
            y=-7.5-j*12.44
            if j not in (1,4):
                cyl(x,y,.256,.412,.51,'light',8)
                cyl(x,y,1.728,.101,2.702,VERD,6)
                block(x,y,.68,.68)
                lantern(x,y,3.288)
