"""Walkable flights. Local +Y runs uphill from the centre of the first riser."""
from math import ceil, dist, pi

import atelier
from atelier import bar, box, face, frame

flights = []


def rail(p, q):
    """Posts follow the pitch of the stair. Endpoints are at walking height."""
    length = dist(p, q)
    if length < .02:
        return
    for height, size, wood in ((.38, .042, 'oak'), (.89, .077, 'timber')):
        bar((*p[:2], p[2]+height), (*q[:2], q[2]+height), size, size, wood)
    count = ceil(length / 1.25)
    for i in range(count + 1):
        x, y, z = (a + (b-a)*i/count for a, b in zip(p, q))
        box(x, y, z+.44, .072, .072, .94, 'oak')
        if i in (0, count):
            box(x, y, z+.93, .093, .093, .048, 'gold')


def register(width, run, rise):
    """Record a flight in the current frame, including custom-cut stone stairs."""
    from county import PLAN
    u, v, base, _, _, a = atelier._pose
    flights.append([u*PLAN, v*PLAN, base, a, width*PLAN, run*PLAN, rise])


def flight(x, y, z, angle, width, run, rise, material='oak', rails=(-1, 1)):
    """Build a closed stringer stair. The upper landing starts at y=run."""
    count = ceil(rise / .185)
    if count < 1 or width < .8 or run <= 0:
        raise ValueError(f"Invalid flight at {(x, y, z)}: {(width, run, rise)}")
    with frame(x, y, z, angle):
        register(width, run, rise)
        half = width / 2
        step, height = run / count, rise / count
        for i in range(count):
            lo, hi = i * step, (i+1) * step
            bottom, top = i * height, (i+1) * height
            face([(-half, lo, bottom), (half, lo, bottom),
                  (half, lo, top), (-half, lo, top)], 'timber' if material == 'oak' else 'shade')
            face([(-half, lo, top), (half, lo, top), (half, hi, top), (-half, hi, top)], material)
            for side in (-half, half):
                face([(side, lo, bottom), (side, lo, top), (side, hi, top)], material)
        for side in (-half, half):
            face([(side, 0, 0), (side, run, rise), (side, run, rise-.14), (side, 0, -.14)], material)
        face([(-half, 0, -.14), (-half, run, rise-.14),
              (half, run, rise-.14), (half, 0, -.14)], material)
        for sign in rails:
            rail((sign*half, 0, height), (sign*half, run, rise))


def gallery(x, y, z, w, d, material='floor', thickness=.15):
    """A rectangular deck with its walking surface at z."""
    box(x, y, z-thickness/2, w, d, thickness, material)


def slab(x, y, z, w, d, hole_x, hole_y, hole_w, hole_d, material='floor', thickness=.15):
    """Frame a floor or beam around a stairwell, clipping to the slab edges."""
    west, east, south, north = x-w/2, x+w/2, y-d/2, y+d/2
    left, right = max(west, hole_x-hole_w/2), min(east, hole_x+hole_w/2)
    front, back = max(south, hole_y-hole_d/2), min(north, hole_y+hole_d/2)
    if left >= right or front >= back:
        gallery(x, y, z, w, d, material, thickness)
        return
    for x0, x1, y0, y1 in ((west, left, south, north), (right, east, south, north),
                           (left, right, south, front), (left, right, back, north)):
        if x1-x0 > .001 and y1-y0 > .001:
            gallery((x0+x1)/2, (y0+y1)/2, z, x1-x0, y1-y0, material, thickness)


def loft(x, y, z, angle, width, run, rise, span, depth, material='oak'):
    """A supported viewing gallery extending beyond the last step."""
    with frame(x, y, z, angle):
        flight(0, 0, 0, 0, width, run, rise, material)
        gallery(0, run+depth/2, rise, span, depth)
        for side in (-1, 1):
            for end in (run+.15, run+depth-.15):
                post = side*(span/2-.15)
                box(post, end, (rise-.15)/2, .17, .17, rise-.15, 'timber')
                atelier.block(post, end, .17, .17)
            edge = side*span/2
            rail((side*width/2, run, rise), (edge, run, rise))
            rail((edge, run, rise), (edge, run+depth, rise))
        rail((-span/2, run+depth, rise), (span/2, run+depth, rise))


def well(hole, z, run, material='oak'):
    """Stair from the entry level through a northbound opening in a slab."""
    x, y, width, depth = hole
    front, back = y-depth/2, y+depth/2
    flight(x, back-run, 0, 0, width-.18, run, z, material)
    rail((x-width/2, front, z), (x+width/2, front, z))
    for side in (-1, 1):
        edge = x+side*width/2
        rail((edge, front, z), (edge, back, z))


def tribune(y, z, span, depth, approach, width, run, material='oak'):
    """Raised gallery overlooking a hall, with twin stairs leaving the nave open."""
    gallery(0, y-depth/2, z, span, depth, 'floor' if material == 'oak' else material)
    box(0, y, z-.21, span, .2, .236, 'timber')
    box(0, y+.105, z-.132, span, .03, .046, 'gold')
    rail((-span/2, y-depth, z), (span/2, y-depth, z))
    inner = approach-width/2
    rail((-inner, y, z), (inner, y, z))
    for side in (-1, 1):
        flight(side*approach, y+run, 0, pi, width, run, z, material)
        edge = side*span/2
        rail((edge, y-depth, z), (edge, y, z))
        rail((edge, y, z), (side*(approach+width/2), y, z))
        for x in (side*span*.22, side*(span/2-.23)):
            box(x, y-.24, (z-.17)/2, .24, .24, z-.17, 'timber')
            atelier.block(x, y-.24, .3, .3)
            bar((x, y-.24, z-1.32), (x-side, y-.24, z-.19), .16, .15, 'oak')
            box(x, y-.24, z-1.31, .3, .3, .085, 'gold')
