"""The Meridian Light. A neoclassical sea museum supporting a ringed beacon."""
from atelier import *
import atelier
import stairs

VERMILION = '#9b3c2b'
RUST = '#87362a'
PATINA = '#32736c'
ROPE = '#aa8153'


def _turn(profile,n=32):
    """Turn radius, z, surface-of-preceding-course triples about the vertical."""
    prev=None
    for r,z,m in profile:
        ring=[(r*sin(tau*(i-.5)/n),-r*cos(tau*(i-.5)/n),z) for i in range(n)]
        if prev:
            for i in range(n):
                face((prev[i-1],prev[i],ring[i],ring[i-1]),m)
        prev=ring


def _wheel(x,y,z,r,m,thick,n=20):
    points=[(x+r*cos(tau*i/n),y,z+r*sin(tau*i/n)) for i in range(n)]
    for i,p in enumerate(points): beam(points[i-1],p,thick,m,6)


def _rope(p,q,sag,rad=.024,m=ROPE,n=7):
    last=p
    for i in range(1,n+1):
        t=i/n
        end=tuple(a+(b-a)*t-(4*sag*t*(1-t) if j==2 else 0) for j,(a,b) in enumerate(zip(p,q)))
        beam(last,end,rad,m,4)
        last=end


def _lantern_room():
    group('District • Meridian lantern')
    _turn([(2.92,32.84,None),(3.17,33.12,'copper'),(3.16,33.32,'gold'),
            (3.54,33.55,'shade'),(4.34,34.04,'stone'),(4.44,34.12,'copper'),
            (4.44,34.38,'iron'),(4.48,34.42,'gold')])
    # The deck surrounds the last return flight. Keep the exit in line
    # with the opening between the brass drum and the gallery.
    for i in range(32):
        outline=[]
        for j in (i,i+1):
            a=tau*j/32
            x,y=cos(a),sin(a)
            r=1.4/max(abs(x),abs(y))
            outline.extend([(r*x,r*y,34.47),(4.47*x,4.47*y,34.47)])
        face([outline[k] for k in (0,1,3,2)],'copper')
    stairs.gallery(-.7,0,34.47,1.4,2.8,'copper')
    stairs.rail((0,-1.4,34.47),(0,1.4,34.47))
    stairs.rail((0,1.4,34.47),(1.4,1.4,34.47))
    for i in range(32):
        with frame(0,0,0,i*tau/32):
            if i%2==0:
                bar((0,-2.9,32.34),(0,-4.22,34.1),.31,.25,'iron')
            cyl(0,-4.27,35.03,.045,1.17,'iron',6)
            ball(0,-4.27,35.65,.078,.078,.106,'gold',6)
            for h in (34.72,35.05,35.54):
                beam((0,-4.27,h),(4.27*sin(pi/16),-4.27*cos(pi/16),h),.039,'iron',5)
    for i in range(2,15):
        for radius,lo,hi,metal in ((2.68,34.47,35.65,'iron'),(2.71,34.78,35.46,'copper'),
                                   (2.82,34.61,34.75,'gold'),(2.82,35.49,35.63,'gold')):
            face([(radius*sin(a),-radius*cos(a),z)
                  for a,z in ((i*pi/8,lo),((i+1)*pi/8,lo),((i+1)*pi/8,hi),(i*pi/8,hi))],metal)
    cyl(0,0,39.58,2.82,.14,'gold',16)
    for i in range(16):
        with frame(0,0,0,i*tau/16):
            if i not in (0,1):
                cyl(0,-2.59,37.58,.082,4.1,'iron',8)
            for h in (36.25,38.81):
                if h>37 or i not in (15,0,1):
                    beam((0,-2.59,h),(.991,-2.393,h),.038,'gold',5)
            if i%4==2:
                bar((0,-2.59,35.59),(.991,-2.393,39.53),.068,.069,'iron')
            # Solid backing in the rear quarter reflects light from the lens.
            if i in (6,7,8,9):
                face([(0,-2.59,35.59),(.991,-2.393,35.59),(.991,-2.393,39.54),(0,-2.59,39.54)],'copper')
    # Suspend the Fresnel lens above head height at the stair exit.
    cyl(0,0,36.66,1.73,.11,'copper',20)
    for i in range(4):
        a=i*pi/2+pi/4
        cyl(1.65*cos(a),1.65*sin(a),38.1,.046,2.84,'iron',8)
    ball(0,0,38.09,1.47,1.47,1.39,'glow',20)
    for j in range(-8,9):
        r=1.12+.58*cos(j*.185)
        cyl(0,0,38.09+j*.16,r,.14,'glow',24,r-.073)
        cyl(0,0,38.02+j*.16,r,.025,'gold',24)
    _turn([(2.44,39.54,None),(3.11,39.68,'iron'),(3.12,39.8,'gold'),(2.78,39.95,'copper'),
            (2.68,40.23,'copper'),(2.42,40.88,'copper'),(1.96,41.37,'copper'),
            (1.16,41.95,'copper'),(.55,42.22,'copper'),(.43,42.67,'iron'),(.32,42.78,'gold')])
    for i in range(12):
        with frame(0,0,0,i*tau/12):
            p=(0,-2.79,39.95)
            for r,z in ((2.42,40.88),(1.96,41.37),(1.16,41.95),(.55,42.22)):
                q=(0,-r,z)
                beam(p,q,.057,'gold',5)
                p=q
    ball(0,0,42.96,.38,.38,.41,'gold',10)
    cyl(0,0,43.99,.069,2.49,'iron',8)
    beam((-1.78,0,44.34),(1.72,0,44.34),.048,'gold')
    solid([(-1.72,44.34),(-.93,44),(-1.05,44.34),(-.93,44.69)],-.04,.04,'gold')
    solid([(.52,44.34),(1.69,43.9),(1.39,44.34),(1.69,44.75)],-.04,.04,'gold')
    ball(0,0,45.22,.13,.13,.21,'gold',8)


def _keeper_stairs():
    # Enter beside the cannon, then turn left onto twelve alternating
    # flights. Even the uppermost landings fit the taper of the shaft.
    stairs.flight(8.76,-3.04,0,pi/2,1.24,11.05,8.655)
    stairs.rail((-2.29,-2.36,8.655),(3.15,-2.36,8.655))
    stairs.rail((-2.29,-3.72,8.655),(3.15,-3.72,8.655))
    stairs.rail((3.15,-3.72,8.655),(3.15,-2.36,8.655))
    rise=(34.47-8.655)/12
    for i in range(12):
        sign=1 if i%2==0 else -1
        z=8.655+i*rise
        stairs.flight(-sign*.63,-sign*1.4,z,0 if sign==1 else pi,1.14,2.8,rise)
        if i==11:
            break
        top=z+rise
        stairs.gallery(0,sign*1.9,top,2.46,1)
        stairs.rail((-1.23,sign*2.4,top),(1.23,sign*2.4,top))
        for x in (-1.23,1.23):
            stairs.rail((x,sign*1.4,top),(x,sign*2.4,top))
        if i%2==0:
            lantern(1.23,sign*2.4,top+1.36)
            lights.append((*atelier._world(1.23,sign*2.4,top+1.36),265))


def _beacon():
    group('District • Meridian daymark')
    _keeper_stairs()
    _turn([(5.62,8,None),(5.62,8.5,'rock'),(5.43,8.6,'light'),(5.38,8.82,'shade'),
            (5.19,8.9,'copper'),(5.15,9.1,'gold'),(4.99,9.27,'shade'),(4.87,12.4,'stone'),
            (5.08,12.51,'light'),(5.08,12.72,'shade'),(4.68,13.13,'light'),(4.4,13.36,'copper')])
    for i in range(12):
        with frame(0,0,0,i*tau/12):
            window(0,-4.91,9.58,1.13,2.46)
            if i%3==0:
                lantern(1.13,-4.88,10.97)
    # Six shallow stepped courses in each of the alternating masonry bands.
    rng=random.Random(1191)
    n=32
    def r(z): return 4.4-.074*(z-13.36)
    for j in range(5):
        for k in range(6):
            z=13.36+3.94*j+k*3.94/6
            h=3.94/6
            with frame(0,0,0,(k%2)*pi/n):
                for i in range(n):
                    t,u=i*tau/n,(i+1)*tau/n
                    mat=rng.choice((VERMILION,VERMILION,'#a14130',RUST)) if j%2==0 else 'stone'
                    face([(rs*sin(a),-rs*cos(a),zz) for a,zz,rs in
                          [(t,z,r(z)),(u,z,r(z)),(u,z+h,r(z+h)),(t,z+h,r(z+h))]],mat)
        z=13.36+j*3.94
        _turn([(r(z)-.03,z-.04,None),(r(z)+.07,z,'shade'),
               (r(z)+.07,z+.081,'light'),(r(z+.13)-.02,z+.13,'shade')])
        for k in range(4):
            with frame(0,0,0,(k+(.5 if j%2 else 0))*pi/2):
                rr=r(z+1.93)
                with sash(0,-rr,z+1.04,.85,1.73,arched=True):
                    arch(0,-rr,z+1.04,.85,1.73,.21,'glass')
                    box(0,-rr-.154,z+1.82,.047,.074,1.61,'iron')
                    box(0,-rr-.157,z+2.13,.84,.076,.06,'iron')
                trim(0,-rr-.034,z+1.04,.85,1.73,.31,.127,'light')
                box(0,-rr-.131,z+.995,1.34,.43,.14,'shade')
    _lantern_room()


def _anchor(s,m):
    _wheel(0,0,2.58*s,.23*s,m,.064*s,14)
    box(0,0,1.36*s,.171*s,.18*s,2.1*s,m)
    box(0,0,2.11*s,1.76*s,.23*s,.19*s,m)
    for side in (-1,1):
        bar((0,0,.36*s),(.55*s*side,0,.44*s),.16*s,.16*s,m)
        bar((.54*s*side,0,.44*s),(1.06*s*side,0,1.02*s),.162*s,.16*s,m)
        solid([(side*u*s,v*s) for u,v in ((.61,.99),(1.15,1.32),(1.19,.69))],-.095*s,.095*s,m)
        box(side*.68*s,0,2.11*s,.08*s,.246*s,.23*s,'gold')


def _hull():
    """Carvel planking, bulging sails, seams and a rig of fine stays."""
    group('District • The Argosy')
    for w,d,h,z,m in ((7.12,2.49,.17,.116,'shade'),(6.78,2.15,.64,.487,'oak'),(6.9,2.28,.13,.834,'gold'),(7.14,2.38,.16,.95,'navy')):
        box(0,0,z,w,d,h,m)
    block(0,0,7.22,2.5)
    for i in (-1,1):
        for j in (-1,1):
            box(i*3.15,j*1.04,.52,.23,.23,.73,'gold')
        box(0,i*1.09,.5,1.69,.058,.35,'gold')
        box(0,i*1.13,.5,1.56,.034,.25,'navy')
        for j in range(8):box(j*.14-.49,i*1.15,.501,.082,.023,.095,'gold')
    stations=[(-2.93,.52,.21),(-2.5,.73,.097),(-1.3,.84,.004),(.4,.82,0),(1.85,.69,.093),(2.57,.45,.15),(3,.044,.38)]
    prev=None
    for z,f,m in ((1.03,.23,None),(1.32,.77,'copper'),(1.52,.92,'timber'),(1.57,.96,'gold'),
                  (1.94,1,'oak'),(2.,1,'gold'),(2.12,.95,'navy'),(2.16,.96,'gold')):
        ring=[(x,f*d,z+k) for x,d,k in stations]+[(x,-f*d,z+k) for x,d,k in stations[::-1]]
        if prev:
            for j in range(len(ring)): face([prev[j-1],prev[j],ring[j],ring[j-1]],m)
        prev=ring
    for j in range(1,len(stations)):
        face([ring[j-1],ring[-j],ring[-j-1],ring[j]],'pine')
    for s in (-1,1):
        for i in range(9):
            x=-2.46+i*.55
            y=s*(.85-.025*x*x)
            box(x,y,1.8+.024*x*x,.21,.12,.157,'iron')
        box(-2.44,s*.599,2.56,.99,.091,.56,'navy')
        for k in range(4):box(-2.84+.262*k,s*.66,2.57,.17,.03,.29,'gold')
    box(-2.45,0,2.54,1.11,1.16,.49,'oak')
    box(-2.45,0,2.86,1.34,1.34,.076,'gold')
    for i,(x,h) in enumerate(((-1.85,4.69),(-.31,6.28),(1.72,5.24))):
        beam((x,0,2.11),(x,0,h),.076,'timber',8,.039)
        cyl(x,0,h-.13,.16,.16,'oak',8,.275)
        for s in (-1,1):
            for q in (-.33,0,.33):
                beam((x+q,s*.64,2.18),(x,0,h-.2),.012,'timber',4)
        for j in range(1 if not i else 2):
            w=(.68 if i==0 else .91)*(1-.27*j)
            z=h-.51-j*1.41
            beam((x-w-.09,-.36,z),(x+w+.09,.085,z),.031,'timber',6)
            def point(u,v):
                return (x+u*w*(1-.19*(1-v)),-.127+u*.22-.35*sin(v*pi)+v*.085,z-v*1.24-.094*(1-u*u))
            us=(-1,-.91,-.52,-.107,.107,.52,.91,1)
            vs=(0,.09,.36,.51,.81,.95,1.)
            for a,b in zip(us,us[1:]):
                for c,d in zip(vs,vs[1:]):
                    face([point(a,c),point(b,c),point(b,d),point(a,d)],'red' if i==1 and (a==-.107 or c==.36) else ('gold' if b==1 or a==-1 else 'linen'))
        if i: _rope((x,0,h),[(-1.85,0,4.69),(-.31,0,6.28)][i-1],.054,.014,'timber')
    beam((2.46,0,2.37),(3.92,0,3.04),.065,'oak',7,.032)
    _rope((3.92,0,3.04),(1.72,0,5.26),.09,.013,'iron')
    face([(3.68,0,3.1),(1.89,0,5.06),(2.07,-.26,3.21)],'linen')
    for s in (-1,1):
        for u in range(5):
            x=(u-2)*2.13
            cyl(x,s*1.74,.513,.042,1.02,'gold',8)
            cyl(x,s*1.74,.083,.21,.16,'iron',8,.11)
            ball(x,s*1.74,1.06,.073,.073,.082,'gold')
            if u: _rope((x-2.13,s*1.74,1.04),(x,s*1.74,1.04),.36,.043,'red')
        block(0,s*1.74,8.73,.16)
        block(s*4.28,0,.17,3.46)


def _shell():
    group('District • Mariners museum')
    atelier.roof(0,0,26.5,14.8)
    portal(0,-7,0,3.6,4.75,.56,'stone',26,7.42)
    door('Beacon','Maritime Museum',0,-7,0,3.6,4.75,True)
    trim(0,-7.31,.0,3.6,4.75,.42,.33,'light')
    trim(0,-7.42,.0,4.28,5.09,.25,.11,'copper')
    trim(0,-6.68,.0,3.6,4.75,.28,.23,'light')
    box(0,7,3.72,26,.56,7.44,'stone')
    block(0,7,26,.56)
    for side in (-1,1):
        box(13*side,0,3.72,.56,14.56,7.44,'stone')
        block(13*side,0,.56,14.56)
    box(0,0,-.034,26,14,.12,'floor')
    # Cut the same opening through the coffers, ceiling and beacon plinth.
    stairwell=(.43,-3.04,5.44,1.36)
    stairs.slab(0,0,7.42,26,14,*stairwell,'timber',.18)
    for x,y,a,length,cols in [(0,-7,0,26,8),(0,7,pi,26,8),(13,0,pi/2,14,4),(-13,0,-pi/2,14,4)]:
        with frame(x,y,0,a):
            for z,h,d,m in ((.41,.82,.88,'rock'),(.885,.15,1.03,'light'),(6.49,.41,.8,'light'),
                             (6.78,.18,1.02,'shade'),(6.96,.19,1.31,'light'),(7.17,.24,1.59,'copper')):
                if y==-7 and z<2:
                    for s in (-1,1):
                        box(s*(length+4.38)/4,0,z,(length-4.38)/2,d,h,m)
                else: box(0,0,z,length+.89,d,h,m)
            for i in range(cols+1):
                xx=length*(i/cols-.5)
                if abs(xx)<2 and y==-7: continue
                box(xx,-.32,3.55,.43,.49,5.62,'shade')
                box(xx,-.57,3.59,.29,.081,5.21,'light')
                for z,h,m in ((1.04,.23,'light'),(5.93,.19,'copper'),(6.18,.22,'light')):
                    box(xx,-.45,z,.69,.57,h,m)
                if i%2==0:
                    lantern(xx,-.81,2.36)
            for i in range(cols):
                xx=length*((i+.5)/cols-.5)
                if (abs(xx)<3 and abs(y)>0): continue
                window(xx,-.31,1.37,1.72,4.26)
                with frame(xx,.29,0,pi):
                    trim(0,-.032,1.37,1.72,4.26,.26,.17,'oak')
                    box(0,-.09,1.31,2.17,.32,.12,'oak')
            for i in range(cols*5):
                box((i+.5)*length/(cols*5)-length/2,-.42,6.57,.22,.32,.26,'light')
    # Framed coffered roof and a tall verdigris hip over the nave.
    for x in (-12,-9,-6,-3,0,3,6,9,12):
        stairs.slab(x,0,7.245,.24,14,*stairwell,'oak',.41)
        stairs.slab(x,0,6.875,.12,14,*stairwell,'gold',.07)
    for y in (-6,-3,0,3,6):
        stairs.slab(0,y,7.225,26,.19,*stairwell,'oak',.33)
    for s in (-1,1):
        face([(-13.86,s*7.86,7.28),(13.86,s*7.86,7.28),(10.55,s*4.77,8.61),(-10.55,s*4.77,8.61)],'blue')
        face([(13.86*s,-7.86,7.28),(13.86*s,7.86,7.28),(10.55*s,4.77,8.61),(10.55*s,-4.77,8.61)],'blue')
        for q in (-1,1):
            beam((13.86*s,q*7.86,7.28),(10.55*s,q*4.77,8.61),.127,'copper')
            cyl(13.04*s,q*7,7.94,.19,1.62,'copper',8,.09)
            ball(13.04*s,q*7,8.73,.18,.18,.23,'gold')
        for i in range(-10,11):
            beam((1.26*i,s*7.85,7.29),(.95*i,s*4.77,8.62),.043,'copper',4)
    stairs.slab(0,0,8.655,21.1,9.54,*stairwell,'copper',.13)
    _turn([(5.72,7.935,None),(5.72,8.655,'rock'),(5.5,8.655,'rock')],24)
    # Deep entrance portico.
    for side in (-1,1):
        for xx in (2.73,4.98):
            x=xx*side
            with frame(x,-9.45):
                block(0,0,1.11,1.11)
                box(0,0,.29,1.24,1.24,.61,'rock')
                cyl(0,0,3.26,.423,5.36,'stone',12,.35)
                for z,r,h,m in ((.67,.58,.19,'light'),(.89,.48,.11,'copper'),
                                (5.79,.43,.15,'gold'),(5.94,.57,.19,'light')):
                    cyl(0,0,z,r,h,m,12)
                box(0,0,6.14,1.16,1.16,.24,'light')
            if xx>4:
                lantern(x,-10.1,2.5)
        bar((0,-9.68,9.22),(side*6.18,-9.68,6.91),.28,1.02,'light')
        bar((0,-10.14,9.09),(side*5.79,-10.14,6.91),.097,.21,'gold')
        with frame(side*3.64,-10.14,7.01):
            _anchor(.28,'gold')
        for x in (2.77,4.85):
            box(x*side,-8.4,6.49,.96,3.42,.48,'stone')
    box(0,-8.41,6.71,11.83,3.32,.42,'blue')
    box(0,-9.59,6.54,11.97,1.12,.54,'stone')
    box(0,-9.59,6.88,12.27,1.31,.18,'light')
    box(0,-10.17,6.47,11.81,.065,.13,'gold')
    solid([(-5.9,6.95),(5.9,6.95),(0,9.18)],-10.07,-9.11,'navy')
    _wheel(0,-10.14,7.85,.73,'gold',.045,24)
    for i in range(12):
        t=i*pi/6
        def compass(a,k):return (cos(a)*k,-10.18,7.85+sin(a)*k)
        face([compass(t-.91,.18),compass(t,.67 if i%3==0 else .44),compass(t+.91,.18)],'gold')
    beam((0,-10.13,7.85),(0,-10.23,7.85),.177,'gold',12)
    atelier.roof(0,-8.53,11.94,3.41)


def _cannon():
    for s in (-1,1):
        for y in (-.88,.69):
            beam((s*.57,y,.53),(s*.79,y,.53),.51,'timber',12)
            beam((s*.63,y,.53),(s*.735,y,.53),.535,'iron',12)
            beam((s*.69,y,.53),(s*.863,y,.53),.147,'gold',10)
            for i in range(6):
                t=i*pi/3
                beam((s*.792,y,.53),(s*.792,y+.408*cos(t),.53+.408*sin(t)),.044,'oak',4)
        box(s*.425,0,.98,.21,2.34,.49,'oak')
        beam((0,-.09,1.27),(s*.56,-.09,1.27),.18,'gold',8)
    box(0,0,.72,1.07,2.42,.26,'timber')
    beam((0,1.05,1.29),(0,-2.4,1.98),.413,'iron',16,.273)
    ball(0,1.17,1.27,.25,.25,.25,'gold')
    for t,r in ((.97,.452),(.72,.445),(-.32,.412),(-1.68,.353),(-2.39,.371)):
        beam((0,t+.07,1.49-.2*t-.014),(0,t-.07,1.49-.2*t+.014),r,'gold',16)
    beam((0,-2.43,1.98),(0,-2.51,2),.249,'#1b171a',16)
    block(0,-.54,1.63,3.48)


def _collections():
    group('District • Merchant navy collection')
    for s in (-1,1):
        with frame(s*8.79,1.19,0,-s*.34):
            box(0,0,.38,3.25,1.68,.71,'timber')
            box(0,0,.82,3.46,1.88,.17,'gold')
            box(0,0,.92,3.38,1.81,.11,'navy')
            block(0,0,3.52,1.88)
            if s<0:
                # The admiral's helm.
                box(0,0,1.79,.31,.31,1.65,'oak')
                _wheel(0,-.27,2.49,1.218,'oak',.125,24)
                _wheel(0,-.338,2.49,1.211,'gold',.069,24)
                for i in range(10):
                    a=i*pi/5
                    beam((0,-.27,2.49),(1.5*cos(a),-.27,2.49+1.5*sin(a)),.065,'oak',7)
                    ball(1.48*cos(a),-.27,2.49+1.48*sin(a),.106,.106,.106,'gold')
                beam((0,-.17,2.49),(0,-.458,2.49),.25,'gold',12)
            else:
                # A brass celestial sphere.
                cyl(0,0,1.19,.38,.58,'gold',12,.16)
                ball(0,0,2.75,1.09,1.09,1.09,'blue',20)
                _wheel(0,0,2.75,1.29,'gold',.06,24)
                for k in range(-2,3):
                    r=sqrt(1.12**2-(k*.333)**2)
                    cyl(0,0,2.75+k*.333,r,.027,'gold',24)
                for i in range(4):
                    with frame(0,0,0,i*pi/4):
                        _wheel(0,0,2.75,1.113,'gold',.018,24)
        with frame(s*10.6,-3.87,0,pi):
            _cannon()
        with frame(s*8.18,6.21,1.15):
            _anchor(1.41,'iron')
        for xx in (6,10.5):
            with frame(s*xx,-.2):
                cyl(0,0,6.15,.022,1.64,'iron',6)
                lantern(0,0,5.25)
    with frame(0,1.63):
        _hull()
    for x in (-8.6,0,8.6):
        lights.append((*atelier._world(x,-.42,4.77),1230 if x else 1540))
    for i in range(16):
        with frame(0,-3.95,0,tau*i/16):
            for s in (-1,1):
                face([(0,0,.035),(s*.282,.57,.035),(0,1.99 if i%4==0 else 1.49,.035)],'gold' if s>0 else 'navy')
    cyl(0,-3.95,.04,.37,.023,'copper',24)


def _quay():
    group('District • Sea trophies')
    for s in (-1,1):
        with frame(10.24*s,-10.64,0,-s*.27):
            cyl(0,0,.13,2.13,.27,'rock',16)
            cyl(0,0,.32,1.98,.14,'light',16)
            with frame(0,0,.39):
                _cannon()
            block(0,0,3.72,3.71)
        with frame(16.86*s,-.74):
            box(0,0,.25,3.5,2.85,.52,'rock')
            box(0,0,.59,3.68,3.11,.16,'shade')
            block(0,0,3.66,3.11)
            box(0,.11,2.14,.4,.33,3.58,'timber')
            with frame(0,-.14,.49):
                _anchor(1.36,'iron')
        for j in range(8):
            x=s*19.68
            y=-12.6+j*3.57
            cyl(x,y,.143,.41,.31,'rock',8)
            cyl(x,y,.66,.174,.78,'iron',8)
            cyl(x,y,1.09,.25,.145,'gold',8)
            if j: _rope((x,y-3.57,.97),(x,y,.97),.59,.046,'iron',9)
        block(19.68*s,-.105,.61,25.7)


def build():
    _shell()
    _beacon()
    _collections()
    _quay()
