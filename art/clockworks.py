"""The Horologium, a Brabantine guild belfry and clockmakers' workshop."""
from atelier import *
import atelier
import stairs

BRONZE='#946032'
PEARL='#f2dfb4'
ENAMEL='#132738'
PATINA='#286463'


def disc(x,y,z,r,d,m,n=32):
    beam((x,y-d*.5,z),(x,y+d*.5,z),r,m,n)


def annulus(x,y,z,r,t,m,n=48):
    """Thin inlaid dial ring on the face of an opaque metal disc."""
    for i in range(n):
        face([(x+rr*sin(a),y,z+rr*cos(a)) for a,rr in
            ((tau*i/n,r),(tau*i/n,r-t),(tau*(i+1)/n,r-t),(tau*(i+1)/n,r))],m)


def gear(x,y,z,r,count,mat='gold',phase=0):
    """Open-spoked, toothed brass wheel with a raised bearing boss."""
    d=.102*r
    inner=.735*r
    for i in range(count):
        a=i*tau/count+phase
        def pt(v,k,offset=0):
            ang=a+tau/count*v
            return (x+k*r*sin(ang),y+offset,z+k*r*cos(ang))
        profile=[(0,.884),(.246,.884),(.325,1),(.675,1),(.754,.884),(1,.884)]
        for (u,t),(v,b) in zip(profile,profile[1:]):
            face([pt(u,t),pt(v,b),pt(v,b,d),pt(u,t,d)],BRONZE)
        face([pt(1,.735),pt(0,.735),pt(0,.735,d),pt(1,.735,d)],BRONZE)
        for offset in (0,d):
            poly=[pt(u,t,offset) for u,t in profile]+[pt(1,.735,offset),pt(0,.735,offset)]
            face(poly if offset else poly[::-1],mat)
    for i in range(6):
        a=tau*i/6+phase
        bar((x,y+d*.5,z),(x+.79*r*sin(a),y+d*.5,z+.79*r*cos(a)),.106*r,d*.7,mat)
    disc(x,y+.24*d,z,r*.22,d*1.29,mat,12)
    disc(x,y-.51*d,z,r*.125,d*.77,'iron',8)
    if r>1.0:
        annulus(x,y-.01,z,inner*1.062,inner*.026,'iron',count)


def clock():
    # Tall blue enamel face. The gilded chapter ring uses a traditional IIII.
    with frame(0,-6.16,26.8):
        disc(0,.06,0,4.65,.47,'shade',48)
        disc(0,-.158,0,4.38,.18,'copper',48)
        disc(0,-.26,0,4.22,.112,ENAMEL,60)
        for radius,t,m in [(4.21,.12,'gold'),(3.81,.039,PEARL),(2.87,.089,BRONZE),(2.75,.043,'gold'),(1.86,.023,'gold')]:
            annulus(0,-.325,0,radius,t,m,60)
        for i in range(60):
            a=i*tau/60
            dx,dz=sin(a),cos(a)
            if i%5==0:
                face([(dx*q+dz*qx,-.346,dz*q-dx*qx) for q,qx in
                      ((3.81,0),(3.94,.111),(4.078,0),(3.94,-.111))],'gold')
            else:
                face([(dx*q+dz*qx,-.342,dz*q-dx*qx) for q,qx in
                      ((3.91,.024),(4.057,.024),(4.057,-.024),(3.91,-.024))],PEARL)
        for i,digits in enumerate(('XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI')):
            a=i*tau/12
            c,s=cos(a),sin(a)
            widths=[.247 if char=='I' else .456 for char in digits]
            u=-sum(widths)/2
            def mark(x1,x2):
                face([(s*v+c*q,-.357,c*v-s*q) for v,q in
                      ((3.046,x1-.047),(3.046,x1+.047),(3.662,x2+.047),(3.662,x2-.047))],PEARL)
            for char,w in zip(digits,widths):
                t=u+w*.5
                if char=='I': mark(t,t)
                if char=='V':
                    mark(t,t-.166)
                    mark(t,t+.166)
                if char=='X':
                    mark(t-.158,t+.158)
                    mark(t+.158,t-.158)
                u+=w
            for h in (-1,1):
                face([(s*v+c*q*h,-.344,c*v-s*q*h) for q,v in
                     ((0,.18),(.401,1.41),(0,2.62))],BRONZE if h>0 else 'gold')
        for a,length,thick,y in [(-.974,2.42,.15,-.43),(1.07,3.75,.092,-.58)]:
            c,s=cos(a),sin(a)
            solid([(s*v+c*w,c*v-s*w) for w,v in ((0,-.84),(-.154,-.558),(-thick*.59,0),(-thick,.72*length),
                   (-.209,.78*length),(0,length),(.209,.78*length),(thick,.72*length),(thick*.59,0),(.154,-.558))],y-.045,y+.045,'gold')
        disc(0,-.635,0,.34,.18,'copper',16)
        disc(0,-.73,0,.184,.11,'gold',16)


def lancet(x,y,z,w,h):
    u=w*.5
    a=[(-u,0),(u,0),(u,h-.73*w),(.408*w,h-.43*w),(.206*w,h-.17*w),
       (0,h),(-.206*w,h-.17*w),(-.408*w,h-.43*w),(-u,h-.73*w)]
    outer=[(x+i*1.24,z+j*1.05) for i,j in a]
    inner=[(x+i,z+j) for i,j in a]
    # Begin and end at the sill so the carved surround has no backing panel.
    solid(outer[1:]+outer[:1]+inner[:1]+inner[:0:-1],y-.11,y+.035,'light')
    with sash(x,y-.12,z,w,h,opening=h-.73*w):
        solid(inner,y-.139,y-.096,'glass')
        box(x,y-.156,z+.39*h,.066,.075,.78*h,'gold')
        box(x,y-.162,z+h*.583,w,.074,.071,'gold')
        for k in (-1,1):
            bar((x,y-.139,z+.78*h),(x+k*.435*w,y-.139,z+.62*h),.068,.05,'light')
    box(x,y-.071,z-.09,w*1.38,.33,.168,'shade')


def needle(x,y,z,r,h):
    with frame(x,y,z):
        cyl(0,0,.023*h,r*1.18,.046*h,'gold',8,r)
        cyl(0,0,.116*h,r,.14*h,'slate',8,r*.686)
        cyl(0,0,.223*h,r*.777,.074*h,'copper',8,r*.59)
        cyl(0,0,.566*h,r*.63,.617*h,'slate',8,r*.046)
        ball(0,0,.863*h,r*.144,r*.144,r*.17,'gold',8)
        cyl(0,0,.93*h,.049,.14*h,'gold',6,.008)


def crown():
    # Open belfry, suspended bronze bell, and a high flared octagonal flèche.
    for x in (-5.79,5.79):
        for y in (-5.79,5.79):
            cyl(x,y,30.65,.915,9.8,'stone',8)
            for z in (28.52,32.6,35.42): cyl(x,y,z,1.025,.26,'light',8)
            needle(x,y,35.55,1.12,9.9)
    for z,d,h,m in [(31.69,12.8,.28,'shade'),(32.04,13.4,.407,'light'),
                    (32.39,13.12,.294,'copper'),(33.36,13.13,.178,'light')]:
        if z<33:
            stairs.slab(0,0,z+h/2,d,d,4.1,0,1.86,6.8,m,h)
        else:
            for i in range(4):
                with frame(0,0,0,i*pi/2):
                    box(0,-6.4,z,d,.246,h,m)
                    for j in range(-8,9): box(j*.596,-6.4,32.89,.128,.152,.84,'stone')
    for k in range(8):
        with frame(0,0,0,(k+.5)*pi/4):
            x=5.87
            cyl(x,0,35.77,.393,6.61,'stone',8,.307)
            for h in (32.82,37.77,38.71): cyl(x,0,h,.486,.24,'light',8)
            beam((x,0,36.61),(3.02,0,39.68),.13,'oak')
            needle(4.19,0,39.18,.54,4.79)
    cyl(0,0,39.08,4.97,.51,'timber',8)
    box(0,0,38.48,7.97,.7,.74,'oak')
    cyl(0,0,37.71,.416,1.91,'iron',12)
    for z,z1,r,top,m in [(33.86,34.29,2.777,2.41,'gold'),(34.29,34.64,2.41,2.091,BRONZE),
                          (34.64,36.55,2.091,1.546,BRONZE),(36.55,36.78,1.57,1.6,'gold'),
                          (36.78,37.4,1.58,.66,BRONZE)]:
        cyl(0,0,(z+z1)/2,r,z1-z,m,24,top)
    ball(0,0,33.495,.392,.371,.512,'iron')
    for z,z1,r,top,m in [(39.33,39.72,5.63,5.79,'copper'),(39.72,41.53,5.77,3.663,'slate'),
                          (41.53,42.4,3.65,3.02,'blue'),(42.4,42.61,3.12,3.07,'gold'),
                          (42.61,52.71,3.04,.187,'slate')]:
        cyl(0,0,(z+z1)/2,r,z1-z,m,8,top)
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            beam((3.053,0,42.61),(.182,0,52.75),.06,'gold',5,.019)
    ball(0,0,52.83,.32,.32,.486,'gold')
    flag(0,0,53.02,1.176)


def external():
    group('District • Horologium')
    # Both wings open directly into the clockworks on the ground floor.
    portal(0,-6.7,0,3.8,5.2,.6,'stone',30,8.6)
    door('Horologium','Clockmakers Hall',0,-6.7,0,3.8,5.2,True)
    trim(0,-7.05,0,3.8,5.2,.42,.26,'light',16)
    trim(0,-7.01,0,4.33,5.46,.34,.117,'gold',16)
    trim(0,-6.396,0,3.8,5.2,.178,.154,'shade')
    for x,y,w,d in [(0,6.7,30,.6),(-14.7,0,.6,13),(14.7,0,.6,13)]:
        box(x,y,4.3,w,d,8.6,'stone')
        block(x,y,w,d)
    stairs.slab(0,0,8.73,30.37,14.37,2.2,0,1.86,6.8,'timber',.28)
    box(0,0,.012,29.02,12.98,.032,'floor')
    atelier.roof(0,0,30.44,14.4)
    for s in (-1,1):
        for t in (-1,1):
            for a in (6.37,14.57):
                x,y=a*s,6.827*t
                box(x,y,4.4,1.02,1.21,8.81,'shade')
                box(x,y,.61,1.31,1.44,1.218,'rock')
                block(x,y,1.31,1.44)
                for z in (1.32,5.69,8.78): box(x,y,z,1.34,1.53,.287,'light')
                if a>10: needle(x,y,8.94,.774,4.68)
            for xx in (8.776,11.984):
                with frame(xx*s,7*t,0,pi if t>0 else 0): lancet(0,0,1.37,1.87,5.32)
        banner(4.72*s,-7.22,7.03,1.36,4.72)
        lantern(s*2.74,-7.32,2.33)
        box(s*2.74,-7.16,2.352,.34,.38,.13,'iron')
        with frame(s*15,0,0,s*pi/2):
            for x in (-3.69,0,3.69): lancet(x,0,1.17,1.86,5.45)
            solid([(-7.03,8.57),(7.03,8.57),(0,15.42)],-.03,.77,'stone')
            lancet(0,-.01,9.41,1.867,4.121)
            for t in (-1,1): bar((t*7.27,-.098,8.51),(0,-.098,15.61),.286,.386,'light')
            solid([(-7.62,8.49),(0,15.779),(7.62,8.49),(7.31,8.23),(0,15.256),(-7.31,8.23)],
                  .059,9.19,'blue')
            for t in (-1,1):
                for u in (1.3,4.44,7.58):
                    bar((0,u,15.776),(t*7.63,u,8.5),.094,.094,'copper')
        for a in (0,pi):
            with frame(0,0,0,a):
                box(s*10.22,-7.076,7.87,9.66,.31,.427,'shade')
    for a in (0,pi/2,pi,-pi/2):
        with frame(0,0,0,a):
            clock()
            for x in (-2.72,0,2.72): lancet(x,-6.045,15.98,1.49,4.29)
            for x in (-5.17,5.17):
                box(x,-6.072,19.8,.67,.61,22.7,'shade')
                for z in (9.13,13.87,21.47,30.63): box(x,-6.21,z,.935,.84,.42,'light')
            if a==0 or a==pi:
                banner(0,-6.324,14.604,2.184,4.669)
                for x in (-3.27,3.27): lancet(x,-6.04,10.03,1.27,4.16)
            for j in range(-6,7):
                box(j*.773,-6.315,31.247,.336,.747,.786,'light')
    for i in range(4):
        with frame(0,0,0,i*pi/2):
            box(0,-5.815,20.32,11.63,.43,23.36,'stone')
    for z,w,h,m in ((8.87,12.83,.417,'light'),(9.26,12.44,.21,'shade'),(15.01,12.84,.29,'light'),
                    (15.33,12.55,.186,'gold'),(21.04,12.54,.36,'shade'),(21.337,12.86,.229,'light')):
        stairs.slab(0,0,z+h/2,w,w,0,0,11.2,11.2,m,h)
    with frame(0,-7.325,6.956):
        gear(0,0,0,1.079,24,'gold')
    crown()


def machinery():
    group('District • Escapement')
    # Rear-wall clock train with wire-driven weights, a pendulum and bronze bob.
    box(0,6.26,4.23,12.51,.248,8.37,ENAMEL)
    box(0,5.477,.223,12.83,1.724,.44,'timber')
    block(0,5.48,12.89,1.84)
    for xx in (-6.08,-4.92,4.92,6.08):
        cyl(xx,5.84,4.26,.168,8.37,'copper',10)
        for h in (.663,7.92): cyl(xx,5.84,h,.299,.4,'gold',10)
    for x,z,r,n,m in [(-2.48,4.18,1.957,42,'gold'),(-.027,6.11,1.321,30,'copper'),
                     (2.44,5.64,1.307,28,'gold'),(3.34,3.11,1.46,30,BRONZE),
                     (1.04,3.33,.939,19,'copper'),(-.569,2.355,1.012,22,'gold'),
                     (-3.44,6.715,.878,16,BRONZE),(4.39,6.68,1.,21,'copper')]:
        gear(x,5.44,z,r,n,m)
        disc(x,5.82,z,r*.113,.66,'iron',12)
    for s in (-1,1):
        x=s*5.508
        t=1.64 if s<0 else 4.497
        beam((x,5.64,t),(x,5.64,7.43),.033,'gold')
        cyl(x,5.64,t,.215,1.27,'gold',12)
        for z in (t-.57,t+.57): cyl(x,5.64,z,.232,.127,'iron',12)
    bar((0,4.986,6.11),(-1.319,4.986,1.466),.149,.137,'gold')
    disc(-1.319,4.986,1.466,.667,.25,'gold',24)
    annulus(-1.319,4.85,1.466,.533,.079,'iron',24)
    disc(-1.319,4.82,1.466,.232,.068,'copper',16)
    disc(0,5.31,6.11,.14,.882,'gold',16)
    for x in (-10.5,0,10.5):
        lights.append((*atelier._world(x,.3,4.42),1120))
        beam((x,0,8.48),(x,0,5.64),.039,'iron')
        cyl(x,0,5.67,.32,.33,'copper',8)
        for k in range(5):
            a=k*tau/5
            u,v=x+1.24*cos(a),1.24*sin(a)
            beam((x,0,5.61),(u,v,5.51),.047,'gold')
            lantern(u,v,5.771)
    for s in (-1,1):
        for x in (6.88,13.66):
            for t in (-1,1):
                box(x*s,t*5.16,4.24,.48,.48,8.43,'timber')
                block(x*s,t*5.16,.71,.71)
                box(x*s,t*5.16,.702,.68,.68,1.392,'stone')
                bar((x*s,t*5.16,5.837),(x*s,t*2.13,8.257),.232,.254,'oak')
            box(x*s,0,8.133,.52,13,.542,'timber')
        for y in (-5.18,0,5.18):
            stairs.slab(7.208*s,y,8.42,14.416,.452,2.2,0,1.86,6.8,'oak',.324)
        for y in (-3.69,0,3.69):
            with frame(s*14.4,y,0,-s*pi/2):
                box(0,-.071,1.08,2.56,.33,.168,'shade')
        with frame(s*10.453,4.12): benchwork()
        with frame(s*10.453,-4.12,0,pi): benchwork()
    box(0,-.761,.034,4.596,9.819,.014,'red')
    for s in (-1,1):
        box(s*2.029,-.761,.046,.083,9.575,.016,'gold')


def benchwork():
    block(0,0,5.28,1.75)
    box(0,0,1,5.28,1.75,.158,'oak')
    for x in (-2.25,2.25):
        for y in (-.651,.651): box(x,y,.548,.138,.138,1.042,'timber')
    for x in (-1.82,1.82):
        box(x,0,.697,1.224,1.52,.522,'timber')
        for k in range(2):
            box(x,-.776,.579+.229*k,1.156,.066,.202,'pine')
            ball(x,-.849,.58+.229*k,.07,.06,.061,'gold',6)
    box(0,-.204,1.096,1.42,.924,.022,'linen',.118)
    for i in range(4):
        x=-.433+i*.308
        cyl(x,-.253,1.125,.121,.027,'gold',12)
        cyl(x,-.253,1.151,.073,.029,'iron',8)
    for a in (-1,1):
        bar((1.88,-.419,1.107),(1.88+.215*a,.09,1.11),.051,.042,'gold')
    box(-1.65,.092,1.15,.705,.498,.166,'timber')
    gear(-1.65,-.087,1.657,.472,16,'gold')
    bar((-1.65,.007,1.21),(-1.65,.007,1.656),.137,.143,'iron')
    beam((-.56,.309,1.178),(.17,.308,1.182),.051,'timber')
    box(.157,.307,1.175,.165,.445,.167,'iron')
    lantern(2.24,.471,1.374)
    cyl(.014,-1.488,.678,.461,.115,'oak',12)
    for k in range(3):
        a=tau*k/3
        beam((.014+.403*cos(a),-1.488+.403*sin(a),.03),(.014+.293*cos(a),-1.488+.293*sin(a),.651),.056,'timber')
    block(.014,-1.488,.832,.832)


def _bell_stair():
    # A return stair beside the clock train continues through the hollow shaft.
    levels = [.041,4.35,8.73,13.49,18.25,23.01,27.77,32.537]
    for x in (1.25,5.05):
        for y in (-3.4,3.4):
            box(x,y,16.28,.18,.18,32.5,'timber')
            block(x,y,.18,.18)
    for i,(bottom,top) in enumerate(zip(levels,levels[1:])):
        forward = i % 2 == 0
        x = 4.1 if forward else 2.2
        end = 3.4 if forward else -3.4
        stairs.flight(x,-end,bottom,0 if forward else pi,1.8,6.8,top-bottom)
        if i in (1,6):
            # These landings open on the existing workshop ceiling and bell deck.
            for side in (-1,1):
                edge = x + side*.93
                stairs.rail((edge,-end,top),(edge,end,top))
            stairs.rail((x-.93,-end,top),(x+.93,-end,top))
        else:
            outside = end + copysign(1.3 if i==0 else 2.1,end)
            stairs.gallery(3.15,(end+outside)/2,top,3.8,abs(outside-end))
            box(3.15,end,top-.24,3.92,.18,.18,'oak')
            stairs.rail((1.25,outside,top),(5.05,outside,top))
            for edge in (1.25,5.05):
                stairs.rail((edge,end,top),(edge,outside,top))
                beam((edge,end,top-1.4),(edge,outside,top-.17),.105,'oak',4)
        if 1 <= i < 6:
            lantern(.97,end,top+1.4)
            lights.append((*atelier._world(1.2,end,top+1.4),370))


def build():
    external()
    machinery()
    _bell_stair()
    furnishings()


def furnishings():
    import garden
    group('District • Meridian square')
    for s in (-1,1):
        # An open armillary sphere above each octagonal observatory plinth.
        with frame(s*9.85,-11.24):
            for z,r,h,m,top in [(.136,1.583,.273,'rock',1.448),(.361,1.45,.212,'light',1.218),
                                (.966,.922,1.032,'stone',.722),(1.536,.811,.23,'copper',1.191),
                                (1.724,1.181,.154,'gold',1.063),(1.952,.225,.417,'iron',.176)]:
                cyl(0,0,z,r,h,m,8,top)
            block(0,0,2.727,2.727)
            for a,b,r,m in [(0,0,1.613,'gold'),(pi/2,0,1.493,'copper'),
                              (.22,1.212,1.411,'gold'),(1.12,2.02,1.284,BRONZE)]:
                with frame(0,0,3.744,a):
                    ring=[(r*cos(tau*i/32),sin(b)*r*sin(tau*i/32),cos(b)*r*sin(tau*i/32)) for i in range(32)]
                    for i,p in enumerate(ring): beam(p,ring[i-1],.051,m,5)
            beam((-.644,0,1.872),(.689,0,5.621),.058,'gold')
            ball(0,0,3.744,.454,.454,.454,'copper',12)
            ball(.68,0,5.601,.118,.118,.118,'gold',8)
        garden.tree(s*17.977,-6.465,0,.939,2)
        garden.bed(s*16.699,-10.766,0,4.217,1.889)
        garden.bed(s*9.653,10.43,0,6.551,1.825)
        with frame(s*10.37,6.354):
            # Pendulum regulator cases line the master clockmaker's wall.
            for j in range(-1,2):
                x=j*1.895
                h=3.445+(.562 if j==0 else 0)
                box(x,-.222,h*.5,1.246,.529,h,'oak')
                block(x,-.244,1.452,.724)
                box(x,-.522,h*.5-.021,.916,.124,h-.477,'glass')
                for k in (-1,1):
                    box(x+.565*k,-.542,h*.499,.081,.106,h-.253,'pine')
                box(x,-.303,.241,1.462,.714,.391,'timber')
                box(x,-.303,h-.088,1.396,.717,.171,'timber')
                solid([(x-.713,h),(x,h+.503),(x+.713,h)],-.601,-.051,'oak')
                ball(x,-.256,h+.518,.085,.085,.125,'gold',6)
                beam((x,-.626,h-.885),(x,-.626,.914),.03,'gold')
                disc(x,-.65,.914,.21,.089,'gold',16)
                disc(x,-.653,h-.868,.502,.142,'gold',24)
                disc(x,-.745,h-.868,.447,.08,'linen',24)
                for i in range(12):
                    a=i*tau/12
                    bar((x+.321*cos(a),-.794,h-.868+.321*sin(a)),
                        (x+.413*cos(a),-.794,h-.868+.413*sin(a)),.033,.018,'iron')
                for a,r in [(j*.907,.247),(-1.35+j*.46,.358)]:
                    bar((x,-.815,h-.868),(x+r*sin(a),-.815,h-.868+r*cos(a)),.036,.033,'iron')
                disc(x,-.847,h-.868,.047,.031,'copper',8)
    with frame(0,7,0,pi):
        for x in (-3,0,3): lancet(x,0,1.77,1.567,5.219)
