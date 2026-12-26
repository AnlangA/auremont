"""The Blackwood, northern village and ruined watch of Saint Edmund."""
from atelier import *
from woodland import fir
import atelier

def path(x,y,w,d,mat='gravel',h=-.006):
    box(x,y,h-.027,w,d,.054,mat)


def pine_giant(x,y,h,phase):
    """Battered bole, buttress roots and a high fan of evergreen foliage."""
    with frame(x,y,0,phase):
        r=h*.032
        cyl(0,0,.11*h,r*1.4,h*.225,'bark',11,r)
        cyl(0,0,.51*h,r,h*.58,'bark',11,.34*r)
        block(0,0,2.55*r,2.55*r)
        for i in range(7):
            with frame(0,0,0,i*tau/7):
                beam((r*.8,0,r*(2+.6*cos(3*i))),(2.69*r,0,-.11),r*.35,'bark',5,r*.09)
                z=h*(.36+.047*i)
                beam((0,0,z),(3.4*r,0,z+.71*r),.19*r,'bark',5,.058*r)
                beam((1.8*r,0,z+.39*r),(2.62*r,.81*r,z+1.08*r),.11*r,'bark',4,.019*r)
        for j in range(4):
            with frame(0,0,.31*h,j*pi/4):
                k=h*(.204+.019*cos(phase+j*7.1))
                face([(-k,0,0),(k,0,0),(k,0,.69*h),(-k,0,.69*h)],'#354930')


def forest(rng):
    # The clearings are connected to the king's road by forked gravel tracks.
    occupied=[]
    clearings=[(-126,-27,33,23),(-58,26,24,22),(165,-27,21,22),(110,24,39,21)]
    def accept(x,y,r):
        if abs(x)<6+r or abs(y)<5+r or (y<0 and abs(x-110)<6+r):
            return False
        if any(abs(x-u)<w+r and abs(y-v)<d+r for u,v,w,d in clearings):
            return False
        if any((x-u)**2+(y-v)**2 < (r+rr)**2 for u,v,rr in occupied):
            return False
        occupied.append((x,y,r))
        return True

    group('County • Redwood / Old growth')
    for x in (-207,-167,-93,-41,30,68,96,132,178,211):
        for s in [-1,1]:
            p=x+rng.uniform(-6,6)
            q=s*rng.uniform(15,38)
            if accept(p,q,4):
                pine_giant(p,q,rng.uniform(21,31),rng.uniform(0,6.2))
    group('County • Redwood / Conifer groves')
    count=0
    for _ in range(8600):
        if count>=904: break
        x,y=rng.uniform(-227,227),rng.uniform(-46,46)
        if sin(x*.064+y*.17)+sin(y*.23-x*.13)<-1.18 and rng.random()<.88:
            continue
        h=rng.uniform(5,18)
        if accept(x,y,1.1+h*.073):
            fir(x,y,h)
            count+=1
    group('County • Redwood / Fallen wood and granite')
    for _ in range(146):
        x,y=rng.uniform(-227,227),rng.uniform(-47,47)
        if not accept(x,y,1.21): continue
        if rng.random()<.68:
            r=rng.uniform(.32,1.14)
            with frame(x,y,0,rng.uniform(0,6)):
                ball(0,0,.13,r,.73*r,.85*r,'shade',7)
                ball(.65*r,.07,.076,r*.66,.49*r,.48*r,'moss',6)
                block(.08,0,r*1.87,r*1.35)
        else:
            with frame(x,y,0,rng.uniform(0,6)):
                beam((-1.3,0,.219),(1.3,0,.248),.252,'bark',8,.194)
                beam((-1.32,0,.219),(-1.299,0,.219),.221,'pine',8)
                beam((.306,0,.247),(.77,0,.793),.106,'bark',5,.058)
                block(0,0,2.6,.52)


def fire(x,y,r):
    with frame(x,y):
        cyl(0,0,.085,1.18*r,.169,'basalt',14,1.21*r)
        for i in range(11):
            with frame(0,0,0,i*tau/11):
                box(0,r,.313,.493*r,.365*r,.387,'shade')
        for i in range(4):
            a=i*pi/4
            beam((.83*r*cos(a),.83*r*sin(a),.29),(-.83*r*cos(a),-.83*r*sin(a),.45),.113,'timber',7)
        for i in range(12):
            a=i*2.39996
            p=(cos(a)*r*.523,sin(a)*r*.523,.477)
            q=(p[0]*.59+.125,p[1]*.58,.976+r*(.26+.32*sin(3.8*i)))
            beam(p,q,.195*r,'glow' if i%3 else '#de4e21',5,.008)
        cyl(0,0,.774,.485*r,1.258*r,'glow',6,.037)
        block(0,0,r*2.25,r*2.25)
        lights.append((*atelier._world(0,0,1.43),360*r))


def ruin_arch(w,height):
    r=w/2
    for i in range(17):
        a,b=pi*i/17+.007,pi*(i+1)/17-.007
        rr=r+(.91 if i==8 else .617)
        poly=[(rad*cos(t),height+rad*sin(t)) for t,rad in ((a,r),(a,rr),(b,rr),(b,r))]
        solid(poly,-.67,.67,'stone' if i%4 else 'shade')
    for s in (-1,1):
        x=(r+.315)*s
        box(x,0,height*.5,.766,1.268,height,'rock')
        block(x,0,.812,1.41)
        for h,d in ((.29,.48),(height-.19,.34)):
            box(x,0,h,1.03,1.54,d,'shade')
            box(x,0,h+.21,1.1,1.61,.11,'light')


def bastion(x,y,az,high,rng):
    """Broken cylindrical shells, with their open quadrants facing the bailey."""
    with frame(x,y,0,az):
        n=24
        radius=4.105
        pitch=tau*radius/n
        for k in range(18):
            with frame(0,0,0,(k-8.5)*tau/n):
                h=high*(.63+.37*cos(k*.218-1.83))+rng.uniform(-1,1)
                box(0,-radius,h*.5,pitch+.096,1.184,h,'basalt')
                block(0,-radius,pitch+.186,1.29)
                for z,d,m in ((.45,.94,'rock'),(2.28,.29,'shade'),(6.09,.49,'rock')):
                    box(0,-radius,z,pitch+.136,1.539,d,m)
                box(0,-radius,h+.195,pitch+.027,1.231,.39,'rock')
                if k%3!=1:
                    box(-.092,-radius,h+.553,pitch*.76,.925,.395,'shade')
                    box(-.094,-radius,h+.756,pitch*.81,.96,.047,'moss')
                if k%4==0:
                    box(0,-radius-.606,4.332,.188,.08,1.918,'iron')
                    box(0,-radius-.641,4.681,.661,.085,.136,'iron')
                    box(0,-radius-.677,3.364,.53,.23,.16,'light')
                if k%4==1:
                    for i in range(4):
                        ball(.147*cos(i),-radius-.608,h+.313-i*.465,.54-i*.058,.238,.525,'hedge' if i%2 else 'moss',6)


def keep(rng):
    group('County • Redwood / The Blackwatch ruins')
    with frame(-126,-27,0,pi):
        path(0,-15,6.6,16)
        path(0,0,39,21,'paving',-.002)
        for s in (-1,1):
            bastion(s*20.29,-10,s*.579,20.1 if s==-1 else 15.1,rng)
            bastion(s*20.29,10,pi-s*.579,11.2 if s==-1 else 10.1,rng)
            with frame(10.4*s,-10):
                box(0,0,3.71,13.2,1.44,7.46,'rock')
                block(0,0,13.2,1.44)
                for k in range(10):
                    xx=(k-4.5)*1.326
                    ht=1.69+rng.uniform(-.8,.8)
                    box(xx,0,7.438+.5*ht,1.31,1.3,ht,'basalt')
                    box(xx,0,7.452+ht,1.29,1.27,.11,'moss')
                for k in (-4.2,0,4.2):
                    box(k,-.63,3.53,.955,1.135,7.44,'shade')
                    box(k,-.77,7.34,1.163,1.377,.315,'stone')
                    box(k,-.79,.743,1.397,1.701,1.52,'basalt')
                    block(k,-1,1.45,1.31)
            with frame(s*20.29,0,0,s*pi/2): ruin_arch(8.2,4.48)
            with frame(s*10.4,10):
                for k in range(10):
                    u=(k-4.5)*1.302
                    h=rng.uniform(1.23,3.88)
                    box(u,0,.5*h,1.302,1.33,h,'rock')
                    box(u,0,h,1.284,1.31,.083,'moss')
                block(0,0,13.02,1.35)
            for i in range(4):
                x=s*10.96
                y=(i-1.5)*4.25
                h=(6.1,5.29,3.31,1.66)[(i*3+(1 if s==1 else 0))%4]
                cyl(x,y,.31,1,.62,'shade',8,.868)
                cyl(x,y,.5*h+.49,.64,h,'stone',10,.472)
                cyl(x,y,h+.52,.581,.173,'moss',8,.478)
                block(x,y,1.72,1.72)
            fire(s*6.28,-14.5,1.183)
            fire(s*7.28,5.66,.96)
        with frame(0,-10):
            ruin_arch(6.32,6.99)
            for s in (-1,1):
                x=s*4.274
                box(x,0,6.19,1.18,2.194,12.39,'rock')
                block(x,0,1.185,2.19)
                for z in (3.1,7.25,10.54,12.366):
                    box(x,0,z,1.573,2.619,.419,'shade')
                banner(x,-1.37,10.169,1.48,4.16)
                for i in range(9):
                    ball(x+.38*cos(i*.86),-1.206,12.638-i*.237,.32,.26,.42,'hedge',6)
                flag(x,0,12.58,1.4)
            for i in range(-6,7):
                x=i*.44
                top=7+sqrt(3.2**2-x*x)
                box(x,0,(top+5.33)/2,.147,.206,top-5.33,'timber')
                cyl(x,0,5.15,.03,.45,'iron',5,.11)
            for z,w in ((5.81,6.39),(7.24,6.45),(8.392,5.77)):
                box(0,-.144,z,w,.119,.169,'iron')
        with frame(0,10):
            ruin_arch(6.31,4.4)
            # Lost apse: broken stone tracery and a few surviving panes of glass.
            for s in (-1,1):
                x=4.923*s
                box(x,0,6.915,1.366,2.19,13.849,'rock')
                block(x,0,1.382,2.21)
                for z in (1.39,5.835,9.43,13.76):
                    box(x,0,z,1.61,2.479,.469,'shade')
                    box(x,0,z+.259,1.777,2.539,.142,'light')
                for t in (-1,1):
                    cyl(x+t*.462,-1.107,7,.129,13.801,'stone',8)
                cyl(x,0,15.481,.892,3.11,'basalt',8,.087)
                cyl(x,0,17.194,.055,.757,'gold',6)
                for j in range(13):
                    box(x+.37*sin(j*.415),-1.235,13.917-j*.261,.393,.321,.472,'hedge',.189*j)
                    for k in range(6):
                        xx=x+rng.uniform(-.511,.511)
                        zz=14.127-j*.26+rng.uniform(-.27,.27)
                        face([(xx-.513,-1.494,zz),(xx+.51,-1.494,zz),
                              (xx+.556,-1.483,zz+1.147),(xx-.506,-1.483,zz+1.147)],'#50723b')
                bar((s*2.875,0,6.37),(x,0,12.77),1.182,1.706,'stone')
            with frame(0,0,12.2):
                for i in range(40):
                    a,b=i*tau/40,(i+1)*tau/40
                    if i not in (4,5,6,7,8):
                        for r,dr,t,m in [(3.51,.286,.62,'rock'),(3.36,.156,.443,'light'),(3.29,.074,.31,'shade')]:
                            solid([(rr*cos(angle),rr*sin(angle)) for rr,angle in ((r,a),(r,b),(r+dr,b),(r+dr,a))],-t,t,m)
                    solid([(rr*cos(angle),rr*sin(angle)) for rr,angle in ((.703,a),(.703,b),(.921,b),(.921,a))],-.296,.296,'stone')
                for i in range(14):
                    if i==2:continue
                    a=i*tau/14
                    c,s=cos(a),sin(a)
                    def xy(u,v):return (c*u-s*v,s*u+c*v)
                    def pt(u,v):return (*xy(u,v)[:1],0,xy(u,v)[1])
                    bar(pt(.85,0),pt(3.53 if i!=3 else 2.3,0),.134,.312,'stone')
                    for side in (-1,1):
                        bar(pt(.947,0),pt(1.744,side*.304),.127,.15,'light')
                    q=[xy(u,v) for u,v in ((.882,.193),(1.79,.237),(2.83,.604),(1.673,.587))]
                    if i not in (1,3,6,10):solid(q,-.045,.045,'copper' if i%2 else 'red')
                for i in range(8):
                    a=i*pi/4
                    solid([(.66*cos(a),.66*sin(a)),(.279*cos(a-.34),.279*sin(a-.34)),
                           (0,0),(.279*cos(a+.34),.279*sin(a+.34))],-.148,.148,'gold')
        # Mosaic compass under the open sky.
        cyl(0,0,.0016,5,.0078,'marble',32)
        for i in range(16):
            a=i*pi/8
            r=4.66 if i%2 else 3.618
            face([(0,0,.008), (2.1*cos(a-.16),2.1*sin(a-.16),.008),
                  (r*cos(a),r*sin(a),.008),(2.1*cos(a+.16),2.1*sin(a+.16),.008)],
                 'copper' if i%2 else 'gold')


def circle():
    group('County • Redwood / The standing stones')
    with frame(165,-27):
        path(0,17,4,12)
        cyl(0,0,-.026,12.4,.037,'gravel',56)
        for i in range(16):
            with frame(0,0,0,(i+.5)*tau/16):
                fir(0,-16.4,13.5+3.4*sin(i*2.71))
                box(0,-10.87,.31,2.14,1.72,.642,'rock')
                cyl(0,-10.87,2.974,.863,4.838,'basalt',7,.635)
                block(0,-10.87,2.15,1.73)
                box(0,-10.87,5.389,1.871,1.627,.39,'shade')
                box(0,-10.87,5.695,1.965,1.81,.248,'stone')
                if i not in (0,5,10):
                    box(0,-10.87,5.88,2.37,1.69,.23,'moss')
                for j in range(2):
                    bar((-.352,-10.146,3.42+j*.57),(0,-10.112,3.743+j*.57),.079,.117,'gold')
                    bar((.352,-10.146,3.42+j*.57),(0,-10.112,3.743+j*.57),.079,.117,'gold')
            if i%2==0:
                with frame(0,0,0,(i+1)*tau/16):
                    box(0,-10.662,6.197,5.68,1.404,.733,'shade')
                    box(0,-10.662,6.59,5.552,1.37,.092,'moss')
        cyl(0,0,.22,3.368,.45,'basalt',16,3.08)
        cyl(0,0,.544,2.806,.227,'water',32)
        block(0,0,5.99,5.99)
        for j in range(16):
            with frame(0,0,0,j*pi/8):
                box(0,2.858,.592,1.108,.397,.293,'light')
        for i in range(3):
            cyl(0,0,1.039+1.37*i,1.46-.32*i,1.383,'stone',10,.788-.298*i)
            cyl(0,0,1.776+1.37*i,1.193-.3*i,.181,'gold',10)
        ball(0,0,5.04,.475,.475,.475,'gold',10)


def ranger_camp():
    group('County • Redwood / Rangers')
    with frame(-58,26):
        path(0,-14,3.7,16)
        cyl(0,0,-.026,10.83,.041,'gravel',24)
        fire(0,0,1.18)
        for i in (0,1,2,3,5,6,7):
            with frame(0,0,0,i*pi/4):
                # Open field shelter on tapered ash poles.
                for s in (-1,1):
                    u=2.219*s
                    for y in (11.12,16.89):
                        beam((u,y,0),(0,y,3.19),.088,'oak',6,.06)
                        block(u,y,.14,.177)
                        beam((u,y,0),(u*1.28,y-.72,0),.032,'timber',5)
                    face([(u,10.81,.19),(u,17.21,.19),(0,17.21,3.11),(0,10.81,3.11)],
                         'red' if i%2 else 'linen')
                    beam((u,10.81,.19),(u,17.21,.19),.051,'timber',5)
                    block(u*.722,14,1.346,6.34)
                    box(s*.673,15.31,.115,.941,2.64,.255,'navy')
                    box(s*.673,16.32,.327,.823,.546,.19,'linen')
                    block(s*.673,15.31,.958,2.64)
                beam((0,10.74,3.17),(0,17.27,3.17),.091,'oak',7)
                atelier.roof(0,14,4.44,6.47)
                lantern(0,11,2.597)
                for s in (-1,1):
                    box(.711*s,12.24,.26,.883,.621,.546,'oak')
                    box(.711*s,12.24,.561,.971,.676,.116,'timber')
                    for t in (-1,1):
                        box(.711*s+t*.241,12.24,.31,.055,.698,.637,'iron')
                    box(.711*s,11.885,.461,.165,.046,.199,'gold')
                    block(.711*s,12.24,.933,.698)
                beam((-1.87,4.19,.298),(1.87,4.19,.298),.283,'bark',8)
                block(0,4.19,3.74,.563)


def settlement():
    group('County • Redwood / The lumber market')
    path(110,10,72,12,'plaza')
    path(110,30.7,6,29)
    fire(110,29.35,1.14)
    for x in (74,92,128,146):
        for y in (9,20):
            cyl(x,y,1.479,.156,2.959,'oak',8,.106)
            cyl(x,y,2.983,.21,.217,'copper',8,.171)
            block(x,y,.39,.39)
            lantern(x,y,3.45)
        for i in range(4):
            for j in range(4-i):
                yy=27.3+(j+.5*i)*.726
                z=.365+.629*i
                beam((x-5.17,yy,z),(x+5.17,yy,z),.356,'bark',8)
                for s in (-1,1):
                    u=x+s*5.17
                    beam((u,yy,z),(u+s*.024,yy,z),.283,'pine',8)
        block(x,28.43,10.37,2.93)
        for u in (x-3.2,x+3.2):
            bar((u,26.9,0),(u,28.045,2.744),.078,.068,'iron')
            bar((u,29.873,0),(u,28.045,2.744),.078,.068,'iron')
        for j in range(3):
            with frame(x,33.11+j*3):
                for y in (-.75,.75): box(0,y,.397,8.16,.28,.821,'oak')
                for i in range(6): box(0,.24*i-.605,.852,8.51,.221,.075,'pine')
                block(0,0,8.54,1.82)


def build(manor,start):
    forest(random.Random(3850))
    keep(random.Random(8561))
    circle()
    ranger_camp()
    settlement()
    for i,x in enumerate((83,101,119,137)):
        manor(start+i,x,14,0,8.3,8.24)
