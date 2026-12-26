"""Auremont royal court. All local heights are measured above the upper terrace."""
from atelier import *
import stairs


def shell(profile, n=24):
    """Lathe a sequence of (elevation, radius, finish below) around a tower."""
    circle = [(sin(a * tau / n), -cos(a * tau / n)) for a in range(n)]
    rings = [[(r * u, r * v, z) for u, v in circle] for z, r, _ in profile]
    for j, (lower, upper) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            face([lower[i-1], lower[i], upper[i], upper[i-1]], profile[j+1][2])


def pinnacle(x, y, z, s=1, m='gold'):
    cyl(x, y, z + .36*s, .13*s, .72*s, m, 8, top=.042*s)
    ball(x, y, z + .45*s, .15*s, .15*s, .15*s, m, 6)
    cyl(x, y, z + .78*s, .095*s, .64*s, m, 6, top=.008*s)


def spire(z, radius, h, material='slate', *, n=24, ribs=8, pennant=0):
    """Bell eaves, two raised courses and a gilded needle."""
    profile = [
        (-.034,.82,None), (-.015,.989,'timber'), (0,1,'copper'),
        (.018,.994,material), (.09,.822,material), (.21,.701,material),
        (.46,.485,material), (.466,.505,'copper'), (.49,.472,material),
        (.754,.246,material), (.761,.258,'gold'), (.81,.203,material),
        (.96,.08,material), (1,.034,'gold')]
    shell([(z + a*h, radius*b, c) for a,b,c in profile], n)
    # Thin metal seams divide the steep slopes.
    for i in range(ribs):
        with frame(0,0,0,tau*i/ribs):
            for j,k in ((3,4),(4,5),(5,6),(8,9),(11,12)):
                a,b,_ = profile[j]
                c,d,_ = profile[k]
                w = .013*radius
                face([(-w,-radius*b-.013,z+a*h),(w,-radius*b-.013,z+a*h),
                      (w,-radius*d-.013,z+c*h),(-w,-radius*d-.013,z+c*h)],'copper')
    cyl(0,0,z+h,.17,.17,'gold',8)
    ball(0,0,z+h+.18,.22,.22,.22,'gold',8)
    if pennant:
        flag(0,0,z+h+.16,pennant)
    else:
        pinnacle(0,0,z+h+.23,1.1)


def lancet(x,y,z,w,h,lit=False):
    """Small cusped window for the upper levels, with a recessed blue pane."""
    def layer(dy, outset, mat):
        r = w*.5+outset
        b = z-outset*.6
        top = z+h+outset*1.2
        face([(x-r,y+dy,b),(x+r,y+dy,b),(x+r,y+dy,top-.72*r*2),
              (x+.62*r,y+dy,top-r*.6),(x,y+dy,top),
              (x-.62*r,y+dy,top-r*.6),(x-r,y+dy,top-.72*r*2)],mat)
    layer(-.025,.14,'light')
    layer(-.042,.04,'shade')
    with sash(x,y-.06,z,w,h,opening=h-.72*w):
        layer(-.06,0,'glass')
        for sign in (-1,1):
            u = x+sign*w*.21
            band = z+h-w*.76
            face([(u-w*.15,y-.069,z+.07),(u+w*.15,y-.069,z+.07),
                  (u+w*.15,y-.069,band),(u,y-.069,band+w*.21),
                  (u-w*.15,y-.069,band)],'glow' if lit else '#335673')
        box(x,y-.091,z+h*.47,.06,.05,h*.94,'light')
        box(x,y-.091,z+h*.42,w,.055,.065,'gold' if lit else 'shade')
    box(x,y-.05,z-.082,w+.38,.32,.15,'light')


def tower(x,y,r,h,rise,*,roof='slate',flag_size=0,high=False):
    """Attached flanking drum. Its plinth is solid through the ground floor."""
    with frame(x,y):
        # The bricks flare towards the terrace, then step out into the gallery.
        shell([
            (0,r+.14,None),(.34,r+.14,'shade'),(.87,r,'light'),
            (h-4.54,r,'stone'),(h-4.08,r+.23,'shade'),
            (h-3.92,r+.25,'light'),(h-3.8,r+.15,'light'),
            (h-.97,r+.15,'stone'),(h-.81,r+.29,'light'),
            (h-.5,r+.29,'shade'),(h-.33,r+.43,'light'),
            (h-.29,r+.43,'gold')])
        cyl(0,0,.48,r+.09,.18,'light',24)
        cyl(0,0,h-.3,r+.43,.14,'shade',24)
        for i in range(5):
            block(0,0,(r+.1)*1.91,(r+.1)*.62,pi*i/5)
        for i in range(16):
            with frame(0,0,0,pi*i/8):
                box(0,-r-.26,h-.6,.28,.31,.45,'light')
                if i%2:
                    box(0,-r-.09,h-4.39,.23,.35,.7,'light')
                else:
                    lancet(0,-r-.15,h-3.5,.78 if r < 2.6 else 1,2.28, (i in (4,12) and high))
        rows = 3 if high else 2
        step = (h-5.75)/rows
        for k in range(rows):
            b = 1.04+k*step
            if k:
                cyl(0,0,b-.12,r+.095,.19,'light',24)
                cyl(0,0,b-.29,r+.055,.13,'shade',24)
            for i in range(8):
                a = i*pi/4
                # Omit the narrow windows embedded in the wings.
                if k == 0 and sin(a)*x < -.01 and -cos(a)*(y-27.5)<-.01:
                    continue
                with frame(0,0,0,a):
                    hh = min(2.55,step*.68)
                    if k==rows-1 and i==0 and high and y<27.5:
                        banner(0,-r-.1,b+step-.29,1.39,step*1.13)
                    elif i%2==0 or k:
                        lancet(0,-r,b+(step-hh)*.53,.72 if k else .52,hh)
        spire(h,r+.69,rise,roof,pennant=flag_size)


def hip(z, w, d, h, topw, topd, mat='slate', cap='copper', clip=0):
    """Bell-cast hipped roof, with a continuous gutter and a high broken pitch."""
    levels = [(0,w,d), (.075,w-.8,d-.8),(.73,topw+1.65,topd+1.65),(1,topw,topd)]
    def perimeter(width,depth,elevation,cut):
        cut = min(cut, width*.25, depth*.25)
        out = []
        for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            if cut:
                pair = [(u*width/2,v*(depth/2-cut),elevation),
                        (u*(width/2-cut),v*depth/2,elevation)]
                out.extend(pair[::u*v])
            else:
                out.append((u*width/2,v*depth/2,elevation))
        return out

    last = []
    for b,bw,bd in levels:
        corners = perimeter(bw,bd,z+b*h,clip*(1-.67*b))
        if last:
            for j in range(len(corners)):
                face([last[j-1],last[j],corners[j],corners[j-1]],mat)
                beam(last[j],corners[j],.072,cap,5)
        last = corners
    upper = perimeter(w,d,z,clip)
    for dz, shrink, finish in [(.19,0,cap),(.34,.4,'timber')]:
        lower = perimeter(w-shrink,d-shrink,z-dz,clip)
        for j in range(len(upper)):
            face([lower[j-1],lower[j],upper[j],upper[j-1]],finish)
        upper = lower
    face(upper[::-1],'timber')
    box(0,0,z+h,topw+.22,topd+.22,.2,cap)


def dormer(x,y,z,s=1):
    """Small lucarne with projecting stone cheeks and steep coping."""
    with frame(x,y,z):
        t = 1.04*s
        w = .68*s
        solid([(-w,0),(w,0),(w,t),(0,t+.78*s),(-w,t)],0,1.63*s,'light')
        for k in (-1,1):
            bar((k*(w+.16*s),-.06,t-.08*s),(0,-.06,t+.92*s),.16*s,.24*s,'copper')
            face([(0,-.06,t+.92*s),(k*(w+.16*s),-.06,t-.08*s),
                  (k*(w+.16*s),1.83*s,t-.08*s),(0,1.83*s,t+.92*s)],'slate')
        lancet(0,-.014,.09*s,.6*s,1.15*s)
        pinnacle(0,0,t+.86*s,.6*s)


def crest_clock():
    """Four-faced clock lantern at the centre of the high roof."""
    with frame(0,27.6):
        r = 4.04
        with frame(0,0,0,pi/8):
            shell([(22,r,None),(25.92,r,'stone'),(26.42,r+.42,'light'),
                   (26.59,r+.42,'shade'),(26.8,r+.14,'gold'),
                   (30.63,r+.14,'stone'),(30.81,r+.42,'light'),
                   (31.2,r+.44,'shade'),(31.36,r+.66,'gold')],8)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                if i%2:
                    for side in (-1,1):
                        lancet(.74*side,-3.9,27.3,.82,2.88,True)
                else:
                    with frame(0,-3.88,28.68):
                        for dy,rad,mat in ((0,1.69,'shade'),(-.045,1.54,'gold'),
                                           (-.09,1.415,'navy'),(-.12,1.02,'copper'),
                                           (-.145,.94,'navy')):
                            beam((0,dy+.04,0),(0,dy-.035,0),rad,mat,24)
                        for j in range(12):
                            a = j*pi/6
                            bar((sin(a)*1.09,-.165,cos(a)*1.09),
                                (sin(a)*1.34,-.165,cos(a)*1.34),.095,.11,'gold')
                        for u,v in ((-.59,.56),(.97,.51)):
                            bar((-.18*u,-.3,-.18*v),(u,-.3,v),.09,.08,'gold')
                        ball(0,-.37,0,.17,.12,.17,'gold',8)
            with frame(0,0,0,(i+.5)*pi/4):
                cyl(0,-4.18,28.72,.23,4.58,'light',8)
                if i%2:
                    with frame(0,-4.46,0):
                        cyl(0,0,31.17,.57,2.66,'light',8)
                        cyl(0,0,32.27,.69,.2,'gold',8)
                        cyl(0,0,33.92,.83,3.02,'blue',8,top=.05)
                        pinnacle(0,0,35.39,.79)
        cyl(0,0,31.27,4.68,.28,'copper',16)
        spire(31.66,5,11.1,'slate',n=32,ribs=8,pennant=1.72)
        # Gilded dormer windows at the foot of the spire.
        for i in range(4):
            with frame(0,0,0,pi*i/2):
                dormer(0,-4.14,32.05,.89)


def wall(x,y,w,d,h):
    box(x,y,h*.5,w,d,h,'stone')
    block(x,y,w,d)


def _royal_stair(side):
    """Turn through the side wall onto the wing, then return into the keep."""
    stairs.flight(5.55*side,23.32,.03,0,1.6,7.36,5.85,'marble')
    stairs.gallery(5.55*side,31.33,5.88,1.6,1.3,'marble')
    stairs.rail((4.75*side,30.68,5.88),(4.75*side,31.98,5.88))
    stairs.rail((4.75*side,31.98,5.88),(6.35*side,31.98,5.88))
    stairs.flight(6.35*side,31.33,5.88,-side*pi/2,1.3,2.05,1.3,'marble')
    stairs.flight(10.85*side,27.5,7.18,side*pi/2,1.6,5.55,4,'marble')
    for y in (26.6,28.4):
        stairs.rail((5.3*side,y,11.18),(7.6*side,y,11.18))
    for x in (4.91,6.19):
        cyl(x*side,31.72,2.88,.161,5.76,'stone',8)
        cyl(x*side,31.72,5.55,.17,.37,'gold',8,.284)
        block(x*side,31.72,.33,.33)


def structure():
    # Single continuous interior. The cross passages align with both wings.
    group('Crown Court - Great Hall')
    box(0,27.5,-.05,16.8,17.8,.16,'marble')
    portal(0,19,0,3.8,5.5,.8,'stone',16.8,11)
    door('Palace','Grand Palace',0,19,0,3.8,5.5,True)
    wall(0,36,16.8,.8,11)
    # The upper rooms are hollow, with stair slots aligned to the side soffits.
    stairs.gallery(0,27.5,19.99,16.8,17.8,'stone')
    for y in (19,36):
        box(0,y,15.51,16.8,.8,8.66,'stone')
    lights.append((0,27.5,4.5+16.75,2250))
    box(0,27.5,11.193,5.1,13.4,.023,'red')
    for side in (-1,1):
        stairs.slab(4.2*side,27.5,11.18,8.4,17.8,6.85*side,27.5,3.1,1.8,'marble',.18)
        box(2.38*side,27.5,11.21,.053,13.4,.014,'gold')
        with frame(side*8,27.5,0,side*pi/2):
            portal(0,0,0,4.8,6.2,.8,'stone',17,6.36)
            for v in (-1,1):
                trim(0,.413*v,0,4.8,6.2,.18,.24,'light')
                trim(0,.442*v,0,5.4,6.5,.16,.09,'gold')
        # Two offset passages leave solid stone above the ground-floor arch.
        for a,b,low,high in ((19,19.4,6.36,11),(35.6,36,6.36,11),
                             (19.4,26.6,6.36,19.84),(28.4,30.6,6.36,19.84),
                             (32.06,35.6,6.36,19.84),(26.6,28.4,6.36,8.72),
                             (26.6,28.4,12.1,19.84),(30.6,32.06,9.78,19.84)):
            box(8*side,(a+b)/2,(low+high)/2,.8,b-a,high-low,'stone')
        box(14.49*side,27.5,-.05,12.19,11.8,.16,'floor')
        box(14.7*side,27.5,7.09,12.58,11.8,.18,'timber')
        for pos in (22,33):
            wall(14.7*side,pos,12.6,.8,7)
            box(14.7*side,pos,9.505,12.6,.8,4.65,'stone')
        wall(21*side,27.5,.8,10.2,7)
        box(21*side,27.5,9.505,.8,10.2,4.65,'stone')
        stairs.gallery(14.7*side,27.5,11.98,12.6,11.8,'stone')
        lights.append((14.5*side,27.5,4.5+10.36,1100))
        _royal_stair(side)
    trim(0,19.4,0,3.8,5.5,.26,.32,'light')
    trim(0,19.41,0,4.46,5.83,.14,.1,'gold')


def rose_window(x,y,z,r):
    """A wheel of blue and ruby glass within concentric stone rings."""
    with frame(x,y,z):
        for k,(size,mat) in enumerate([(1.13,'shade'),(1.08,'light'),(1.0,'gold')]):
            beam((0,.06-k*.05,0),(0,-.04-k*.05,0),r*size,mat,32)
        with sash(0,-.19,-.965*r,1.93*r,1.93*r,round_pane=True):
            beam((0,-.09,0),(0,-.19,0),.965*r,'navy',32)
            for j in range(12):
                a = tau*j/12
                for width,u,v,depth,mat in [
                        (.187,.115,.914,-.205,'light'),(.151,.157,.877,-.228,'copper'),
                        (.115,.230,.807,-.249,'#4786ac' if j%2 else '#8a3045')]:
                    face([(r*(b*cos(a)+h*sin(a)),depth,r*(h*cos(a)-b*sin(a)))
                          for b,h in [(0,u),(width*.76,.35),(width,.67),(width*.65,v-.06),
                                      (0,v),(-width*.65,v-.06),(-width,.67),(-width*.76,.35)]],mat)
                beam((r*.59*sin(a),-.25,r*.59*cos(a)),(r*.59*sin(a),-.28,r*.59*cos(a)),
                      r*.051,'gold',8)
            beam((0,-.15,0),(0,-.32,0),r*.26,'gold',16)
            beam((0,-.25,0),(0,-.34,0),r*.213,'glass',16)
            for i in range(4):
                a=i*pi/2
                face([(r*(b*cos(a)+h*sin(a)),-.353,r*(h*cos(a)-b*sin(a)))
                      for b,h in [(0,0),(.048,.082),(0,.185),(-.048,.082)]],'gold')


def balcony(y,z,w):
    with frame(0,y,z):
        box(0,-.63,0,w,1.61,.28,'light')
        box(0,-.59,-.19,w-.19,1.53,.17,'shade')
        box(0,-1.3,.95,w,.23,.18,'light')
        box(0,-1.3,1.06,w,.26,.06,'gold')
        for i in range(5):
            x = (i-2)*(w-.43)*.25
            box(x,-1.28,.54,.32,.32,.94,'light')
            box(x,-1.28,1.07,.39,.38,.13,'light')
            bar((x,-.22,-1.44),(x,-1.21,-.18),.28,.44,'shade')
            box(x,-.19,-1.32,.51,.57,.24,'light')
            if i%2==0:
                banner(x,-1.55,.94,1.13,2.86 if i!=2 else 1.64)
        for i in range(1,24):
            if i%6:
                x = (i-12)*(w-.43)/24
                cyl(x,-1.3,.5,.098,.74,'light',6,top=.059)


def court_lancet(x,y,z,w,h):
    """A single inward-opening stained light, framed on both sides of the wall."""
    from throne import lancet as interior_lancet
    trim(x,y-.05,z,w,h,.19,.122,'light')
    box(x,y-.062,z-.056,w+.31,.24,.11,'shade')
    with frame(x,y+.86,0,pi):
        interior_lancet(0,z,w,h)


def entry():
    """Coronation porch and the south-facing rose transept."""
    with frame(0,18.60):
        for w,h,t,y,d,mat in [(3.80,5.5,.13,-.04,.26,'gold'),
                              (4.06,5.63,.23,-.12,.41,'shade'),
                              (4.52,5.86,.37,-.27,.62,'light'),
                              (5.26,6.23,.09,-.34,.71,'gold')]:
            trim(0,y,0,w,h,d,t,mat,16)
        solid([(-.23,5.82),(.23,5.82),(.33,6.36),(-.33,6.36)],-.74,-.46,'light')
        for s in (-1,1):
            block(s*2.64,-.34,1.4,1.12)
            for p in (2.27,2.79):
                x = s*p
                cyl(x,-.64,1.8,.19,3.6,'light',10)
                cyl(x,-.64,.29,.27,.58,'shade',10)
                cyl(x,-.64,.62,.26,.13,'light',10)
                cyl(x,-.64,3.48,.27,.28,'gold',10)
                cyl(x,-.64,3.69,.34,.16,'light',10)
            lantern(s*2.81,-.99,2.61)
            for i in range(8):
                a = (i+.5)*pi/16
                bar((s*2.24*sin(a),-.59,3.6+2.24*cos(a)),
                    (s*2.63*sin(a),-.59,3.6+2.63*cos(a)),.052,.07,'shade')
            # Buttressed narrow bays flank the portal.
            x=s*4.12
            box(x,-.3,9.76,.82,.83,19.52,'stone')
            block(x,-.32,1.02,.91)
            for h in (.39,5.8,12.1,19.53):
                box(x,-.31,h,1.04,1.01,.24,'light')
                box(x,-.31,h+.16,1.08,1.04,.08,'shade')
            box(x,-.31,19.99,.79,.76,.66,'light')
            cyl(x,-.31,21.35,.65,2.18,'blue',4,top=.045)
            pinnacle(x,-.31,22.42,.91)
            banner(x,-.85,4.46,1.08,2.61)
            banner(x,-.85,18.53,1.16,5.05)
        balcony(-.08,6.79,8.57)
        for x in (-2.21,0,2.21):
            court_lancet(x,0,7.23,1.72,3.6)
            trim(x,-.19,7.12,2.08,4.27,.31,.07,'shade')
        for x in (-3.35,-1.105,1.105,3.35):
            cyl(x,-.35,8.59,.17,3.55,'light',10)
            cyl(x,-.35,10.18,.27,.29,'gold',10)
        for z,mat,t in [(11.91,'shade',.24),(12.11,'light',.25),(12.28,'gold',.09)]:
            box(0,-.19,z,9.1,.48,t,mat)
        arch(0,-.075,12.5,6.5,6.82,.29,'shade')
        trim(0,-.21,12.46,6.5,6.90,.39,.21,'light')
        rose_window(0,-.23,15.94,2.67)
        # The tall stone gable breaks the ridge line of the central roof.
        solid([(-4.03,19.32),(4.03,19.32),(0,24.49)],-.29,3.39,'stone')
        for s in (-1,1):
            face([(0,-.44,24.72),(s*4.27,-.44,19.29),
                  (s*4.27,3.49,19.29),(0,3.49,24.72)][::s],'slate')
            bar((4.3*s,-.4,19.19),(0,-.4,24.65),.38,.52,'light')
            bar((4.3*s,-.51,19.31),(0,-.51,24.77),.18,.57,'copper')
            for i in (1,2,3):
                box((4-i)*s,-.44,24.71-(4-i)*1.27,.34,.47,.87,'light')
            lancet(1.13*s,-.32,19.8,.64,1.53)
        lancet(0,-.32,19.8,.87,2.66,True)
        pinnacle(0,-.42,24.62,1.85)


def wing(side):
    """South and north gallery elevations plus the outer return."""
    with frame(14.7*side,27.5):
        for angle in (0,pi):
            with frame(0,0,0,angle):
                with frame(0,-5.9):
                    for z,h,t,mat in ((.29,.58,.21,'shade'),(.66,.16,.31,'light'),
                                      (5.9,.24,.24,'light'),(6.1,.15,.16,'shade'),
                                      (11.39,.34,.49,'light'),(11.1,.22,.22,'shade')):
                        box(0,-.03,z,12.58,t,h,mat)
                    for x in (-3.46,-1.17,1.17,3.46):
                        if side < 0:
                            # The library lights clear the tall shelves.
                            court_lancet(x,0,3.89,1.17,1.88)
                        else:
                            court_lancet(x,0,1.72,1.61,4.03)
                        window(x,0,7.54,1.35,3.27)
                        trim(x,-.07,7.54,1.75,3.47,.21,.107,'shade')
                    for x in (-4.6,-2.3,0,2.3,4.6):
                        box(x,-.1,5.49,.39,.52,10.98,'light')
                        box(x,-.2,10.96,.68,.73,.36,'light')
                        box(x,-.17,.49,.71,.68,.98,'shade')
                        block(x,-.21,.58,.67)
                    banner(0,-.47,5.72,1.05,3.06)
                    for x in (-2.66,0,2.66):
                        dormer(x,-.01,12.18,.98)
        with frame(side*6.7,0,0,pi*side/2):
            if side < 0:
                for i in (-1,0,1):
                    court_lancet(i*1.25,0,1.27,.96,4.48-.54*abs(i))
            for x in (-1.31,1.31):
                if side > 0:
                    window(x,0,1.3,1.31,3.79)
                window(x,0,7.42,1.31,3.6)
            banner(0,-.09,10.01,1.09,4.49)
            box(0,-.03,5.92,9.83,.3,.25,'light')
            dormer(0,.49,12.45)
        hip(12,14.1,12.93,5.8,8.12,1.23,'slate')
        for x in (-2.87,2.87):
            box(x,.61,17.96,.68,.8,2.61,'stone')
            box(x,.61,19.26,.96,1.05,.29,'shade')
            box(x,.61,19.53,.78,.92,.28,'light')
            box(x,.61,19.74,.98,1.06,.19,'copper')


def upper_keep():
    with frame(0,27.5):
        hip(20.1,18.03,19.11,7.2,8.4,7.02,clip=2.2)
        for i in range(4):
            with frame(0,0,0,i*pi/2):
                a,b = (8.9,16.81) if i%2==0 else (8.4,17.81)
                if i==2:
                    b=11.6
                if i:
                    with frame(0,-a):
                        box(0,-.05,19.58,b+.42,.55,.51,'light')
                        box(0,-.04,19.16,b+.2,.38,.3,'shade')
                        box(0,-.1,13.02,b+.06,.33,.26,'light')
                        for x in (-4.21,-2.09,0,2.09,4.21):
                            window(x,0,14.42,1.14,3.63)
                            trim(x,-.11,14.38,1.55,3.9,.26,.13,'shade')
                        for x in (-3.12,0,3.12):
                            dormer(x,.07,20.23,1.3)
                        if i==2:
                            for x in (-4.21,-2.09,0,2.09,4.21):
                                window(x,0,1.12,1.25,4.04)
                                # The centre of this bay holds the throne's rose.
                                if abs(x)>3:
                                    window(x,0,7.66,1.33,3.15)
                            balcony(-.09,7.09,10.41)
                            for x in (-3.13,3.13):
                                banner(x,-.2,12.79,1.36,4.25)


def bell_tower():
    """A slender asymmetrical campanile rises above the west library."""
    with frame(-13.3,30.7):
        cyl(0,0,20.05,2.28,14.7,'stone',16)
        for z,r,t,m in [(18.2,2.46,.23,'light'),(23.6,2.46,.18,'light'),
                        (23.8,2.59,.19,'gold'),(27.39,2.42,.27,'light'),
                        (27.68,2.7,.32,'shade')]:
            cyl(0,0,z,r,t,m,16)
        for i in range(8):
            with frame(0,0,0,pi*i/4):
                lancet(0,-2.28,19.07,.73,3.52)
                lancet(0,-2.28,24.12,1.04,2.71,True)
        spire(28.06,3.01,9.61,'blue',n=16,pennant=1.13)


def build():
    import throne
    with frame(0,0,4.5):
        structure()
        group('Crown Court - Coronation Porch')
        entry()
        group('Crown Court - Clock Lantern')
        upper_keep()
        crest_clock()
        bell_tower()
        for s, title in [(-1,'West'),(1,'East')]:
            group('Crown Court - '+title+' Gallery')
            wing(s)
            group('Crown Court - '+title+' Turrets')
            tower(7*s,20.55,2.35,20.1,10.64,high=True,flag_size=1.02)
            tower(7*s,34.55,2.45,22.35 if s==1 else 21.54,10,roof='blue',high=True)
            tower(21*s,22,3.04,13.6,8.14,roof='blue',flag_size=1.08)
            tower(21*s,33,3.01,16.59 if s==-1 else 18.49,10.02,high=True)
        throne.build()
        group('Crown Court - Upper chambers')
        with frame(0,27.5):
            throne.chandelier(16.42,19.84,1.48,16)
            for side in (-1,1):
                with frame(14.5*side,0):
                    throne.chandelier(10.31,11.83,.82,8)
                    with frame(0,0,7.18):
                        throne.table(2.68,1.23,.89)
                        for x in (-.98,.98):
                            throne.taper(x,0,.89)
