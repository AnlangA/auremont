"""The Hanseatic harbour of Saint Maël and the Royal Exchange.

The tidal basin is cut out of the eastern end of the embankment. Ferry
landings and cargo are scenery below the promenade, the arcade is open.
"""
from atelier import *
import garden

ROPE = '#98744d'
TAR = '#41332c'


def _line(a, b, sag=.13, r=.025, n=6, m=ROPE):
    prev=a
    for i in range(1,n+1):
        t=i/n
        x,y,z=(x0*(1-t)+x1*t for x0,x1 in zip(a,b))
        pt=(x,y,z-4*t*(1-t)*sag)
        beam(prev,pt,r,m,4)
        prev=pt


def _square_sail(cx,z,w,h,cloth,band,reef):
    """Belly and twist of a loosely hauled square sail. X is the bow."""
    span=w*.5
    def point(u,v):
        breadth=span*(1-.12*v)
        return (cx+.18+1.25*sin(v*pi*1.02)*(.87-.42*u*u)+u*.43+v*.31,
                u*breadth,z-v*h-.22*v*(1-u*u))
    beam((cx-.5,-span-.67,z),(cx+.5,span+.67,z),.092,'timber',8)
    for s in (-1,1):
        beam((cx,0,z+1.7),(cx+.46*s,s*span,z),.022,ROPE,4)
    if reef:
        for i in range(16):
            a=i/8-1
            b=(i+1)/8-1
            beam((cx+.43*a,span*a,z-.17),(cx+.43*b,span*b,z-.17),.2+.032*(i%2),cloth,6,.232-.032*(i%2))
            if i%2==0:
                beam((cx+.43*a,span*a,z-.17),(cx+.43*a+.009,span*a+.079,z-.17),.225,band,6)
        return
    us=[-1,-.966,-.8,-.6,-.4,-.2,-.085,.085,.2,.4,.6,.8,.966,1]
    vs=[0,.025,.18,.34,.42,.52,.66,.82,.97,1]
    for i,(u,b) in enumerate(zip(us,us[1:])):
        for j,(v,d) in enumerate(zip(vs,vs[1:])):
            m=cloth
            if i in (0,12) or j in (0,8): m=band
            if (i==6 and 1<=j<=7) or (j==4 and 3<=i<=9): m=band
            face([point(u,v),point(u,d),point(b,d),point(b,v)],m)
    for s in (-1,1):
        _line((cx+.46*s,span*s,z),point(s,1),.13,.025,4)
        _line(point(s,1),(cx-2.1,3.18*s,-.7),.34,.024,4)
    # Slightly raised rope seams.
    for u in (-.6,-.2,.2,.6):
        for v in range(5):
            beam(point(u,v*.2),point(u,(v+1)*.2),.013,'pine',4)


def _carrack(name,x,y,a,band,reef=False):
    """Oak carvel hull, raised forecastle, quarterdeck, fore and main masts."""
    group('Port / '+name)
    with frame(x,y,0,a):
        # Stations along the keel: longitud. position, half breadth and sheer.
        stations=[(-14,2.31,1.07),(-12,3.18,.78),(-9,3.71,.45),(-5,4.08,.16),(-1,4.21,0),
                  (3,4.09,.02),(6.5,3.85,.14),(10,3.23,.38),(13,2.08,.83),(15,1.04,1.36),(16,.09,1.89)]
        rings=[]
        for z,r,m in ((-5.7,.42,None),(-4.32,.82,'timber'),(-3.41,.98,'oak'),(-3.31,.99,'gold'),
                      (-2.44,1.02,'timber'),(-2.31,1.03,'gold'),(-1.41,.97,band),(-1.22,.97,'timber'),
                      (-.58,.89,'oak'),(-.43,.89,'gold')):
            ring=[(u,r*v,z+h) for u,v,h in stations]+[(u,-r*v,z+h) for u,v,h in stations[::-1]]
            if rings:
                for j,p in enumerate(ring):
                    face((ring[j-1],p,rings[-1][j],rings[-1][j-1]),m)
            rings.append(ring)
        for i in range(1,len(stations)):
            face((ring[i-1],ring[-i],ring[-i-1],ring[i]),'floor')
        for k,p in enumerate(ring):
            q=ring[k-1]
            arc=lambda t,h:tuple((1-t)*a+t*b+(h if i==2 else 0) for i,(a,b) in enumerate(zip(p,q)))
            for h in (.3,.64):
                beam(arc(0,h),arc(1,h),.068 if h>.5 else .04,'oak',5)
            for j in range(max(1,round(dist(p,q)/1.32))):
                t=j/max(1,round(dist(p,q)/1.32))
                beam(arc(t,0),arc(t,.66),.062,'timber',5)
            if abs(p[0])<13:
                for t in (.3,.72):
                    x0,y0,z0=arc(t,-1.26)
                    s=copysign(1,y0)
                    port=(x0,y0*1.14,z0)
                    beam((x0,y0,z0),port,.24,'gold',8)
                    beam(port,(x0,port[1]+.07*s,z0),.189,'iron',8)
        box(-10.6,0,.37,5.9,5.42,1.41,'timber')
        box(-10.6,0,1.13,6.03,5.83,.18,'floor')
        for s in (-1,1):
            for j in range(6):
                xx=-13+j*.94
                box(xx,s*2.72,.52,.74,.16,.66,'gold')
                with frame(xx,s*2.79,.52,pi if s>0 else 0):
                    with sash(0,0,-.255,.61,.51):
                        box(0,0,0,.61,.1,.51,'glass')
                        box(0,-.08,0,.052,.043,.57,'gold')
            box(-10.6,s*2.91,1.59,6.03,.19,.77,band)
            box(-10.6,s*2.91,2,6.17,.27,.12,'gold')
            for j in range(7):
                box(-13.43+.945*j,s*3,1.6,.127,.11,.76,'gold')
            lantern(-13.58,s*2.93,2.33)
        box(-13.51,0,1.59,.29,5.92,.74,'timber')
        box(-13.51,0,2,.29,5.97,.12,'gold')
        flag(-13.6,0,1.34,1.32)
        beam((12,0,-.4),(21,0,4.41),.232,'timber',8,.108)
        _line((15.52,0,-1.06),(20.55,0,4.25),.28,.056)
        for j,(cx,h,yard) in enumerate(((-9.35,11.91,6),(-1.63,20.82,12.4),(7.48,16.78,9.65))):
            cyl(cx,0,h/2-.32,.24,h+.86,'timber',10,.11)
            for z in (h*.33,h*.58,h-.3): cyl(cx,0,z,.224,.16,'gold',8)
            for s in (-1,1):
                p=(cx-2.33,3.07*s,-.31 if j else 1.77)
                q=(cx+1.22,3.07*s,-.31 if j else 1.77)
                top=(cx,0,h*.65)
                for i in range(4):
                    start=tuple(a+(b-a)*i/3 for a,b in zip(p,q))
                    beam(start,top,.042,TAR,5)
                for i in range(1,20):
                    r=i*.043
                    a,b=(tuple(u+(v-u)*r for u,v in zip(t,top)) for t in (p,q))
                    beam(a,b,.019,TAR,4)
                beam((cx-3,3*s,-.22),(cx,0,h-.48),.025,TAR,5)
            cyl(cx,0,h*.65,.42,.8,'oak',12,1.16)
            cyl(cx,0,h*.65+.42,1.21,.15,'gold',12)
            if j:
                _square_sail(cx,h*.62,yard,h*.347,'linen',band,reef)
                _square_sail(cx,h*.918,yard*.64,h*.198,'linen',band,reef and j==2)
            else:
                beam((cx-4.17,0,h*.57),(cx+2.4,0,h*.88),.081,'oak')
                face([(cx-4.17,.09,h*.57),(cx+2.4,.09,h*.88),(cx-2.21,.16,2.37)],'linen')
            flag(cx,0,h,.78 if j!=1 else 1.24)
        for a,b in [((-13.47,0,2),(-9.35,0,12)),((-9.35,0,12),(-1.63,0,20.8)),
                    ((-1.63,0,20.27),(7.48,0,16.62)),((7.48,0,16.62),(20.58,0,4.12))]:
            _line(a,b,.46,.038,8,TAR)


def _quay(x,y,length,a,kind):
    # Local +y is inland, negative y is open water.
    with frame(x,y,0,a):
        block(0,.113,length,.39)
        box(0,0,-.33,length,.81,.58,'stone')
        box(0,.12,-.012,length,.73,.079,'shade')
        box(0,-.11,-3.82,length,.48,.31,'rock')
        if kind=='wood':
            box(0,1.8,-.052,length,3.12,.124,'floor')
        else:
            box(0,.11,.23,length,.43,.54,'stone')
            box(0,.11,.527,length,.54,.107,'shade')
        n=round(length/4.6)
        for i in range(n+1):
            x0=(i/n-.5)*(length-.44)
            cyl(x0,-.45,-2.27,.248,5.81,'timber',8)
            cyl(x0,-.45,.51,.266,.13,'iron',8)
            if i==0: continue
            step=(length-.44)/n
            if kind=='wood':
                _line((x0-step,-.45,.47),(x0,-.45,.47),.35,.053,5)
            else:
                box(x0,.09,.337,.56,.55,.804,'light')
                box(x0,.09,.79,.64,.64,.14,'shade')
            if i%5==2:
                cx=x0-step*.5
                box(cx,-.27,-2.11,1.64,.32,3.58,'rock')
                arch(cx,-.46,-4.71,.76,3.26,.07,'iron',7)
                trim(cx,-.48,-4.71,.76,3.26,.17,.16,'shade',7)
                for j in (-1,0,1):
                    box(cx+j*.19,-.596,-3.12,.051,.052,3.13,'timber')


def _ground():
    group('Port / Tidal basin')
    # No paving across the water in the recessed berth.
    for x0,x1,y0,y1 in [(85,151,-117,59),(151,187,-117,-68),(151,187,-40,59)]:
        x,y=(x0+x1)/2,(y0+y1)/2
        box(x,y,-3.06,x1-x0,y1-y0,5.88,'rock')
        box(x,y,-.065,x1-x0,y1-y0,.11,'paving')
    for x,y,length,a,kind in [
        (100.2,-117,30.4,0,'wood'),(154.8,-117,64.4,0,'wood'),
        (105.7,59,41.4,pi,'stone'),(160.3,59,53.4,pi,'stone'),
        (187,-92.5,49,pi/2,'wood'),(187,9.5,99,pi/2,'wood'),
        (169,-68,36,pi,'wood'),(151,-54,28,pi/2,'wood'),(169,-40,36,0,'wood'),
        (85,-110.9,12.2,-pi/2,'stone'),(85,-53,88.4,-pi/2,'stone'),(85,28.9,60.2,-pi/2,'stone')]:
        _quay(x,y,length,a,kind)
    group('Port / Merchant avenues')
    for y in (-101,-5):
        box(136,y,-.038,100,7.37,.08,'gravel')
        for s in (-1,1):
            box(136,y+s*3.71,-.022,100,.38,.064,'shade')
            box(136,y+s*3.66,-.014,100,.081,.061,'light')
        for x in (90,113,135,157,179):
            with frame(x,y,0,pi/4):
                box(0,0,.004,2.11,2.11,.036,'shade')
                box(0,0,.021,1.61,1.61,.018,'light')
                box(0,0,.03,1.43,1.43,.018,'paving')
    for x,y,d in ((94,-52.85,87.7),(94,27.71,55),(141,-52.91,87.03),(126,27.92,55)):
        box(x,y,-.021,5.66,d,.039,'gravel')
        for s in (-1,1): box(x+2.88*s,y,-.022,.36,d,.057,'shade')
    # Service lanes behind the houses, linear paving along each gutter.
    for x,y,w,d in [(133,-25,83,.43),(134,-79,87,.43),(111,-54,.47,85),(110,26,.43,55),(183,-14,.43,48)]:
        box(x,y,-.023,w,d,.043,'rock')


def _crate(x,y,z,w=1.,a=0):
    with frame(x,y,z,a):
        box(0,0,w*.5,w,w,w,'oak')
        for s in (-1,1):
            for b in (-1,1):
                box((w/2-.044)*s,(w/2-.044)*b,w*.5,.158,.158,w,'timber')
                box(0,w*.52*s,w*.5+(w*.5-.067)*b,w,.064,.137,'pine')
                box(.52*w*s,0,w*.5+(w*.5-.067)*b,.064,w,.137,'pine')
            bar((-.47*w,.514*w*s,w*.082),(.47*w,.514*w*s,.918*w),.128,.053,'pine')


def _cask(x,y,z):
    with frame(x,y,z):
        for i in range(12):
            a=i*tau/12
            b=(i+1)*tau/12
            def stave(t,r,h): return (cos(t)*r,sin(t)*r,h)
            for z0,z1,r0,r1 in [(0,.59,.397,.471),(.59,1.18,.471,.397)]:
                face([stave(a,r0,z0),stave(b,r0,z0),stave(b,r1,z1),stave(a,r1,z1)],'oak' if i%2 else 'timber')
        for z,r in ((.13,.426),(.59,.482),(1.05,.426)): cyl(0,0,z,r,.059,'iron',12)
        cyl(0,0,1.154,.396,.047,'oak',12)
        cyl(.22,0,1.19,.047,.036,'pine',7)


def _cargo(x,y,a,index):
    with frame(x,y,0,a):
        block(0,0,3.18,2.1)
        box(0,0,.074,3.12,2,.15,'timber')
        _crate(-.95,-.43,.15,1.029)
        _crate(-.95,.59,.15,.88)
        _cask(.14,-.43,.15)
        _cask(.18,.57,.15)
        _cask(1.09,-.19,.15)
        if index%2==0: _crate(-.94,-.15,1.19,.83,.09)
        elif index%3==0: _cask(1.06,.69,.15)


def _crane(x,y,a):
    """Hand-powered dock crane with a pair of treadwheels."""
    with frame(x,y,0,a):
        block(0,0,4.54,4.21)
        for level,size,h,m in ((.29,4.61,.6,'rock'),(.67,4.77,.18,'shade'),(.94,4.34,.45,'stone'),(1.21,4.42,.15,'light')):
            box(0,0,level,size,size,h,m)
        cyl(0,0,1.41,1.94,.26,'timber',16)
        cyl(0,0,1.62,1.88,.17,'iron',16)
        cyl(0,0,1.95,1.86,.58,'oak',16)
        for s in (-1,1):
            x0=s*1.31
            box(x0,0,4.77,.48,.68,6,'timber')
            for b in (-1,1):
                bar((x0,b*1.94,2),(x0,0,5.63),.28,.33,'oak')
                bar((x0,b*.46,6.17),(x0,b*2.01,7.78),.28,.26,'timber')
            for h in (2.51,5,6.7,7.55):
                box(x0,0,h,.51,.72,.224,'iron')
            beam((s*1.46,-.34,2.53),(s*.27,-8.62,8.16),.241,'oak',7,.144)
            beam((s*1.3,0,6.58),(s*.35,-6.91,7.08),.193,'timber',7,.119)
            beam((x0,2.2,8.04),(s*.26,-8.54,8.17),.045,TAR,5)
            # Gear and rung geometry on the outside of the axle.
            for xw in (1.71,2.42):
                prev=None
                for j in range(21):
                    t=tau*j/20
                    pt=(xw*s,1.92*cos(t),4.52+1.92*sin(t))
                    if prev:
                        beam(prev,pt,.115,'timber',5)
                        if xw==1.71:
                            beam((s*2.42,pt[1],pt[2]),pt,.15,'oak',5)
                    if j%4==0 and j:
                        beam((xw*s,0,4.52),pt,.106,'oak',5)
                    prev=pt
            beam((s*1.33,0,4.52),(s*2.58,0,4.52),.279,'iron',10)
        beam((-1.46,0,4.52),(1.46,0,4.52),.33,'oak',12)
        beam((-1,0,4.52),(1,0,4.52),.391,'iron',12)
        box(0,0,7.81,3.38,5.13,.42,'timber')
        for s in (-1,1):
            face([(0,-2.77,9.73),(s*2.06,-2.77,7.97),(s*2.06,2.77,7.97),(0,2.77,9.73)],'tile')
            bar((0,s*2.77,9.77),(2.13,s*2.77,7.94),.166,.18,'timber')
            bar((0,s*2.77,9.77),(-2.13,s*2.77,7.94),.166,.18,'timber')
            solid([(-2.02,7.99),(0,9.73),(2.02,7.99)],s*2.63-.05,s*2.63+.05,'oak')
            beam((0,s*2.62,9.59),(0,s*2.62,8),.072,'timber',5)
        beam((0,-2.88,9.73),(0,2.88,9.73),.134,'copper',8)
        flag(0,0,9.77,1.13)
        beam((-.63,-8.63,8.17),(.63,-8.63,8.17),.14,'iron',8)
        for s in (-1,1):
            beam((s*.12,0,4.65),(s*.12,-8.63,8.26),.053,ROPE)
            beam((s*.12,-8.63,8.26),(s*.12,-8.63,4.35),.049,ROPE)
            for k in (-1,1):
                beam((0,-8.63,4.35),(s*.71,-8.63+.71*k,2.74),.037,ROPE,5)
        _crate(0,-8.63,2.08,1.36,.016)
        box(0,-8.63,2,.152*10,1.52,.16,'timber')


def _beacon(x,y):
    """Openwork brazier supported by a fluted column, no enclosed room."""
    with frame(x,y):
        block(0,0,4.63,4.63)
        for h,r,d,m,t in ((.22,2.43,.46,'rock',2.43),(.57,2.19,.24,'light',2.19),(.87,2.03,.39,'shade',1.76),
                          (1.87,1.76,1.62,'stone',1.76),(2.71,1.98,.25,'light',1.98),(3.06,1.57,.47,'shade',1.43),
                          (3.38,1.49,.19,'gold',1.49),(8.02,1.23,9.1,'stone',.91),(12.62,1.03,.18,'gold',1.03),
                          (13,1.16,.6,'stone',1.75),(13.43,1.85,.31,'shade',1.85),(13.66,1.91,.19,'gold',1.91),
                          (13.98,.94,.49,'iron',1.5),(14.36,1.49,.24,'copper',1.49)):
            cyl(0,0,h,r,d,m,16,t)
        for i in range(12):
            with frame(0,0,0,tau*i/12):
                beam((0,-1.21,3.47),(0,-.91,12.55),.084,'light',6,.062)
                bar((0,-.91,12.44),(0,-1.62,13.37),.19,.21,'shade')
                beam((0,-1.39,14.19),(0,-1.69,15.8),.102,'iron',6,.028)
                cyl(0,-.73,15.09,.49,1.64+sin(i)*.62,'glow',6,0)
        cyl(0,0,15.62,.89,2.62,'glow',12,0)
        for i in range(4):
            with frame(0,0,0,i*pi/2+pi/4):
                banner(0,-1.34,10.64,1.37,4.82)


def _arcade():
    """Open-sided exchange, with a vaulted slate roof over the market carts."""
    group('Port / The Fish Exchange')
    with frame(123,-53):
        box(0,0,.004,13,30,.038,'floor')
        for s in (-1,1):
            x=s*5.92
            for j in range(7):
                y=(j-3)*4.84
                block(x,y,.876,.876)
                box(x,y,.43,.86,.86,.84,'stone')
                box(x,y,.92,.99,.99,.16,'light')
                box(x,y,2.95,.43,.43,4.1,'timber')
                box(x,y,4.93,.67,.67,.38,'oak')
                bar((x,y,3.57),(x*.74,y,5.09),.209,.26,'oak')
                bar((x,y,5.26),(0,y,9.21),.26,.31,'pine')
                box(x,y,5.22,.55,.55,.38,'iron')
                if j%2==0:
                    lantern(x+s*.39,y,2.88)
                    with frame(x+s*.26,y,0,s*pi/2): banner(0,0,4.69,.76,1.38)
                if j:
                    with frame(x,y-2.42,0,pi/2):
                        trim(0,0,2.83,4.34,2.24,.26,.264,'oak',9)
                        for u in (-.8,.8):
                            box(u,0,5.26,.13,.28,.38,'gold')
                if s==1:
                    box(0,y,5.17,12.72,.37,.38,'timber')
                    bar((0,y,5.2),(0,y,9.27),.211,.21,'oak')
                    if j%2==1:
                        beam((0,y,5.16),(0,y,3.71),.026,'iron',5)
                        lantern(0,y,3.68)
                if j in (0,6):
                    t=1 if j==6 else -1
                    bar((x,t*15.18,5.67),(0,t*15.18,9.53),.31,.36,'timber')
                    for f in (.25,.5,.75):
                        box(x*f,t*15.03,5.33+(1-f)*2,.2,.23,(1-f)*4,'timber')
            box(x,0,5.31,.54,30.63,.49,'timber')
            box(x*1.11,0,5.14,.33,30.82,.36,'oak')
            face([(0,-15.47,9.64),(s*6.89,-15.47,5.16),(s*6.89,15.47,5.16),(0,15.47,9.64)],'slate')
            for j in range(7):
                beam((0,-15.47+j*5.14,9.619),(s*6.89,-15.47+j*5.14,5.16),.055,'copper',6)
            for t in (-1,1):
                bar((0,t*15.48,9.64),(s*6.89,t*15.48,5.16),.22,.24,'oak')
        for t in (-1,1):
            with frame(0,t*15,0,pi if t==1 else 0):
                solid([(-6.22,5.27),(6.22,5.27),(0,9.34)],-.051,.051,'plaster')
                box(0,-.194,5.26,13,.36,.49,'timber')
                beam((0,-.25,6.86),(0,-.34,6.86),1.21,'gold',16)
                beam((0,-.34,6.86),(0,-.41,6.86),1.05,'navy',16)
                for i in range(8):
                    def pt(a,r): return (sin(a)*r,6.86+cos(a)*r)
                    a=i*pi/4
                    solid([pt(a,.95 if i%2==0 else .77),pt(a-.395,.2),pt(a,.077),pt(a+.395,.2)],-.46,-.42,'gold')
        beam((0,-15.74,9.69),(0,15.74,9.69),.171,'copper',8)
        for y in (-15.44,0,15.44): flag(0,y,9.63,1.51)
        for i,y in enumerate((-9.61,0,9.61)):
            x=3.72*(-1)**i
            garden.cart(x,y,.036,pi/2 if x<0 else -pi/2)
        for s in (-1,1):
            _cargo(3.72*s,12.44*s,pi/2,1)


def _lamp(x,y):
    with frame(x,y):
        block(0,0,.38,.38)
        for z,r,h,m,t in ((.14,.25,.27,'shade',.21),(.48,.162,.48,'iron',.103),(.758,.143,.092,'gold',.143),
                         (1.63,.097,1.79,'iron',.071),(2.56,.167,.091,'gold',.132)):
            cyl(0,0,z,r,h,m,8,t)
        lantern(0,0,2.804)


def _pennants(x,y,a,w):
    with frame(x,y,0,a):
        for s in (-1,1):
            cyl(s*w/2,0,2.84,.116,5.68,'timber',8,.062)
            cyl(s*w/2,0,.382,.232,.77,'rock',8,.183)
            cyl(s*w/2,0,5.69,.102,.36,'gold',8,0)
            block(s*w/2,0,.39,.39)
        _line((-w/2,0,5.54),(w/2,0,5.54),1.14,.029,16)
        n=round(w/.89)
        for i in range(n):
            t=(i+.5)/n
            u=(t-.5)*w
            h=5.54-4*t*(1-t)*1.14
            dh=(t-.5)*3.63/w
            accent=('red','linen','navy','gold')[i%4]
            face([(u-.38,0,h-dh),(u+.133,-.189,h-1.017),(u+.38,0,h+dh)],accent)


def _bench(x,y,a):
    with frame(x,y,0,a):
        block(0,0,2.5,.63)
        for s in (-1,1):
            box(s*.93,0,.27,.167,.63,.53,'iron')
            box(s*.93,.29,.789,.102,.104,.603,'iron')
        for j in (-1,0,1):
            box(0,j*.21,.544,2.52,.191,.079,'oak')
        for j in (0,1):
            box(0,.245,.792+j*.17,2.52,.082,.146,'oak')


def _docks():
    group('Port / Dockland cargo')
    for x,y,a in [(182,-26,pi/2),(174,-72,pi),(148,-54,pi/2),(169,-111,0)]:
        _crane(x,y,a)
    for i,(x,y,a) in enumerate([
        (163,-34,.06),(170,-32,-.22),(176,-34,.04),(179,-21,-.01),(177,-27,.19),
        (144.8,-45,1.57),(145,-63,1.45),(160,-73,-.06),(164,-72,.09),
        (171,-77,1.57),(178,-81,-.072),(174,-111,-.081),(181,-108,.13),
        (133,-111,.04),(141,-110,.026),(109,-110,.03),(95,-112,-.13)]):
        _cargo(x,y,a,i)
    group('Port / Sanctuary lights')
    _beacon(182.8,-36.32)
    _beacon(182.8,-72.24)
    _beacon(89.58,1.55)
    _beacon(89.58,-11.58)
    # Lines run from the inboard posts to the vessel's rail.
    for x in (161,179):
        _line((x,-40.32,.36),(x,-49.86,.11),2,.058,8)
    for y in (-24,-3):
        _line((187.36,y,.36),(194.53,y,.01),1.42,.058,8)
    for x in (132,150):
        _line((x,-117.36,.36),(x,-122.78,.02),1.41,.058,8)
    _carrack('Reine des lacs',170,-53.8,0,'red')
    _carrack('Le Dauphin',198,-14,pi/2,'navy',True)
    _carrack('Saint Martin',142,-126,pi,'#336763',True)


def _promenades():
    group('Port / Quayside walks')
    for y in (-101,-5):
        for x in (97.65,119.84,150.61,173.61):
            for s in (-1,1): _lamp(x,y+4.17*s)
        for x in (97.65,150.61):
            _pennants(x,y,pi/2,10.43)
    for y in (-31,-47,-61,-76):
        _lamp(137.06,y)
        _lamp(89.92,y)
    for y in (12,32,46): _lamp(122.04,y)
    _pennants(123,-32,0,17.5)
    _pennants(123,-74,0,17.5)
    _pennants(129.56,52.82,0,11.3)
    _pennants(119,-111.52,0,11.3)
    for s in (-1,1):
        for x in (104,136,161): _bench(x,-101+s*6.03,0 if s==1 else pi)
        for x in (105,128): _bench(x,-5+s*6.26,0 if s==1 else pi)
    # Clipped parterres and trees mark the distinction between quay and residences.
    group('Port / Cloister gardens')
    for x,y,w,d in [(115,50,16,9),(97,53,17,6),(131,27,4,38),
                    (101,-25.92,20,5),(104,-85.44,24,6),(112.89,-53,4.7,42),
                    (152,3.55,36,4.85),(174,-91.91,10,7)]:
        box(x,y,-.081,w,d,.16,'grass')
    for x,y,w,d in [(115,48,6.5,1.9),(97,53,6.47,1.97),(131,18,2,6.7),(131,34,2,6.7),
                    (102,-25.4,6,1.5),(104,-84.47,6,1.82),(102,-85.92,7.5,1.33),
                    (112.83,-44,1.75,7.6),(112.83,-62,1.75,7.6),(145,3.64,7,1.67),(159,3.64,7,1.67),
                    (174,-91.91,5.86,1.97)]:
        garden.bed(x,y,0,w,d)
    for i,(x,y) in enumerate([(131,11),(131,26),(131,41),(119,52),(108,50),(90,52),
                               (113,-34.86),(113,-54.32),(113,-71),(97,-25.58),(110,-84.91),(96,-86.1),
                               (138,3.4),(152,3.4),(166,3.4),(177.73,-91.16)]):
        garden.tree(x,y,0,1.24 if i%3 else 1.48,[2,0,1,3,1][i%5])


def _borough(manor):
    rng=random.Random(1664)
    plots=[(99,y,-pi/2) for y in (8,20,32,44)]
    plots.extend((118,y,pi/2) for y in (10,23,36))
    plots.extend((x,-14,pi) for x in (102,114,126,138,150,162))
    plots.extend((99,y,-pi/2) for y in (-36,-49,-62,-75))
    plots.extend((x,-88,0) for x in (121,134,147,160))
    for i,(x,y,a) in enumerate(plots,22):
        manor(i,x,y,a,rng.uniform(7.36,8.92),rng.uniform(7.02,8.46))


def build(manor):
    _ground()
    _arcade()
    _docks()
    _promenades()
    _borough(manor)
