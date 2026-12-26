"""Summer Court. A pale Loire château, a mirror gallery and the canals of the orangery."""
from atelier import *
import atelier
import garden
import stairs

STAIRWELL = (7.52, 1.675, 2.08, 5.75)


def _square_roof(z, w, d, h, end_w, end_d, m):
    def section(k, a, b):
        return [(a*i/2, b*j/2, k) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    lower,upper=section(z,w,d),section(z+h,end_w,end_d)
    for i,p in enumerate(lower):
        face((lower[i-1],p,upper[i],upper[i-1]),m)
        beam(p,upper[i],.065,'copper',5)
    face(upper,m)


def _pin(x,y,z,s=1):
    cyl(x,y,z+.54*s,.108*s,1.06*s,'gold',8,.036*s)
    ball(x,y,z+.23*s,.152*s,.152*s,.19*s,'gold',8)
    cyl(x,y,z+1.13*s,.088*s,.44*s,'gold',8,0)


def _pediment(x,y,z,w,h):
    with frame(x,y,z):
        solid([(-w*.52,0),(w*.52,0),(0,h)],-.12,.19,'light')
        solid([(-w*.384,.108),(w*.384,.108),(0,h*.808)],-.136,-.122,'shade')
        for s in (-1,1):
            bar((s*w*.566,-.07,-.04),(0,-.07,h+.043),.112,.324,'light')
        box(0,-.019,.002,w*1.165,.432,.121,'light')
        beam((0,-.145,h*.34),(0,-.225,h*.34),h*.168,'gold',12)


def _dormer(x,y,z):
    with frame(x,y,z):
        box(0,1.075,1.083,1.753,2.15,2.212,'stone')
        window(0,0,.19,1.067,1.74)
        for s in (-1,1):
            box(.763*s,-.037,1.131,.194,.237,2.207,'light')
            _pin(.771*s,0,2.21,.53)
        _pediment(0,-.077,2.18,2,.846)
        solid([(-1,2.23),(1,2.23),(0,3.045)],.12,2.39,'slate')
        _pin(0,0,3.032,.82)


def _turret(x,y,tall):
    with frame(x,y):
        h=19.7 if tall else 16.8
        cyl(0,0,h/2-.011,3.23,h+.03,'stone',16)
        block(0,0,5.99,5.99)
        for k,r,t,m in ((.42,3.39,.87,'rock'),(1,3.44,.23,'light'),(6.82,3.31,.22,'shade'),
                        (7,3.37,.16,'light'),(12.7,3.34,.27,'light'),(h-.7,3.42,.19,'shade'),
                        (h-.29,3.57,.17,'light'),(h-.047,3.67,.34,'timber')):
            cyl(0,0,k,r,t,m,16)
        for j in range(8):
            with frame(0,0,0,j*pi/4+pi/16):
                for z,b in ((1.58,3.95),(7.63,3.85),(13.31,h-14.76)):
                    window(0,-3.161,z,1.01,b)
                box(0,-3.362,h-.636,.315,.483,.48,'light')
        # The canopy changes pitch twice before the high narrow lantern.
        profile=((0,3.94),(.56,3.38),(1.19,3.025),(6.45,1.27),(6.65,1.34),
                 (6.94,1.207),(8.99,.62),(9.38,.48),(9.49,.63),(9.67,.64))
        f=1.18 if tall else 1
        for j,((a,r),(b,t)) in enumerate(zip(profile,profile[1:])):
            cyl(0,0,h+f*(a+b)/2,r,(b-a)*f,'slate' if j in (0,1,2,5,6) else 'gold',16,t)
        for i in range(8):
            with frame(0,0,h,i*pi/4):
                for j in (0,1,2,5,6):
                    a,r=profile[j]
                    b,t=profile[j+1]
                    beam((0,-r,a*f),(0,-t,b*f),.032,'copper',4)
                if i%2==0:
                    box(0,-2.694,1.08,1.04,1.04,1.82,'light')
                    arch(0,-3.231,.426,.61,1.293,.064,'glass')
                    _pediment(0,-3.182,1.985,1.19,.586)
        c=h+9.67*f
        lantern_glazing(c+.45,.437,.934)
        for i in range(8):
            a=tau*i/8
            cyl(.531*cos(a),.531*sin(a),c+.449,.062,.969,'light',6)
        cyl(0,0,c+.975,.72,.182,'gold',12)
        cyl(0,0,c+1.63,.782,1.21,'copper',12,.1)
        _pin(0,0,c+2.082,1.21)
        if tall: flag(0,0,c+3.09,.9)


def _lantern_tower():
    # A dormered square lantern with a bulbous ribbed lead roof and open upper belvedere.
    with frame(0,-2.93):
        box(0,0,18.66,8.16,8.16,7.31,'stone')
        for z,r,t,m in ((20.8,8.38,.32,'shade'),(21.05,8.58,.2,'light'),(22.19,8.87,.36,'light')):
            box(0,0,z,r,r,t,m)
        for j in range(4):
            with frame(0,0,0,j*pi/2):
                for x in (-2.44,0,2.44): window(x,-4.08,17.08,1.342,3.44)
                for i in range(-5,6):
                    box(i*.746,-4.21,21.69,.297,.454,.51,'light')
                _pin(4.04,-4.1,22.28,1.58)
        for a,b,c,d,m in [(22.3,9.55,22.78,8.77,'copper'),(22.78,8.77,25.15,8.12,'slate'),
                           (25.15,8.12,27.25,6.88,'slate'),(27.25,6.88,28.78,4.97,'slate'),
                           (28.78,4.97,29.45,3.08,'slate'),(29.45,3.43,29.92,3.52,'copper')]:
            _square_roof(a,b,b,c-a,d,d,m)
        for j in range(4):
            with frame(0,0,0,j*pi/2):
                _dormer(0,-4.46,22.5)
                for x in (-1.475,0,1.475):
                    cyl(x,-1.43,31.09,.131,2.41,'light',8,.106)
                    cyl(x,-1.43,32.19,.205,.163,'gold',8)
        box(0,0,32.41,3.59,3.59,.309,'light')
        _square_roof(32.55,4.08,4.08,1.61,1.57,1.57,'blue')
        _square_roof(34.16,1.57,1.57,2.42,.225,.225,'copper')
        _pin(0,0,36.45,1.39)
        flag(0,0,37.34,1.42)


def _chateau():
    group('March • Summer Court')
    portal(0,-8.5,0,3.6,5.35,.558,'stone',24,14.22)
    for x in (-11.742,11.742):
        box(x,0,7.1,.516,16.572,14.25,'stone')
        block(x,0,.516,16.572)
    box(0,8.5,7.1,24,.558,14.25,'stone')
    block(0,8.5,24,.558)
    door('SummerCourt','Summer Court',0,-8.5,0,3.6,5.35,True)
    trim(0,-8.855,0,3.6,5.35,.45,.39,'light',16)
    trim(0,-9.072,0,3.65,5.38,.07,.101,'gold',16)
    for y in (-8.779,8.779):
        with frame(0,y,0,0 if y<0 else pi):
            for x in (-7.367,-4.537,4.537,7.367):
                window(x,0,1.233,1.56,4.21)
                window(x,0,8.12,1.56,4.07)
                _pediment(x,-.21,12.44,2,.746)
            for s in (-1,1):
                box(s*6.59,-.068,.369,9.016,.29,.736,'shade')
                box(s*6.59,-.081,.804,9.006,.39,.146,'light')
                for x in (3.02,5.93,8.76):
                    box(s*x,-.108,6.91,.342,.29,13.781,'light')
                banner(s*5.92,-.336,6.112,.934,3.479)
    for s in (-1,1):
        with frame(12*s,0,0,s*pi/2):
            for x in (-3.131,0,3.131):
                for z in (1.36,8.03): window(x,0,z,1.56,4.14)
                _pediment(x,-.083,12.38,1.98,.752)
    for z,r,t,m in ((6.776,.63,.29,'shade'),(7.12,1.04,.292,'light'),(13.54,.83,.263,'shade'),
                    (13.89,1.21,.486,'light'),(14.19,1.57,.18,'timber')):
        if z<8:
            stairs.slab(0,0,z+t/2,24+r,17.56+r,*STAIRWELL,m,t)
        else:
            box(0,0,z,24+r,17.56+r,t,m)
    # Central balcony above the porte-cochère.
    for s in (-1,1):
        for y in (-9.38,-10.97):
            x=2.844*s
            cyl(x,y,3.464,.29,5.627,'light',12,.236)
            for z,h,r,m in ((.446,.915,.484,'stone'),(.936,.156,.391,'gold'),
                            (5.938,.159,.314,'gold'),(6.222,.421,.398,'light')):
                cyl(x,y,z,r,h,m,10)
            block(x,y,.882,.882)
        lantern(s*2.332,-9.17,2.83)
        banner(s*3.525,-9.028,11.984,1.04,4.489)
    box(0,-9.908,6.57,7.41,3.65,.496,'shade')
    box(0,-9.974,6.873,7.698,3.793,.17,'light')
    for j in range(-8,9):
        cyl(j*.421,-11.628,7.433,.109,.95,'light',8,.069)
    box(0,-11.629,7.983,7.403,.493,.183,'light')
    for s in (-1,1):
        box(s*3.49,-10.204,7.983,.477,2.864,.183,'light')
        for j in range(6):
            cyl(s*3.49,-11.581+.498*j,7.42,.113,.97,'light',8,.07)
    window(0,-8.779,7.29,4.134,4.86)
    _pediment(0,-8.91,12.683,7.179,2.416)
    with frame(0,8.779,0,pi):
        # A high transom lights the gallery above the fireplace.
        window(0,0,3.96,2.78,2.07)
        window(0,0,7.97,4.03,4.77)
    _square_roof(14.28,25.771,19.381,5.01,22.617,13.38,'slate')
    box(0,0,19.344,22.91,13.77,.2,'copper')
    _square_roof(19.439,22.914,13.77,2.76,15.108,.599,'blue')
    box(0,0,22.201,15.3,.682,.191,'copper')
    for s in (-1,1):
        with frame(0,0,0,0 if s>0 else pi):
            for x in (-7.58,-4.651,4.651,7.58):
                _dormer(x,-9.393,14.443)
        for y in (-2,2):
            with frame(s*12.7,y,0,s*pi/2): _dormer(0,0,14.39)
        for y in (-3.3,3.3):
            box(8.362*s,y,21.63,1.258,1.432,6.37,'stone')
            for z in (22.61,24.38,24.872): box(8.362*s,y,z,1.523,1.714,.223,'light')
            for t in (-1,1): cyl(8.362*s,y+t*.39,25.34,.302,.783,'tile',8,.233)
    group('March • Belvedere')
    _lantern_tower()
    for s in (-1,1):
        for t in (-1,1): _turret(11.382*s,7.79*t,t>0)


def _pendant(x,y):
    with frame(x,y):
        beam((0,0,6.52),(0,0,4.27),.062,'gold')
        for r,z in ((.94,4.592),(.594,5.032)):
            def p(i,k):
                return r*sin(i*pi/4),r*cos(i*pi/4),k
            for i in range(8):
                a,b=p(i,z),p(i+1,z)
                beam(a,b,.036,'gold',4)
                beam(a,(0,0,5.749),.027,'gold',4)
                cyl(a[0],a[1],z+.141,.067,.278,'glow',5)
                ball(a[0],a[1],z-.12,.078,.078,.176,'linen',5)
        ball(0,0,4.288,.24,.24,.293,'gold')


def _gallery():
    group('March • Salon des miroirs')
    atelier.roof(0,0,24.2,17.59)
    # The gilded cornice doubles as the upper salon floor.
    stairs.well(STAIRWELL, 7.266, 10.5, 'marble')
    with frame(0,0,7.266):
        box(0,0,.014,9.44,11.38,.027,'navy')
        for s in (-1,1):
            box(4.52*s,0,.032,.056,11.13,.015,'gold')
            box(0,5.47*s,.032,9.13,.056,.015,'gold')
            with frame(0,s*3.45,-.52):
                _pendant(0,0)
                lights.append((*atelier._world(0,0,4.088),1060))
        cyl(0,0,.034,2.57,.021,'gold',32)
        cyl(0,0,.048,2.45,.019,'red',32)
        for k in range(8):
            with frame(0,0,0,k*pi/4):
                face([(0,0,.06),(-.38,.79,.06),(0,2.29,.06),(.38,.79,.06)],'gold')
    box(0,0,.001,23.39,16.67,.037,'floor')
    # Inlaid dance floor. Eight-pointed star of polished brass at the centre.
    box(0,0,.023,13.11,9.322,.01,'oak')
    for s in (-1,1):
        box(s*6.469,0,.03,.081,9.27,.013,'gold')
        box(0,s*4.572,.03,12.99,.084,.013,'gold')
    for j in range(8):
        with frame(0,0,0,j*pi/4):
            for s in (-1,1):
                face([(0,0,.038),(s*.636,1.55,.038),(0,4.036 if j%2==0 else 3.32,.038)],
                     'gold' if s==1 else 'pine')
    cyl(0,0,.039,1.355,.009,'navy',32)
    cyl(0,0,.044,1.269,.007,'gold',32)
    cyl(0,0,.049,1.096,.006,'tile',32)
    for x in (-10,-5,0,5,10):
        box(x,0,6.414,.373,16.43,.639,'timber')
        box(x,0,6.069,.31,16.41,.052,'gold')
    for y in (-6.55,-2.46,2.46,6.55):
        stairs.slab(0,y,6.5855,23.018,.246,*STAIRWELL,'oak',.369)
    for x in (-5,0,5):
        _pendant(x,0)
        lights.append((*atelier._world(x,0,4.088),1060))
    for s in (-1,1):
        with frame(0,s*8.221,0,pi if s==-1 else 0):
            for x in (-7.367,-4.537,4.537,7.367):
                trim(x,-.067,1.233,1.56,4.21,.168,.153,'gold')
                box(x,-.11,1.17,2.06,.32,.126,'oak')
            # Place the mirrors on the piers between daylight openings.
            for x in (-9.81,-2.91,2.91,9.81):
                w=2.52 if abs(x)>8 else .89
                box(x,-.038,3.281,w+.61,.146,6.427,'plaster')
                arch(x,-.125,1.135,w,4.142,.041,'#8bb8c4',9)
                trim(x,-.162,1.135,w,4.142,.082,.151,'gold',9)
                box(x,-.13,.846,w+.38,.158,.27,'oak')
                box(x,-.17,3.189,.068,.054,4.11,'gold')
                box(x,-.169,4.023,w,.046,.072,'gold')
                _pediment(x,-.147,5.425,w+.24,.744)
                for t in (-1,1):
                    column=x+t*(w/2+.262)
                    cyl(column,-.185,3.375,.104,5.936,'light',8)
                    cyl(column,-.185,5.852,.127,.167,'gold',8)
            if s==1:
                # Portoro chimneypiece with a gilt sun on the mantel.
                box(0,-.352,1.806,3.877,.712,3.588,'shade')
                box(0,-.426,3.451,4.168,.983,.37,'light')
                box(0,-.568,3.224,3.986,.622,.123,'gold')
                arch(0,-.734,.131,2.925,2.857,.193,'iron')
                trim(0,-.737,.131,2.925,2.857,.221,.207,'light')
                for j in range(9):
                    cyl((j-4)*.248,-.962,.474,.19,.725+.238*sin(j*1.78),'glow',6,0)
                box(0,-.938,.238,3.128,.37,.212,'iron')
                block(0,-.561,4.192,1.12)
                beam((0,-.913,3.413),(0,-.972,3.413),.392,'gold',24)
                beam((0,-.972,3.413),(0,-1.004,3.413),.306,'navy',24)
                for i in range(8):
                    a=i*pi/4
                    bar((0,-1.03,3.413),(.262*cos(a),-1.03,3.413+.262*sin(a)),.042,.056,'gold')
                lights.append((*atelier._world(0,-1.4,1.317),192))
        with frame(s*11.484,0,0,-s*pi/2):
            for x in (-3.131,0,3.131):
                trim(x,-.064,1.36,1.56,4.14,.17,.159,'gold')
                box(x,-.11,1.3,2.06,.32,.12,'oak')
            for x in (-5.94,5.94):
                box(x,-.096,3.341,2.94,.224,6.41,'plaster')
                arch(x,-.223,.983,2.179,4.466,.081,'#a5b9cb')
                trim(x,-.237,.983,2.179,4.466,.16,.166,'gold')
                for t in (-1,1):
                    box(x+t*1.237,-.366,3.117,.298,.351,5.467,'red')
                    box(x+t*1.233,-.411,2.772,.322,.388,.168,'gold')
            # Daybed, bolster cushions, tables and two matching candelabra.
            box(0,-1.202,.418,4.762,1.514,.275,'oak')
            box(0,-1.232,.693,4.726,1.483,.364,'red')
            box(0,-.618,1.18,4.947,.304,1.44,'oak')
            box(0,-.791,1.26,4.534,.312,1.152,'red')
            block(0,-1.238,4.886,1.574)
            for k in (-1,1):
                beam((k*2.09,-.812,1.109),(k*2.09,-1.954,1.109),.251,'red',10)
                box(2.329*k,-1.214,.669,.223,1.497,.921,'oak')
                for y in (-1.832,-.609):
                    cyl(2.31*k,y,.319,.129,.609,'gold',8)
                with frame(3.556*k,-1.781):
                    block(0,0,1.5,1.5)
                    cyl(0,0,.513,.298,.832,'oak',10,.138)
                    cyl(0,0,.112,.567,.184,'gold',10,.392)
                    cyl(0,0,.969,.844,.168,'oak',16)
                    for i in (-1,0,1):
                        cyl(i*.246,0,1.422,.061,.751,'gold',6)
                        cyl(i*.246,0,1.903,.063,.293,'glow',6)


def _knot(x,y,flower):
    with frame(x,y):
        # The quarter circles on adjacent beds interlace around a single urn.
        box(0,0,.017,12.16,13.018,.039,'grass')
        block(0,0,11.968,12.913)
        for s in (-1,1):
            box(5.766*s,0,.333,.458,12.723,.586,'hedge')
            box(0,s*6.161,.338,11.534,.446,.577,'hedge')
            for t in (-1,1):
                cyl(5.717*s,6.129*t,.839,.406,1.629,'hedge',8,.077)
        for j in range(4):
            with frame(0,0,0,j*pi/2):
                for s in (-1,1):
                    box(s*2.038,2.038,.242,4.799,.406,.456,'hedge',-s*pi/4)
                # Stucco backing under a curved row of flowering boxwood.
                for i in range(11):
                    a=pi*i/11
                    b=pi*(i+1)/11
                    def p(t): return (1.944*cos(t),2.664+1.999*sin(t),.414)
                    u,v=p(a),p(b)
                    box((u[0]+v[0])/2,(u[1]+v[1])/2,.344,dist(u,v)+.073,.485,.623,'hedge',
                        atan2(v[1]-u[1],v[0]-u[0]))
                    for f in (0,.27,.63):
                        px,py,_=p(a+(b-a)*f)
                        face([(px-.149,py-.041,.578),(px+.147,py-.01,.578),
                              (px+.109,py+.017,.899),(px-.173,py+.012,.922)],'#df6175')
                    if i%2==0: ball(u[0],u[1],.778,.113,.118,.088,flower,5)
                ball(0,2.911,.657,1.147,1.179,.612,'leaf',8)
        cyl(0,0,.522,.739,.987,'stone',12,.561)
        cyl(0,0,1.069,.784,.176,'light',12)
        cyl(0,0,1.539,.283,.813,'copper',12,.79)
        cyl(0,0,1.949,.841,.111,'gold',12)
        ball(0,0,2.123,.616,.628,.388,'hedge',9)


def _allee():
    group('March • The sun garden')
    box(22,-14,-.035,37.581,60.71,.063,'gravel')
    box(22,-13,-.024,5.72,61.62,.051,'paving')
    for s in (-1,1):
        for y in (-34,-16,2): _knot(22+s*9.687,y,'flower' if y!=-16 else 'linen')
        box(22+s*2.774,-14,.023,.162,60.834,.041,'shade')
        for y in (-25,-7,11):
            x=22+s*4.818
            cyl(x,y,.29,.724,.587,'light',8,.548)
            garden.tree(x,y,.47,1.173,2)
            block(x,y,1.42,1.42)
        for y in (-42,10):
            x=22+s*14.082
            box(x,y,.667,.796,.771,1.35,'stone')
            block(x,y,.796,.771)
            cyl(x,y,1.452,.492,.268,'light',8)
            cyl(x,y,2.096,.107,1.175,'iron',8)
            lantern(x,y,2.89)
    group('March • The grand canal')
    for y in (-16,16):
        with frame(-15,y):
            box(0,0,.025,12,20,.072,'rock')
            box(0,0,.057,11.47,19.48,.089,'water')
            block(0,0,12.17,20.08)
            for s in (-1,1):
                box(s*5.92,0,.196,.548,20.345,.393,'light')
                box(0,s*9.926,.192,11.664,.543,.391,'light')
                for t in (-1,1):
                    cyl(5.837*s,9.828*t,.515,.472,1.026,'shade',8,.336)
                    ball(5.837*s,9.828*t,1.28,.272,.272,.281,'gold',8)
            for k in (-1,1):
                with frame(0,4.515*k):
                    cyl(0,0,.361,1.52,.699,'stone',14,1.11)
                    cyl(0,0,1.25,.51,1.1,'light',12,.218)
                    cyl(0,0,2.012,.292,.432,'gold',12,1.512)
                    cyl(0,0,2.247,1.511,.158,'copper',12)
                    cyl(0,0,2.413,.324,.227,'light',10)
                    for j in range(8):
                        with frame(0,0,0,j*pi/4):
                            arc=[(r*.39,0,2.427+.599*r-.156*r*r) for r in range(7)]
                            for p,q in zip(arc,arc[1:]): beam(p,q,.041,'water',4)
    for s in (-1,1):
        garden.tree(-33,s*14.13,0,1.482,0 if s>0 else 1)
        for x in (-20,-10):
            with frame(x,36.426*s):
                box(0,0,.241,6.289,9.878,.49,'hedge')
                box(0,0,.485,5.844,9.422,.192,'leaf')
                block(0,0,6.273,9.873)
                for t in (-1,1):
                    for i in range(-3,4):
                        ball(2.322*t,1.249*i,.683,.388,.404,.351,'flower' if i%2==0 else 'linen',6)
                cyl(0,0,1.48,1.415,2.047,'hedge',10,.66)
                ball(0,0,2.726,1.013,.992,.946,'leaf',8)
    for x in (-24,-5):
        for y in (-31,-3,3,31):
            cyl(x,y,.262,.315,.511,'stone',8,.263)
            cyl(x,y,1.474,.108,1.919,'iron',6,.074)
            lantern(x,y,2.66)
            block(x,y,.498,.498)


def build(manor,start):
    group('March • Summer Court')
    with frame(22,25):
        _chateau()
        _gallery()
    _allee()
    for j,y in enumerate((-29,0,29)):
        manor(start+j,-29.2,y,pi/2,7.535,8.128)
        group('March • Summer cottages')
