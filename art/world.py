"""Compose the two towns and keep runtime data in the same units as the model."""
from atelier import *
import atelier
import garden as g
import fort, landscape, palace, houses, chapel

shelters=[]
def shelter(x,y,w,d,a=0):
    shelters.append((x,y,w,d,a))

def manor(i,x,y,a,w,d):
    houses.house(i,x,y,a,w,d)
    with frame(x,y,0,a):
        lights.append((*atelier._world(0,d*.45,2.38),245))
        shelter(*atelier._world(0,d*.5)[:2],w+.48,d+.66,a)

def streetlamp(x,y,z):
    with frame(x,y,z):
        cyl(0,0,.16,.26,.32,'shade',8,.22)
        cyl(0,0,.57,.137,.6,'iron',8,.09)
        cyl(0,0,1.58,.078,1.5,'iron',8,.054)
        for h in (.87,2.25,2.34): cyl(0,0,h,.11,.052,'gold',8)
        lantern(0,0,2.59)
        block(0,0,.37,.37)

def bench(x,y,a):
    with frame(x,y,0,a):
        for u in (-.83,.83):
            for v in (-.22,.22): box(u,v,.23,.13,.13,.46,'iron')
            box(u,.22,.64,.098,.12,.61,'iron')
        for i in range(4): box(0,i*.142-.244,.465,2.14,.127,.086,'oak')
        for i in range(2): box(0,.15,.72+i*.17,2.14,.09,.15,'oak')
        block(0,0,2,.53)

def terrace():
    group('King’s Stair')
    box(0,28.9,2.232,83,25.84,4.5,'rock')
    box(0,28.88,4.44,83,25.84,.12,'plaza')
    for s in (-1,1):
        x=s*23.2
        block(x,16,36.5,.64)
        box(x,16,4.14,36.4,.78,.56,'stone')
        box(x,16,4.46,36.4,.88,.14,'light')
        for j in range(7):
            u=s*(7.75+j*5)
            trim(u,15.9,.45,3.85,3.14,.33,.24,'light')
            arch(u,15.765,.45,3.85,3.14,.05,'shade')
            arch(u,15.73,.54,3.44,2.85,.05,'rock')
            banner(u,15.64,3.09,1.13,2.26)
            for k in range(8):
                cyl(s*(5.62+j*5+k*.622),16,4.98,.104,.9,'light',8,.071)
            box(u,16,5.44,5.05,.35,.18,'light')
            box(u,16,4.63,5.05,.44,.25,'shade')
            box(s*(10.25+j*5),16,5,.48,1.1 if j%2 else .5,1.08,'stone')
        x=5.15*s
        block(x,9.6,.55,13.5)
        solid_side=[(3,0),(16,0),(16,5.29),(3,.79)]
        with frame(x,0,0,pi/2):
            solid(solid_side,-.25,.25,'stone')
            bar((3,0,.85),(16,0,5.35),.19,.65,'light')
        for i in range(6):
            y=3+2.6*i
            z=i*.9
            box(x,y,z+.59,.82,.83,1.32,'stone')
            box(x,y,z+1.24,.94,.94,.14,'light')
            cyl(x,y,z+1.38,.29,.17,'copper',10,.21)
            ball(x,y,z+1.66,.24,.24,.24,'gold')
            if i in (0,5): flag(x,y,z+1.74,1.13)
        g.bed(s*7.15,9.54,0,2.2,5.68)
        for y in (6.55,10.55,14.05): g.tree(s*5.99,y,0,1.12,2)
    for i in range(30):
        z=.15*(i+1)
        y=3+(i+.5)*13/30
        box(0,y,z/2,10,13/30+.001,z,'shade')
        box(0,y-.025,z-.038,10,.472,.081,'light')
        box(0,y-.028,z-.072,3.52,.477,.16,'red')
        for s in (-1,1): box(s*1.62,y-.034,z-.07,.072,.484,.162,'gold')
    box(0,17.52,4.509,3.52,3.1,.019,'red')
    for s in (-1,1):
        box(s*1.62,17.52,4.522,.072,3.1,.008,'gold')
        for x in (7,21,30): streetlamp(s*x,16.97,4.5)
        box(34*s,28.35,4.503,9.05,20.2,.016,'grass')
        for y in (20,26,32,37):
            g.tree(s*36.44,y,4.5,1.25 if y!=37 else .88, (1,0,3,1)[(y//6)%4])
            g.tree(s*30.3,y,4.5,1,2)
        for y in (22,29,36): g.bed(s*32.78,y,4.5,2.68,5)

def town():
    group('Île du Roi')
    box(0,4,-2.82,83.46,75.6,5.6,'rock')
    box(0,4,-.115,83.43,75.6,.21,'paving')
    # Bronze compass inlays on the paved square.
    for r,z,m in [(7,-.002,'basalt'),(6.73,.001,'light'),(6.62,.004,'plaza'),(4.56,.006,'shade'),(4.37,.009,'marble')]:
        cyl(0,-2.45,z-.04,r,.08,m,72)
    for j in range(16):
        with frame(0,-2.45,0,pi*j/8):
            for s in (-1,1):
                face([(0,2.47,.014),(s*.594,3.48,.014),(0,6.46 if j%2==0 else 5.34,.014)],'light' if s>0 else 'shade')
    g.fountain(0,-2.45,.022)
    for s in (-1,1):
        group('Borough / '+str(s))
        box(s*4.6,-20.3,-.003,.37,23,.019,'shade')
        box(s*4.57,-20.3,.012,.124,23,.015,'light')
        for y in (-28.8,-18.5,-8.7): streetlamp(s*4.94,y,0)
        for y in (-24,-13.3,-2.6,8.1): streetlamp(s*22.24,y,0)
        for y in (-15.24,-24.7): g.bed(s*19.01,y,0,2.95,5.34)
        for y in (-28.21,-19.37,-10.63): g.tree(s*18.83,y,0,1.18,0 if y!=-19.37 else 1)
        # Prune the crowns beside the stair approaches to the wall walk.
        for y,scale in ((-27,1.19),(-16,1.19),(-10,.82),(4,.55),(12,1.19)):
            g.tree(s*37.16,y,0,scale, [1,0,3][int(y)%3])
        for y in (-18.27,-29.4): g.tree(s*8.12,y,0,.67 if y < -28 else .94,0 if s>0 else 3)
        for y in (-29.97,13.88):
            g.tree(s*28.92,y,0,.94,1)
        box(s*14.46,-1.61,-.002,8.63,7.38,.021,'grass')
        g.tree(s*15.77,-2.02,.01,1.3,0 if s==-1 else 3)
        for y in (-4.96,1.51): g.bed(s*14.46,y,.01,6.73,1.18)
        bench(s*10.89,-1.76,-s*pi/2)
        g.cart(8.87*s,-6.72,0,-s*.48)
        g.cart(20.58*s,5.21,0,-s*1.96)
        g.tree(s*20.46,11.8,0,1.1,3 if s>0 else 1)
        g.bed(28*s,14.02,0,5.35,1.42)
        streetlamp(s*17.84,5.16,0)
    terrace()
    for s,order in ((-1,[0,4,2,9,6,10,3]),(1,[1,5,7,11,8,13,12])):
        for j,(x,y,w,d) in enumerate([(7.56,-23.63,7.84,7.78),(7.56,-13.47,8,8),
                (26,-23.63,8,7.55),(26,-13.29,8.42,8.18),(26,-2.86,8.44,7.88),(26,7.53,8,7.73)]):
            manor(order[j],s*x,y,-s*pi/2,w,d)
        manor(order[6],s*13.49,7.44,0,8.12,6.53)
    shelter(0,-34,7,6.8)
    shelter(0,28.6,49,19.8)
    lights.extend([(0,24,10.5,2200),(0,31,10.5,2500),(-14,27.5,8.5,1450),(14,27.5,8.5,1450)])
    fort.build()
    palace.build()

def countryside():
    group('Abbey Vale')
    box(0,-113,-3.084,90,76,6.1,'rock')
    box(0,-113,-.136,90,76,.262,'grass')
    for s in (-1,1):
        block(45*s,-128,.5,46)
        block(45*s,-86.1,.5,22.2)
        block(24.41*s,-75,41.96,.36)
    # A three-metre opening leads into the ridge footpath.
    for side in (-1,1):
        block(23.5*side,-150.8,44,.42)
    box(0,-111,-.054,7.38,72,.119,'gravel')
    for s in (-1,1):
        box(s*3.61,-111,.003,.24,72,.033,'shade')
        for i,y in enumerate((-77,-91,-105,-114,-124,-138)):
            streetlamp(s*4.27,y,0)
            g.tree(s*6.49,y,0,1.04+(i%2)*.29,(0,1,3,0,1,0)[i])
        for y in (-96,-131.5): g.bed(5.44*s,y,0,1.66,5.81)
    box(0,-118,-.03,36,6.98,.082,'paving')
    for x,y,d in ((8,-112,62),(-8,-95,25),(-8,-136,15)):
        box(x,y,-.055,2.33,d,.129,'gravel')
    for i,(s,y) in enumerate([(1,-86),(1,-99),(1,-111),(1,-126),(1,-139),(-1,-88),(-1,-102),(-1,-136)]):
        x=11.64*s
        group('Cottage walk')
        box(x/2,y,-.061,11.66,2.45,.139,'gravel')
        manor(14+i,x,y,-s*pi/2,7.6+(i%2)*.6,7.6)
    group('Saint Aurelia')
    with frame(-18,-118,0,pi/2): chapel.build()
    shelter(-29.4,-118,23.8,15.5)
    group('Orchards')
    g.fountain(30,-117,0)
    cyl(30,-117,-.037,7.2,.106,'gravel',48)
    box(23,-118,-.036,10.26,5,.099,'paving')
    for i in range(10):
        a=i*pi/5
        g.tree(30+cos(a)*8.52,-117+sin(a)*8.52,0,.93,2)
    for y in [-110,-124]:
        bench(-11,y,0 if y>-118 else pi)
        g.bed(-14.63,y,0,3.3,1.48)
        g.tree(-8.34,y,0,1.03,0)
    rng=random.Random(63)
    for s in (-1,1):
        for y in [-82,-96,-105,-132,-145]:
            for j in range(4):
                x=23+j*5.96
                g.tree((x+rng.random()*1.85)*s,y+rng.uniform(-2.11,2.1),0,rng.uniform(.88,1.5),rng.choice([1,1,0,2,3]))
        for y in (-94,-139):
            for x in (26,34):
                for j in range(3):
                    g.bed(s*x,y+j*1.71,0,6.88,1.45)
    for j in range(14):
        g.tree(2.65 if j==7 else -39+5.82*j,-148,0,rng.uniform(.83,1.48),rng.choice((0,1,1,2,3)))

def lake():
    group('Lac des Aigles')
    face([(-1580,-1580,-4.5),(1580,-1580,-4.5),(1580,1580,-4.5),(-1580,1580,-4.5)],'water')
    landscape.build()

def build():
    town()
    countryside()
    import highroad, harbor, west, citadel, scholars
    highroad.build()
    citadel.build()
    shelter(0,138,99,52)
    harbor.build(manor)
    west.build(manor)
    import arsenal
    arsenal.build()
    shelter(158,30,36,34)
    scholars.build()
    shelter(-158,32,36.8,34.8)
    shelter(-158,13.5,14,4)
    shelter(123,-53,13.2,30.8)
    shelter(-166.5,-34,6.5,38.3)
    shelter(-129.5,-34,6.5,38.3)
    shelter(-171,-5,11,11)
    import expansion
    expansion.build()
    import marches
    marches.build(manor)
    import county, mason, dressing_crown, dressing_north, dressing_south, dressing_east
    county.build(manor)
    import docks
    docks.build()
    import suburb
    suburb.build(manor)
    for decorators in [mason,dressing_crown,dressing_north,dressing_south,dressing_east]:
        decorators.build()
    lake()
    shelters.extend(atelier.roofs)
    import stairs, windows
    import belfry, vigil
    # Append new panes after the old streets to retain their network indices.
    belfry.extra_windows()
    vigil.extra_windows()
    return county.scale(dict(doors=doors,windows=windows.finish(),stairs=stairs.flights,
                             blocks=blocks,lights=lights,shelters=shelters))
