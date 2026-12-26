"""The King's Chase, deer hall, upland archery butts and the Foresters' Walk."""
from atelier import *
import atelier
import landscape
import garden
import stairs


def _stag(x,y,z,k,colour):
    """Oak shield, gilt sculpted head and paired branching antlers."""
    with frame(x,y,z):
        for f,m,d in [(1,'gold',.11),(.92,'timber',.16),(.82,'red',.19)]:
            solid([(u*f*k,v*f*k) for u,v in ((-.63,.93),(.63,.93),(.65,-.52),(0,-1.16),(-.65,-.52))],
                  -d*k,0,m)
        beam((0,-.19*k,-.46*k),(0,-.56*k,.26*k),.37*k,colour,10,.2*k)
        ball(0,-.54*k,.25*k,.27*k,.34*k,.34*k,colour,10)
        beam((0,-.57*k,.2*k),(0,-1.04*k,-.04*k),.201*k,colour,10,.107*k)
        ball(0,-1.044*k,-.035*k,.115*k,.1*k,.073*k,'iron')
        for s in (-1,1):
            ball(.214*s*k,-.713*k,.276*k,.044*k,.046*k,.046*k,'iron')
            beam((s*.18*k,-.54*k,.39*k),(s*.52*k,-.409*k,.65*k),.113*k,colour,7,.016*k)
            def crown(u,v,w): return (u*k*s,-k*v,k*w)
            rack=[(.151,.527,.498),(.36,.612,.833),(.76,.54,1.067),
                  (1.014,.365,1.286),(1.161,.327,1.73),(1.117,.29,1.947)]
            for i in range(5):
                beam(crown(*rack[i]),crown(*rack[i+1]),k*(.069-.009*i),'gold',7,
                     k*(.060-.009*i) if i<4 else .003)
            for i,p in enumerate([(.38,.9,1.29),(.676,.587,1.654),(.94,.3,1.813),(1.385,.308,2.052)]):
                beam(crown(*rack[i+1]),crown(*p),k*.042,'gold',6,.003)


def _gable(x,width,rise,roof):
    with frame(x,0):
        half=width/2
        for a in (0,pi):
            with frame(0,0,0,a):
                solid([(-half,8.35),(0,8.35+rise),(half,8.35)],-10.29,-9.984,'plaster')
                for j in range(-3,4):
                    size=rise*(1-abs(j)/4)
                    box(j*half/4,-10.33,8.35+size/2,.197,.27,size,'timber')
                for side in (-1,1):
                    for v in (-10.408,-11.078):
                        bar((side*(half+.46),v,8.09),(0,v,8.45+rise),.377,.212,'timber')
                    bar((0,-10.37,8.6),(side*half*.625,-10.37,8.37+.37*rise),.21,.26,'timber')
                box(0,-10.275,8.48,width+.73,.37,.29,'timber')
                if width>10:
                    box(0,-10.362,9.85,width*.75,.236,.23,'timber')
                    _stag(0,-10.509,11.59,1.37,'gold')
                else:
                    window(0,-10.465,8.738,1.28,2.23)
                    beam((0,-11.04,8.35+rise),(0,-11.04,10.22+rise),.076,'copper')
                    ball(0,-11.04,9.82+rise,.17,.17,.25,'gold',8)
                # Timber soffits and a heavy overhanging slate roof on each pitch.
                solid([(0,8.35+rise),(half+.44,8.07),(half+.44,8.4),(0,8.68+rise)],
                      -11.01,11.01,roof)
                box(half+.44,0,8.205,.163,22.06,.383,'copper')
        beam((0,-11.27,8.68+rise),(0,11.27,8.68+rise),.184,'copper',9)


def _cupola():
    with frame(0,3.8,0,pi/8):
        for z,r,h,rt,m in [(16.27,1.6,3,1.6,'stone'),(17.67,1.76,.32,1.84,'timber'),
                (17.94,1.9,.28,1.85,'gold'),(19.12,1.518,2.08,1.518,'glow'),
                (20.26,1.87,.33,1.96,'timber'),(20.64,2.272,.44,1.612,'copper'),
                (21.344,1.612,.97,1.148,'slate'),(21.9,1.31,.164,1.31,'gold'),
                (23.72,1.31,3.5,.113,'slate')]:
            cyl(0,0,z,r,h,m,8,rt)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                box(1.53,0,19.08,.27,.27,2.56,'timber')
                box(1.422,.592,19.1,.087,.059,2.3,'iron')
                beam((1.31,0,21.99),(.11,0,25.47),.05,'copper')
        ball(0,0,25.549,.204,.204,.247,'gold')
        flag(0,0,25.64,1.24)


def _porch():
    with frame(0,0,0,pi/2): solid([(-1.88,4.77),(-.22,6.417),(-.22,6.78),(-1.88,5.16)],-7,7,'slate')
    box(0,-1.87,4.847,14.1,.224,.33,'timber')
    for x in (-6.65,-2.82,2.82,6.65):
        box(x,-1.62,.338,.685,.685,.73,'stone')
        box(x,-1.62,.744,.803,.803,.139,'light')
        box(x,-1.62,2.79,.434,.434,4.05,'timber')
        box(x,-1.62,4.49,.61,.598,.184,'oak')
        bar((x,-1.62,3.35),(x-copysign(.98,x),-1.62,4.72),.167,.194,'oak')
        block(x,-1.62,.72,.72)
        if abs(x)<3:
            lantern(x,-1.981,2.764)


def _hall_skin():
    box(0,0,-.036,26.48,20.56,.105,'floor')
    portal(0,-10,0,3.6,4.58,.6,'stone',26.6,8.4)
    trim(0,-10.289,0,3.6,4.58,.23,.22,'light')
    trim(0,-9.69,0,3.6,4.58,.19,.18,'timber')
    door('Lodge','Royal Stag Lodge',0,-10,0,3.6,4.58,True)
    with frame(0,-10): _porch()
    box(0,10,4.2,26.6,.6,8.4,'stone')
    block(0,10,26.6,.6)
    for s in (-1,1):
        box(13*s,0,4.2,.6,19.4,8.4,'stone')
        block(13*s,0,.6,19.4)
    for a,d,w,count in ((0,10,26.6,8),(pi,10,26.6,8),(-pi/2,13,20.6,6),(pi/2,13,20.6,6)):
        with frame(0,0,0,a):
            box(0,-d-.311,6.579,w,.081,3.65,'ochre')
            for z in (4.8,5.14,8.33):
                box(0,-d-.396,z,w+.064,.213,.241,'timber')
            # Leave the hearth's full width clear at the rear of the lodge.
            posts=[(i-count/2)*w/count for i in range(count+1)]
            if a==pi:
                posts=[-13.3,-10.65,-8,-5.35,-2.7,2.7,5.35,8,10.65,13.3]
            for i,x in enumerate(posts):
                if i==count//2 and a==0:continue
                box(x,-d-.313,4.358,.259,.263,8.09,'timber')
                box(x,-d-.328,.578,.464,.447,1.097,'rock')
                if i+1<len(posts):
                    u=(x+posts[i+1])*.5
                    if a in (0,pi) and abs(u)<2: continue
                    window(u,-d-.333,1.345,1.437,2.726)
                    with frame(u,-d+.29,0,pi):
                        trim(0,-.065,1.345,1.437,2.726,.18,.18,'light')
                        box(0,-.11,1.305,1.977,.36,.135,'shade')
                    window(u,-d-.362,5.482,1.34,2.371)
                    for sign in (-1,1):
                        bar((u+sign*(u-x-.15),-d-.40,5.213),(u+sign*.61,-d-.4,6.88),.135,.138,'timber')
    for s in (-1,1):
        _gable(9.69*s,7.22,4.68,'blue')
        banner(s*6.65,-10.74,8.414,1.846,3.782)
        with frame(s*9.7,5):
            box(0,0,12.47,1.54,1.18,5.68,'rock')
            box(0,0,15.39,1.887,1.566,.21,'light')
            for x in (-.393,.393): cyl(x,0,15.738,.292,.66,'tile',8,.235)
    _gable(0,12.16,8.158,'slate')
    _cupola()
    # A coffered timber ceiling with a separate pitched roof above each bay.
    box(0,0,8.43,25.78,19.83,.203,'oak')
    for j in (-7,-2.33,2.33,7):
        box(0,j,8.209,25.81,.406,.52,'timber')
        for s in (-1,1):
            x=6.08*s
            box(x,j,4.155,.413,.462,8.31,'timber')
            box(x,j,.387,.622,.622,.745,'rock')
            block(x,j,.62,.62)
            for side in (-1,1): bar((x,j,6.461),(x+side*1.556,j,7.995),.263,.375,'timber')


def _wheel(y):
    beam((0,y,8.314),(0,y,5.054),.049,'iron')
    for i in range(12):
        a,b=i*tau/12,(i+1)*tau/12
        x,v=1.849*cos(a),1.849*sin(a)
        beam((x,y+v,5.1),(1.849*cos(b),y+1.849*sin(b),5.1),.098,'iron')
        if not i%3:
            beam((x,y+v,5.1),(0,y,6.738),.029,'gold',5)
        cyl(x,y+v,5.248,.079,.219,'linen',6)
        cyl(x,y+v,5.496,.057,.281,'glow',6,.003)
    lights.append((*atelier._world(0,y,4.79),1187))


def _bench_table(x):
    with frame(x,0):
        box(0,0,.882,1.594,10.39,.158,'oak')
        box(0,0,.968,.56,10.31,.029,'red')
        block(0,0,1.605,10.39)
        for side in (-1,1):
            box(1.29*side,0,.462,.427,10.13,.144,'oak')
            block(1.29*side,0,.438,10.13)
            for y in (-4.54,0,4.54):
                box(1.29*side,y,.213,.297,.323,.426,'timber')
                box(.553*side,y,.451,.189,.189,.898,'timber')
            for i in range(7):
                y=(i-3)*1.445
                cyl(side*.505,y,.981,.219,.048,'linen',10)
                cyl(side*.458,y+.467,1.081,.092,.241,'gold',8,.121)
                cyl(side*.458,y+.467,1.207,.096,.016,'timber',8)
        for y in (-3.17,0,3.17):
            cyl(0,y,1.038,.145,.105,'gold',10,.107)
            cyl(0,y,1.302,.051,.462,'linen',6)
            cyl(0,y,1.59,.047,.135,'glow',6,.005)
        lights.append((*atelier._world(0,0,3.88),851))


def _hearth():
    with frame(0,9.467):
        box(0,-.844,.128,5.623,2.46,.241,'rock')
        box(0,-.256,4.156,4.612,.988,8.317,'stone')
        arch(0,-.793,.223,3.418,2.311,.269,'iron')
        trim(0,-1.156,.223,3.418,2.311,1.03,.394,'rock')
        box(0,-1.276,3.07,5.087,1.232,.293,'timber')
        _stag(0,-.774,4.919,1.17,'pine')
        for i in range(9):
            x=(i-4)*.242
            h=.728+.279*sin(i*1.89)
            beam((x,-1.31,.314),(x,-1.286,h+.45),.179,'glow',6,0.)
        for s in (-1,1):
            beam((-1.183,-1.362+s*.184,.369),(1.183,-1.431-s*.184,.438),.145,'bark')
        block(0,-.901,5.62,2.48)
        lights.append((*atelier._world(0,-1.838,1.09),388))


def _bow(x,y,z):
    for i in range(-4,4):
        def pt(j): return (x+.266*cos(j*pi/8),y,z+.235*j)
        beam(pt(i),pt(i+1),.026 if abs(i)>1 else .041,'pine' if abs(i)>1 else 'timber',6)
    beam((x,y,z-.94),(x,y,z+.94),.008,'linen',4)


def _bowrack():
    for x in (-1.41,1.41):
        box(x,0,.978,.146,.234,1.958,'timber')
        box(x,0,.137,.376,1.049,.249,'oak')
        cyl(x,0,2.043,.136,.166,'gold',6,.016)
    for h in (.291,1.748):box(0,0,h,2.91,.222,.149,'oak')
    for i in range(5): _bow(-1.117+i*.469,-.129,1.132)
    block(0,0,2.978,1.064)


def _interior():
    # Elevated musician's box in the empty bay next to the door.
    stairs.loft(3.82, 2.22, 0, pi, 1.65, 7.27, 4.63, 3.54, 4.33)
    box(0,-.4,.028,4.68,15.13,.024,'red')
    for s in (-1,1):
        box(s*2.108,-.4,.046,.108,14.818,.014,'gold')
        _bench_table(s*8.812)
        banner(s*5.35,9.329,7.806,.94,4.875)
        with frame(s*4.22,8.884): _bowrack()
    for y in (-4.61,2.611): _wheel(y)
    _hearth()
    atelier.roof(0,0,27,20.8)
    atelier.roof(0,-11,14,2)


def _range(rng):
    for k in range(4):
        x=11+7*k
        with frame(x,12):
            # Four turf lanes and their woven straw butts.
            box(0,-10.27,-.014,3.39,22.17,.029,'gravel')
            for j in (-1,1):
                beam((j*.853,-.274,.043),(0,.189,2.93),.117,'oak')
            beam((0,.24,2.72),(0,1.47,.081),.129,'oak')
            box(0,-.24,.776,1.842,.216,.172,'timber')
            block(0,.38,2.203,2.25)
            beam((0,-.494,1.612),(0,-.185,1.612),.978,'pine',24)
            for i,m in enumerate(('linen','iron','blue','red','gold')):
                y=-.504-i*.01
                beam((0,y,1.612),(0,y+.012,1.612),.891-i*.176,m,24)
            for j in range(6):
                u,v=rng.uniform(-.429,.429),rng.uniform(-.379,.379)
                tip=(u,-.509,1.612+v)
                tail=(u+rng.uniform(-.117,.138),-1.334,1.79+v)
                beam(tip,tail,.018,'oak',5)
                beam(tail,(tail[0],-1.244,tail[2]-.029),.049,'red',4,.019)
            box(0,3.4,1.77,6.97,.39,3.56,'timber')
            block(0,3.4,7,.42)
            for i in range(14):
                a=(i-6.5)*.5
                box(a,3.158,1.72,.472,.097,3.447,'oak' if i%3 else 'pine')
            box(0,3.331,3.59,7.03,.653,.256,'slate')
    for i in range(5):
        x=7.5+i*7
        flag(x,15.47,3.697,1)
        for y in (-12.37,-7.57):
            box(x,y,1.824,.316,.316,3.652,'timber')
            box(x,y,.318,.508,.508,.65,'stone')
            block(x,y,.513,.513)
            box(x,y,3.525,.596,.457,.143,'pine')
        box(x,-9.97,3.569,.216,5.506,.191,'oak')
        if i in (0,2,4):
            with frame(x,-10): _bowrack()
        lantern(x,-12.621,2.52)
    with frame(21.5,-9.97,0,pi/2):
        for s in (-1,1):
            solid([(0,4.803),(s*3.051,3.31),(s*3.051,3.54),(0,5.063)],
                  -14.786,14.786,'slate')
            box(s*2.448,0,3.537,.216,29.631,.314,'timber')
        box(0,0,5.051,.236,29.623,.157,'copper')
    atelier.roof(21.5,-9.97,29.56,6.04)


def _trail(points,width,z):
    for (x,y),(u,v) in zip(points,points[1:]):
        box((x+u)/2,(y+v)/2,z-.019,hypot(u-x,v-y)+.062,width,.038,'gravel',atan2(v-y,u-x))
    for x,y in points[1:-1]: cyl(x,y,z-.018,width/2,.038,'gravel',14)


def _woodland(rng):
    _trail([(-40.42,26),(-31,27),(-20,32),(-13,30),(-6,26),(0,27)],3,.005)
    _trail([(0,27),(11,24),(23,27),(28,30),(40.34,33)],3,.005)
    # Open mixed-height groups interleaved with natural clearings.
    groves=[(-36,36,6,6),(-20,40,12,3),(-11,23,4,1),(10,35,4,6),(23,39,10,3),
            (34,23,3,4),(15,19,8,1),(-38,5,.5,14),(38,2,.5,14),
            (34,-31,3,9),(-6,-17,1,9),(12,-34,3,6)]
    trunks=[]
    for x,y,rx,ry in groves:
        for _ in range(22):
            u,v=x+rng.uniform(-rx,rx),y+rng.uniform(-ry,ry)
            if min((hypot(u-a,v-b) for a,b in trunks),default=99)<2.127:continue
            if abs(v+19.2)<2.63:continue
            h=min(rng.uniform(7.7,19.9),3.48*min(41-abs(u),45-abs(v),abs(u)-3))
            # Keep branches off the cottages and the leaded side windows.
            if -37.5<v<-27 and u>0 and u<18: h=min(h,3.33*(17.6-u))
            if -3<v<21 and u<-35: h=min(h,3.33*(-35.41-u))
            if h<4: continue
            trunks.append((u,v))
            landscape._fir(rng,u,v,0,h,landscape.LARCH if rng.random()<.17 else landscape.SPRUCE)
            block(u,v,.037*h,.037*h)
            for j in range(4):
                a=rng.random()*tau
                xx,yy=u+cos(a)*.814,v+sin(a)*.814
                if abs(xx)>40.42 or abs(yy)>44.37: continue
                if j==0:ball(xx,yy,.108,.367,.442,.37,'rock',7)
                landscape._meadow(rng,xx,yy,0,.83)


def _approach():
    group('March • Hunters court')
    for side in (-1,1):
        x=-22+side*3.84
        for y in (-6.36,-15.19):
            with frame(x,y):
                box(0,0,.18,.896,.896,.36,'rock')
                box(0,0,.879,.619,.619,1.113,'stone')
                box(0,0,1.47,.834,.834,.161,'light')
                cyl(0,0,1.674,.219,.24,'copper',8,.109)
                cyl(0,0,2.151,.078,.747,'iron',8)
                lantern(0,0,2.734)
                block(0,0,.888,.888)
        garden.bed(x,-10.83,0,1.117,6.47)
        garden.tree(-22+side*9.8,-7.983,0,1.378,0 if side<0 else 1)
        garden.tree(-22+side*11.28,-14.357,0,1.079,3 if side<0 else 0)
        garden.tree(21.5+side*13.36,-23.93,0,1.138,1 if side<0 else 0)
        with frame(-22+side*7.91,-13.971):
            # Split hazel stacked between two pegged uprights.
            for sign in (-1,1):
                for y in (-.664,.664):
                    box(sign*1.76,y,.908,.113,.147,1.766,'timber')
            for j in range(4):
                for t in range(8-j):
                    u=(t-(7-j)/2)*.421
                    z=.22+.386*j
                    l=.863+.087*sin(j+t)
                    beam((u,-l,z),(u,l,z),.209,'bark',9)
                    for sign in (-1,1):
                        beam((u,l*sign,z),(u,(l+.019)*sign,z),.161,'pine',9)
            block(0,0,3.677,1.918)
    # Small triangular marker stones along the range.
    for j in range(5):
        x=7.5+j*7
        for y in (-5.82,-.09,5.78):
            box(x,y,.05,.42,.596,.117,'light')
            for t in range(2):
                box(x,y+t*.18-.112,.115,.218,.069,.017,'red')


def build(manor,start):
    rng=random.Random(841)
    group('March • Foresters walk')
    box(0,0,-.031,81.99,89.99,.055,'grass')
    box(0,0,-.016,6.1,89.99,.052,'paving')
    for s in (-1,1): box(s*3.091,0,-.029,.19,89.99,.079,'shade')
    box(0,-19.2,-.017,81.98,4.6,.05,'gravel')
    box(-22,-9.99,-.016,5.43,18.121,.044,'gravel')
    box(21.5,-14.07,-.017,4.321,10.28,.042,'gravel')
    for i,x in enumerate((-30.,-15.,22.)):
        manor(start+i,x,-28.47,pi,8.,7.5)
        group('March • Foresters walk')
        box(x,-24.023,-.019,3.72,9.381,.042,'gravel')
    _woodland(rng)
    _approach()
    group('March • Longbow butts')
    _range(rng)
    group('March • Stag lodge')
    with frame(-22,9):
        _hall_skin()
        _interior()
