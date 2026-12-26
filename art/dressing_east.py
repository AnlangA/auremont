"""Interior fittings for the seven guilds and northern halls.

All dimensions are authored in the local frames of the original halls. Furniture
additions sit on existing worktops and altar slabs. The ornaments on the walls
and ceiling leave the full previous walking space open.
"""
from atelier import *
from marches import NEIGHBOURHOODS

BRASS = '#af8147'
GARNET = '#681926'
CELADON = '#51857a'
WAX = '#d5b688'
SILVER = '#b9c5c6'
PARCHMENT = '#e0c99e'
BROWN = '#713923'


def _turn(x, y, z, profile, n=10):
    """A turned body with a continuous silhouette and material at every course."""
    previous = None
    for h,r,mat in profile:
        ring=[(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z+h) for i in range(n)]
        if previous is None: face(ring[::-1],mat)
        else:
            for i in range(n):
                face((previous[i-1],previous[i],ring[i],ring[i-1]),mat)
        previous=ring
    face(previous,mat)


def _rose(x,y,z,r,mat='gold',back='navy',n=16):
    # Fine parquet wind rose with alternate cardinal points.
    cyl(x,y,z+.002,r,.004,mat,48)
    cyl(x,y,z+.006,r*.964,.004,back,48)
    cyl(x,y,z+.01,r*.892,.004,mat,48)
    cyl(x,y,z+.014,r*.872,.004,'timber',48)
    for j in range(n):
        with frame(x,y,z+.017,j*tau/n):
            for s,finish in ((1,mat),(-1,'pine')):
                face([(0,0,0),(s*r*.104,r*.341,0),(0,r*(.92 if j%2==0 else .68),0)],finish)
            box(0,r*.931,.001,r*.017,r*.051,.01,mat)
    cyl(x,y,z+.024,r*.17,.012,mat,16)
    cyl(x,y,z+.034,r*.105,.012,'copper',16)


def _crystal(x,y,z,height,r,material):
    # A hollow-cut pointed prism beneath a chased brass cap.
    with frame(x,y,z):
        cyl(0,0,-.044,r*.45,.085,'gold',6,r*.25)
        cyl(0,0,-height*.218,r,height*.31,material,6,r*.435)
        cyl(0,0,-height*.395,r*1.04,height*.061,BRASS,6)
        cyl(0,0,-height*.708,.007,height*.57,material,6,r)


def _glass():
    # Three coloured pendant tiers for the existing chandeliers.
    jewel=('copper',CELADON,GARNET,'glass','glow','gold')
    for y in (-6.1,1.03):
        for j in range(10):
            a=j*tau/10
            h=6.21
            x=1.65*cos(a)
            v=y+1.65*sin(a)
            u=1.65*cos(a+tau/10)
            w=y+1.65*sin(a+tau/10)
            beam((x,v,h),(u,w,h),.037,BRASS,6)
            for side in (-1,1):
                t=.5+side*.17
                _crystal(x+(u-x)*t,v+(w-v)*t,h,.742 if side==1 else .544,.078,jewel[(j+side)%6])
                beam((x*t,y+(v-y)*t,h-.468*(1-t)),(x*t,y+(v-y)*t,h-.92),.013,'iron',4)
                _crystal(x*.33,y+(v-y)*.33,h-.919,.622,.071,jewel[(j+1)%6])
            _crystal(x*.67,y+(v-y)*.67,h-.919,.935,.109,jewel[(j+3)%6])
        _turn(0,y,4.53,[(0,.01,BRASS),(.33,.265,'glow'),(.66,.366,'copper'),
                         (.83,.306,'glass'),(.97,.143,'glass'),(1.25,.059,'gold')],12)
    # Iron shears, coloured glass canes and frit samples on the marver tables.
    for side in (-1,1):
        for x,y,offset in ((6.24,-1.69,2.08),(7.32,-6.241,2.75)):
            with frame(x*side+offset,y,1.015):
                box(0,0,.044,.92,1.113,.088,'basalt')
                for i in range(7):
                    u=(i-3)*.105
                    beam((u,-.529,.137),(u,.39+.09*cos(i),.137),.043,jewel[i%6],7)
                for u in (-.294,.288): box(0,u,.192,.916,.062,.042,BRASS)
            for j,m in enumerate((GARNET,CELADON,'copper','glass')):
                with frame(x*side+(j-1.5)*.638,y-.51,1.017):
                    _turn(0,0,0,[(0,.128,'shade'),(.077,.166,'light'),(.124,.178,BRASS),
                                  (.123,.147,'gold'),(.103,.143,m)],8)
                    for a in range(5):
                        cyl(.091*cos(1.26*a),.091*sin(1.26*a),.146,.052,.092+.038*cos(a),m,5,.024)
    # Brass rings and curved expansion bands reinforcing three kiln chimneys.
    for x,y in ((-6.44,6.783),(6.44,6.783),(0,7.83)):
        for z in (5.59,6.22,8.99):
            cyl(x,y,z,1.061,.118,'iron',14)
            cyl(x,y,z+.071,1.067,.031,BRASS,14)
        for i in range(9):
            a=pi+i*pi/8
            u=x+1.037*cos(a)
            v=y+1.037*sin(a)
            box(u,v,7.313,.063,.11,3.475,'iron',a)
            for z in (5.59,6.22,8.99):
                ball(x+1.077*cos(a),y+1.077*sin(a),z,.045,.045,.046,BRASS,5)
    _rose(0,-3.08,.034,1.45,'copper','marble',12)
    # The maker's seal: an engraved goblet and twin blowing irons, mounted
    # on each entrance pier above a row of enamel sample medallions.
    for side in (-1,1):
        with frame(7.586*side,-10.645,0,pi):
            box(0,0,5.322,8.732,.221,5.06,'timber')
            box(0,-.136,5.322,8.38,.112,4.78,'navy')
            for s in (-1,1):
                box(0,-.213,5.322+s*2.242,8.19,.078,.072,'gold')
                box(s*4.017,-.213,5.322,.072,.078,4.441,'gold')
                bar((s*1.849,-.256,4.714),(-s*1.864,-.256,6.903),.106,.047,'gold')
                beam((s*1.867,-.329,6.892),(s*2.279,-.329,7.134),.193, 'copper',9,.066)
            solid([(-.843,7.037),(-.636,6.093),(-.264,5.754),
                  (-.056,5.693),(-.056,4.957),(-.731,4.832),(-.793,4.673),
                  (.793,4.673),(.731,4.832),(.056,4.957),(.056,5.693),
                  (.264,5.754),(.636,6.093),(.843,7.037)],-.349,-.274,BRASS)
            solid([(-.758,6.97),(-.562,6.153),(-.223,5.839),(.223,5.839),
                  (.562,6.153),(.758,6.97)],-.375,-.353,CELADON)
            for j in range(-5,6):
                a=j*.686
                beam((a,-.205,3.77),(a,-.277,3.77),.291,'gold',12)
                beam((a,-.276,3.77),(a,-.303,3.77),.214,jewel[(j+5)%6],10)



def _chart(x,y,z,angle):
    # A framed sea chart with bathymetric curves, islands and a wind rose.
    with frame(x,y,z,angle):
        box(0,0,0,6.42,.124,3.714,'timber')
        box(0,-.091,0,6.146,.064,3.488,BRASS)
        box(0,-.128,0,6.004,.035,3.356,PARCHMENT)
        for i in range(-9,10):
            box(i*.31,-.149,0,.009,.004,3.171,'oak')
        for j in range(-5,6):
            box(0,-.154,j*.302,5.83,.004,.009,'oak')
        rng=random.Random(794)
        for x,z,r in ((-2.38,-1.02,.405),(-1.42,.06,.613),(.54,.87,.447),(.83,-.44,.69),(2.36,-.94,.35)):
            points=[]
            for i in range(21):
                a=tau*i/21
                b=r*rng.uniform(.65,1.39)
                points.append((cos(a)*b,sin(a)*b*.885))
            for f,dep,mat in ((1.32,-.157,CELADON),(1.21,-.162,WAX),(1.06,-.166,'oak'),(1,-.169,'sage')):
                for j in range(len(points)):
                    face([(x,dep,z),(x+points[j-1][0]*f,dep,z+points[j-1][1]*f),
                          (x+points[j][0]*f,dep,z+points[j][1]*f)],mat)
            for j in range(3):
                box(x,-.173,z+.052*j,.429-.055*j,.008,.021,'timber')
        for i in range(16):
            a=pi*i/8
            with frame(2.166,-.175,.758):
                u=.613 if i%2==0 else .303
                face([(0,0,0),(u*cos(a),0,u*sin(a)),(.16*cos(a+.26),0,.16*sin(a+.26))],
                     'navy' if i%2==0 else GARNET)
        for x in (-3.065,3.065):
            for h in (-1.738,1.738): ball(x,-.14,h,.083,.047,.083,'gold',8)


def _shipwright():
    _rose(0,8.98,.028,2.38,BRASS,'navy')
    for s in (-1,1):
        _chart(s*7.191,.386,3.655,pi)
        for h in (.345,1.153,6.431,7.212):
            box(s*7.224,.479,h,9.81,.235,.188,'oak')
            box(s*7.224,.624,h+.055,9.81,.044,.042,BRASS)
        # Span of signal flags on a pair of slack forestays in the working loft.
        for x in (-3.91,3.91):
            y0=9+7.614*s
            def pt(t):
                return (x,y0-7.614*s*t,7.381-1.042*sin(t*pi))
            for i in range(18):
                beam(pt(i/18),pt((i+1)/18),.027,WAX,5)
            for j in range(8):
                base=(j+.25)/8
                mat=('navy',GARNET,'linen','copper')[j%4]
                for k,strip in enumerate((mat,'linen' if j%4!=2 else 'red',mat)):
                    v=(base+k*.026)
                    p=pt(v)
                    q=pt(v+.026)
                    face([p,q,(x+.06,q[1],q[2]-.765),(x+.045,p[1],p[2]-.765)],strip)
        # Block-and-tackle sets hanging from the main beams.
        for x in (s*9.69,s*5.87):
            for side in (-1,1):
                y=9+4.47*side
                box(x,y,7.318,4.05,.141,.222,'timber')
                for j in (-1,1):
                    beam((x+j*.21,y,7.31),(x+j*.21,y,4.09),.035,WAX)
                for z in (6.94,4.09):
                    beam((x,y-.117,z),(x,y+.117,z),.228,'pine',12)
                    for k in (-1,1):
                        box(x,y+.133*k,z,.147,.066,.694,'iron')
                        ball(x,y+.173*k,z,.086,.055,.086,BRASS,6)
    for s in (-1,1):
        # Solid bronze fid and handmade dividers on the chart tables.
        for x in (4.03,8.21):
            for y in (4.45,12.8):
                if (int(x)+int(y)+(s>0))%3==0:
                    with frame(s*x+1.023,y-.092,1.052):
                        for t in (-1,1):
                            beam((0,.32,0),(.153*t,-.239,0),.021,'gold',5)
                            beam((.153*t,-.239,0),(.173*t,-.356,0),.02,'iron',5,.002)
                        cyl(0,.32,.029,.053,.075,BRASS,8)
                else:
                    with frame(s*x+.281,y-.432,1.013):
                        beam((0,0,.044),(.435,.071,.044),.068,'oak',8,.018)
                        beam((.435,.071,.044),(.603,.079,.044),.015,'gold',6,.001)
    for k in range(10):
        v=1.66+.343*k
        for t in (-1,1):
            box(t*v,17.475,.732,.287,.167,1.341,'oak')
            box(t*v,17.376,.732,.019,.072,1.22,BRASS)


def _cloth():
    # A long, embroidered stair runner with interlocking heraldic leaves.
    for j in range(23):
        y=3.948+j*1.128
        for s in (-1,1):
            x=s*1.435
            for t in (-1,1):
                face([(x,y-.531,.036),(x+t*.202,y-.056,.036),(x,y+.531,.036),(x+t*.075,y-.06,.036)],'gold')
            face([(x,y-.221,.037),(x+.087,y,.037),(x,y+.221,.037),(x-.087,y,.037)],'navy')
    for s in (-1,1):
        for y in (7,15,23):
            # Pair of yarn spindles, their hooks and backing escutcheon.
            with frame(4.61*s,y,0,-s*pi/2):
                beam((0,-.304,6.398),(0,-.566,6.398),.541,'oak',20)
                beam((0,-.563,6.398),(0,-.587,6.398),.476,BRASS,20)
                for t in (-1,1):
                    bar((-.547*t,-.616,5.712),(.547*t,-.616,7.092),.067,.064,'pine')
                    for i in range(4):
                        beam((-.48*t+i*.078*t,-.623,5.798+i*.096),
                             (-.416*t+i*.078*t,-.623,5.877+i*.096),.126-i*.006,'navy' if t<0 else GARNET,8)
                ball(0,-.677,6.411,.157,.072,.157,'gold',8)
        # Trestle storage cubbies with sample volumes and hanks below each loom shelf.
        for x in (s*5.25,s*8.792):
            for i in range(8):
                u=x-1.401+i*.399
                with frame(u,29.793,2.861):
                    mat=('linen','navy',GARNET,'sage')[i%4]
                    cyl(0,0,.387,.062,.775,'oak',7)
                    cyl(0,0,.074,.159,.093,'pine',9)
                    cyl(0,0,.369,.128,.527-(i%2)*.15,mat,9,.143)
                    for j in (0,1): cyl(0,0,.345+j*.069,.151,.019,BRASS,9)
                    cyl(0,0,.675-(i%2)*.15,.161,.075,'pine',9)
        # Canopy in three deep silk catenaries across four pairs of capitals.
        for y in (5.41,13.41,21.41):
            for j in range(24):
                def p(u,v):
                    return (u*4.445*s,y+v,10.55-1.724*sin(u*pi)+.088*sin(10*pi*u))
                for a,b,m in [(-.691,-.621,'gold'),(-.621,.629,'navy'),(.629,.695,'gold')]:
                    face([p(j/24,a),p((j+1)/24,a),p((j+1)/24,b),p(j/24,b)],m)
            bar((0,y,10.514),(s*4.63,y,10.514),.108,.096,'timber')
            box(s*4.61,y,10.548,.168,5.092,.214,'timber')
            beam((s*2.08,y,10.55),(s*2.08,y,11.68),.031,'iron')


def _abbey():
    # A gilded sunburst monstrance, carved foot, crystal reliquary and finial.
    with frame(0,24.631,1.515):
        _turn(0,0,0,[(0,.401,BRASS),(.121,.407,'gold'),(.174,.247,'gold'),(.492,.125,BRASS),
             (.525,.189,'gold'),(.657,.171,BRASS),(1.107,.073,'gold')],16)
        for i in range(40):
            a=i*tau/40
            u=1.03 if i%2 else .853
            solid([(.409*cos(a-.055),1.402+.409*sin(a-.055)),
                   (u*cos(a),1.402+u*sin(a)),(.409*cos(a+.055),1.402+.409*sin(a+.055))],
                  -.063,.027,'gold' if i%2 else BRASS)
        for y,r,m in ((-.071,.536,BRASS),(-.103,.441,'gold'),(-.141,.328,GARNET),(-.176,.265,'linen')):
            beam((0,y,1.402),(0,y+.049,1.402),r,m,24)
        for i in range(16):
            a=tau*i/16
            ball(.383*cos(a),-.147,1.402+.383*sin(a),.048,.049,.048,'glass' if i%2 else GARNET,6)
        box(0,-.211,1.392,.033,.044,.331,BRASS)
        box(0,-.214,1.447,.228,.048,.041,BRASS)
        # Consecration vessels and linen on either side of the table.
        for s in (-1,1):
            for i in (0,1):
                x=s*(1.048+.526*i)
                _turn(x,-.16,0,[(0,.173,BRASS),(.075,.171,'gold'),(.154,.063,BRASS),(.346,.051,'gold'),
                  (.372,.147,BRASS),(.498,.22,'gold'),(.638,.232,BRASS),(.671,.241,'gold'),
                  (.649,.199,'gold'),(.558,.185,GARNET)],12)
            box(s*1.038,-.92,-.397,.846,.03,.833,'red')
            for j in (-1,1):
                box(s*1.038+.351*j,-.944,-.397,.041,.031,.829,'gold')
            box(s*1.038,-.938,-.296,.391,.034,.061,'gold')
            box(s*1.038,-.941,-.413,.073,.034,.502,'gold')
    for s in (-1,1):
        # Each pew holds its own stack of leather hymnals and a carved end panel.
        for i in range(10):
            y=5.09+i*1.63
            with frame(s*3.86+.595*sin(i*4),y+.069,.581,.186*cos(i*2)):
                for k in range(1+i%2):
                    with frame(-.017*k,.011*k,.087*k,-.154*k):
                        for j in (0,1):
                            box(0,0,.009+.071*j,.296,.372,.017,GARNET if k==0 else 'navy')
                        box(0,0,.044,.281,.353,.055,PARCHMENT)
                        box(-.142,0,.039,.026,.37,.079,'timber')
                        box(0,0,.091,.023,.246,.009,'gold')
                        box(0,.044,.093,.151,.022,.007,'gold')
            with frame(s*2.044,y,.639,-s*pi/2):
                beam((0,.004,0),(0,-.047,0),.244,BRASS,10)
                for j in range(6):
                    a=tau*j/6
                    ball(.124*cos(a),-.062,.124*sin(a),.059,.029,.064,'gold',5)
        for i in range(5):
            with frame(9.83*s,6.93+i*4.24,0,-s*pi/2):
                box(0,.03,5.157,.282,.28,10.28,'light')
                for z in (.582,2.138,6.423,8.535,10.31):
                    box(0,-.071,z,.437,.342,.145,'gold')


def _feast():
    for s in (-1,1):
        # Smoked haunch on a pewter serving platter and fresh fruit.
        for i,y in enumerate((-4.36,-1.416,1.45,4.366)):
            with frame(s*8.812,y,.986):
                _turn(0,0,0,[(0,.165,SILVER),(.049,.19,'iron'),(.117,.293,SILVER),(.148,.289,BRASS),
                             (.141,.26,SILVER),(.075,.205,SILVER)],12)
                if i%2:
                    ball(0,0,.227,.183,.209,.168,BROWN,9)
                    for t in (-1,1):
                        beam((t*.133,.062,.236),(t*.185,.204,.271),.089,BROWN,7,.047)
                        beam((t*.185,.201,.271),(t*.211,.278,.296),.028,PARCHMENT,6)
                        ball(t*.211,.278,.296,.044,.047,.042,'linen',6)
                else:
                    for j in range(8):
                        u=(j+.32)*tau/8
                        x,v=.172*cos(u),.172*sin(u)
                        ball(x,v,.199,.079,.081,.083,(GARNET,'moss',WAX)[j%3],7)
                        beam((x,v,.256),(x+.038,v,.31),.01,'oak',4)
                    ball(0,0,.241,.106,.105,.119,BROWN,7)
        # Bread rounds sliced with a knife and wooden utensils.
        for t in (-1,1):
            for i in range(7):
                x,y=s*8.812+t*.505,(i-3)*1.445
                box(x,y-.319,.979,.264,.048,.028,'timber')
                ball(x-.182*t,y-.319,.986,.084,.062,.026,'oak',6)
                box(x+.084*t,y+.298,.979,.18,.041,.044,BROWN)
                box(x-.114*t,y+.298,.974,.214,.046,.025,SILVER)
                if (i+s*t)%3:
                    ball(x,y,1.061,.15,.115,.088,'pine',8)
                    for j in (-1,0,1): box(x+j*.064,y,1.143-abs(j)*.011,.014,.102,.009,'ochre',.26)
        # Drinking horns hanging above the hearth on hooked copper straps.
        with frame(s*1.671,8.09,4.96):
            for j in range(7):
                def pt(i):
                    return (.39*s*sin(i*.237),-.057,.558-1.193*i/7)
                beam(pt(j),pt(j+1),.236-.033*j, PARCHMENT,10,.237-.033*(j+1))
            for j in (0,1,5):
                p=pt(j)
                cyl(*p,.264-j*.035,.076,'gold',10)
            for k in (-1,1):
                bar((k*.209,0,.534),(0,.656,.697),.038,.047,'copper')
        # Relief panels every second span in the timber ceiling.
        for y in (-4.651,0,4.651):
            for x in (3.051,9.26):
                box(s*x,y,8.228,5.65,3.717,.167,'oak')
                for t in (-1,1):
                    box(s*x+t*2.654,y,8.101,.141,3.526,.112,'timber')
                    box(s*x,y+t*1.667,8.101,5.375,.164,.112,'timber')
                cyl(s*x,y,8.097,.425,.121,'timber',8,.588)
                cyl(s*x,y,8.009,.216,.078,BRASS,8,.328)


def _silk(x):
    # Heavy gathered velvet folds, hand stitched gold cord and tie-backs.
    for side in (-1,1):
        def v(t,j,dep=0):
            u=.351+.296*(.5+.5*cos(tau*t))+.079*t
            off=side*(1.435-u*(j+1)/2)
            pleat=.096*sin(tau*j*1.5-.274*t)
            return (x+off,-.408+pleat-dep,.531+4.877*t+.081*cos(j*3.4)*(1-t))
        for i in range(10):
            for j in range(-5,5):
                face([v(i/10,j/5),v((i+1)/10,j/5),v((i+1)/10,(j+1)/5),v(i/10,(j+1)/5)],
                     'gold' if j==4 else GARNET if j in (-4,-1,2) else 'red')
        for j in range(-5,5):
            face([v(.387,j/5,.02),v(.416,j/5,.02),v(.416,(j+1)/5,.02),v(.387,(j+1)/5,.02)],'gold')
        bar((x+side*1.204,-.54,2.486),(x+side*1.085,-.558,2.199),.023,.026,'gold')
        cyl(x+side*1.085,-.558,2.118,.057,.157,'gold',7,.026)
    beam((x-1.431,-.472,5.446),(x+1.431,-.472,5.446),.059,BRASS,7)


def _salon():
    for s in (-1,1):
        with frame(0,s*8.221,0,pi if s<0 else 0):
            for x in (-6.826,-3.381,3.381,6.826):
                _silk(x)
        for j in (-1,1):
            # Polychrome porcelain and a stem of gilded laurel on the mantelshelf.
            if s>0:
                with frame(1.682*j,7.622,3.638):
                    _turn(0,0,0,[(0,.159,BRASS),(.071,.177,'gold'),(.156,.139,'navy'),(.321,.224,'linen'),
                        (.356,.219,'gold'),(.511,.148,'navy'),(.598,.086,'linen'),(.637,.112,'gold')],14)
                    for i in range(6):
                        x=.207*cos(i*1.234)
                        y=.149*sin(i*1.234)
                        z=1.202+.126*sin(i*2.311)
                        beam((0,0,.632),(x,y,z),.012,'copper',4)
                        for k in (-1,1):
                            beam((x*.648,y*.648,.982),(x+k*.118,y+.013,1.082),.044,BRASS,5,.002)
                        ball(x,y,z,.084,.082,.083,'linen' if i%2==0 else GARNET,6)
        with frame(s*11.484,0,0,-s*pi/2):
            for i in range(-4,5):
                for z in (1.027,1.446):
                    ball(i*.439,-.962,z,.043,.037,.043,'gold',6)
                box(i*.439,-1.987,.589,.037,.082,.159,BRASS)
            for t in (-1,1):
                beam((1.359*t,-1.613,.973),(1.731*t,-1.118,1.448),.293,'navy',12,.325)
                ball(1.636*t,-1.436,1.401,.073,.069,.047,'gold',7)
    # A trellis of gilded diamonds and tulips on the ceiling beams.
    for x in (-7.432,-2.529,2.529,7.432):
        for y in (-4.524,0,4.524):
            # Omit the two coffers spanning the opening into the upper salon.
            if x > 7 and y >= 0:
                continue
            box(x,y,6.552,4.342,3.389,.203,'navy')
            for t in (-1,1):
                box(x+t*2.001,y,6.427,.056,3.199,.058,'gold')
                box(x,y+t*1.571,6.427,4.038,.053,.058,'gold')
            cyl(x,y,6.426,.957,.059,BRASS,16,.991)
            cyl(x,y,6.384,.862,.041,'oak',16)
            for j in range(8):
                a=tau*j/8
                with frame(x,y,6.361,a):
                    face([(0,0,0),(.116,.421,0),(0,.803,0),(-.116,.421,0)],'gold')
            ball(x,y,6.322,.132,.148,.147,'gold',8)
    for s in (-1,1):
        for i in range(-11,12):
            for t in (-1,1):
                face([(i*.541,4.17*s,.034),(i*.541+.262*t,4.29*s,.034),
                      (i*.541+.01,4.41*s,.034),(i*.541-.176*t,4.29*s,.034)],BRASS)


def _arsenal():
    for s in (-1,1):
        # Five fields of military badges, displayed on ironbound wooden panels.
        for j in range(5):
            y=2.52+4.49*j
            with frame(s*9.574,y,4.885,-s*pi/2):
                box(0,0,.121,1.365,.263,5.338,'timber')
                box(0,-.126,.119,1.074,.105,5.175,'oak')
                for h in (-2.19,2.378):
                    box(0,-.204,h,1.391,.157,.182,'iron')
                    for t in (-1,1): ball(t*.452,-.293,h,.05,.029,.05,'gold',6)
                for t in (-1,1):
                    p=(t*.922,-.327,-1.96)
                    q=(-t*.911,-.327,2.13)
                    beam(p,q,.051,'oak',7)
                    beam(q,(-t*1.081,-.327,2.702),.121,SILVER,5,.005)
                    solid([(-t*.69,1.683),(-t*1.317,1.593),(-t*1.529,2),(-t*1.287,2.284),
                           (-t*.884,2.016)],-.376,-.289,'iron')
                for k,(w,m) in enumerate(((1.,BRASS),(.932,'navy' if j%2 else GARNET))):
                    solid([(a*w,b*w) for a,b in ((-.811,.815),(.811,.815),(.762,-.186),
                          (.472,-.786),(0,-1.212),(-.472,-.786),(-.762,-.186))],
                          -.45-k*.045,-.392-k*.046,m)
                for a in range(4):
                    with frame(0,-.508):
                        u=pi*a/2
                        solid([(v*cos(u)-w*sin(u),w*cos(u)+v*sin(u)) for v,w in
                               ((0,0),(.128,.293),(0,.631),(-.128,.293))],-.083,-.026,'gold')
                ball(0,-.616,0,.131,.061,.131,'gold',8)
        # War-table relief mountains and pennanted campaign pieces.
        for k in range(6):
            x=s*(1.431+.134*k)
            y=18.14+.523*sin(k*1.611+s)
            h=.275+.151*sin(k*1.418)
            cyl(x,y,1.151+h/2,.124,h,'shade',6,.007)
            cyl(x,y,1.151+h*.9,.029,h*.194,'light',6,.003)
        for i in range(7):
            x=(i-3)*.38
            y=18.14+s*.944
            cyl(x,y,1.182,.059,.061,BRASS,8)
            cyl(x,y,1.292,.012,.251,'iron',5)
            face([(x,y,1.423),(x,y,1.349),(x+.138,y+.038,1.389)],'navy' if s==1 else GARNET)
    # Small brass medallions woven into the stair runner.
    for i in range(13):
        y=2.976+i*.988
        for s in (-1,1):
            x=1.178*s
            for t in (-1,1):
                face([(x,y-.318,.05),(x+t*.163,y,.05),(x,y+.318,.05)],'gold' if t>0 else BRASS)
    for s in (-1,1):
        for y in (5.735,11.5):
            for k in (-1,1):
                with frame(5*s,y+.785*k,1.054):
                    _turn(0,0,0,[(0,.102,BRASS),(.088,.113,'iron'),(.267,.118,'iron'),(.293,.09,'gold'),
                         (.367,.069,'iron'),(.456,.082,BRASS)],8)
                    for t in (-1,1):
                        x=t*.407
                        box(x,.056,.023,.226,.307,.041,'linen')
                        box(x,.063,.054,.026,.303,.027,'red')


def build():
    places={name:(x,y) for name,x,y in NEIGHBOURHOODS}
    for district,x,y,fn in (
            ('glassworks',22,2,_glass),('shipyard',22,7,_shipwright),
            ('bazaar',-22,3,_cloth),('monastery',-22,2,_abbey),
            ('joust',-22,9,_feast),('palatine',22,25,_salon),('barracks',22,12,_arsenal)):
        group('March • Interior / '+district)
        u,v=places[district]
        with frame(u+x,v+y): fn()
