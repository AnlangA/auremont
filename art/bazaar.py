"""The Drapers' Court. A Flemish cloth hall and the outdoor silk exchange."""
from atelier import *
import atelier, garden
import stairs

JADE='#196359'
WINE='#78273d'
INDIGO='#39385c'
SAFFRON='#d79735'
TEAL='#326586'
DYES=(JADE, WINE, INDIGO, SAFFRON, TEAL,'red','sage','linen')


def _rosette(x,y,z,r):
    # A tracery wheel around a gilt shuttle in the guild arms.
    for d,radius,col in ((0,1.12,'light'),(-.044,1.04,'gold'),(-.089,.96,'navy')):
        beam((x,y+d,z),(x,y+d-.075,z),radius*r,col,20)
    for i in range(12):
        a=i*pi/6
        def point(u,v):
            return (x+r*(u*cos(a)-v*sin(a)),z+r*(v*cos(a)+u*sin(a)))
        solid([point(.29,0),point(.61,.133),point(.916,0),point(.61,-.133)],
              y-.189,y-.145,SAFFRON if i%2 else 'red')
        beam((x,y-.196,z),(x+.89*r*cos(a+pi/12),y-.196,z+.89*r*sin(a+pi/12)),
             .023,'gold',4)
    beam((x,y-.162,z),(x,y-.25,z),r*.38,'copper',12)
    ball(x,y-.241,z,.195*r,.116,.195*r,'gold',8)


def _spike(x,y,z,h=2.6):
    box(x,y,z+.20,.536,.58,.41,'light')
    box(x,y,z+.425,.64,.71,.092,'gold')
    cyl(x,y,z+h*.49,.304,h*.69,'slate',6,.036)
    cyl(x,y,z+h*.72,.111,.073,'copper',6)
    ball(x,y,z+h*.86,.114,.114,.166,'gold',6)
    cyl(x,y,z+h*.961,.042,h*.24,'gold',6,.006)


def _gable(x,w,top,h,centre):
    # Crow-stepped outer silhouette with gilt pinnacles and blind lancets.
    n=4
    a=w/(2*n+1)
    for i in range(-n,n+1):
        u=x+a*i
        rise=1.18+h*(1-abs(i)/(n+.36))
        z=top+rise
        box(u,-.043,top+rise/2,a,.82,rise,'stone')
        box(u,-.068,z,a+.09,1.02,.208,'light')
        box(u,-.081,z-.163,a+.047,.945,.074,'shade')
        if i%2==0:
            _spike(u,-.055,z+.09,2.75 if i==0 else 1.75)
        if not centre or abs(i)>=2:
            arch(u,-.457,top+.425,a*.57,rise-.89,.086,'glass',8)
            trim(u,-.483,top+.425,a*.57,rise-.89,.12,.066,'light',8)
            box(u,-.539,top+.425+(rise-.89)*.477,.042,.045,(rise-.89)*.949,'gold')
    if centre:
        _rosette(x,-.52,top+2.56,1.615)
        banner(x,-.576,top+6.274,.902,1.832)
    box(x,-.16,top+.12,w,.855,.208,'gold')


def _ridge(x,w,h):
    # Three separate pitched roofs run back from the ornate front wall.
    for s in (-1,1):
        with frame(x,0):
            bar((0,16,11.66+h),(s*w/2,16,11.66),.274,32.61,'slate')
            for j in range(8):
                bar((0,2+j*4,11.83+h),(s*w/2,2+j*4,11.83),.104,.11,'copper')
    beam((x,-.06,11.74+h),(x,32.22,11.74+h),.182,'copper',8)
    solid([(x-w/2,11.509),(x+w/2,11.509),(x,11.641+h)],31.73,32.24,'stone')
    for y in (6,14,22,30):
        box(x,y,10.96,w,.244,.323,'timber')
        bar((x,y,10.93),(x,y,11.244+h),.18,.19,'oak')
        for s in (-1,1):
            bar((x,y,11.32+h),(x+s*w*.493,y,11.33),.25,.235,'oak')
            bar((x,y,11.02),(x+s*w*.317,y,11.14+h*.369),.161,.223,'timber')


def _lantern_tower():
    # A copper ogee roof at the crossing, supported by an octagonal belfry.
    with frame(0,16):
        cyl(0,0,19.6,2.601,5.04,'stone',8)
        cyl(0,0,22.18,2.85,.41,'light',8)
        cyl(0,0,22.55,2.66,.33,'copper',8)
        for j in range(8):
            with frame(0,0,0,j*pi/4):
                cyl(0,-2.168,24.42,.16,3.814,'light',8,.126)
                cyl(0,-2.168,26.21,.24,.261,'gold',8)
                cyl(0,-2.168,22.82,.28,.291,'gold',8)
                with frame(0,0,0,pi/8):
                    trim(0,-2,22.87,1.343,3.267,.274,.099,'gold',8)
        beam((0,0,26.46),(0,0,24.94),.066,'iron')
        cyl(0,0,24.42,.819,1.237,'gold',12,.42)
        cyl(0,0,23.741,1.08,.269,'gold',12,.827)
        ball(0,0,23.571,.217,.217,.255,'iron')
        prof=((26.13,2.31),(26.58,2.96),(26.78,2.96),(27.24,2.32),
              (28.13,2.02),(29.03,2.11),(29.74,1.83),(30.36,1.24),
              (30.98,.56),(31.8,.29),(32.81,.074))
        for j,((za,ra),(zb,rb)) in enumerate(zip(prof,prof[1:])):
            cyl(0,0,(za+zb)/2,ra,zb-za,'gold' if j in (1,5) else 'copper',16,rb)
            for k in range(8):
                a=k*pi/4
                beam((cos(a)*ra,sin(a)*ra,za),(cos(a)*rb,sin(a)*rb,zb),.045,'gold',4)
        ball(0,0,32.81,.287,.287,.336,'gold')
        flag(0,0,33,1.63)


def _walls():
    portal(0,0,0,4.2,5.65,.59,'stone',24,11.66)
    door('ClothHall','The Drapers’ Hall',0,0,0,4.2,5.65,True)
    atelier.roof(0,16,24.5,32.8)
    trim(0,-.386,0,4.2,5.65,.603,.39,'light',16)
    trim(0,-.575,0,5.01,6.059,.36,.14,'gold',16)
    trim(0,.312,0,4.2,5.65,.186,.245,'light',16)
    box(0,16,.001,24,32,.018,'floor')
    box(0,32,5.83,24,.58,11.66,'stone')
    block(0,32,24,.58)
    for s in (-1,1):
        box(s*11.72,16,5.83,.56,31.46,11.66,'stone')
        block(s*11.72,16,.56,31.46)
        with frame(s*12,16,0,s*pi/2):
            for z,d,h,m in ((.37,.339,.74,'rock'),(5.3,.33,.23,'shade'),
                            (5.524,.47,.157,'light'),(11.34,.5,.68,'light')):
                box(0,0,z,32,d,h,m)
            for j in range(8):
                a=-14+j*4
                window(a,0,1.26,2.21,3.6)
                window(a,0,6.23,2.08,4.6)
                box(a-2,.029,5.77,.536,.737,11.54,'shade')
                box(a-2,.029,11.484,.746,.874,.214,'gold')
                box(a-2,.029,1.77,.934,1.16,3.58,'rock')
                block(a-2,0,.934,1.16)
                with frame(a,.56,0,pi):
                    window(0,0,1.26,2.21,3.6)
                    window(0,0,6.23,2.08,4.6)
            for j in range(-3,4,2):
                banner(j*4,-.39,9.975,1.494,4.62)
        for k in range(3):
            x=s*(4.52+2.97*k)
            window(x,-.295,1.231,1.95,3.764)
            trim(x,-.42,.271,2.364,5.16,.341,.196,'light',10)
            window(x,-.295,6.743,1.665,4.067)
            box(x,-.4,6.23,2.36,.363,.197,'gold')
            with frame(x,.3,0,pi):
                window(0,0,1.2,1.937,3.796)
        for x in (3.,6.04,9.01,11.815):
            u=x*s
            box(u,-.369,5.813,.481,.625,11.624,'light')
            block(u,-.38,.49,.65)
            for z,m,w,h in ((.515,'rock',.723,1.04),(4.294,'gold',.581,.165),
                            (5.731,'shade',.747,.361),(10.961,'gold',.651,.152)):
                box(u,-.429,z,w,.716,h,m)
        for z,d,h,m in ((.33,.82,.66,'rock'),(5.864,.86,.26,'shade'),(6.062,.95,.21,'light')):
            box(s*7.478,-.271,z,9.115,d,h,m)
        banner(s*6.061,-.853,10.779,1.13,4.04)
        for u in (3.051,9.026):
            beam((u*s,-.563,3.96),(u*s,-1.38,3.96),.057,'iron')
            lantern(u*s,-1.32,3.65)
    _rosette(0,-.493,8.86,1.859)
    box(0,-.31,11.43,24.5,.81,.497,'light')
    for x,w,h in [(-8.31,7.36,5.49),(8.31,7.36,5.49),(0,9.26,7.14)]:
        _gable(x,w,11.66,h,x==0)
        _ridge(x,w,h)
    for x in (-9,-6,-3,0,3,6,9):
        trim(x,31.668,1.344,1.89,5.45,.18,.16,'light')
        with frame(x,32.294,0,pi):
            window(0,0,1.344,1.89,5.45)
        box(x,32.499,8.65,2.121,.485,.285,'light')
        banner(x,32.599,11.01,1.223,3.034)
    _lantern_tower()


def _arras(w,h,dye,band):
    # Pleated woven hanging, top at the local origin; use only visible fabric faces.
    beam((-w*.619,0,.06),(w*.619,0,.06),.045,'gold',6)
    def pt(t,u,p=0):
        return (w*(t-.5),.066*w*sin(t*8*pi)/2-p,-h*u+.054*sin(t*7*pi)*u)
    for i in range(16):
        l=i/16
        r=(i+1)/16
        for a,b,col in ((0,.04,'gold'),(.04,.12,band),(.12,.84,dye),(.84,.887,'gold'),
                        (.887,.944,band),(.944,1,dye if i%2 else 'gold')):
            face((pt(l,a),pt(l,b),pt(r,b),pt(r,a)),col)
        if i%2:
            bar(pt(l,.94),pt(l,1.042),.031,.033,'gold')
        if i in (1,14):
            face((pt(l,.12,.008),pt(l,.84,.008),pt(r,.84,.008),pt(r,.12,.008)),'gold')
    for low,scale in ((.32,.148),(.631,.148)):
        for i in range(4,12):
            l=i/16
            r=(i+1)/16
            a=scale*(1-abs(l-.5)*4)
            b=scale*(1-abs(r-.5)*4)
            for m,k,c in ((.3,1,'gold'),(0,.3,band)):
                if i in (4,11) and m==0:continue
                for sign in (-1,1):
                    p=[pt(l,low+a*m*sign,.012),pt(l,low+a*k*sign,.012),
                       pt(r,low+b*k*sign,.012),pt(r,low+b*m*sign,.012)]
                    if a==0: p.pop(0)
                    if b==0: p.pop()
                    face(p,c)


def _loom(dye,trim_color):
    # Four-post foot loom with a treadle frame, warp, heddles and unwound cloth.
    for x in (-1.28,1.28):
        for y in (-.74,.74):
            box(x,y,1.314,.148,.15,2.637,'timber')
            box(x,y,2.411,.191,.182,.084,'gold')
        box(x,0,.36,.167,1.848,.237,'oak')
        box(x,0,2.357,.164,1.844,.198,'oak')
        bar((x,-.742,.511),(x,.716,2.344),.121,.126,'oak')
        box(x,-1.416,.269,.126,.445,.531,'timber')
    for y,z in ((-.807,1.191),(.785,1.483)):
        beam((-1.502,y,z),(1.502,y,z),.187,'oak',10)
        beam((-1.116,y,z),(1.116,y,z),.195,dye,12)
    for i in range(23):
        x=(i-11)*.092
        beam((x,.786,1.642),(x,.024,1.502),.012,'linen',3)
    for x in (-1.175,1.175):
        box(x,.013,1.78,.114,.106,1.473,'oak')
    for z in (1.415,1.97,2.441,.362): box(0,0,z,2.625,.1,.103,'timber')
    for i in range(16):
        x=(i-7.5)*.13
        box(x,-.012,1.65,.022,.031,.524,'iron')
    for x in (-.21,.21):
        bar((x,-.25,.36),(x,-1.034,.08),.166,.055,'oak')
    box(0,-1.42,.541,2.766,.439,.146,'oak')
    bar((-1.109,-.809,1.391),(-1.109,0,1.516),.061,.031,'gold')
    face([(-1.11,-.807,1.39),(1.11,-.807,1.39),(1.11,0,1.516),(-1.11,0,1.516)],dye)
    with frame(0,-.997,1.24):
        _arras(2.126,.588,dye,trim_color)
    block(0,-.382,2.85,2.565)


def _bolts(n,shift=0):
    for i in range(n):
        x=.354*(i-(n-1)/2)
        y=.065*sin(2.17*i)
        beam((x,y-.459,0),(x,y+.429,0),.169,DYES[(i+shift)%8],9)
        beam((x,y-.503,0),(x,y-.458,0),.065,'oak',7)
        beam((x,y+.066,0),(x,y+.126,0),.173,'gold',10)


def _loomroom():
    # Central nave and side aisles divided by late Gothic pier supports.
    for s in (-1,1):
        # The two cloth galleries connect behind the suspended lamps.
        stairs.flight(6.12*s,2.88,0,0,1.46,9.82,5.51)
        stairs.gallery(8.39*s,22.1,5.51,6.08,18.8)
        stairs.rail((6.85*s,12.7,5.51),(11.43*s,12.7,5.51))
        for a,b in ((12.7,24),(26,31.5)):
            stairs.rail((5.35*s,a,5.51),(5.35*s,b,5.51))
        for y in (15,19,23,27,31):
            box(s*8.1,y,5.33,6.98,.25,.27,'timber')
        for y in range(3,32,4):
            x=4.61*s
            block(x,y,1.063,1.062)
            box(x,y,.414,1.052,1.052,.828,'shade')
            for z,r,h,m,t in ((.894,.611,.212,'light',.459),(1.074,.461,.171,'gold',.421),
                         (5.637,.408,8.958,'light',.303),(10.21,.38,.243,'gold',.499),
                         (10.578,.559,.537,'light',.73)):
                cyl(x,y,z,r,h,m,8,t)
            if y%8==3:
                with frame(x,y,8.642,-s*pi/2):
                    with frame(0,-.552): _arras(2.022,4.12,INDIGO,'red')
            for d in (-1,1):
                bar((x,y,8.184),(x,y+d*1.846,10.64),.261,.254,'timber')
        for k,y in enumerate((6.19,12.19,18.19,24.19)):
            with frame((8.89 if k<2 else 8.079)*s,y,0,-s*pi/2):
                _loom(DYES[k+int(s+1)],'navy')
        for k,y in enumerate((7,15,23)):
            with frame(s*10.915,y,9.56,-s*pi/2):
                _arras(2.86,5.97,DYES[k+1],DYES[k+3])
        for k,y in enumerate((5,13,21,29)):
            x=2.54*s
            beam((x,y,10.89),(x,y,4.808),.036,'iron',5)
            lantern(x,y,4.53)
            lights.append((*atelier._world(x,y,4.18),872))
        for x in (5.25,8.792):
            box(s*x,30,1.448,3.46,.989,2.82,'timber')
            block(s*x,30,3.56,1.19)
            for i in range(3):
                box(s*x,29.62,.335+i*.89,3.59,.596,.143,'pine')
                with frame(s*x,29.315,.591+i*.89):
                    _bolts(8,i*2)
    stairs.gallery(0,25,5.51,10.7,2)
    for y in (24,26):
        stairs.rail((-5.35,y,5.51),(5.35,y,5.51))
    box(0,17,.017,4.29,28,.014,'red')
    for x in (-2.06,-1.867,1.867,2.06): box(x,17,.028,.038,28,.013,'gold')
    with frame(0,31.357,9.612): _arras(4.879,7.7,WINE,'navy')
    box(0,30,.433,5.294,.913,.846,'oak')
    block(0,30,5.294,.913)
    box(0,30,.916,5.514,1.127,.139,'timber')
    with frame(0,30,1.182): _bolts(11)


def _stall(t):
    m=DYES[t%6]
    # Striped scalloped canvas, stretched from the high back rail.
    for x in (-2.211,2.211):
        for y,h in ((-1.147,2.317),(1.04,3.475)):
            cyl(x,y,h*.5,.074,h,'oak',7)
            ball(x,y,h,.131,.131,.144,'gold',6)
            block(x,y,.174,.174)
    for i in range(10):
        c='linen' if i%2 else m
        u=(i-5)*.487
        v=u+.487
        for j in range(5):
            def p(x,k): return (x,-1.369+k*.514,2.307+.224*k-.156*sin(pi*k/5))
            face([p(u,j),p(v,j),p(v,j+1),p(u,j+1)],c)
        face([(u,-1.369,2.307),(u,-1.369,2.128),((u+v)/2,-1.369,1.974),
              (v,-1.369,2.128),(v,-1.369,2.307)],c)
    with frame(0,1,3.074):
        _arras(3.972,2.743,m,DYES[(t+1)%5])
    box(0,-.655,.472,4.113,.856,.925,'timber')
    box(0,-.675,.947,4.3,1.082,.09,'oak')
    block(0,-.662,4.193,1.069)
    with frame(0,-.679,1.193): _bolts(10,t)


def _wagon(t):
    # Slatted hand cart with open spoked wheels and a pair of draw shafts.
    box(0,0,.849,1.653,2.137,.214,'oak')
    for s in (-1,1):
        x=s*.776
        for z in (1.036,1.247,1.449):
            box(x,0,z,.078,2.173,.162,'pine')
        for y in (-.913,0,.913): box(x+s*.053,y,1.187,.067,.082,.869,'timber')
        bar((s*.551,-.726,.815),(s*.419,-3.404,1.087),.091,.093,'oak')
        x=s*.974
        beam((s*.797,0,.66),(s*1.123,0,.66),.155,'iron')
        for i in range(12):
            def p(j):return (x,.598*cos(j*pi/6),.66+.598*sin(j*pi/6))
            beam((x,0,.66),p(i),.031,'pine',4)
            beam(p(i),p(i+1),.083,'timber',6)
    for j,y in enumerate((-.506,.474)):
        with frame(0,y,1.132):
            _bolts(4,j+t)
    block(0,0,2.172,2.167)
    block(0,-2.191,1.277,2.401)


def _square():
    # A compass rose in pale stone and the dyers' four woven colors.
    with frame(-22,-12):
        for i,(r,col) in enumerate(((8.417,'shade'),(8.193,'light'),(8.013,'rock'),
                                    (7.683,'paving'),(2.386,'gold'),(2.274,'navy'))):
            cyl(0,0,-.031+.0029*i,r,.062,col,48)
        for i in range(16):
            with frame(0,0,0,i*pi/8):
                d=7.516 if i%2==0 else 6.137
                for s in (-1,1):
                    face([(0,2.326,.014),(.674*s,3.452,.014),(0,d,.014)],
                         'light' if s==1 else 'shade')
                face([(0,.09,.017),(.287,1.006,.017),(0,2.085,.017),(-.287,1.006,.017)],
                     'gold' if i%2 else 'red')
    for s in (-1,1):
        box(s*3.547,0,-.018,.385,88.3,.042,'shade')
        box(s*3.531,0,.005,.109,88.3,.014,'light')
        for j in range(11):
            box(s*3.539,-40+j*8,.013,.51,.51,.018,'shade',pi/4)
            box(s*3.539,-40+j*8,.024,.315,.315,.013,'gold',pi/4)
    for x,y,w,d in ((-22,-35,29,12),(-22,40,27,5.7),(21,-35,26,10.4),(20,36,27,12)):
        box(x,y,-.01,w,d,.024,'grass')
        for s in (-1,1):
            box(x,y+s*d/2,.019,w,.222,.118,'light')
            box(x+s*w/2,y,.019,.216,d,.118,'light')
        box(x,y,.012,3.618,d,.022,'gravel')
        for s in (-1,1):
            box(x+s*2.05,y,.031,.174,d,.081,'shade')
            for z,w1,h,c in ((.156,.716,.273,'shade'),(.518,.652,.521,'hedge')):
                box(x+s*w*.3017,y+.239*d,z,w1+.259*w,.984,h,c)
    # A covered trade street facing the shop row.
    for j,y in enumerate((-21.1,-14.9,0.,6.,20.,26.)):
        with frame(15.87,y,0,pi/2):
            _stall(j)
        for x in (13.667,18.074):
            cyl(x,y,.019,.377,.072,'shade',8)
    for j,x in enumerate((-30,-14)):
        with frame(x,-24.572,0,pi):
            _stall(5-j)
    for x,y,a,t in ((-35.108,-8.241,.296,0),(-8.463,-13.696,-.642,1),(9.553,15.713,.221,3)):
        with frame(x,y,0,a):
            _wagon(t)
    for x,y,scale,kind in ((-30,-36.289,1.18,3),(-12,-36.032,1.11,0),
                           (28,34.11,1.217,1),(13,-36.61,1.12,2)):
        garden.tree(x,y,0,scale,kind)
    for x,y in ((-28,40),(-15,40),(12,34.71),(29,-35.797)):
        garden.bed(x,y,0,5.36,1.63)
    for y in (-28,-8,12,30):
        for x in (-5.577,6.74):
            cyl(x,y,.376,.249,.751,'rock',8,.147)
            cyl(x,y,1.688,.086,2.147,'iron',7,.056)
            cyl(x,y,2.636,.163,.143,'gold',7,.124)
            lantern(x,y,2.97)
            block(x,y,.417,.417)


def build(manor,start):
    group('March • Weavers of the Golden Shuttle')
    with frame(-22,3):
        _walls()
        group('March • Jacquard Gallery')
        _loomroom()
    for i,y in enumerate((-18.,3.,23.)):
        manor(start+i,29.7,y,-pi/2,8.71-.3*i,8.44)
        group('March • Silk exchange')
    _square()
