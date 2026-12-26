"""The sailmaker and the fishwife, on the eastern waterfront."""
from atelier import *
from woodland import fir


def barrel(x,y):
    block(x,y,1.1,1.1)
    cyl(x,y,.34,.49,.68,'oak',12,.568)
    cyl(x,y,.99,.568,.62,'oak',12,.486)
    for h,r in ((.12,.525),(.582,.58),(.744,.58),(1.19,.526)):
        cyl(x,y,h,r,.073,'iron',12)
    cyl(x,y,1.32,.45,.04,'pine',12)


def net(x,y,a):
    with frame(x,y,0,a):
        block(0,0,7.3,.61)
        for s in (-1,1):
            cyl(3.52*s,0,1.85,.124,3.75,'timber',8)
            cyl(3.52*s,0,3.31,.156,.18,'oak',8)
        def knot(u,v):
            t=1-u*u/12.25
            return (u,.27*t+.13*sin(v*pi),3.34-.73*t-2.14*v)
        for i in range(14):
            u=-3.5+i*.5
            for v,m in ((0,'pine'),(1,'timber')):
                beam(knot(u,v),knot(u+.5,v),.03,m,5)
            ball(*knot(u+.25,0),.114,.085,.161,('ochre','linen','red')[i%3],6)
            for j in range(5):
                v=j/5
                for b in (0,1):
                    beam(knot(u+b*.5,v),knot(u+(1-b)*.5,v+.2),.013,'timber',3)


def skiff():
    # Stem to stem, the bilge curves up in the bow. Inboard knees
    # and cross seats are visible above the gunwale.
    block(0,0,8.85,2.88)
    def section(t,s,k):
        z,r=((0,.08),(.17,.64),(.49,1.09),(.83,1.24),(1.12,1.34),(1.22,1.36))[k]
        return (4.32*t,s*r*(1-abs(t)**2.45),.72+z+.52*t**4)
    for s in (-1,1):
        for i in range(20):
            t=i*.1-1
            for k,m in enumerate(('timber','oak','oak','navy','pine')):
                p=section(t,s,k)
                q=section(t+.1,s,k)
                face([p,q,section(t+.1,s,k+1),section(t,s,k+1)],m)
                beam(p,q,.031,'timber' if k<4 else 'gold',4)
            beam(section(t,s,5),section(t+.1,s,5),.067,'oak',5)
        for i in range(-3,4):
            t=i*.21
            for k in range(5):
                beam(section(t,s,k),section(t,s,k+1),.049,'pine',4)
    for t in (-1,1):
        box(t*2.17,0,.49,.287,3.25,.36,'timber')
        for b in (-1,1):
            box(t*2.17,1.206*b,.34,.293,.368,.74,'oak')
            bar((t*2.17,b*1.38,.53),(t*2.17,b*.863,1.12),.19,.21,'timber')
    for i in (-1,0,1):
        box(i*2.093,0,1.55,.468,2.44-abs(i)*.41,.112,'oak')
    beam((-4.43,.32,1.69),(4.51,.53,2.06),.065,'pine',8)


def loft():
    with frame(12,-7):
        # Raked shed, open on every side, with a sail bent onto the yard.
        for s in (-1,1):
            for k in (-1,1):
                x=s*6.24
                y=k*3.87
                box(x,y,2.82,.31,.31,5.69,'timber')
                box(x,y,.374,.56,.55,.79,'stone')
                block(x,y,.57,.57)
                bar((x,y,4.15),(s*4.85,y,5.53),.22,.22,'oak')
                bar((x,y,4.15),(x,k*2.43,5.53),.22,.22,'oak')
            box(0,s*3.87,5.51,12.91,.32,.33,'timber')
            box(s*6.24,0,5.52,.32,8.44,.33,'oak')
            for i in range(7):
                u=-6.24+i*2.08
                bar((u,0,7.97),(u,s*4.52,5.36),.195,.201,'timber')
            face([(-6.79,0,8.148),(6.79,0,8.148),(6.79,s*4.67,5.43),(-6.79,s*4.67,5.43)],'slate')
            box(0,s*4.66,5.36,13.73,.163,.24,'copper')
        box(0,0,8.16,13.77,.2,.215,'copper')
        roof(0,0,13.4,8.9)
        box(0,0,-.067,13.47,8.56,.182,'floor')
        skiff()
        for i in range(16):
            def pt(t,v):
                return (-5.92+11.84*t,3.63-.84*sin(pi*t)*sin(pi*v),5.31-v*(4.75-3.63*t))
            a,b=i/16,(i+1)/16
            for k in range(5):
                q,r=k/5,(k+1)/5
                face([pt(a,q),pt(b,q),pt(b,r),pt(a,r)],'red' if i in (0,15) or k==4 else 'linen')
                beam(pt(a,q),pt(a,r),.012,'pine',3)
        block(0,3.49,11.95,.54)
        for x in (-5.54,5.54):
            lantern(x,-3.78,4.06)
            beam((x,-3.78,4.38),(x,-3.78,5.43),.028,'iron')
        for x in (4.77,5.9):barrel(x,1.37)
        barrel(-5.42,-2.2)


def fishmarket():
    with frame(-11,-6):
        for s in (-1,1):
            for t in (-1,1):
                box(4*s,2.1*t,1.8,.182,.182,3.67,'timber')
                block(4*s,2.1*t,.29,.29)
            box(0,2.1*s,3.58,8.4,.2,.198,'oak')
            for i in range(12):
                a=-4.5+i*.75
                m='linen' if i%2 else 'navy'
                face([(a,0,4.92),(a+.75,0,4.92),(a+.75,s*2.51,3.45),(a,s*2.51,3.45)],m)
                solid([(a,3.48),(a+.75,3.48),(a+.75,3.23),(a+.375,3.034),(a,3.23)],s*2.5,s*2.539,m)
        roof(0,0,9,5)
        box(0,0,4.94,9.33,.134,.15,'timber')
        for i in (-1,0,1):
            with frame(2.23*i,-1.48):
                block(0,0,2.05,1.19)
                box(0,0,.507,2.08,1.204,1.025,'oak')
                box(0,0,1.056,2.14,1.266,.094,'pine')
                box(0,0,1.127,1.95,1.111,.06,'linen')
                for s in (-1,1):
                    box(1.021*s,0,1.194,.084,1.26,.19,'oak')
                    box(0,.609*s,1.194,2.11,.071,.19,'oak')
                for j in range(-3,4):
                    with frame(.254*j,0,1.242,.071*sin(j)):
                        ball(0,-.052,0,.108,.373,.088,('sage','copper','shade')[i+1],8)
                        face([(-.112,.438,0),(.112,.438,0),(0,.2,.012)],'copper')
                        for s in (-1,1):ball(s*.043,-.267,.066,.015,.018,.015,'iron',5)
        for x in (-3.936,3.936):lantern(x,-2.39,2.69)
        for x in (-2.4,-1.25,2.41):barrel(x,1.61)


def build(manor,start):
    manor(start,-11.5,12,0,8.5,8)
    manor(start+1,11.5,12,0,8.5,8)
    group('Outskirts • Herring Lane')
    box(0,0,-.042,5.7,51.96,.1,'paving')
    box(0,3.42,-.047,49.88,5.15,.097,'gravel')
    for s in (-1,1):
        box(11.5*s,8.92,-.041,3.94,7.01,.094,'paving')
        box(s*11.37,-8.72,-.046,17.19,18.85,.089,'gravel')
        for x,y in ((20.6,9.9),(19.3,18.23),(5.51,20.51),(20.4,-19.41),(5.46,-20.33)):
            fir(x*s,y,7.7+sin(x))
        net(s*12.5,-16,0)
        net(s*21.6,-8,pi/2)
    fishmarket()
    group('Outskirts • Red Tern sail loft')
    loft()
