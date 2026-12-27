"""The Saffron Windmill. Gallery smock mill with a twin-stone grinding floor."""
from atelier import *
import atelier
import stairs

# Apothem and half width of one side of an octagon.
T = tan(pi / 8)
MINT = '#32645c'
WHEAT = ('#dba344', '#dfb85c', '#c78b37', '#e6c06b')
HUB = (0., -8.8, 18.8)


def _rim(z, a):
    return [(a*sin(i*pi/4-pi/8)/cos(pi/8), -a*cos(i*pi/4-pi/8)/cos(pi/8), z) for i in range(8)]


def _course(z0, z1, a, b, m, caps=True, doorway=False):
    low, high = _rim(z0, a), _rim(z1, b)
    for i in range(8):
        if doorway and i == 5:
            # The north gallery entrance occupies the centre of the taper.
            for j in (4, 5):
                x = copysign(.755, low[j][0])
                face([low[j], (x,a,z0), (x,b,z1), high[j]],m)
            if z1 > 8.86:
                y = a+(b-a)*(8.86-z0)/(z1-z0)
                face([(-.755,y,8.86), (.755,y,8.86), (.755,b,z1), (-.755,b,z1)],m)
            continue
        face([low[i-1],low[i],high[i],high[i-1]],m)
    if caps:
        face(high,m)
        face(low[::-1],m)


def _shell():
    group('Mill • Grinding floor')
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            if i==0:
                portal(0,-5.67,0,2.6,3.8,.54,'stone',11.88*T,6.2)
                door('Mill','Saffron Windmill',0,-5.67,0,2.6,3.8,True)
                trim(0,-5.35,0,2.6,3.8,.16,.21,'timber')
                trim(0,-6.01,0,2.6,3.8,.21,.38,'shade',16)
                trim(0,-6.07,0,2.6,3.8,.29,.17,'light',16)
                for k in range(13):
                    a=k*pi/13+.008
                    b=(k+1)*pi/13-.008
                    r2=1.94 if k==6 else 1.74
                    solid([(r*cos(j),2.5+r*sin(j)) for j,r in
                           ((a,1.43),(a,r2),(b,r2),(b,1.43))],-6.19,-6.07,'light' if k%2 else 'stone')
                for s in (-1,1):
                    for j in range(6):
                        box(s*1.58,-6.09,.208+j*.416,.29,.19,.403,'light')
                    bar((s*2.07,-5.99,2.91),(s*2.07,-6.51,2.91),.072,.072,'iron')
                    lantern(s*2.07,-6.42,2.53)
                # Lozenge miller's guild plaque and a stylised pair of crossed sails.
                box(0,-6.036,4.99,1.7,.16,1.07,'timber')
                box(0,-6.141,4.99,1.56,.071,.93,MINT)
                for axis in (-1,1):
                    bar((-.54,-6.196,4.99-axis*.354),(.54,-6.196,4.99+axis*.354),.099,.055,'gold')
                ball(0,-6.226,4.99,.144,.091,.144,'gold')
            else:
                box(0,-5.67,3.1,11.88*T,.54,6.2,'stone')
                block(0,-5.67,11.88*T,.54)
                box(0,-6.,.32,12.26*T,.28,.65,'rock')
                box(0,-6.041,.73,12.24*T,.236,.155,'light')
                if i%2:
                    window(0,-5.96,1.81,1.48,2.02)
                    for s in (-1,1):
                        box(s*1.235,-6.029,2.589,.58,.115,1.63,MINT)
                        for zh in (1.95,3.18):
                            box(s*1.235,-6.11,zh,.609,.062,.09,'iron')
                    with frame(0,-5.4,0,pi):
                        trim(0,-.065,1.81,1.48,2.02,.104,.159,'timber')
                        box(0,-.153,1.774,2.07,.293,.13,'oak')
                else:
                    for s in (-1,1): window(s*.955,-5.96,2.35,.879,1.902)
            x=5.9*T
            for j in range(11):
                box(x+(-.076 if j%2 else 0),-5.988,j*.518+.27,.463,.225,.489,'light')
            box(0,-5.404,4.345,10.82*T,.32,.31,'timber')
            box(x-.218,-5.29,2.08,.391,.38,4.16,'oak')
            block(x-.218,-5.29,.426,.403)
            for s in (-1,1):
                bar((s*.78,-5.29,4.26),(s*2.12,-5.29,2.99),.137,.166,'timber')
    _course(.001,.042,5.57,5.57,'floor')
    _course(5.98,6.19,6.11,6.11,'oak')
    _course(5.534,5.961,6.08,6.21,'shade')
    for j in range(-3,4):
        y=1.404*j
        x=min(5.52,7.72-abs(y))
        box(0,y,5.475,2*x,.247,.338,'oak')
    atelier.roof(0,0,12.33,12.33)
    for x,y,p in ((0,-2.94,560),(-2.7,2.88,390),(2.7,2.88,390)):
        beam((x,y,5.58),(x,y,4.28),.035,'iron',5)
        lantern(x,y,4.1)
        lights.append((*atelier._world(x,y,3.61),p))


def _stairs():
    # Exterior switchback on the landward side, clear of the moving sails.
    stairs.flight(-1.35,8.90,0,0,1.28,4.15,3.02)
    stairs.gallery(.30,13.77,3.02,4.58,1.44)
    stairs.flight(1.95,13.05,3.02,pi,1.28,5.23,3.395)
    stairs.rail((-.71,13.05,3.02),(1.31,13.05,3.02))
    stairs.rail((-1.99,14.49,3.02),(2.59,14.49,3.02))
    for x in (-1.99,2.59):
        stairs.rail((x,13.05,3.02),(x,14.49,3.02))
        for y in (13.15,14.39):
            box(x,y,1.44,.18,.18,2.88,'timber')
            block(x,y,.18,.18)
    # Two octagonal grain lofts taper with the mill. Rectangular stairwells
    # fit in the centre strip, leaving the full width of each dormer usable.
    for z, top, x, run, direction in ((6.415,10.83,-1.04,5.5,-1),(10.83,14.11,.91,4.2,1)):
        radius=5.637-(top-6.4)*.216
        half=radius*T
        stairs.slab(0,0,top,2*half,2*radius,x,0,1.18,run)
        for side in (-1,1):
            poly=[(side*half,-radius),(side*radius,-half),(side*radius,half),(side*half,radius)]
            face([(u,v,top) for u,v in poly],'floor')
            face([(u,v,top-.15) for u,v in poly],'timber')
            edge=x+side*.59
            stairs.rail((edge,-run/2,top),(edge,run/2,top))
        start=-direction*run/2
        stairs.rail((x-.59,start,top),(x+.59,start,top))
        stairs.flight(x,start,z,pi if direction<0 else 0,1.18,run,top-z)


def _gallery():
    group('Mill • Timber gallery')
    _course(6.16,6.415,7.82,7.82,'floor')
    _stairs()
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            box(0,-7.82,6.217,15.74*T,.169,.328,MINT)
            box(0,-7.897,6.086,15.84*T,.127,.105,'light')
            for j in range(5):
                x=(j-2)*1.289
                bar((x*.738,-5.903,3.981),(x,-7.76,6.101),.163,.216,'timber')
                bar((x*.896,-7.035,5.315),(x*.776,-6.24,6.232),.122,.15,'oak')
                box(x,-7.69,6.904,.124,.151,1.222,'oak')
                ball(x,-7.69,7.453,.096,.096,.134,'pine',6)
                for k in (-1,1):
                    if i == 4 and (j,k) in ((0,1),(1,-1)):
                        continue
                    bar((x+k*.605,-7.69,6.541),(x, -7.69,7.326),.084,.084,'oak')
            for z in (6.55,7.362):
                if i==4:
                    box(.96,-7.695,z,4.49,.173,.114,'pine')
                    box(-2.89,-7.695,z,.62,.173,.114,'pine')
                else:
                    box(0,-7.695,z,15.43*T,.173,.114,'pine')

    # Break the taper at each storey so the dormers pierce the sloping wall.
    courses=(6.4,10.83,14.11,17.31)
    for low,high in zip(courses,courses[1:]):
        _course(low,high,5.637-(low-6.4)*.216,5.637-(high-6.4)*.216,'plaster',caps=False,doorway=low==6.4)
    for z in (6.61,10.83,14.11,17.17):
        a=5.637-(z-6.4)*.216
        _course(z-.153,z+.153,a+.165,a+.147,'timber',caps=False,doorway=z==6.61)
        _course(z+.153,z+.219,a+.166,a+.113,MINT,caps=False,doorway=z==6.61)
    for i in range(8):
        with frame(0,0,0,i*pi/4):
            def pt(f,z):
                d=5.637-(z-6.4)*.216
                return (T*f*d,-d-.062,z)
            for s in (-1,1):
                bar(pt(s*.971,6.39),pt(s*.971,17.31),.192,.236,'timber')
                for z0,z1 in ((6.65,10.79),(10.99,14.09),(14.169,17.123)):
                    bar(pt(s*.94,z0+.094),pt(s*.39,z0+(z1-z0)*.42),.128,.181,'oak')
                for z in (7.,11.14,14.63):
                    x,y,_=pt(.34,z)
                    box(s*x,y+.07,z+.845,.131,.425,1.818,'timber')
            for z,h,w in [(7.02,2.2,1.32),(11.33,1.85,1.032),(14.77,1.441,.889)]:
                if i == 4 and z == 7.02:
                    continue
                _,y,_=pt(0,z)
                for side in (-1,1):
                    box(side*(w*.5-.013),y+.22,z+h/2,.146,.56,h,'timber')
                    box(0,y+.22,z+h/2+side*(h/2-.085),w-.17,.56,.17,'timber')
                with sash(0,y-.16,z+.08,w,h-.16):
                    box(0,y-.099,z+h/2,w,.101,h-.16,MINT)
                    box(0,y-.16,z+h/2,w-.17,.072,h-.339,'glass')
                    for k in range(3):
                        box(0,y-.204,z+.26+k*(h-.47)/2,w-.09,.068,.061,'pine')
                    for k in (-1,0,1): box(k*w*.296,y-.217,z+h/2,.049,.07,h-.282,'pine')
                box(0,y-.105,z-.02,w+.47,.386,.148,'shade')
                solid([(-w*.66,z+h),(0,z+h+.45),(w*.66,z+h)],y-.296,y+.67,'timber')
                for s in (-1,1):
                    bar((0,y-.28,z+h+.455),(s*w*.745,y-.28,z+h-.036),.092,.162,'copper')


def _cap():
    group('Mill • Curved cap')
    # Overlapping shingle courses on a bell-shaped Dutch mill cap.
    sections=[(17.24,3.63,'oak'),(17.57,4.059,'timber'),(17.68,4.127,'gold'),
              (18.1,3.847,'slate'),(19.6,3.415,'blue'),(20.6,2.943,'slate'),
              (21.377,2.161,'slate'),(22.02,1.184,'blue'),(22.278,.28,'copper')]
    for (lo,r0,_),(hi,r1,m) in zip(sections,sections[1:]):
        cyl(0,0,(lo+hi)/2,r0,hi-lo,m,32,r1)
    for i in range(16):
        with frame(0,0,0,i*pi/8):
            for (lo,r0,_),(hi,r1,m) in zip(sections[2:],sections[3:]):
                beam((0,-r0,lo),(0,-r1,hi),.056,'copper',5)
    cyl(0,0,22.655,.101,1.026,'gold',10,.069)
    ball(0,0,22.528,.276,.276,.277,'gold',12)
    beam((-.614,0,23.02),(.841,0,23.02),.046,'gold',6)
    solid([(-.8,23.02),(-.409,22.813),(-.409,23.216)],-.05,.05,'gold')
    solid([(.5,23.23),(.97,23.183),(.82,23.023),(.96,22.868),(.49,22.811)],-.035,.035,MINT)
    for s in (-1,1):
        bar((s*3.14,1.04,18.9),(s*.38,7.49,9.16),.193,.26,'timber')
        bar((s*2.38,1.88,19.42),(0,6.236,11.56),.165,.165,'oak')
    beam((0,2.65,20.38),(0,7.73,9.21),.173,'timber')
    for z in (18.04,19.779): box(0,-3.661,z,2.76,1.202,.212,'oak')
    box(0,-3.5,18.905,2.529,1.4,1.711,MINT)
    for s in (-1,1):
        bar((s*1.492,-4.28,19.72),(0,-4.28,20.425),.215,.351,'copper')
    solid([(-1.41,19.777),(0,20.4),(1.41,19.777)],-4.23,-2.8,'timber')
    beam((0,-3.4,18.8),(0,-9.22,18.8),.495,'oak',16,.407)
    for y in (-4.354,-5.212,-7.47,-8.316):
        beam((0,y-.099,18.8),(0,y+.099,18.8),.536,'iron',16)


def _rotor():
    group('Mill rotor')
    with frame(*HUB):
        beam((0,-.523,0),(0,.553,0),.872,'timber',16)
        for y,r,m in ((-.528,.899,'iron'),(-.608,.737,'copper'),(-.701,.46,'gold')):
            beam((0,y,0),(0,y-.096,0),r,m,16)
        for i in range(12):
            ball(.598*cos(i*pi/6),-.731,.598*sin(i*pi/6),.062,.062,.062,'gold',6)
        for i in range(4):
            a=.574+i*pi/2
            c,s=cos(a),sin(a)
            def pt(r,w,y=0): return (r*s+w*c,y,r*c-w*s)
            def bat(r,w,R,W,t,d,m,y=0):
                bar(pt(r,w,y),pt(R,W,y),t,d,m)
            bat(.238,0,14.56,0,.326,.43,'timber')
            bat(.844,0,14.46,0,.212,.097,'oak',-.21)
            for u in (1.77,2.,2.286,3.12,7.05,11.98,14.126):
                bat(u,-.193,u,.193,.122,.546,'iron')
            for x in (-.59,.746,1.503,2.257):
                bat(3.466,x,14.36,x,.088,.132,'oak',.036)
            for k in range(25):
                z=3.476+k*.454
                bat(z,-.681,z,2.35,.069,.083,'timber',.121)
            # A slightly bowed linen sheet under tension, stitched along each seam.
            for j in range(8):
                r=3.503+j*1.353
                m='red' if j==7 else 'linen'
                for k in range(5):
                    u0=.176+.41*k
                    u1=.176+.41*(k+1)
                    y0=-.115-.242*sin(pi*k/5)
                    y1=-.115-.242*sin(pi*(k+1)/5)
                    face([pt(r,u0,y0),pt(r,u1,y1),pt(r+1.353,u1,y1),pt(r+1.353,u0,y0)],m)
                    beam(pt(r,u0,y0),pt(r,u1,y1),.019,'pine',4)
                bat(r,2.233,r+1.349,2.233,.075,.081,'pine',-.126)
                beam(pt(r,2.233,-.126),pt(r+.222,2.325,.117),.016,'oak',5)
            for z in (3.482,14.29): bat(z,-.661,z,2.36,.134,.216,'copper',-.102)
            for x in (-.549,2.123): beam(pt(1.815,.05,0),pt(3.48,x,.039),.034,'iron',6)


def _gear(x,y,r,teeth,start):
    with frame(x,y,3.562,start):
        cyl(0,0,0,r-.079,.263,'oak',teeth)
        cyl(0,0,0,r-.238,.292,'timber',teeth)
        cyl(0,0,0,.332,.505,'iron',12)
        for j in range(teeth):
            with frame(0,0,0,j*tau/teeth):
                box(r-.043,0,0,.267,.121,.182,'pine')
                if j%4==0:
                    box(.493*r,0,0,r-.19,.147,.38,'oak')
                    cyl(r-.192,0,0,.055,.423,'gold',6)


def _bag(x,y,z,s,a):
    with frame(x,y,z,a):
        for lo,r,hi,r2 in [(0,.222,.119,.36),(.119,.36,.527,.332),(.527,.332,.739,.12),
                           (.739,.12,.766,.092),(.766,.092,.88,.194)]:
            cyl(0,0,s*(lo+hi)/2,r*s,s*(hi-lo),'#b38856',9,r2*s)
        cyl(0,0,.756*s,.145*s,.047*s,'timber',10)
        for h in (.22,.26): cyl(0,0,h*s,(.359-(h-.119)*.065)*s,.018*s,'#934c36',9)
        beam((.073*s,-.091*s,.768*s),(.122*s,-.323*s,.602*s),.018,'pine',5)


def _machinery():
    group('Mill • Grinding mechanism')
    for y in (-.703,2.38):
        box(0,y,4.365,7.993,.311,.339,'timber')
        for s in (-1,1):
            x=s*(3.48 if y>0 else 3.802)
            box(x,y,2.245,.254,.301,4.445,'oak')
            block(x,y,.298,.36)
            for h in (.27,3.197,4.011):
                box(x,y,h,.288,.342,.152,'iron')
            bar((x,y,3.02),(s*2.45,y,4.34),.15,.194,'pine')
    for u in (-1.982,0,1.982):
        box(u,.84,4.525,.393,3.343,.301,'oak')
    cyl(0,.84,2.795,.277,5.526,'timber',10)
    block(0,.84,.831,.831)
    for z in (.225,1.234,2.949,4.077,4.992):
        cyl(0,.84,z,.332,.182,'iron',10)
        cyl(0,.84,z+.095,.354,.033,'gold',10)
    _gear(0,.84,1.321,32,0)
    for s in (-1,1):
        x=s*1.982
        with frame(x,.84):
            _gear(0,0,.661,16,pi/16)
            cyl(0,0,2.873,.104,3.004,'iron',12)
            block(0,0,2.383,2.316)
            cyl(0,0,.198,1.222,.307,'rock',16,1.17)
            cyl(0,0,.515,1.126,.354,'shade',28)
            cyl(0,0,.855,1.139,.29,'stone',28)
            cyl(0,0,1.002,1.143,.057,'iron',28)
            cyl(0,0,1.071,1.112,.106,'light',28)
            cyl(0,0,1.233,.258,.423,'iron',12)
            for j in range(20):
                with frame(0,0,0,j*pi/10):
                    bar((0,.343,1.126),(.257,1.042,1.126),.026,.018,'shade')
            for t in (-1,1):
                box(t*.832,0,1.045,.122,.139,2.,'oak')
                box(t*.832,0,1.936,.232,1.126,.174,'timber')
                bar((t*.791,0,1.415),(t*.348,0,1.958),.111,.131,'pine')
            # Four planked sides of a tapered grain hopper.
            for j in range(4):
                with frame(0,0,0,j*pi/2):
                    face([(-.229,-.229,1.465),(.229,-.229,1.465),
                          (.761,-.761,2.554),(-.761,-.761,2.554)],'oak')
                    for k in range(5):
                        u=.229+.133*k
                        box(0,-u,1.465+.272*k,u*2+.098,.091,.079,'timber')
                    bar((.229,-.229,1.465),(.764,-.764,2.569),.081,.104,'pine')
            box(0,0,2.419,1.362,1.362,.089,'#dfbb73')
            bar((0,-.88,.867),(0,-1.48,.46),.296,.168,'oak')
            cyl(0,-1.497,.289,.276,.485,'pine',12,.341)
            cyl(0,-1.497,.549,.312,.167,'linen',12,.091)
            for h in (.141,.406):
                cyl(0,-1.497,h,.287+(h-.105)*.167,.038,'iron',12)
            block(0,-1.356,.593,.859)
    for t in (-1,1):
        # Stage sacks against the two entry walls. The rear passage must stay
        # open between the millstones, the drive supports and the sieve rack.
        with frame(t*3.22,-3.49,0,t*pi/4):
            box(0,0,.217,2.399,.964,.314,'timber')
            block(0,0,2.469,1.033)
            for k in (-1,0,1): _bag(.71*k,0,.372,.933+.106*k,.117*k)
            for k in (-.5,.5): _bag(.703*k,.038,1.011,.872,.3*k)
    for i in range(8):
        with frame(0,4.91,0,(i-4)*.004):
            box((i%2-.5)*1.118,0,.384+(i//2)*.592,1.067,.662,.564,'oak')
            for q in (-1,1):
                box((i%2-.5)*1.118+q*.447,-.014,.384+(i//2)*.592,.068,.729,.616,'pine')
            bar(((i%2-.5)*1.118-.445,-.354,.137+(i//2)*.592),
                ((i%2-.5)*1.118+.445,-.354,.604+(i//2)*.592),.073,.069,'pine')
    block(0,4.875,2.226,.849)


def _wain():
    # A two-wheel handcart loaded with grain.
    with frame(-5.87,-8.93,0,.351):
        block(0,0,2.019,2.507)
        block(0,-1.884,1.352,1.718)
        beam((-1.092,0,.704),(1.092,0,.704),.091,'iron',8)
        for s in (-1,1):
            x=.928*s
            beam((x-.151,0,.704),(x+.151,0,.704),.157,'oak',10)
            def pt(a,r,off=0): return (x+off,r*cos(a),.704+r*sin(a))
            for i in range(20):
                a=i*pi/10
                beam(pt(a,.62),pt(a+pi/10,.62),.078,'timber',6)
                beam(pt(a,.69),pt(a+pi/10,.69),.025,'iron',5)
                if i%2==0: beam(pt(a,0),pt(a,.627),.037,'oak',6)
            bar((s*.53,1.204,.762),(s*.589,-2.891,.277),.136,.115,'oak')
            for y in (-1.1,.99): box(s*.717,y,1.224,.099,.121,.962,'timber')
            for i in range(3):
                box(s*.709,0,.989+i*.248,.083,2.424,.189,'oak')
                box(0,s*1.15,.989+i*.248,1.418,.113,.189,'pine')
        box(0,0,.817,1.468,2.418,.193,'floor')
        for i in range(3):
            for s in (-1,1): _bag(.331*s,(i-1)*.657,.928,.971,.453*i)
        _bag(.06,-.143,1.626,.855,-.39)


def _grain():
    group('Mill • Wheat and rye')
    rng=random.Random(4717)
    for side in (-1,1):
        with frame(14.339*side,.132):
            box(0,0,.021,9.933,22.407,.052,'grass')
            box(0,0,.076,9.145,21.472,.088,'#785532')
            block(0,0,9.501,21.851)
            for s in (-1,1):
                for k in range(11):
                    box(s*4.673,-10.827+2.167*k,.605,.177,.162,1.259,'timber')
                for k in range(1,5):
                    box(k*1.858-4.661,s*10.837,.605,.177,.162,1.259,'timber')
                for h in (.407,.928):
                    box(s*4.652,0,h,.09,21.714,.131,'oak')
                    box(0,s*10.844,h,9.339,.099,.118,'oak')
            # Dense wind-swept ears mixed with taller individual stalks.
            for i in range(21):
                for j in range(52):
                    x= i*.435-4.341+rng.uniform(-.156,.156)
                    y= j*.409-10.455+rng.uniform(-.135,.135)
                    h=1.085+.149*sin(x*.917+y*.31)+rng.uniform(-.112,.177)
                    c=rng.choice(WHEAT)
                    for dx,dy in ((.265,.086),(.029,-.226)):
                        face([(x-dx,y-dy,.103),(x+dx,y+dy,.103),(x+dx+.112,y+dy,h-.158),
                              (x+.145,y,h),(x-dx+.128,y-dy,h-.142)],c)
                    if i%2==0:
                        face([(x,y,.103),(x+.052,y,.103),(x+.163,y,h+.13),(x+.117,y,h+.13)],'#c8a458')
                        face([(x+.105,y,h-.129),(x+.178,y,h+.068),(x+.143,y,h+.288),
                              (x+.065,y,h+.122)],'#f4ce69')
    _wain()
    for s in (-1,1):
        with frame(s*5.804,10.851,.072):
            block(0,0,3.823,2.842)
            for layer in range(2):
                for j in range(3-layer):
                    for k in (-1,1):
                        with frame((j-(2-layer)/2)*1.237,.682*k,layer*.796):
                            box(0,0,.399,1.199,1.329,.793,'#d69c39')
                            for t in (-1,1): box(t*.391,0,.396,.068,1.351,.83,'#835330')


def build():
    with frame(0,2):
        _shell()
        _gallery()
        _cap()
        _rotor()
        _machinery()
    _grain()
