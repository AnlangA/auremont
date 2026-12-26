"""Courtyard trees, parterres, the lily fountain and market barrows."""
from atelier import *

_rng = random.Random(1729)
_tau = 2 * pi
_gold_angle = pi * (3 - sqrt(5))
_lilies = ('#356539', '#578b42', '#447e57', '#599143')
_oak, _amber, _maple, _cypress, _flowers = '#50723b', '#ca8524', '#ba4920', '#224831', '#df6175'
_bark = 'bark' if 'bark' in palette else '#62452d'


def _spray(origin, yaw, pitch, roll, width, height, species):
    """Individual sprays grow from the tip of a twig. Their faces tilt toward the light."""
    ca, sa = cos(yaw), sin(yaw)
    cp, sp = cos(pitch), sin(pitch)
    cr, sr = cos(roll), sin(roll)
    vec = (ca*cp, sa*cp, sp)
    axis = (sa*cr-ca*sp*sr, -ca*cr-sa*sp*sr, cp*sr)
    face([tuple(o+h*height*t+.5*w*width*u for o,t,u in zip(origin,vec,axis))
          for w,h in ((-1,0),(1,0),(1,1),(-1,1))], species)


def _shoot(start, angle, run, rise):
    x,y,z=start
    return x+run*cos(angle),y+run*sin(angle),z+rise


def _limb(path, radii, n):
    """Loft the woody limb along a slightly bent centreline without interior caps."""
    p,q=path[0],path[-1]
    a=atan2(q[1]-p[1],q[0]-p[0])
    e=atan2(q[2]-p[2],hypot(q[0]-p[0],q[1]-p[1]))
    dirs=[]
    for i in range(n):
        ca,sa=cos(i*_tau/n),sin(i*_tau/n)
        dirs.append((-ca*sin(a)-sa*cos(a)*sin(e),ca*cos(a)-sa*sin(a)*sin(e),sa*cos(e)))
    for j,(point,r) in enumerate(zip(path,radii)):
        ring=[tuple(x+r*d for x,d in zip(point,vec)) for vec in dirs]
        if j:
            _strip(last,ring,_bark)
        last=ring


def _spire_tree(s, rng):
    tilt=rng.uniform(-.095,.095)
    points=[(s*tilt*i/17,s*.042*sin(i/3),s*((6.21*i/17)-.03)) for i in range(18)]
    _limb(points,[s*(.163-.151*i/17) for i in range(18)],9)
    for i in range(74):
        t=i/74
        a=i*_gold_angle+rng.uniform(-.38,.38)
        level=1.06+4.68*t
        root=(s*tilt*level/6,s*.042*sin(level*.93),s*level)
        radius=s*(.42+.081*sin(pi*t)-.35*t**2)*rng.uniform(.72,1.28)
        elbow=_shoot(root,a,radius*.66,.07*s)
        tip=_shoot(elbow,a+.31,radius*.34,rng.uniform(.19,.42)*s)
        _limb([root,elbow,tip],[.036*s,.022*s,.009*s],4)
        for j in range(4):
            length=rng.uniform(.75,1.19)*s*(1-.43*t*t)
            _spray((tip,elbow,tip,root)[j],a+rng.uniform(-1.57,1.57),
                   rng.uniform(.96,1.58),rng.uniform(-1.53,1.53),
                   length*rng.uniform(.53,.86),length,_cypress)


def tree(x, y, z, s=1, kind=0):
    """Broadleaf crowns grow on secondary boughs. Cypress sprays follow the trunk."""
    # Local seed keeps unrelated plants and market wagons stable when density changes.
    rng=random.Random(_rng.getrandbits(48))
    rand=rng.uniform
    with frame(x,y,z,rand(0,_tau)):
        block(0,0,.54*s,.54*s)
        for i in range(7):
            a=i*_tau/7
            base=(0,0,.32*s)
            knee=_shoot(base,a,rand(.17,.31)*s,-.21*s)
            _limb([base,knee,_shoot(knee,a+.33,rand(.2,.43)*s,-.17*s)],
                  [.123*s,.084*s,.036*s],5)
        if kind==2:
            _spire_tree(s,rng)
            return
        species=(_amber,_oak,None,_maple)[kind]
        spine=[(0,0,-.05*s),(.012*s,0,.28*s),(-.021*s,.047*s,.74*s),(.059*s,.021*s,1.25*s)]
        spread=rand(.95,1.12)
        for j in range(13):
            spine.append(_shoot(spine[-1],rand(0,_tau),rand(.018,.135)*s,rand(.209,.291)*s))
        _limb(spine,[.314*s,.234*s,.195*s,.169*s]+[s*(.157-.011*j) for j in range(13)],10)
        for j in range(13):
            t=j/12
            a=j*_gold_angle+rand(-.38,.38)
            root=spine[4+j]
            radius=(1.19-.94*t**2+.14*sin(t*pi))*s*rand(.82,1.19)*spread
            height=s*(.93+.31*t)*rand(.76,1.22)
            mid=_shoot(root,a+rand(-.26,.26),radius*.38,height*.43)
            elbow=_shoot(mid,a+rand(-.29,.29),radius*.37,height*.14)
            tip=_shoot(elbow,a+rand(-.51,.51),radius*.25,height*.43)
            r=s*(.106-.065*t)
            _limb([root,mid,elbow,tip],[r,r*.74,r*.48,r*.27],6)
            for k,branch in enumerate((mid,elbow,elbow,tip)):
                direction=a+(-1 if k%2 else 1)*rand(.36,1.31)
                e=rand(-.26,.83)+.35*t
                extent=s*rand(.48,.78)*(1-.44*t**3)
                u=_shoot(branch,direction,.46*extent*cos(e),.46*extent*sin(e))
                v=_shoot(u,direction+.28,.54*extent*cos(e),.54*extent*sin(e)+s*.115)
                _limb([branch,u,v],[.036*s,.022*s,.011*s],5)
                _spray(u,direction,rand(.32,1.27),rand(-1.31,1.31),.76*s,.83*s,species)
                _spray(branch,direction+rand(-1.7,1.7),rand(.0,1.32),rand(-1.51,1.51),.73*s,.86*s,species)
                for side in (-1,1):
                    b=direction+side*rand(.14,1.42)
                    end=_shoot(v,b,rand(.105,.34)*s,rand(-.063,.237)*s)
                    _limb([v,end],[.012*s,.005*s],4)
                    for k2 in range(3):
                        extra=rand(-.31,.31) if k2 else rand(-.96,.9)
                        angle=b+(k2-1)*.88+extra
                        length=s*rand(.67,1.04)
                        pitch=rand(-.38,1.07)+.18*t
                        _spray(end,angle,pitch,rand(-1.31,1.31),length*rand(.76,1.16),length,species)


def _rosette(x, y, z, r, color):
    """Five folded petals around a small golden centre."""
    a0 = _rng.uniform(0, _tau)
    points = []
    for i in range(5):
        a = a0 + _tau*i/5
        p = (x+.31*r*cos(a), y+.31*r*sin(a), z+.22*r)
        points.append(p)
        q = (x+.31*r*cos(a+_tau/5), y+.31*r*sin(a+_tau/5), z+.22*r)
        face([p, (x+r*cos(a+.17), y+r*sin(a+.17), z+.65*r),
              (x+r*cos(a+1.06), y+r*sin(a+1.06), z+.65*r), q], color)
    face(points, '#ffc458')


def bed(x, y, z, w, d):
    """Stepped borders and a parterre of alternating groups of flowers."""
    with frame(x, y, z, 0 if w >= d else pi/2):
        w, d = max(w, d), min(w, d)
        block(0, 0, w, d)
        for height, inset, thickness, m in (
                (.08, .0, .16, 'shade'), (.22, .1, .17, 'stone'),
                (.34, .015, .09, 'light'), (.385, .2, .012, 'timber'),
                (.485, .36, .205, 'hedge'), (.57, .44, .11, 'leaf')):
            box(0, 0, height, w-inset, d-inset, thickness, m)
        for a in (-1, 1):
            for b in (-1, 1):
                box(a*(w/2-.13), b*(d/2-.13), .235, .28, .28, .34, 'light')
                cyl(a*(w/2-.13), b*(d/2-.13), .42, .11, .065, 'gold', 6, .075)
        for sign in (-1,1):
            for k in range(max(4,int(w/.22))):
                x0=(w-.61)*(k/(max(4,int(w/.22))-1)-.5)
                _spray((x0,sign*(d*.5-.21),.574),sign*pi*.5,_rng.uniform(-.75,-.09),
                       _rng.uniform(-1.5,1.5),.41,.39,_oak)
        cols=max(3,round((w-.48)/.32))
        rows=max(2,round((d-.48)/.34))
        for i in range(cols):
            for j in range(rows):
                x0=(w-.68)*(i/(cols-1)-.5)+_rng.uniform(-.058,.058)
                y0=(d-.68)*(j/(rows-1)-.5)+_rng.uniform(-.058,.058)
                a=_rng.uniform(0,_tau)
                for k in range(3):
                    _spray((x0,y0,.555),a+k*_tau/3,_rng.uniform(.76,1.31),
                           _rng.uniform(-1.15,1.15),_rng.uniform(.39,.61),
                           _rng.uniform(.32,.59),_flowers)


def _ring(r, z, n, phase=0, wave=0):
    return [(r*cos(phase+_tau*i/n), r*sin(phase+_tau*i/n), z+wave*(i%2))
            for i in range(n)]


def _strip(a, b, color):
    """Bridge two loops with a band of quads."""
    for i in range(len(a)):
        face([a[i-1], a[i], b[i], b[i-1]], color)


def _lathe(profile, n, phase=0):
    base = _ring(*profile[0], n, phase)
    for r, z, m in profile[1:]:
        top = _ring(r, z, n, phase)
        _strip(base, top, m)
        base = top


def _jewel(x, y, z, r, h, m, n=5):
    loop = [(x+u, y+v, w) for u, v, w in _ring(r, z, n)]
    for i in range(n):
        face([(x, y, z+h), loop[i-1], loop[i]], m)
        face([(x, y, z-h), loop[i], loop[i-1]], m)


def _jet(start, end, lift, width):
    """A tapered parabolic jet, with a few drops and a spreading ripple."""
    r0, z0 = start
    r1, z1 = end
    prev = None
    for j in range(13):
        t = j/12
        r = r0+(r1-r0)*t
        z = z0+(z1-z0)*t+4*lift*t*(1-t)
        tilt = atan2(z1-z0+4*lift*(1-2*t), r1-r0)
        w = width*(1-.5*t)
        loop = [(r-v*sin(tilt), u, z+v*cos(tilt)) for u, v, _ in _ring(w, 0, 4)]
        if prev:
            _strip(prev, loop, '#87c6c8')
        prev = loop
    for k in range(3):
        with frame(r1, 0, z1, _tau*k/3):
            _jewel(1.62*width, 0, _rng.uniform(.04, .14), .46*width, width, '#d6fffa')
    with frame(r1, 0, z1):
        _strip(_ring(3.32*width, .006, 10), _ring(2.6*width, .023, 10), '#a3e7e9')


def _lily_bowl(z, s):
    """Fluted limestone with gold ribs and a scalloped lip."""
    def loop(r, h, wave=0):
        return _ring(r*s, z+h*s, 32, 0, wave*s)
    under = loop(.26, -.56)
    for top, m in ((loop(.57, -.46, .035), 'shade'), (loop(.94, -.23, .1), 'light'),
                   (loop(1., -.05, .11), 'stone'), (loop(1., .02, .11), 'gold'),
                   (loop(.91, .02, .11), 'light'), (loop(.85, -.13), 'shade')):
        for i in range(32):
            face([under[i-1], under[i], top[i]], m)
            face([under[i-1], top[i], top[i-1]], m)
        under = top
    for i in range(8):
        with frame(0, 0, z, _tau*i/8+pi/16):
            beam((.25*s, 0, -.565*s), (.57*s, 0, -.44*s), .036*s, 'gold', 5)
            beam((.57*s, 0, -.44*s), (.94*s, 0, -.14*s), .036*s, 'gold', 5, .022*s)
    face(loop(.945, -.018), 'water')


def fountain(x, y, z):
    """The Lily of Auremont. Three pools, bronze medallions and a gilded bud."""
    with frame(x, y, z):
        for i in range(4):
            block(0, 0, 4.91, 1.89, i*pi/4)
        _lathe([(2.6, -.03), (2.6, .1, 'shade'), (2.55, .15, 'light'),
                (2.41, .15, 'stone'), (2.41, .23, 'shade'), (2.33, .3, 'light'),
                (2.29, .3, 'gold'), (2.25, .35, 'light'), (2.25, .58, 'stone'),
                (2.31, .61, 'shade'), (2.33, .66, 'gold'), (2.37, .66, 'light'),
                (2.37, .74, 'stone'), (2.34, .77, 'light'), (2.12, .77, 'light'),
                (2.07, .71, 'stone'), (2.07, .53, 'copper')], 64, pi/64)
        face(_ring(2.11, .63, 64), 'water')
        for i in range(16):
            with frame(0, 0, 0, _tau*i/16):
                box(0, -2.24, .462, .165, .075, .218, 'copper', pi/8)
                beam((0, -2.25, .465), (0, -2.318, .465), .121, 'gold', 8, .084)
                _jewel(0, -2.315, .465, .062, .087, 'navy', 4)
                # Bronze arabesques between the cobalt medallions.
                for side in (-1,1):
                    for j in range(9):
                        t0=j/9
                        t1=(j+1)/9
                        def scroll(t,w):
                            a=.19635*t
                            return (2.256*sin(a),-2.256*cos(a),
                                    .466+side*(.078*sin(pi*t)+w))
                        face([scroll(t0,-.013),scroll(t1,-.013),
                              scroll(t1,.013),scroll(t0,.013)],'gold')
                        face([(-u,v,h) for u,v,h in
                              (scroll(t1,-.013),scroll(t0,-.013),
                               scroll(t0,.013),scroll(t1,.013))],'gold')
                with frame(0,0,0,pi/16):
                    _jewel(0,-2.267,.465,.042,.053,'gold',5)
        _lathe([(.74, .6), (.74, .78, 'shade'), (.71, .82, 'gold'),
                (.61, .89, 'light'), (.61, .98, 'stone'), (.49, 1.08, 'light'),
                (.45, 1.1, 'gold'), (.38, 1.36, 'stone'), (.41, 1.47, 'light'),
                (.46, 1.5, 'gold'), (.46, 1.58, 'copper'), (.38, 1.68, 'light')],
               24)
        _lily_bowl(2.22, 1.16)
        _lathe([(.37, 2.14), (.37, 2.32, 'stone'), (.31, 2.38, 'light'),
                (.29, 2.41, 'gold'), (.21, 2.58, 'copper'), (.23, 2.73, 'light'),
                (.26, 2.78, 'gold'), (.19, 2.92, 'stone')], 16)
        _lily_bowl(3.22, .64)
        _lathe([(.19, 3.16), (.19, 3.37, 'light'), (.15, 3.46, 'gold'),
                (.093, 3.62, 'copper'), (.12, 3.82, 'gold')], 16)
        _jewel(0, 0, 4.105, .126, .482, 'gold', 8)
        for i in range(8):
            with frame(0, 0, 0, _tau*i/8):
                # Leaf-like crown around the gilded spear.
                for j in range(9):
                    t=j/8
                    p=(.07+.26*sin(1.81*t),0,3.595+.655*t)
                    r=.116*sin(pi*t)**.81+.003
                    curve=[(p[0]+.048*sin(pi*t)*sin(u*pi/3),r*cos(u*pi/3),p[2])
                           for u in range(6)]
                    if j:
                        _strip(previous,curve,'gold')
                    previous=curve
                _jet((1.106, 2.216), (1.78, .63), .51, .048)
                _jet((.62, 3.22), (.92, 2.2), .37, .034)
                _jet((.099, 3.57), (.468, 3.21), .42, .027)
                _jet((.57, .94), (1.35, .63), .62, .032)
                for j in range(3):
                    with frame(0, 0, 0, .24+.16*j):
                        with frame(_rng.uniform(1.23, 1.85), 0, .64+j*.007):
                            r = _rng.uniform(.119, .205)
                            face([(0, 0, 0)]+_ring(r, 0, 10)[:-1], _rng.choice(_lilies))
                            if j == 1:
                                _rosette(0, 0, .015, r*.8, 'linen')
                                _rosette(0, 0, .047, r*.55, '#ed5c61')


def _wheel(x, y, z):
    def rim(r, d):
        return [(x+u, y+d, z+v) for u, v, _ in _ring(r, 0, 26)[::-1]]

    inside = rim(.31, -.055)
    for r, d, m in ((.395, -.055, 'oak'), (.395, .055, 'iron'),
                    (.31, .055, 'oak'), (.31, -.055, 'timber')):
        outside = rim(r, d)
        _strip(inside, outside, m)
        inside = outside
    for i in range(6):
        dx, dz = .327*cos(pi*i/6), .327*sin(pi*i/6)
        bar((x-dx, y, z-dz), (x+dx, y, z+dz), .043, .058, 'pine')
    beam((x, y-.105, z), (x, y+.105, z), .094, 'oak', 8)
    _jewel(x, y+copysign(.102, y), z, .069, .071, 'gold', 6)


def _fruit(x,y,z,palette,rng):
    color=rng.choice(palette)
    r=rng.uniform(.074,.093)
    with frame(x,y,z,rng.uniform(0,_tau)):
        ball(0,0,0,r,r,r*1.03,color,8)
        if rng.random()>.35:
            beam((0,0,.81*r),(.013,0,1.23*r),.005,'timber',4)
            face([(.008,0,.97*r),(.039,-.025,1.25*r),(.089,.01,1.17*r),
                  (.034,.028,1.09*r)],'leaf')


def _fruit_box(x, colors, rng):
    with frame(x, -.06, 1.01):
        box(0, 0, .012, .76, 1.07, .024, 'oak')
        for i in (-1, 1):
            box(.362*i, 0, .105, .03, 1.06, .21, 'pine')
            for j in (0, 1):
                box(0, .51*i, .06+.105*j, .706, .03, .086, 'oak')
        for i in range(4):
            for j in range(5):
                x0=(i-1.5)*.174+rng.uniform(-.013,.013)
                y0=(j-2)*.195+rng.uniform(-.013,.013)
                _fruit(x0,y0,rng.uniform(.157,.194),colors,rng)
        for i in range(3):
            for j in range(4):
                if rng.random()<.14: continue
                _fruit(.177*(i-1),.188*(j-1.5),rng.uniform(.285,.314),colors,rng)
        for i in (-1,1):
            for j in (-1,1):
                beam((i*.275,-.51,.06+(j+1)*.0525),(i*.275,-.533,.06+(j+1)*.0525),
                     .013,'iron',5)


def cart(x, y, z, a):
    """An open produce wagon with a striped, scalloped cloth canopy."""
    with frame(x, y, z, a):
        block(0, 0, 2.82, 1.73)
        stripe = _rng.choice(('red', '#245557'))
        rng = random.Random(_rng.getrandbits(48))
        for i in (-1, 1):
            beam((i*.89, -.81, .385), (i*.89, .81, .385), .081, 'iron', 6)
            for j in (-1, 1):
                _wheel(i*.89, j*.758, .385)
        box(0, 0, .538, 2.81, 1.36, .151, 'timber')
        for k in range(3):
            box(0, 0, .61+.134*k, 2.69, 1.256, .123, 'oak')
        box(0, 0, .975, 2.84, 1.39, .074, 'pine')
        for i in (-1, 1):
            for j in (-1, 1):
                px, py = i*1.291, j*.61
                box(px, py, 1.478, .086, .092, 1.88, 'timber')
                cyl(px, py, 2.288, .08, .111, 'gold', 6)
                _jewel(px, py, 2.147, .078, .115, 'gold')
                bar((px, py, 2.15), (.97*i, py, 2.387), .064, .068, 'oak')
            for k in range(-2, 3):
                box(.489*k, i*.645, .756, .053, .065, .372, 'timber')
            box(0, i*.61, 2.399, 2.975, .075, .074, 'timber')
        box(0, 0, 2.817, 3.024, .068, .079, 'timber')
        crates=(('#a92512','#d13517','#bf2417','#e34d1d'),
                ('#e3841e','#ffc036','#ef9916','#f0a923'),
                ('#b9c950','#91ad22','#a6b135','#9abc52'))
        for i, colors in enumerate(rng.sample(crates,3)):
            _fruit_box((i-1)*.812,colors,rng)
        for j in (-1,1):
            for i in (-1,1):
                bar((1.296*i,.571*j,2.39),(1.296*i,0,2.817),.07,.067,'oak')
            for k in range(6):
                _spray((j*(1.32+rng.uniform(-.12,.12)),rng.uniform(-.32,.32),2.62),
                       rng.uniform(0,_tau),rng.uniform(-1.45,-1.13),rng.uniform(-1.42,1.42),
                       rng.uniform(.31,.44),rng.uniform(.4,.62),_oak if k%2 else _flowers)
        # The cloth curves over the ridgepole and ends in a gold welt.
        n = 11
        w = 3.05/n
        def cloth(i,y):
            rel=i/n-.5
            t=abs(y)/.935
            fold=.024*sin(i*_tau)*(.15+t)+.005*sin(i*_tau*2)
            return ((i-n/2)*w,y,2.985-.575*(t**.77)-.063*(1-4*rel*rel)+fold)
        for i in range(n):
            m = stripe if i%2 == 0 else 'linen'
            for k in range(6):
                left=i+k/6
                right=i+(k+1)/6
                for j in range(-5,5):
                    ya=.935*j/5
                    yb=.935*(j+1)/5
                    face([cloth(left,ya),cloth(right,ya),cloth(right,yb),cloth(left,yb)],m)
                for sign in (-1,1):
                    a=cloth(left,.935*sign)
                    b=cloth(right,.935*sign)
                    z1=a[2]-.122-.1*sin(pi*k/6)
                    z2=b[2]-.122-.1*sin(pi*(k+1)/6)
                    p=(a[0],a[1]+sign*.019*sin(_tau*k/6),z1)
                    q=(b[0],b[1]+sign*.019*sin(_tau*(k+1)/6),z2)
                    face([p,q,b,a][::-sign],m)
                    face([(*p[:2],z1-.015),(*q[:2],z2-.015),q,p][::-sign],'gold')
