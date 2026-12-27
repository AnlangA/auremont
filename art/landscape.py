"""Auremont's lake district.  All generated geometry uses the same metre scale as the town."""
from atelier import *
from math import cos, sin, pi, tau
import random


# Shoreline strata from wet shale to dry, lichen-spotted granite.
SHALE = ('#334754', '#475762', '#596770', '#6d7475', '#89897d')
TURF = ('#526c47', '#69824a', '#819651', '#a2ac59')
SPRUCE = ('#193f38', '#245541', '#347051', '#59844e')
LARCH = ('#89532a', '#b77526', '#df982e', '#f1bc48')
SCREE = ('#536476', '#68788b', '#818fa0')
SNOW = ('#acbdcc', '#d0d9db', '#e8edef')


def _join(a, b, c, d, m, alt=None, flip=False):
    """Split a non-planar surface at a varied diagonal."""
    if flip:
        face((a, b, d), m)
        face((d, b, c), alt or m)
    else:
        face((a, b, c), m)
        face((a, c, d), alt or m)


def _boulder(rng, x, y, z, r, h, wet=False):
    """A fracture block, with an offset shoulder and inclined top plane."""
    count = rng.randrange(5, 8)
    phase = rng.random() * tau
    lean = rng.uniform(-.25, .25)
    tilted = rng.uniform(-.22, .22)
    ring = [[], [], []]
    for i in range(count):
        a = phase + tau / count * (i + rng.uniform(-.16, .16))
        dx = r * rng.uniform(.8, 1.2) * cos(a)
        dy = r * rng.uniform(.55, .94) * sin(a)
        ring[0].append((x + dx, y + dy, min(-4.9, z - h * 1.5)))
        ring[1].append((x + dx, y + dy, z + h * rng.uniform(.25, .72)))
        ring[2].append((x + .68 * dx + lean*r, y + .68 * dy,
                        z + h*(1 + tilted*dx/r)))
    tone = 0 if wet else rng.randrange(1, 3)
    for k in range(2):
        for i in range(count):
            a, b = ring[k], ring[k+1]
            m = SHALE[tone + k + rng.randrange(2)]
            _join(a[i-1], a[i], b[i], b[i-1], m, flip=i % 2)
    cap = SHALE[2] if wet else rng.choice(('shade', SHALE[-2], 'grass'))
    face(ring[-1], cap)


def _cobble(rng, x, y, h, r):
    """Wave-worn talus. Only the portion above the waterline is visible."""
    phase = rng.random()*tau
    shoulder = (x + .24*r*cos(phase), y + .25*r*sin(phase), -4.5 + h)
    rim = []
    for i in range(6):
        angle = phase + i*tau/6 + rng.uniform(-.22,.22)
        reach = rng.uniform(.7,1.16)*r
        rim.append((x + reach*cos(angle), y + .76*reach*sin(angle), -4.55))
    material = rng.choice((SHALE[1], SHALE[2], SHALE[2], 'shade'))
    for i, p in enumerate(rim):
        face((rim[i-1], p, shoulder), material)


def _shrub(rng, x, y, z, r, palette):
    """Faceted masses with brighter leaf tips."""
    phase = rng.random() * tau
    bottom = (x, y, z - .52*r)
    top = (x - .16*r, y, z + r)
    rim = [(x + r*cos(phase + k*tau/6),
            y + .83*r*sin(phase + k*tau/6),
            z + rng.uniform(.14, .72)*r) for k in range(6)]
    for i, p in enumerate(rim):
        face((rim[i-1], p, top), rng.choice(palette[2:]))
        face((p, rim[i-1], bottom), palette[1])


FIR, BLUE_FIR, GOLD_FIR = '#354930', '#435838', '#986332'


def _canopy(rng, x, y, z, h, autumn, close):
    """Intersecting leaf cards, with a solid tapering bole on the near trees."""
    m = GOLD_FIR if autumn else rng.choice((FIR, FIR, BLUE_FIR))
    turn = rng.random()*tau
    width = h*rng.uniform(.408, .547)
    if close:
        cyl(x, y, z + h*.175, h*.012, h*.57, 'bark', n=7, top=h*.006)
    count = 3 if close else 2
    for i in range(count):
        a = turn + i*pi/count
        dx, dy = width*.5*cos(a), width*.5*sin(a)
        top = z+h*rng.uniform(.965,1.018)
        face(((x-dx,y-dy,z), (x+dx,y+dy,z), (x+dx,y+dy,top), (x-dx,y-dy,top)), m)


def _fir(rng, x, y, z, h, palette=SPRUCE):
    _canopy(rng, x, y, z, h, palette is LARCH, True)


def _meadow(rng, x, y, z, scale):
    # Small bent blades, often dotted with alpine daisies.
    for _ in range(7):
        a = tau*rng.random()
        h = scale * rng.uniform(.12, .42)
        xx = x + rng.uniform(-.22, .22)*scale
        yy = y + rng.uniform(-.22, .22)*scale
        tip = (xx + h*cos(a)*.68, yy + h*sin(a)*.68, z + h)
        dx, dy = h*sin(a)*.28, h*cos(a)*.28
        face(((xx+dx, yy-dy, z-.36), (xx-dx, yy+dy, z-.36), tip), rng.choice(TURF[1:]))
        if rng.random() < .18:
            xx, yy, zz = tip
            w = .17*h
            face(((xx-w, yy, zz), (xx, yy-w, zz+.02),
                  (xx+w, yy, zz), (xx, yy+w, zz+.02)), rng.choice(('linen', LARCH[-1])))


def _shore(rng, left, right, towers, gate=False, landing=False, outlet=None):
    """One cut of the rocky plinth. X follows the curtain wall, outwards is -Y."""
    p = rng.random()*8
    def width(x):
        w = (5.8 + .94*sin(x*.41 + p) + .6*sin(x*1.07) + 1.2*cos(x*.173 - p))
        for tx, r in towers:
            w = max(w, r + 2.1 - abs(x-tx)*.53)
        if gate:
            w = min(w, 2.8 + 1.32*(abs(x)-6))
        if outlet is not None:
            # Let the arches of the side bridges clear the shore.
            w = min(w, .52 + max(0,abs(x-outlet)-5.25)*1.63)
        return w

    def height(x, t):
        # Wind-scoured grass terraces above a steeper band of exposed rock.
        return (-.55 + .21*sin(.48*x+p) + .16*cos(x*.22) - .29*t
                - 4.9*max(0, t-.46)**1.63)

    count = round((right-left)*1.34)
    prev = None
    ends = []
    fractions = (-.02, .29, .49, .66, .76, .84, .94, 1.08, 1.22, 1.42)
    for i in range(count+1):
        x = left + (right-left)*i/count
        if 0 < i < count:
            x += rng.uniform(-.21, .21)
        d = width(x)
        strip = []
        for k,t in enumerate(fractions):
            xx = x + rng.uniform(-.13, .13) if 0 < i < count else x
            y = -d*(t + rng.uniform(-.035, .035))
            z = height(x,t) + rng.uniform(-.14,.14)
            if k == 0:
                y = .12
                z = -.06 if landing else z
            strip.append((xx, y, z))
        if i in (0,count):
            ends.append(strip)
        if prev:
            for k in range(len(strip)-1):
                if k < 3 or (k == 3 and rng.random() < .53):
                    colors = ('grass', TURF[1]) if k < 3 else TURF[:2]
                elif k < 6:
                    colors = (SHALE[2], SHALE[3], 'shade')
                elif k < 8:
                    colors = SHALE[1:3]
                else:
                    colors = SHALE[:2]
                _join(prev[k], prev[k+1], strip[k+1], strip[k],
                      rng.choice(colors), rng.choice(colors), rng.random() < .5)
        prev = strip
    for i, strip in enumerate(ends):
        # End caps stay under the gatehouse and corner outcrops.
        x = strip[0][0]
        edge = strip if i == 1 else strip[::-1]
        for a, b in zip(edge,edge[1:]):
            _join(a, b, (x, b[1], -8), (x, a[1], -8), SHALE[1])
    # Angular shelves, shoals and scree fans.
    for j in range(round((right - left)*(.58 if landing else .87))):
        x = rng.uniform(left, right)
        d = width(x)
        t = rng.uniform(.78, 1.25)
        r = rng.uniform(.65, 2.15)
        if outlet is not None and abs(x-outlet)<8.6:
            continue
        if gate and abs(x) < 8:
            r = min(r, abs(x)-5.6)
        _boulder(rng, x, -d*t, height(x,t)-.14, r, rng.uniform(.52, 1.55))
        if j % 2:
            for _ in range(rng.randrange(2, 5)):
                xx = x + rng.uniform(-1.8, 1.8)
                if gate and abs(xx) < 7:
                    continue
                rr = rng.uniform(.32, .94)
                _boulder(rng, xx, -d*1.27 - rng.uniform(.12,2.8), -4.62, rr, rr*.79, True)
    # An independent random stream leaves the shape and spacing of the original
    # rock gardens, bridge approaches and tree stands intact.
    cobbles = random.Random(round((left*283 + right*101 + p*751)))
    for _ in range(round((right-left)*.78)):
        xx = cobbles.uniform(left, right)
        if (gate and abs(xx)<9) or (outlet is not None and abs(xx-outlet)<9):
            continue
        yy = -width(xx)*1.32 - cobbles.uniform(.3,2.9)
        for _ in range(cobbles.randrange(3,8)):
            rr = cobbles.uniform(.105,.52)
            _cobble(cobbles, xx+cobbles.uniform(-1.18,1.18), yy+cobbles.uniform(-.76,.76),
                    rr*cobbles.uniform(.29,.86), rr)
    # Cluster the firs and keep the views of the main gate and towers open.
    occupied = []
    for _ in range(round((right-left)*(.18 if landing else .4))):
        x0 = rng.uniform(left, right)
        palette = LARCH if rng.random() < .22 else SPRUCE
        for j in range(3):
            x = x0 + rng.uniform(-2.4, 2.4)
            d = width(x)
            t = rng.uniform(.42, .69)
            if not (left+.6 < x < right-.6) or t*d < 2:
                continue
            if outlet is not None and abs(x-outlet)<8.1:
                continue
            if gate and abs(x) < 10.5:
                continue
            if any((x-tx)**2 + (d*t)**2 < (r+.73)**2 for tx,r in towers):
                continue
            if any((x-tx)**2 + (d*t-ty)**2 < 1.35**2 for tx,ty in occupied):
                continue
            occupied.append((x, d*t))
            h = rng.uniform(2.9, 6.7) * (1 if j == 0 else .73)
            _fir(rng, x, -d*t, height(x,t)-.32, h, palette)
    for _ in range(round((right-left)*.54)):
        x = rng.uniform(left, right)
        t = rng.uniform(.38, .8)
        d = width(x)
        if t*d < 1.3 or (outlet is not None and abs(x-outlet)<7.75):
            continue
        r = rng.uniform(.48, 1.05)
        palette = rng.choice((SPRUCE, TURF, TURF, LARCH))
        _shrub(rng, x, -t*d, height(x,t)-.13, r, palette)
        _shrub(rng, x + .77*r, -t*d-.3*r, height(x,t)-.19, .72*r, palette)
        _meadow(rng, x - .82*r, -t*d, height(x,t)-.02, 1.1)


def _island(rng):
    group('Lake | Rock gardens')
    for sign in (-1,1):
        with frame(0, -34):
            _shore(rng, *sorted((6.1*sign, 42*sign)),
                   [(6.12*sign,3.7), (23*sign,3.3), (42*sign,4.1)], True)
        with frame(42*sign, 4, 0, sign*pi/2):
            _shore(rng, -38, 38, [(-38,4.1), (-16*sign,3.3), (9*sign,3.3), (38,4.1)], outlet=-9*sign)
    with frame(0, 42, 0, pi):
        _shore(rng, -42, 42, [(-42,4.1), (-18,3.3), (18,3.3), (42,4.1)], outlet=0)
    for x in (-42,42):
        for y in (-34,42):
            for i in range(12):
                a = (i+.15)*pi/22.4
                r = rng.uniform(3.8, 5.6)
                xx = x + (r if x > 0 else -r)*cos(a)
                yy = y + (r if y > 0 else -r)*sin(a)
                _boulder(rng, xx, yy, -2.86, rng.uniform(1.8, 3.6), rng.uniform(1.2,2.3))
                _boulder(rng, 2*xx-x, 2*yy-y, -4.7, rng.uniform(.5,1.7), rng.uniform(.39,1.2), True)


def _distant_fir(rng, x, y, z, h, autumn=False):
    _canopy(rng, x, y, z, h, autumn, False)


def _landing(rng):
    """Rocky margins frame the broad, level southern headland."""
    import ridge
    group('Lake | Southern headland')
    for sign in (-1, 1):
        with frame(0, -75, 0, pi):
            _shore(rng, *sorted((6.1*sign, 45*sign)), [], gate=True, landing=True)
        with frame(45*sign, -113, 0, sign*pi/2):
            _shore(rng, -38, 38, [], landing=True, outlet=12*sign)
        for i in range(7):
            a = i*pi/12
            _boulder(rng, sign*(45+3.3*cos(a)), -75+3.3*sin(a), -2.78,
                     rng.uniform(2.1,3.7), rng.uniform(1.4,2.33))
    # The back of the headland rises gradually from the edge of the lawn.
    group('Lake | The southern woods')
    def ordinate(s):
        # Preserve the village edge and crest. Pull the reverse slope away
        # from the new canal and taper it below the water before y=-222.
        return -151-s+.27*max(0,s-42)

    def height(x, s):
        z = min(1, s/22)*max(0, 24 + 6*sin(x*.28) + 4*cos(.22*x+.27*s)
                              + 8*cos(.07*x-.13*s))
        natural = (z - max(0,abs(x) - (45 + s*.37))*2 - .12
                   - max(0,s-52)*1.91)
        return ridge.grade(x,ordinate(s),natural)
    prev = None
    for i in range(31):
        s = i*2.6
        strip = []
        for j in range(-27,28):
            x = j*(1.96 + s*.016)
            strip.append((x, ordinate(s), height(x,s)))
        if prev:
            for j in range(len(strip)-1):
                m = rng.choice(('grass','grass',TURF[0])) if i < 7 else rng.choice((TURF[0],SPRUCE[1]))
                _join(prev[j], strip[j], strip[j+1], prev[j+1], m)
        prev = strip
    for i in range(29):
        x = rng.uniform(-45,45)
        s = rng.uniform(2.35,6)
        if not ridge.clear_of_trail(x,ordinate(s),3.2):
            continue
        _fir(rng, x, -151-s, height(x,s)-.68, rng.uniform(4,9),
             rng.choice((SPRUCE, SPRUCE, LARCH)))
    for i in range(90):
        x = rng.uniform(-45,45)
        s = rng.uniform(1.37,2.36)
        if not ridge.clear_of_trail(x,ordinate(s),1.5):
            continue
        _shrub(rng, x, -151-s, height(x,s)-.26, rng.uniform(.8,1.4),
               rng.choice((TURF, SPRUCE, LARCH)))
    for i in range(379):
        s = rng.uniform(6,52)
        x = rng.uniform(-46-s*.25,46+s*.25)
        if not ridge.clear_of_trail(x,ordinate(s),4.6):
            continue
        _distant_fir(rng, x, ordinate(s), height(x,s)-.71, rng.uniform(5.5,13),
                     rng.random()<.17)
    # The new southern promenades see the previously distant reverse side of
    # both shoulders. Continue the existing contour seamlessly below the lake.
    cliffs = random.Random(525)
    for side in (-1,1):
        prior = None
        for i in range(31):
            s = i*2.6
            edge = 27*(1.96+s*.016)
            h = height(side*edge,s)
            y = ordinate(s)
            reach = 8 + 2.1*sin(.36*s) + 1.64*cos(.69*s)
            if s<32:
                reach = min(reach,66.9-edge + max(0,s-28)*2.3)
            fan = [(side*edge, y, h)]
            for t in (.22,.48,.73,1):
                x = side*(edge+reach*t)
                relief = cliffs.uniform(-1.08,1.08)*sin(pi*t)
                z = h + (-5.6-h)*t**1.48 + relief
                fan.append((x,y+cliffs.uniform(-.39,.39),z))
            if prior:
                for j in range(4):
                    m = ('grass','shade',SHALE[2],SHALE[0])[j]
                    corners = (prior[j],fan[j],fan[j+1],prior[j+1])
                    _join(*(corners if side>0 else corners[::-1]),m,flip=bool((i+j)%2))
            prior=fan
            if h>-4.5 and (s>30 or edge+reach<65.7):
                _boulder(cliffs,side*(edge+.76*reach),y,-4.89,
                         cliffs.uniform(.9,2.6),cliffs.uniform(.93,2.61))
                for _ in range(7):
                    _cobble(cliffs,side*(edge+.87*reach+cliffs.uniform(-.92,.92)),
                            y+cliffs.uniform(-1.36,1.36),cliffs.uniform(.2,.64),
                            cliffs.uniform(.28,.94))

    def ground(x,y):
        t = -151-y
        s = t if t <= 42 else 42+(t-42)/.73
        return max(-6.,height(x,s))
    ridge.build(ground)


def _noise(x, y, seed):
    """Continuous gradient noise in world space, also continuous at the ring seam."""
    import numpy as np
    vectors = np.random.default_rng(seed).uniform(0, tau, (192, 192))
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    dx, dy = x-ix, y-iy
    def dot(u, v):
        a = vectors[(ix+u)%192, (iy+v)%192]
        return (dx-u)*np.cos(a) + (dy-v)*np.sin(a)
    sx = dx**3*(10-15*dx+6*dx**2)
    sy = dy**3*(10-15*dy+6*dy**2)
    return 1.61*((1-sy)*((1-sx)*dot(0,0)+sx*dot(1,0)) +
                 sy*((1-sx)*dot(0,1)+sx*dot(1,1)))


def _folds(x, y, wavelength, seed):
    return sum(weight*_noise(x/scale, y/scale, seed+i) for i,(weight,scale) in
               enumerate(((1,wavelength),(.51,wavelength*.493),
                          (.25,wavelength*.237),(.12,wavelength*.117))))


def _grid(x, y, z):
    # Strip array data down to native floats for the Blender/glTF path.
    return [[tuple(p) for p in zip(*rows)] for rows in zip(x.tolist(),y.tolist(),z.tolist())]


def _forest(rng):
    """Lake shore with small inlets, glades, and stands of fir on the gentler slopes."""
    import numpy as np
    n, steps = 1088, 38
    # The individual sections have tight bounds for real-time frustum culling.
    def sector(index):
        group('Alps | Wooded shore %02d' % (index*16//n))
    theta = (np.arange(n)[:,None]+.11)*tau/n
    t = np.linspace(0,1,steps+1)[None,:]
    cx, cy = np.cos(theta), np.sin(theta)
    # Include the longest outliers of the wave-cut bench in the clearance.
    start = np.maximum(758, 792 + 24*np.cos(theta*5) + 38*_folds(cx,cy,.22,150))
    span = 190 + 24*np.sin(5*theta)
    r = start + span*t
    x, y = r*cx, r*cy
    slopes = _folds(x,y,121,113)
    crest = .43 + .091*np.sin(theta*8) + .12*_noise(cx*8,cy*8,56)
    belt = np.minimum(t/crest, (1-t)/(1-crest))
    hills = 48 + 17*np.sin(4*theta+.7) + 32*slopes
    coast = _folds(x, y, 45, 104)
    z = (-10 + np.clip(t/.095,0,1)*12 + np.maximum(belt,0)**1.45*hills
         + np.minimum(1,t*13)*(3.92*coast + 1.36*_noise(x/14,y/14,203))
         - 142*np.maximum(0,t-.88))
    grid = _grid(x,y,z)
    woods = (_folds(x,y,38,80) + .67*_noise(x/19,y/19,211)).tolist()
    gold = _noise(x/51,y/51,26).tolist()
    # A discontinuous wave-cut bench and small shoals give the foot of the
    # hills a worn shoreline. Keep the irregular islands outside the ferry lanes.
    beach = random.Random(114)
    for index, strip in enumerate(grid):
        if index%(n//16)==0:
            sector(index)
        a = index*tau/n
        if beach.random() > .33+.18*sin(15*a)+.14*cos(28*a):
            continue
        for _ in range(beach.randrange(3,7)):
            radius = beach.uniform(.76,3.36)
            rr = float(start[index,0])+beach.uniform(-6,11)
            angle = a+beach.uniform(-.015,.015)
            bx, by = rr*cos(angle), rr*sin(angle)
            _boulder(beach,bx,by,-4.76,
                     radius, radius*beach.uniform(.51,1.18), wet=beach.random()<.55)
            if beach.random()<.45:
                for _ in range(beach.randint(2,5)):
                    _cobble(beach,bx+beach.uniform(-3.8,3.8),by+beach.uniform(-3.8,3.8),
                            beach.uniform(.12,.62), beach.uniform(.28,1.08))
    for i, outer in enumerate(grid):
        if i%(n//16)==0:
            sector(i)
        inner = grid[i-1]
        for j in range(steps):
            a,b,c,d = inner[j],inner[j+1],outer[j+1],outer[j]
            relief = max(a[2],b[2],c[2],d[2])-min(a[2],b[2],c[2],d[2])
            low = min(a[2],d[2])
            patch = woods[i][j]
            if low < -1:
                m = SHALE[1] if low < -5 else ('gravel' if relief < 2.8 else SHALE[2])
            elif relief > 5.6:
                m = SHALE[2] if relief > 9 else 'shade'
            elif patch < -.39:
                m = 'grass' if patch < -.53 else TURF[0]
            else:
                m = '#435a3c' if patch > .07 else '#516546'
            _join(a,b,c,d,m)
            if j < 1 or j > 26 or relief > 6.2:
                continue
            # Barycentric placement on the actual triangles prevents floating roots.
            density = (1.65 + 2.38*patch) * (1 if j < 21 else .46)
            for _ in range(max(0,int(density+rng.random()))):
                u,v = rng.random(),rng.random()
                weights = (1-u,u-v,v,0) if u>v else (1-v,0,u,v-u)
                tx,ty,tz = (sum(w*p[k] for w,p in zip(weights,(a,b,c,d))) for k in range(3))
                if tz < -2.43:
                    continue
                height = rng.uniform(7.5,19.2)*(1-.4*max(0,j-17)/10)
                _distant_fir(rng,tx,ty,tz-.27,height,gold[i][j]>.51 and rng.random()<.41)


def _snow_edge(triangle, heights, rock, snow):
    """Cut the snowline through a triangle instead of colouring the whole face.

    Entries of heights are signed distances to the local snow accumulation line.
    Always interpolate from the lower endpoint for bitwise-identical edges.
    """
    covered, bare = [], []
    for i, p in enumerate(triangle):
        a, b = heights[i-1], heights[i]
        if (a>0) != (b>0):
            left,right = (triangle[i-1],p) if a<=0 else (p,triangle[i-1])
            t = abs(min(a,b)/(b-a))
            cross = tuple(x+t*(y-x) for x,y in zip(left,right))
            covered.append(cross)
            bare.append(cross)
        (covered if b>0 else bare).append(p)
    if len(covered)>=3: face(covered,snow)
    if len(bare)>=3: face(bare,rock)


def _range(far):
    """Two overlapping alpine chains. Snow follows local slope and accumulation."""
    import numpy as np
    label = 'High summits' if far else 'Slate ridge'
    n,steps = (1584,83) if far else (976,54)
    seed = 214 if far else 504
    theta = np.arange(n)[:,None]*tau/n
    t = np.linspace(0,1,steps+1)[None,:]
    cx, cy = np.cos(theta),np.sin(theta)
    start = 926 if far else 820
    span = 366 if far else 274
    r = start + span*t
    x,y = r*cx,r*cy
    # Variable ridge height, discontinuous saddles and several subsidiary peaks.
    spine = .541 + .078*_folds(cx,cy,.34,seed+12) + .061*np.sin(theta*6+.5)
    crest = np.minimum(t/spine,(1-t)/(1-spine))
    profile = _folds(cx,cy,.261,seed+22)
    amplitude = (198 if far else 103) + profile*(63 if far else 39)
    amplitude += (20 if far else 15)*np.cos(6*theta+seed*.1)
    # Weathered buttresses and glacial gullies. Coarser noise bends the folds.
    drift = _folds(x,y,138,seed+3)
    u, v = x+drift*14,y-drift*10
    weight = np.sin(pi*t)**.68
    # Ridges are elongated in the downhill direction. Smaller, branching
    # channels vary in width as material accumulates near the valley floor.
    aspect = _folds(x,y,73,seed+16)
    q = 1. - .38*t + .004*aspect
    ribs = np.abs(_noise(u*q/66,v*q/66,seed+6))
    furrows = np.abs(_noise(u*q/23,v*q/23,seed+7))
    terrain = (drift*14 + 20 - ribs*36 - furrows*11
               + 3.6*_noise(x/25,y/25,seed+8) + 1.34*_noise(x/11,y/11,seed+9))
    z = (-17 + amplitude*np.maximum(0,crest)**1.29
         + weight*terrain*(1 if far else .7))
    z = np.where(z>240,240 + 19*np.tanh((z-240)/19),z)
    grid = _grid(x,y,z)
    # Snow remains on shallow slopes and reaches deep into the gullies.
    # The circumferential derivative wraps continuously across the seam.
    radial = np.gradient(z,span/steps,axis=1)
    arc = (np.roll(z,-1,axis=0)-np.roll(z,1,axis=0))/(2*tau*r/n)
    grade = np.hypot(radial,arc)
    melt = np.clip((grade-.64)*38,-8,65)
    ice = (z - 131 - _folds(x,y,82,seed+33)*14 + 16*furrows - melt).tolist()
    moraines = (_folds(x,y,98,seed+39) + .5*grade).tolist()
    for i, right in enumerate(grid):
        if i%(n//16)==0:
            group('Alps | %s %02d' % (label,i*16//n))
        left = grid[i-1]
        for j in range(steps):
            a,b,c,d = left[j],left[j+1],right[j+1],right[j]
            elevation = .25*(a[2]+b[2]+c[2]+d[2])
            sediment = moraines[i][j]
            if elevation<30 and sediment<.5 and not far:
                m = '#41554b'
            elif elevation<55 and sediment<.67 and not far:
                m = 'grass'
            elif elevation<78 and sediment<.23:
                m = 'shade'
            elif sediment < -.29:
                m = SCREE[2]
            elif sediment > 1.05:
                m = SCREE[0]
            else:
                m = SCREE[1]
            snow = SNOW[2] if elevation>183 else SNOW[1]
            levels = (ice[i-1][j],ice[i-1][j+1],ice[i][j+1],ice[i][j])
            # Connect the less steep diagonal, avoiding arbitrary creases.
            flip = abs(a[2]-c[2])>abs(b[2]-d[2])
            if min(levels)>0 or max(levels)<=0:
                _join(a,b,c,d,snow if levels[0]>0 else m,flip=flip)
            else:
                p,q,s,w = levels
                if flip:
                    _snow_edge((a,b,d),(p,q,w),m,snow)
                    _snow_edge((d,b,c),(w,q,s),m,snow)
                else:
                    _snow_edge((a,b,c),(p,q,s),m,snow)
                    _snow_edge((a,c,d),(p,s,w),m,snow)


def build():
    _island(random.Random(972))
    _landing(random.Random(147))
    _forest(random.Random(617))
    _range(False)
    _range(True)


def _bake_foliage(kind, output):
    """Paint a stand-alone botanical card. Regenerate with system Python and Pillow."""
    from PIL import Image, ImageDraw
    rng = random.Random((671, 871, 271)[kind])
    w, h = 2048, 4096
    canvas = Image.new('RGBA', (w,h))
    pen = ImageDraw.Draw(canvas)
    green = ((61,91,52), (66,99,82), (174,113,40))[kind]
    def color(v):
        return tuple(max(0,min(255,int(c*v))) for c in green)
    def proj(x,z):
        return (w*.5 + h*x, h*(1-z))
    def line(a,b,c,r):
        pen.line((a,b), fill=c, width=max(1,round(r*h)))
    def bole(z):
        return (.002*sin(16*z+.2) + .0025*sin(9*z))*z
    def shoot(x,z,dx,dz,r,brightness):
        # A leading twig and two ranks of smaller side shoots.
        origin = proj(x,z)
        line(origin,proj(x+dx,z+dz),color(brightness*.74),r*.29)
        for side in (-1,1):
            for k in range(5):
                t = k*.196 + rng.uniform(.02,.22)
                u = (1-.72*t)*rng.uniform(.4,1.07)
                sx = x + dx*t
                sz = z + dz*t
                vx = r*u*(side*.67 + dx*18)
                vz = r*u*(rng.uniform(.45,1.1) + dz*17)
                line(proj(sx,sz),proj(sx+vx,sz+vz),
                     color(brightness*rng.uniform(.8,1.1)), r*(.22-.09*t))
    # Lowest dry twigs, then upward-turning tiers of evergreen foliage.
    branches = []
    phase = rng.uniform(0,tau)
    count = (37, 43, 35)[kind]
    for i in range(count):
        phase += 2.39
        z0 = .081 + (i+rng.uniform(-.26,.26))*(.881/count)
        base = (.212, .175, .196)[kind]*(1-z0)**(.72 if kind == 1 else .64)
        base *= .8 + .2*min(1,z0*4.3)
        for j in range(7):
            a = phase + j*tau/7 + rng.uniform(-.27,.27)
            if rng.random() < .14 and z0 < .72:
                continue
            reach = base*rng.uniform(.72,1.17)
            z = z0+reach*rng.uniform(-.077,.077)
            branches.append((sin(a),cos(a),z,reach))
    def branch(depth,xdir,z0,r):
        z0 = min(z0,.97)
        s = rng.uniform(-.43,.03) + .36*z0
        dry = z0 < .159 and rng.random() < .62
        if dry:
            r *= .67
            s -= .41
        phase = rng.random()*tau
        hue = rng.uniform(.85,1.09)*(.75+.42*z0)
        last = proj(bole(z0),z0)
        steps = max(8,round(13*r/.16))
        for k in range(1,steps+1):
            t = k/steps
            x = bole(z0)+r*(t*xdir+.028*sin(t*9+phase))
            z = z0 + r*(s*t + .36*t*t*t + .021*sin(t*11+phase) - .115*depth*t)
            p = proj(x,z)
            line(last,p,(69,56,41),r*.022*(1.13-t))
            last = p
            if t < .11:
                continue
            for side in (-1,1):
                length = r*rng.uniform(.14,.4)*(1.08-.68*t)
                vx = length*(xdir*.77 + side*depth)
                vz = length*(rng.uniform(-.75,.09)+.57*z0+.34*t)
                line(p,proj(x+vx,z+vz),(71,60,42),.0012)
                if dry:
                    continue
                light = hue*(.68+.43*t + .19*depth + rng.uniform(-.13,.26))
                for step in (0,.24,.51,.76,1):
                    tx = x + step*vx
                    tz = z + step*vz
                    rad = (.004 + .039*r)*rng.uniform(.83,1.2)
                    shoot(tx,tz,rad*(xdir + rng.uniform(-1.2,1.2)),
                          rad*rng.uniform(.2,1.75), rad, light*(.8+.49*step))
    branches.sort(key=lambda item:item[0])
    for b in branches:
        if b[0] < 0:
            branch(*b)
    for i in range(160):
        z = i/162
        radius = .014*(1.01-z)**.84
        a,b = proj(bole(z),z), proj(bole(z+1/162),z+1/162)
        line(a,b,(57,44,32),radius)
        line((a[0]-radius*h*.18,a[1]),(b[0]-radius*h*.18,b[1]),
             rng.choice(((99,80,57),(102,80,56),(115,93,69))),radius*.49)
    for b in branches:
        if b[0] >= 0:
            branch(*b)
    for i in range(48):
        z = .91+.074*(i/48)
        shoot(bole(z), z, rng.uniform(-.016,.016)*(1-i/48), .012, .004, 1.36)
    # Give transparent texels a matching matte, preserving the canopy at smaller mip levels.
    image = canvas.resize((1024,2048),Image.Resampling.LANCZOS)
    matte = Image.new('RGBA',image.size,green)
    matte.paste(image,mask=image.getchannel('A'))
    matte.putalpha(image.getchannel('A'))
    matte.save(output)


if __name__ == '__main__':
    from pathlib import Path
    for idx, name in enumerate(('fir','spruce','larch')):
        _bake_foliage(idx, Path(__file__).parent/'maps'/(name+'.png'))
