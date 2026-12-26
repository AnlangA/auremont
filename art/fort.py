"""Crown Gate, the Saint Elian viaduct and the island fortifications."""
from atelier import *
import stairs


def _round_body(rings, n=24):
    """Turn the profile. Every first face is tangent to a south-facing facade."""
    def circle(r, z):
        return [(r * sin((i - .5) * tau / n), -r * cos((i - .5) * tau / n), z)
                for i in range(n)]
    previous = None
    for z, r, mat in rings:
        current = circle(r, z)
        if previous is not None:
            for i in range(n):
                face((previous[i-1], previous[i], current[i], current[i-1]), mat)
        previous = current
    face(current, mat)


def _disk_collision(r):
    # Union of rotated rectangles inscribed in the base.
    for i in range(6):
        block(0, 0, 2*r*cos(pi/12), 2*r*sin(pi/12), i*pi/6)
    block(0, 0, 1.42*r, 1.42*r)


def _loophole(y, z, h=1.25):
    box(0, y, z, .37, .055, h+.22, 'shade')
    box(0, y-.032, z, .15, .04, h, 'iron')
    box(0, y-.038, z+.13, .42, .04, .105, 'iron')
    box(0, y-.026, z-.5*h-.06, .53, .18, .1, 'light')


def _merlon(x, y, z, w, d, h):
    box(x, y, z+h*.46, w, d, h*.92, 'stone')
    box(x, y, z+h*.93, w+.08, d+.08, h*.14, 'light')


def _spire(r, z, h, standard):
    # A flared skirt, two small breaks in pitch and a gilt finial.
    profile = [
        (-.045, .92, None), (-.04, 1.01, 'timber'), (-.025, 1.01, 'gold'),
        (0, 1.15, 'timber'), (.018, 1.15, 'slate'),
        (.14, .88, 'blue'), (.146, .90, 'copper'), (.155, .90, 'copper'),
        (.50, .44, 'slate'), (.508, .462, 'blue'), (.52, .462, 'blue'),
        (.8, .177, 'slate'), (.821, .18, 'copper'), (.834, .18, 'gold'),
        (.955, .045, 'slate'), (.996, .038, 'gold'),
    ]
    _round_body([(z+h*dz, r*dr, m) for dz, dr, m in profile])
    for i in range(8):
        with frame(0, 0, a=i*pi/4+pi/24):
            for j, k in ((4, 5), (7, 8), (10, 11)):
                p, q = profile[j], profile[k]
                beam((0, -p[1]*r, z+p[0]*h), (0, -q[1]*r, z+q[0]*h),
                     .046, 'copper', 4, .032)
    ball(0, 0, z+h-.04, .2, .2, .25, 'gold', 8)
    if standard:
        flag(0, 0, z+h+.1, 1.05)
    else:
        cyl(0, 0, z+h+.43, .081, .97, 'gold', 8, .008)


def _tower(name, x, y, a, r, z, spire=0, standard=False):
    """z is the level of the corbel table, above the curtain walk."""
    group('Bastion / ' + name)
    with frame(x, y, a=a):
        _disk_collision(r+.23)
        # The two stone string courses wrap all the way around each tower.
        _round_body([
            (-5.6, r+.55, None), (-3.7, r+.55, 'rock'),
            (-.63, r+.18, 'rock'), (-.42, r+.25, 'shade'),
            (.16, r+.25, 'shade'), (.27, r+.14, 'light'),
            (.76, r+.14, 'stone'), (.91, r, 'light'),
            (z*.49-.19, r, 'stone'), (z*.49-.10, r+.09, 'light'),
            (z*.49+.07, r+.09, 'shade'), (z*.49+.14, r, 'light'),
            (z-.48, r, 'stone'), (z-.35, r+.08, 'shade'),
            (z-.14, r+.35, 'stone'), (z+.065, r+.35, 'light'),
            (z+.08, r+.24, 'shade'),
        ])
        wall = -r*cos(pi/24)
        for i in range(24):
            with frame(0, 0, a=i*tau/24):
                # Corbels underneath the projecting gallery.
                box(0, -r-.13, z-.38, .32, .56, .53, 'light')
                box(0, -r-.07, z-.78, .245, .325, .32, 'shade')
                if i%3 == 0:
                    _loophole(wall, 2.36, 1.12)
                if i%3 == 1 and not (i==1 and (standard or not spire)):
                    _loophole(wall, z*.74, min(1.6, z*.17))
        if standard or not spire:
            banner(0, -r-.19, z-1.04, 1.53, min(4.1, z-.96-3.22))
        if spire:
            _round_body([
                (z+.074, r+.24, None), (z+2.09, r+.24, 'stone'),
                (z+2.17, r+.33, 'light'), (z+2.26, r+.33, 'shade'),
                (z+2.35, r+.42, 'light'),
            ])
            for i in range(12):
                with frame(0, 0, a=i*tau/12):
                    vy = -(r+.24)*cos(pi/24)
                    # Inset lancets below the roof.
                    with sash(0,vy,z+.38,.60,1.45,arched=True):
                        arch(0, vy, z+.38, .60, 1.45, .064, 'glass', 6)
                        box(0, vy-.073, z+1.02, .064, .055, 1.35, 'shade')
                    trim(0, vy-.052, z+.38, .60, 1.45, .13, .092, 'light', 6)
                    box(0, vy-.084, z+.38, .94, .24, .105, 'light')
            with frame(0, 0, a=-a):
                _spire(r+.34, z+2.57, spire, standard)
        else:
            _round_body([
                (z+.07, r+.24, None), (z+.56, r+.24, 'stone'),
                (z+.63, r+.29, 'light'), (z+.72, r+.29, 'light'),
            ])
            cyl(0, 0, z+.723, r-.40, .035, 'paving', 24)
            for i in range(12):
                # Leave an opening towards the stair on the adjacent curtain.
                gate = 3 if x > 0 else 9
                if i == (gate if name.endswith(' / Garden') else 12-gate):
                    continue
                with frame(0, 0, a=i*pi/6):
                    _merlon(0, -r+.103, z+.72, .37*r, .65, 1.07)
            if standard:
                with frame(0, 0, a=-a):
                    flag(0, 0, z+.73, 1.43)


def _curtain(name, x, y, a, length, z, level=0):
    group('Curtain / ' + name)
    with frame(x, y, a=a):
        box(0, 0, -2.74, length, 2.6, 5.61, 'rock')
        box(0, 0, (z-.11)/2, length, 2.32, z-.11, 'stone')
        block(0, 0, length, 2.6)
        box(0, 0, .26, length, 2.54, .47, 'shade')
        box(0, 0, .54, length, 2.43, .10, 'light')
        box(0, 0, z-.24, length, 2.55, .19, 'shade')
        box(0, 0, z-.085, length, 2.70, .17, 'light')
        box(0, -1, z+.205, length, .68, .41, 'stone')
        box(0, -1, z+.45, length, .78, .095, 'light')
        count = round(length / 1.94)
        spacing = length/count
        for i in range(count):
            at = -length*.5 + (i+.5)*spacing
            _merlon(at, -1, z+.5, spacing*.58, .67, .91)
            box(at, -1.22, z-.56, .38, .41, .57, 'light')
            box(at, -1.18, z-.91, .28, .28, .22, 'shade')
            if i%2 == 0:
                with frame(at, 0):
                    _loophole(-1.16, z-2.37, 1.06)
        # Buttresses have wide waterline footings and split caps.
        bays = max(1, round(length/5.5))
        pitch = length/bays
        for i in range(1, bays):
            at = i*pitch-length*.5
            box(at, -1.43, -2.43, 1.44, 1.10, 6.14, 'rock')
            box(at, -1.44, .75, 1.49, 1.16, .31, 'light')
            box(at, -1.42, z/2-.02, 1.13, .83, z-1.56, 'stone')
            box(at, -1.4, z-1, 1.30, .93, .29, 'light')
            if i == bays//2:
                banner(at, -1.93, z-1.23, 1.18, 2.69)
        # A rhythm of blind arches on the courtyard face.
        height = min(4.05, z-level-.88)
        for i in range(bays):
            at = (i+.5)*pitch-length*.5
            width = min(pitch-.67, 1.67*height)
            trim(at, 1.18, level+.43, width, height, .40, .235, 'shade', 8)
            trim(at, 1.35, level+.48, width+.03, height-.06, .12, .125, 'light', 8)
            if i%3 == 1:
                with frame(at, 1.23, a=pi):
                    banner(0, 0, level+height-.08, 1.07, min(2.18,height-.45))
            elif i%3 == 0 and width>2.5 and height>2.5:
                with frame(at, 1.16, level+2.38, pi):
                    box(0, -.06, 0, .21, .17, .72, 'iron')
                    box(0, -.294, .19, .084, .56, .079, 'iron')
                    bar((0,-.117,-.23), (0,-.49,.19), .066, .061, 'iron')
                    lantern(0, -.55, .461)


def _enclosure():
    # Boundaries stop inside the end towers to keep sides free of seams.
    for side, tag in ((-1, 'West'), (1, 'East')):
        _curtain(tag+' / Quay', side*14.56, -34, 0, 13.8, 5.16)
        _curtain(tag+' / Lake', side*32.5, -34, 0, 15.3, 5.16)
        _curtain(tag+' / Garden', side*30, 42, pi, 20, 8.69, 4.5)
        _curtain(tag+' / Aspen', side*42, -24, side*pi/2, 16, 5.16)
        _curtain(tag+' / Wharf', side*42, -11.18, side*pi/2, 2.42, 5.55)
        _curtain(tag+' / Market', side*42, 5.52, side*pi/2, 11.04, 5.55)
        _curtain(tag+' / Terrace', side*42, 27.5, side*pi/2, 25, 7.36, 4.5)
        _curtain(tag+' / North', side*10.54, 42, pi, 11, 8.69, 4.5)

        _tower(tag+' / Quay', side*42, -34, side*pi/4, 3.48, 8.8, 8.85, True)
        _tower(tag+' / Rose', side*42, 42, side*3*pi/4, 3.52, 11.28, 9.15, True)
        _tower(tag+' / Watch', side*23, -34, 0, 2.78, 7.48)
        _tower(tag+' / Aspen', side*42, -14, side*pi/2, 2.74, 7.18, 6.33)
        _tower(tag+' / Bailey', side*42, 13, side*pi/2, 2.76, 8.49, standard=True)
        _tower(tag+' / Garden', side*18, 42, pi, 2.76, 10.43)
        _postern(tag, side*42, -5, 0, -side*pi/2, 5.1)
        # The curtain walk doubles as the landing for the last flight.
        group('Curtain / '+tag+' watch stairs')
        stairs.flight(side*41.78, 4.9, 5.55, 0, 1.33, 5.09, 3.68, 'stone')
        stairs.gallery(side*41.78, 10.19, 9.23, 1.33, .4, 'paving')
        stairs.flight(side*10.92, 41.78, 8.69, -side*pi/2, 1.33, 4.07, 2.48, 'stone')
        stairs.gallery(side*15.19, 41.78, 11.17, .4, 1.33, 'paving')
    _postern('North', 0, 42, 4.5, 0, 5.8)


def _royal_arms():
    # Raised enamel escutcheon with a sun and a pointed coronet.
    with frame(0, -.25, 8.54):
        shield = [(-.97,.90), (.97,.90), (.93,-.14), (.69,-.55),
                  (0,-1.01), (-.69,-.55), (-.93,-.14)]
        for scale, y, m in ((1.05, -.14, 'shade'), (1., -.22, 'gold'), (.88, -.265, 'navy')):
            solid([(u*scale, v*scale) for u, v in shield], y, .28 if scale>1 else -.1, m)
        for i in range(12):
            a = i*tau/12
            ray = [(.17, 0), (.34, .09), (.7 if i%3==0 else .53, 0), (.34, -.09)]
            solid([(u*cos(a)-v*sin(a), u*sin(a)+v*cos(a)+.08) for u,v in ray],
                  -.32, -.26, 'gold')
        ball(0, -.32, .08, .24, .118, .24, 'gold', 12)
        solid([(-.81,.97),(-1.02,1.57),(-.47,1.25),(0,1.78),
               (.47,1.25),(1.02,1.57),(.81,.97)], -.24, -.07, 'gold')
        box(0, -.23, .991, 1.66, .23, .13, 'gold')
        for i in (-1,0,1):
            ball(i*.995, -.162, 1.79-.22*abs(i), .082, .092, .09, 'gold')
        for side in (-1,1):
            for i in range(3):
                u = .87+.208*i
                solid([(side*u,-.22+.28*i), (side*(u+.64),.01+.28*i),
                       (side*(u+.9),.35+.28*i), (side*u,.08+.25*i)],
                      -.12+.04*i, .29, 'gold')


def _courtyard_arch(h):
    rise = h-2.8
    trim(0, -.054, 0, 5.57, h-.015, .21, .57, 'shade', 16)
    trim(0, -.162, 0, 5.64, h+.02, .14, .09, 'gold', 16)
    trim(0, -.108, 0, 6.69, h+.545, .27, .124, 'light', 16)
    for j in range(19):
        p = pi*j/19+.003
        q = pi*(j+1)/19-.003
        r = 3.62 if j==9 else 3.347
        solid([(u*cos(t), rise+u*sin(t)) for u,t in
               ((2.91,p), (r,p), (r,q), (2.91,q))], -.268, -.13, 'light')
    for s in (-1,1):
        x = 3.107*s
        cyl(x, -.148, rise*.5, .218, rise, 'light', 12, .186)
        for z, r, material in ((.21,.35,'shade'),(.36,.28,'light'),(.46,.246,'gold'),
                                (rise-.24,.234,'gold'),(rise-.13,.285,'light')):
            cyl(x, -.148, z, r, .11, material, 12)
        box(x, -.13, rise, .74, .69, .19, 'light')
        box(x, -.14, .118, .665, .69, .234, 'light')


def _beacon(s, h, north):
    """Octagonal lookout set into each shoulder of a gatehouse."""
    x = s*4.61
    for y in (-1.59,1.59):
        block(x, y, 1.12, 1.12)
        cyl(x, y, h/2+.5, .555, h+1, 'stone', 8)
        for z, r, d, m in ((.19,.706,.38,'shade'),(.42,.65,.114,'light'),
                           (h+.68,.639,.24,'shade'),(h+.91,.736,.244,'light')):
            cyl(x,y,z,r,d,m,8)
        for i in range(1,6):
            cyl(x,y,i*h/6+.38,.593,.078,'light',8)
    for y in (-1,1):
        with frame(x, y*2.15, a=pi if y>0 else 0):
            banner(0,-.085,h+.47,.873,2.61)
            box(0,-.19,1.94,.126,.63,.111,'iron')
            bar((0,-.31,1.95),(0,0,1.57),.074,.062,'iron')
            lantern(0,-.48,2.237)
    with frame(x, 0):
        _round_body([(h+1.74,.56,None),(h+2.66,.89,'stone'),
                     (h+2.84,.94,'light'),(h+3.04,.96,'shade'),
                     (h+4.19,.95,'stone'),(h+4.31,1.02,'light')],12)
        for j in range(6):
            with frame(0,0,a=j*pi/3):
                arch(0,-.926,h+3.13,.32,.82,.083,'glass',5)
                trim(0,-.988,h+3.13,.32,.82,.098,.082,'light',5)
        _round_body([(h+4.19,.88,None),(h+4.38,1.26,'timber'),
                     (h+4.48,1.26,'gold'),(h+4.96,.82,'blue'),
                     (h+6.68,.21,'slate'),(h+6.81,.175,'copper'),
                     (h+7.14,.056,'gold')],12)
        ball(0,0,h+7.11,.126,.126,.162,'gold')
        if north:
            flag(0,0,h+7.18,.74)


def _wall_walk(key):
    # A sentry walk on the town side links the gatehouse to both curtains.
    north = key == 'North'
    z = 4.19 if north else 5.55
    stairs.gallery(0, -3.15, z, 13.9, 1.76, 'paving')
    stairs.rail((-6.95, -4.03, z), (6.95, -4.03, z))
    stairs.rail((-5.45, -2.27, z), (5.45, -2.27, z))
    for side in (-1, 1):
        stairs.gallery(6.2*side, -1.81, z, 1.5, .92, 'paving')
        box(5.85*side, -2.86, z-.28, .66, 2.35, .29, 'shade')
        bar((5.85*side, -1.48, z-1.8), (5.85*side, -3.85, z-.26), .32, .32, 'stone')
        # The southern curtain is too short to take another flight.
        if north or (side == 1) == (key == 'West'):
            run = 6.45 if north else 7.8
            stairs.flight(side*(6.95+run), -3.15, 0, side*pi/2, 1.53, run, z, 'stone')
        else:
            stairs.rail((6.95*side, -4.03, z), (6.95*side, -1.35, z))


def _postern(key, x, y, level, angle, h):
    """A double leaf swings out onto the bridge under a raised portico."""
    group(key+' Gate / Barbican')
    north = key=='North'
    with frame(x, y, level, angle):
        crown = h+2.19
        portal(0,-.904,0,5.6,h,1.592,'stone',10.32,crown)
        door(key,key+' Gate',0,0,0,5.6,h,True)
        # No springers in the path of the opening leaf.
        for s in (-1,1):
            box(s*4.1,.796,crown/2,2.12,1.808,crown,'stone')
            block(s*4.1,.796,2.12,1.808)
        box(0,.796,h+1.215,6.08,1.808,1.95,'stone')
        for u in (.32,1.35):
            box(0,u,h+.19,6.11,.16,.15,'timber')
            for k in (-2,0,2):
                box(k,u,h+.178,.16,.192,.166,'gold')
        box(0,0,-(5.6+level)/2,10.34,3.46,5.58+level,'rock')
        for s in (-1,1):
            cyl(s*4.61,1.59,-(5.61+level)*.5,.98,5.63+level,'rock',8,.704)
            cyl(s*4.61,1.59,-.21,.807,.26,'shade',8,.787)
            cyl(s*4.61,1.59,-.067,.793,.105,'light',8)
        box(0,0,-.079,6.13,3.52,.17,'paving')
        for v in (-1.54,1.54):
            box(0,v,.009,5.62,.22,.016,'shade')
        for k in range(-5,6):
            box(k*.476,-.876,.008,.208,.208,.018,'light',pi/4)
        with frame(0,-1.7):
            _courtyard_arch(h)
        for s in (-1,1):
            _beacon(s,h,north)
            box(s*3.316,1.76,(h+.26)/2,.409,.325,h+.26,'light')
            for z in (.23,.55,h-.36,h-.11):
                box(s*3.316,1.8,z,.524,.46,.146,'shade')
            for v in (-1,1):
                with frame(0,1.7*v,a=pi if v>0 else 0):
                    window(s*2.72,0,h+.26,.704,1.496)
                    with frame(s*1.77,0):
                        _loophole(-.014,h+1.23,.85)
        box(0,1.774,h+.28,7.87,.42,.22,'light')
        box(0,1.922,h+.18,7.88,.14,.094,'gold')
        for v in (-1,1):
            with frame(0,1.704*v,a=pi if v>0 else 0):
                with frame(0,-.086,h-7.047):
                    _royal_arms()
                box(0,-.056,crown-.134,10.43,.361,.17,'shade')
                for j in range(-7,8):
                    box(.664*j,-.093,crown-.274,.234,.316,.248,'light')
        box(0,0,crown+.069,10.84,4.12,.196,'light')
        box(0,0,crown+.219,10.49,3.81,.155,'timber')
        # Hip roof and gilded ridge, pierced by a triangular pediment.
        for side in (-1,1):
            with frame(0,0,crown,0 if side<0 else pi):
                face([(-5.58,-2.28,.34),(5.58,-2.28,.34),(3.61,0,2.65),
                      (-3.61,0,2.65)],'blue' if key=='East' else 'slate')
                face([(5.58,-2.28,.34),(5.58,2.28,.34),(3.61,0,2.65)],'slate')
                box(0,-2.24,.306,11.14,.123,.138,'copper')
                for j in range(-4,5):
                    beam((j*.822,-2.27,.346),(j*.822,0,2.671),.035,'copper',5)
                solid([(-1.63,.25),(1.63,.25),(0,2.03)],-2.276,-.476,'stone')
                for s in (-1,1):
                    bar((s*1.76,-2.289,.273),(0,-2.289,2.13),.17,.27,'light')
                    bar((s*1.67,-2.441,.259),(0,-2.441,2.022),.05,.05,'gold')
                beam((0,-2.24,1.05),(0,-2.32,1.05),.449,'gold',12)
                beam((0,-2.32,1.05),(0,-2.33,1.05),.357,'navy',12)
                for j in range(8):
                    t = j*pi/4
                    bar((0,-2.358,1.05),(.32*cos(t),-2.358,1.05+.32*sin(t)),.053,.041,'gold')
                ball(0,-2.379,1.05,.113,.068,.113,'gold')
        box(0,0,crown+2.649,7.436,.146,.143,'gold')
        _wall_walk(key)
    # Door mesh coordinates are local to the hinge, independent of gate heading.
    _gate_fittings(key,2.8,h-2.8)


def _gate_face():
    trim(0, -.052, 0, 5.37, 6.435, .23, .655, 'shade', 16)
    trim(0, -.125, 0, 5.42, 6.46, .22, .122, 'light', 16)
    trim(0, -.116, 0, 6.65, 7.075, .19, .135, 'light', 16)
    for i in range(17):
        a, b = pi*i/17+.003, pi*(i+1)/17-.003
        r = 3.62 if i==8 else 3.325
        voussoir = [(dist*cos(t), 3.75+dist*sin(t)) for dist,t in
                    ((2.83,a), (r,a), (r,b), (2.83,b))]
        solid(voussoir, -.312 if i==8 else -.213, -.12, 'gold' if i==8 else 'light')
    for side in (-1, 1):
        for i in range(8):
            box(side*3.08, -.15, (i+.5)*3.75/8, .49, .146, .455, 'light')
        for z,w,d,h in ((.22,.86,.65,.44),(.51,.78,.6,.135),(3.54,.76,.61,.14),
                        (3.73,.86,.75,.25)):
            box(side*3.115, -.09, z, w, d, h, 'shade' if z<.3 else 'light')
        x = side*3.06
        bar((x, -.16, 2.08), (x, -.66, 2.38), .083, .071, 'iron')
        box(x, -.413, 2.38, .10, .77, .081, 'iron')
        lantern(x, -.724, 2.68)
        window(side*2.77, 0, 7.25, .75, 1.88)
    box(0, -.069, 9.47, 10.5, .26, .16, 'shade')
    box(0, -.097, 9.58, 10.5, .34, .14, 'light')
    for i in (-4,-3,-2,-1,1,2,3,4):
        box(i*.93, -.11, 9.33, .32, .28, .23, 'light')
    _royal_arms()


def _gate_fittings(key='Gate', radius=2.7, spring=3.75):
    # These ornaments are in hinge space so they turn with the timber leaf.
    for sign, suffix in ((1,'L'), (-1,'R')):
        group('Door_'+key+'_' + suffix)
        for side in (1,-1):
            for i in range(12):
                a, b = (i+.3)*pi/24, min(i+1.3,11.56)*pi/24
                pa = (sign*(radius-(radius-.26)*cos(a)), .08*side, spring+(radius-.26)*sin(a))
                pb = (sign*(radius-(radius-.26)*cos(b)), .08*side, spring+(radius-.26)*sin(b))
                bar(pa, pb, .21, .035, 'iron')
                ball(pa[0], .105*side, pa[2], .045, .025, .045, 'gold', 6)
            start=.68*(spring+.08*radius)
            box(sign*.262, .081*side, (spring+.175+start)/2, .212, .034, spring+.175-start, 'iron')
            for z in (spring-.58,spring-.26):
                ball(sign*.262, .104*side, z, .045,.025,.045, 'gold',6)
            for x,dz in ((.863,.35),(1.574,.35),(2.285,.35),
                        (1.574,1.06),(2.285,1.06),(2.285,1.77)):
                z=spring+dz
                solid([(sign*x,z-.115), (sign*(x+.095),z),
                       (sign*x,z+.115), (sign*(x-.095),z)], .068*side, .09*side, 'iron')
                ball(sign*x, .09*side, z, .045, .025, .045, 'gold', 6)


def _gate():
    for s, t in ((-1, 'West'), (1, 'East')):
        _tower(t+' / Crown', s*6.12, -34.5, 0, 3.09, 10.05, 9.45, True)
    group('Crown Gate / Vault')
    # The gate's curved leaves need headroom all the way to their open stops.
    # Only the front and rear mouths are arched. The chamber between is wider.
    portal(0, -36.76, 0, 5.4, 6.45, .98, 'stone', 11.81, 9.7)
    portal(0, -31.99, 0, 5.4, 6.45, 2.48, 'stone', 11.81, 9.7)
    for s in (-1, 1):
        box(s*4.425, -34.75, 4.85, 2.96, 3.04, 9.7, 'stone')
        block(s*4.425, -34.75, 2.96, 3.04)
    box(0, -34.75, 8.26, 5.89, 3.04, 2.88, 'stone')
    for y in (-35.91, -34.75, -33.59):
        box(0, y, 6.718, 5.9, .25, .24, 'timber')
        for x in (-2.63, 0, 2.63):
            box(x, y, 6.701, .18, .277, .254, 'gold')
    door('Gate', 'Crown Gate', 0, -36.2, 0, 5.4, 6.45, True)
    _gate_fittings()
    group('Crown Gate / Vault')
    box(0, -35.64, -2.75, 11.8, 3.26, 5.47, 'rock')
    box(0, -34, 9.74, 11.78, 6.51, .18, 'paving')
    for side in (-1, 1):
        y = -34+side*3.25
        with frame(0, y, a=0 if side<0 else pi):
            _gate_face()
            if side==1:
                for s in (-1,1):
                    banner(s*4.53, -.19, 8.97, 1.18, 3.58)
                    box(s*4.68, 0, .24, 2.47, .39, .42, 'shade')
                    box(s*4.68, 0, .51, 2.49, .48, .15, 'light')
                    for j in range(14):
                        box(s*5.72, -.044, .9+.631*j, .62 if j%2 else .42,
                            .23, .608, 'light')
            # Leave a pair of openings on the courtyard side for the wall walk.
            spans = [(0,10.47)] if side < 0 else [(0,2.18),(-4.035,2.4),(4.035,2.4)]
            for at,width in spans:
                box(at, .235, 10.02, width, .73, .56, 'stone')
                box(at, .235, 10.33, width+.09, .79, .11, 'light')
            for i in range(-2, 3):
                if side > 0 and abs(i) == 1:
                    continue
                _merlon(i*1.89, .235, 10.385, 1.06, .72, .96)
        for y in (-36.77, -32.97, -31.36):
            box(side*2.65, y, 3.50, .16, .44, .24, 'shade')
            lantern(side*2.41, y, 3.47)
    for y in (-36.77, -32.97, -31.36):
        for i in range(16):
            a, b = i*pi/16, (i+1)*pi/16
            poly = [(r*cos(t), 3.75+r*sin(t)) for t,r in
                    ((a,2.59), (a,2.72), (b,2.72), (b,2.59))]
            solid(poly, y-.12, y+.12, 'light')

    # The two city stairs join the quay at a half-landing. A shorter flight
    # follows each curtain out to its watchtower, clear of the outer merlons.
    group('Crown Gate / Wall walk')
    for s in (-1,1):
        stairs.flight(s*18.68,-31.27,0,s*pi/2,1.56,7.26,5.16,'light')
        stairs.gallery(s*10.43,-30.685,5.16,1.98,3.93,'paving')
        stairs.rail((s*9.44,-28.72,5.16),(s*11.42,-28.72,5.16))
        stairs.rail((s*9.44,-30.35,5.16),(s*9.44,-32.65,5.16))
        for x in (9.62,11.24):
            for y in (-32.28,-28.9):
                box(s*x,y,2.505,.28,.28,5.01,'timber')
                block(s*x,y,.28,.28)
        stairs.flight(s*9.44,-29.6,5.16,s*pi/2,1.5,6.33,4.67,'light')
        stairs.gallery(s*2.1,-29.735,9.83,2.02,2.02,'paving')
        stairs.rail((s*1.09,-28.725,9.83),(s*3.11,-28.725,9.83))
        stairs.rail((s*1.09,-30.745,9.83),(s*1.09,-28.725,9.83))
        for x in (1.32,2.88):
            bar((s*x,-30.88,8.16),(s*x,-28.89,9.65),.19,.22,'oak')
        for x,y,h in ((15.05,-31.27,2.44),(6.275,-29.6,7.355)):
            box(s*x,y,h/2,.42,1.26,h,'stone')
            box(s*x,y,.24,.62,1.46,.48,'shade')
            box(s*x,y,h-.22,.62,1.43,.145,'light')
            block(s*x,y,.62,1.46)
        stairs.flight(s*15.08,-33.87,5.16,-s*pi/2,1.39,4.61,3.06,'light')
        stairs.gallery(s*20.095,-33.87,8.22,.81,1.39,'paving')


def _bridge_arch(y, pitch):
    # The intrados is a continuous vault with stone voussoirs on either face.
    with frame(0, y, a=pi/2):
        r = pitch/2-.66
        spring = -.99-r
        for i in range(16):
            a,b = i*pi/16, (i+1)*pi/16
            pa, pb = (r*cos(a), spring+r*sin(a)), (r*cos(b), spring+r*sin(b))
            solid([pa, pb, (pb[0],-.64), (pa[0],-.64)], -4,4,'stone')
            for s in (-1,1):
                pieces = [(rr*cos(t), spring+rr*sin(t)) for rr,t in
                         ((r-.062, a+.003), (r+.36, a+.003),
                          (r+.36, b-.003), (r-.062, b-.003))]
                solid(pieces, 3.96*s, 4.19*s, 'shade' if i%5==0 else 'light')
        for s in (-1,1):
            for j in range(9):
                box((j-4)*pitch/9, s*4.013, -.518, .37, .41, .36, 'shade')


def _bridge_pier(y, i):
    box(0, y, -3.644, 8.01, 1.32, 6.04, 'rock')
    for s in (-1, 1):
        x = s*3.98
        cyl(x, y, -2.89, 1.21, 5.23, 'rock', 8, .91)
        cyl(x, y, -.36, 1.01, .39, 'shade', 8, .74)
        cyl(x, y, -.129, .83, .21, 'light', 8)
        box(x, y, .163, 1.04, 1.09, .36, 'shade')
        box(x, y, .81, .87, .96, .98, 'stone')
        box(x, y, 1.306, .98, 1.06, .16, 'shade')
        box(x, y, 1.418, 1.12, 1.17, .13, 'light')
        cyl(x, y, 1.6, .427, .264, 'light', 8, .245)
        if i == 0:
            cyl(x, y, 2.28, .154, 1.12, 'iron', 8, .119)
            cyl(x, y, 2.81, .18, .167, 'gold', 8)
            flag(x, y, 2.865, 1.08)
            beam((x,y,2.73), (x-s*.74,y,2.73), .051, 'iron', 5)
            beam((x,y,2.22), (x-s*.52,y,2.73), .037, 'iron', 5)
            lantern(x-s*.64, y, 2.41)
        elif i == 4:
            cyl(x, y, 1.805, .255, .178, 'shade', 8, .286)
            ball(x, y, 2.109, .255, .255, .288, 'gold', 10)
        else:
            cyl(x, y, 2.107, .106, .837, 'iron', 8, .057)
            for z in (1.83,2.33):
                cyl(x,y,z,.143,.077,'gold',8)
            lantern(x, y, 2.712)


def _bridge():
    group('Saint Elian / Viaduct')
    box(0, -56.125, -.395, 8.48, 37.75, .52, 'light')
    box(0, -54.47, -.073, 7.36, 41.06, .144, 'paving')
    for s in (-1,1):
        block(s*4.04, -56.125, .94, 37.75)
        box(s*3.91, -56.125, .057, .651, 37.75, .381, 'shade')
        box(s*3.91, -56.125, .969, .671, 37.75, .172, 'light')
        box(s*3.91, -56.125, .831, .52, 37.75, .143, 'shade')
        box(s*3.176, -56.125, .002, .198, 37.75, .014, 'light')
        box(s*2.993, -56.125, .002, .093, 37.75, .015, 'shade')
    pitch = 37/4
    for i in range(5):
        y = -74.625 + pitch*i
        _bridge_pier(y, i)
        if i == 4:
            break
        _bridge_arch(y+pitch/2, pitch)
        for j in range(1, 13):
            for s in (-1,1):
                yj = y+pitch*j/13
                cyl(s*3.91, yj, .342, .24, .235, 'light', 6, .134)
                cyl(s*3.91, yj, .532, .134, .169, 'stone', 6)
                cyl(s*3.91, yj, .692, .127, .213, 'light', 6, .24)
        for j in range(4):
            with frame(0, y+pitch*(j+.5)/4, a=pi/4):
                box(0, 0, .002, .83, .83, .012, 'shade')
                box(0, 0, .008, .65, .65, .008, 'light')
                box(0, 0, .012, .31, .31, .008, 'rock')


def build():
    _enclosure()
    _bridge()
    _gate()
