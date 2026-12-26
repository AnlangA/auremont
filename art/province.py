"""Stone water gates, tree-lined walks and the three outer shore platforms."""
from atelier import *

# The grounds have a uniform datum. Street finish and inlay sit just above the
# -18 mm paving. No steps to negotiate at the viaduct landings.
def _platform(w,d):
    box(0,0,-3.159,w,d,5.886,'rock')
    box(0,0,-.126,w,d,.216,'paving')


def _light(x,y):
    block(x,y,.44,.44)
    cyl(x,y,.268,.258,.578,'shade',8,.193)
    cyl(x,y,1.62,.122,2.27,'iron',7,.06)
    cyl(x,y,.573,.17,.125,'copper',8,.12)
    cyl(x,y,2.706,.178,.143,'gold',8,.105)
    lantern(x,y,3.008)


def _basin(x,y,s):
    """Dressed sandstone buttress and roof lantern, on the water side."""
    block(x,y,1.95,1.95)
    for h,z,r,t,m in [(5.99,-2.65,1.92,1.41,'rock'),(.66,-.76,1.7,1.66,'shade'),
                      (.18,.33,1.51,1.47,'light'),(1.46,1.1,1.12,.87,'stone'),
                      (.295,1.86,.94,1.18,'shade'),(.26,2.086,1.32,1.24,'light'),
                      (.14,2.283,1.06,1,'copper'),(1.675,3.17,.54,.418,'glow'),
                      (.237,4.04,1.04,1.19,'shade'),(.35,4.267,1.31,1.03,'gold'),
                      (.874,4.794,1.33,.63,s),(2.02,6.185,.637,.071,s)]:
        cyl(x,y,z,r,h,m,10,t)
    for i in range(8):
        a=pi*i/4
        cyl(x+.788*cos(a),y+.788*sin(a),3.13,.102,1.73,'iron',6,.075)
    ball(x,y,7.197,.166,.166,.203,'gold',8)
    flag(x,y,7.18,.92)


def _quay(x0,x1,accent):
    """Stacked ashlar, projecting architrave and iron palisade above blind arches."""
    w=x1-x0
    x=(x1+x0)/2
    block(x,.152,w,.635)
    for z,d,h,m in ((-4.189,.905,.67,'rock'),(-.483,.867,.38,'shade'),
                     (-.27,1.057,.178,'stone'),(-.117,1.225,.102,'light'),
                     (.088,.56,.224,'shade'),(.384,.33,.409,'stone'),
                     (.619,.414,.089,'light'),(.97,.177,.124,'iron')):
        box(x,.141,z,w,d,h,m)
    n=max(1,round(w/8.4))
    step=w/n
    for i in range(n):
        q=x0+(i+.5)*step
        r=min((step-1.38)/2,2.931)
        arch(q,-.039,-4.782,2*r,3.64,.098,'shade',8)
        trim(q,-.149,-4.782,2*r,3.64,.286,.208,'stone',8)
        box(q,-.263,-1.065,.453,.211,.55,'light')
        for k in range(5):
            box(q+(k-2)*step/5,.141,.8,.105,.093,.34,'iron')
        # Inset lozenges fill the spaces between the uprights. The two
        # skins catch the sun on either side of the waterfront railing.
        for k in (-1.5,-.5,.5,1.5):
            u=q+k*step/5
            solid([(u-.365,.793),(u,.591),(u+.365,.793),(u,.995)],.116,.163,'iron')
            for plane in (.114,.165):
                face([(u-.203,plane,.793),(u,plane,.669),
                      (u+.203,plane,.793),(u,plane,.917)],'gold')
        # Junctions are set back from gateway apertures.
        if i==0: continue
        u=q-step/2
        cyl(u,-.094,-2.817,.816,4.967,'rock',8,.466)
        box(u,.129,.566,.55,.675,1.194,'stone')
        box(u,.13,1.168,.681,.746,.137,'light')
        if i%3==1:
            cyl(u,.13,1.754,.101,1.097,'iron',7,.064)
            cyl(u,.13,2.26,.176,.122,accent,7,.12)
            cyl(u,.13,2.59,.192,.528,'glow',7,.228)
            cyl(u,.13,3.025,.329,.367,'iron',7,.026)
        else:
            cyl(u,.13,1.312,.171,.186,accent,6,.078)


def _frontage(x,y,a,length,gaps,accent):
    with frame(x,y,0,a):
        end=-length/2
        for c in sorted(gaps):
            _quay(end,c-3.6,accent)
            end=c+3.6
        _quay(end,length/2,accent)
        for c in gaps:
            with frame(c,0):
                _gate(accent)


def _gate(accent):
    """The ramps arrive from -Y. Foundations straddle the road, no threshold."""
    with frame(0,1.43):
        portal(0,0,-.029,7.58,7.158,1.17,'stone',11.42,8.31)
        for s in (-1,1):
            with frame(0,s*.617,0,pi if s>0 else 0):
                trim(0,-.041,.005,7.58,7.158,.268,.485,'shade',18)
                trim(0,-.199,.005,7.72,7.228,.104,.071,'light',18)
                box(0,-.18,7.57,.726,.45,1.076,'light')
                beam((0,-.446,7.761),(0,-.578,7.761),.263,'gold',8)
                for j in (-1,1):
                    u=j*4.881
                    block(u,-.246,1.307,.765)
                    for z,w,h,m in [(.458,1.39,.945,'shade'),(1.03,1.443,.228,'light'),
                                      (6.817,1.274,.234,'shade'),(7.073,1.42,.276,'light'),
                                      (7.272,1.574,.111,'gold')]:
                        box(u,-.186,z,w,.802,h,m)
                    for k in (-1,1):
                        cyl(u+k*.395,-.283,3.903,.272,5.747,'light',8,.198)
                    banner(u,-.55,6.69,.927,2.84)
                    lantern(u,-.647,2.62)
        for z,w,d,h,m in [(8.152,11.971,1.88,.381,'shade'),(8.407,12.31,2.07,.182,'light'),
                          (8.653,11.857,1.507,.33,'stone'),(8.868,12.136,1.71,.18,accent)]:
            box(0,0,z,w,d,h,m)
        solid([(-4.67,8.951),(4.67,8.951),(0,10.97)],-.63,.63,'stone')
        for s in (-1,1):
            bar((s*4.911,0,8.924),(0,0,11.079),.175,1.71,accent)
            beam((0,s*.608,9.763),(0,s*.791,9.763),.523,'copper',12)
            ball(0,s*.812,9.763,.353,.065,.353,'gold',10)
            cyl(4.941*s,0,9.457,.621,1.224,'light',8,.391)
            cyl(4.941*s,0,10.393,.623,.835,accent,8,.047)
            flag(4.941*s,0,10.804,.876)
        roof(0,0,11.58,1.935)


def _rose(accent):
    for i,(r,m) in enumerate(((4.409,'shade'),(4.274,'light'),(4.106,accent),
                               (3.914,'stone'),(3.781,'gravel'),(2.448,'light'))):
        cyl(0,0,-.018+.0028*i,r,.034,m,48)
    for j in range(16):
        with frame(0,0,.024,pi*j/8):
            for s,m in [(-1,'shade'),(1,accent)]:
                face([(0,0,0),(.313*s,1.043,0),(0,3.646 if not j%2 else 2.106,0)],m)
    cyl(0,0,.016,.574,.024,'gold',18)
    cyl(0,0,.026,.407,.014,'navy',18)


def _cypress(x,y,seed):
    """Slim silhouettes along the formal walks, using the same atlas as the gardens."""
    rng=random.Random(seed)
    with frame(x,y,.375,rng.random()*tau):
        h=rng.uniform(5.22,7.04)
        cyl(0,0,h/2,.154,h,'bark',7,.034)
        for i in range(119):
            f=i/119
            a=i*2.39996
            r=(.41+.22*sin(f*pi)-.39*f**2)*rng.uniform(.66,1)
            w=rng.uniform(.31,.49)*(1-.44*f)
            lo=.567+f*(h-.176)
            hi=lo+rng.uniform(1.17,1.97)*(1-.31*f)
            bend=1.318-1.33*f
            pts=[]
            for rad,dx,z in [(r*.27,-w,lo),(r*.27,w,lo),(r*bend,w,hi),(r*bend,-w,hi)]:
                pts.append((cos(a)*rad-dx*sin(a),sin(a)*rad+dx*cos(a),z))
            face(pts,'#224831')


def _island(x,y,seed):
    """Nine metre formal beds with a central cypress and flowering return border."""
    with frame(x,y):
        block(0,0,2.78,9.226)
        for z,w,l,h,m in [(.068,2.78,9.226,.18,'shade'),(.218,2.582,9.029,.202,'stone'),
                          (.328,2.716,9.185,.079,'light'),(.383,2.416,8.848,.096,'grass')]:
            box(0,0,z,w,l,h,m)
        for s in (-1,1):
            box(s*.933,0,.576,.321,8.594,.294,'hedge')
            box(0,s*4.12,.576,1.86,.339,.294,'hedge')
            for k in range(7):
                with frame(0,s*(.99+.426*k),.425,seed+k*1.62):
                    for b in (0,pi/2):
                        with frame(0,0,0,b):
                            face([(-.58,0,0),(.58,0,0),(.58,0,.669),(-.58,0,.669)],'#df6175')
        _cypress(0,0,seed)


def _boulevard(length,offset,accent,index):
    """Axis +Y with clear carriageway down the centre and pedestrian sidewalks."""
    box(0,0,-.02,7.189,length,.036,'gravel')
    for s in (-1,1):
        box(s*3.606,0,-.017,.389,length,.042,'shade')
        box(s*3.901,0,-.012,.144,length,.046,'light')
        for j in range(4):
            y=length*(j-1.5)*.239
            _island(s*offset,y,index*47+j+30*s)
            _light(s*offset,y+5.639)
    _rose(accent)


def _coast(s):
    rosette='copper' if s>0 else 'red'
    name='Dawn' if s>0 else 'Dusk'
    with frame(264*s,4):
        group('Outer marches / '+name+' quays')
        _platform(92,328)
        for p in (-1,1):
            # Vertical local X points north on the east face, south on the west one.
            holes=[p*120,p*(-136)] if p==-s else [p*56]
            _frontage(46*p,0,p*pi/2,328,holes,rosette)
            _frontage(0,164*p,pi if p>0 else 0,92,[],rosette)
            for t in (-1,1):
                _basin(p*45.284,t*163.28,'slate' if s>0 else 'copper')
        group('Outer marches / '+name+' avenues')
        for j,y in enumerate((-54.5,56)):
            with frame(0,y,0,pi/2):
                _boulevard(87.5,6.293,rosette,s*4+j)
        # Finishing band along the edge of each plot, set 300 mm off its boundary.
        for p in (-1,1):
            box(p*41.436,0,-.027,.281,326,.029,'shade')
            box(p*41.763,0,-.023,.112,326,.026,'light')
            box(0,p*154.484,-.027,82,.292,.031,'shade')
            for x in (-33,-17,17,33):
                _light(x,p*160.286)


def _uplands():
    with frame(0,253):
        group('Outer marches / Highland quays')
        _platform(456,102)
        _frontage(0,-51,0,456,(-130,130),'copper')
        _frontage(0,51,pi,456,(-130,130),'copper')
        for s in (-1,1):
            _frontage(s*228,0,s*pi/2,102,(),'copper')
            for t in (-1,1):
                _basin(s*227.167,t*50.271,'copper')
        for j,x in enumerate((-114,0,114)):
            group('Outer marches / Royal walk '+str(j+1))
            with frame(x,0):
                _boulevard(96,9.368,'copper',j+9)
                for d in (-1,1):
                    box(d*13.805,0,-.017,.344,89,.034,'shade')
                    for y in (-36,-12,12,36):
                        with frame(d*6.277,y,0,-d*pi/2):
                            block(0,0,2.31,.536)
                            for u in (-.813,.813):
                                box(u,0,.23,.188,.53,.471,'shade')
                                box(u,.195,.688,.084,.119,.632,'iron')
                            for v in (-.188,0,.188):
                                box(0,v,.465,2.331,.157,.071,'oak')
                            for h in (.734,.898):
                                box(0,.15,h,2.331,.061,.14,'oak')
        group('Outer marches / Princes’ walks')
        for s in (-1,1):
            box(0,s*45.395,-.027,454,.312,.029,'shade')
            box(0,s*45.747,-.02,454,.116,.023,'light')
            for y in range(-36,37,18):
                _island(s*219.58,y,1101+y+s)
                _light(s*219.58,y+6.161)
            for j in range(-10,11):
                x=22*j
                if abs(abs(x)-130)<7: continue
                _light(x,s*49.455)


def build():
    _coast(-1)
    _coast(1)
    _uplands()
