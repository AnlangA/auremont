"""Harvest time on the outer meadows of Abbey Vale."""
from atelier import *

# Colours are shared by all the swathes to keep the number of submeshes small.
_STRAW = ('#996334', '#b6883f', '#cb9a47', '#e5b95d', '#f2d894')
_GRASS = ('#566531', '#839240', '#a8a755', '#b9b362', '#718438')
_FERN = ('#395633', '#67873e', '#7c9b48')
_FLOWER = '#df6175'  # RGBA spray mapped by build.py
_RICKS = (
    (32.15, -86.27, 1.11),
    (-38.8, -86.13, .97),
    (40.48, -129.44, .84),
)
_STOOKS = (
    (-31.6, -128.55, .3),
    (-26.8, -85.87, -.25),
    (26.45, -141.48, -.28),
    (39.71, -90.17, .61),
    (-39.84, -140.16, -.16),
)


def _rick(rng, x, y, size):
    """A hand-combed hayrick built around a pole, with tied thatching ropes."""
    pick = rng.choice
    with frame(x, y, 0, rng.uniform(0, tau)):
        block(0, 0, 2.31*size, 2.31*size)
        block(0, 0, 2.31*size, 2.31*size, pi/4)
        cyl(0, 0, 1.66*size, .063, 3.4*size, 'bark', 8, .046)
        profile = ((1.12, -.04), (1.29, .26), (1.34, 1.06),
                   (1.21, 1.64), (.98, 2.15), (.52, 2.78), (.125, 3.12))
        count = 27
        for j,(r,h) in enumerate(profile):
            ring = []
            for i in range(count):
                a = tau*i/count
                rr = r*(1+.019*sin(4*a)+rng.uniform(-.018,.018))
                ring.append((size*rr*cos(a),size*rr*sin(a),size*(h+.025*cos(5*a))))
            if j:
                for i,p in enumerate(ring):
                    face([prior[i-1],prior[i],p,ring[i-1]],pick(_STRAW[1:4]))
            prior = ring
        face(ring, _STRAW[1])
        # Individual straws curl down the flanks and splay at the eaves.
        for j, ((lo,z0),(hi,z1)) in enumerate(zip(profile,profile[1:])):
            for i in range(round(146*lo)):
                a = rng.uniform(0,tau)
                t = rng.random()
                r = lo*(1-t)+hi*t+.041
                z = z0*(1-t)+z1*t
                length = min(z+.016,rng.uniform(.16,.45))
                if length < .025:
                    continue
                end = a + rng.uniform(-.064,.064)
                radius = r+(lo-hi)*length/(z1-z0)+rng.uniform(.04,.18)
                w = rng.uniform(.006,.021)
                face([(size*r*cos(a)-w*sin(a),size*r*sin(a)+w*cos(a),size*z),
                      (size*r*cos(a)+w*sin(a),size*r*sin(a)-w*cos(a),size*z),
                      (size*radius*cos(end),size*radius*sin(end),size*(z-length))],
                     pick(_STRAW[1:]) if j else pick(_STRAW[:3]))
        for i in range(6):
            a = i*tau/6
            p = (.03*cos(a), .03*sin(a), 3.22*size)
            for r,h in reversed(profile):
                q = (size*(r+.106)*cos(a),size*(r+.106)*sin(a),size*h)
                beam(p,q,.019,'timber',5)
                p=q
        for z in (3.18,3.24):
            cyl(0,0,size*z,.078,.046,'oak',8)


def _sheaf(rng, height):
    """Bundled grain, cinched at its waist, with separate bright seed heads."""
    with frame(0,0,0,rng.uniform(0,tau)):
        for i in range(33):
            a=i*2.39996
            r=.25*sqrt((i+1)/33)
            x,y=r*cos(a),r*sin(a)
            z=height*rng.uniform(.79,1.12)
            w=rng.uniform(.019,.039)
            stem = rng.choice(_STRAW[1:4])
            for f,h,u,k in ((1.,-.015,.42,.4*height),(.42,.4*height,.86,z)):
                face([(x*f-w*sin(a),y*f+w*cos(a),h),
                      (x*f+w*sin(a),y*f-w*cos(a),h),
                      (x*u+w*sin(a),y*u-w*cos(a),k),
                      (x*u-w*sin(a),y*u+w*cos(a),k)],stem)
            face([(.86*x,.86*y,z-.082),
                  (x*.92-.025*sin(a),y*.92+.025*cos(a),z+.006),
                  (x*1.07,y*1.07,z+.135),
                  (x*.92+.025*sin(a),y*.92-.025*cos(a),z+.006)],rng.choice(_STRAW[3:]))
        cyl(0,0,height*.2,.222,height*.4,_STRAW[1],8,.085)
        cyl(0,0,height*.60,.085,height*.40,_STRAW[2],8,.166)
        for dz in (-.018,.018):
            cyl(0,0,height*.4+dz,.149,.027,'timber',9)


def _windrow(rng,x,y,a):
    with frame(x,y,0,a):
        block(0,0,1.66,.87)
        for xx,yy in ((-.54,.156),(0,.201),(.51,.147),(-.29,-.185),(.253,-.206)):
            with frame(xx,yy):
                _sheaf(rng,rng.uniform(.81,1.08))


def _tuft(rng,x,y,h):
    """A fan of blades with their tips following the same prevailing breeze."""
    col=rng.choice(_GRASS)
    for i in range(5):
        a=2.4*i+rng.uniform(-.68,.68)
        u,v=cos(a),sin(a)
        t=h*rng.uniform(.64,1.3)
        k=t*rng.uniform(.3,.86)
        px=x+k*.16*u
        py=y+k*.16*v
        w=rng.uniform(.014,.028)
        face([(px-v*w,py+u*w,-.014),(px+v*w,py-u*w,-.014),
              (x+u*k+.18*h,y+v*k,t)],col if i%2 else rng.choice(_GRASS))


def _fern(rng,x,y,s):
    """Pinnae attach in opposite pairs along each arching frond."""
    start=rng.uniform(0,tau)
    for i in range(7):
        a=start+2.39996*i
        r=s*rng.uniform(.44,.78)
        u,v=cos(a),sin(a)
        height=.85*s-r*.58
        def point(t,b=0):
            return (x+r*t*u-v*b,y+r*t*v+u*b,height*(1.9*t-t*t)-.20*r*t**3-.013)
        for j in range(7):
            t=j/7
            face([point(t,.007),point(t,-.007),point(t+1/7,-.005),
                  point(t+1/7,.005)],_FERN[0])
            if j:
                for sign in (-1,1):
                    w=r*(.23-.17*t)*sign
                    face([point(t-.068),point(t+.044),point(t+.13,w*.71),
                          point(t+.16,w)],_FERN[1 if i%2 else 2])


def _drift(rng,x,y):
    """Wildflower patches with varied pitch, width and light-facing orientation."""
    for j in range(3):
        a = j*2.0944+rng.uniform(-.18,.18)
        u,v=cos(a),sin(a)
        width=rng.uniform(.18,.37)
        lift=rng.uniform(.19,.51)
        d=rng.uniform(.12,.33)
        face([(x-v*width,y+u*width,-.013),(x+v*width,y-u*width,-.013),
              (x+v*width+u*d,y-u*width+v*d,lift),
              (x-v*width+u*d,y+u*width+v*d,lift)],_FLOWER)


def _bloom(rng,x,y,species):
    """Individual poppies, cornflowers and oxeye daisies among the smaller sprays."""
    color,count,center=(('#cd3929',5,'timber'),('#667ebf',7,'navy'),('linen',10,_STRAW[3]))[species]
    r=rng.uniform(.052,.077)
    h=rng.uniform(.32,.58)
    a=rng.uniform(0,tau)
    with frame(x,y,0,a):
        for i in range(2):
            with frame(0,0,0,i*pi/2):
                face([(-.004,0,-.012),(.004,0,-.012),(.003,0,h),(-.003,0,h)],_FERN[1])
        for sign in (-1,1):
            z=h*(.4+.1*sign)
            face([(0,0,z),(.063*sign,-.014,z+.04),(.098*sign,0,z+.09),
                  (.069*sign,.014,z+.049)],_FERN[1])
        core=[]
        for i in range(count):
            u=tau*i/count
            w=pi/count
            def at(angle,t,z):
                return (r*t*cos(angle),r*t*sin(angle),h+r*(z+.3*t*cos(angle)))
            p=at(u-w,.31,.06)
            q=at(u+w,.31,.06)
            core.append(p)
            lift=rng.uniform(.34,.6) if species==0 else rng.uniform(.0,.22)
            face([p,at(u-w,.84,lift+.05),at(u,1.,lift),
                  at(u+w,.88,lift+.09),q],color)
        face(core,center)


def _open(x,y):
    a=abs(x)
    if not (22.46<a<42.54 and -146.45<y<-78.54):
        return False
    if abs(y+101)<4.26:
        return False
    if x<0 and abs(y+118)<9.1:
        return False
    if x>0 and (hypot(x-30,y+117)<8.96 or (x<29 and abs(y+118)<3.55)):
        return False
    for row in (-94,-139):
        if row-1.19<y<row+4.58 and (abs(a-26)<3.92 or abs(a-34)<3.92):
            return False
    if any(hypot(x-u,y-v)<1.43*r for u,v,r in _RICKS):
        return False
    return not any(hypot(x-u,y-v)<.8 for u,v,_ in _STOOKS)


def build():
    rng=random.Random(4951)
    group('Abbey Vale • Hay harvest')
    for args in _RICKS:
        _rick(rng,*args)
    for args in _STOOKS:
        _windrow(rng,*args)
    for side, name in ((-1,'Saint Aurelia'),(1,'The cider orchard')):
        group('Abbey Vale • '+name+' meadows')
        sites=[]
        while len(sites)<96:
            x=side*rng.uniform(22.5,42.5)
            y=rng.uniform(-146.4,-78.6)
            if _open(x,y):
                sites.append((x,y))
        for i,(x,y) in enumerate(sites):
            if i<15:
                _fern(rng,x,y,rng.uniform(.54,.77))
            for j in range(17):
                u=x+rng.gauss(0,.89)
                v=y+rng.gauss(0,.52)
                if not _open(u,v):
                    continue
                _tuft(rng,u,v,rng.uniform(.109,.31))
                if i%3==1 and j%2==0:
                    _drift(rng,u,v)
    group('Abbey Vale • Cornflowers and poppies')
    for side in (-1,1):
        for _ in range(28):
            x=side*rng.uniform(22.7,42.2)
            y=rng.uniform(-146.1,-79.)
            species=rng.randrange(3)
            if _open(x,y):
                for j in range(6):
                    u,v=x+rng.uniform(-.39,.39),y+rng.uniform(-.39,.39)
                    if _open(u,v):
                        _bloom(rng,u,v,species)
