"""Citadel of the Vigil. The great crossing is centred on the Upper Mount."""
from atelier import *
from palace import shell
import stairs

DUSK = '#393537'
IRONSTONE = '#555356'
BRONZE = '#925c31'
GILT = '#bf9052'
TEAL = '#326467'
INK = '#151d29'
WINE = '#762b37'
SAPPHIRE = '#315580'
MALACHITE = '#39888c'
IVORY = '#c3b29a'


def roundel(x, y, z, r, m, n=12):
    face([(x+r*cos(i*tau/n),y,z+r*sin(i*tau/n)) for i in range(n)], m)


def lobe(r, h, n=6):
    """Two circular arcs, tangent to the piers at springing level."""
    rise = min(1.62*r, h*.76)
    c = (rise*rise-r*r)/(2*r)
    da = acos(c/(c+r))/n
    right = [((c+r)*cos(i*da)-c,h-rise+(c+r)*sin(i*da)) for i in range(n)]
    return [(r,0)] + right + [(0,h)] + [(-x,z) for x,z in right[::-1]] + [(-r,0)]


def panel(x,y,z,w,h,m,n=6):
    face([(x+u,y,z+v) for u,v in lobe(w/2,h,n)],m)


def archivolt(x,y,z,w,h,t,d,m,n=6):
    outline = lobe(w/2+t,h+t*1.25,n)+lobe(w/2,h,n)[::-1]
    solid([(x+u,z+v) for u,v in outline],y-d/2,y+d/2,m)


def quatrefoil(x,y,z,r,bright=False):
    roundel(x,y,z,r,IVORY)
    roundel(x,y-.019,z,r*.87,INK)
    for k in range(4):
        a = k*pi/2
        u = x+sin(a)*r*.43
        v = z+cos(a)*r*.43
        roundel(u,y-.032,v,.327*r,'glow' if bright else MALACHITE,7)
    roundel(x,y-.043,z,r*.19,GILT,6)


def tracery(x,y,z,w,h,rich=False,warm=False):
    """A pair of trefoil lights under a pointed arch with an oculus."""
    t = min(w*.115,.31)
    if rich:
        archivolt(x,y-.06,z,w,h,t,t*1.4,'shade')
        archivolt(x,y-.105,z,w+2*t,h+1.25*t,t*.45,.15,'stone')
    else:
        panel(x,y-.025,z,w+2*t,h+1.4*t,'shade',5)
        panel(x,y-.043,z,w+t,h+.64*t,IVORY,5)
    with sash(x,y-.062,z,w,h,opening=h-min(.81*w,.76*h)):
        panel(x,y-.062,z,w,h,INK)
        c = h-w*.65
        for sign in (-1,1):
            u = x+sign*.235*w
            panel(u,y-.085,z,w*.429,c,'shade',4)
            panel(u,y-.105,z+t*.23,w*.357,c-.084*w,'glass',4)
            panel(u,y-.115,z+.1*w,w*.248,c-.24*w,'glow' if warm else SAPPHIRE,4)
            if rich:
                for i in range(4):
                    a = z+.14*w+(c-.42*w)*(i+.5)/4
                    q = .106*w
                    dh = (c-.42*w)/8
                    face([(u,y-.135,a-dh),(u+q,y-.135,a),(u,y-.135,a+dh),
                          (u-q,y-.135,a)],(TEAL,'glass',WINE,'glass')[i])
                    if i:
                        box(u,y-.154,a-dh,.335*w,.066,.042,IRONSTONE)
            else:
                box(u,y-.14,z+c*.57,w*.375,.055,.073,IRONSTONE)
        if rich:
            quatrefoil(x,y-.137,z+h-.411*w,w*.205,warm)
            box(x,y-.139,z+c*.5,.052*w,.15,c,'stone')
        else:
            roundel(x,y-.132,z+h-.41*w,w*.194,IVORY,9)
            roundel(x,y-.148,z+h-.41*w,w*.144,WINE if not warm else 'glow',9)
    box(x,y-.07,z-.135,w+t*2.74,.46,.26,'shade')


def finial(x,y,z,h=2):
    with frame(x,y,z):
        cyl(0,0,.38*h,.092*h,.76*h,BRONZE,6,.02*h)
        cyl(0,0,.455*h,.118*h,.08*h,'gold',8,.136*h)
        cyl(0,0,.6*h,.136*h,.23*h,'gold',8,.03*h)
        cyl(0,0,.85*h,.055*h,.33*h,'gold',6,.002*h)


def needle(x,y,z,r,h,rich=False):
    """Small steep spires with a canopied plinth and gilded crockets."""
    with frame(x,y,z):
        cyl(0,0,h*.145,r*.79,h*.29,'rock',8)
        cyl(0,0,h*.06,r*.92,h*.052,'shade',8)
        cyl(0,0,h*.295,r*.97,h*.047,IVORY,8)
        cyl(0,0,h*.336,r*.97,h*.044,TEAL,8,r*1.09)
        cyl(0,0,h*.625,r*.99,h*.539,'slate' if rich else IRONSTONE,8,r*.115)
        if rich:
            for i in range(4):
                with frame(0,0,0,i*pi/2):
                    panel(0,-.808*r,h*.101,r*.66,h*.168,INK,4)
                    for f in (.47,.61,.75):
                        cyl(0,-r*(.98-(f-.36)*1.52),f*h,.146*r,.12*h,GILT,4,.011)
        finial(0,0,.873*h,.135*h)


def shaft(x,y,z,r,h,ornate=False):
    """Column clustered around a pier, with an echinus, abacus and carved base."""
    cyl(x,y,z+h*.5,r,h,'shade',8)
    for dz,dr,t,m in [(0,1.47,.74,'rock'),(.74,1.24,.29,IVORY),
                      (h/r-1.5,1.16,.29,IVORY),(h/r-1.21,1.34,.85,'rock'),
                      (h/r-.36,1.55,.36,'stone')]:
        cyl(x,y,z+(dz+.5*t)*r,r*dr,t*r,m,8)
    if ornate:
        for a in (-1,0,1):
            u,v = x+.91*r*sin(a), y-.91*r*cos(a)
            cyl(u,v,z+h*.5,.23*r,h-2*r,IVORY,6)
            cyl(u,v,z+h-1.25*r,.32*r,.46*r,GILT,6)


def buttress(x,y,z,w,d,h,spire_h):
    with frame(x,y,z):
        box(0,0,.5*h,w,d,h,'rock')
        for lo,hi,f in [(0,.39,1.26),(.39,.73,1.136),(.73,1,1.029)]:
            top = h*lo
            v = h*(hi-lo)
            span = d*f
            box(0,0,top+v*.5,w*f,span,v,'rock')
            box(0,0,top+.217,w*(f+.154),span+.239,.434,IVORY)
            box(0,0,top+.558,w*(f+.076),span+.158,.252,IRONSTONE)
            for sign in (-1,1):
                box(.408*w*sign,-span*.498,top+.5*v,w*.124,d*.151,v,'shade')
            if v>4.6:
                panel(0,-span*.5-.023,top+1,.61*w,v-1.47,'shade')
                panel(0,-span*.5-.047,top+1.15,.469*w,v-1.764,IRONSTONE)
                box(0,-span*.5-.083,top+v*.5+.236,w*.058,.056,v-2.379,'shade')
        box(0,0,h,w*1.32,d*1.04,.58,'stone')
        box(0,0,h+.42,w*1.44,d*1.13,.27,TEAL)
        needle(0,0,h+.45,min(w,d)*.66,spire_h,True)


def lancet_porch(x,y,z,w,h):
    with frame(x,y,z):
        for i in (-1,1):
            shaft(.499*i*w,-.063*w,0,.068*w,h-.74*w)
        archivolt(0,-.043*w,.08*w,.92*w,h-.07*w,.108*w,.184*w,'shade',6)
        archivolt(0,-.098*w,.08*w,1.14*w,h+.068*w,.041*w,.194*w,IVORY,6)
        for s in (-1,1):
            bar((s*.65*w,-.182*w,h-.34*w),(0,-.182*w,h+.58*w),
                .062*w,.101*w,'stone')
        finial(0,-.182*w,h+.51*w,w*.37)


def rosette(x,y,z,r):
    """Radial stained glass of the solar court, with sixteen tracery petals."""
    with frame(x,y,z):
        for dy,rad,mat in [(0,1.129,'rock'),(-.09,1.106,'shade'),(-.17,1.069,'stone'),
                           (-.24,1.04,IRONSTONE),(-.31,1.003,GILT)]:
            beam((0,dy+.05,0),(0,dy-.05,0),r*rad,mat,48)
        for i in range(16):
            a=tau*i/16
            bar((r*1.028*sin(a),-.284,r*1.028*cos(a)),
                (r*1.121*sin(a),-.284,r*1.121*cos(a)),.085,.088,GILT)
        with sash(0,-.39,-.976*r,1.952*r,1.952*r,round_pane=True):
            beam((0,-.34,0),(0,-.44,0),.976*r,INK,48)
            for i in range(16):
                a = tau*i/16
                def point(u,v,d):
                    return (r*(u*cos(a)+v*sin(a)),d,r*(v*cos(a)-u*sin(a)))
                for w,a0,a1,d,m in [(.134,.137,.948,-.46,IVORY),(.106,.193,.915,-.49,INK),
                                       (.082,.26,.889,-.525,SAPPHIRE if i%2==0 else WINE)]:
                    face([point(u,v,d) for u,v in [(0,a0),(.85*w,.46),(w,.743),
                          (.66*w,.825),(0,a1),(-.66*w,.825),(-w,.743),(-.85*w,.46)]],m)
                for k in range(3):
                    p = .368+k*.16
                    face([point(u,v,-.558) for u,v in [(0,p-.076),(.057,p),(0,p+.076),(-.057,p)]],
                         [GILT,MALACHITE,'glass'][k])
                x0,_,z0 = point(.154,.823,0)
                quatrefoil(x0,-.55,z0,.082*r,i%4==0)
                beam(point(0,.747,-.548),point(0,.747,-.596),.034*r,GILT,8)
            for dy,k,mat in [(-.59,.242,IVORY),(-.616,.216,GILT),(-.637,.195,INK)]:
                roundel(0,dy,0,k*r,mat,24)
            for i in range(8):
                a = i*pi/4
                face([(r*(u*cos(a)+v*sin(a)),-.655,r*(v*cos(a)-u*sin(a)))
                      for u,v in [(0,-.012),(.032,.058),(0,.185),(-.032,.058)]],'gold')


def watchman(x,y,z):
    """Life-size guardian enlarged to the scale of the portals, carrying a long sword."""
    with frame(x,y,z):
        # A folded mantle falls behind the armoured breastplate.
        rings = []
        for dz,rx,ry in [(0,1.12,.7),(.61,1.02,.67),(2.68,.77,.39),(3.63,1.06,.48)]:
            ring=[]
            for j in range(24):
                a = tau*j/24
                f = .835 if j%2==0 else 1
                ring.append((sin(a)*rx*f,-cos(a)*ry*f+.16,dz))
            if rings:
                for i in range(24):
                    face([rings[-1][i-1],rings[-1][i],ring[i],ring[i-1]],'shade')
            rings.append(ring)
        for s in (-1,1):
            beam((s*.32,-.24,.18),(s*.34,-.2,2.71),.223,'rock',8,.285)
            ball(s*.32,-.43,.24,.27,.44,.22,IRONSTONE)
            ball(s*.34,-.46,1.41,.234,.197,.26,'shade')
            ball(s*.811,-.079,3.417,.399,.49,.421,'rock')
            beam((s*.833,-.174,3.34),(s*.87,-.56,2.765),.244,IVORY,8,.222)
            beam((s*.87,-.56,2.765),(s*.19,-.979,2.86),.222,'shade',8,.148)
            ball(s*.13,-1,2.86,.208,.193,.213,IVORY)
            bar((s*.59,-.56,3.6),(0,-.639,3.18),.071,.076,GILT)
        cyl(0,-.054,3.078,.67,1.17,'rock',8,.8)
        cyl(0,-.054,2.484,.729,.181,GILT,8)
        cyl(0,-.054,3.755,.368,.38,IRONSTONE,8)
        ball(0,-.09,4.245,.484,.472,.568,IVORY,10)
        cyl(0,-.09,4.51,.483,.511,'shade',10,.22)
        cyl(0,-.09,4.232,.484,.112,IRONSTONE,10)
        box(0,-.586,4.238,.087,.078,.433,'shade')
        box(0,-.537,4.24,.55,.113,.078,DUSK)
        for i in range(-2,3):
            box(.069*i,-.539,4.058,.03,.033,.137,DUSK)
        finial(0,-.09,4.73,.499)
        solid([(-.133,2.55),(.133,2.55),(.079,.456),(0,.164),(-.079,.456)],-1.08,-.92,IVORY)
        bar((0,-1.104,.307),(0,-1.104,2.525),.04,.039,GILT)
        box(0,-1.011,2.562,1.11,.186,.137,GILT)
        for s in (-1,1):
            ball(.53*s,-1.011,2.562,.132,.114,.136,GILT,6)
        cyl(0,-1.011,2.939,.086,.789,GILT,8)
        ball(0,-1.011,3.32,.158,.158,.158,'gold',8)


def south_portal():
    group('Citadel • Knights of the gate')
    portal(0,-26,0,6.2,8.8,1.44,'rock',30.88,37.2)
    door('Citadel','High Citadel',0,-26,0,6.2,8.8,True)
    trim(0,-25.25,0,6.2,8.8,.24,.37,'shade',16)
    trim(0,-25.19,0,6.98,9.19,.28,.134,GILT,16)
    with frame(0,-26.72):
        for t,d,mat in [(0,.28,'shade'),(.35,.51,'stone'),(.55,.77,IRONSTONE),(.69,.89,GILT)]:
            trim(0,-d*.46,0,6.2+t*2,8.8+t,d,.18 if t else .36,mat,20)
        panel(0,-.07,9.55,6.03,3.42,'rock')
        lancet_porch(0,-.18,0,8.65,12.3)
        quatrefoil(0,-.614,10.83,1.021,True)
        for i in range(23):
            a=(i+.5)*pi/23-pi/2
            bar((sin(a)*3.32,-.613,5.7+cos(a)*3.32),
                (sin(a)*3.87,-.613,5.7+cos(a)*3.87),.055,.12,IRONSTONE)
        for s in (-1,1):
            block(s*4.29,-.62,2.29,1.79)
            for j in range(3):
                shaft(s*(3.59+.56*j),-.62-.174*j,0,.208+j*.031,5.71,True)
            for j in (0,1):
                x=s*(6.8+3.73*j)
                panel(x,-.168,.86,2.94,8.98,DUSK)
                lancet_porch(x,-.1,.43,3,9.19)
                if not j:
                    block(x,-.75,3.05,2.25)
                    cyl(x,-.73,.61,1.49,1.22,'rock',8)
                    cyl(x,-.73,1.254,1.58,.23,IVORY,8)
                    cyl(x,-.73,1.519,1.37,.3,'shade',8)
                    watchman(x,-.88,1.637)
                    box(x,-.69,7.39,2.91,1.66,.27,'shade')
                    cyl(x,-.69,8.63,1.55,2.32,'slate',8,.079)
                    finial(x,-.69,9.78)
                else:
                    block(x,-.55,3.33,1.07)
                    tracery(x,-.19,1.65,2.263,7.42,True)
                quatrefoil(x,-.21,12.55,1.055)
            for i in range(2):
                x=s*(4.96+3.77*i)
                box(x,-.21,6.03,.65,.95,12.06,'rock')
                needle(x,-.24,12.03,.669,5.52,True)
            lantern(s*3.68,-1.039,2.85)
            lantern(s*5.05,-.951,3.82)
            x=s*13.07
            buttress(x,-.168,0,2.05,2.21,37.5,11.38)
            block(x,-.58,2.84,2.23)
            banner(x,-1.616,24.19,2.39,12.84)
        for s in (-1,1):
            for j in range(2):
                x=s*(8.47+2.12*j)
                tracery(x,0,15.56,1.71,15.12-j*3.94,True)
            tracery(s*9.49,0,31.67,2.66,4.62)
        for j in range(17):
            x=1.404*(j-8)
            panel(x,-.13,35.163,1.141,2.219,IRONSTONE)
            panel(x,-.155,35.222,.853,1.977,DUSK)
        box(0,-.23,34.946,24.45,.69,.397,'shade')
        box(0,-.317,35.194,24.45,.82,.176,'stone')
        archivolt(0,-.165,17.63,14,16.13,.51,.57,'shade',13)
        archivolt(0,-.329,17.63,15.055,16.862,.163,.593,'stone',13)
        rosette(0,-.32,24.54,6.49)
        box(0,-.575,37.595,27,.94,.77,'shade')
        box(0,-.683,38.069,27.53,1.093,.205,IVORY)


def nave():
    south_portal()
    group('Citadel • Long choir and transept')
    box(0,-1.5,-.102,30.87,50.44,.264,'shade')
    box(0,-1.5,29.6,30.88,47.57,15.2,'rock')
    box(0,23,18.6,30.88,1.44,37.2,'rock')
    block(0,23,30.88,1.44)
    for s in (-1,1):
        box(14.72*s,-1.5,11,1.44,47.56,22,'rock')
        block(14.72*s,-1.5,1.44,47.56)
        with frame(15.44*s,0,0,s*pi/2):
            for j in range(4):
                y = (-6.82+j*6.69)*s
                tracery(y,-.045,18,4.77,14,True)
                for i in (-1,0,1):
                    if j==3 and i==s:
                        # The rear lantern crosses this end of the clerestory.
                        continue
                    tracery(y+i*1.58,-.056,32.71,1.044,2.91)
            box(0,-.11,36.36,46,.53,.55,'shade')
            box(0,-.1,36.81,47,.74,.34,IVORY)
        # Steep continuous ridge roof. Copper straps follow every second buttress.
        face([(s*15.85,-26.79,37.12),(s*15.85,23.91,37.12),
              (0,23.91,51.68),(0,-26.79,51.68)][::s],'slate')
        box(s*15.53,-1.5,37.134,.863,50.51,.373,TEAL)
        for j in range(7):
            y = -25.62+8.023*j
            bar((s*15.83,y,37.19),(0,y,51.77),.14,.202,TEAL)
    box(0,-1.5,51.679,.822,50.72,.44,TEAL)
    for s, y in ((1,-26.76),(-1,23.76)):
        with frame(0,y,0,0 if s==1 else pi):
            solid([(-15.77,37.065),(15.77,37.065),(0,51.66)],-.049,.419,'rock')
            for k in (-1,1):
                bar((16.21*k,-.141,36.887),(0,-.141,52.09),.49,.861,'shade')
                bar((16.21*k,-.159,37.075),(0,-.159,52.318),.219,.999,IVORY)
                for j in (1,2,3,4):
                    x=2.99*j*k
                    needle(x,-.109,51.888-abs(x)*.931,.46,3.82 if j%2 else 2.65)
                for i in (1,2,3):
                    x=k*2.98*i
                    tracery(x,-.085,38.829,2.14,10.34-i*2.34)
            needle(0,-.087,51.565,1.038,7.458,True)
            tracery(0,-.106,38.944,2.75,10.106,True,True)
    with frame(0,23.72,0,pi):
        for j in (-2,-1,0,1,2):
            x=j*5.389
            for z,h in [(2.41,11.21),(15.786,15.44)]:
                tracery(x,-.019,z,3.808,h,True)
            for i in (-1,0,1):
                tracery(x+i*1.648,-.078,32.382,1.112,3.642)
        for j in (-2.5,-1.5,-.5,.5,1.5,2.5):
            buttress(j*5.389,-.279,0,.964,1.364,35.822,5.446)
            block(j*5.389,-.576,1.44,1.428)
        for h in (1.496,14.672,36.511):
            box(0,-.28,h,30.9,.71,.392,'shade')
            box(0,-.28,h+.32,31.05,.91,.18,IVORY)


def high_spire(z,r,h,finish='slate',regal=False):
    """Laminated lead roofs, visibly raised seams, a small lantern and a weathervane."""
    profile = [(0,.88,None),(.022,1.035,IRONSTONE),(.039,1.03,TEAL),
               (.114,.854,finish),(.148,.811,finish),(.366,.626,finish),
               (.378,.666,GILT),(.396,.612,finish),(.684,.292,finish),
               (.702,.339,TEAL),(.759,.24,finish),(.802,.159,finish),
               (.809,.171,GILT),(.858,.147,DUSK),(.875,.199,GILT),
               (.921,.13,TEAL),(.974,.055,finish)]
    shell([(z+u*h,v*r,m) for u,v,m in profile],8)
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            for j,k in ((2,3),(3,4),(4,5),(7,8),(9,10),(10,11),(14,16)):
                a,b,_ = profile[j]
                c,d,_ = profile[k]
                beam((0,-r*b,z+h*a),(0,-r*d,z+h*c),
                     .015*r,GILT if regal and i%2 else TEAL,4,.012*r)
            box(0,-.164*r,z+.833*h,.023*r,.023*r,h*.058,'gold')
            if regal:
                for j in range(4):
                    u=.168+.053*j
                    rr=r*(.81-(u-.148)*.846)
                    cyl(0,-rr,z+u*h,.028*r,h*.039,IVORY,5,.002)
    cyl(0,0,z+.977*h,.064*r,.021*h,'gold',8)
    finial(0,0,z+.973*h,.097*h)
    if regal:
        # Three-dimensional gold star crossing the weather vane.
        for a in (0,pi/2):
            with frame(0,0,z+h*1.025,a):
                solid([(-r*.182,0),(-r*.025,r*.027),(0,r*.151),(r*.025,r*.027),
                       (r*.182,0),(r*.025,-r*.027),(0,-r*.151),(-r*.025,-r*.027)],
                      -.035,.035,'gold')


def onion(z,r,h):
    """Ribbed patinated ogee cupola, inspired by the alpine copperwork tradition."""
    profile = [(0,.94,None),(.042,1,IRONSTONE),(.071,1.01,GILT),
               (.118,.942,TEAL),(.239,.905,'copper'),(.336,.786,'copper'),
               (.467,.473,'copper'),(.523,.323,'copper'),(.584,.22,TEAL),
               (.604,.267,GILT),(.719,.222,INK),(.743,.304,GILT),
               (.815,.296,'copper'),(.892,.119,'copper'),(.938,.043,TEAL)]
    shell([(z+a*h,b*r,m) for a,b,m in profile],16)
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            for j in (3,4,5,6,7,11,12,13):
                a,b,_ = profile[j]
                c,d,_ = profile[j+1]
                beam((0,-r*b,z+h*a),(0,-r*d,z+h*c),r*.018,GILT,4)
            cyl(0,-.237*r,z+.667*h,.027*r,h*.126,'shade',6)
    finial(0,0,z+h*.918,h*.194)


def octagon(z,r,h,style=0):
    """Belfries with eight windowed recesses and eight polygonal colonettes."""
    with frame(0,0,z):
        with frame(0,0,0,pi/8):
            shell([(0,r,None),(.51,r*1.07,'shade'),(.83,r*1.07,IVORY),
                   (1.273,r*.985,IRONSTONE),(h-1.162,r*.985,'rock'),
                   (h-.896,r*1.076,'shade'),(h-.47,r*1.088,IVORY),
                   (h,r*1.097,IRONSTONE)],8)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                a = .915*r
                w = .472*r
                lit = style and i%2==0
                tracery(0,-a,1.88,w,h-3.69,style==2,lit)
                if style==2:
                    for s in (-1,1):
                        box(s*r*.317,-a-.116,h*.49,.297,.454,h-.79,'shade')
                        box(s*r*.317,-a-.173,h-1.79,.487,.481,.369,IVORY)
            with frame(0,0,0,(i+.5)*pi/4):
                cyl(0,-r*.988,h*.5,r*.056,h*.98,'shade',8)
                if style:
                    needle(0,-r*1.013,h-.88,r*.132,r*1.31,style==2)
        cyl(0,0,h-.073,r*1.022,.24,'shade',8)


def crossing():
    group('Citadel • Vigil lantern')
    with frame(0,4.6):
        with frame(0,0,0,pi/8):
            shell([(39,10,None),(48.2,10,'rock'),(49.41,10.71,'shade'),
                   (49.63,10.74,IVORY)],8)
        octagon(49.29,9.72,12.68,2)
        high_spire(61.71,10.36,29.48,'slate',True)
        # A second tier of slender finials flows into the lead roof.
        for i in range(8):
            with frame(0,0,0,(i+.5)*pi/4):
                cyl(0,-9.85,50.69,.706,14.91,'rock',8)
                cyl(0,-9.85,56.64,.861,.42,IVORY,8)
                bar((0,-10.11,67.67),(0,-6.194,73.526),.41,.48,'shade')
                bar((0,-10.11,66.833),(0,-6.194,72.692),.147,.185,IVORY)


def front_belfry(s):
    """The unpaired bells of the dawn and dusk. One spire and one cupola."""
    group('Citadel • '+('Western bell' if s<0 else 'Eastern bell'))
    h = 44.14 if s<0 else 40.87
    r = 7.19
    with frame(s*21.75,-18.71):
        box(0,0,h*.5,r*2,r*2,h,'rock')
        block(0,0,r*2,r*2)
        for dz,dr,t,m in [(.71,.41,1.42,IRONSTONE),(1.522,.33,.36,IVORY),
                          (12.25,.38,.78,'shade'),(12.79,.45,.205,IVORY),
                          (24.79,.352,.56,IRONSTONE),(25.238,.45,.412,'stone'),
                          (h-5.52,.295,.57,'shade'),(h-5.093,.49,.19,IVORY),
                          (h-.88,.44,.64,'shade'),(h-.28,.638,.529,IVORY)]:
            box(0,0,dz,2*(r+dr),2*(r+dr),t,m)
        for j in range(4):
            with frame(0,0,0,pi*j/2):
                for i in (-1,1):
                    if j==0 or j==s%4:
                        tracery(i*2.48,-r,2.26,3.626,8.285,True)
                        tracery(i*2.48,-r,13.68,3.991,10.21)
                    if j!=(-s)%4:
                        tracery(i*2.48,-r,26.361,3.856,h-32.861,True,j==s%4)
                    if j==0:
                        for k in range(5):
                            box(i*2.48,-r-.141,h-8.31-k*.685,2.918,.127,.186,DUSK)
                if j==0 or j==s%4:
                    box(0,-r-.12,12.523,1.03,.78,25.044,'rock')
                    banner(0,-r-.771,22.765,3.671,13.27)
                    needle(0,-r-.241,25.365,.666,5.842)
                    block(0,-r-.164,1.16,.631)
                for k in range(-3,4):
                    x = k*1.413
                    panel(x,-r-.079,h-4.59,1.209,3.205,IVORY)
                    panel(x,-r-.105,h-4.565,.926,2.979,DUSK)
                    box(x,-r-.479,h-.229,.342,.526,1.483,'rock')
                    box(x,-r-.49,h+.513,.417,.551,.201,IVORY)
                box(0,-r-.421,h+.71,13.322,.492,.284,'shade')
                x,y = r-.373,-r+.389
                buttress(x,y,0,2.313,2.772,h+.516,11.972 if s<0 else 9.64)
                block(x,y,3.01,3.25)
                with frame(x,y,0,pi/2):
                    for k in (0,1,2):
                        if s==1 and j==2 and k==0:
                            # The bottom of this pier abuts the nave's stained lights.
                            continue
                        z=2.673+k*12.754
                        tracery(0,-1.48+k*.13,z,1.083,7.11)
        if s<0:
            octagon(h-.32,6.648,10.816,1)
            high_spire(h+10.23,7.042,22.79)
        else:
            octagon(h-.16,6.726,10.397,1)
            onion(h+9.944,7.56,15.45)


def flyer(s,y,x1,x2,h1,h2,weight,lace=False):
    """An asymmetric quarter-arch carries thrust beyond the lower roof."""
    with frame(0,y,0,0 if s==1 else pi):
        # A stepped limestone cap bridges the perforated spandrel.
        rise = h1-h2
        w = x2-x1
        def point(t):
            return (x1+w*t,h1-rise*t)
        bar((x1,0,h1),(x2,0,h2),.729*weight,1.136*weight,'rock')
        bar((x1,0,h1+.487*weight),(x2,0,h2+.487*weight),.275*weight,1.218*weight,IVORY)
        bar((x1,0,h1+.67*weight),(x2,0,h2+.67*weight),.126*weight,1.23*weight,TEAL)
        arch_pts=[]
        for i in range(11):
            t = i/10
            x,z = point(t)
            arch_pts.append((x,z-weight*(1.49+2.94*t**4)))
        solid(arch_pts+[(x,z-weight*1.029) for x,z in arch_pts[::-1]],
              -.438*weight,.438*weight,'rock')
        for i in range(10):
            a,b = arch_pts[i:i+2]
            bar((a[0],0,a[1]),(b[0],0,b[1]),.202*weight,1.04*weight,'shade')
        for i in range(9):
            t = (i+.5)/9
            x,z = point(t)
            q = z-(1.49+2.94*t**4)*weight
            box(x,0,(q+z)/2,.244*weight,.7*weight,z-q,'shade')
            if lace and i%2==0:
                finial(x,0,z+.617*weight,1.298*weight)


def gallery(s):
    group('Citadel • '+('Sunset cloister' if s<0 else 'Sunrise cloister'))
    # Nave aisle roof lies behind the deep, two-tier buttress arcade.
    box(s*25.768,5.12,4.67,20.655,34.2,9.34,'rock')
    block(s*25.768,5.12,20.655,34.2)
    with frame(25.71*s,5.12):
        solid([(-s*10.262,9.264),(s*10.382,9.264),(-s*10.262,16.915)],-17.1,17.1,'rock')
    face([(15.337*s,-12.32,17.21),(36.697*s,-12.32,9.389),
          (36.697*s,22.574,9.389),(15.337*s,22.574,17.21)][::s],'slate')
    box(36.33*s,5.12,9.304,.72,35,.39,'copper')
    for y in (-12.03,22.274):
        bar((15.427*s,y,17.24),(36.707*s,y,9.39),.41,.656,IVORY)
    with frame(36.082*s,5.12,0,pi*s/2):
        for j in range(10):
            t = (j-4.5)*3.414
            if abs(t*s+5.12)>6:
                tracery(t,-.055,1.227,2.104,6.896)
        box(0,-.136,8.529,34.2,.519,.456,'shade')
        box(0,-.238,.596,34.2,.646,1.192,IRONSTONE)
    with frame(s*32.514,-11.991):
        for i in (-1,1):
            tracery(i*1.549,0,1.475,2.114,6.48,True)
        banner(0,-.34,8.73,1.738,5.174)
    with frame(s*32.573,22.241,0,pi):
        for i in (-1,1):
            tracery(i*1.49,0,1.513,2.068,6.41,True)
    for j in range(4):
        y=-10.168+j*6.69
        # Piers at the high clerestory, intermediate walls, and outer gallery.
        with frame(15.286*s,y,0,s*pi/2):
            box(0,-.247,26.41,1.041,1.29,20.45,'rock')
            for z in (17.113,23.92,30.35,36.41):
                box(0,-.315,z,1.324,1.49,.351,IVORY)
            needle(0,-.379,36.617,.781,6.788)
        x = 31.336
        with frame(x*s,y,0,s*pi/2):
            buttress(0,0,9.08,1.416,2.32,13.77,6.439)
            panel(0,-1.086,12.524,.683,6.71,IRONSTONE)
        flyer(s,y,15.369,x,33.821,21.324,1.004,True)
        flyer(s,y,15.369,x,25.320,16.135,.871)
        if j in (0,3):
            x=36.457
            with frame(x*s,y,0,s*pi/2):
                buttress(0,0,0,1.48,2.832,12.293,5.413)
                block(0,0,2.047,3.79)
                tracery(0,-1.741,1.756,1.005,5.93)
            flyer(s,y,31.136,x,16.975,11.403,.741)
    with frame(36.481*s,21.614,0,s*pi/2):
        buttress(0,0,0,1.345,1.467,11.2,5.3)
        block(0,0,1.857,1.956)


def octagon_block(x,y,r):
    for j in range(4):
        block(x,y,2*r*cos(pi/8),2*r*sin(pi/8),j*pi/4)
    block(x,y,1.39*r,1.39*r)


def transept(s):
    group('Citadel • '+('West reliquary' if s<0 else 'East reliquary'))
    x = s*42.608
    y = -.327
    r = 8.288
    h = 22.728 if s>0 else 19.55
    with frame(x,y):
        octagon_block(0,0,r+.153)
        with frame(0,0,0,pi/8):
            shell([(0,r+.41,None),(.97,r+.41,IRONSTONE),(1.443,r+.163,'shade'),
                   (1.66,r+.146,IVORY),(1.739,r,'shade'),(10.238,r,'rock'),
                   (10.637,r+.272,'shade'),(11.074,r+.279,IVORY),
                   (11.232,r,IRONSTONE),(h-1.479,r,'rock'),
                   (h-.859,r+.564,'shade'),(h-.46,r+.683,IVORY),
                   (h,r+.73,IRONSTONE)],8)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                if i!=(4+2*s)%8:
                    tracery(0,-r*.924,2.341,4.764,7.07,True)
                tracery(0,-r*.924,11.901,4.056,h-13.972,True)
                if i==0:
                    banner(0,-r-.199,17.733,2.804,7.46)
                for j in range(-2,3):
                    box(j*1.124,-r*.943,h-.859,.463,.738,.974,'shade')
            with frame(0,0,0,(i+.5)*pi/4):
                buttress(0,-r+.126,0,1.429,1.611,h+1.067,6.429)
                block(0,-r,1.983,2.29)
        if s<0:
            onion(h-.13,r+.91,16.53)
        else:
            high_spire(h-.13,r+.599,17.87)
    # Recessed, high rear sentry lanterns.
    x = 22.468*s
    y = 16.214
    h = 31.882 if s==1 else 29.715
    r = 7.504
    with frame(x,y):
        octagon_block(0,0,r)
        with frame(0,0,0,pi/8):
            shell([(0,r,None),(.842,r,'rock'),(1.095,r+.14,IVORY),
                   (1.37,r,'shade'),(13.514,r,'rock'),(14.348,r+.378,'shade'),
                   (14.727,r+.37,IVORY),(15.34,r,IRONSTONE),(h-1.25,r,'rock'),
                   (h-.766,r+.397,'shade'),(h-.29,r+.55,IVORY),
                   (h,r+.683,IRONSTONE)],8)
        for i in range(8):
            with frame(0,0,0,i*pi/4):
                # This octagon shares its inner wall with the nave.
                if i!=(4+2*s)%8:
                    tracery(0,-r*.926,17.475,3.048,h-19.438)
                if i==4:
                    tracery(0,-r*.926,1.901,3.918,10.375)
            with frame(0,0,0,(i+.5)*pi/4):
                cyl(0,-r,h/2,.458,h,'shade',8)
                needle(0,-r,h-.247,.922,6.447)
        if s<0:
            high_spire(h-.232,r+.682,17.493)
        else:
            octagon(h-.221,6.01,10.933,1)
            high_spire(h+10.184,6.12,18.846,TEAL)


def _choir_loft(side):
    """Walkways below the side vaults, reached from both ends of the nave."""
    group('Citadel • Choir lofts')
    z = 5.64
    x = side*10.86
    stairs.gallery(x,-1.46,z,3.0,22.8,'stone')
    for end in (-1,1):
        # Both flights end flush with the stone deck. The outer lanes
        # keep the floor below open between the votive stands and pews.
        y = -1.46 + end*11.4
        stairs.flight(x,y+end*8.8,.047,pi if end==1 else 0,2.2,8.8,z-.047,'stone')
        for s in (-1,1):
            stairs.rail((x+s*1.1,y,z),(x+s*1.46,y,z))
    for s in (-1,1):
        u = x+s*1.46
        stairs.rail((u,-12.86,z),(u,9.94,z))
        box(u,-1.46,z-.24,.23,22.85,.18,'shade')
        box(u,-1.46,z-.16,.255,22.85,.044,'gold')
        for y in (-12.52,-6.16,3.24,9.6):
            cyl(u,y,2.71,.186,5.42,'rock',8)
            cyl(u,y,5.24,.2,.38,'shade',8,.352)
            cyl(u,y,.22,.302,.41,'shade',8,.216)
            block(u,y,.52,.52)


def build():
    import sanctum
    with frame(0,139,25):
        nave()
        crossing()
        for s in (-1,1):
            front_belfry(s)
            gallery(s)
            transept(s)
            _choir_loft(s)
        sanctum.build()
