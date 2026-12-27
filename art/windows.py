"""Move glazing with its frame, and cut the corresponding openings in the masonry."""
from collections import defaultdict
from contextlib import contextmanager
from math import cos, floor, pi, sin


class _Aperture:
    def __init__(self, origin, rotation, w, h, opening, opening_width, raise_sill, arched, round_pane, max_depth):
        self.x, self.y, self.z = origin
        self.c, self.s, self.angle = rotation
        self.w, self.h = w, h
        self.max_depth = max_depth if max_depth is not None else (2.25 if w >= 2. else 1.45)
        # A narrow rebate keeps the closed leaf against the masonry without
        # admitting daylight along the edges, even on the polygonal towers.
        r = (opening_width or w) * .48
        low, high = raise_sill + .025, raise_sill + (opening or h) - .025
        if opening == 0:  # Freestanding glazing, as in the Palm House
            self.outline = []
        elif round_pane:
            self.outline = [(r*cos(i*pi/6), h*(.5+.48*sin(i*pi/6))) for i in range(12)]
        elif arched:
            self.outline = [(-r,low), (r,low)] + [
                (r*cos(i*pi/8), high-r+r*sin(i*pi/8)) for i in range(9)]
        else:
            self.outline = [(-r,low), (r,low), (r,high), (-r,high)]
        self.depth = 0.

    def local(self, x, y, z):
        dx, dy = x-self.x, y-self.y
        return self.c*dx+self.s*dy, self.c*dy-self.s*dx, z-self.z

    def world(self, x, y, z):
        return self.x+self.c*x-self.s*y, self.y+self.s*x+self.c*y, self.z+z

    def same_opening(self, other):
        dx, dy, dz = self.local(other.x, other.y, other.z)
        alignment = self.c*other.c + self.s*other.s
        return (abs(alignment) > .999 and abs(dx) < .10 and
                abs(dy) < (1.5 if alignment < 0 else .12) and abs(dz) < .13 and
                abs(self.w-other.w) < .15 and abs(self.h-other.h) < .2)

    def clip(self, points):
        """Subtract a convex hole, preserving the winding and material of each strip."""
        polygon = [self.local(*p) for p in points]
        xs, ys, zs = zip(*polygon)
        # Exclude perpendicular walls, decorations and furnishings within the room.
        if (min(xs) >= self.w/2 or max(xs) <= -self.w/2 or
                min(ys) < -.12 or max(ys) > self.max_depth or
                max(ys)-min(ys) > .1+.45*(max(xs)-min(xs)) or
                min(zs) >= self.h or max(zs) <= 0):
            return None
        strips = []
        for i, (x, z) in enumerate(self.outline):
            u, v = self.outline[i-1]
            distances = [(x-u)*(pz-v)-(z-v)*(px-u) for px, _, pz in polygon]
            if max(distances) <= 1e-7:
                return None
            if min(distances) >= -1e-7:
                continue
            inside, outside = [], []
            for k, point in enumerate(polygon):
                before, after = distances[k-1], distances[k]
                if before*after < 0:
                    t = before/(before-after)
                    edge = tuple(a+(b-a)*t for a, b in zip(polygon[k-1], point))
                    inside.append(edge)
                    outside.append(edge)
                if after >= 0:
                    inside.append(point)
                if after <= 0:
                    outside.append(point)
            if len(outside) >= 3:
                strips.append([self.world(*p) for p in outside])
            polygon = inside
        self.depth = max(self.depth, max(ys))
        return strips

    def jambs(self):
        if self.depth <= .02:
            return
        for i, (x, z) in enumerate(self.outline):
            u, v = self.outline[i-1]
            yield 'shade', [self.world(u,0,v), self.world(u,self.depth,v),
                            self.world(x,self.depth,z), self.world(x,0,z)]


_openings = []
_nearby = defaultdict(list)
_drawing = False


@contextmanager
def sash(x, y, z, w, h, *, opening=None, opening_width=None, raise_sill=0., max_depth=None,
         arched=False, round_pane=False, passage=False, open_at_start=False):
    """Capture, in left-hinge coordinates, the glazing and bars drawn by a façade."""
    global _drawing
    import atelier
    if _drawing:
        yield
        return
    hole = _Aperture(atelier._world(x,y,z), atelier._pose[3:], w, h, opening,
                     opening_width, raise_sill, arched, round_pane, max_depth)
    hole.passage = passage
    hole.open_at_start = open_at_start
    current, pose = atelier._current, atelier._pose
    pane = []
    atelier._current = pane
    atelier._pose = (w/2-x, -y, -z, 1., 0., 0.)
    _drawing = True
    try:
        yield
    finally:
        atelier._current, atelier._pose = current, pose
        _drawing = False
    # Paired exterior and interior views share one hinge and one state.
    if any(other.same_opening(hole) for other in _nearby[_cell(hole.x,hole.y)]):
        return
    name = 'Window_W' + str(len(_openings))
    atelier.parts[name] = pane
    atelier.pivots[name] = (*hole.world(-w/2,0,0), hole.angle, -1)
    _openings.append(hole)
    span = w/2+2.25
    for cell in _cells(hole.x-span, hole.x+span, hole.y-span, hole.y+span):
        _nearby[cell].append(hole)


def _cell(x, y):
    return floor(x/4), floor(y/4)


def _cells(x0, x1, y0, y1):
    left, bottom = _cell(x0, y0)
    right, top = _cell(x1, y1)
    for u in range(left, right+1):
        for v in range(bottom, top+1):
            yield u, v


_MASONRY = {'stone', 'light', 'shade', 'rock', 'plaster', 'ochre', 'sage', 'rose',
            'ashlar', 'fieldstone', 'basalt', 'oldbrick', 'chapelstone', 'marble'}


def _cut_walls(faces):
    from atelier import cutouts
    replacements = []
    for index, (material, points) in enumerate(faces):
        # Foliage cards near façades need all four original UV corners.
        if material in cutouts:
            continue
        xs, ys, zs = zip(*points)
        low, high = min(zs), max(zs)
        if high-low < .18 or material in ('floor', 'bark', 'glow', 'linen'):
            continue
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        span = max(x1-x0,y1-y0)
        if not .15 < span < 110:
            continue
        candidates = dict.fromkeys(hole for cell in _cells(x0,x1,y0,y1)
                                   for hole in _nearby.get(cell,()))
        pieces = [points]
        for hole in candidates:
            if not hole.outline or low >= hole.z+hole.h or high <= hole.z:
                continue
            # Plaster and masonry can be split into courses. A decorative
            # panel, on the other hand, must cover the opening to count as
            # a backing. Leave the curtains, handrails and furnishings alone.
            if material not in _MASONRY and (span < .55*hole.w or high-low < .8*hole.h):
                continue
            # Additional strips are processed by subsequent windows on the wall.
            for i in reversed(range(len(pieces))):
                cut = hole.clip(pieces[i])
                if cut is not None:
                    pieces[i:i+1] = cut
        if len(pieces) != 1 or pieces[0] is not points:
            faces[index] = None
            replacements.extend((material, p) for p in pieces)
    faces[:] = [f for f in faces if f]
    faces.extend(replacements)


def finish():
    """Open the wall skins after décor and interior linings have been built."""
    import atelier
    for name, faces in atelier.parts.items():
        if name not in atelier.pivots and name != 'Mill rotor':
            _cut_walls(faces)
    for hole in _openings:
        # Keep reveals local to their district for camera and shadow culling.
        u, v = floor(hole.x/64), floor(hole.y/64)
        atelier.parts.setdefault(f'Jambs {u} {v}', []).extend(hole.jambs())
    panes = []
    for i,h in enumerate(_openings):
        pane = dict(key='W'+str(i), x=h.x, y=h.y, z=h.z, a=h.angle, w=h.w, h=h.h)
        if h.passage:
            pane['passage'] = True
        if h.open_at_start:
            pane['open'] = True
        panes.append(pane)
    return panes
