"""South gardens and the Linden promenade. All coordinates are before PLAN scaling."""
from importlib import import_module
from atelier import *
from county import bank
from woodland import fir

def _lamp(x,y):
    with frame(x,y):
        block(0,0,.6,.6)
        cyl(0,0,.16,.42,.34,'basalt',8,.35)
        cyl(0,0,.43,.32,.20,'light',8,.235)
        cyl(0,0,1.79,.13,2.62,'iron',8,.072)
        for z in (.64,2.49,2.87,3.1):
            cyl(0,0,z,.155,.084,'gold',8)
        cyl(0,0,3.28,.115,.48,'copper',8,.018)
        for side in (-1,1):
            u=side*.59
            beam((0,0,2.91),(u*1.24,0,2.91),.042,'iron',5)
            beam((0,0,2.47),(u,0,2.91),.033,'iron',5)
            lantern(u,0,2.53)
        ball(0,0,3.49,.072,.072,.124,'gold',6)

def _planter(x,y):
    with frame(x,y):
        block(0,0,4.75,1.1)
        box(0,0,.19,4.74,1.11,.415,'ashlar')
        box(0,0,.417,4.85,1.19,.096,'light')
        box(0,0,.489,4.58,.95,.125,'hedge')
        for i in range(15):
            u=(i-7)*.30
            a=i*9.58+x
            v=.26*sin(a)
            h=.68+.115*cos(a)
            face([(u-.18,v,.56),(u+.12,v+.18,h+.08),(u+.18,v,.56)],'leaf')
            face([(u,v-.11,.56),(u-.19,v+.12,h+.12),(u,v+.12,.56)],'moss')
            m=('flower','linen','autumn')[int(x+i)%3]
            ball(u,v,h,.102,.104,.107,m,5)

def _bench(x,y,direction):
    with frame(x,y,0,direction):
        block(0,0,2.26,.68)
        for s in (-1,1):
            box(.86*s,0,.215,.187,.56,.448,'shade')
            box(.86*s,.25,.65,.108,.102,.69,'iron')
        for i in range(4):
            box(0,i*.161-.257,.49,2.35,.138,.087,'oak')
        for i in range(2):
            box(0,.193,.727+.174*i,2.34,.11,.156,'timber')

def _avenues():
    group('Outskirts • Drovers’ lanes')
    for x in (-177,-120,-60,0,60,120,177):
        w=4.2 if abs(x)==177 else 7.2
        box(x,-508,-.034,w,131.97,.066,'paving')
        for s in (-1,1):
            box(x+s*(w/2-.115),-508,.002,.20,131.95,.011,'light')
        if abs(x)<177:
            for s in (-1,1):
                for y in (-475,-541):
                    _lamp(x+s*3.97,y-17)
                    _lamp(x+s*3.97,y+17)
    group('Outskirts • Linden promenade')
    box(0,-508,-.039,359.94,13.94,.1,'plaza')
    for side in (-1,1):
        box(0,-508+side*3.41,.016,359.88,.275,.019,'light')
        box(0,-508+side*3.11,.018,359.89,.117,.02,'basalt')
        y=-445.65 if side==1 else -570.35
        box(0,y,-.026,359.74,6.50,.075,'gravel')
    for x in (-120,-60,0,60,120):
        for r,z,m in [(4.87,.025,'shade'),(4.65,.028,'light'),(4.54,.032,'paving'),(2.69,.036,'basalt'),(2.57,.04,'marble')]:
            cyl(x,-508,z-.04,r,.08,m,36)
        for i in range(12):
            with frame(x,-508,0,i*pi/6):
                for s in (-1,1):
                    face([(0,.22,.046),(s*.46,1.23,.046),(0,4.32 if i%3==0 else 2.37,.046)],'gold' if s<0 else 'copper')
    for x in range(-150,151,60):
        for s in (-1,1):
            y=-508+s*5.36
            for t in (-1,1):
                _lamp(x+t*20,y)
                _planter(x+t*12.8,y)
                _bench(x+t*7.4,y,0 if s==1 else pi)
                fir(x+t*16.75,y,5.5)
                if s>0: fir(x+t*4.64,-444.45,6.34)
                if s>0: fir(x+t*4.64,-571.36,6.34)
    for s in [-1,1]:
        flag(s*4.75,-443.33,0,1.45)
        block(s*4.75,-443.33,.32,.32)

def build(manor):
    group('Outskirts • South quay')
    box(0,-508,-3.102,360,132,6.035,'basalt')
    box(0,-508,-.073,360,132,.11,'grass')
    bank(0,-442,pi,360,[0])
    bank(0,-574,0,360)
    for side in (-1,1):
        bank(side*180,-508,side*pi/2,132)
    _avenues()
    for row,y in enumerate((-475,-541)):
        for col,x in enumerate(range(-150,151,60)):
            j=row*6+col
            with frame(x,y):
                import_module(f's{j+1:02}').build(manor,134+2*j)
