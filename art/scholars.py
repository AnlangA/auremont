"""The Astral College. A copper observatory stands over its octagonal reading room."""
from atelier import *
import stairs

A = pi/8
AZURE = '#182b43'
BRONZE = '#ae7842'


def _profile(points,n=32,phase=0):
    """Sweep a moulding without end caps. Listed materials face the outside."""
    for (r,z,_),(r2,z2,m) in zip(points,points[1:]):
        for j in range(n):
            a,b=phase+j*tau/n,phase+(j+1)*tau/n
            face([(r*cos(a),r*sin(a),z),(r*cos(b),r*sin(b),z),
                  (r2*cos(b),r2*sin(b),z2),(r2*cos(a),r2*sin(a),z2)],m)


def _archband(x,y,z,w,h,t,m,n=12):
    # Front and back of a continuous band over arches.
    for s in (-1,1):
        box(x+s*(w+t)*.5,y,z+(h-w/2)*.5,t,.21,h-w/2,m)
    for i in range(n):
        def point(k,r):
            return x+r*cos(pi*k/n), z+h-w/2+r*sin(pi*k/n)
        solid((point(i,w/2),point(i+1,w/2),point(i+1,w/2+t),point(i,w/2+t)),
              y-.114,y+.114,m if i!=n//2 else 'light')


def _column(x,y,z,h,r,grand=False):
    """Segmented Tuscan order with torus, neck rings and square abacus."""
    box(x,y,z+.41*r,2.72*r,2.72*r,.82*r,'shade')
    box(x,y,z+h-.18*r,2.67*r,2.67*r,.36*r,'light')
    with frame(x,y,z):
        _profile([(1.24*r,.82*r,None),(1.24*r,1.04*r,'light'),
                  (1.07*r,1.25*r,'light'),(.97*r,1.32*r,BRONZE),
                  (r,1.52*r,'shade'),(.83*r,h-1.44*r,'light'),
                  (.98*r,h-1.20*r,'shade'),(.87*r,h-1.08*r,'gold'),
                  (1.23*r,h-.5*r,'light'),(1.23*r,h-.36*r,BRONZE)],12)
        if grand:
            # The brass inlaid channels taper with the shaft.
            for j in range(12):
                with frame(0,0,0,j*pi/6):
                    face([(-.042,-r-.001,r*1.63),(.042,-r-.001,r*1.63),
                          (.031,-.835*r,h-r*1.53),(-.031,-.835*r,h-r*1.53)],BRONZE)
            for angle in range(4):
                with frame(0,0,0,angle*pi/2):
                    for s in (-1,1):
                        beam((s*r*.84,-r*.87,h-.79*r),(s*r*.84,-r*1.19,h-.79*r),
                             .33*r,'shade',8)
                        beam((s*r*.84,-r*1.19,h-.79*r),(s*r*.84,-r*1.23,h-.79*r),
                             .18*r,'gold',8)


def _dial(y,z,r):
    """An astronomical regulator with lunette, individual batons and gilded hands."""
    for radius,d,m in [(1.1,.04,'shade'),(1.04,.09,'light'),(.987,.135,BRONZE),
                        (.932,.168,AZURE),(.694,.18,'gold'),(.675,.193,'navy')]:
        beam((0,y-d,z),(0,y-d-.055,z),r*radius,m,48)
    for j in range(60):
        a=tau*j/60
        t=.16 if j%5==0 else .055
        def p(k,b): return (r*k*sin(a),y-b,z+r*k*cos(a))
        bar(p(.91-t,.245),p(.91,.245),.074 if j%5==0 else .024,.04,'gold')
    for a,h in [(pi*1.7,.48),(pi*.32,.73)]:
        bar(p(-.17,.285),p(h,.285),.071,.053,'gold')
    beam((0,y-.259,z),(0,y-.346,z),.13,'gold',12)


def _pediment(w,y,z,h,d,m):
    solid([(-w/2,z),(w/2,z),(0,z+h)],y,y+d,m)
    for s in (-1,1):
        bar((s*w*.51,y,z-.04),(0,y,z+h+.01),.23,d*.09+.23,'light')
        bar((s*w*.53,y-.036,z+.15),(0,y-.036,z+h+.28),.12,d*.091+.31,'copper')
    box(0,y+d*.5,z-.11,w+.48,d+.24,.22,'light')


def _front():
    with frame(0,-16.5):
        portal(0,0,0,3.8,5.4,.84,'stone',36,10.55)
        door('Academy','Astral College',0,0,0,3.8,5.4,True)
        for y in (-.43,.43):
            trim(0,y,0,3.8,5.4,.31,.24,'shade',18)
            trim(0,y,0,4.24,5.62,.23,.13,'gold',18)
        _archband(0,-.556,0,4.5,5.75,.43,'light',15)
        solid([(-.18,5.68),(.18,5.68),(.33,6.35),(-.33,6.35)],-.78,-.61,'gold')
        for s in (-1,1):
            for x in (3.19,5.89):
                _column(x*s,-2.8,0,8.42,.53,True)
                block(x*s,-2.8,1.43,1.43)
                _column(x*s,-.44,0,8.42,.47)
                block(x*s,-.48,1.21,1.06)
            with frame(4.53*s,-.58,0):
                banner(0,-.18,7.5,1.5,4.26)
                box(0,-.24,2.59,.18,.62,.17,'iron')
                lantern(0,-.54,2.29)
            for i in range(3):
                box(s*(2.85+i*1.1),-1.738,8.567,.67,3.386,.288,'shade')
        for h,w,d,t,m in [(8.63,13.75,4.01,.42,'light'),(8.88,14.1,4.22,.14,'gold'),
                          (9.36,13.87,4.1,.85,'stone'),(9.87,14.28,4.45,.27,'shade'),
                          (10.09,14.68,4.72,.18,'light')]:
            box(0,-d*.5+.291,h,w,d-.582,t,m)
        for j in range(27):
            box((j-13)*.519,-3.601,9.61,.235,.25,.32,'light')
        _pediment(14.3,-4.036,10.27,4.37,4.036,'stone')
        _dial(-4.122,10.72,1.95)
        # Volutes flanking the clock and a central stepped crest.
        for s in (-1,1):
            for j in range(5):
                x=s*(2.44+.5*j)
                box(x,-4.086,10.75,.28,.18,1.77-j*.31,'copper')
            for z,x in ((10.56,6.75),(13.02,2.76)):
                cyl(s*x,-3.986,z,.244,.7,'stone',8,.12)
                ball(s*x,-3.986,z+.42,.19,.19,.22,'gold',8)
        cyl(0,-3.996,14.99,.19,.53,'copper',8,.09)
        ball(0,-3.996,15.44,.255,.255,.255,'gold',8)


def _bay(x,width,inside):
    # High semicircular windows with dark inset glass and gilded fanlights.
    y=0
    w=width*.58
    z=1.46
    trim(x,y-.111,z,w,6.93,.211,.235,'shade',12)
    trim(x,y-.125,z,w+.47,7.165,.16,.096,'light',12)
    center=z+6.93-w*.5
    if not inside:
        with sash(x,y-.048,z,w,6.93,arched=True):
            arch(x,y-.048,z,w,6.93,.104,'glass',12)
            for s in (-1,0,1):
                box(x+s*w*.248,-.134,(z+center)*.5,.064,.065,center-z,'timber')
            for i in range(5):
                box(x,-.142,z+i*(center-z)*.25,w,.064,.073,'gold' if i==4 else 'timber')
            for i in range(1,6):
                bar((x,-.13,center),(x+w*.5*cos(i*pi/6),-.13,center+w*.5*sin(i*pi/6)),
                    .041,.064,'gold')
    box(x,-.156,z-.06,w+.91,.43,.16,'light')
    box(x,-.148,z-.216,w+.71,.35,.14,'shade')
    box(x,-.217,8.51,.31,.247,.53,'light')


def _envelope():
    _front()
    # Orders around all four façades, centered relative to the rotunda.
    for i in range(4):
        n=8
        length,depth=(36,33) if i%2==0 else (33,36)
        pitch=length/n
        with frame(0,0,0,i*pi/2):
            with frame(0,-depth*.5):
                if i:
                    box(0,0,5.275,length,.84,10.55,'stone')
                    block(0,0,length,.84)
                with frame(0,-.42):
                    for j in range(n):
                        x=(j-.5*(n-1))*pitch
                        if i!=0 or abs(x)>7.3:
                            _bay(x,pitch,False)
                        for z,d,h,m in [(.23,.62,.46,'rock'),(.63,.47,.34,'shade'),(.885,.59,.17,'light')]:
                            if i!=0 or abs(x)>3:
                                box(x,0,z,pitch,d,h,m)
                    for j in range(n+1):
                        x=(j-n*.5)*pitch
                        if not i and abs(x)<7: continue
                        box(x,0,4.944,.612,.566,8.11,'light')
                        box(x,-.3,4.76,.31,.08,7.12,'shade')
                        box(x,-.34,4.76,.247,.08,6.89,'stone')
                        for z,w,d,h,m in [(.51,1.1,.84,1.02,'stone'),(1.11,.94,.83,.17,'shade'),
                                          (8.45,.77,.67,.21,'shade'),(8.72,.94,.83,.34,'light'),
                                          (9.03,1.14,.82,.23,'shade')]:
                            box(x,0,z,w,d,h,m)
                        block(x,0,1.06,.81)
                    for z,w,d,h,m in [(9.2,1.72,.91,.21,'light'),(9.56,1.32,.55,.51,'shade'),
                                      (9.84,1.97,.932,.124,'gold'),(10.19,2.14,1.07,.59,'light'),
                                      (10.57,2.37,1.31,.19,'copper')]:
                        box(0,0,z,length+w,d,h,m)
                    for j in range(n*4):
                        box((j+.5)*pitch/4-length*.5,-.29,9.53,.33,.41,.38,'light')
                # Interior bays are flanked by tall walnut bookcases below the clerestory.
                with frame(0,.43,0,pi):
                    for j in range(n):
                        x=(j-.5*(n-1))*pitch
                        if i or abs(x)>6.8: _bay(x,pitch,True)
                    if i:
                        box(0,0,.43,length-.79,.51,.83,'timber')
                    else:
                        for s in (-1,1):
                            box(s*10,0,.43,14.8,.51,.83,'timber')
        # Roof terrace and coffered soffit around the octagon.
        outer=depth*.5+.38
        hw=length*.5+.38
        inner=10.14
        with frame(0,0,0,i*pi/2):
            for z,m in [(10.54,'copper'),(10.08,'oak')]:
                q=inner/sqrt(2)
                face([(-hw,-outer,z),(hw,-outer,z),(q,-q,z),
                      (inner*tan(A),-inner,z),(-inner*tan(A),-inner,z),(-q,-q,z)],m)
            for x in range(-15,16,3):
                box(x,-(outer+10.0)/2,9.99,.23,outer-9.8,.224,'timber')
            for t in range(3): box(0,-(11.6+t*1.63),9.99,29,.19,.167,'timber')
            # Parapet with paired pilasters and a recessed horizontal course.
            for z,w,d,h,m in [(10.76,0,.5,.22,'stone'),(11.15,0,.32,.61,'shade'),(11.57,.3,.53,.27,'light')]:
                box(0,-outer+.31,z,length+w,d,h,m)
            for j in range(17):
                box((j-8)*length/16,-outer+.31,11.14,.31,.58,.815,'light')


def _cupola(x,y):
    with frame(x,y):
        box(0,0,11.1,5.5,5.5,1.1,'stone')
        box(0,0,11.74,5.78,5.78,.29,'light')
        cyl(0,0,13.365,2.31,3.08,'stone',8)
        _profile([(2.41,11.86,None),(2.48,12.2,'shade'),(2.42,12.43,'light')],8)
        for i in range(8):
            with frame(0,0,0,A+i*pi/4):
                arch(0,-2.16,12.74,.9,1.84,.12,'glass',6)
                trim(0,-2.225,12.74,.9,1.84,.09,.107,'light',6)
                box(0,-2.266,13.59,.055,.038,1.68,'gold')
                box(.855,-2.17,13.67,.25,.32,2.61,'light')
        _profile([(2.38,14.84,None),(2.59,15.04,'light'),(2.59,15.17,'gold'),
                  (2.78,15.26,'copper'),(2.33,15.63,'copper'),(2.23,16.37,'copper'),
                  (1.88,17.3,'copper'),(1.31,18.01,'copper'),(.46,18.63,'copper'),
                  (.36,18.83,'gold')],16)
        cyl(0,0,19.17,.39,.79,'shade',8,.17)
        ball(0,0,19.55,.29,.29,.29,'gold')
        cyl(0,0,20.04,.071,1.03,'gold',6,.015)


def _drum():
    group('Astral College | Octagonal arcade')
    apothem=10.13
    w=apothem*tan(A)
    # Each pendentive carries one of eight paired lights.
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            with frame(0,-apothem):
                _column(w,0,0,5.81,.68,True)
                block(w,0,1.84,1.84)
                arch_radius=w-.69
                poly=[(-w,10.13),(w,10.13),(w,5.81)]+[
                    (cos(pi*j/16)*arch_radius,5.81+sin(pi*j/16)*arch_radius)
                    for j in range(17)]+[(-w,5.81)]
                solid(poly,-.47,.47,'stone')
                for y in (-.53,.53):
                    trim(0,y,5.61,arch_radius*2,arch_radius+.20,.23,.42,'light',16)
                    trim(0,y,5.61,arch_radius*2+.81,arch_radius+.61,.16,.084,'gold',16)
                box(0,0,9.99,2*w+.38,1.43,.16,'shade')
                box(0,0,10.16,2*w+.36,1.57,.18,'gold')
                box(0,0,14.19,2*w+.337,1.,8.01,'stone')
                # Paired round-headed lunettes.
                for s in (-1,1):
                    x=s*1.59
                    trim(x,-.62,11.46,2.44,5.71,.25,.22,'light')
                    trim(x,-.679,11.46,2.87,5.93,.245,.093,'shade')
                    trim(x,.62,11.46,2.44,5.71,.24,.29,'light')
                    with sash(x,-.53,11.46,2.44,5.71,arched=True):
                        arch(x,-.53,11.46,2.44,5.71,.16,'glass')
                        box(x,-.633,14.27,.12,.129,5.58,'light')
                        for z in [13.15,14.65,15.95]:
                            box(x,-.644,z,2.45,.098,.091,'gold')
                box(w,-.59,14.44,.86,1.22,7.59,'light',A)
                box(w,-.98,14.4,.5,.85,6.2,'shade',A)
                box(w,.32,14.16,.58,.91,7.92,'light',A)
                for z,d,h,m in [(10.59,1.69,.62,'shade'),(10.98,2.14,.19,'light'),
                                (11.17,1.83,.16,'gold'),(17.92,1.61,.27,'shade'),
                                (18.19,1.86,.27,'light'),(18.45,2.01,.18,'copper')]:
                    box(0,0,z,2*w+.55,d,h,m)
                for j in range(11):
                    box((j-5)*.76,-.913,17.86,.35,.43,.425,'light')
    r=apothem/cos(A)
    _profile([(r+.61,18.51,None),(r+.61,18.73,'copper'),(r+.27,18.84,'gold'),
              (r+.27,19.44,'stone'),(r+.42,19.62,'light'),(r+.31,19.78,'copper')],8,A)
    # Seal the facets between polygonal drum and circular springing ring.
    for j in range(8):
        with frame(0,0,0,j*pi/4):
            face([(-w-.194,-10.62,19.77),(w+.194,-10.62,19.77),(3.72,-8.83,19.77),(-3.72,-8.83,19.77)],'copper')
            face([(-w-.19,-10.55,18.44),(w+.19,-10.55,18.44),(3.55,-8.61,18.44),(-3.55,-8.61,18.44)],'timber')
    _profile([(9.27,19.86,None),(9.27,19.14,'shade'),(9.21,18.95,'gold'),(9.06,18.4,'timber')],32)


def _observatory():
    group('Astral College | Verdigris dome')
    _profile([(9.25,19.78,None),(10.61,19.78,'copper'),(10.59,20.03,'gold'),
              (10.08,20.31,'copper'),(9.83,20.88,'copper')],48)
    def curve(t):
        a=t*1.348
        return 9.83*cos(a),20.88+13.22*sin(a)
    ring=[(*curve(j/14),'copper') for j in range(15)]
    _profile(ring,64)
    _profile([(r-.39,z-.12,AZURE) for r,z,m in ring][::-1],48)
    for j in range(16):
        with frame(0,0,0,pi*j/8):
            for i in range(14):
                r,z=curve(i/14)
                u,h=curve((i+1)/14)
                bar((0,-r,z),(0,-u,h),.19,.235,BRONZE)
                face([(-.08,r-.44,z-.22),(.08,r-.44,z-.22),(.08,u-.44,h-.22),(-.08,u-.44,h-.22)],'gold')
            if j%2==0:
                with frame(0,-9.99,20.55):
                    arch(0,0,0,1.37,2.07,1.01,'copper')
                    arch(0,-.52,.2,1.05,1.62,.12,'glass')
                    trim(0,-.599,.19,1.05,1.62,.15,.179,'gold',8)
                    box(0,-.614,.95,.091,.141,1.48,'gold')
                    box(0,-.614,1.25,1.08,.122,.079,'gold')
    # Gilded star field on the interior shell.
    rng=random.Random(1491)
    for i in range(380):
        a=rng.random()*tau
        r,z=curve(rng.random())
        p=((r-.53)*cos(a),(r-.53)*sin(a),z-.34)
        s=rng.uniform(.031,.108)
        face([(p[0]-sin(a)*dx,p[1]+cos(a)*dx,p[2]+dy) for dx,dy in
              [(s,0),(0,1.7*s),(-s,0),(0,-1.7*s)]],'glow' if i%11==0 else 'gold')
    z=curve(1)[1]
    cyl(0,0,z,2.61,.32,'copper',24)
    cyl(0,0,z+.266,2.41,.21,'gold',24)
    lantern_glazing(z+1.63,1.89,2.65)
    for j in range(8):
        a=j*pi/4
        cyl(1.951*sin(a),1.951*cos(a),z+1.63,.18,2.65,'light',8,.145)
    _profile([(2.11,z+2.89,None),(2.41,z+3.04,'gold'),(2.37,z+3.28,'copper'),
              (1.84,z+3.55,'copper'),(1.69,z+4.37,'copper'),(1.16,z+4.97,'copper'),
              (.39,z+5.54,'copper')],24)
    cyl(0,0,z+5.83,.37,.66,'gold',12,.14)
    _sphere(0,0,z+7.21,1.47)
    cyl(0,0,z+8.87,.082,1.36,'gold',8,.018)


def _sphere(x,y,z,r):
    # Tilted bronze hoops and a miniature sun mark the ecliptic.
    with frame(x,y,z):
        ball(0,0,0,r*.29,r*.29,r*.29,'gold',12)
        for a,b,m in [(0,0,'gold'),(0,pi/2,'gold'),(pi/2,pi/2,BRONZE),(0,pi/6,'gold')]:
            with frame(0,0,0,a):
                ring=[(r*cos(j*tau/24),r*cos(b)*sin(j*tau/24),r*sin(b)*sin(j*tau/24)) for j in range(24)]
                for i,p in enumerate(ring):
                    beam(ring[i-1],p,.028*r,m,4)
        cyl(0,0,0,r*.026,r*2.74,'gold',8)


def _reading():
    group('Astral College | Reading room')
    box(0,0,.004,35.21,32.21,.051,'floor')
    cyl(0,0,.032,10.37,.022,'shade',8)
    for i,(r,m) in enumerate([(9.12,'stone'),(8.91,'gold'),(8.76,'paving'),(6.91,'navy'),
                               (6.73,'gold'),(6.43,'shade'),(5.95,'stone'),(3.44,'gold'),(3.38,'navy')]):
        cyl(0,0,.041+i*.003,r,.012,m,64)
    for k in range(16):
        with frame(0,0,0,k*pi/8):
            for s in (-1,1):
                face([(0,0,.077),(s*.562,-2.43,.077),(0,-5.69 if k%2==0 else -3.94,.077)],
                      'gold' if s==1 else BRONZE)
    for h,r,d,m in [(.152,1.52,.15,'stone'),(.302,1.32,.15,'shade'),(.428,1.23,.12,'gold'),
                    (1.01,.81,1.08,'stone'),(1.58,1.17,.14,'shade'),(1.71,1.26,.11,'gold')]:
        cyl(0,0,h,r,d,m,16)
    _sphere(0,0,4.13,1.87)
    block(0,0,2.66,2.66)
    for x,y,z,w in [(0,0,11,3600), (0,-10.85,5.65,1420),(0,11.1,5,1560),
                    (-10.5,0,5,1730),(10.5,0,5,1730),(0,1.6,24,3450)]:
        lights.append((x-158,y+32,z,w))


def _reading_gallery():
    """The upper reading rail runs over the bookcases, clear of the drum."""
    group('Astral College | North reading gallery')
    z = 4.65
    stairs.gallery(0,13.85,z,34.6,3.9)
    box(0,11.92,z-.21,34.6,.23,.17,'timber')
    box(0,11.79,z-.21,34.6,.039,.058,'gold')
    stairs.rail((-11,11.94,z),(11,11.94,z))
    for side in (-1,1):
        stairs.flight(side*12,4.5,.03,0,2,7.4,z-.03)
        stairs.rail((13*side,11.94,z),(17.26*side,11.94,z))
        for x in (2.25,6.75,15.75):
            _column(side*x,12.1,.03,z-.33,.24)
        # Brass armillary stations above the gallery, flanking the central view.
        with frame(6.75*side,14.51,z):
            cyl(0,0,.42,.23,.84,'oak',8,.15)
            cyl(0,0,.86,.38,.08,'gold',12)
            _sphere(0,0,1.46,.52)


def build():
    with frame(-158,32):
        group('Astral College | Regulator portico')
        _envelope()
        group('Astral College | Lanterns')
        for x in (-14.25,14.25):
            for y in (-12.82,12.82): _cupola(x,y)
        _drum()
        _observatory()
        _reading()
        _stacks()
        _reading_gallery()


def _shelf(rng):
    # Recessed leather-bound books with gilt spine stamps.
    box(0,.196,1.848,2.58,.133,3.49,'timber')
    for z,w,h,m in [(.184,2.64,.321,'timber'),(.38,2.79,.104,'oak'),
                    (3.54,2.68,.109,'oak'),(3.637,2.83,.082,'gold'),
                    (3.72,2.89,.128,'timber')]:
        box(0,0,z,w,.679,h,m)
    for s in (-1,1):
        box(s*1.23,0,1.92,.16,.559,3.22,'oak')
        box(s*1.23,-.31,1.92,.081,.064,2.97,'timber')
    block(0,0,2.66,.65)
    for row in range(6):
        z=.407+row*.52
        box(0,0,z,2.34,.54,.064,'oak')
        base=z+.037
        x=-1.132
        while x<1.04:
            w=min(rng.uniform(.111,.209),1.134-x)
            h=rng.uniform(.311,.441)
            d=rng.uniform(.167,.237)
            m=rng.choice(('#3c2320','#683425','#3a4126','#566550','#954329','#883839','#534025',AZURE))
            # Spines are grouped with page edges, avoiding hundreds of tiny closed boxes.
            face([(x,-d,base),(x+w,-d,base),(x+w,-d,base+h),(x,-d,base+h)],m)
            face([(x,-d,base+h),(x+w,-d,base+h),(x+w,.135,base+h),(x,.135,base+h)],'pine')
            if rng.random()<.6:
                start=base+h*.7
                face([(x+.016,-d-.003,start),(x+w-.016,-d-.003,start),
                      (x+w-.016,-d-.003,start+.022),(x+.016,-d-.003,start+.022)],'gold')
            x+=w+.006
    for s in (-1,1):
        box(1.124*s,0,3.808,.138,.137,.133,'oak')
    solid([(-1.176,3.77),(1.176,3.77),(0,4.104)],-.232,.15,'oak')
    box(0,-.226,3.842,.46,.048,.125,'gold')


def _desk(rng):
    box(0,0,.875,2.36,1,.108,'oak')
    box(0,0,.773,2.18,.847,.142,'timber')
    block(0,-.32,2.34,1.72)
    for s in (-1,1):
        for t in (-1,1):
            box(s*1.033,t*.373,.372,.103,.103,.716,'timber')
        with frame(.57*s,-.81):
            box(0,0,.49,.524,.49,.093,'oak')
            box(0,0,.546,.481,.45,.052,'red')
            box(0,-.21,.861,.48,.087,.426,'timber')
            box(0,-.256,.887,.37,.027,.288,'oak')
            for u in (-1,1):
                box(.21*u,.182,.237,.058,.062,.436,'timber')
                box(.21*u,-.2,.577,.058,.062,1.067,'timber')
        with frame(.57*s,.012,0,rng.uniform(-.25,.25)):
            box(0,0,.946,.496,.319,.031,'timber')
            for k in (-1,1): box(.122*k,0,.968,.229,.307,.033,'linen')
            for j in range(3): box(.124,.085-.044*j,.989,.138,.008,.004,'timber')
    cyl(0,.27,.953,.135,.035,'gold',10)
    cyl(0,.27,1.09,.04,.253,'gold',8)
    cyl(0,.27,1.286,.05,.185,'linen',8)
    ball(0,.27,1.445,.036,.036,.077,'glow',6)


def _stacks():
    group('Astral College | Scientific library')
    rng=random.Random(421117)
    for i in range(4):
        d=15.48 if i%2==0 else 16.97
        with frame(0,0,0,i*pi/2):
            for x in (-12.5,-8.41,-4.25,0,4.25,8.41,12.5):
                if i==0 and abs(x)<6: continue
                with frame(x,-d,0,pi):
                    _shelf(rng)
            if i%2:
                for s in (-1,1):
                    with frame(s*11.9,-d+2.822,0,pi):
                        _desk(rng)
        for s in (-1,1):
            with frame(0,0,0,i*pi/2):
                with frame(s*2.22,-6.47,0,0):
                    _desk(rng)
    # A suspended crown of tapers draws the eye to the star vault.
    for j in range(16):
        a=tau*j/16
        b=tau*(j+1)/16
        x,y=3.24*cos(a),3.24*sin(a)
        beam((x,y,10.55),(3.24*cos(b),3.24*sin(b),10.55),.089,'gold',6)
        cyl(x,y,10.67,.13,.21,'gold',6,.181)
        cyl(x,y,11.04,.073,.51,'linen',6)
        ball(x,y,11.39,.072,.072,.125,'glow',6)
        if j%4==0:
            beam((x,y,10.54),(0,0,15.78),.034,'gold',6)
    beam((0,0,15.67),(0,0,34),.046,'gold',6)
    ball(0,0,15.72,.27,.27,.375,'gold',8)
