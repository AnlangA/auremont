"""Timber switchbacks over the wooded ridge between Abbey Vale and the south bank."""
import json
from math import atan2, ceil, cos, hypot, pi, sin
from pathlib import Path

from atelier import beam, block, box, cyl, face, flag, frame, group, lantern
import stairs

# Both the printed atlas and the traversal check use these landing centres.
ROUTE = json.loads(Path(__file__).with_name('ridge.json').read_text())
HALF = 1.30
SUMMIT = max(point[2] for point in ROUTE)


def _size(z):
    if z == 0:
        return 0.
    return 2.70 if z == SUMMIT else HALF


def _flights():
    for start, end in zip(ROUTE, ROUTE[1:]):
        (x, y, z), (u, v, top) = sorted((start, end), key=lambda p: p[2])
        length = hypot(u-x, v-y)
        dx, dy = (u-x)/length, (v-y)/length
        run = length - _size(z) - _size(top)
        yield x+dx*_size(z), y+dy*_size(z), z, dx, dy, run, top-z


FLIGHTS = list(_flights())


def grade(x, y, height):
    """Cut the hillside back at the stair stringers, keeping the native valleys."""
    for u, v, z, dx, dy, run, rise in FLIGHTS:
        along = (x-u)*dx + (y-v)*dy
        across = abs((y-v)*dx - (x-u)*dy)
        if across > 6 or not -6 < along < run+6:
            continue
        distance = max(across, -along, along-run)
        pitch = z + min(1, max(0, along/run))*rise
        height = min(height, pitch-.65 + 2.15*max(0, distance-3.65))
    return height


def clear_of_trail(x, y, radius):
    for u, v, _, dx, dy, run, _ in FLIGHTS:
        along = min(run, max(0, (x-u)*dx + (y-v)*dy))
        if hypot(x-u-along*dx, y-v-along*dy) < HALF + radius:
            return False
    return True


def _trestle(y, z, half, foot):
    """Paired stone shoes, diagonal tension members and a capped oak bent."""
    if z-foot < .48:
        return
    spread = half-.19
    for s in (-1, 1):
        x = s*spread
        box(x,y,(foot+z)/2-.1,.25,.27,z-foot-.2,'timber')
        box(x,y,foot+.18,.54,.56,.94,'rock')
        box(x,y,foot+.59,.57,.59,.14,'shade')
    box(0,y,z-.22,2*half+.15,.29,.23,'oak')
    bays = ceil((z-.25-foot)/3.8)
    for i in range(bays):
        base = foot+i*(z-.25-foot)/bays
        head = foot+(i+1)*(z-.25-foot)/bays
        box(0,y,base,2*half,.28,.17,'timber')
        for side in (-1, 1):
            beam((-side*spread,y+side*.15,base),(side*spread,y+side*.15,head),.092,'oak',6)


def _rose():
    """Inlaid wind rose, with the longest point facing the castle."""
    cyl(0,0,.003,1.81,.018,'timber',48)
    cyl(0,0,.009,1.69,.019,'gold',48)
    cyl(0,0,.015,1.64,.02,'navy',48)
    for i in range(16):
        with frame(0,0,.029,i*pi/8):
            reach = 1.54 if i%4==0 else 1.23 if i%2==0 else .86
            for s in (-1, 1):
                face([(0,0,0),(s*.113,.54,0),(0,reach,0)],'light' if s>0 else 'gold')
    cyl(0,0,.027,.27,.021,'copper',24)
    cyl(0,0,.031,.18,.024,'gold',24)


def _landing(previous, p, following, ground):
    x,y,z = p
    edge = _size(z)
    with frame(x,y,z):
        stairs.gallery(0,0,0,2*edge,2*edge)
        for s in (-1,1):
            _trestle(s*(edge-.24),0,edge,ground(x,y+s*(edge-.24))-z-1.)
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            connected = any((u-x)*dx+(v-y)*dy > 0 for u,v,_ in (previous,following))
            with frame(0,0,0,atan2(-dx,dy)):
                if connected:
                    for s in (-1,1):
                        stairs.rail((s*HALF,edge,0),(s*edge,edge,0))
                else:
                    stairs.rail((-edge,edge,0),(edge,edge,0))
                    box(0,edge,.56,2*edge,.07,.33,'oak')
        cyl(edge,edge,1.21,.085,.65,'timber',8)
        lantern(edge,edge,1.74)
        if z == SUMMIT:
            _rose()
            flag(-edge,-edge,.97,.86)


def build(ground):
    group('Ridge • Abbey switchbacks')
    for x,y,z,dx,dy,run,rise in FLIGHTS:
        with frame(x,y,z,atan2(-dx,dy)):
            stairs.flight(0,0,0,0,2*HALF,run,rise)
            for side in (-HALF,HALF):
                beam((side,0,-.15),(side,run,rise-.15),.144,'timber',6)
                # A continuous kickboard keeps a sideways walker on the stairs.
                face([(side,0,.34),(side,run,rise+.34),
                      (side,run,rise+.75),(side,0,.75)],'oak')
            bays = ceil(run/4.8)
            for k in range(1,bays):
                t = k/bays
                foot = ground(x+dx*t*run,y+dy*t*run)
                _trestle(t*run,t*rise,HALF,foot-z-1.4)
    for i in range(1,len(ROUTE)-1):
        _landing(ROUTE[i-1], ROUTE[i], ROUTE[i+1], ground)

    # Ground-level collision ends under the first treads. From there the
    # player follows rendered steps and landings, clear of the water below.
    for y,side in ((ROUTE[0][1],-1),(ROUTE[-1][1],1)):
        block(0,y+side*1.45,HALF*2+.22,.2)
        for x in (-HALF,HALF):
            block(x,y+side*.73,.18,1.68)
            cyl(x,y,1.06,.11,2.22,'timber',8)
            lantern(x,y,2.29)
    for side in (-1,1):
        block(side*2.46,-224,2.32,.55)
        box(side*2.46,-224,.12,2.32,.56,.43,'basalt')
        stairs.rail((side*HALF,-224,.26),(side*3.61,-224,.26))
