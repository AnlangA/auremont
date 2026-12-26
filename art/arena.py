"""Sun and Stag lists. West to east runs the sand tilt, open at both ends."""
from atelier import *
import atelier
import stairs

AZURE = '#1b4f79'
CLARET = '#8e1e30'
PEARL = '#f3d6a2'


def escutcheon(x,y,z,w,m,device=0):
    """Painted heater shield, with a beveled brass rim and raised heraldry."""
    with frame(x,y,z):
        def plaque(k,depth,col):
            rim=[(-.50,.60),(.50,.60),(.50,.09),(.427,-.20),(.27,-.41),
                 (0,-.59),(-.27,-.41),(-.427,-.20),(-.50,.09)]
            solid([(w*a*k,w*b*k) for a,b in rim],depth,depth+.027,col)
        plaque(1,0,'gold')
        plaque(.89,-.022,m)
        if device==0:
            solid([(w*cos(i*pi/8)*(.342 if i%2==0 else .132),
                    w*(.072+sin(i*pi/8)*(.342 if i%2==0 else .132))) for i in range(16)],
                  -.045,-.023,'gold')
            beam((0,-.04,.072*w),(0,-.072,.072*w),.12*w,'gold',10,.094*w)
        else:
            for side in (-1,1):
                solid([(side*w*p,w*q) for p,q in
                       ((0,-.37),(.067,-.308),(.067,.008),(.271,.14),(.328,.393),
                        (.248,.258),(.179,.327),(.188,.157),(.056,.104),(0,.29))],
                      -.043,-.028,'linen')


def pennant(x,y,z,w,h,m):
    solid([(x-w/2,z),(x+w/2,z),(x+w/2,z-h),
           (x,z-h*.8),(x-w/2,z-h)],y-.023,y,m)
    for s in (-1,1):
        box(x+s*w*.432,y-.028,z-h*.453,w*.043,.025,h*.904,'gold')
    escutcheon(x,y-.062,z-h*.39,w*.67,'navy' if m=='red' else 'red',m!= 'red')


def lace(a,b,width,dip,col):
    """Overhead garland with pennants following its dipped support line."""
    count=int(dist(a,b)/width)
    def point(t):
        return tuple(u+(v-u)*t for u,v in zip(a,b))[:2]+(a[2]+(b[2]-a[2])*t-dip*4*t*(1-t),)
    for j in range(count):
        p,q=point(j/count),point((j+1)/count)
        beam(p,q,.018,'oak',4)
        x,y,z=point((j+.5)/count)
        face([point((j+.08)/count),(x+.06,y-.08,z-width*1.22),
              point((j+.92)/count)],[col,'linen','gold','linen'][j%4])


def lists():
    # Chamfered sand track. Round the ends of the lists with clipped rail sections.
    corners=[(-16,-6.3),(16,-6.3),(19.7,-2.6),(19.7,2.6),
             (16,6.3),(-16,6.3),(-19.7,2.6),(-19.7,-2.6)]
    face([(x,y,.024) for x,y in corners],'gravel')
    for j in range(8):
        if j in (2,6): continue
        x0,y0=corners[j]
        x1,y1=corners[(j+1)%8]
        w=hypot(x1-x0,y1-y0)
        with frame((x0+x1)/2,(y0+y1)/2,0,atan2(y1-y0,x1-x0)):
            for start,end in ([(-w/2,-2.44),(2.44,w/2)] if j in (0,4) else [(-w/2,w/2)]):
                length=end-start
                block((start+end)/2,0,length+.12,.24)
                for z in (.29,.73,1.06):
                    box((start+end)/2,0,z,length,.092,.125,'oak')
                n=round(length/2.25)
                for i in range(n+1):
                    if j not in (0,4) and ((i==0 and j in (1,5)) or (i==n and j in (3,7))):
                        continue
                    x=start+length*i/n
                    box(x,0,.627,.192,.192,1.22,'timber')
                    box(x,0,1.16,.22,.22,.095,'iron')
                    cyl(x,0,1.287,.152,.16,'gold',4,.023)
                if j not in (0,4): continue
                for i in range(n):
                    x=start+length*(i+.5)/n
                    with frame(x,.06,0,pi):
                        escutcheon(0,0,.736,.72,AZURE if j==4 else CLARET,j==4)
    # The tilt has distinct heraldry on the two opposing sides.
    for s in (-1,1):
        with frame(0,0,0,pi if s>0 else 0):
            for j in range(12):
                x=(j-5.5)*2.22
                solid([(x-1.09,1.09),(x+1.09,1.09),(x+1.09,.29),
                       (x+.49,.33),(x,.127),(x-.49,.33),(x-1.09,.29)],
                      -.087,-.038,('red' if s>0 else AZURE) if j%2==0 else 'linen')
                if j%2==1:
                    escutcheon(x,-.101,.661,.571,'navy' if s>0 else CLARET,s>0)
            box(0,-.097,1.024,26.64,.022,.067,'gold')
        for t in (-1,1):
            box(0,s*(2.73+t*1.72),.028,29,.058,.005,'linen')
            for x in (9.9,12.2):
                box(t*x,s*2.73,.032,.065,3.3,.004,'linen')
    for j in range(13):
        x=(j-6)*2.22
        box(x,0,.631,.152,.235,1.228,'timber')
        box(x,0,1.266,.181,.27,.083,'gold')
        if j%2==0: box(x,0,.113,.28,.779,.195,'oak')
    box(0,0,1.151,26.77,.26,.13,'oak')
    block(0,0,26.81,.38)
    for s in (-1,1):
        cyl(13.32*s,0,1.758,.063,1.04,'gold',8)
        ball(13.32*s,0,2.39,.124,.124,.184,'gold',8)


def post(x,y,height,stone=False):
    col='light' if stone else 'timber'
    box(x,y,height/2,.268,.268,height,col)
    for z,h,w,m in [(.225,.45,.473,'shade'),(.49,.14,.39,'light'),(.623,.053,.315,'gold'),
                    (height-.29,.053,.324,'gold'),(height-.15,.145,.379,'oak'),
                    (height,.12,.447,'gold')]:
        box(x,y,z,w,w,h,m)


def gallery(col):
    # Raked benches and timber cross bracing under a scalloped canvas sunshade.
    block(0,0,11.27,5.28)
    box(0,0,.47,11.38,5.26,.922,'stone')
    box(0,0,.92,11.48,5.34,.18,'light')
    box(0,0,1.054,11.36,5.31,.15,'floor')
    # Enter from the promenade, then walk down the aisle to the front row.
    # The two flights share a landing clear of the canopy bracing.
    lower = 1.129
    upper = 1.1 + 4*.369 + .0415
    stairs.flight(0,6.81,0,pi,1.66,4.14,upper)
    stairs.flight(0,-1.49,lower,0,1.66,2.98,upper-lower,rails=())
    stairs.gallery(0,2.08,upper,1.66,1.18)
    for j in range(5):
        y=-2.125+j*.987
        z=1.1+j*.369
        for side in (-1,1):
            if j>0:
                box(side*3.155,y,z-(z-1.05)/2,4.65,1.002,z-1.05,'timber')
                box(side*3.165,y,z,4.67,.993,.083,'floor')
            x=side*3.06
            for i in (-1.85,0,1.85):
                box(x+i,y,z+.21,.15,.33,.391,'timber')
            box(x,y,z+.46,4.363,.423,.137,'oak')
            box(x,y+.24,z+.66,4.363,.112,.23,'timber')
    for z in (1.19,1.66,2.07):
        box(0,-2.51,z,11.29,.131,.124,'oak')
    for x in (-5.5,0,5.5):
        for y,h in ((-2.5,4.72),(2.5,5.65)):
            if x==0:
                for side in (-1,1):
                    post(side*1.04,y,h)
                continue
            post(x,y,h)
            for sign in (-1,1):
                if abs(x+sign)>5.5:continue
                bar((x,y,h-1.23),(x+1.037*sign,y,h-.157),.139,.178,'oak')
        if x!=0:
            bar((x,-2.49,1.942),(x,2.49,3.69),.125,.14,'oak')
            bar((x,-2.49,4.68),(x,2.49,5.61),.18,.157,'timber')
        if x:
            lantern(x,-2.773,3.12)
    for x in (-2.75,2.75):
        for k in [-1,1]:
            centre = copysign(3.27,x)
            bar((centre+k*2.2,2.5,1.19),(centre-k*2.2,2.5,5.5),.138,.147,'timber')
        for y,h in ((-2.49,4.715),(2.49,5.654)):
            box(x,y,h,5.46,.224,.18,'timber')
        pennant(x,-2.62,2.078,1.18,1.646,col)
    # Slightly sagging striped canvas.
    def canopy(x,t):
        return (x,-2.948+5.892*t,4.787+1.062*t-.476*sin(pi*t))
    for j in range(16):
        x=-5.872+j*.734
        m=col if j%2 else 'linen'
        for i in range(6):
            a,b=i/6,(i+1)/6
            face((canopy(x,a),canopy(x+.734,a),canopy(x+.734,b),canopy(x,b)),m)
        face((canopy(x,0),(x,-2.948,4.47),(x+.367,-2.969,4.22),
              (x+.734,-2.948,4.47),canopy(x+.734,0)),m)
    for s in [-1,1]:
        lace((s*5.5,-2.5,4.52),(s*5.5,2.5,5.45),.417,.41,col)


def pavilion():
    # Open royal loge with silk swags, oak throne and radiating two-tier canopy.
    block(0,0,8.854,5.938)
    box(0,0,.725,8.91,5.98,1.44,'stone')
    box(0,0,1.47,9.05,6.12,.215,'light')
    box(0,0,1.63,8.93,6,.121,'floor')
    stairs.flight(0,5.75,0,pi,2.12,2.75,1.69,'light')
    box(0,-.12,1.711,3.03,5.61,.045,'red')
    for x in (-4.19,4.19):
        for y in (-2.72,2.72):
            post(x,y,6.65,True)
            for k in (2.23,5.53,6.2):
                box(x,y,k,.322,.322,.077,'gold')
            bar((x,y,5.282),(x-copysign(1.34,x),y,6.552),.167,.184,'oak')
            bar((x,y,5.282),(x,y-copysign(1.36,y),6.552),.167,.184,'oak')
        lantern(x,-3.04,4.248)
        box(x,0,6.581,.251,5.564,.273,'timber')
        for y in (-1.66,-.81,.04,.89,1.74):
            cyl(x,y,2.224,.083,1.182,'light',8,.103)
        box(x,0,2.825,.27,5.4,.154,'gold')
        banner(x*.712,-3.07,2.816,1.331,2.34)
        for xx in (.412,.624,.833):
            cyl(x*xx,-2.761,2.253,.116,1.155,'light',10,.063)
        box(.681*x,-2.76,2.819,2.747,.253,.152,'gold')
        box(.361*x,-2.76,2.249,.231,.261,1.19,'oak')
        ball(.361*x,-2.76,3.015,.137,.137,.201,'gold')
        for j in range(9):
            u=x*.83-j*copysign(.2,x)
            v=6.63
            a,b=abs(x*.771-u)*.18,abs(x*.771-u)*.42
            face([(u,-2.741,v),(u-copysign(.206,x),-2.77,v),
                  (x*.91+.082*sin(j*4),-2.74-.09*cos(j),3.75+b),
                  (x*.91+.082*sin((j+1)*4),-2.74-.09*cos(j+1),3.75+a)],
                 ['red',CLARET,'red'][j%3])
        box(x*.91,-2.756,3.79,.353,.32,.155,'gold')
        for j in range(5):
            cyl(x*.91+(j-2)*.088,-2.79+.049*sin(j),2.811,.092,1.86,'red',7,.036)
    for y in (-2.697,2.697):
        box(0,y,6.581,8.64,.24,.273,'timber')
    for x in range(-4,5):
        if abs(x)>=2:
            cyl(x,2.755,4.089,.094,4.81,'gold',8)
    for j in range(32):
        x=-4.192+j*.262
        hem = 4.49 if 11<=j<21 else 1.702
        face([(x,2.74,hem),(x+.263,2.74,hem),
              (x+.263,2.74+.08*(-1)**j,6.643),(x,2.74-.08*(-1)**j,6.643)],
             [CLARET,'red'][j%2])
    with frame(0,2.643,0,pi):
        escutcheon(0,-.315,5.285,1.97,'navy')
    # Raised audience seat.
    box(0,.59,1.834,3.04,2.478,.211,'oak')
    box(0,.514,2.267,1.789,1.596,.7,'timber')
    box(0,.448,2.688,1.688,1.54,.152,CLARET)
    arch(0,1.129,2.674,1.537,2.879,.181,'red')
    trim(0,1.129,2.674,1.537,2.879,.298,.111,'gold')
    escutcheon(0,.982,4.514,.955,'navy')
    for s in [-1,1]:
        box(s*.86,.48,2.902,.186,1.57,.574,'oak')
        box(s*.86,.48,3.172,.23,1.61,.087,'gold')
        for y,z,h in ((-.284,3.263,1.45),(1.174,5.019,3.201)):
            cyl(s*.86,y,z-h/2,.107,h,'gold',9)
            ball(s*.86,y,z+.128,.147,.147,.161,'gold')
        banner(s*2.627,2.477,6.317,1.82,4.091)
    # Sewn canvas strips curve from the ridge into the projecting skirt.
    def roofpt(a,t):
        b=(1-t)**1.48
        return (5.391*cos(a)*(1-.932*t),4.069*sin(a)*(1-.932*t),6.94+4.443*(1-b)-2.39*sin(pi*t))
    for i in range(32):
        a,b=2*pi*i/32,2*pi*(i+1)/32
        col='red' if (i//2)%2 else PEARL
        for j in range(8):
            t,u=j/8,(j+1)/8
            p=roofpt(a,t)
            q=roofpt(a,u)
            face([p,roofpt(b,t),roofpt(b,u),q],col)
            if i%2==0:beam(p,q,.034,'gold',5)
        p,q=roofpt(a,0),roofpt(b,0)
        face([p,(*p[:2],6.569),((p[0]+q[0])/2,(p[1]+q[1])/2,6.237),
              (*q[:2],6.569),q],col)
        beam(p,q,.048,'gold',5)
    cyl(0,0,11.36,.419,.26,'gold',16,.193)
    ball(0,0,11.662,.248,.248,.298,'gold',10)
    flag(0,0,11.895,1.19)


def lance(p,q,col):
    """Tournament lance with gilded vamplate, painted banding and a blunted coronel."""
    def at(t):
        return tuple(x+(y-x)*t for x,y in zip(p,q))
    beam(p,at(.296),.058,'oak',8,.044)
    beam(at(.057),at(.082),.067,'gold',8)
    beam(at(.176),at(.223),.05,'red',8)
    beam(at(.247),at(.26),.127,'gold',9,.133)
    beam(at(.26),at(.312),.133,col,9,.049)
    for i in range(8):
        t=.312+i*.083
        beam(at(t),at(t+.083),.054-i*.0033,col if i%2==0 else 'linen',7,.05-i*.0033)
    beam(at(.976),q,.032,'iron',6,.055)


def archway():
    """Open triumphal arch with inward-splayed lances and the royal sunburst."""
    for s in (-1,1):
        x=s*3.262
        block(x,0,1.19,1.37)
        box(x,0,2.69,.956,1.067,5.388,'stone')
        for z,w,h,m in [(.22,1.27,.41,'rock'),(.51,1.21,.19,'light'),
                        (1.286,1.03,.153,'light'),(3.65,1.03,.158,'gold'),
                        (4.662,1.122,.222,'light'),(5.399,1.256,.307,'light')]:
            box(x,0,z,w,w+.16,h,m)
        for k in (-1,1):
            cyl(x+k*.408,-.54,2.982,.102,3.277,'light',8)
            cyl(x+k*.408,-.54,4.463,.138,.188,'gold',8)
        banner(x,-.617,4.521,.719,2.599)
        lantern(x,-.763,1.994)
        cyl(x,0,5.874,.595,.774,'shade',8,.504)
        cyl(x,0,6.239,.662,.21,'gold',8,.612)
        cyl(x,0,7.236,.741,1.903,'slate',8,.048)
        ball(x,0,8.204,.161,.161,.219,'gold')
        flag(x,0,8.411,.963)
        lance((1.219*s,-.582,4.938),(-1.808*s,-.582,8.71),'red' if s>0 else AZURE)
    # Expanding voussoirs converge onto a recessed gilded band.
    for i in range(19):
        a=i*pi/19
        b=(i+1)*pi/19
        def cut(r,t): return (r*cos(t),2.195+r*sin(t))
        solid([cut(2.811,a+.002),cut(3.476,a),cut(3.476,b),cut(2.811,b-.002)],
              -.464,.464,'stone' if i%2 else 'light')
    for r,w,y,d,m in [(2.771,.088,0,1.023,'shade'),(2.788,.027,0,1.052,'gold')]:
        trim(0,y,.184,2*r,r+2.011,d,w,m,19)
    box(0,0,5.671,5.661,1.012,.186,'light')
    for s in (-1,1):
        with frame(0,s*.648,0,pi if s>0 else 0):
            escutcheon(0,-.064,5.912,1.638,'navy')
            for j in range(2):
                for k in (-1,1):
                    x=k*(1.25+j*.95)
                    box(x,.21,5.569,.345,.341,.345,'red',pi/4)
    lace((-3.19,-.566,4.981),(3.19,-.566,4.981),.384,.896,CLARET)
    # The pennants over the arch dip just below its crown.
    for s in (-1,1):
        lace((s*3.264,0,6.271),(s*5.613,3.916,4.946),.357,.415,'red')


def weaponry(col):
    """The herald's bench and rack, facing the nearest open end of the sand track."""
    block(0,0,2.903,1.354)
    box(0,0,.136,2.836,1.112,.21,'oak')
    box(0,0,.258,2.89,1.154,.055,'gold')
    for x in (-1.303,1.303):
        box(x,.258,1.032,.167,.149,1.971,'timber')
        bar((x,.258,1.134),(x,-.482,.225),.103,.091,'oak')
        cyl(x,.258,2.058,.138,.178,'gold',4,.007)
    for z in (.559,1.707):
        box(0,.225,z,2.888,.168,.099,'timber')
        box(0,-.075,z,2.888,.111,.091,'oak')
    for j in range(7):
        x=(j-3)*.312
        lance((x,-.046,.296),(x*1.27,.222,4.695+.278*cos(2.1*j)),col)
    with frame(0,-.522):
        escutcheon(-.594,0,.942,1.009,col,col==AZURE)
        escutcheon(.59,0,.942,1.009,'linen' if col==AZURE else 'navy',False)


def quintain(col):
    """Rotating practice beam with target and stitched leather counterweight."""
    block(0,0,2.514,.898)
    box(0,0,.151,2.187,.413,.238,'timber')
    box(0,0,.17,.368,1.187,.256,'oak')
    cyl(0,0,1.245,.127,2.264,'timber',9,.094)
    for s in (-1,1):
        bar((0,0,1.024),(.852*s,0,.246),.151,.116,'oak')
    cyl(0,0,2.326,.172,.295,'gold',10)
    box(0,0,2.513,2.532,.144,.157,'timber')
    cyl(0,0,2.671,.152,.218,'gold',10,.039)
    escutcheon(-1.054,-.109,2.195,.807,col,col==AZURE)
    for k in (-1,1):
        beam((1.1,-.097*k,2.449),(1.1,-.128*k,1.933),.018,'pine',5)
    ball(1.1,0,1.653,.244,.25,.388,'oak',10)
    for h in (1.51,1.75):
        cyl(1.1,0,h,.238,.052,'timber',10)


def build():
    group('District • The Royal Lists')
    lists()
    with frame(0,-12.157):
        archway()
    for s in (-1,1):
        for y in (-1,1):
            col='red' if y*s>0 else AZURE
            with frame(11.12*s,10.58*y,0,0 if y>0 else pi):
                gallery(col)
            with frame(s*18.819,y*10.842,0,0 if y>0 else pi):
                weaponry(col)
            with frame(s*18.819,y*7.69,0,0 if y>0 else pi):
                quintain(col)
            with frame(s*19.699,y*2.601,0,pi if s>0 else 0):
                cyl(0,0,2.087,.075,4.092,'timber',8,.055)
                cyl(0,0,2.85,.089,.112,'gold',8)
                block(0,0,.3,.3)
                flag(0,0,4.13,.914)
        lace((s*19.699,-2.601,4.011),(s*19.699,2.601,4.011),.353,.567,AZURE)
    with frame(0,10.68):
        pavilion()
