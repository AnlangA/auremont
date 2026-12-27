"""Sankt Florian. A Salzburg abbey, herb cloister and three gardeners' cottages."""
from atelier import *
import atelier
import garden
import stairs

IVORY='light'
LIME='#f7d9a2'
SIENNA='#bc6636'
AZURE='#30536a'
MALACHITE='#274e43'
RUBY='#91332f'
MOSAIC='#d8caac'


def _onion(rise, radius):
    """A revolved double-curvature copper helmet, with raised eightfold ribs."""
    profile=[(1.,0),(.75,.15),(.84,.33),(1.02,.59),(1.09,.87),
             (1.04,1.13),(.93,1.34),(.69,1.57),(.4,1.89),
             (.21,2.19),(.11,2.56),(.089,2.92)]
    prev=None
    for i,(r,h) in enumerate(profile):
        ring=[(radius*r*cos(a*pi/12), radius*r*sin(a*pi/12),rise+h*radius)
              for a in range(24)]
        if prev:
            for k in range(24):
                face([prev[k-1],prev[k],ring[k],ring[k-1]],'copper')
                if k%3==0: beam(prev[k],ring[k],.054,'gold',4)
        prev=ring
    for z,r,h,m in ((.035,.98,.095,'gold'),(.173,.778,.084,'copper'),
                    (.23,.816,.055,'gold'),(2.49,.165,.056,'gold'),(2.8,.106,.07,'gold')):
        cyl(0,0,rise+z*radius,r*radius,h*radius,m,24)
    top=rise+2.92*radius
    ball(0,0,top,radius*.15,radius*.15,radius*.17,'gold',12)
    cyl(0,0,top+1.1,.093,2.25,'gold',10)
    box(0,0,top+1.49,1.36,.113,.142,'gold')
    for x in (-.67,.67): ball(x,0,top+1.49,.103,.103,.103,'gold',6)


def _tower():
    box(0,0,8.5,5.3,5.3,17,'ochre')
    block(0,0,5.9,5.9)
    for z,w,h,m in ((.61,5.85,1.22,'stone'),(1.26,5.97,.23,IVORY),(6.38,5.75,.29,IVORY),
                    (6.61,5.96,.17,'shade'),(13.28,5.84,.24,IVORY),(13.51,6.1,.24,'shade'),
                    (16.94,5.74,.56,IVORY),(17.32,6.04,.21,'shade'),(17.57,6.24,.34,IVORY)):
        box(0,0,z,w,w,h,m)
    for i in range(4):
        with frame(0,0,0,i*pi/2):
            for u in (-2.15,2.15):
                box(u,-2.72,8.57,.51,.37,16.87,'plaster')
                box(u,-2.92,9.9,.175,.07,5.66,IVORY)
            window(0,-2.67,2.8,1.64,2.73)
            window(0,-2.67,7.79,1.86,4.48)
            beam((0,-2.62,15.18),(0,-2.81,15.18),1.33,'gold',24)
            beam((0,-2.8,15.18),(0,-2.86,15.18),1.17,'navy',24)
            for j in range(12):
                a=j*pi/6
                bar((.89*sin(a),-2.889,15.18+.89*cos(a)),
                    (1.1*sin(a),-2.889,15.18+1.1*cos(a)),.066,.044,'gold')
            bar((0,-2.92,15.18),(.75,-2.92,15.65),.093,.09,'gold')
            bar((0,-2.92,15.18),(-.41,-2.92,15.46),.12,.07,IVORY)
    for x in (-2.14,2.14):
        for y in (-2.14,2.14):
            box(x,y,18.19,.75,.75,1.13,'stone')
            ball(x,y,18.98,.39,.39,.51,IVORY)
    # Open octagonal bell chamber
    for z,r,h,m in ((18.01,2.46,.75,'stone'),(18.44,2.69,.18,IVORY),
                    (22.72,2.5,.38,'stone'),(22.97,2.76,.17,IVORY)):
        cyl(0,0,z,r,h,m,8)
    for i in range(8):
        with frame(0,0,0,pi*i/4):
            cyl(0,-2.26,20.55,.295,4.12,IVORY,8,.218)
            with frame(0,0,0,pi/8):
                trim(0,-2.09,18.6,1.26,3.86,.25,.167,'ochre',8)
    cyl(0,0,21.64,.135,2.42,'timber',8)
    cyl(0,0,20.72,1.13,1.26,'gold',16,.4)
    cyl(0,0,20.18,1.29,.16,'gold',16)
    ball(0,0,19.95,.22,.22,.29,'iron')
    _onion(23.17,2.97)


def _nave_light(x):
    # The colored lozenges face the nave, on the back of the same leaf.
    trim(x,-.065,3,2.66,7.59,.18,.18,IVORY,8)
    box(x,-.11,2.96,3.2,.36,.135,'shade')
    with frame(x,0):
        with sash(0,-.025,3,2.66,7.59,arched=True):
            arch(0,-.025,3,2.66,7.59,.07,AZURE,8)
            for k in range(-2,3):
                u=k*.416
                for j in range(7):
                    z=3.52+j*.845
                    solid([(u,z-.371),(u+.174,z),(u,z+.371),(u-.174,z)],.015,.033,
                          ('glow','copper',RUBY)[(k+j)%3])
            box(0,-.025,6.72,.077,.15,7.44,'gold')
            box(0,-.025,7.22,2.66,.15,.09,'gold')
            box(0,-.025,9.26,2.66,.15,.09,IVORY)


def _sanctuary():
    # The nave stands on the north bank of an open parvis.
    portal(0,0,0,3.6,5.19,.72,'plaster',21.25,14.56)
    door('Abbey','Saint Florian Abbey',0,0,0,3.6,5.19,True)
    trim(0,-.41,0,3.6,5.19,.52,.43,IVORY,16)
    trim(0,-.696,.01,3.63,5.19,.15,.081,'gold',16)
    trim(0,.37,0,3.6,5.19,.24,.28,'shade')
    box(0,29.26,7.28,21.23,.72,14.56,'plaster')
    block(0,29.26,21.23,.72)
    for s in (-1,1):
        box(10.25*s,14.63,7.28,.75,28.64,14.56,'stone')
        block(10.25*s,14.63,.75,28.64)
        with frame(10.67*s,14.63,0,s*pi/2):
            for j in range(6):
                x=(j-2.5)*4.82
                _nave_light(x)
                box(x,0,11.33,3.43,.59,.34,IVORY)
                box(x,0,11.57,3.14,.45,.135,'gold')
                box(x-2.41,-.26,7.08,.81,.95,14.12,IVORY)
                block(x-2.41,-.26,.81,.95)
            box(0,0,.58,29.51,.66,1.16,'rock')
            box(0,0,1.18,29.51,.73,.27,IVORY)
            box(0,0,13.29,29.56,.73,.3,IVORY)
        with frame(8.65*s,-.34):
            _tower()
    box(0,14.63,14.44,22.7,30.22,.52,IVORY)
    box(0,14.63,14.85,23.01,30.47,.28,'shade')
    solid([(-11.83,14.93),(11.83,14.93),(0,21.42)],-.7,30,'tile')
    beam((0,-.78,21.44),(0,30.08,21.44),.24,'copper',10)
    for s in (-1,1):
        for k in range(12):
            y=.12+k*2.57
            beam((0,y,21.46),(11.83*s,y,14.99),.071,'copper',5)
        bar((0,30,21.44),(s*11.78,30,14.98),.25,.34,IVORY)
    with frame(0,20.53):
        cyl(0,0,22,4.38,5.71,'stone',16)
        for z in (21.9,24.82): cyl(0,0,z,4.61,.34,IVORY,16)
        for k in range(8):
            with frame(0,0,0,pi*k/4): window(0,-4.36,22.44,1.57,1.97)
        _onion(25.01,4.51)
    # Articulated baroque frontispiece
    for s in (-1,1):
        for x in (2.92,4.09):
            x*=s
            box(x,-.71,.81,.85,.84,1.62,IVORY)
            block(x,-.71,.85,.84)
            cyl(x,-.69,3.69,.34,4.27,IVORY,12,.267)
            for z in (1.63,5.72):
                cyl(x,-.69,z,.45,.24,'gold',10)
                box(x,-.69,z+.18,.81,.92,.16,IVORY)
        lantern(s*2.91,-1.193,3.98)
        banner(4.29*s,-.66,12.72,1.56,4.26)
    for z,w,h,m in ((6.12,9.74,.29,'shade'),(6.41,9.96,.27,IVORY),(6.59,10.36,.11,'gold')):
        box(0,-.69,z,w,1.39,h,m)
    solid([(-6.32,13.4),(6.32,13.4),(6.32,16.57),(4.94,16.31),(3.52,17.35),
           (2.68,19.65),(0,22.38),(-2.68,19.65),(-3.52,17.35),(-4.94,16.31),(-6.32,16.57)],-1.04,-.26,'ochre')
    arch(0,-1.11,14.38,3.7,5.47,.19,'plaster')
    trim(0,-1.26,14.38,3.7,5.47,.16,.22,IVORY)
    box(0,-1.47,17.18,.27,.17,3.92,'gold')
    box(0,-1.47,17.86,2.45,.16,.28,'gold')
    for s in (-1,1):
        bar((0,-1.09,22.38),(s*3.46,-1.09,19.48),.42,.53,IVORY)
        for k in range(26):
            def pt(j):
                t=j*2*pi/26
                r=.33+.157*t
                return (s*(4.59+r*cos(t)),-1.162,15.32+r*sin(t))
            beam(pt(k),pt(k+1),.113,IVORY,6)
    ball(0,-1.03,22.57,.4,.4,.48,'gold')
    beam((0,-.39,10.01),(0,-.68,10.01),2.76,IVORY,36)
    beam((0,-.68,10.01),(0,-.81,10.01),2.48,'gold',36)
    with sash(0,-.845,7.77,4.48,4.48,round_pane=True):
        beam((0,-.81,10.01),(0,-.88,10.01),2.24,'glass',36)
        for k in range(12):
            def point(t,r): return (sin(t)*r,10.01+cos(t)*r)
            a=pi*k/6
            solid([point(a,.41),point(a-.198,1.12),point(a,2.11),point(a+.198,1.12)],-.97,-.89,SIENNA if k%2 else 'glow')
            a+=pi/12
            bar((sin(a)*.46,-.932,10.01+cos(a)*.46),(sin(a)*2.31,-.932,10.01+cos(a)*2.31),.076,.07,'gold')
        beam((0,-.84,10.01),(0,-1.04,10.01),.52,'gold',12)
    atelier.roof(0,14.56,22.5,30.46)
    with frame(0,29.66,0,pi):
        for x in (-7,-3.5,0,3.5,7): window(x,0,3.6,1.93,6.25)
        for x in (-5,0,5): banner(x,-.2,14.22,2.,3.63)


def _nave():
    # Choir loft between the bell towers and the first pair of nave columns.
    stairs.tribune(4.08, 5.94, 18.78, 1.54, 8.44, 1.58, 9.14, 'light')
    box(0,14.68,-.027,20.96,29.37,.088,'shade')
    for i in range(-7,8):
        for j in range(21):
            box(1.31*i,.96+j*1.36,.016,1.284,1.333,.024,MOSAIC if (i+j)%2 else MALACHITE)
    box(0,13.31,.032,3.5,25.8,.027,'red')
    for s in (-1,1):
        box(1.59*s,13.31,.049,.107,25.8,.021,'gold')
        for i in range(6):
            y=4.81+i*4.24
            with frame(9.86*s,14.63+(i-2.5)*4.82,0,-s*pi/2):
                trim(0,-.16,3,2.66,7.59,.21,.22,IVORY)
            x=6.68*s
            cyl(x,y,4.22,.421,8.42,'plaster',12,.361)
            block(x,y,1.18,1.18)
            for z in (.52,7.91):
                cyl(x,y,z,.585,.64,IVORY,12)
                cyl(x,y,z+.235,.646,.132,'gold',12)
                box(x,y,z+.409,1.23,1.23,.21,IVORY)
            box(x,y,8.57,1.25,1.3,.46,'gold')
        for k in range(10):
            y=5.09+k*1.63
            x=3.86*s
            box(x,y,.51,3.49,.663,.143,'oak')
            box(x,y-.295,.84,3.48,.117,.85,'timber')
            box(x,y-.27,1.272,3.62,.201,.103,'oak')
            block(x,y,3.65,.85)
            for v in (-1,1):
                box(x+v*1.71,y,.53,.181,.844,1.06,'oak')
                box(x+v*1.71,y,1.09,.232,.872,.098,'gold')
        box(s*6.68,14.67,8.97,1.4,29.39,.35,IVORY)
        box(s*8.22,14.67,11.23,4.23,29.39,.35,'shade')
    # The vaulted sky and gilded ribs spring from the nave capitals.
    for i in range(22):
        def arc(k): return (6.67*cos(pi*k/22),9.25+4.58*sin(pi*k/22))
        x,z=arc(i)
        u,v=arc(i+1)
        face([(x,.11,z),(u,.11,v),(u,29.28,v),(x,29.28,z)],'navy' if i%3 else AZURE)
        for j in range(6):
            y=4.81+j*4.24
            bar((x,y,z),(u,y,v),.185,.271,'gold')
    for y in (6.88,15.41,23.74):
        beam((0,y,13.95),(0,y,7.18),.04,'iron',6)
        cyl(0,y,7.226,.45,.421,'gold',12,.203)
        for j in range(12):
            t=pi*j/6
            x,v=sin(t)*1.73,y+cos(t)*1.73
            beam((0,y,7.21),(x,v,7.51),.045,'gold',4)
            beam((x,v,7.51),(sin(t+pi/6)*1.73,y+cos(t+pi/6)*1.73,7.51),.068,'gold',6)
            cyl(x,v,7.75,.074,.448,'linen',6)
            cyl(x,v,8.091,.081,.252,'glow',6,0)
        lights.append((*atelier._world(0,y,7.11),1440))
    # Organ pipes line an intricately tiered reredos.
    box(0,28.73,5.64,12.44,.34,11.23,'timber')
    arch(0,28.46,.01,4.21,10.47,.25,'red')
    trim(0,28.29,.01,4.21,10.47,.21,.193,'gold')
    box(0,28.14,6.02,.436,.24,6.44,'gold')
    box(0,28.14,7.36,3.19,.24,.413,'gold')
    for s in (-1,1):
        for j in range(15):
            x=(2.62+.213*j)*s
            h=4.11+2.42*cos(j*.422)+j*.094
            cyl(x,28.13,3.22+h/2,.093,h,IVORY,8)
            cyl(x,28.13,3.36,.115,.19,'gold',8)
            cyl(x,28.13,3.21+h,.119,.14,'gold',8)
        box(4.12*s,28.11,1.61,3.31,.894,3.23,'oak')
        box(4.12*s,28.07,3.18,3.49,1.14,.186,'gold')
    block(0,28.27,12.45,1.36)
    for z,w,d,h,m in ((.155,5.68,2.36,.28,'stone'),(.76,4.96,1.42,1.08,'light'),
                     (1.25,5.18,1.54,.176,'gold'),(1.42,5.64,1.81,.19,'linen')):
        box(0,24.65,z,w,d,h,m)
    block(0,24.65,5.68,2.36)
    for x in (-2.45,-1.9,1.9,2.45):
        cyl(x,24.65,1.88,.138,.73,'gold',8,.076)
        cyl(x,24.65,2.53,.084,.61,'linen',8)
        cyl(x,24.65,2.94,.077,.218,'glow',6,0)
    lights.append((*atelier._world(0,25.29,3.72),706))


def _herb_walk():
    """A square walk with hipped corner joints and a central lavender parterre."""
    for k in range(4):
        with frame(0,0,0,k*pi/2):
            for edge,n in ((-11.5,5),(-15.5,7)):
                dx=-2*edge/n
                for j in range(n):
                    x=edge+j*dx
                    cyl(x,edge,1.56,.21,3.16,IVORY,8,.156)
                    box(x,edge,.288,.642,.642,.594,'stone')
                    box(x,edge,2.66,.62,.62,.271,IVORY)
                    cyl(x,edge,2.46,.29,.184,'gold',8)
                    block(x,edge,.642,.642)
                    w=dx-.392
                    t=x+dx/2
                    h=2.73+w/2
                    trim(t,edge,.51,w,h-.51,.44,.212,IVORY,8)
                    top=[(t-w*cos(a*pi/8)/2,2.73+w*sin(a*pi/8)/2) for a in range(9)]
                    solid(top+[(x+dx,2.73),(x+dx,5.12),(x,5.12),(x,2.73)],edge-.143,edge+.143,'ochre')
                box(0,edge,5.14,-2*edge+.48,.57,.34,IVORY)
                box(0,edge,5.35,-2*edge+.63,.64,.117,'timber')
            for a in (-15.96,-11.04):
                face([(a,a,5.38),(-a,a,5.38),(13.5,-13.5,6.72),(-13.5,-13.5,6.72)],'tile')
            beam((-13.5,-13.5,6.72),(13.5,-13.5,6.72),.132,'copper')
            beam((-15.96,-15.96,5.38),(-13.5,-13.5,6.72),.13,'copper')
            for x in (-8.7,0,8.7):
                beam((x,-13.5,6.55),(x,-13.5,4.16),.033,'iron')
                lantern(x,-13.5,3.82)
            atelier.roof(0,-13.5,31,4.76)
            with frame(5.98,5.98):
                box(0,0,-.017,8.06,8.06,.049,'grass')
                # A pair of little walks leads past either side of the tree.
                for s in (-1,1):
                    box(s*2,0,.007,2.08,1.48,.018,'gravel')
                    box(s*3.5,0,.011,1.04,1.68,.023,IVORY)
                for s in (-1,1):
                    box(0,3.65*s,.312,7.58,.617,.629,'hedge')
                    block(0,3.65*s,7.58,.617)
                    for t in (-1,1):
                        box(3.65*s,2.31*t,.312,.617,2.75,.629,'hedge')
                        block(3.65*s,2.31*t,.617,2.75)
                garden.tree(0,0,.012,.988,2)
                garden.bed(0,-2.04,.014,4.63,1.36)
                garden.bed(0,2.04,.014,4.63,1.36)
    _basin(0,0)
    cyl(0,0,1.73,.45,2.48,IVORY,12,.205)
    cyl(0,0,2.97,.319,.16,'gold',12)
    ball(0,0,3.49,.529,.529,.529,'copper',12)
    cyl(0,0,3.48,.553,.073,'gold',16)


def _basin(x,y):
    with frame(x,y):
        for r,h,z,m in ((2.47,.26,.116,'shade'),(2.13,.47,.39,'stone'),(2.27,.178,.66,IVORY),
                        (1.97,.071,.772,'water')):
            cyl(0,0,z,r,h,m,24)
        for i in range(4): block(0,0,4.58,1.828,i*pi/4)


def _garth():
    for s in (-1,1):
        x=10.33*s
        box(x,-19.32,-.018,11.13,26.81,.048,'grass')
        for j in (-1,1):
            # Paired gates between the lamps lead around the lavender beds.
            for lo,hi in ((-32.39,-27.91),(-25.75,-12.89),(-10.73,-6.25)):
                box(x+j*5.22,(lo+hi)/2,.276,.452,hi-lo,.578,'hedge')
                block(x+j*5.22,(lo+hi)/2,.452,hi-lo)
            box(x,-19.32+j*12.88,.276,10.29,.451,.578,'hedge')
            block(x,-19.32+j*12.88,10.29,.451)
            y = -19.32 + j*7.51
            box(x,y,.012,12.04,1.76,.009,'gravel')
            for t in (-1,1):
                box(x+t*5.22,y,.017,.72,1.96,.018,IVORY)
                for edge in (-1,1):
                    box(x+t*5.22,y+edge*1.158,.36,.52,.52,.72,'stone')
                    cyl(x+t*5.22,y+edge*1.158,.78,.39,.15,IVORY,8,.28)
        for y in (-9.14,-19.32,-29.5):
            garden.tree(x,y,.012,1.125,2 if y!=-19.32 else (0 if s>0 else 1))
        for y in (-14.27,-24.37):
            garden.bed(x,y,.012,7.53,2.61)
        for y in (-9.64,-19.32,-29.12):
            u=x-6.18*s
            block(u,y,1.06,1.06)
            box(u,y,.392,1.05,1.05,.8,'stone')
            box(u,y,.87,1.16,1.16,.164,IVORY)
            cyl(u,y,1.99,.327,2.14,IVORY,8,.235)
            cyl(u,y,3.07,.358,.19,'gold',8)
            cyl(u,y,3.59,.367,.89,'glow',8)
            cyl(u,y,4.29,.579,.56,'copper',8,.081)
            ball(u,y,4.654,.096,.096,.096,'gold',6)
        box(s*3.44,-20.9,-.012,.366,43,.052,IVORY)
    for y in (-9.64,-19.32,-29.12):
        cyl(0,y,-.007,2.715,.045,'shade',24)
        cyl(0,y,.014,2.57,.017,IVORY,24)
        for i in range(16):
            a=pi*i/8
            face([(cos(a)*.34,sin(a)*.34+y,.026),(cos(a-.19),sin(a-.19)+y,.026),
                  (cos(a)*2.47,sin(a)*2.47+y,.026),(cos(a+.19),sin(a+.19)+y,.026)],
                 MALACHITE if i%2 else SIENNA)
        cyl(0,y,.027,.364,.011,'gold',16)


def build(manor,start):
    group('March • Saint Florian')
    with frame(-22,2):
        _sanctuary()
        group('March • Abbey organ')
        _nave()
        group('March • Parvis')
        _garth()
    group('March • Lavender cloister')
    with frame(22,19):
        _herb_walk()
    group('March • Well of Saint Florian')
    with frame(22,-13):
        _basin(0,0)
        for s in (-1,1):
            box(s*1.95,0,2.12,.338,.34,4.14,'timber')
            bar((s*1.95,0,3.03),(s*.815,0,4.01),.137,.16,'oak')
            bar((s*3.14,0,3.87),(0,0,5.445),.153,3.51,'tile')
            box(s*3.13,0,3.77,.15,3.61,.251,'timber')
            lantern(s*2.53,0,3.36)
            garden.bed(s*11.73,0,0,1.34,6.01)
        beam((-2.56,0,2.2),(2.56,0,2.2),.171,'oak',8)
        beam((0,-.18,2.22),(0,-.18,1.32),.029,'pine')
        cyl(0,-.18,1.23,.188,.367,'oak',10,.234)
        cyl(0,-.18,1.342,.243,.043,'iron',10)
        beam((0,-1.832,5.46),(0,1.832,5.46),.126,'copper',8)
    for j in range(3):
        x=11+11*j
        manor(start+j,x,-29,pi,8.31,8.15)
        group('March • Gardeners')
        for s in (-1,1):
            box(x+s*3.77,-25.96,-.026,.329,5.45,.062,IVORY)
