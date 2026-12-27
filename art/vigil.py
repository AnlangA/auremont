"""Occupied floors above the High Citadel's vaulted sanctuary."""
from math import cos, pi, sin, sqrt

import atelier
from atelier import arch, banner, bar, beam, block, box, cyl, face, frame, group, lantern, lights, sash, trim
import stairs

LEVELS = (5.64, 11.55, 16.8, 22.2, 27.4, 32.6, 37.8)
LANTERN = (37.8, 43.25, 48.75, 54.25)
APOTHEM = 10*cos(pi/8)
CENTER = 4.6


def side_wall(side):
    # Keep the masonry around the vaulted portals, and span the joint between
    # the tower and the nave with a continuous stone threshold.
    x = side * 14.80
    for z, top in zip((0.,)+LEVELS, LEVELS):
        end = min(top, 37.2)
        if z not in (0., 22.2, 27.4, 32.6):
            box(x,-1.5,(z+end)/2,1.28,47.56,end-z,'rock')
            continue
        y, half = (-23.25,1.25) if z == 0 else (-18.71,1.4)
        for low, high in ((-25.28,y-half), (y+half,22.28)):
            box(x,(low+high)/2,(z+end)/2,1.28,high-low,end-z,'rock')
            if not z:
                block(x,(low+high)/2,1.28,high-low)
        box(x,y,(z+3.72+end)/2,1.28,half*2,end-z-3.72,'rock')
        stairs.gallery(x,y,.047 if not z else z,1.45,2*half,'light',.17)
        with frame(14.16*side,y,z,-side*pi/2):
            trim(0,0,0,2*half,3.68,.24,.17,'shade')
            trim(0,-.145,0,2*half,3.68,.062,.046,'gold')
            for sign in (-1,1):
                lantern((half+.28)*sign,-.27,2.42)


def roof_opening(y):
    d = abs(y-CENTER)
    return max(0., min(APOTHEM, APOTHEM*sqrt(2)-d)) if d < APOTHEM else 0.


def roof_slope(side):
    """Fit both roof pitches to the octagonal lantern, leaving its well open."""
    def vertex(u, y):
        return side*u, y, 51.68 - u*(51.68-37.12)/15.85
    corner = APOTHEM*(sqrt(2)-1)
    segments = [(0,corner,APOTHEM,APOTHEM), (corner,APOTHEM,APOTHEM,corner)]
    for a,b,da,db in segments:
        for sign, end in ((-1,-26.79),(1,23.91)):
            face([vertex(a,CENTER+sign*da), vertex(b,CENTER+sign*db),
                  vertex(b,end),vertex(a,end)][::side*sign],'slate')
    face([vertex(APOTHEM,-26.79),vertex(15.85,-26.79),
          vertex(15.85,23.91),vertex(APOTHEM,23.91)][::side],'slate')


def _stair(x, start, end, bottom, top, width, material):
    angle = 0 if end>start else pi
    stairs.flight(x,start,bottom,angle,width,abs(end-start),top-bottom,material)
    left, right = x-width/2-.055, x+width/2+.055
    # The open end of the well faces the next landing.
    stairs.rail((left,start,top),(right,start,top))
    for u in (left,right):
        stairs.rail((u,start,top),(u,end,top))
        box(u,(start+end)/2,top-.095,.135,abs(end-start),.21,'timber')
        box(u,(start+end)/2,top-.035,.142,abs(end-start),.033,'gold')


def _aisle(side):
    for i,(bottom,z) in enumerate(zip(LEVELS,LEVELS[1:])):
        group(f'Citadel • Aisle {side} • {i+3}')
        x, start, end = (10.18,-8.6,.8) if i%2==0 else (12.46,.8,-8.6)
        x *= side
        material = 'marble' if i%2==0 else 'floor'
        stairs.slab(side*11.10,-1.5,z,6.12,47.56,x,-3.90,1.95,9.4,material,.23)
        _stair(x,start,end,bottom,z,1.84,'oak' if i%2 else 'stone')
        # Wall-mounted lamps illuminate landings and distinguish the two aisles.
        for y in (-15.4,-10.4,2.64,11.6,19.6):
            beam((side*14.16,y,z+2.63),(side*13.61,y,z+2.63),.055,'iron')
            lantern(side*13.61,y,z+2.31)
            lights.append((*atelier._world(side*13.35,y,z+2.21),385))
        for y in (-9.87,2.04):
            box(side*11.26,y,z+.009,3.62,1.31,.018,'red' if side<0 else 'navy')
            for k in (-.53,.53):
                box(side*11.26,y+k,z+.023,3.63,.048,.012,'gold')
        if z < 37.8:
            for y in (-21.62, -10.18, -3.47, 3.22, 9.91, 16.6):
                with frame(14.12*side,y,z,-side*pi/2):
                    box(0,-.07,2.43,.42,.30,4.86,'timber')
                    box(0,-.13,4.56,.75,.51,.38,'oak')
                    bar((0,-.17,3.54),(0,-1.74,4.87),.18,.18,'oak')
                    if z in (11.55,16.8,27.4):
                        banner(0,-.34,3.62,1.01,2.04)


def _lantern():
    # The lantern rises from the attic. Its central well is bordered by
    # trapezoids out to each of the eight window seats.
    with frame(0,CENTER):
        for i,(bottom,z) in enumerate(zip(LANTERN,LANTERN[1:])):
            group(f'Citadel • Lantern deck {i+1}')
            x,start,end = (-1.2,-4,4) if i%2==0 else (1.2,4,-4)
            stairs.slab(0,0,z,12.4,12.4,x,0,1.92,8,'floor',.20)
            _stair(x,start,end,bottom,z,1.81,'oak')
            edge = 9.23 if i<2 else 8.84
            for j in range(4):
                with frame(0,0,z,j*pi/2):
                    tip = edge*(sqrt(2)-1)
                    v = edge*sqrt(2)-6.2
                    points = [(-6.2,-6.2),(-6.2,-v),(-tip,-edge),(tip,-edge),(6.2,-v),(6.2,-6.2)]
                    atelier._link([(u,v,-.2) for u,v in points],[(u,v,0) for u,v in points],'oak')
                    # Each pair of neighbouring aprons shares one corner.
                    face([(6.2,-6.2,0),(6.2,-v,0),(v,-6.2,0)],'oak')
                    for sign in (-1,1):
                        box(sign*2.72,-6.51,.28,.25,1.1,.56,'timber')
                        box(sign*2.72,-6.51,.59,.31,1.23,.09,'gold')
                    beam((3.4,-6.12,0),(3.4,-6.12,2.14),.067,'iron')
                    lantern(3.4,-6.12,2.31)
                    lights.append((*atelier._world(3.4,-6.12,2.41),520))
                    if i == 2:
                        for k in range(-2,3):
                            angle = k*pi/10
                            u,v = sin(angle),-cos(angle)
                            face([(u*3,v*3,.018),(u*4+v*.14,v*4-u*.14,.018),
                                  (u*5.86,v*5.86,.018),(u*4-v*.14,v*4+u*.14,.018)],'gold')


def build():
    for side in (-1,1):
        _aisle(side)
    group('Citadel • Rooms above the vaults')
    for z,surface in zip(LEVELS[3:],('marble','floor','floor','oak')):
        stairs.gallery(0,-1.5,z,16.08,47.56,surface,.23)
        for side in (-1,1):
            box(side*1.24,-1.5,z+.012,.08,47.49,.022,'gold')
        # The double doors below are aligned with the runner on each floor.
        box(0,-1.5,z+.006,2.43,47.48,.015,'navy' if z==27.4 else 'red')
        for y in (-19.1,-11.,-2.9,5.2,13.3,20.05):
            for side in (-1,1):
                box(side*7.63,y,z+2.44,.31,.31,4.88,'timber')
                for dz in (.18,4.53):
                    box(side*7.63,y,z+dz,.49,.49,.32,'shade')
                lantern(side*7.34,y,z+2.8)
            if z != 37.8 or y < -6 or y > 14:
                box(0,y,z+4.83,15.4,.32,.27,'timber')
                for side in (-1,1):
                    bar((side*7.62,y,z+3.12),(side*5.58,y,z+4.75),.25,.23,'oak')
                for k in range(6):
                    a, b = k*pi/3, (k+1)*pi/3
                    u,v = .91*cos(a),.91*sin(a)
                    beam((u,v+y,z+3.57),(.91*cos(b),.91*sin(b)+y,z+3.57),.046,'gold')
                    if k%2==0:
                        beam((u,v+y,z+3.57),(0,y,z+4.73),.024,'iron')
                        lantern(u,v+y,z+3.82)
                lights.append((*atelier._world(0,y,z+3.46),675))
    _lantern()


def _window(x, y, z, width, height, opened=False):
    # One hinge carries the glass, leading and transom. The surround stays put.
    trim(x,y,z,width,height,.22,.19,'light')
    box(x,y,z-.08,width+.59,.47,.16,'shade')
    with sash(x,y-.062,z,width,height,arched=True,open_at_start=opened):
        arch(x,y-.062,z,width,height,.054,'glass')
        for k in (-1,0,1):
            h = height-width/2+width/2*sqrt(1-(k*.5)**2)
            box(x+k*width/4,y-.062,z+h*.5,.056,.138,h,'gold' if k==0 else 'oak')
        for dh in (.33,.57):
            box(x,y-.062,z+height*dh,width,.125,.066,'oak')
        for k in (-1,1):
            bar((x,y-.11,z+height*.57),(x+k*width*.30,y-.11,z+height*.89),.058,.08,'gold')


def extra_windows():
    group('Citadel • Gallery casements')
    with frame(0,139,25):
        for side in (-1,1):
            with frame(15.44*side,0,0,side*pi/2):
                for j in range(4):
                    x = (-6.82+j*6.69)*side
                    for z in (23.1,28.3):
                        _window(x,-.045,z,3.35,3.48,opened=(j in (0,1)))
            with frame(0,-26.72):
                _window(side*9.5,-.064,12.42,2.24,2.82)
        with frame(0,CENTER):
            for j in range(8):
                with frame(0,0,0,j*pi/4):
                    _window(0,-9.24,44.25,2.8,3.62,opened=(j in (1,7)))
