"""Lake merchants bow towards -Y. Playable skiffs face +Y, with water at local z=0."""
import json
from pathlib import Path

from atelier import *
from county import PLAN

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
                with frame(s*2.58,y,1.27,s*pi/2):
                    with sash(0,0,-.36,.63,.72):
                        box(0,0,0,.63,.08,.72,'glass')
                        box(0,-.06,0,.071,.06,.79,_BRASS)
                        box(0,-.06,0,.718,.06,.071,_BRASS)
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
            with frame(x,2.36,1.15,pi):
                with sash(0,0,-.345,.526,.69):
                    box(0,0,0,.526,.1,.69,'glass')
                    box(0,-.07,0,.053,.056,.72,_BRASS)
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


def _skiff(hue):
    # Flared clinker sides with a painted sheer strake and a raised wood cap.
    stations = [(-2.35,.43,.15), (-1.9,.64,.079), (-1.35,.79,.022),
                (-.99,.86,.004), (-.34,.94,0), (0,.94,0), (.69,.89,.015),
                (1.24,.77,.044), (1.81,.55,.128), (2.22,.277,.216), (2.49,.037,.30)]
    _canoe(stations, [
        (.32,-.38,None), (.73,-.11,'timber'), (.845,.057,'oak'),
        (.868,.066,'timber'), (.91,.19,'oak'), (.933,.199,'timber'),
        (.958,.313,'oak'), (.974,.327,'gold'), (.99,.435,hue),
        (1,.448,'gold'), (1,.49,'timber'), (.905,.49,'pine'),
        (.905,.443,'timber'), (.835,.205,'oak'), (.68,.027,'timber')])

    for side in (-1,1):
        # Knees join the floorboards to the inside of the gunwale.
        for y,r,sheer in stations[1:-1]:
            beam((side*r*.624,y,sheer+.026),(side*r*.916,y,sheer+.462),.038,'pine',5)
            cyl(side*r*.948,y,sheer+.49,.018,.009,'gold',6)
        # Paired thole pins straddle the moving oar's leather sleeve.
        x = side*.92
        box(side*.868,-.34,.495,.137,.25,.042,'timber')
        for y in (-.404,-.276):
            cyl(x,y,.571,.016,.148,'gold',8)
            cyl(x,y,.513,.026,.028,'gold',8)
        # A cleat at each stern quarter.
        x = side*.478
        cyl(x,-2.19,.646,.032,.11,'timber',8)
        beam((x,-2.29,.704),(x,-2.09,.704),.024,'gold',8)

    # The middle thwart is the animation anchor. Leave the footwell clear aft.
    for y,width,top in [(-1.76,1.26,.47), (0,1.74,.42), (1.26,1.41,.465)]:
        box(0,y,top-.044,width,.335,.06,'timber')
        for side in (-1,1):
            box(0,y+side*.08,top-.021,width,.155,.042,'pine')
            for end in (-1,1):
                cyl(end*(width*.5-.1),y+side*.078,top,.014,.006,'gold',6)
            bar((side*width*.268,y,.055),(side*width*.428,y,top-.047),.062,.088,'oak')

    # Short brass-capped stem and a coiled painter on the forward seat.
    beam((0,2.39,.23),(0,2.49,.863),.059,'timber',8)
    cyl(0,2.49,.866,.06,.052,'gold',8,.041)
    _cord((0,2.465,.777),(.21,1.35,.506),.115,.018,'pine')
    def coil(k):
        t = k*tau/12
        r = .165-k*.0032
        return (.21+r*cos(t),1.26+.76*r*sin(t),.483)
    for i in range(34):
        beam(coil(i),coil(i+1),.016,'pine',5)


def _oar(side,hue):
    # Blade and grip rotate together around the lock at local x=0.
    def shaft(start,end,r,material,tip=None):
        beam((side*start,0,0),(side*end,0,0),r,material,8,tip)

    shaft(-.85,-.675,.021,'timber')
    shaft(-.675,1.38,.028,'pine',.036)
    shaft(-.084,.084,.037,'timber')
    for x in (-.084,.084):
        shaft(x-.01,x+.01,.039,'gold')
    contour = [(1.17,.019),(1.34,.068),(1.83,.113),(1.95,.089)]
    blade = [(side*x,z) for x,z in contour] + [(side*x,-z) for x,z in reversed(contour)]
    solid(blade,-.019,.019,'pine')
    for x,h,trim,material in [(1.73,.098,.026,hue),(1.8,.105,.009,'gold')]:
        box(side*x,0,0,trim,.044,h*2,material)


def _launch(i,x,y,a):
    # Art is in physical metres to match hands, seats and rowlocks. Undo the
    # horizontal plan enlargement applied to all meshes by object_from_faces.
    def pivot(name,u,v,z):
        parts[name][:] = [
            (m, [(px/PLAN,py/PLAN,pz) for px,py,pz in points])
            for m,points in parts[name]]
        pivots[name] = (x+(u*cos(a)-v*sin(a))/PLAN,
                        y+(u*sin(a)+v*cos(a))/PLAN,-4.5+z,a,0)

    hue = (_GREEN,_WINE,'navy')[i%3]
    name = f'Skiff_{i}_Hull'
    group(name)
    _skiff(hue)
    pivot(name,0,0,0)
    for side,label in [(-1,'L'),(1,'R')]:
        name = f'Skiff_{i}_{label}'
        group(name)
        _oar(side,hue)
        pivot(name,side*.92,-.34,.57)


def build():
    for name,x,y,a,hue,twist in [
            ('Vesper',66,29,.193,_GREEN,.16),
            ('Corinne',-62,53,-.302,_WINE,-.15)]:
        group('Lake traders / '+name)
        with frame(x,y,-4.5,a):
            _merchant(hue,twist)
    # The client's yaw is clockwise from north, Blender's angle is CCW.
    skiffs = json.loads(Path(__file__).with_name('skiffs.json').read_text())
    for i,(x,y,yaw) in enumerate(skiffs):
        _launch(i,x,y,-yaw)
