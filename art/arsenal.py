"""Maritime Guild. Palazzo, bell tower and the mariners' hall of offerings."""
from atelier import *
import stairs

def _star(x,y,z,r,m='gold'):
    def ray(i):
        a=tau*i/16
        d=r*(.25 if i%2 else .72 if i%4 else 1)
        return (x+d*cos(a),y,z+d*sin(a))
    for i in range(16):
        face([ray(i),ray(i+1),(x,y-r*.12,z)],m if i%2 else 'pine')

def _roundel(x,y,z,r,m,n=24):
    beam((x,y,z),(x,y-.054,z),r,m,n)

def _clock():
    # Southern dial, two chapter rings, zodiac, moon and gilded pointers.
    group('Maritime Guild • Zodiac')
    for i,(r,m) in enumerate([(3.46,'shade'),(3.29,'light'),(3.02,'gold'),(2.92,'navy'),
                              (2.32,'gold'),(2.23,'copper'),(1.81,'gold'),(1.70,'navy')]):
        _roundel(0,-.021-i*.057,0,r,m,56)
    for j in range(60):
        a=tau*j/60
        def v(r): return sin(a)*r,-.29,cos(a)*r
        if j%5:
            bar(v(2.68),v(2.86),.033,.048,'gold')
        else:
            bar(v(2.42),v(2.83),.101,.075,'gold')
            x,y,z=v(2.06)
            _star(x,-.374,z,.165)
            x,y,z=v(3.15)
            _roundel(x,-.137,z,.112,'red')
    _star(0,-.482,0,1.6)
    for a,r in ((-.91,1.73),(1.10,2.61)):
        pts=[(sin(a)*t+cos(a)*b,cos(a)*t-sin(a)*b) for t,b in
             [(-.47,.077),(.71*r,.08),(.78*r,.2),(r,0),(.78*r,-.2),(.71*r,-.08),(-.47,-.077)]]
        solid(pts,-.73,-.69,'linen')
    _roundel(0,-.747,0,.308,'gold')
    _roundel(1.09,-.506,-.78,.237,'linen')
    _roundel(1.026,-.564,-.73,.20,'navy')

def _spire(x,y,z,h):
    box(x,y,z+.15,.67,.67,.3,'shade')
    cyl(x,y,z+.31*h,.26,.57*h,'light',8,.229)
    cyl(x,y,z+.59*h,.32,.28,'gold',8)
    cyl(x,y,z+.79*h,.39,.403*h,'copper',8,.03)
    ball(x,y,z+h,.123,.123,.16,'gold',6)

def _belfry():
    # A lead-clad pyramidal campanile with a visible bronze bell.
    group('Maritime Guild • Watch of the tides')
    box(0,0,24.3,7.42,7.42,15.4,'rose')
    for i in range(4):
        with frame(0,0,a=i*pi/2):
            for x in (-3.36,3.36):
                box(x,-3.68,24.4,.55,.38,15.5,'stone')
            for x in (-1.68,0,1.68):
                arch(x,-3.764,23,1.08,6.61,.15,'shade',7)
                arch(x,-3.875,23.12,.86,6.37,.074,'rose',7)
                for z in (24.12,27.4):
                    arch(x,-3.927,z,.4,1.26,.068,'glass',6)
            _roundel(0,-3.875,30.57,.83,'gold')
            _roundel(0,-3.941,30.57,.71,'navy')
            _star(0,-4.02,30.57,.62)
            box(0,-3.59,38.63,7.34,.57,1.75,'stone')
            for k in (-1,0,1):
                trim(k*2.24,-3.55,33,1.82,5.88,.64,.24,'light',10)
            for x in (-3.36,-1.12,1.12,3.36):
                cyl(x,-3.51,35.11,.248,4.44,'light',10,.205)
                cyl(x,-3.51,37.1,.337,.419,'shade',8,.36)
                cyl(x,-3.51,33.11,.355,.26,'gold',8)
            _spire(-3.45,-3.45,39.94,3.86)
            for k in range(-5,6):
                box(k*.665,-3.87,39.15,.29,.54,.44,'light')
    for z,w,h,m in ((22.69,7.91,.32,'shade'),(31.91,7.93,.28,'light'),(32.21,8.28,.35,'shade'),
                      (32.62,8.62,.41,'light'),(32.88,7.89,.2,'gold'),(39.6,8.34,.37,'light'),
                      (39.96,8.82,.38,'copper')):
        box(0,0,z,w,w,h,m)
    for z,r,t,h in ((35.05,1.43,1.28,.27),(35.53,1.25,.82,.73),
                    (36.41,.83,.74,1.09),(37.1,.74,.31,.29)):
        cyl(0,0,z,r,h,'gold',20,t)
    cyl(0,0,37.83,.16,1.38,'iron')
    ball(0,0,34.67,.27,.27,.31,'iron')
    for i in range(4):
        with frame(0,0,a=i*pi/2):
            face([(-4.39,-4.39,40.12),(4.39,-4.39,40.12),(0,0,50.2)],'copper')
            for k in range(-3,5):
                beam((1.096*k,-4.39,40.12),(0,0,50.2),.046,'gold' if k==4 else 'shade',5,.026)
    ball(0,0,50.26,.41,.41,.51,'gold',10)
    flag(0,0,50.4,1.45)

def _sash(x,y,z,lit,small=False):
    w=1.32 if small else 1.76
    h=3.36 if small else 4.71
    trim(x,y-.093,z,w,h,.24,.166,'light',8)
    box(x,y-.16,z-.07,w+.67,.53,.24,'shade')
    with sash(x,y-.06,z,w,h,arched=True):
        arch(x,y-.06,z,w,h,.142,'#c58444' if lit else 'glass',8)
        box(x,y-.16,z+h*.42,.091,.078,h*.86,'light')
        box(x,y-.15,z+h*.52,w,.102,.086,'gold')
        for s in (-1,1):
            trim(x+s*w*.236,y-.16,z+.07,w*.43,h-w*.43,.084,.065,'light',6)
        _roundel(x,y-.171,z+h-w*.261,w*.154,'gold',10)
        _roundel(x,y-.235,z+h-w*.261,w*.109,'glow' if lit else 'glass',10)

def _porch():
    for i in range(8):
        x=5*i-17.5
        block(x,-4.11,1.08,1.12)
        box(x,-4.11,.235,1.22,1.22,.49,'shade')
        for z,r,h,m,t in ((.63,.597,.32,'light',.405),(.84,.426,.151,'gold',.434),
                          (2.798,.396,3.81,'stone',.321),(4.72,.467,.277,'gold',.427),
                          (5.06,.443,.493,'light',.744)):
            cyl(x,-4.11,z,r,h,m,12,t)
        box(x,-4.11,5.295,1.44,1.44,.161,'shade')
        if i not in (3,4): lantern(x,-4.61,3.21)
    for j in range(-3,4):
        x=j*5
        pts=[(-2.5,7.91),(2.5,7.91),(2.5,5.35)]
        pts.extend([(2.27*cos(i*pi/16),5.35+2.27*sin(i*pi/16)) for i in range(17)])
        pts.append((-2.5,5.35))
        with frame(x,-4.11):
            solid(pts,-.38,.38,'stone')
            trim(0,0,5.28,4.54,2.34,.99,.19,'light',16)
            if j:
                _roundel(-2.5,-.48,7.0,.486,'copper',12)
                _star(-2.5,-.59,7.0,.404)
    box(0,-2.11,8.,35.98,5.03,.489,'light')
    box(0,-4.52,8.204,36.18,.422,.174,'shade')
    # Openwork balustrade.
    box(0,-4.31,9.11,35.62,.392,.183,'light')
    for i in range(-33,34):
        x=i*.529
        cyl(x,-4.295,8.66,.11,.881,'stone',7,.065)
    for x in (-17.5,-12.5,-7.5,-2.5,2.5,7.5,12.5,17.5):
        box(x,-4.29,8.82,.656,.637,1.33,'stone')
        if abs(x) in (7.5,17.5): flag(x,-4.29,9.46,1.12)
        else: ball(x,-4.29,9.646,.243,.243,.292,'gold')

def _facade():
    group('Maritime Guild • Loggia')
    portal(0,0,0,4,6,.82,'stone',35.6,16.8)
    trim(0,-.46,0,4,6,.4,.412,'shade')
    trim(0,-.69,0,4.05,6.03,.136,.158,'gold')
    trim(0,.5,0,4,6,.36,.22,'light')
    door('Arsenal','Maritime Guild',0,0,0,4,6,True)
    for x,y,w,d in ((-17.42,14,.76,28),(17.42,14,.76,28),(0,28,35.6,.8)):
        block(x,y,w,d)
        box(x,y,8.41,w,d,16.82,'stone')
    _porch()
    for j in range(4):
        side=j%2
        with frame(*[(0,0),(17.4,14),(0,28),(-17.4,14)][j],a=j*pi/2):
            w=28.41 if side else 35.79
            for h,d,m in ((7.95,.34,'shade'),(8.19,.161,'light'),(15.88,.207,'gold'),(16.18,.44,'light')):
                box(0,-.378,h,w,.62,d,m)
            box(0,-.422,12.09,w,.097,7.58,'rose')
            for k in range(-int(w/2)+1,int(w/2),2):
                box(k,-.66,15.52,.49,.28,.58,'light')
            for k in (-1,1):
                box((w/2-.22)*k,-.38,8.25,.71,.71,16.5,'light')
            for k in range(-3,4):
                x=k*(3.986 if side else 4.97)
                if j==0 and k==0: continue
                _sash(x,-.423,1.36,(k+j)%3!=0)
                if j==0 and abs(k)==1: continue
                for s in (-1,1): _sash(x+s*.907,-.48,9.46,(j+k)%2==0,True)
                _roundel(x,-.55,14.19,.606,'navy',12)
                _star(x,-.625,14.19,.479)
    for s in (-1,1):
        banner(s*5,-.64,15.25,2.69,5.99)
        lantern(s*2.66,-.82,3.77)
        for t in (0,28): _spire(s*17.35,t,16.84,4.37)
    with frame(0,-.635,12.28): _clock()
    group('Maritime Guild • Ridge and crown')
    box(0,14,16.805,36.81,29.97,.392,'timber')
    for s in (-1,1):
        face([(-18.71,s*15.24+14,16.96),(18.71,s*15.24+14,16.96),(8,14,24.24),(-8,14,24.24)],'tile')
        face([(s*18.71,-1.24,16.96),(s*18.71,29.24,16.96),(s*8,14,24.24)],'tile')
        for t in (-1,1):
            beam((s*18.71,t*15.24+14,16.96),(s*8,14,24.24),.183,'copper',9)
    beam((-8,14,24.24),(8,14,24.24),.208,'copper',10)
    for x in (-12,-6,0,6,12):
        with frame(x,1.59,18.81):
            box(0,1.47,0,2.01,3.53,2.19,'stone')
            solid([(-1.31,1.039),(1.31,1.039),(0,2.359)],-.389,3.746,'copper')
            arch(0,-.335,-.64,.98,1.55,.144,'glass',8)
            box(0,-.43,.06,.079,.082,1.49,'gold')
            _star(0,-.44,1.635,.317)
    with frame(11.82,20.34): _belfry()

def _caravel():
    # Votive ship suspended above the compass rose.
    group('Maritime Guild • Votive caravel')
    sections=[]
    for i in range(16):
        u=i/15
        x=12*u-6
        width=.145+1.41*sin(pi*u)**.68
        h=(abs(u-.5)*2)**3
        lift=h*1.13
        ring=[]
        for side,z in ((-1,.0),(-1,-.17),(-.98,-.61),(-.94,-.74),(-.82,-1.08),
                       (-.54,-1.53),(0,-1.85),(.54,-1.53),(.82,-1.08),(.94,-.74),
                       (.98,-.61),(1,-.17),(1,0)):
            ring.append((x,side*width,z+lift))
        if sections:
            last=sections[-1]
            for j in range(13):
                m='pine' if j==0 else 'gold' if j in (1,3,10,12) else 'navy' if j in (2,11) else 'oak'
                face([last[j-1],last[j],ring[j],ring[j-1]],m)
        sections.append(ring)
        for s in (-1,1):
            if 2<i<13:
                box(x,s*width,lift-.41,.237,.092,.228,'iron')
            if i%3==1:
                beam((x,s*width,lift),(x,s*width,lift+.32),.036,'gold')
    for cap in (sections[0],sections[-1]): face(cap,'timber')
    for i in range(1,len(sections)):
        for j in (0,-1):
            a,b=sections[i-1][j],sections[i][j]
            beam((a[0],a[1],a[2]+.32),(b[0],b[1],b[2]+.32),.053,'gold',5)
    beam((-4.9,0,.568),(-8.893,0,2.393),.117,'oak',7,.054)
    for x,h,half in ((-3.37,5.12,1.914),(.35,6.31,2.208),(3.656,4.51,1.621)):
        beam((x,0,.12),(x,0,h),.107,'timber',8,.061)
        beam((x,0,h),(x,0,9.52),.014,'iron',5)
        for s in (-1,1):
            beam((x,0,h-.136),(x-.345,s*1.057,.213),.034,'timber',5)
        for k in range(2):
            z=h*(.939-k*.401)
            length=half*(.701 if k==0 else 1)
            beam((x,-length,z),(x,length,z),.051,'oak',7)
            # Billowing stitched linen.
            def cloth(i,j):
                u,v=i/8,j/5
                return (x-.69*sin(pi*v)*(1.1-abs(u-.5)),
                        length*(2*u-1)*(.89-.08*v),z-.014-h*.347*v+v*.149*sin(pi*u))
            for i in range(8):
                for j in range(5):
                    face([cloth(i,j),cloth(i+1,j),cloth(i+1,j+1),cloth(i,j+1)],
                         'red' if i in (0,7) else 'linen')
        cyl(x,0,h-.108,.231,.184,'gold',10,.286)
        face([(x,0,h),(x+1.23,0,h+.25),(x,0,h+.51)],'red')
    for a,b in (((-8.82,0,2.374),(-3.37,0,5.09)),((-3.37,0,5.09),(.35,0,6.21)),
                ((.35,0,6.21),(3.656,0,4.49)),((3.656,0,4.49),(5.87,0,1.28))):
        beam(a,b,.022,'timber',5)

def _chart_table():
    block(0,0,2.04,4.248)
    box(0,0,1.076,2.006,4.136,.168,'oak')
    box(0,0,.954,1.916,4.076,.09,'gold')
    for i in (-1,1):
        for j in (-1,1):
            cyl(.793*i,j*1.809,.498,.138,.97,'timber',8,.077)
            cyl(.793*i,j*1.809,.153,.184,.224,'gold',8,.13)
    # Rolled parchment, rhumb lines, routes and brass divider.
    box(.017,-.41,1.175,1.569,2.459,.028,'linen')
    for s in (-1,1):
        beam((-.782,-.41+s*1.2,1.23),(.82,-.41+s*1.2,1.23),.082,'plaster',9)
        cyl(s*.832,1.717,1.373,.072,.431,'glow',8)
        cyl(s*.832,1.717,1.224,.123,.131,'gold',8,.098)
    for j in range(12):
        angle=tau*j/12
        beam((0,-.45,1.195),(.649*cos(angle),-.45+.72*sin(angle),1.196),.007,'red',4)
    for j in range(7):
        cyl(.514*sin(j*4.03),-.38+.764*cos(j*3.67),1.199,.066+.024*cos(j),.015,'copper',7)
    cyl(0,1.38,1.272,.281,.214,'timber',10,.163)
    ball(0,1.38,1.787,.356,.356,.356,'copper',14)
    for i in range(2):
        with frame(0,1.38,1.787,pi*i/2):
            for j in range(18):
                a,b=tau*j/18,tau*(j+1)/18
                beam((.383*cos(a),0,.383*sin(a)),(.383*cos(b),0,.383*sin(b)),.023,'gold',5)

def _pendant():
    cyl(0,0,11.222,.054,10.887,'iron',6)
    cyl(0,0,5.714,1.167,.105,'gold',12)
    cyl(0,0,5.821,1.123,.118,'iron',12)
    for i in range(8):
        a=tau*i/8
        x,y=cos(a),sin(a)
        cyl(x,y,6.064,.082,.492,'glow',6)
        cyl(x,y,5.953,.148,.245,'gold',8,.057)
        if i%2==0: beam((.84*x,.84*y,5.852),(0,0,8.193),.032,'iron',5)

def _hall():
    group('Maritime Guild • Sala del Mare')
    box(0,14,-.053,35.36,28.61,.132,'floor')
    for s in (-1,1):
        box(7.925*s,14,.027,.174,28,.042,'gold')
        for j in range(5):
            y=j*5.37+3.27
            x=s*9.17
            block(x,y,1.432,1.432)
            box(x,y,.39,1.48,1.48,.786,'shade')
            for z,r,h,m,t in ((.822,.581,.204,'gold',.492),(5.692,.49,9.624,'stone',.377),
                               (10.633,.438,.481,'gold',.723),(10.962,.711,.243,'light',.832)):
                cyl(x,y,z,r,h,m,12,t)
            # Tall timber braces and a rib-vaulted ambulatory.
            bar((x,y,10.871),(x*.37,y,16.43),.384,.498,'timber')
            bar((x,y,10.841),(x*1.6,y,16.437),.354,.443,'oak')
            if j<4:
                with frame(x,y+2.685,0,pi/2):
                    trim(0,0,10.942,4.41,3.596,.508,.384,'stone',10)
            with frame(x,y,0,s*pi/2):
                banner(0,-.537,10.516,1.705,3.958)
                lantern(0,-.551,2.422)
            with frame(17.015*s,y,0,-s*pi/2):
                box(0,-.21,2.324,5.373,.343,.174,'gold')
                box(0,-.098,1.181,5.373,.151,2.228,'timber')
                for k in (-1,1):
                    box(k*1.287,-.215,1.241,2.096,.11,1.389,'oak')
                    _star(k*1.287,-.308,1.241,.384)
        for j in range(4):
            with frame(12.571*s,5.964+j*5.37): _chart_table()
        for y in (4,13.97,24):
            with frame(5.87*s,y):
                _pendant()
                lights.append((158+5.87*s,18+y,6.632,1380))
        banner(s*12.23,.625,12.531,2.084,5.32)
        with frame(0,27.59):
            banner(6.14*s,-.264,13.668,3.582,7.519)
        for y in (.68,27.31):
            box(s*9.86,y,6.83,14.413,.52,.227,'timber')
            box(s*9.86,y,6.994,14.404,.564,.083,'gold')
    for j in range(9):
        box(0,3.274+j*2.685,16.22,34.49,.421,.582,'timber')
    for j in range(-5,6):
        box(j*3.049,14,16.017,.23,27.946,.228,'oak')
    # Compass rose in colored marble inlaid with radial brass lines.
    for i,(r,m) in enumerate([(6.441,'gold'),(6.284,'navy'),(5.862,'copper'),
                              (5.726,'light'),(5.421,'gold'),(5.314,'navy')]):
        cyl(0,14,.017+i*.004,r,.028,m,64)
    def pt(a,r): return (r*cos(a),14+r*sin(a),.063)
    for i in range(32):
        a=tau*i/32
        for s in (-1,1):
            p,q=pt(a+s*pi/32,1.34),pt(a,5.35 if i%4==0 else 3.97 if i%2==0 else 2.311)
            face([(0,14,.056),p,q],'gold' if s<0 else 'linen')
        beam(pt(a,5.972),pt(a,6.249),.032,'gold',4)
    cyl(0,14,.057,.981,.039,'gold',32)
    cyl(0,14,.069,.812,.038,'copper',32)
    with frame(0,14,7.05,.49): _caravel()
    with frame(0,27.384,10): _clock()
    lights.extend([(158,32,11.252,2610),(158,41,4.923,1460),(158,20,4.33,439)])

def _chart_gallery():
    # Above the loggia, the two outer aisles meet at the small upper sashes.
    group('Maritime Guild • Chart gallery')
    z = 8.25
    stairs.gallery(0, 1.46, z, 34.08, 2.08)
    stairs.rail((-14.25, 2.5, z), (14.25, 2.5, z))
    box(0, 2.5, z-.16, 34.08, .16, .15, 'timber')
    box(0, 2.59, z-.12, 34.08, .034, .046, 'gold')
    for side in (-1, 1):
        stairs.flight(15.15*side, 14.5, 0, pi, 1.8, 12, z)
        stairs.rail((16.05*side, 2.5, z), (17*side, 2.5, z))
        for x in (4.97, 9.94, 14.91):
            bar((side*x, .44, z-1.57), (side*x, 2.37, z-.19), .19, .19, 'oak')

def build():
    with frame(158,18):
        _facade()
        _hall()
        _chart_gallery()
