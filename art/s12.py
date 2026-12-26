"""The reflecting court of the Rose & Cask, at the end of the harbour way."""
from atelier import *
from garden import _spray, bed
from woodland import fir


def _cask(x,y,z,a):
    with frame(x,y,z,a):
        cyl(0,0,.284,.377,.56,'oak',14,.456)
        cyl(0,0,.843,.456,.558,'oak',14,.377)
        cyl(0,0,1.125,.344,.008,'timber',14)
        for h in (.056,.304,.821,1.071):
            r=.395+min(h,1.129-h)*.14
            cyl(0,0,h,r,.062,'iron',14)
        cyl(.208,.015,1.151,.054,.046,'pine',7)
        cyl(.208,.015,1.18,.046,.015,'iron',7)
        if z<.1: block(0,0,.858,.858)


def _arbor(rng):
    for s in (-1,1):
        x=s*2
        for y in (-8,-4,0,4,8):
            block(x,y,.5,.5)
            box(x,y,.25,.482,.482,.52,'ashlar')
            box(x,y,.475,.535,.535,.083,'light')
            box(x,y,1.877,.217,.217,2.82,'timber')
            box(x,y,2.995,.29,.29,.145,'pine')
            bar((x,y,2.247),(x-s*.916,y,3.188),.17,.147,'oak')
            p=(x+.18,y,0)
            for j in range(6):
                q=(x+.185*cos(j*1.53),y+.185*sin(j*1.53),.55*(j+1))
                beam(p,q,.044,'bark',5)
                if j>1:
                    _spray(q,j*1.53,.77,.1,.68,.87,'#50723b')
                p=q
        box(x,0,3.24,.238,17.155,.236,'oak')
    for i in range(-12,13):
        y=i*.697
        box(0,y,3.42,5.31,.13,.193,'timber')
        for j in range(13):
            x=rng.uniform(-2.64,2.64)
            _spray((x,y,3.48),rng.uniform(0,tau),rng.uniform(-.64,.56),
                   rng.uniform(-1.4,1.4),1.04,.89,'#50723b' if j%4 else '#ca8524')
        if i%3==0:
            x=rng.choice((-1,1))*rng.uniform(1.16,2.31)
            beam((x,y,3.48),(x,y,3.17),.025,'bark')
            for h,n in enumerate((4,3,2,1)):
                for k in range(n):
                    a=k*tau/n+h
                    r=.029*(n-1)
                    ball(x+r*cos(a),y+r*sin(a),3.205-.084*h,.065,.065,.066,
                         '#443044' if k%2 else '#5a405a',5)
    for s in (-1,1):
        beam((0,8.36*s,3.45),(0,8.36*s,3.04),.027,'iron')
        lantern(0,8.36*s,2.837)


def _merchant():
    for s in (-1,1):
        for y in (-1.35,1.35):
            x=2.98*s
            box(x,y,1.382,.128,.127,2.799,'timber')
            block(x,y,.178,.178)
            box(x,y,.082,.225,.225,.158,'iron')
        cyl(3.102*s,0,3.549,.068,.672,'gold',6,.011)
    for y,h in ((0,3.51),(-1.48,2.649),(1.48,2.649)):
        box(0,y,h,6.428,.117,.14,'oak')
    for i in range(18):
        x=i*.362-3.258
        m='linen' if i%2 else 'red'
        for s in (-1,1):
            face([(x,0,3.59),(x+.362,0,3.59),(x+.362,s*1.526,2.731),(x,s*1.526,2.731)],m)
            solid([(x,2.739),(x+.362,2.739),(x+.362,2.578),(x+.18,2.455),(x,2.578)],
                  s*1.526-.012,s*1.526+.012,m)
    box(0,-.62,.472,5.242,1.124,.933,'oak')
    block(0,-.62,5.242,1.124)
    for h in (.156,.863): box(0,-1.191,h,5.252,.053,.083,'timber')
    box(0,-.62,.964,5.412,1.233,.095,'pine')
    for i in range(8):
        x=(i-3.5)*.288
        cyl(x,-.85,1.18,.087,.34,'glass',7)
        cyl(x,-.85,1.401,.087,.104,'glass',7,.037)
        cyl(x,-.85,1.502,.037,.096,'glass',7)
        cyl(x,-.85,1.556,.043,.031,'red',7)
        cyl(x,-.85,1.205,.09,.134,'linen',7)
    for s in (-1,1):
        _cask(s*4,-.46,.005,.41*s)
        _cask(s*4,.625,.005,-.71*s)
        _cask(s*4.937,.092,.005,.27*s)
        _cask(s*4.288,.075,1.129,.15*s)
        for k in range(3):
            x=s*(1.47+k*.343)
            cyl(x,-.72,1.045,.127,.058,'gold',9)
            cyl(x,-.72,1.146,.041,.14,'copper',8)
            cyl(x,-.72,1.267,.072,.154,'copper',9,.137)
            cyl(x,-.72,1.343,.125,.009,'red',9)


def _basin():
    block(0,0,7.2,13)
    box(0,0,.108,7.2,13,.232,'basalt')
    box(0,0,.303,6.681,12.48,.038,'water')
    for s in (-1,1):
        for x,y,w,d in ((3.421*s,0,.363,12.93),(0,6.286*s,6.484,.36)):
            box(x,y,.278,w,d,.289,'stone')
            box(x,y,.439,w+.081,d+.081,.119,'light')
            box(x,y,.505,w-.128,d-.128,.016,'marble')
        for t in (-1,1):
            x,y=3.42*s,6.286*t
            box(x,y,.444,.689,.689,.865,'ashlar')
            box(x,y,.913,.816,.816,.146,'light')
            cyl(x,y,1.189,.16,.451,'copper',8,.094)
            lantern(x,y,1.658)
    # Bronze basin with a slender descending flow and four surface rings.
    for z,r,h,m,t in [(.779,.563,1.05,'marble',.32),(1.41,.44,.276,'gold',.353),
                      (1.643,.458,.36,'copper',1.179),(1.854,1.196,.088,'gold',1.192),
                      (1.896,1.163,.029,'water',1.162),(2.055,.366,.322,'copper',.227),
                      (2.521,.133,.794,'gold',.032)]:
        cyl(0,0,z,r,h,m,16,t)
    for j in range(4):
        with frame(0,0,0,j*0.5*pi):
            p=(1.154,0,1.887)
            for k in range(1,10):
                t=k/9
                q=(1.16+.623*t,0,1.891+.335*t-1.936*t*t)
                beam(p,q,.036,'#9dbfc3',5)
                p=q
            for k in range(10):
                a=k*tau/10
                b=(k+1)*tau/10
                face([(1.783+r*cos(t),r*sin(t),.325) for t,r in
                      ((a,.36),(b,.36),(b,.334),(a,.334))],'#83b7bd')


def build(manor,start):
    rng=random.Random(442)
    manor(start,-11,12,0,8.91,8.32)
    manor(start+1,11,12,0,8.32,8.91)
    group('Outskirts • Rose & Cask')
    box(0,-3.108,-.057,30.8,30.28,.116,'plaza')
    box(0,.05,-.028,5.9,51.72,.066,'paving')
    box(0,-.82,-.021,49.8,3.11,.062,'paving')
    with frame(0,-.82): _basin()
    for s in (-1,1):
        box(s*11,-5.24,-.027,4.62,34.34,.068,'gravel')
        with frame(s*11,-1.22): _arbor(rng)
        with frame(s*11,-15.5): _merchant()
        bed(s*5.721,-.69,.003,1.21,7.123)
        for x in (17,20,23):
            for sign in (-1,1):
                with frame(x*s,sign*12):
                    box(0,0,-.035,1.2,16.26,.078,'gravel')
                    block(0,0,1,16.127)
                    for y in range(-8,9,4):
                        box(0,y,.803,.084,.11,1.482,'oak')
                    for z in (.858,1.473): box(0,0,z,.036,16.191,.044,'timber')
                    for i in range(31):
                        y=i*.514-7.71
                        for t in (-1,1):
                            _spray((0,y,1.217),t*pi*.064+(pi if t<0 else 0),rng.uniform(-.7,.78),
                                   rng.uniform(-1.3,1.3),.941,.816,'#50723b')
        for x in (6,14,22):
            for y in (-23,23):
                fir(x*s,y,rng.uniform(5.17,8.1))
