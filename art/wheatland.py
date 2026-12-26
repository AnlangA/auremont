"""Royal demesne of Saint Colman: cereal strips and an aisled threshing barn."""
from atelier import *
import atelier
from woodland import fir

# Dry straw, green-gold stubble, shaded stalks, and highlights on ripe ears.
STRAW=('#827047','#9a8050','#af945d','#bc9e62','#c7ae72','#d4ba81','#dbc38e')
EARTH='#725339'


def _bundle(rng,x,y,z,size=1):
    """Flared base, twine and distinct seeded heads on a tied stook."""
    with frame(x,y,z,rng.random()*tau):
        cyl(0,0,.29*size,.256*size,.59*size,STRAW[2],9,.113*size)
        cyl(0,0,.755*size,.113*size,.345*size,STRAW[3],9,.226*size)
        cyl(0,0,.57*size,.146*size,.059*size,'oak',9)
        for j in range(26):
            a=j*tau/26
            c,s=cos(a)*size,sin(a)*size
            u=rng.uniform(.18,.314)
            h=rng.uniform(.88,1.16)*size
            t=rng.uniform(.082,.3)
            a0=(u*c,u*s,.003)
            a1=(.117*c,.117*s,size*.583)
            a2=(t*c,.962*t*s,h)
            a3=(1.1*t*c,1.1*t*s,h+.13*size)
            m=rng.choice(STRAW[1:])
            face([a0,(u*c-.034*s,u*s+.034*c,.003),a1],m)
            face([a1,(a2[0]-.014*s,a2[1]+.014*c,h),a2],m)
            face([a2,(a2[0]-.03*s,a2[1]+.03*c,h+.061*size),a3],STRAW[5])


def _field(rng,x,y,w,d,harvested):
    """Parallel cultivator tracks, cut stubble, leaning grain and windrows."""
    with frame(x,y):
        h=d/2
        box(0,0,-.063,w,d,.123,'gravel')
        count=round(w/1.52)
        dx=w/count
        offset=rng.uniform(-.84,.84)
        for i in range(count):
            cx=dx*(i+.5)-w/2
            v=rng.uniform(-.33,.33)
            base=rng.choice(STRAW[:3]) if harvested else rng.choice(STRAW[2:5])
            m=STRAW[0] if harvested else STRAW[2]
            t=.055 if harvested else rng.uniform(.63,.82)
            # The first and last metres of standing crop are ragged.
            for j in range(7):
                a=j/6
                cy=-h+2*a*h + v
                u=cx+offset*sin(pi*a)+.13*sin(tau*a)
                z=t*(.90+.10*sin(.22*i+tau*a))
                line=[(u-.49*dx,cy,.004),(u-.275*dx,cy,z),
                      (u+.218*dx,cy,z*.962),(u+.464*dx,cy,.004)]
                if j:
                    for k,mat in enumerate((m,base,STRAW[1])):
                        face([old[k],old[k+1],line[k+1],line[k]],mat)
                old=line
            for side in (-1,1):
                for j in range(8):
                    u=cx+rng.uniform(-.48,.48)
                    cy=side*(h+rng.uniform(-.41,.58))+v
                    z=t*rng.uniform(1.01,1.37)
                    tip=(u+.109,cy+.03,z)
                    face([(u-.03,cy,-.012),(u+.024,cy,-.012),tip],rng.choice(STRAW[1:]))
                    if not harvested:
                        face([tip,(u+.087,cy+.022,z+.08),(u+.141,cy+.031,z+.162)],STRAW[6])
        if harvested:
            for i in range(3):
                u=(i-1)*w*.26+rng.uniform(-1.6,1.6)
                cy=rng.uniform(-.47,.47)*d
                block(u,cy,1.1,1.09)
                for j in range(3):
                    _bundle(rng,u+.34*cos(j*tau/3),cy+.34*sin(j*tau/3),0,rng.uniform(1.16,1.42))
        else:
            for i in range(round(w*9)):
                u=rng.uniform(-w*.49,w*.49)
                cy=rng.uniform(-h,h)
                z=rng.uniform(.56,1)
                face([(u-.044,cy,.03),(u+.03,cy,.05),(u+.15,cy+.044,z)],rng.choice(STRAW[1:]))
                face([(u+.124,cy+.04,z-.086),(u+.177,cy+.04,z+.159),(u+.168,cy+.048,z)],STRAW[6])


def _facade(back):
    # Deeply framed brick piers and projecting half-timbered cross gables.
    if not back:
        portal(0,0,0,4.4,5.75,.57,'rock',28,8.96)
        door('Granary','Saint Colman Granary',0,0,0,4.4,5.75,True)
        trim(0,0,0,4.4,5.75,.87,.279,'light',20)
        trim(0,0,0,4.99,6.045,.706,.137,'shade',20)
        for j in range(15):
            t0=j*pi/15+.007
            t1=(j+1)*pi/15-.007
            solid([(r*cos(a),3.55+r*sin(a)) for r,a in ((2.22,t0),(2.523,t0),(2.523,t1),(2.22,t1))],
                  -.469,-.42,'light' if j%4 else 'shade')
        for s in (-1,1):
            box(s*3.17,-.544,3.03,.12,.61,.12,'iron')
            lantern(s*3.17,-.785,2.75)
        for i in (-1,0,1):
            arch(.88*i,-.305,6.52,.648,1.88,.069,'glass')
            trim(.88*i,-.331,6.52,.648,1.88,.117,.072,'light')
    else:
        box(0,0,4.48,28,.57,8.96,'rock')
        block(0,0,28,.57)
        window(0,-.29,2.65,2.61,4.92)
    for side in (-1,1):
        for j in (0,1,2):
            u=side*(5.014+j*3.524)
            window(u,-.287,3.8,1.36,3.82)
            for z in (1.24,1.91,2.58):
                box(u,-.31,z,.21,.061,.324,'iron')
        for u in (8.72,13.48):
            box(side*u,-.401,4.4,.655,.764,8.96,'stone')
            box(side*u,-.493,.548,.931,.99,1.097,'shade')
            box(side*u,-.493,1.13,1.073,1.096,.148,'light')
            block(side*u,-.32,.899,.866)
    solid([(-14,8.943),(14,8.943),(0,19.86)],-.306,.19,'plaster')
    for k in range(-6,7):
        rise=10.91-abs(k)*1.56
        box(k*2,-.322,8.95+rise*.5,.207,.21,rise,'timber')
        if k:
            s=1 if k>0 else -1
            bar((k*2,-.326,9.06),(k*2-s*2,-.326,10.604),.172,.186,'oak')
    for z,w in ((8.99,28.52),(10.97,23.42),(13.94,15.29),(17.06,7.85)):
        box(0,-.352,z,w,.254,.235,'timber')
    for sign in (-1,1):
        bar((0,-.454,19.849),(sign*14.45,-.454,8.614),.399,.376,'timber')
        for u in (3,5,7):
            window(sign*u,-.4,11.173,1.1,2.47)
    # Ventilator behind a projecting hoist beam.
    box(0,-.499,13.616,3.46,.243,4.936,'timber')
    box(0,-.631,13.633,3.099,.073,4.609,'iron')
    for j in range(16):
        box(0,-.732,11.403+j*.28,3.12,.197,.175,'oak')
    bar((0,-.16,16.55),(0,-2.74,16.55),.38,.405,'timber')
    bar((0,-.51,15.32),(0,-1.78,16.528),.201,.253,'oak')
    beam((0,-2.414,15.98),(0,-2.414,7.34),.044,'oak')
    beam((-.11,-2.414,16.16),(.11,-2.414,16.16),.287,'iron',14)


def _shell():
    group('County • Wheatland tithe barn')
    with frame(0,34,0,pi): _facade(True)
    _facade(False)
    box(0,17,-.046,27.96,34,.144,'floor')
    for s in (-1,1):
        x=s*13.72
        box(x,17,4.487,.56,34,8.974,'rock')
        block(x,17,.56,34)
        for i in range(7):
            y=(i+.5)*34/7
            with frame(x+s*.27,y,0,s*pi/2):
                window(0,-.03,3.07,1.663,4.585)
            with frame(x-s*.29,y,0,-s*pi/2):
                arch(0,-.02,3.07,1.67,4.59,.055,'glass')
                trim(0,-.07,3.07,1.67,4.59,.188,.176,'stone')
                for j in range(3):
                    box((j-1)*.481,-.067,5.178,.039,.039,4.14,'gold')
                for z in (4.09,5.44,6.79): box(0,-.078,z,1.64,.067,.059,'oak')
            y=i*34/7
            box(x+s*.528,y,4.02,.931,.63,8.04,'stone')
            box(x+s*.528,y,.677,1.308,.917,1.354,'shade')
            block(x+s*.59,y,1.19,.941)
        solid([(0,19.65),(s*15.02,7.99),(s*15.02,8.39),(0,20.05)],-1,35,'slate')
        box(s*14.872,17,8.128,.426,36.18,.367,'timber')
        for i in range(19):
            y=-.844+i*1.979
            bar((0,y,19.71),(s*14.94,y,8.075),.224,.157,'oak')
        for k in range(1,7):
            box(s*2.081*k,17,19.643-k*1.62,.194,35.93,.204,'timber')
    beam((0,-1.109,20.08),(0,35.109,20.08),.211,'copper',10)
    for y in (4.55,17,29.45):
        with frame(0,y,18.44):
            for i in range(8):
                with frame(0,0,0,i*pi/4):
                    box(0,-1.69,1.649,1.402,.21,3.31,'timber')
                    for j in range(5):
                        box(0,-1.843,1.994+j*.26,1.317,.133,.141,'oak')
            cyl(0,0,3.34,2.15,.257,'copper',8,1.964)
            cyl(0,0,5.036,2.11,3.17,'slate',8,.21)
            ball(0,0,6.711,.22,.22,.37,'gold',8)
            cyl(0,0,7.389,.07,1.26,'iron',8)
    atelier.roof(0,17,29.1,35)


def _wheel(x,y,z,r):
    for s in (-1,1):
        with frame(x,y+s*.226,z):
            for j in range(20):
                a=j*tau/20
                b=(j+1)*tau/20
                bar((r*cos(a),0,r*sin(a)),(r*cos(b),0,r*sin(b)),.163,.16,'oak')
                bar(((r+.09)*cos(a),0,(r+.09)*sin(a)),((r+.09)*cos(b),0,(r+.09)*sin(b)),.053,.123,'iron')
            for j in range(5):
                a=j*pi/5
                bar((r*cos(a),0,r*sin(a)),(-r*cos(a),0,-r*sin(a)),.105,.102,'oak')
            beam((0,-.193,0),(0,.193,0),.244,'iron',12)


def _drum(x,y):
    with frame(x,y):
        block(0,0,4.982,4.71)
        box(0,0,.182,5.037,4.698,.329,'oak')
        for s in (-1,1):
            for t in (-1,1):
                box(s*1.146,t*1.532,1.499,.287,.289,2.834,'timber')
                bar((s*1.14,t*1.475,1.87),(s*1.983,t*1.475,.314),.231,.244,'oak')
            box(0,s*1.532,2.301,3.117,.333,.314,'oak')
        for j in range(16):
            a=j*tau/16
            box(.986*cos(a),0,2.354+.986*sin(a),.17,2.74,.176,'oak')
            beam((1.156*cos(a),-1.218,2.354+1.156*sin(a)),(1.156*cos(a),1.218,2.354+1.156*sin(a)),.049,'iron')
        beam((0,-2.28,2.354),(0,2.066,2.354),.143,'timber',12)
        _wheel(0,-1.959,2.354,1.552)
        for z in (2.052,2.79):
            box(1.708,0,z,1.19,2.948,.109,'pine')
        for s in (-1,1):
            box(2.205,1.401*s,2.58,.859,.167,.898,'oak')


def _hall(rng):
    group('County • Wheatland trusses and threshing engines')
    for i in range(8):
        y=.532+4.698*i
        box(0,y,8.766,27.4,.416,.518,'timber')
        box(0,y,14.269,13.8,.351,.372,'oak')
        box(0,y,13.937,.342,.362,10.29,'timber')
        for s in (-1,1):
            x=10.776*s
            box(x,y,4.32,.569,.515,8.64,'timber')
            box(x,y,.602,.862,.802,1.214,'stone')
            block(x,y,.917,.829)
            bar((x,y,5.671),(s*7.59,y,8.711),.389,.344,'oak')
            bar((x,y,8.769),(s*3.588,y,16.73),.273,.292,'timber')
            bar((s*4.98,y,8.81),(0,y,13.515),.222,.211,'oak')
            box(x,y,5.718,.661,.62,.152,'iron')
            lantern(x-s*.437,y,3.174)
        if i%2:
            beam((0,y,8.56),(0,y,5.63),.028,'iron')
            cyl(0,y,5.57,.74,.121,'iron',10)
            for j in range(5): lantern(.68*cos(j*tau/5),y+.68*sin(j*tau/5),5.83)
            lights.append((*atelier._world(0,y,5.11),1600))
    for x in (-6.28,6.28):
        for y in (7.73,20.77): _drum(x,y)
    for s in (-1,1):
        for j in range(7):
            y=3.03+4.642*j
            if j%2==1:
                _bundle(rng,s*12,y,.036,1.39)
                _bundle(rng,s*12.56,y+.27,.036,1.58)
                block(s*12.3,y,1.12,1.01)
            else:
                box(s*11.983,y,.769,1.43,2.97,1.431,'oak')
                for z in (.29,1.32): box(s*11.983,y,z,1.485,3.06,.083,'iron')
                block(s*11.983,y,1.51,3.09)
        for j in range(3):
            y=12.93+j*.91
            for k in range(4-j):
                x=s*(4.107+k*.961)
                ball(x,y,.55,.457,.418,.591,'linen',8)
                cyl(x,y,1.092,.102,.157,'oak',7,.203)
        block(5.48*s,13.91,3.789,2.991)
        box(s*6.172,29.513,.983,6.237,2.74,1.845,'oak')
        block(s*6.172,29.513,6.28,2.77)
        for k in range(4):
            box(s*(3.92+1.486*k),29.513,1.937,1.36,2.52,.137,'pine')
        for z in (.37,1.433): box(s*6.172,29.513,z,6.338,2.852,.113,'iron')
    box(0,32.99,.865,5.811,1.184,.179,'oak')
    block(0,32.99,5.87,1.19)
    for s in (-1,1):
        for t in (-1,1): box(2.61*s,32.99+t*.481,.442,.189,.159,.884,'timber')
        lantern(s*2.49,32.99,1.22)
        box(s*.315,32.83,.994,.624,.777,.067,'linen')
        for j in range(8): box(s*.308,32.54+j*.083,1.033,.422,.012,.008,'iron')


def _outskirts(rng):
    group('County • Wheatland shelterbelts')
    for x,y,d,n in [(-226,0,147,70),(-145,0,138,53),(-62,0,135,39),(34,0,140,62),
                    (137,0,133,47),(224,0,146,71)]:
        for j in range(n):
            u=x+rng.uniform(-2.31,2.31)
            v=rng.uniform(-d/2,d/2)
            if abs(v)<9 or abs(v-45)<3.2: continue
            fir(u,v,rng.uniform(5,15.1))
    for i in range(197):
        x=rng.uniform(-225,225)
        y=rng.choice((-1,1))*rng.uniform(75,80.36)
        if abs(x)<8 or 110<x<126: continue
        fir(x,y,rng.uniform(4.7,14.41))
    group('County • Wheatland field system')
    for s in (-1,1):
        for i,(x,w) in enumerate(((-185.5,65),(-103.5,65),(-29,42),(19.77,23),(181,66))):
            _field(rng,x,s*39,w,60,(s<0 and i in (0,3,4)) or (s>0 and i==1))
    for x,y,w,d in ((89,-48,79,37),(59,37,26,57)):
        _field(rng,x,y,w,d,False)
    for x in (-153,-54,42,144):
        box(x,0,-.034,3.6,132,.065,'gravel')
    for y in (71.7,-71.7):
        for s in (-1,1): box(113.7*s,y,-.034,220,3.148,.059,'gravel')


def build(manor,start):
    rng=random.Random(1664)
    _outskirts(rng)
    for i,x in enumerate((64,80,96,112)):
        manor(start+i,x,-16,pi,8.23,8.36)
    group('County • Wheatland yard')
    box(87,-10,-.036,63.9,12.2,.068,'gravel')
    box(94.366,34,-.036,39.877,58,.066,'gravel')
    box(95,10.91,-.015,6.1,14.67,.036,'paving')
    for x in (76.03,113.36):
        for y in (11,31,51):
            for j in range(3):
                _bundle(rng,x+.36*cos(j*tau/3),y+.36*sin(j*tau/3),0,1.573)
            block(x,y,1.38,1.4)
    with frame(95,18):
        _shell()
        _hall(rng)
