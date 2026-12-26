"""The College of the Azure Star, apothecaries' lane and physic gardens."""
from atelier import *
import atelier
import stairs
import garden

# An enamel palette repeated in the glazing, the apparatus and the herb beds.
INDIGO, LAPIS, ICE, TEAL = '#1f3968', '#246e99', '#81def0', '#308e91'
VIOLET, AMBER, WINE, THYME = '#876ac6', '#cf8837', '#892c43', '#588755'
PANES = (INDIGO, LAPIS, ICE, TEAL)


def ring(x,y,z,r,th,m,n=24):
    """A vertical bezel in the XZ plane."""
    for i in range(n):
        a,b = i*tau/n,(i+1)*tau/n
        solid([(x+cos(t)*k,z+sin(t)*k) for t,k in
               [(a,r),(a,r+th),(b,r+th),(b,r)]],y-.046,y+.046,m)


def seal(x,y,z,r):
    """Glass alchemical seal with a solar disc and twelve lancet petals."""
    with frame(x,y,z):
        ring(0,-.03,0,r,.12*r,'light',24)
        with sash(0,0,-r,2*r,2*r,round_pane=True):
            beam((0,.035,0),(0,-.045,0),r,'glass',32)
            ring(0,-.112,0,r*.905,r*.054,'gold',24)
            for i in range(12):
                a=i*pi/6
                def pr(k,beta):
                    return (k*r*cos(a+beta),-.107,k*r*sin(a+beta))
                c=pr(.20,0); p=pr(.52,.21); q=pr(.52,-.21); d=pr(.86,0)
                face([c,q,d],PANES[(i+1)%3+1])
                face([d,p,c],PANES[i%2])
                for pt in (p,q):
                    beam(c,pt,.014*r,'gold',4)
                    beam(pt,d,.014*r,'gold',4)
                face([pr(.57,.23),pr(.87,.1),pr(.85,.39)],'glow' if i%3==1 else WINE)
            beam((0,-.08,0),(0,-.17,0),.234*r,'gold',16)
            beam((0,-.17,0),(0,-.21,0),.182*r,'glow',16)


def prism(r,z,h,profile):
    """Twelve ribs spring from the stone drum and support lapped glass panels."""
    for j,((s,w),(t,b)) in enumerate(zip(profile,profile[1:])):
        zz=z+s*h; ee=z+t*h
        for i in range(12):
            u=i*pi/6; v=u+pi/6
            a=(r*w*cos(u),r*w*sin(u),zz)
            c=(r*b*cos(u),r*b*sin(u),ee)
            d=(r*w*cos(v),r*w*sin(v),zz)
            f=(r*b*cos(v),r*b*sin(v),ee)
            face([a,d,f],PANES[(i+2*j)%4 if i%3 else 1])
            face([a,f,c],PANES[(i+j)%2])
            beam(a,c,.024*r,'gold' if i%3==0 else 'copper',5)
            if j==1 and i%2==0:
                beam(d,c,.011*r,'gold',4)
        cyl(0,0,zz,r*w*1.018,.033*r,'gold' if j in (0,2) else 'copper',12)
    cap=z+profile[-1][0]*h
    ball(0,0,cap,.086*r,.086*r,.11*r,'gold',8)
    cyl(0,0,cap+.39*r,.031*r,.78*r,'gold',6,.008*r)
    ball(0,0,cap+.64*r,.062*r,.062*r,.062*r,'glow',6)


def turret(x,y,h,r):
    with frame(x,y):
        cyl(0,0,h/2,r,h,'stone',12)
        block(0,0,r*1.82,r*1.82)
        block(0,0,1.76*r,1.76*r,pi/4)
        for zz,rr,d,material in [(.81,1.09,1.66,'rock'),(1.61,1.075,.22,'light'),
                (7.2,1.037,.38,'shade'),(13.95,1.068,.54,'light'),
                (h-5.1,1.18,.56,'shade'),(h-4.8,1.22,.28,'gold'),
                (h-4.45,1.11,.48,'light'),(h-.6,1.17,.48,'shade'),
                (h-.17,1.24,.36,'light')]:
            cyl(0,0,zz,r*rr,d,material,12)
        for i in range(12):
            with frame(0,0,0,i*pi/6+pi/12):
                if i%2==0:
                    for low in [3.1,9.6]:
                        window(0,-r*.966,low,r*.273,2.61)
                arch(0,-r*.971,h-4.22,r*.353,3.23,.081,'glass',6)
                trim(0,-r*.989,h-4.22,r*.353,3.23,.115,.116,'light',6)
                box(0,-r-.018,h-2.69,.056,.066,3.07,'gold')
                box(r*.233,-r*.951,h-2.64,.16,.213,3.49,'light')
                box(0,-r-.07,h-5.59,.32,.44,.65,'light')
        prism(r*1.28,h,h*.485,[(0,1),(.16,.73),(.29,.75),(.63,.32),(1,.037)])


def buttress(x,y):
    with frame(x,y):
        for h,hh,w,d,m in [(1.05,2.1,1.54,1.45,'rock'),(2.12,.28,1.61,1.53,'light'),
                (4.96,5.55,1.22,1.17,'stone'),(7.74,.42,1.35,1.31,'light'),
                (11.,6.43,.93,.96,'stone'),(14.3,.55,1.24,1.3,'light')]:
            box(0,0,h,w,d,hh,m)
        block(0,0,1.55,1.36)
        cyl(0,0,15.96,.78,3.1,'blue',6,.05)
        ball(0,0,17.53,.13,.13,.21,'gold',6)


def facades():
    """Ground footprint of the vaulted laboratory is 25 × 26 metres."""
    portal(0,0,0,3.8,5.8,.63,'stone',25,14.35)
    door('Alchemy','College of the Azure Star',0,0,0,3.8,5.8,True)
    for y,w,d in [(26,25,.63)]:
        box(0,y,7.175,w,d,14.35,'stone')
        block(0,y,w,d)
    for s in (-1,1):
        box(s*12.21,13,7.175,.58,25.4,14.35,'stone')
        block(s*12.21,13,.58,25.4)
    atelier.roof(0,13,26,27)
    for i in range(2):
        with frame(0,26*i,0,i*pi):
            if i==0:
                for y,w,h,t,m in [(-.41,3.8,5.8,.31,'shade'),(-.56,4.42,6.11,.13,'gold'),
                                  (-.62,4.68,6.24,.28,'light')]:
                    trim(0,y,0,w,h,.28,t,m)
                for s in [-1,1]:
                    x=s*2.78
                    cyl(x,-.68,2.33,.31,4.66,'light',10)
                    for zz in [.2,4.44,4.77]:
                        cyl(x,-.68,zz,.45,.35,'gold' if zz==4.44 else 'shade',10)
                    bar((x,-.59,4.85),(0,-.59,7.41),.37,.54,'light')
                    block(x,-.65,.77,.7)
                    lantern(x,-1.105,2.33)
                    banner(s*4.25,-.51,8.31,1.48,4.91)
            else:
                for x in [-3.,0.,3.]: window(x,-.315,2.4,1.76,4.98)
            seal(0,-.373,10.6,2.66)
            solid([(-12.5,14.32),(12.5,14.32),(0,23.9)],-.311,.32,'stone')
            for s in [-1,1]:
                bar((0,-.535,24.27),(s*13,-.535,14.38),.46,.61,'light')
                bar((0,-.738,24.6),(s*13.22,-.738,14.45),.18,.21,'gold')
                # Narrow the rear bays to clear the wider pair of corner turrets.
                for x in ((7.36,8.89) if i else (7.6,9.8)):
                    window(s*x,-.315,2.1,1.14 if i else 1.33,4.77)
                    window(s*x,-.315,8.45,1.16 if i else 1.48,4.62)
                buttress(s*5.88,-.56)
                for x in (3.02,4.58,6.13,7.81):
                    h=7.91-x*.78
                    arch(s*x,-.406,14.9,.86,h,.19,'glass',6)
                    trim(s*x,-.508,14.9,.85,h,.15,.127,'light',6)
            for zz,ww,m in [(14.39,25.75,'shade'),(14.71,25.46,'light')]:
                box(0,-.323,zz,ww,.85,.315,m)
            window(0,-.362,15.78,2.36,5.76)
            for x in (-1.77,1.77): window(x,-.371,15.78,.77,4.28)
    for s in (-1,1):
        with frame(s*12.5,13,0,s*pi/2):
            for y in (-8,-4,0,4,8):
                window(y,0,2.6,2.42,7.96)
                box(y,-.112,7.79,2.46,.19,.21,'light')
                window(y,0,11.26,1.57,2.03)
            for y in (-6,-2,2,6): buttress(y,-.11)
            for z,h in [(.63,1.28),(1.44,.28),(11.04,.28),(14.28,.72)]:
                box(0,-.14,z,26.2,.62,h,'light' if z>1 else 'rock')
        face([(0,-.53,24.15),(s*13.16,-.53,14.36),
              (s*13.16,26.53,14.36),(0,26.53,24.15)],'slate')
        for y in range(1,26,3):
            bar((0,y,24.27),(s*13.24,y,14.43),.172,.152,'copper')
        for y in (4,11,18,23):
            with frame(9.67*s,y,17.02,s*pi/2):
                box(0,1.67,.82,2.52,3.41,2.36,'stone')
                window(0,-.045,-.15,1.46,1.97)
                solid([(-1.59,1.93),(1.59,1.93),(0,3.53)],-.246,3.13,'blue')
                for side in [-1,1]:
                    bar((0,-.248,3.56),(side*1.63,-.248,1.88),.16,.19,'gold')
        for y,h,r in [(1.21,21.1,2.42),(24.35,25.5,2.79)]:
            turret(s*11.78,y,h,r)
    # Broad central lantern, castellated gallery and pierced blue-glass crown.
    with frame(0,14,19.5):
        cyl(0,0,5.76,5.91,11.52,'stone',12)
        for z,r,h,m in [(5.25,6.28,.78,'shade'),(5.63,6.37,.28,'gold'),
                        (6.03,6.16,.55,'light'),(11.17,6.2,.43,'light'),
                        (11.5,6.44,.22,'gold')]:
            cyl(0,0,z,r,h,m,12)
        for i in range(12):
            with frame(0,0,0,i*pi/6+pi/12):
                window(0,-5.711,6.33,2.09,4.37)
                box(1.424,-5.74,8.67,.31,.41,5.22,'light')
                cyl(1.424,-5.83,12.74,.274,2.95,'gold',6,.021)
        prism(6.6,11.65,19.1,[(0,1),(.15,.91),(.27,.61),(.36,.62),(.58,.32),(.77,.24),(1,.015)])


def reagent(x,y,z,c,s):
    with frame(x,y,z):
        cyl(0,0,.102*s,.096*s,.19*s,c,7,.118*s)
        cyl(0,0,.247*s,.118*s,.10*s,c,7,.053*s)
        cyl(0,0,.344*s,.047*s,.096*s,'gold',7)
        cyl(0,0,.425*s,.033*s,.066*s,'pine',7,.041*s)
        box(0,-.112*s,.116*s,.083*s,.02*s,.067*s,'linen')


def workbench(x,y,a,rng):
    with frame(x,y,0,a):
        box(0,0,.486,4.21,1.25,.974,'oak')
        block(0,0,4.25,1.31)
        box(0,0,1,4.42,1.52,.151,'timber')
        for s in (-1,1):
            for xx in (-1.41,0,1.41):
                box(xx,.636*s,.57,1.29,.076,.61,'pine')
                box(xx,.694*s,.57,.27,.038,.05,'gold')
        # Retort, heated receiver, copper vapour tube and stoppered distillate.
        for x,c in [(-1.35,TEAL),(-.51,LAPIS)]:
            cyl(x,0,1.161,.237,.18,'copper',10)
            cyl(x,0,1.278,.144,.072,'glow',10)
            ball(x,0,1.51,.195,.195,.216,c)
            cyl(x,0,1.883,.06,.412,c,8)
        beam((-1.35,0,2.08),(-1.35,0,2.327),.043,'gold')
        beam((-1.35,0,2.327),(-.51,0,2.074),.043,'gold')
        for i in range(6):
            reagent(.32+.633*(i%3),-.28+.52*(i//3),1.08,
                    rng.choice([WINE,AMBER,TEAL,VIOLET,'glass']),rng.uniform(.68,1.52))


def inside():
    # A timber hammerbeam ceiling suspended below the glazed lantern.
    box(0,13,-.036,25,26,.094,'floor')
    # The observatory surrounds three sides of the orrery, keeping its
    # moving rings, the bench lamps and the reading tables in the open.
    for side in (-1,1):
        stairs.flight(side*8.84,2.43,0,0,1.88,10.57,5.75)
        stairs.gallery(side*9.52,19.22,5.75,4.12,12.44)
        stairs.rail((side*7.46,13,5.75),(side*7.46,22.44,5.75))
        stairs.rail((side*9.78,13,5.75),(side*11.58,13,5.75))
        for y in (13,17.18,21.2,25.34):
            box(side*7.64,y,2.8,.26,.26,5.6,'timber')
    stairs.gallery(0,23.94,5.75,14.92,3)
    stairs.rail((-7.46,22.44,5.75),(7.46,22.44,5.75))
    box(0,13,14.14,24.51,25.5,.27,'timber')
    for y in (3.84,10.,16.16,22.32):
        box(0,y,12.06,24.19,.435,.537,'oak')
        box(0,y,13.03,.54,.61,2.,'gold')
        for s in (-1,1):
            bar((s*11.56,y,6.76),(s*6.87,y,12.1),.44,.43,'timber')
            bar((s*6.97,y,12.1),(0,y,13.98),.28,.28,'oak')
            box(s*11.74,y,6.55,.44,.61,13.1,'timber')
            block(s*11.74,y,.48,.64)
    for s in (-1,1):
        with frame(s*11.92,13,0,-s*pi/2):
            for x in (-8,-4,0,4,8):
                trim(x,-.05,2.6,2.42,7.96,.16,.13,'light')
            for x in (-10,-2,2,10):
                banner(x,-.07,10.92,1.16,5.1)
        with frame(0,.321,0,pi):
            for x in (7.6,9.8): trim(s*x,0,2.1,1.33,4.77,.16,.13,'light')
    rng=random.Random(238)
    for s in [-1,1]:
        for j,y in enumerate((5.79,12.42,19.28)):
            workbench(5.13*s,y,(1-s)*pi/2,rng)
            with frame(s*10.84,y,0,-s*pi/2):
                box(0,.32,1.56,4.12,.12,3.1,'timber')
                block(0,.12,4.33,.88)
                for k in range(5):
                    h=.39+k*.65
                    box(0,0,h,4.28,.61,.1,'oak')
                    for n in range(8):
                        xx=-1.72+n*.48
                        if k==1 and n%2==0:
                            reagent(xx,-.16,h+.052,rng.choice(PANES),.99)
                        else:
                            size=rng.uniform(.25,.55)
                            box(xx,0,h+.05+size/2,.404,.41,size,rng.choice([WINE,TEAL,'navy','red','pine']))
                            box(xx,-.21,h+.09,.405,.02,.04,'gold')
                for i in (-1,1): box(2.14*i,.04,1.86,.117,.623,3.71,'oak')
    with frame(0,25.6):
        ring(0,0,10.6,2.66,.32,'light')
        for x in (-5.88,5.88):
            banner(x,0,13.16,1.94,3.26)
    # The Orrery of the Four Elements, with skewed concentric rings and enamel planets.
    with frame(0,18.48):
        for k in range(4): block(0,0,5.45,2.33,k*pi/4)
        for h,r,d,m in [(.1,2.97,.2,'light'),(.36,2.53,.33,'shade'),(.69,2.09,.33,'gold'),
                (.96,1.86,.35,'glass'),(1.31,1.63,.39,'gold')]:
            cyl(0,0,h,r,d,m,12)
        ball(0,0,4.11,.83,.83,.83,'glow',16)
        cyl(0,0,3.7,.101,4.8,'gold',10)
        for i in range(5):
            with frame(0,0,4.11,i*1.2):
                r=1.52+i*.22
                ring(0,0,0,r,.091,'gold' if i%2==0 else 'copper',28)
                a=.83*i
                ball(r*cos(a),0,r*sin(a),.282,.282,.282,PANES[i%4],10)
    for y,z,p in [(4.5,6.6,1400),(11.7,5.1,1650),(18.43,4.3,1760),(22.5,6.1,1300)]:
        lights.append((*atelier._world(0,y,z),p))
    for k in (5.72,12.35,19.01):
        for x in (-5.16,5.16):
            cyl(x,k,8.12,.033,8.1,'iron',5)
            lantern(x,k,4.01)
            lights.append((*atelier._world(x,k,3.5),206))
    box(0,8.42,.023,4.62,15.96,.022,'navy')
    for x in (-2.05,2.05):box(x,8.42,.037,.058,15.92,.01,'gold')
    for y in (3.,7.,11.,15.):
        box(0,y,.037,.68,.68,.012,'gold',pi/4)
        box(0,y,.045,.56,.56,.01,'copper',pi/4)


def rosemary(w,d,m,rng):
    block(0,0,w,d)
    box(0,0,.145,w,d,.31,'stone')
    box(0,0,.339,w+.09,d+.09,.125,'light')
    box(0,0,.398,w-.26,d-.26,.052,'timber')
    box(0,0,.536,w-.43,d-.43,.34,'hedge')
    count=round(w/.47)
    for i in range(count):
        for j in range(3):
            x=(i+.56)*w/count-w/2+rng.uniform(-.16,.16)
            y=d*(j-1)*.297+rng.uniform(-.16,.16)
            z=rng.uniform(.72,.96)
            for a in (0.,2.1,4.2):
                w1,h=.16,.37
                def pt(s,t,u):
                    return (x+s*cos(a)-t*sin(a),y+s*sin(a)+t*cos(a),u)
                face([pt(0,0,.61),pt(.29,-w1,z),pt(.42,0,z+.03),pt(.22,w1,z-.1)],
                     rng.choice([THYME,'leaf','moss']))
            # Raised flower spikes interspersed with several species.
            face([(x-.058,y,z-.18),(x+.067,y,z-.18),(x,y,z+.26)],m)
            face([(x,y-.099,z-.16),(x,y+.078,z-.16),(x,y,z+.28)],m)
            if i%3==0:
                garden._spray((x,y,.62),rng.random()*tau,1.079,.17,.52,.61,garden._flowers)


def physic():
    rng=random.Random(142)
    with frame(-22,-21):
        box(0,0,-.032,34.,43.,.054,'gravel')
        for i,(sx,sy) in enumerate([(-1,1),(1,1),(1,-1),(-1,-1)]):
            color=(VIOLET,AMBER,WINE,'linen')[i]
            with frame(sx*9.52,sy*11.45):
                box(0,0,-.027,12.55,16.73,.066,'grass')
                for k in range(-2,3):
                    with frame(0,2.8*k):
                        rosemary(10.28,1.74,color,rng)
            for q in (4.7,13.9):
                cyl(sx*q,sy*19.38,.465,.34,.93,'stone',8,.55)
                cyl(sx*q,sy*19.38,.95,.64,.15,'gold',8)
                ball(sx*q,sy*19.38,1.69,.63,.63,.99,'hedge',8)
                block(sx*q,sy*19.38,.93,.93)
        # Mosaic compass and alchemical basin fed by a gilt pestle.
        for r,z,d,m in [(3.93,.003,.02,'paving'),(3.31,.013,.02,'shade'),(3.18,.018,.02,'light'),
                     (3.01,.026,.012,'paving'),(2.33,.145,.248,'stone'),(2.13,.341,.22,'light')]:
            cyl(0,0,z,r,d,m,24)
        for k in range(4): block(0,0,4.32,1.84,k*pi/4)
        cyl(0,0,.851,1.41,.853,'copper',24,2.29)
        cyl(0,0,1.26,2.35,.159,'gold',24)
        cyl(0,0,1.34,2.18,.021,'water',24)
        beam((.66,0,1.24),(1.98,.21,3.62),.24,'gold',10,.141)
        ball(1.98,.21,3.62,.27,.27,.29,'gold')
        for i in range(12):
            with frame(0,0,0,i*pi/6):
                face([(-.23,2.4,.041),(.228,2.4,.041),(0,2.98,.041)],'gold')
                beam((0,1.58,.671),(0,2.27,1.24),.096,'light',6)
        for s in [-1,1]:
            garden.tree(s*16.13,12.78,0,1.08,2)
            garden.tree(s*16.13,-12.78,0,1.01,2)


def herbal_exchange(x,y):
    """Open-sided trading bower with paired trestles and mottled blue awning."""
    with frame(x,y):
        box(0,0,-.036,15.4,14.6,.082,'gravel')
        for s in (-1,1):
            with frame(s*5.94,0):
                for xx in (-1.24,1.24):
                    for yy in (-4.36,4.36):
                        box(xx,yy,1.72,.25,.25,3.44,'timber')
                        block(xx,yy,.51,.51)
                        box(xx,yy,.39,.51,.51,.78,'stone')
                        box(xx,yy,3.35,.413,.433,.38,'gold')
                    box(xx,0,3.61,.25,9.32,.19,'oak')
                    for k in range(9):
                        if xx>0: box(0,k-4,3.74,2.72,.12,.18,'timber')
                        face([(0,k-4.5,4.61),(0,k-3.5,4.61),
                            (xx*1.41,k-3.5,3.32),(xx*1.41,k-4.5,3.32)],
                            TEAL if k%2==0 else 'linen')
                        face([(xx*1.41,k-4.5,3.32),(xx*1.41,k-3.5,3.32),
                            (xx*1.41,k-4,2.99)],TEAL if k%2==0 else 'linen')
                box(0,0,4.65,.14,9.46,.13,'gold')
                for direction in [-1,1]:
                    with frame(0,2.17*direction):
                        block(0,0,1.48,3.39)
                        box(0,0,.486,1.42,3.24,.955,'oak')
                        box(0,0,1.02,1.6,3.33,.179,'pine')
                        for i in range(4):
                            hue=(WINE,THYME,AMBER,VIOLET)[(i+s+direction)%4]
                            for j in [-1,1]:
                                cyl(.344*j,.77*(i-1.5),1.323,.25,.436,'copper',8,.294)
                                ball(.344*j,.77*(i-1.5),1.518,.269,.273,.164,hue,6)
                atelier.roof(0,0,3.3,9.11)


def build(manor,start):
    group('March • Azure Star')
    with frame(-22,7):
        facades()
        group('March • Alchemical Laboratories')
        inside()
    group('March • Physic gardens')
    physic()
    for j,y in enumerate([-29,0,29]):
        manor(start+j,30.5,y,-pi/2,8.39,8.2)
        group('March • Herbal Exchange')
        box(17.38,y,-.038,24.94,6.91,.074,'gravel')
        for s in (-1,1):
            x=23.2
            yy=y+s*3.11
            block(x,yy,.52,.52)
            cyl(x,yy,.32,.32,.67,'shade',8,.2)
            cyl(x,yy,1.69,.114,2.14,'iron',6,.061)
            lantern(x,yy,3.)
    for s in (-1,1):
        herbal_exchange(16.04,s*14.51)
        garden.tree(29.15,s*14.5,0,1.49,1 if s>0 else 0)
    for s in (-1,1):
        for j in range(7):
            box(s*3.49,j*12.-36,-.032,.32,11.94,.054,'shade')
            box(s*3.75,j*12.-36,-.03,.093,11.94,.052,'light')
