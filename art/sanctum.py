"""Vaulted processional hall beneath the citadel's occupied upper floors."""
from atelier import *
import stairs

BRONZE = '#9c6e43'
BASALT = '#41424c'
LEAD = '#181e2f'
LAPIS = '#234d78'
SAPPHIRE = '#318fc0'
RUBY = '#92213b'
PEARL = '#afd3da'
BAYS = (-24.96,-15.56,-6.16,3.24,12.64,22.04)
COL = 8.08


def profile(n=8):
    # Intersection of two circular arcs, with the centres splayed by half a span.
    stop = acos(1/3)
    return [(max(0,1.5*cos(stop*i/n)-.5),sin(stop*i/n)/sin(stop)) for i in range(n+1)]


def ridge(points,r,m):
    """Continuous hexagonal rib, with a common profile at each joint."""
    rings=[]
    for i,p in enumerate(points):
        a,b=points[max(i-1,0)],points[min(i+1,len(points)-1)]
        dx,dy,dz=(v-u for u,v in zip(a,b))
        t=hypot(dx,dy)
        l=hypot(t,dz)
        u=(dy/t,-dx/t,0)
        v=(dx*dz/(l*t),dy*dz/(l*t),-t/l)
        ring=[]
        for j in range(6):
            angle=j*pi/3
            ring.append(tuple(x+r*(f*cos(angle)+g*sin(angle)) for x,f,g in zip(p,u,v)))
        rings.append(ring)
    for a,b in zip(rings,rings[1:]):
        for j in range(6):
            face([a[j-1],a[j],b[j],b[j-1]],m)


def panel(r,h,base,y,m):
    p=[(-r,y,base),(r,y,base)]
    for side in (1,-1):
        line=[(side*r*x,y,h-1.57*r*(1-q)) for x,q in profile(6)]
        p.extend(line if side>0 else line[-2::-1])
    face(p,m)


def jewel(x,y,z,w,h,m):
    face([(x-w,y,z),(x,y,z-h),(x+w,y,z),(x,y,z+h)],m)


def glass(w,h,base=0):
    """Slender lancet with coloured trefoils and a fillet of yellow glass."""
    for k,d,m in ((.5,.01,'shade'),(.466,.04,BRONZE)):
        panel(w*k,base+h-(.5-k)*w,base+(.5-k)*w,-d,m)
    with sash(0,-.07,base+.049*w,w*.902,h-.098*w,opening=h-.81*w):
        panel(w*.451,base+h-.049*w,base+.049*w,-.07,LEAD)
        panel(w*.406,base+h-.094*w,base+.094*w,-.09,LAPIS)
        line=base+h-w*.66
        for s in (-1,1):
            with frame(s*.195*w,-.105):
                panel(.169*w,line,base+.171*w,-.01,LEAD)
                n=max(2,round(h/w))
                step=(line-base-.34*w)/n
                for i in range(n):
                    p=base+.17*w+(i+.5)*step
                    jewel(0,-.025,p,.157*w,.469*step,SAPPHIRE if i%2 else PEARL)
                    jewel(0,-.032,p,.096*w,.354*step,'glow' if i%2 else RUBY)
                    if not i:
                        continue
                    jewel(0,-.03,p-.5*step,.059*w,.093*w,'gold')
        for i in range(4):
            a=pi*i/2
            jewel(cos(a)*w*.083,-.136,line+(.145+sin(a)*.083)*w,w*.062,w*.086,'glow')
    box(0,-.128,base,w*1.11,.39,.17,'shade')


def rose(r):
    """The sun and its sixteen flames, cut like the great wheel on the west organ."""
    def disk(scale,y,m):
        face([(r*scale*cos(j*pi/24),y,r*scale*sin(j*pi/24)) for j in range(48)],m)
    def p(u,a,d):
        return (u*r*cos(a),-d,u*r*sin(a))
    for j,(d,m) in enumerate(((1.08,'rock'),(1.036,'shade'),(1.026,'gold'))):
        disk(d,-.021*j-.01,m)
    with sash(0,-.073,-r,2*r,2*r,round_pane=True):
        for j,(d,m) in enumerate(((1.,LEAD),(.906,BRONZE),(.888,LEAD),(.49,BRONZE),
                                  (.47,LEAD),(.247,'gold'),(.225,RUBY)),start=3):
            disk(d,-.021*j-.01,m)
        for i in range(16):
            a=pi*i/8
            c=a+pi/16
            for d,low,high,m in ((.14,.477,.872,PEARL),(.158,.538,.812,LAPIS),
                                 (.182,.257,.455,SAPPHIRE)):
                rad=(low+high)*.5
                w=.171 if d!=.158 else .124
                face([p(low,a,d),p(rad,a-w,d),p(high,a,d),p(rad,a+w,d)],m)
            face([p(.55,a,.17),p(.66,a-.064,.17),p(.764,a,.17),
                  p(.66,a+.064,.17)],'glow' if i%2 else RUBY)
            for t in (.08,.236):
                lo,hi=(.913,.992) if t<.1 else (.11,.211)
                for u in (a,c):
                    face([p(lo,u,t),p((lo+hi)/2,u-.075,t),p(hi,u,t),
                          p((lo+hi)/2,u+.075,t)],'glow' if t<.1 else 'gold')
            face([p(.07,a,.29),p(.1,c,.29),p(.07,a+pi/8,.29),(0,-.29,0)],'glow')
            for s in (-1,1):
                face([p(.512,c,.136),p(.617,c+s*.095,.136),p(.835,c,.136)],SAPPHIRE)
        beam((0,-.24,0),(0,-.39,0),.079*r,'glow',12)
    for i in range(32):
        a=i*pi/16
        beam(p(1.046,a,-.08),p(1.046,a,.16),.013*r,'gold',5)


def vault(y0,y1):
    """Blue star vault with crossing ribs, ridge bosses and side wall arches."""
    cy=(y0+y1)*.5
    ry=(y1-y0)*.5
    pr=profile()
    for sx in (-1,1):
        for sy in (-1,1):
            def pt(x,y,t):
                return (sx*COL*x,cy+sy*ry*y,12.55+8.92*t)
            for (a,f),(b,g) in zip(pr,pr[1:]):
                l=[pt(a,a,f),pt(b,b,g),pt(1,b,g)]
                r=[pt(b,b,g),pt(a,a,f),pt(b,1,g)]
                if a<1:
                    l.append(pt(1,a,f))
                    r.insert(2,pt(a,1,f))
                face(l,LEAD)
                face(r,'navy')
            ridge([pt(a,a,f) for a,f in pr],.186,BRONZE)
            ridge([pt(1,a,f) for a,f in pr],.21,'shade')
            if sy<0 or y1==BAYS[-1]:
                ridge([pt(a,1,f) for a,f in pr],.246,'shade')
            for i in (2,4,6):
                (a,f),(b,g)=pr[i],pr[i+1]
                for rev in (0,1):
                    k=(1+a)/2
                    def ornament(u,v):
                        t=f+(g-f)*v-.005
                        j=a+(b-a)*v
                        return pt(k+u,j,t) if rev else pt(j,k+u,t)
                    face([ornament(-.056,.54),ornament(0,.02),ornament(.056,.54),ornament(0,.95)],'gold')
    cyl(0,cy,21.27,.55,.31,'gold',10,top=.76)
    cyl(0,cy,21,.184,.39,BRONZE,10,top=.503)


def gallery(gate_side=0, stairwell=False):
    """Four-centred open arcade supporting an inset clerestory. Local +Y points away from nave."""
    p=profile(7)
    for s in (-1,1):
        curve=[(s*4.52*x,5.78+4.83*t) for x,t in p]
        solid(curve+[(0,11.58),(s*4.52,11.58)],-.225,.45,'rock')
        for y in (-.29,.46):
            ridge([(x,y,z) for x,z in curve],.217,'shade')
        ridge([(x,-.348,z+.312) for x,z in curve],.067,BRONZE)
    box(0,-.076,11.56,9.4,1.01,.22,'shade')
    box(0,-.115,11.84,9.4,.91,.14,BRONZE)
    box(0,.089,16.9,9.47,.46,10.134,'rock')
    for i in (-1,0,1):
        with frame(i*2.25,-.187,0):
            glass(2.156,8.21-1.87*abs(i),12.24)
    with frame(0,5.838):
        for j in (-1,0,1):
            with frame(2.2*j,0):
                if gate_side and j == gate_side:
                    glass(2.1,3.78,4.34)
                else:
                    glass(2.1,7.8-1.17*abs(j),1.39)
        span = 6.37 if gate_side else 9.4
        center = -gate_side*(9.4-span)*.5
        box(center,0,.63,span,.26,1.21,'rock')
        box(center,-.06,1.237,span,.34,.108,BRONZE)
    # The new landing slab spans this aisle, with openings for the stairs.
    for s in (-1,1):
        ridge([(4.55*s*x,5.75,5.57+5.18*t) for x,t in p],.21,'shade')
        if not stairwell:
            for dy in (.43,5.72):
                ridge([(4.55*s*x,3.066+(dy-3.066)*x,5.57+5.29*t) for x,t in p],.126,BRONZE)


def pier(y):
    block(0,y,1.89,1.86)
    cyl(0,y,6.29,.665,12.59,'rock',10)
    for z,r,q,h,m in ((.19,1.092,1.092,.38,BASALT),(.53,1.061,.851,.34,'shade'),
                      (.817,.88,.88,.22,BRONZE),(5.42,.86,.86,.17,'gold'),
                      (5.67,.82,1.015,.32,BASALT),(5.911,1.067,1.067,.187,'shade'),
                      (11.91,.819,.859,.184,'gold'),(12.17,.83,1.114,.38,'shade'),
                      (12.42,1.13,1.13,.18,BASALT)):
        cyl(0,y,z,r,h,m,8,top=q)
    for j in range(8):
        with frame(0,y,0,j*pi/4):
            cyl(0,-.63,6.28,.153,11.58,'shade' if j%2 else BASALT,7)


def halls():
    for k,(a,b) in enumerate(zip(BAYS,BAYS[1:])):
        vault(a,b)
        for side in (-1,1):
            with frame(side*COL,(a+b)/2,0,-side*pi/2):
                gallery(side if k == 0 else 0, stairwell=k in (1,2))
    for side in (-1,1):
        with frame(side*COL,0):
            for j,y in enumerate(BAYS):
                pier(y)
                if 0 < j < len(BAYS)-1:
                    with frame(0,y,0,-side*pi/2):
                        banner(0,-1.098,10.89,1.72,6.59)
                        beam((0,-.48,10.89),(0,-1.086,10.89),.066,BRONZE)
                box(5.69*side,y,5.38,.609,1.27,10.77,'rock')
                box(5.664*side,y,.48,.717,1.58,.92,'shade')
                block(5.68*side,y,.746,1.49)
                if y == -6.16:
                    continue  # Keep the stairwell clear of the cross-rib.
                for s in (-1,1):
                    ridge([(side*(3.052+s*2.713*x),y,5.76+5.13*t) for x,t in profile(6)],
                          .213,'shade')
    for y,a in ((-25.18,pi),(22.17,0)):
        with frame(0,y,0,a):
            for side in (-1,1):
                with frame(10.97*side,0):
                    glass(3.829,8.27,1.69)
            if a:
                with frame(0,0,14.26):
                    rose(4.58)
                for s in (-1,1):
                    banner(5.48*s,-.28,13.68,2.36,10.05)
            else:
                with frame(0,0,13.58):
                    rose(6.061)
                for i in range(-3,4):
                    with frame(i*1.763,0):
                        glass(1.66,5.82,1.04)


def pavement():
    # Square flagstones with clipped corners and bronze cabochons in the joints.
    for i in range(-8,8):
        for k in range(28):
            x,y=1.74*(i+.5),-25.26+1.69*(k+.5)
            u,v,t=.863,.838,.117
            tile=[(-u+t,-v),(u-t,-v),(u,-v+t),(u,v-t),
                  (u-t,v),(-u+t,v),(-u,v-t),(-u,-v+t)]
            face([(x+a,y+b,.047) for a,b in tile],BASALT if (i+k)%2 else 'rock')
            if i<7 and k<27:
                face([(x+.87+t*cos(a*pi*.5),y+.845+t*sin(a*pi*.5),.054) for a in range(4)],BRONZE)
    # The runner starts on the threshold and ends at the lowest stair.
    box(0,-6.15,.059,4.97,38.7,.011,RUBY)
    box(0,-6.15,.068,3.76,38.7,.011,'red')
    for s in (-1,1):
        for x,w,m in ((1.886,.056,'gold'),(2.36,.085,BRONZE),(2.46,.033,'gold')):
            box(x*s,-6.15,.079,w,38.67,.012,m)
        for i in range(64):
            x,y=s*2.113,-25.119+.602*i
            face([(x-.173,y,.084),(x,y-.269,.084),(x+.173,y,.084),(x,y+.269,.084)],BRONZE)
    for k in range(10):
        with frame(0,-23.5+3.854*k,.081):
            for r,z,m in ((1.638,0,BRONZE),(1.573,.004,RUBY),(.924,.009,BRONZE),(.801,.013,LEAD)):
                face([(r*cos(i*pi/4),r*sin(i*pi/4),z) for i in range(8)],m)
            for i in range(8):
                with frame(0,0,.022,i*pi/4):
                    face([(0,.08,0),(.173,.48,0),(0,1.369,0),(-.173,.48,0)],'gold')


def choir():
    for s in (-1,1):
        for i in range(9):
            with frame(5.012*s,-13.84+i*2.357):
                block(0,0,3.84,.78)
                box(0,-.296,.815,3.65,.112,.68,'timber')
                box(0,-.306,1.156,3.681,.141,.089,BRONZE)
                box(0,.064,.514,3.65,.584,.119,'oak')
                box(0,.064,.616,3.53,.505,.106,RUBY)
                for x in (-1.82,1.82):
                    box(x,0,.487,.133,.724,.946,'timber')
                    box(x,-.256,.66,.179,.202,1.261,'oak')
                    cyl(x,-.256,1.389,.135,.261,'gold',5,top=0)
                for x in (-1.18,0,1.18):
                    jewel(x,-.36,.85,.107,.21,BRONZE)


def candle(x,y,z,h):
    cyl(x,y,z+h/2,.061,h,'linen',5)
    cyl(x,y,z+h+.103,.067,.207,'glow',5,top=0)


def votive(rng,n,off):
    block(0,0,n*.237+.3,.78)
    for s in (-1,1):
        cyl(s*(n-1)*.115,0,.44+off*.5,.123,.88+off,BRONZE,6,top=.076)
        cyl(s*(n-1)*.115,0,.112,.301,.22,BASALT,7,top=.16)
    for k in range(2):
        y,z=k*.325-.1625,.87+off+k*.231
        box(0,y,z-.098,n*.239+.27,.332,.209,'iron')
        box(0,y,z,n*.239+.32,.363,.063,'gold')
        for i in range(n):
            candle((i-(n-1)/2)*.239,y,z+.014,rng.uniform(.209,.653))


def wheel():
    # Suspended crown lamps and their fine bronze chains.
    beam((0,0,10.14),(0,0,17.12),.049,'gold')
    cyl(0,0,10.79,.19,.935,'glow',8,top=.362)
    cyl(0,0,10.27,.1,.312,'gold',8,top=.351)
    for i in range(12):
        with frame(0,0,0,i*pi/6):
            box(0,-2.29,11.27,1.239,.103,.394,BRONZE)
            box(0,-2.29,11.453,1.258,.147,.081,'gold')
            candle(0,-2.29,11.487,.504)
            if not i%2:
                beam((0,-2.29,11.31),(0,0,14.23),.027,'gold',5)
                beam((0,-2.29,11.2),(0,0,10.59),.042,'gold',5)
            cyl(0,-2.29,10.918,.025,.518,'gold',5,top=.178)


def reliquary():
    """A winged sword in a solar monstrance above the sanctuary steps."""
    # Follow the carpet up the existing six carved risers. The stepped wings
    # and the rear plinth are solid at street height.
    with frame(0,13.109,.068):
        stairs.register(3.34,6*.317,1.28)
    for side in (-1,1):
        block(side*3.9,16.9,4.01,7.44)
    block(0,17.9,3.79,5.44)
    for i in range(6):
        w,start,h=11.9-.527*i,13.18+i*.317,.24+i*.215
        box(0,16.9,h/2,w,2*(16.9-start),h,'rock')
        box(0,16.9,h-.041,w+.05,2*(16.936-start),.081,'shade')
        box(0,start-.045,h-.113,w-.16,.052,.031,BRONZE)
        box(0,start-.071,h-.08,3.34,.049,.245,'red')
        box(0,start+.128,h+.014,3.34,.393,.03,'red')
        for s in (-1,1):
            box(1.53*s,start+.128,h+.043,.077,.39,.03,'gold')
    with frame(0,16.89):
        for z,w,d,h,m in ((1.461,5.37,2.51,.221,LEAD),(1.634,5.115,2.29,.127,'gold'),
                          (2.061,4.86,2.12,.816,BASALT),(2.516,5.19,2.31,.113,BRONZE),
                          (2.65,5.42,2.46,.15,LEAD),(2.77,5.49,2.55,.09,'gold')):
            box(0,0,z,w,d,h,m)
        for i in range(-4,5):
            jewel(i*.53,-1.073,2.071,.213,.349,BRONZE)
            jewel(i*.53,-1.087,2.071,.145,.265,RUBY if i%2 else 'gold')
        for x in (-2.31,2.31):
            for y in (-1,1):
                cyl(x,y,2.06,.18,.824,BRONZE,8,top=.132)
        for z,r,t,h,m in ((2.918,1.26,1.26,.249,BASALT),(3.133,1.298,1.16,.193,BRONZE),
                          (3.39,1.076,.647,.339,'gold'),(3.706,.592,.361,.337,LEAD)):
            cyl(0,0,z,r,h,m,12,top=t)
        # Solar halo pierced by a set of sixteen long and sixteen short gilded rays.
        def radial(a,r,y):
            return (r*cos(a),y,6.74+r*sin(a))
        for j in range(32):
            a=j*pi/16
            for radius,m,d,t in ((1.788,'gold',.469,.092),(1.569,BRONZE,.427,.047)):
                beam(radial(a,radius,d),radial(a+pi/16,radius,d),t,m,6)
            face([radial(a,1.713,.454),radial(a+.063,1.982,.454),
                  radial(a,2.743 if j%2 else 3.367,.454),radial(a-.063,1.982,.454)],'gold')
            if not j%2:
                beam(radial(a,1.698,.345),radial(a,1.698,.486),.133,'glow',7)
        # Overlapping hammered feathers pick up the light at alternating angles.
        for side in (-1,1):
            for j in range(8):
                x=5.401-j*.391
                z=9.965-j*.746
                rootx=.472+j*.106
                rootz=5.128-j*.159
                a=(side*rootx,.685,rootz)
                b=(side*x,.664,z)
                c=(side*.47*x,.484,rootz+.68)
                e=(side*x*.94,.567,rootz+.22+(z-rootz)*.66)
                mid=(side*(x+rootx)*.5,.162,(z+rootz)*.5-.357)
                for p,q,m in ((a,c,BRONZE),(c,b,'gold'),(b,e,BRONZE),(e,a,'gold')):
                    face([p,mid,q],m)
            cyl(side*1.05,.46,4.03,.118,2.44,BRONZE,7)
        # A four-sided blade reflects different colours at the two bevels.
        for s in (-1,1):
            face([(0,-.292,3.57),(s*.273,-.361,6.691),(0,-.509,6.697)],PEARL if s<0 else 'shade')
            face([(0,-.312,3.86),(s*.057,-.498,6.667),(0,-.516,6.697)],'glow')
            solid([(s*x,z) for x,z in ((0,6.58),(1.08,6.53),(1.509,6.802),
                                        (1.55,7.165),(1.16,6.891),(0,6.85))],-.533,-.203,'gold')
        cyl(0,-.364,7.64,.122,1.721,RUBY,8)
        for i in range(6):
            cyl(0,-.364,7.149+i*.215,.144,.061,'gold',8)
        for z,r,m in ((6.73,.415,'gold'),(6.73,.323,RUBY),(8.536,.246,'gold')):
            ball(0,-.543 if m=='gold' else -.723,z,r,.219,r,m,8)
        jewel(0,-.956,6.731,.131,.228,'glow')


def build():
    group('Crown Court - Cathedral of Stars')
    halls()
    pavement()
    choir()
    reliquary()
    rng=random.Random(328)
    for s in (-1,1):
        for y in (-18.92,-7.27,4.12,14.83):
            with frame(12.982*s,y,0,-s*pi/2):
                votive(rng,7,0)
        for x,y,z in ((3.92,12.929,0),(5.69,11.88,0),(3.641,15.927,1.305)):
            with frame(s*x,y):
                votive(rng,5,z)
    for y in (-10.86,7.94):
        with frame(0,y,4.2):
            wheel()
