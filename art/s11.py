"""Joiners' court, from green timber to dressed boards."""
from atelier import *
from woodland import fir
import atelier


def fence(x,y,length,a):
    with frame(x,y,0,a):
        count=ceil(length/3.15)
        d=length/count
        block(0,0,length+.2,.23)
        for i in range(count+1):
            u=d*(i-count/2)
            h=1.25+.053*sin(i*8.2)
            box(u,0,h*.5,.184,.195,h,'timber')
            cyl(u,0,h+.065,.14,.13,'oak',4,.022)
            if i<count:
                for k in (.45,.97):
                    box(u+d/2,-.081,k,d,.127,.151,'oak')
                if i%2==0:
                    bar((u,-.117,.43),(u+d,-.117,1.02),.1,.089,'timber')


def log(x,y,z,l,r):
    beam((x-l*.5,y,z),(x+l*.5,y,z),r,'bark',9,r*.953)
    for s in (-1,1):
        u=x+s*l/2
        beam((u,y,z),(u+s*.009,y,z),r*.834,'pine',9)
        beam((u+s*.009,y,z),(u+s*.012,y,z),r*.49,'oak',8)


def wheel(x,y):
    def pt(i,r):
        a=tau*i/16
        return x+r*cos(a),y,.676+r*sin(a)
    for i in range(16):
        beam(pt(i,.605),pt(i+1,.605),.072,'oak',6)
        beam(pt(i,.664),pt(i+1,.664),.029,'iron',5)
        if not i%2:
            beam(pt(i,0),pt(i,.586),.035,'pine',5)
    beam((x,y-.153,.676),(x,y+.153,.676),.149,'timber',10)
    beam((x,y-.171,.676),(x,y+.171,.676),.096,'iron',10)


def cart():
    with frame(7,-5,0,-.49):
        block(0,0,4.45,2.39)
        block(-3.12,0,2.08,1.14)
        for x in (-1.28,1.28):
            beam((x,-1.16,.676),(x,1.16,.676),.091,'iron',8)
            for s in (-1,1):wheel(x,s*1.042)
        for i in range(7):
            box(0,.241*(i-3),.846,4.065,.225,.128,'oak')
        for s in (-1,1):
            box(-1,.48*s,.728,6.26,.142,.15,'timber')
            for x in (-1.72,0,1.72):
                box(x,.84*s,1.329,.121,.119,1.275,'timber')
                box(x,.84*s,1.85,.131,.133,.097,'iron')
            for z in (1.,1.41):
                box(0,.766*s,z,3.962,.096,.166,'oak')
        for k in range(3):
            for j in range(4-k):
                log(.098*sin(j+4*k),.344*(j-(3-k)/2),1.09+k*.292,4.22,.17)
        for u in (-1.635,1.615):
            bar((u,0,1.85),(u,.855,1.211),.048,.046,'linen')
            bar((u,0,1.85),(u,-.855,1.211),.048,.046,'linen')


def saw_table(x,y,a):
    with frame(x,y,0,a):
        block(0,0,4.36,1.63)
        for u in (-1.49,1.49):
            for s in (-1,1):
                bar((u,s*.636,.028),(u,s*.226,1.014),.143,.143,'timber')
            box(u,0,.427,.123,1.133,.154,'oak')
            box(u,0,1,.224,1.24,.153,'timber')
        box(0,0,.451,3.443,.104,.114,'oak')
        for j in (-1,0,1):
            box(0,j*.332,1.127,4.21,.312,.101,'pine')
        box(-.42,.121,1.251,3.31,.375,.146,'oak',.025)
        # A bow saw with actual teeth and an iron tensioning rod.
        with frame(.515,.167,1.327,pi/2):
            for s in (-1,1):
                box(s*.522,0,.254,.075,.073,.595,'timber')
            box(0,0,.279,1.105,.064,.079,'oak')
            box(0,0,.051,1.039,.026,.063,'iron')
            for j in range(20):
                u=-.487+j*.05
                face(((u,0,.021),(u+.038,0,-.014),(u+.049,0,.021)),'iron')
            beam((-.55,0,.473),(.55,0,.473),.012,'iron',5)
        box(1.631,-.205,1.264,.306,.166,.167,'timber')
        box(1.631,-.205,1.187,.32,.178,.019,'iron')
        ball(1.72,-.205,1.396,.054,.065,.073,'oak',7)


def rack():
    with frame(-13,-16):
        for x in (-5.8,0,5.8):
            for s in (-1,1):
                box(x,2.66*s,2.005,.28,.28,4.015,'timber')
                block(x,2.66*s,.36,.36)
                box(x,2.66*s,.235,.42,.42,.47,'basalt')
                bar((x,2.66*s,2.99),(x,1.48*s,3.996),.18,.177,'oak')
                bar((x,2.84*s,4.08),(x,0,5.23),.22,.204,'timber')
            box(x,0,4,.244,5.61,.237,'timber')
        for s in (-1,1):
            box(0,s*2.67,4.042,12.87,.211,.276,'oak')
            face(((-6.62,0,5.4),(6.62,0,5.4),(6.62,3.4*s,4.015),(-6.62,3.4*s,4.015)),'tile')
            box(0,s*3.395,4.004,13.31,.143,.207,'timber')
        beam((-6.66,0,5.43),(6.66,0,5.43),.116,'copper',8)
        atelier.roof(0,0,13,6.8)
        for s in (-1,1):
            block(s*2.938,0,4.79,2.4)
            for i in range(7):
                for j in range(5):
                    box(2.93*s+.054*sin(j+i),.465*(j-2),.18+.272*i,
                        4.651,.442,.163,'oak' if (j+i)%3 else 'pine')
                for u in (-1.82,1.82):
                    box(2.93*s+u,0,.311+i*.272,.16,2.4,.11,'timber')
        lantern(0,2.977,3.08)


def build(manor,start):
    manor(start,-11.5,10.37,0,8.6,8.45)
    manor(start+1,11.5,10.37,0,8.48,8.13)
    group("Outskirts • The cedar yard")
    box(0,0,-.029,5.32,51.99,.063,'gravel')
    box(0,4.52,-.024,49.99,4.06,.064,'paving')
    box(0,-11.475,-.027,40.81,21.6,.063,'gravel')
    for s in (-1,1):
        box(s*11.5,8.16,-.021,3.86,4.68,.067,'paving')
        fence(s*14.28,-23.44,17.63,0)
        fence(s*22.9,-12.67,21.21,pi/2)
        fence(s*22.9,15.82,15.05,pi/2)
        fence(s*13.26,23.67,19.5,0)
        for u,v,h in ((19.8,10,9.42),(19.7,19.6,11.8),(5.26,19.6,9.06),(8.33,21.19,7.05),
                      (3.88,8.16,6.75),(20.77,-5.33,7.23),(20.31,-20.9,9.51)):
            fir(s*u,v,h)
        for u,v in ((4.25,1.51),(4.25,-22.93),(4.25,23.4)):
            with frame(u*s,v):
                box(0,0,1.555,.188,.183,3.126,'timber')
                box(0,0,.211,.361,.361,.463,'stone')
                block(0,0,.33,.33)
                box(0,0,2.984,1.135,.137,.14,'oak')
                lantern(-.448*s,0,2.642)
    cart()
    saw_table(-8,-6,.19)
    saw_table(-14,-6.8,-.09)
    rack()
    group("Outskirts • Cedar seasoning beds")
    for u,v,a in ((12.48,-15.48,.027),(16.95,-6.51,pi/2)):
        with frame(u,v,0,a):
            block(0,0,6.42,3.44)
            for x in (-2.31,2.31):
                box(x,0,.116,.225,3.26,.232,'oak')
            for j in range(4):
                for k in range(6-j):
                    log(.125*sin(k+j),.519*(k-(5-j)/2),.484+.441*j,6.155,.252)
    with frame(-17.56,-2.81):
        block(0,0,1.32,1.07)
        cyl(0,0,.38,.641,.783,'bark',12,.49)
        cyl(0,0,.78,.453,.06,'pine',12)
        solid([(-.324,.819),(-.14,.808),(.16,1.05),(.14,1.19),(-.09,1.12)],-.095,.095,'iron')
        bar((-.021,0,1.04),(.83,0,1.724),.071,.078,'oak')
