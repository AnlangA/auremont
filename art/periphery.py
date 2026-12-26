"""Uninhabited lake skerries, remnants of the old signal viaduct and pine stands."""
from atelier import *
from random import Random

WATER = -4.5
FIRS = ('#435838', '#354930', '#354930', '#435838', '#986332')
LICHEN = ('#526c47', '#69824a', '#819651', '#a2ac59')


def _conifer(rng, x, y, z, height):
    # The outer trees use the same botanical crown maps as the mainland.
    tone, phase = rng.choice(FIRS), rng.random()*pi
    half = height*rng.uniform(.178, .258)
    dx, dy = rng.uniform(-.06,.07)*height, rng.uniform(-.05,.05)*height
    g = z - height*.07
    if height>6:
        beam((x,y,g-.35), (x+dx*.67,y+dy*.67,g+height*.67),
             height*.017,'bark',5,height*.006)
    for i in range(3):
        a = phase + pi*i/3
        u,v = cos(a)*half, sin(a)*half
        top = g + height*rng.uniform(.968, 1.0)
        face([(x-u,y-v,g), (x+u,y+v,g),
              (x+u+dx,y+v+dy,top), (x-u+dx,y-v+dy,top)],tone)


def _crag(rng,x,y,z,width,h,angle,moss):
    # Sheared pentagonal blocks, each with its own fault slope and gravel cap.
    n = rng.randint(5,7)
    ld = rng.uniform(.45,.84)
    shear = rng.uniform(-.22,.22)
    slope = rng.uniform(-.28,.28)
    s,c = sin(angle),cos(angle)
    rim,above,cap = [],[],[]
    for i in range(n):
        a = (i + rng.uniform(-.145,.145))*tau/n
        u,v = cos(a)*width, sin(a)*width*ld
        X,Y = c*u-s*v, s*u+c*v
        rim.append((x+X, y+Y, z-h*.84))
        above.append((x+X*.91+shear*c*width,y+Y*.91+shear*s*width,z+h*(.42+slope*u/width)))
        cap.append((x+X*.69+shear*c*width,y+Y*.69+shear*s*width,z+h*(.65+slope*u/width)))
    material = rng.choice(('rock','rock','#596770','#475762','#6d7475'))
    for i in range(n):
        face([rim[i-1],rim[i],above[i],above[i-1]],material)
        face([above[i-1],above[i],cap[i],cap[i-1]],material)
    face(cap,rng.choice(LICHEN) if moss else material)


def _pier(rng,x,h):
    # Alternating bond and receding weather mouldings. No closed building.
    k = int(h/.605)
    for i in range(k):
        offset = rng.uniform(-.026,.026)
        w = 1.95-.56*i/k
        box(x+offset,0,.3025+i*.605,w,w*.87,.598,
            rng.choice(('rock','shade','stone','stone')),offset)
    z = k*.605
    for delta, width, thick, m in [(0,1.47,.22,'stone'),(.18,1.66,.17,'light'),
                                 (.34,1.82,.18,'shade'),(.48,1.94,.138,'stone')]:
        box(x,0,z+delta,width,width*.9,thick,m)
    for s in (-1,1):
        box(x+s*.824,0,.92,.53,1.07,2.2,'shade')
        box(x+s*.824,0,2.04,.56,1.13,.12,'light')
    return z+.546


def _keystones(x,z,left,right):
    """Surviving stretch of a thirteen-stone arch, including eroded breaks."""
    for i in range(left,right):
        a,b = (i+.015)*pi/13,(i+.985)*pi/13
        r = 3.36 if i!=6 else 3.54
        poly=[(x+d*cos(t),z+d*sin(t)) for d,t in ((2.65,a),(r,a),(r,b),(2.65,b))]
        m = 'light' if i in (1,6,11) else 'stone'
        solid(poly,-.63,.63,m)
        for y in (-.65,.65):
            poly=[(x+d*cos(t),z+d*sin(t)) for d,t in ((r-.13,a),(r,a),(r,b),(r-.13,b))]
            solid(poly,y-.036,y+.036,'shade')


def _signal(rng,z,variant):
    # The isolated pieces suggest the route of an old arcade across the lake.
    with frame(0,0,z):
        if variant=='span':
            h = _pier(rng,-3.45,5.62)
            _pier(rng,3.45,5.62)
            _keystones(0,h,0,13)
            _keystones(6.9,h,9,13)
            _keystones(-6.9,h,0,2)
            for j in range(-2,3):
                box(j*1.035,0,h+3.56,1.02,1.46,.46,'stone')
            box(-.25,0,h+3.84,3.6,1.66,.18,'light')
            for j in range(-2,2):
                box(j*.79,0,h+4.08,.78,1.24,.37,'rock')
        elif variant=='flame':
            h = _pier(rng,0,7.49)
            for k in range(4):
                with frame(0,0,h,pi*k/2):
                    box(0,-.73,.09,1.29,.25,.2,'shade')
                    beam((-.5,-.54,0),(-.77,-.77,1.41),.067,'iron',5)
            cyl(0,0,h+.56,.33,.88,'copper',10,.9)
            cyl(0,0,h+1.06,.98,.15,'iron',10)
            cyl(0,0,h+1.2,.85,.22,'glow',10,.54)
            for j in range(8):
                u,v = .47*sin(j*2.4),.49*cos(j*2.4)
                beam((u,v,h+1.16),(u+.32,v,h+rng.uniform(1.5,2.27)),
                     .215,'glow',5,.012)
            _pier(rng,3.45,2.92)
            _pier(rng,-3.45,1.26)
        else:
            _pier(rng,-3.45,2.22)
            h=_pier(rng,3.45,4.87)
            _keystones(0,h,0,4)
            _keystones(6.9,h,11,13)
        for j in range(12):
            a = j*tau/12
            box(rng.uniform(-4,4),rng.choice((-1,1))*rng.uniform(1.65,2.44),
                rng.uniform(-.13,.035),rng.uniform(.4,1.27),.54,.56,'shade',a)


def _islet(rng,width,depth,height,ruin):
    phase,slant = rng.uniform(0,tau),rng.uniform(0,tau)
    def rim(a):
        return 1+.122*sin(3*a+phase)+.086*cos(5*a+slant)+.059*cos(9*a-phase)+.035*sin(16*a)
    def land(a,t,noise):
        d = rim(a)*t
        u,v = cos(a)*d,sin(a)*d
        # A flattish summit, a broken scarp and a sloping shingle beach.
        upper= .19 if ruin else .09
        k=max(0,(t-upper)/(1-upper))
        alt=height*(1-k**1.65)-.74*k
        alt+=height*min(t,.86)*(.098*sin(a*4+slant)+.101*cos(3*a+phase)+noise)
        if ruin and t<.59: alt=max(alt,height-.28)
        return (u*width+v*v*.15*width,v*depth+u*u*.23*depth,alt)
    n = 43
    prev = [(0,0,height)]*n
    for band,t in enumerate((.13,.235,.341,.43,.53,.61,.685,.766,.82,.875,.926,.971,1.04,1.15)):
        row = []
        for i in range(n):
            a=(i+rng.uniform(-.28,.28))*tau/n
            row.append(land(a,t+rng.uniform(-.023,.023),rng.uniform(-.142,.142)))
        for i in range(n):
            a,b,c,d = prev[i-1],row[i-1],row[i],prev[i]
            for tri in (((a,b,c),(a,c,d)) if band else ((a,b,c),)):
                if band>=12: m='#475762'
                elif band>=10: m='rock'
                elif band>=6: m=rng.choice(('grass','rock','rock','rock','#6d7475'))
                elif band>=4: m=rng.choice(('grass','grass','grass','rock'))
                else: m='grass'
                face(tri,m)
                if band>=11: continue
                # Decorate barycentric points of the actual terrain, avoiding floating trees.
                u,v = rng.random(),rng.random()
                if u+v>1: u,v=1-u,1-v
                x,y,z=[(1-u-v)*a0+u*b0+v*c0 for a0,b0,c0 in zip(*tri)]
                if ruin and abs(x)<5.25 and abs(y)<2.45: continue
                if z<-.23: continue
                density = .07+.045*cos(.56*x+phase)*sin(.34*y)
                if band<=8 and rng.random()<density:
                    h = rng.uniform(3.9,11.8)*(1.08-band*.044)
                    _conifer(rng,x,y,z-.13,h)
                elif band>=4 and rng.random()<.08:
                    _crag(rng,x,y,z,rng.uniform(.44,1.84),rng.uniform(.31,2.59),slant+rng.uniform(-.39,.39),band<=7)
                elif rng.random()<.068:
                    a=rng.uniform(0,tau)
                    w=rng.uniform(.2,.72)
                    for j in (0,pi/2):
                        u,v=w*cos(a+j),w*sin(a+j)
                        face([(x-u,y-v,z-.32),(x+u,y+v,z-.32),
                              (x+u,y+v,z+w*1.4),(x-u,y-v,z+w*1.4)],'#50723b')
        prev=row
    for i in range(43):
        a = rng.random()*tau
        x,y,z=land(a,rng.uniform(.84,1.16),0)
        _crag(rng,x,y,max(-.25,z),rng.uniform(.62,2.33),rng.uniform(.44,2.4),a+.95,i%3==0)
    if ruin: _signal(rng,height-.34,ruin)


def build():
    rng = Random(6141)
    # (Easting, northing, rock width and depth radii, summit above water, heading)
    groups = [
        ('Cormorant',-344,-83,12,8,6.8,1.17,'span'),
        ('Long pine',-348,-37,20,5.1,4.3,1.29,None),
        ('Blue shoal',-343,24,9,12,3.9,.32,None),
        ('Far reach',-345,86,16,9,8.4,-1.13,'flame'),
        ('Heron',343,-85,14,8,4.7,1.66,None),
        ('Split rock',345,-39,14,10,9.2,1.17,'broken'),
        ('Crown rock',347,31,18,9,6.3,1.87,'flame'),
        ('North reef',346,95,9,11,4.8,2.02,None),
        ('Saint Cyprien',-100,346,21,10,10.8,-.32,'broken'),
        ('Fellstone',-57,347,10,8,6.2,.77,None),
        ('Larch',18,340,19,8,5.1,.33,None),
        ('Haven',79,346,15,11,8.7,-.26,'span'),
        ('Herald',109,338,9,8,3.4,.42,None)]
    for name,x,y,w,d,h,a,remnant in groups:
        group('Skerries • '+name)
        with frame(x,y,WATER,a): _islet(rng,w,d,h,remnant)
