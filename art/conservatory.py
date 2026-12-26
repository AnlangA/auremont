"""The Palm House. A glass central nave, fern galleries, and winter water garden."""
import atelier
import stairs
from atelier import *

_FRAME = '#21494a'
_AZURE = ('#608891','#56838b','#73999c','#8eafb0','#789fa6','#aed3d0')
_PALM = ('#274d39','#46834b','#60893e','#8b9b3a','#326947','#648d57')
_TROPICAL = ('#eb782b','#efb13b','#df526c','#cb3853','#fbe190')
_PITCH = 2.5


def _arch_roof(cx, radius, spring, rise, seg, rng):
    """Curved glazing with alternating tilted ventilation bays and scalloped ridge crest."""
    def arc(i,y,off=0):
        a = pi*i/seg
        return (cx-(radius+off)*cos(a),y,spring+(rise+off)*sin(a))
    for i in range(seg+1):
        bar(arc(i,-10.17),arc(i,10.17),.105,.098,_FRAME)
    for j in range(9):
        y = j*_PITCH-10
        wide = j%2==0
        for i in range(seg):
            a,b=arc(i,y),arc(i+1,y)
            bar(a,b,.19 if wide else .081,.22 if wide else .078,_FRAME)
            if j==8:
                continue
            # The unglazed panels are skylights, bringing shafts of daylight inside.
            if (i+j*3)%7!=0 and i not in (seg//2-2,seg//2+1):
                face([a,b,arc(i+1,y+_PITCH),arc(i,y+_PITCH)],rng.choice(_AZURE))
            if i in (seg//2-2,seg//2+1):
                outer = i if i<seg//2 else i+1
                inner = i+1 if i<seg//2 else i
                p,q=arc(outer,y,.37),arc(outer,y+_PITCH,.37)
                face([p,q,arc(inner,y+_PITCH),arc(inner,y)],'#82acb4')
                bar(p,q,.068,.068,'copper')
                bar(p,arc(outer,y),.046,.046,_FRAME)
        if wide:
            for i in range(seg):
                bar(arc(i,y,-.37),arc(i+1,y,-.37),.068,.092,'copper')
                bar(arc(i,y,-.37),arc(i+1,y),.052,.052,_FRAME)
        if j in (0,8):
            # Half sunbursts in each gable, with slender radial fanlight irons.
            z=(cx,y,spring)
            for i in range(seg):
                face([z,arc(i,y),arc(i+1,y)],rng.choice(_AZURE))
                bar(z,arc(i,y),.08,.152,_FRAME)
            for f,m in ((.62,'gold'),(.75,_FRAME)):
                def radial(k):
                    pt=arc(k,y)
                    return cx+(pt[0]-cx)*f,y,spring+(pt[2]-spring)*f
                for i in range(seg):
                    bar(radial(i),radial(i+1),.074,.174,m)
            box(cx,y,spring,2*radius,.23,.24,_FRAME)
    z=spring+rise
    box(cx,0,z+.092,.25,20.76,.224,'copper')
    box(cx,0,z+.224,.16,20.77,.055,'gold')
    for j in range(21):
        h=1.43 if j%5==0 else .54
        cyl(cx,j-10,z+.25+.5*h,.103,h,'gold',5,.011)
        if j%5==0:
            ball(cx,j-10,z+.98,.171,.171,.223,'gold',7)
        if j<20:
            face([(cx,j-10,z+.25),(cx,j-9.5,z+.67),(cx,j-9,z+.25)],_FRAME)


def _wall(count,width,base,top,rng,plinth=True):
    # The lanterns remain open between panes at the top of the pilasters.
    w=count*width
    if plinth:
        box(0,0,base/2,w,.48,base,'stone')
        box(0,0,.144,w,.62,.263,'shade')
        box(0,0,base-.056,w,.58,.157,'light')
        block(0,0,w,.48)
    box(0,0,top-.132,w,.28,.26,_FRAME)
    l=top-base
    box(0,0,base+.64*l,w,.15,.119,_FRAME)
    for i in range(count):
        x=width*(i+.5-.5*count)
        # Glazing between freestanding pilasters. Preserve the open upper vents.
        span=width-.14
        lower=.64*l-.06
        height=l-.27 if i%3 else lower
        with sash(x,-.09,base,span,height,opening=0):
            box(x,-.09,base+height/2,.059,.14,height,_FRAME)
            for s in (-1,1):
                u=x+s*span*.25
                box(u,-.09,base+lower/2,span*.5,.035,lower,rng.choice(_AZURE[2:]))
                if i%3:
                    upper=height-.64*l-.06
                    box(u,-.09,base+height-upper/2,span*.5,.035,upper,rng.choice(_AZURE[:4]))
                    bar((x+s*span*.5,-.09,base+.64*l),(x,-.09,top-.27),.049,.128,'copper')
        if not i%3:
            for s in (-1,1):
                bar((x+s*width*.5,0,base+.64*l),(x,0,top-.13),.049,.128,'copper')
    for i in range(count+1):
        x=width*(i-.5*count)
        box(x,0,base+l/2,.13,.243,l,_FRAME)
        if i%2==0:
            box(x,-.12,base+l/2,.137,.168,l,'copper')
            box(x,-.14,top-.224,.26,.22,.193,'gold')


def _portal():
    portal(0,-10,0,3.4,5,.57,'stone',6.3,6.36)
    door('Conservatory','Royal Palm House',0,-10,0,3.4,5,True)
    trim(0,-10.32,0,3.4,5,.24,.35,'light',16)
    trim(0,-10.38,0,4.13,5.365,.21,.067,'gold',16)
    trim(0,-9.69,0,3.4,5,.19,.25,'light',16)
    box(0,-10.03,6.21,6.56,.835,.34,'shade')
    box(0,-10.03,6.384,6.79,.96,.184,'light')
    solid([(-3.33,6.44),(0,7.65),(3.33,6.44)],-10.45,-9.87,'copper')
    for s in (-1,1):
        x=s*2.61
        box(x,-10.42,.51,.761,.69,1.02,'shade')
        cyl(x,-10.43,3.38,.284,4.83,'light',12,.203)
        for z,m,r in ((1.01,'light',.37),(1.22,'gold',.31),(5.53,'gold',.28),
                      (5.72,'light',.34),(5.92,'shade',.42)):
            cyl(x,-10.43,z,r,.192,m,10)
        block(x,-10.42,.74,.76)
        bar((s*3.41,-10.48,6.52),(0,-10.48,7.79),.157,.189,'gold')
        lantern(s*2.112,-10.74,3.55)
        bar((s*2.62,-10.52,3.99),(s*2.112,-10.74,3.97),.071,.067,'iron')
        with frame(s*4.575,-10):
            _wall(2,1.425,1.01,6.36,random.Random(761))
    with frame(0,-10):
        _wall(8,1.5,6.393,9.33,random.Random(90),False)
    # Palmette crest in the tympanum.
    for i in range(-4,5):
        a=i*.33
        ux,uz=sin(a),cos(a)
        solid([(0,6.576),(.36*ux-.102*uz,6.576+.36*uz+.102*ux),
               (.787*ux,6.576+.787*uz),(.36*ux+.102*uz,6.576+.36*uz-.102*ux)],-10.541,-10.476,'gold')


def _pillars():
    for s in (-1,1):
        for j in range(5):
            x=s*6
            y=5*j-10
            box(x,y,.4,.79,.84,.8,'stone')
            cyl(x,y,4.8,.215,8.0,_FRAME,8,.154)
            block(x,y,.8,.84)
            for z,r,m,h in ((.21,.54,'shade',.32),(.79,.43,'light',.22),(.99,.31,'gold',.128),
                            (4.66,.29,'copper',.35),(4.83,.31,'gold',.08),(8.76,.28,'gold',.18),
                            (8.97,.29,_FRAME,.19),(9.11,.318,'gold',.076)):
                cyl(x,y,z,r,h,m,8)
            if j in (1,2,3):
                beam((x,y,7.25),(x-1.16*s,y,9.17),.091,'copper')
                beam((x,y,3.46),(x+1.13*s,y,4.93),.08,'copper')
                for t in (-1,1):
                    beam((x,y,3.62),(x,y+t*1.54,4.76),.086,'copper')
                bar((x,y,4.87),(x-.69*s,y,4.87),.11,.1,'iron')
                bar((x-.67*s,y,4.87),(x-.67*s,y,4.34),.026,.026,'gold')
                lantern(x-.67*s,y,3.99)
        box(x,0,4.71,.36,20,.31,_FRAME)
        box(x,0,9.29,.37,20.3,.29,_FRAME)


def _frond(p,a,l,width,lift,drop,rng,n=6,fan=False):
    """Segmented, folded leaves. Each vane follows an arcing central rib."""
    u,v=cos(a),sin(a)
    x,y,z=p
    def point(t,q,e):
        w=width*sin(pi*t)**.7
        return (x+l*t*u-q*v*w,y+l*t*v+q*u*w,z+lift*t-drop*t*t-w*e)
    color=rng.randrange(len(_PALM)-1)
    for j in range(n):
        h,k=j/n,(j+1)/n
        for side in (-1,1):
            poly=[point(h,0,0),point(k,0,0)]
            if j<n-1: poly.append(point(k,side,.24))
            if j: poly.append(point(h+.034 if fan else h,side,.22))
            else: poly.append(point(.055,side,.24))
            if side<0: poly.reverse()
            face(poly,_PALM[color+(side>0)])


def _palm(x,y,h,rng):
    dx,dy=rng.uniform(-.51,.51),rng.uniform(-.31,.31)
    n=round(h*2.6)
    def trunk(t): return x+dx*t**2,y+dy*t**2,.61+h*t
    for i in range(n):
        beam(trunk(i/n),trunk((i+1)/n),.181,'bark',7,.239)
    for j in range(16):
        t=j/16
        _frond(trunk(1),j*2.39996,rng.uniform(1.89,2.76),rng.uniform(.31,.58),
               2.44+t,4.351-3.02*t,rng,9,True)
    for i in range(5):
        a=i*2*pi/5
        ball(x+dx+cos(a)*.29,y+dy+sin(a)*.29,h+.46,.142,.142,.199,'oak',6)


def _planter(x,y,w,d,rng,tall=True):
    block(x,y,w,d)
    box(x,y,.27,w,d,.54,'shade')
    box(x,y,.52,w+.097,d+.097,.16,'light')
    box(x,y,.618,w-.26,d-.26,.046,'timber')
    if tall:
        _palm(x,y,rng.uniform(3.58,5.25),rng)
    for j in range(8):
        u=x+rng.uniform(-.37,.37)*w
        v=y+rng.uniform(-.37,.37)*d
        for i in range(7):
            _frond((u,v,.623),2.4*i+j,rng.uniform(.39,.97),.17,
                   rng.uniform(1,2.23),rng.uniform(.51,1.4),rng,4)
        for i in range(3):
            zz=rng.uniform(1.18,1.83)
            ux=u+rng.uniform(-.27,.27)
            vy=v+rng.uniform(-.19,.19)
            beam((u,v,.63),(ux,vy,zz),.014,'hedge',3)
            c=rng.choice(_TROPICAL)
            for k in range(4):
                a=k*pi/2
                face([(ux,vy,zz-.03),(ux+.063*cos(a-.82),vy+.063*sin(a-.82),zz+.099),
                      (ux+.135*cos(a),vy+.135*sin(a),zz+.148),
                      (ux+.066*cos(a+.82),vy+.066*sin(a+.82),zz+.098)],c)


def _pool(rng):
    # Fluted bronze coping with Egyptian lotuses and lily leaves.
    with frame(0,2.71):
        for z,r,h,m in ((.096,2.85,.193,'shade'),(.28,2.7,.32,'copper'),
                        (.47,2.78,.133,'gold'),(.55,2.82,.105,'light'),(.614,2.55,.036,'water')):
            cyl(0,0,z,r,h,m,32)
        for k in range(4):
            block(0,0,5.58,2.17,k*pi/4)
        for j in range(24):
            r=rng.uniform(1,2.18)
            x,y=r*cos(j*2.4),r*sin(j*2.4)
            cyl(x,y,.652,.243,.029,rng.choice(_PALM),9)
            if j%3==0:
                for i in range(7):
                    a=i*2*pi/7
                    face([(x,y,.664),(x+.098*cos(a-.7),y+.098*sin(a-.7),.723),
                          (x+.173*cos(a),y+.173*sin(a),.891),
                          (x+.098*cos(a+.7),y+.098*sin(a+.7),.723)],'linen' if j%2 else '#df526c')
                ball(x,y,.744,.058,.058,.081,'gold',6)
        cyl(0,0,1.04,.46,.88,'shade',14,.216)
        cyl(0,0,1.64,.27,.38,'copper',18,.89)
        cyl(0,0,1.843,.891,.053,'gold',18)
        cyl(0,0,1.875,.818,.035,'water',18)
        for i in range(8):
            a=i*pi/4
            def jet(t):
                return (cos(a)*(.85+.55*t),sin(a)*(.85+.55*t),1.91+.1*t-1.39*t*t)
            for j in range(4): beam(jet(j/4),jet((j+1)/4),.025,'#aed3d0',4)
        cyl(0,0,2.17,.146,.66,'copper',8,.046)
        ball(0,0,2.54,.139,.139,.185,'gold')


def _rose():
    """Sun dial with inset two-tone lotus petals above the main entrance."""
    with frame(0,-10.347,11.75):
        def point(a,r,y): return (r*cos(a),y,r*sin(a))
        beam((0,.15,0),(0,.014,0),1.966,_FRAME,32)
        beam((0,.014,0),(0,-.018,0),1.81,'glass',32)
        for j in range(32):
            a,b=tau*j/32,tau*(j+1)/32
            for r,m,w in ((1.873,'gold',.076),(1.684,'copper',.047)):
                bar(point(a,r,-.04),point(b,r,-.04),w,.11,m)
        for j in range(16):
            a=tau*j/16
            r=1.58 if j%2==0 else 1.17
            poly=[point(a,.268,-.074),point(a+.201,.88,-.074),
                  point(a,r,-.074),point(a-.201,.88,-.074)]
            face(poly,'#8eafb0' if j%2 else 'copper')
            for i in range(4): bar(poly[i-1],poly[i],.045,.056,'gold')
            beam(point(a,1.689,.159),point(a,2.33,.159),.066,_FRAME,5,.009)
        beam((0,-.125,0),(0,-.03,0),.392,'gold',16)
        ball(0,-.178,0,.266,.171,.266,'glow',12)


def _seat(x,y,a):
    with frame(x,y,0,a):
        block(0,0,2.19,.79)
        for j in range(6):
            box(0,.12*j-.31,.514,2.28,.106,.076,'oak')
        for j in range(4):
            box(0,.292+.026*j,.728+.122*j,2.28,.052,.098,'oak')
        for side in (-1,1):
            x=.944*side
            box(x,0,.433,.108,.71,.112,_FRAME)
            for sign in (-1,1):
                bar((x,.29*sign,0),(x,.18*sign,.5),.074,.084,_FRAME)
            bar((x,.24,.411),(x,.41,1.155),.072,.083,_FRAME)
            beam((x,-.24,.514),(x,-.199,.751),.041,_FRAME,6)
            beam((x,-.257,.755),(x,.332,.765),.046,'copper',6)
            ball(x,-.257,.755,.053,.063,.064,'gold',6)


def _canopy_walk():
    # The upper walk follows the iron spring line of the two lateral roofs.
    z = 4.74
    stairs.gallery(0, 8.37, z, 11.67, 2.74, 'copper')
    stairs.rail((-3.32, 7, z), (3.32, 7, z))
    bar((-5.86, 7, z-.19), (5.86, 7, z-.19), .17, .24, _FRAME)
    for side in (-1, 1):
        stairs.flight(4.04*side, .12, 0, 0, 1.44, 6.88, z, 'copper')
        stairs.rail((4.76*side, 7, z), (5.79*side, 7, z))
        stairs.rail((5.79*side, 7, z), (5.79*side, 9.74, z))
        beam((6*side, 5, 3.41), (5.76*side, 7.07, z-.17), .13, _FRAME)

def build():
    rng=random.Random(1397)
    group('District • Palm House')
    atelier.roof(0,0,32,20)
    box(0,0,.014,31.9,19.8,.035,'paving')
    for s in (-1,1):
        for x in (2.28,5.08,7.49,14.49):
            box(s*x,0,.038,.18,19.9,.023,'shade')
        with frame(16*s,0,0,pi*s/2):
            _wall(10,2,1.08,4.74,rng)
        # Open the clerestory into the nave, clear of the curved side roofs.
        with frame(6*s,0,0,-pi*s/2):
            _wall(10,2,4.74,9.33,rng,False)
        for t in (-1,1):
            with frame(11*s,10*t,0,pi if t==1 else 0):
                _wall(5,2,1.08,4.74,rng)
        _arch_roof(11*s,5,4.74,4.27,14,rng)
    with frame(0,10,0,pi): _wall(8,1.5,1.08,9.33,rng)
    _portal()
    _pillars()
    _rose()
    _arch_roof(0,6,9.33,6.17,20,rng)
    group('District • Lotus and fern beds')
    _pool(rng)
    _canopy_walk()
    for s in (-1,1):
        for y in (-3.31,1.81):
            _seat(15.06*s,y,-pi*s/2)
        _seat(3.54*s,8.68,0)
        for y in (-5.73,.11,5.92): _planter(11.24*s,y,4.17,4.24,rng)
        _planter(5.33*s,-12.44,4.49,2.52,rng,False)
        _planter(12.54*s,-12.44,4.49,2.52,rng,False)
        for y in (-3.81,4.24):
            lights.append((*atelier._world(9.42*s,y,5.54),832))
    for y in (-5.14,3.58):
        lights.append((*atelier._world(0,y,7.3),1380))
