"""Outer countryside, with a six-bridge ring road around the old port."""
from atelier import *
import docks, highroad
from woodland import fir
PLAN=1.25
PLOTS=[
    ('orchard',-412,-129),('templars',-412,60),('highgarden',-412,249),
    ('beeches',412,-129),('equestrian',412,60),('quarry',412,249),
    ('redwood',-240,403),('retreat',240,403),('wheatland',-240,-316),('silkroad',240,-316)]
def land(x,y,w,d):
    box(x,y,-3.154,w,d,6.206,'basalt')
    box(x,y,-.069,w,d,.108,'grass')
def bank(x,y,a,length,openings=()):
    # Local +y points away from the water.
    with frame(x,y,0,a):
        gaps = [(t, 3.61) for t in openings]
        gaps.extend((t, 2.48) for t in docks.bank_mouths(x,y,a,length))
        ends = [-length/2] + [t+k for t,r in sorted(gaps) for k in (-r,r)] + [length/2]
        for lo,hi in zip(ends[::2],ends[1::2]):
            t=(lo+hi)/2
            size=hi-lo
            block(t,0,size+.18,.55)
            box(t,0,-2.78,size,1.02,6.21,'basalt')
            box(t,0,.29,size,.73,.158,'light')
            for z in (.59,.89):box(t,0,z,size,.092,.06,'timber')
            n=ceil(size/4.8)
            for j in range(n+1):
                u=lo+.13+(size-.26)*j/n
                box(u,0,.645,.24,.24,.873,'timber')
                if j%7==0:
                    cyl(u,0,1.31,.092,.75,'iron',6)
                    lantern(u,0,1.86)
def street(x,y,length,a=0,z=.004):
    with frame(x,y,z,a):
        box(0,0,-.026,6.8,length,.052,'gravel')
        for s in (-1,1):
            box(s*3.26,0,0,.18,length,.007,'shade')
            box(s*1.39,0,.003,.28,length,.006,'paving')
def build(manor):
    R=random.Random(118)
    group('County • Main roads')
    land(0,-316,960,184)
    land(0,403,960,118)
    for s in (-1,1):
        land(s*412,60,136,568)
        bank(s*480,27,s*pi/2,870)
        bank(s*344,60,-s*pi/2,568,[0])
        street(s*412,27,866)
        street(s*240,403,115)
        street(s*240,-316,181)
        street(s*130,373.5,59)
        street(s*122,-270,92)
        for y in (-129,60,249):street(s*412,y,136,pi/2,.016)
    for y in (-316,403):street(0,y,950,pi/2,.016)
    bank(0,-408,0,960,[0])
    highroad.span(0,-442,0,0,34,"Southern gardens")
    bank(0,462,pi,960)
    bank(0,344,0,688,[-130,130])
    bank(0,-224,pi,688,[-122,0,122])
    for s,tag in ((1,'East'),(-1,'West')):
        highroad.span(s*310,60,0,-s*pi/2,34,tag+' • Gallop')
        highroad.span(s*130,304,0,0,40,tag+' • Forest')
        highroad.span(s*122,-224,0,0,47,tag+' • Silk')
    # Irregular rocks and shore trees soften the outer edges.
    for x,y,a,w in [(0,-408,0,960),(0,462,pi,960),(-480,27,-pi/2,870),(480,27,pi/2,870)]:
        group('County • Bank '+str((x,y)))
        mouths = list(docks.bank_mouths(x,y,a,w))
        with frame(x,y,0,a):
            for i in range(int(w/3)):
                u=R.uniform(-w*.5,w*.5)
                h=R.uniform(1.8,8.8)
                r=R.uniform(1.41,5.12)
                if y==-408 and abs(u)<11: u=18 if u>=0 else -18
                clearance = min((abs(u-t) for t in mouths), default=inf)
                if clearance > r+3.2:
                    cyl(u,-r-1,-5+h*.46,r,h,'cliff',7,r*.65)
                    if h>6:
                        cyl(u,-r-1,-4.97+h*.96,r*.66,.18,'grass',7,r*.637)
                if i%2==0:
                    side=R.uniform(.9,1.82)
                    height=R.uniform(6,17)
                    if clearance > 4 and (y!=-408 or abs(u)>8): fir(u,side,height)
    for j,(name,x,y) in enumerate(PLOTS):
        with frame(x,y):
            __import__(name).build(manor,94+j*4)

def scale(data):
    for d in data['doors'] + data['windows']:
        for key in ('x','y','w'): d[key]*=PLAN
    for key in ('blocks','shelters'):
        data[key]=[(x*PLAN,y*PLAN,w*PLAN,d*PLAN,a) for x,y,w,d,a in data[key]]
    data['lights']=[(x*PLAN,y*PLAN,z,p*1.21) for x,y,z,p in data['lights']]
    data['plan_scale']=PLAN
    return data
