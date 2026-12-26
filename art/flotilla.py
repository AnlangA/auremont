"""Lake merchants. A vessel's centreline is Y, bow forward at -Y, local z=0 is water."""
from atelier import *

_TAR = '#473727'
_HEMP = '#9c7951'
_BRASS = '#ce9647'
_SALT = '#c9b693'
_GREEN = '#155357'
_WINE = '#823240'
_FOAM = '#94c9c2'


def _cord(p,q,sag=.10,r=.019,mat=_HEMP,n=5):
    last=p
    for i in range(1,n+1):
        t=i/n
        x,y,z=(a*(1-t)+t*b for a,b in zip(p,q))
        pt=(x,y,z-sag*4*t*(1-t))
        beam(last,pt,r,mat,4)
        last=pt


def _canoe(stations, strakes):
    """Strakes are (beam multiplier, height above lake, surface below)."""
    old=None
    for w,z,material in strakes:
        contour=[(s*radius*w,y,sheer+z) for s in (1,-1)
                 for y,radius,sheer in (stations if s==1 else stations[::-1])]
        if old:
            for i in range(len(contour)):
                face([old[i-1],old[i],contour[i],contour[i-1]],material)
        else:
            face(contour[::-1], 'timber')
        old=contour
    for i in range(1,len(stations)):
        face([contour[i-1],contour[i],contour[-i-1],contour[-i]],'floor')
    return contour


def _barrel(x,y,z,r=.35):
    with frame(x,y,z):
        cyl(0,0,.29,r*.89,.58,'oak',10,r)
        cyl(0,0,.87,r,.58,'oak',10,r*.89)
        for k in [.09,.39,.77,1.07]:
            cyl(0,0,k,r*(1.03-.18*abs(k-.58)),.066,'iron',10)
        cyl(0,0,1.16,r*.79,.027,'pine',10)


def _yardsail(z,half,drop,hue,twist,main=True):
    """Strip-built canvas with rolled hems, bolt ropes and an inlaid sunburst."""
    def yard(t):
        return (half*t,-.37+.32*t, z+.16*t)
    def surface(t,f):
        x,y,h=yard(t)
        belly=sin(f*pi)*(.76-.32*t*t)
        scallop=(1-cos(t*7*pi))*.036*sin(f*pi)
        return (x*(1-.123*f)+twist*f,y-f*.58-belly*drop*.245-scallop,
                h-drop*f+.45*f*(1-t*t)-.08*sin(4*t*pi)*f*f)
    beam(yard(-1.085),yard(1.085),.091,'timber',8)
    for s in (-1,1):
        beam(yard(.99*s),yard(1.045*s),.11,_BRASS,8)
        beam((0,0,z+1.24),yard(.86*s),.032,_TAR,5)
        _cord(yard(s), (2.13*s,6.31,4.71),.46,.022)
        _cord(surface(s,1), (3.23*s,1.68,3.11), .24,.032)
    for k in range(15):
        t=(k-7)/7
        beam(yard(t-.007),yard(t+.007),.112,_SALT,6)
    # Use hull colours along the stitched selvage. The central emblem is
    # constructed from actual cloth panels to follow the loaded canvas.
    us=sorted(set([-1,-.97,-.91,.91,.97,1]+[i/14 for i in range(-12,13)]))
    vs=[0,.025,.063]+[i/21 for i in range(2,20)]+[.92,.963,1]
    for i,(u,b) in enumerate(zip(us,us[1:])):
        for j,(v,d) in enumerate(zip(vs,vs[1:])):
            x,y=(u+b)*.5,(v+d-1)*.86
            m='linen' if i%4<2 else '#f4e2c3'
            if abs(x)>.91 or abs(y)>.72: m=hue
            if abs(x)>.967 or abs(y)>.807: m=_BRASS
            if not main and abs(x)<.9 and abs(y)<.72 and i%4<2:m=hue
            if main and abs(x)+abs(y)<.69 and (min(abs(x),abs(y))<.11 or abs(abs(x)-abs(y))<.064):
                m=hue
            if main and hypot(x,y)<.19:m=_BRASS
            if main and abs(hypot(x,y)-.423)<.033:m=hue
            face([surface(u,v),surface(u,d),surface(b,d),surface(b,v)],m)
    for u in [-1,-.7,-.42,0,.42,.7,1]:
        for k in range(10):
            beam(surface(u,k/10),surface(u,(k+1)/10),.021 if abs(u)==1 else .009,
                 _HEMP if abs(u)==1 else _SALT,4)
    for k in range(16):
        beam(surface(k/8-1,1),surface((k+1)/8-1,1),.026,_HEMP,5)


def _stern(hue):
    # Flat upper floor carried by timber knees, deckhouse below.
    with frame(0,6.95,3.02):
        box(0,0,.985,4.86,4.48,2.09,'timber')
        box(0,0,2.02,5.56,4.75,.24,'floor')
        box(0,0,2.17,5.64,4.88,.08,_BRASS)
        for s in (-1,1):
            for j in range(5):
                y=-1.87+.92*j
                beam((s*2.18,y,.19),(s*2.72,y,1.98),.109,'timber',6)
                box(s*2.47,y,1.23,.18,.74,.94,hue)
                box(s*2.58,y,1.27,.08,.63,.72,'glass')
                box(s*2.64,y,1.27,.06,.071,.79,_BRASS)
                box(s*2.64,y,1.27,.06,.718,.071,_BRASS)
            box(s*2.61,0,.79,.14,4.57,.11,'oak')
            box(s*2.74,0,2.54,.12,4.78,.74,hue)
            box(s*2.74,0,2.99,.18,4.85,.17,'timber')
            box(s*2.74,0,2.92,.16,4.87,.06,'gold')
            for j in range(9):
                box(s*2.81,-2.37+.59*j,2.55,.09,.072,.71,_BRASS)
            lantern(s*2.72,2.41,3.33)
            box(s*1.67,-2.33,2.54,2.06,.12,.76,hue)
            box(s*1.67,-2.33,2.97,2.17,.19,.12,'oak')
        box(0,2.39,2.57,5.49,.14,.7,hue)
        box(0,2.39,2.98,5.65,.25,.16,'oak')
        for j in range(7):
            x=(j-3)*.73
            box(x,2.27,1.15,.62,.12,.8,_BRASS)
            box(x,2.36,1.15,.526,.1,.69,'glass')
            box(x,2.43,1.15,.053,.056,.72,_BRASS)
            box(x,2.41,2.54,.087,.12,.79,_BRASS)
        for j in range(10):
            box(0,-4.53+j*.243,.12+j*.22,1.35,.29,.11,'oak')
        for s in (-1,1):
            beam((s*.66,-4.6,.02),(s*.66,-2.32,2.15),.083,'timber',6)
        # Gilded tiller, rudder and wheel.
        beam((0,2.71,-3.45),(0,2.29,1.7),.21,'timber',8)
        box(0,2.93,-2.49,.25,1.06,2.9,'oak')
        box(0,1.35,2.73,.21,.27,1.09,'timber')
        beam((0,1,3.2),(0,1.54,3.2),.104,'gold')
        for k in range(10):
            a,b=tau*k/10,tau*(k+1)/10
            beam((0,1.14,3.2),(.6*cos(a),1.14,3.2+.6*sin(a)),.036,'oak')
            beam((.45*cos(a),1.14,3.2+.45*sin(a)),(.45*cos(b),1.14,3.2+.45*sin(b)),.045,_BRASS)


def _merchant(hue,twist):
    # Broad-beamed clinker trader with reinforced wales and high sheer at the ends.
    stations=[(-10.62,.115,1.04),(-9.66,1.16,.79),(-8.27,2.15,.51),
              (-6.64,2.96,.28),(-4.43,3.44,.15),(-2.25,3.68,.061),
              (0,3.75,.04),(2.45,3.64,.075),(4.71,3.47,.213),
              (6.11,3.18,.31),(7.93,2.73,.486),(9.18,2.18,.71)]
    contour=_canoe(stations,[(.34,-2.11,None),(.65,-1.09,'timber'),
                (.86,-.15,'oak'),(.91,.06,'timber'),(.94,.42,'timber'),(.958,.495,_BRASS),
                (.97,.84,'oak'),(.98,.92,'timber'),(.99,1.14,'oak'),(1.,1.23,'timber'),
                (1.,1.35,'timber'),(.992,1.52,_BRASS),(.988,2.01,hue),(.99,2.11,_BRASS),
                (.976,2.17,'timber'),(.956,2.51,'oak'),(.947,2.61,'timber'),(.93,2.74,'oak')])
    for i,p in enumerate(contour):
        q=contour[i-1]
        if max(q[1],p[1])>5.2:continue
        for h,r,m in ((.13,.087,'timber'),(.48,.05,hue),(.83,.077,'oak')):
            beam((*p[:2],p[2]+h),(*q[:2],q[2]+h),r,m,6)
        for k in range(max(1,round(dist(p,q)/.74))):
            t=k/max(1,round(dist(p,q)/.74))
            x,y,z=[a*(1-t)+b*t for a,b in zip(p,q)]
            cyl(x,y,z+.43,.058,.9,'timber',6)
            cyl(x,y,z+.883,.071,.083,'gold',6)
            if y> -8.3:
                x*=1.069
                s=copysign(1,x)
                beam((x,y,z-.97),(x+.057*s,y,z-.97),.128,_BRASS,8)
                beam((x+.057*s,y,z-.97),(x+.083*s,y,z-.97),.084,'iron',8)
    for s in (-1,1):
        for j in range(4):
            _barrel(s*(2.18+.34*(j%2)),1.18+j*.78,2.85)
        for j in range(3):
            box(1.65*s,-3.14-j*.82,3.22,.98,.78,.75,'oak')
            for k in (-1,1):
                box(1.65*s+k*.31,-3.14-j*.82,3.22,.065,.81,.78,'iron')
        lantern(s*2.09,-8.18,4.45)
        cyl(s*2.09,-8.18,3.91,.072,1.1,'timber',6)
    _stern(hue)
    # Raised bow knees and sprit.
    beam((0,-9.43,-.33),(0,-10.99,4.54),.207,'timber',8)
    beam((0,-7.16,3.04),(0,-13.86,5.89),.157,'oak',8,.091)
    _cord((0,-10.01,.83),(0,-13.73,5.82),.17,.052,_TAR)
    for j in range(6):
        t=-10.86-j*.48
        z=3.04+(-7.16-t)*.4254
        beam((0,t,z),(0,t-.11,z+.047),.148,_HEMP,8)
    # Mast, fighting top, halyards, fore and back stays.
    cyl(0,0,10.96,.262,16.56,'oak',12,.124)
    for h in [3.31,4.08,8.26,10.36,12.9,14.2,17.03,18.93]:
        cyl(0,0,h,.294-.0077*h,.173,'iron',10)
    cyl(0,0,14.39,.43,.838,'timber',12,.866)
    cyl(0,0,14.79,.915,.115,_BRASS,12)
    cyl(0,0,15.14,.836,.656,hue,12,.949)
    cyl(0,0,15.48,.986,.087,'gold',12)
    for j in range(12):
        a=j*tau/12
        beam((.84*cos(a),.84*sin(a),14.81),(.96*cos(a),.96*sin(a),15.49),.037,'timber',4)
    for s in (-1,1):
        top=(.14*s,.18,14.17)
        for j in range(5):
            foot=(3.537*s,.11+.86*j,2.88)
            beam(foot,top,.034,_TAR,5)
            ball(*foot,.137,.139,.182,'oak',6)
        for j in range(1,26):
            t=j*.035
            x=s*(3.537*(1-t)+.14*t)
            z=2.88+(14.17-2.88)*t
            beam((x,.11+.07*t,z),(x,3.55-3.37*t,z),.019,_HEMP,4)
        _cord((0,.17,18.56),(2.45*s,9.08,5.53),.4,.033,_TAR)
        _cord((0,.17,15.49),(s*2.19,8.55,5.35),.29,.029)
    for z,y,h in [(18.9,-13.74,5.82),(14.66,-10.61,4.19)]:
        _cord((0,0,z),(0,y,h),.25,.043,_TAR,8)
    _yardsail(13.52,3.6,7.84,hue,twist)
    _yardsail(18.23,2.57,2.47,hue,twist*.44,False)
    flag(0,0,19.18,.95)
    # Loose lace of foam following the waterline.
    for s in (-1,1):
        for j in range(1,len(stations)):
            a,r,_=stations[j-1]
            b,t,_=stations[j]
            out=.14+.16*sin(j*.83)**2
            face([(s*(r*.91+.036),a,.017),(s*(r*.91+out),a,.017),
                  (s*(t*.91+out*.91),b,.017),(s*(t*.91+.032),b,.017)],_FOAM)


def _skiff(ix):
    hue=(_GREEN,_WINE,'navy')[ix%3]
    stations=[(-2.79,.041,.249),(-2.16,.568,.128),(-1.17,.859,.035),
              (0,.949,0),(1.42,.848,.064),(2.34,.661,.091),(2.61,.571,.18)]
    _canoe(stations,[(.42,-.43,None),(.72,-.12,'timber'),(.91,.18,'oak'),
           (.95,.22,'timber'),(.994,.43,hue),(1,.49,'pine'),(.927,.495,'timber'),
           (.81,.13,'oak'),(.62,.046,'timber')])
    for y,w in [(-1.65,1.18),(-.52,1.65),(.68,1.65),(1.67,1.4)]:
        box(0,y,.371,w,.286,.082,'pine')
        box(0,y,.229,w*.73,.136,.262,'timber')
    for s in (-1,1):
        beam((s*.39,-1.72,.509),(s*.787,1.93,.557),.044,'pine',6)
        bar((s*.787,1.93,.557),(s*.863,2.57,.563),.147,.067,'oak')
        beam((s*.23,-2.54,.54),(s*.071,-2.85,.94),.062,'timber')
    if ix%2==0:
        box(0,.069,.52,.58,.613,.611,'oak')
        for s in (-1,1):
            box(s*.182,.069,.52,.039,.634,.639,'iron')
    else:
        for i in range(2):ball(.158*(2*i-1),1.07,.394,.233,.287,.261,_SALT,8)
    if ix in (0,3):
        cyl(0,-.548,2.3,.066,4.38,'oak',8,.047)
        beam((0,-.55,4.35),(.9,1.85,1.16),.042,'timber',6)
        face([(0,-.62,4.31),(0,-.62,1.11),(.89,1.84,1.15)],'linen')
        face([(0,-.62,1.11),(0,-.62,.958),(.95,1.96,1.012),(.89,1.84,1.15)],hue)
        _cord((0,-.55,4.39),(0,-2.74,.84),.11,.018)


def build():
    for name,x,y,a,hue,twist in [
            ('Vesper',66,29,.193,_GREEN,.16),
            ('Corinne',-62,53,-.302,_WINE,-.15)]:
        group('Lake traders / '+name)
        with frame(x,y,-4.5,a):
            _merchant(hue,twist)
    for i,(x,y,a) in enumerate([(65,-25,-.386),(-62,-32,.58),
            (-69,-45,-.38),(59,-51,.83),(-56,-71,-.49),
            (69,-77,1.14),(-67,-84,-.79)]):
        group('Channel skiff / %d'%(i+1))
        with frame(x,y,-4.5,a):
            _skiff(i)
