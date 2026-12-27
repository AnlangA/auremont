"""The two hollow towers flanking the High Citadel's entrance."""
from math import pi

import atelier
from atelier import banner, beam, block, box, cyl, frame, group, lantern, lights, solid, trim
import citadel as gothic
import dressing_crown as fittings
from palace import shell
import stairs

LEVELS = (.047, 5.64, 11.55, 16.8, 22.2, 27.4, 32.6, 37.8)
RADIUS = 7.19
WALL = .58
INNER = 6.31  # The central nave's exterior wall sits 15.44 m from the centre.
STAIR_END = 3.74


def _levels(side):
    return LEVELS + ((43.82 if side < 0 else 40.71),)


def _inner_wall(side, height):
    # Leave full-depth arches where the towers join the nave. Only the lowest
    # storey participates in the 2D collision grid.
    with frame(-side*INNER, 0, 0, -side*pi/2):
        levels = _levels(side)
        for i, (z,top) in enumerate(zip(levels,levels[1:])):
            if i not in (0, 4, 5, 6):
                box(0, WALL/2, (z+top)/2, RADIUS*2, WALL, top-z, 'rock')
                continue
            x = 4.54*side if i == 0 else 0
            width = 2.5 if i == 0 else 2.8
            for left, right in ((-RADIUS, x-width/2), (x+width/2, RADIUS)):
                box((left+right)/2, WALL/2, (z+top)/2, right-left, WALL, top-z, 'rock')
                if i == 0:
                    block((left+right)/2, WALL/2, right-left, WALL)
            head = atelier._arc(x,z+3.8-width/2,width/2,12)
            solid([(x-width/2,top),(x+width/2,top)]+head,0,WALL,'rock')
            trim(x,WALL,z,width,3.8,.25,.19,'light')
            trim(x,WALL+.09,z,width,3.8,.12,.052,'gold')
        top = levels[-1]
        box(0, WALL/2, (top+height)/2, RADIUS*2, WALL, height-top, 'rock')


def _lancet(side, i, x):
    bottom, top = _levels(side)[i:i+2]
    # The eastern bell room has a lower ceiling just beneath its cupola.
    h = min(4.3, top-bottom-1.56)
    w = min(2.16, .52*h)
    if h < 2.:
        h, w = 1.85, .93
    sill = bottom + (.72 if h < 2 else .98)
    gothic.tracery(x,-RADIUS,sill,w,h,True,i in (1,5))
    # Return moulding at the inner reveal, visible on the way upstairs.
    box(x,-RADIUS+WALL,sill-.071,w+.28,.31,.132,'light')
    for sign in (-1,1):
        box(x+sign*w*.53,-RADIUS+WALL,sill+h*.275,.11,.18,h*.55,'shade')


def _facades(side, height):
    for j in (0, side, 2):
        with frame(0,0,0,j*pi/2):
            box(0,-RADIUS+WALL/2,height/2,2*RADIUS,WALL,height,'rock')
            block(0,-RADIUS+WALL/2,2*RADIUS,WALL)
            for z in LEVELS[1:]+(height,):
                box(0,-RADIUS-.116,z-.24,2*RADIUS+.46,.41,.35,'shade')
                box(0,-RADIUS-.16,z-.055,2*RADIUS+.53,.51,.083,gothic.IVORY)
            if j == 0:
                for i in range(len(LEVELS)):
                    for sign in (-1,1):
                        _lancet(side,i,2.78*sign)
            elif j == side:
                for i in range(len(LEVELS)):
                    _lancet(side,i,-2.78)
            else:
                _lancet(side,7,-2.78)
                if side < 0:
                    _lancet(side,7,2.78)
            if j != 2:
                box(0,-RADIUS-.15,12.55,.91,.72,25.1,'rock')
                banner(0,-RADIUS-.78,22.765,2.67,13.27)
                gothic.needle(0,-RADIUS-.25,25.21,.64,5.842)
                block(0,-RADIUS-.17,.99,.7)
            for k in range(-4,5):
                box(k*1.42,-RADIUS-.23,height+.26,.46,.54,.85,'rock')
                box(k*1.42,-RADIUS-.23,height+.7,.56,.59,.125,gothic.IVORY)
    for u in (-1,1):
        for v in (-1,1):
            # Keep the inner piers to the sides of the shared entry.
            x, y = (6.96 if u == side else 6.42)*u, v*7.16
            size = 2.29 if u == side else 1.62
            gothic.buttress(x,y,0,size,size,height+.34,11.97 if side<0 else 9.64)
            block(x,y,size*1.27,size*1.27)


def extra_windows():
    """Append the new casements after the established town-wide window IDs."""
    with frame(0,139,25):
        for side in (-1,1):
            group('Citadel • Bell tower lancets')
            with frame(side*21.75,-18.71):
                with frame(0,0,0,side*pi/2):
                    for i in range(len(LEVELS)):
                        _lancet(side,i,2.78)
                # Only the top two floors clear the cloister's flying buttresses.
                with frame(0,0,0,pi):
                    for x in (-2.78,2.78):
                        _lancet(side,6,x)
                    if side > 0:
                        _lancet(side,7,2.78)


def _watch_table(side, floor):
    with frame(-3.54*side, 2.94):
        for u in (-1,1):
            for v in (-1,1):
                box(u*.98,v*.47,.43,.14,.14,.84,'timber')
            box(0,u*.47,.71,2.12,.08,.18,'oak')
        box(0,0,.901,2.34,1.23,.128,'oak')
        box(0,0,.97,2.42,1.26,.018,'pine')
        if floor in (2,5,7):
            fittings._chart(-.36,0,.982,.17)
            fittings._sighting_glass(.61,.05,.982,-.94)
        else:
            fittings._folio(-.33,-.025,.98,-.09,'red' if side<0 else 'navy',True)
            fittings._pen(.7,-.03,.98)
        if floor == 0:
            block(0,0,2.42,1.26)


def _stair_hall(side):
    levels = _levels(side)
    stairs.gallery(.44*side,0,levels[0],13.5,13.54,'marble')
    for i,(bottom,top) in enumerate(zip(levels,levels[1:])):
        x = (.4 if i%2 == 0 else 2.58)*side
        end = STAIR_END if i%2 == 0 else -STAIR_END
        stairs.flight(x,-end,bottom,0 if i%2 == 0 else pi,1.78,2*STAIR_END,top-bottom,'light')
        stairs.slab(.44*side,0,top,13.5,13.57,x,0,1.88,2*STAIR_END,
                    'floor' if i%2 == 0 else 'marble',.24)
        for edge in (x-.94,x+.94):
            stairs.rail((edge,-end,top),(edge,end,top))
        stairs.rail((x-.94,-end,top),(x+.94,-end,top))
        if i == 0:
            # Stop ground-level walkers from entering through the stringers.
            for edge in (x-.92,x+.92):
                block(edge,0,.09,2*STAIR_END)
        with frame(0,0,bottom):
            _watch_table(side,i)
            # Compass points, colour and a lamp identify the next ascending flight.
            tone = 'navy' if side<0 else 'red'
            box(-2.96*side,0,.012,2.12,8.31,.024,tone)
            for s in (-1,1):
                box((-2.96+s*.97)*side,0,.028,.046,8.29,.009,'gold')
            for k in range(4):
                with frame(-2.96*side,0,.029,k*pi/2):
                    atelier.face([(0,0,0),(.16,.18,0),(0,.81,0),(-.16,.18,0)],'gold')
            upper = (top-bottom)-.44
            beam((-1.1*side,-end,upper),(-1.1*side,-end,upper+.44),.033,'iron')
            lantern(-1.1*side,-end,upper-.25)
            lights.append((*atelier._world(-1.1*side,-end,upper-.46),350))
            for j in (-1,1):
                gothic.shaft(-4.83*side,j*3.91,0,.194,top-bottom-.23,True)
                if i == 0:
                    block(-4.83*side,j*3.91,.49,.49)


def _bell(side, z):
    """Suspended bronze bell with a timber headstock and gilded lip."""
    with frame(-1.34*side,0,z):
        for s in (-1,1):
            box(s*1.86,0,2.74,.39,.42,5.48,'timber')
            for t in (-1,1):
                beam((s*1.86,t*1.23,0),(s*1.86,0,2.68),.127,'oak',6)
            box(s*1.86,0,5.29,.51,.51,.19,'gold')
        box(0,0,5.23,4.36,.39,.31,'oak')
        cyl(0,0,4.89,.22,.65,'iron',12)
        shell([(2.12,1.29,None),(2.15,1.41,'gold'),(2.31,1.4,gothic.BRONZE),
               (2.4,1.31,'gold'),(2.76,1.03,gothic.BRONZE),(3.77,.76,gothic.BRONZE),
               (3.85,.77,'gold'),(4.28,.72,gothic.BRONZE),(4.5,.57,'gold'),
               (4.65,.18,gothic.BRONZE)],24)
        cyl(0,0,2.71,.068,1.7,'iron',10)
        atelier.ball(0,0,1.99,.225,.225,.26,'iron',10)
        for sign in (-1,1):
            lantern(0,sign*2.79,3.4)
            beam((0,sign*2.79,3.68),(0,sign*2.79,9.52),.032,'iron')
        lights.append((*atelier._world(0,0,4.4),620))


def build(side):
    group('Citadel • '+('Western bell' if side<0 else 'Eastern bell'))
    height = 44.14 if side<0 else 40.87
    with frame(side*21.75,-18.71):
        _inner_wall(side,height)
        _facades(side,height)
        _stair_hall(side)
        _bell(side,_levels(side)[-1])
        if side<0:
            gothic.octagon(height-.32,6.648,10.816,1)
            gothic.high_spire(height+10.23,7.042,22.79)
        else:
            gothic.octagon(height-.16,6.726,10.397,1)
            gothic.onion(height+9.944,7.56,15.45)
