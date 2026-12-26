"""The aqueducts, ceremonial ascent and enormous citadel foundations."""
from atelier import *
import fort, garden
R=random.Random(183)
def span(x,y,z,a,length,name,dock=None):
    group('Viaduct • '+name)
    with frame(x,y,z,a):
        box(0,length*.5,-.42,8.48,length,.57,'stone')
        box(0,length*.5,-.076,7.36,length,.141,'paving')
        bays=max(1,round(length/10))
        pitch=(length-1.94)/bays
        for i in range(bays+1):
            t=.97+pitch*i
            fort._bridge_pier(t,i)
            if z>1:
                box(0,t,-6.55,8.08,1.34,6.18,'rock')
                for s in (-1,1):
                    cyl(s*3.98,t,-7.44,1.53,6.12,'rock',8,1.13)
            if i<bays: fort._bridge_arch(t+pitch*.5,pitch)
        for s in (-1,1):
            # Interrupt both the rail and the walking collider at the pier mouth.
            gate=dock[1] if dock and dock[0]==s else None
            runs=((0.,length),) if gate is None else ((0.,gate-1.6),(gate+1.6,length))
            for lo,hi in runs:
                left=lo-.07 if lo==0 else lo
                right=hi+.07 if hi==length else hi
                block(s*4.03,(left+right)/2,.82,right-left)
                for h,w,d,m in [(.088,.63,.28,'shade'),(.86,.41,.21,'stone'),(1.01,.58,.14,'light')]:
                    box(s*3.96,(lo+hi)/2,h,w,hi-lo,d,m)
            if gate is not None:
                for edge in (-1,1):
                    u=gate+edge*1.88
                    box(s*3.96,u,.56,.56,.47,1.16,'stone')
                    box(s*3.96,u,1.17,.655,.55,.115,'light')
                    cyl(s*3.96,u,1.278,.232,.164,'copper',10,.154)
                    ball(s*3.96,u,1.462,.129,.129,.149,'gold',8)
            for j in range(42):
                yy=length*(j+.5)/42
                if gate is not None and abs(yy-gate)<2.19: continue
                cyl(s*3.96,yy,.506,.165,.577,'light',8,.131)
                cyl(s*3.96,yy,.349,.136,.292,'shade',8,.214)
            box(s*3,length*.5,.006,.167,length,.025,'light')
            box(s*2.849,length*.5,.007,.077,length,.026,'rock')

def flights():
    group('Citadel • Via Regia')
    for i in range(106):
        h=4.5+(i+1)*20.5/106
        y=74+(i+.5)*34/106
        box(0,y,h/2-2,11.7,.324,h+4,'rock')
        box(0,y,h-.117,11.56,.409,.228,'stone')
        box(0,y-.139,h-.029,11.62,.16,.066,'light')
        box(0,y-.015,h-.094,4.25,.442,.206,'red')
        for s in (-1,1):
            box(s*1.888,y-.015,h-.088,.081,.456,.206,'gold')
    for s in (-1,1):
        x=5.82*s
        with frame(x,0,0,pi/2):
            solid([(74,-6),(108,-6),(108,25.87),(74,5.37)],-.57,.57,'rock')
            for k,w,d,m in ((.94,.26,1.4,'light'),(-.4,.33,1.34,'shade'),(-.88,.12,1.3,'light')):
                bar((74,0,4.5+k),(108,0,25+k),w,d,m)
        block(x,91,1.02,34.96)
        block(s*5,74,3,.87)
        for i in range(9):
            y=74+i*4.25
            z=4.5+20.5*i/8
            cyl(x,y,(z-4)/2,1.36,z+6,'rock',8,.82)
            for dz,r,h,m in [(1,.99,.31,'shade'),(1.32,.88,.29,'stone'),(1.5,.91,.09,'gold')]:
                cyl(x,y,z+dz,r,h,m,8)
            if i%2==0:
                cyl(x,y,z+2.56,.38,2.41,'stone',8,.29)
                cyl(x,y,z+3.63,.42,.35,'copper',8,.59)
                cyl(x,y,z+3.87,.64,.22,'gold',8,.51)
                cyl(x,y,z+4.37,.32,.85,'glow',8,.22)
                cyl(x,y,z+5.08,.58,.8,'slate',8,.028)
                flag(x,y,z+5.26,1.29)
            else:
                ball(x,y,z+1.92,.38,.38,.43,'gold',12)
    lights.extend([(x,y,4.5+(y-74)*20.5/34+4,160) for x in (-5.78,5.78) for y in (74,82.5,91,99.5,108)])

def retaining(x,y,a,length):
    with frame(x,y,0,a):
        count=int(length/8.)
        dx=length/count
        block(0,.14,length,.51)
        box(0,0,24.15,length,.85,1.6,'stone')
        box(0,0,25.13,length,1.11,.37,'light')
        box(0,0,26.06,length,.51,.29,'light')
        for i in range(count):
            u=(i+.5)*dx-length/2
            arch(u,-.21,.19,dx-1.69,18,.36,'shade')
            trim(u,-.42,.17,dx-1.53,18,.53,.46,'stone')
            arch(u,-.42,.2,dx-2.51,17.3,.2,'rock')
            for j in range(3):
                window(u+(j-1)*1.39,-.55,10.13,1.03,4.55)
            for k in range(11):
                cyl(u+(k-5)*dx/11,0,25.62,.124,.94,'light',8,.09)
            for j in range(5):
                box(u+(j-2)*dx/5,-.27,22.84,.66,.8,1.72,'light')
            u-=dx/2
            cyl(u,0,9.85,1.69,30.12,'rock',10,1.08)
            for k in (4,11,18,24,25.1):
                cyl(u,0,k,1.67-(k/76),.48,'shade',10)
            cyl(u,0,26.18,.73,2.32,'stone',10,.56)
            cyl(u,0,28.22,.88,2.6,'slate',10,.07)
            ball(u,0,29.58,.109,.109,.29,'gold',8)
            if i%2==0: banner(u,-1.54,21.94,2.37,7.24)
        for i in range(round(length*.79)):
            u=R.uniform(-length*.5,length*.5)
            y=-R.uniform(2.9,9.4)
            h=max(.65,14+y+R.uniform(-2,4))
            n=R.randint(6,9)
            r=R.uniform(2.3,4.8)
            cyl(u,y/2,h*.5-4.99,r,h,'rock',n,r*.67)
            cyl(u,y/2,h-4.82,r*.68,.43,'grass',n,r*.58)
            if h>8.5 and i%4==0:
                cyl(u,y/2,h-2.45,1.3,5.4,'hedge',9,.01)

def build():
    for s,tag in ((1,'East'),(-1,'West')):
        span(42*s,-5,0,-s*pi/2,43,tag+' • Guilds',(s,16.3675))
        span(45*s,-101,0,-s*pi/2,40,tag+' • Valley',(-s,15.24))
    span(0,42,4.5,0,32,'North • Kings')
    flights()
    group('Citadel • Escarpment')
    box(0,138.5,9.88,114,61,30,'rock')
    box(0,138.5,24.9,113.85,60.98,.196,'paving')
    for s in (-1,1):
        retaining(s*31.43,108,0,51.11)
        retaining(s*57,138.5,s*pi/2,61.08)
    retaining(0,169,pi,114)
    for s in (-1,1):
        for x in [12,21,30,39,48]:
            garden.bed(s*x,109.24,25,5.3,1.25)
            garden.tree(s*(x+3.6),109.35,25,1.07,2)
    for y in (119,128,137.5,147,152.6,158.2):
        lights.append((0,y,33 if y!=152.6 else 29.6,1890))
    for x in (-10.5,10.5):
        for y in (129,147): lights.append((x,y,28,800))
