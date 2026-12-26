"""Gala bunting and wares for the four shops on the palace approach."""
from atelier import *


def _swag(y, crest, alternate, end_z, sag):
    # Brass-tipped outriggers anchor the garland above the projecting eaves.
    half = 6.47
    def height(x):
        return end_z - sag * (1 - (x / half) ** 2)

    for s in (-1, 1):
        x = s * half
        box(s*7.258, y, 5.037, .115, .171, .674, "iron")
        for h in (4.832, 5.231):
            beam((s*7.27,y,h), (x,y,h+.31), .046, "iron")
            ball(s*7.19,y,h,.05,.054,.05,"gold",6)
        beam((x,y,5.04), (x,y,end_z+.173), .052, "iron",8,.037)
        for h in (5.11,5.54,end_z):
            cyl(x,y,h,.067,.078,"gold",8)
        ball(x,y,end_z+.17,.079,.079,.129,"gold",8)
    for k in range(32):
        x0, x1 = half*(k/16-1),half*((k+1)/16-1)
        beam((x0,y,height(x0)), (x1,y,height(x1)), .017, "timber",5)

    def pennon(cx, w, h, color, phase):
        # Curved folds and the golden piping share the same underlying surface.
        def cloth(u, v, offset=0.):
            a = u*w*.5
            x = cx + a + .105*v*v
            depth = .018*sin(pi*u) + v*(.097*sin(phase+3.2*v) + .046*cos(2.6*u+.4*phase))
            return (x, y+depth+offset, height(cx+a) - h*v)
        def hem(u):
            return 1. - abs(u)*.41
        for j in range(8):
            a,b = j*.25-1, (j+1)*.25-1
            for f,g in ((0,.06),(.06,.36),(.36,.56),(.56,.94),(.94,1)):
                mat = "gold" if f == 0 or g == 1 else color
                face([cloth(a,hem(a)*f),cloth(a,hem(a)*g),
                      cloth(b,hem(b)*g),cloth(b,hem(b)*f)],mat)
        for s in (-1,1):
            for f,g in ((0,.3),(.3,.59)):
                beam(cloth(s,f),cloth(s,g),.009,"gold",4)
            u = s*.76
            beam(cloth(u-.058,0),cloth(u+.058,0),.029,"pine",6)
        for direction in (-1,1):
            # Four tapered lozenges echo the quatrefoil on the palace standards.
            for i in range(4):
                angle = pi*.5*i
                for t in (-1,1):
                    face([cloth((p*cos(angle)-q*sin(angle))*2/w,
                                .38+(p*sin(angle)+q*cos(angle))/h, .021*direction)
                          for p,q in [(0,0),(.071,.049*t),(.151,0)]],
                          "gold" if color!="linen" else crest)
        z = height(cx)-h
        px,py,_ = cloth(0,1)
        ball(px,py,z,.029,.029,.038,"gold",6)
        cyl(px,py,z-.068,.033,.099,"gold",6,.011)

    for side in (-1,1):
        for k,(cx,color) in enumerate(((2.076,crest),(2.861,"linen"),(3.66,alternate),(4.441,crest),(5.94,alternate))):
            pennon(cx*side,.567,.73+.167*(k%2),color,side*(k+2)*.876+y)
        xx=side*5.204
        top=height(xx)
        beam((xx,y,top), (xx,y,top-.34),.017,"iron",5)
        lantern(xx,y,top-.69)
        for k in range(3):
            ball(xx,y,top-.156*k,.044,.044,.048,"gold",6)


def _barrel(x,y,s):
    with frame(x,y):
        block(0,0,.71*s,.71*s)
        profile=((.011,.293),(.123,.319),(.414,.36),(.603,.36),(.879,.319),(.993,.292))
        def p(a,z,r):
            return (s*r*cos(a),s*r*sin(a),s*z)
        for j in range(16):
            a=j*tau/16
            b=(j+1)*tau/16
            for (z,r),(t,R) in zip(profile,profile[1:]):
                face([p(a,z,r),p(b,z,r),p(b,t,R),p(a,t,R)],"oak" if j%4 else "timber")
                face([p(a,z,r+.001),p(a+.018,z,r+.001),p(a+.018,t,R+.001),p(a,t,R+.001)],"timber")
        cyl(0,0,s*.968,s*.292,s*.032,'timber',16)
        for k in range(-2,3):
            d=.109*k
            box(0,d*s,.987*s,2*s*sqrt(.28**2-(abs(d)+.044)**2),.101*s,.01*s,'oak')
        for z,r in ((.058,.319),(.275,.356),(.738,.356),(.946,.317)):
            cyl(0,0,z*s,r*s,.05*s,"iron",16)
            for j in range(6):
                ball(*p(j*tau/6,z,r),.012*s,.012*s,.013*s,'gold',5)
        cyl(.174*s,0,.998*s,.042*s,.029*s,'pine',8)


def _crate(x,y,z,w,d,h):
    with frame(x,y,z):
        if z==0: block(0,0,w+.06,d+.05)
        for i in range(3):
            box(0,0,h*(i+.5)/3,w,d,h*.304,'oak')
        for s in (-1,1):
            for t in (-1,1):
                box(s*(w/2-.036),t*d/2,h*.5,.073,.055,h,'pine')
                for k in (.15,.86):
                    ball(s*(w/2-.036),t*(d/2+.029),k*h,.017,.011,.017,'iron',5)
            box(0,0,h*(.5+s*.462),w+.042,d+.068,.048,'timber')
            bar((-w*.393,s*(d*.5+.007),.055),(w*.393,s*(d*.5+.007),h-.055),
                .073,.032,'pine')
        for k in range(4):
            box(w*(k-1.5)*.236,0,h,w*.226,d,.02,'oak')


def _sack(x,y,s):
    with frame(x,y):
        block(0,0,.47*s,.48*s)
        rings=[]
        for j,(h,r) in enumerate(((0,.18),(.079,.252),(.35,.241),(.496,.15),(.552,.053),(.635,.107))):
            rings.append([(.072*h+r*cos(a)*(.932+.073*cos(5*a)),
                           r*sin(a)*(.972+.062*sin(5*a)),
                           h+.029*sin(a*5)*j/5) for a in (i*tau/16 for i in range(16))])
        for i,ring in enumerate(rings[1:]):
            for j in range(16):
                face([tuple(t*s for t in p) for p in
                      [rings[i][j-1],rings[i][j],ring[j],ring[j-1]]],"#b19b6c")
        cyl(.038*s,0,.548*s,.081*s,.053*s,"timber",10)
        cyl(.039*s,0,.596*s,.071*s,.008*s,"shade",10)
        for d in (-1,1):
            beam((.051*s,-.05*s,.54*s), (s*d*.083,-.155*s,.427*s), .012,"timber",5)


def _pot(x,y,s,seed):
    rng=random.Random(seed)
    with frame(x,y):
        block(0,0,.497*s,.49*s)
        for z,h,r,R,mat in ((.11,.22,.156,.263,"tile"),(.32,.2,.263,.201,"tile"),
                             (.41,.08,.232,.247,"copper"),(.445,.024,.19,.203,"timber")):
            cyl(0,0,z*s,r*s,h*s,mat,12,R*s)
        for j in range(16):
            a=j*tau/16
            c,d=cos(a),sin(a)
            l=rng.uniform(.206,.379)*s
            z=rng.uniform(.49,.717)*s
            face([(0,0,.449*s),(.15*c-.054*d,.15*d+.054*c,z), (l*c,l*d,z-.119*s),
                  (.15*c+.052*d,.15*d-.052*c,z)],"leaf" if j%2 else "hedge")
            if j%2:
                tip=(c*l*.68,d*l*.68,z+.135*s)
                beam((0,0,.439*s),tip,.007,"hedge",4)
                for i in range(5):
                    theta=i*tau/5
                    ball(tip[0]+.037*cos(theta),tip[1]+.037*sin(theta),tip[2],
                         .035,.035,.02,"flower" if seed%2 else "linen",5)
                ball(*tip,.024,.024,.03,"gold",6)


def _bolts():
    # Rolled lengths of wool in the tailor's guild colours, with leather ties.
    with frame(-2.753,-1.054):
        _crate(0,0,0,1.06,.69,.431)
        for i,m in enumerate(("navy","red","linen","sage","ochre")):
            with frame(0,(i-1)*.212 if i<3 else (i-3.5)*.212,.561 if i<3 else .748):
                beam((-.454,0,0),(.454,0,0),.108,m,12)
                for s in (-1,1):
                    beam((s*.293,0,0),(s*.329,0,0),.115,"timber",12)
                    beam((s*.454,0,0),(s*.468,0,0),.036,"oak",8)


def build():
    group("Procession • Festival of the Crown")
    _swag(-24.97,"red","navy",6.98,1.11)
    _swag(-12.10,"navy","red",6.77,.97)
    group("Procession • Drapers and brewers")
    with frame(-7.56,-23.63,0,pi/2):
        _sack(2.15,-.982,1.03)
        _sack(2.735,-1.055,1.28)
        _sack(2.513,-1.608,.877)
        _barrel(3.448,-1.114,.918)
        _pot(-2.31,-1.114,1.11,1)
    with frame(7.56,-23.63,0,-pi/2):
        _barrel(-3.236,-.88,1.014)
        _barrel(-2.426,-.767,.96)
        _barrel(-2.873,-1.574,.872)
        _crate(2.413,-.867,0,.821,.703,.597)
        _crate(2.48,-.845,.611,.65,.625,.426)
    with frame(-7.56,-13.47,0,pi/2):
        _pot(2.373,-.942,1.43,2)
        _pot(3.102,-.848,.978,3)
        _pot(-2.477,-.918,1.096,4)
    with frame(7.56,-13.47,0,-pi/2):
        _bolts()
        _crate(2.588,-1.108,0,.756,.708,.642)
        _pot(3.394,-.99,1.15,5)
