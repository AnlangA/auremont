"""The open cloister of Saint-Rémy. The lost south transept is now a water garden."""
from atelier import *
import garden

_rng=random.Random(25161)
_rock=('light','shade','stone','stone','stone','stone')
_pane=('#25837c','#41637c','#7e3536','#c1944c')


def _ivy(x,y,z,l,s=1):
    """Drooping individual strands run down the worn faces of the old stones."""
    for j in (-1,0,1):
        xx=x+j*.24*s
        yy=y-.055
        length=l*_rng.uniform(.69,1.08)
        drift=_rng.uniform(-.16,.16)
        n=max(4,int(length/.235))
        for i in range(n):
            t=i/n
            u=xx+s*.085*sin(9*t+j)+drift*t
            v=yy+.047*cos(8*t)
            w=z-t*length
            for sign in (-1,1):
                garden._spray((u,v,w),sign*2.3-pi*.5,-_rng.uniform(.61,1.18),
                              _rng.uniform(-.46,.46),s*.42,s*_rng.uniform(.42,.74),
                              '#50723b')


def _buttress(x,top,spire):
    """Weathered pilaster with multiple set-backs and a surviving finial."""
    with frame(x,0):
        z=0
        block(0,0,2.32,3.6)
        for w,d,h in ((2.31,3.6,1.06),(1.96,3.2,4.14),(1.76,2.7,5.84),
                      (1.56,2.3,5.16),(1.31,1.78,9.)):
            if z>=top: break
            h=min(h,top-z)
            box(0,0,z+h*.5,w,d,h,'stone')
            box(0,0,z+h-.084,w+.23,d+.23,.21,'shade')
            box(0,0,z+h+.06,w+.12,d+.12,.1,'light')
            for j in (-1,1):
                cyl(j*(w/2-.03),-d/2+.04,z+h*.5,.135,h,'light',7)
            z+=h
        for s in (-1,1):
            for j in range(1,int(top/.86)):
                if _rng.random()>.33: continue
                z=j*.86
                idx=0 if z<5.1 else 1 if z<11 else 2 if z<16.2 else 3
                box(s*(.74-idx*.1),-1.60+idx*.24,z,.41,.083,.38,'shade')
        if spire:
            for j in range(4):
                with frame(0,0,top,j*pi*.5):
                    cyl(0,-.76,.76,.19,1.48,'stone',6)
                    cyl(0,-.76,1.82,.24,.82,'light',6,.03)
                    ball(0,-.76,2.29,.10,.10,.13,'light',6)
            cyl(0,0,top+1.04,.66,2.14,'stone',8,.59)
            cyl(0,0,top+2.16,.77,.24,'light',8,.84)
            cyl(0,0,top+4.56,.81,4.68,'shade',8,.035)
            for i in range(8):
                a=i*pi/4
                beam((.83*cos(a),.83*sin(a),top+2.23),(0,0,top+6.85),.071,'light',5,.031)
            cyl(0,0,top+7.14,.073,.91,'gold',6)
            box(0,0,top+7.31,.61,.09,.086,'gold')
        else:
            for _ in range(6):
                box(_rng.uniform(-.53,.53),_rng.uniform(-.61,.61),top+.21,
                    .52,.57,_rng.uniform(.29,.71),_rng.choice(_rock),_rng.uniform(-.4,.4))
        _ivy(0,-1.14,min(top,15.97),min(4.4,top*.76),1.88)
        _ivy(.51,-1.62,5.22,4.24,1.23)


def _lancet(x,spring,r,depth,broken=(1.,1.),head=None):
    """The two compass centres of an equilateral Gothic arch are its spring points."""
    for k,side in enumerate((-1,1)):
        end=broken[k]
        if end <= 0: continue
        n=max(1,round(10*end))
        def point(rad,t):
            # Mitre the crown of each rib rather than overlapping its opposing stone.
            if end==1 and t>pi/3-1e-6:
                return x,spring+sqrt(rad**2-r*r)
            return x+side*(rad*cos(t)-r),spring+rad*sin(t)
        for j in range(n):
            a,b=(pi/3)*end*j/n,(pi/3)*end*(j+1)/n
            if head:
                u,v=point(2*r,a),point(2*r,b)
                solid([u,v,(v[0],head),(u[0],head)],-depth/2,depth/2,'stone')
            width=.118 if r<1.2 else .228 if r<3 else .318
            for dr,width,d,m in ((-.042,width,depth+.12,_rng.choice(_rock)),(-.15,.125,depth+.28,'light')):
                p,q=r*2+dr,r*2+dr+width
                solid([point(p,a),point(q,a),point(q,b),point(p,b)],-d/2,d/2,m)
            if j==n-1 or (j%3==0 and r>1.3):
                u,z=point(2*r+.13,(a+b)*.5)
                ball(u,-depth/2-.088,z,.074,.05,.074,'shade',6)
        if end==1 and k==0 and r>2:
            # A carved keystone over the peak, with tiny floral rosette.
            h=spring+r*sqrt(3)
            solid([(-.083+x,h-.17),(.083+x,h-.17),(.21+x,h+.351),(-.21+x,h+.351)],-depth*.5-.303,depth*.5+.303,'shade')
            ball(x,-depth*.5-.318,h+.085,.11,.07,.11,'light',7)
        if end<.93:
            u,z=point(r*2,end*pi/3)
            _ivy(u,-depth/2-.17,z,1.71)


def _rose(z):
    """Glazed petals in a shattered, free-standing masonry tracery wheel."""
    def pt(r,a):
        return r*cos(a),z+r*sin(a)
    def segment(a,b,r,R,thick,m):
        solid([pt(r,a),pt(R,a),pt(R,b),pt(r,b)],-thick/2,thick/2,m)
    n=48
    for i in range(n):
        a,b=tau*i/n,tau*(i+1)/n
        if not 2<=i<=8:
            segment(a,b,3.97,4.46,1.59,_rng.choice(_rock))
            segment(a,b,3.79,4.02,1.86,'light')
            segment(a,b,4.42,4.59,1.83,'shade')
            if i%2:
                u,v=pt(4.227,a)
                ball(u,-.88,v,.104,.117,.104,'light',6)
        segment(a,b,.843,1.05,.74,'light')
    for k in range(12):
        a=k*pi/6
        if k in (1,2): continue
        u,v=pt(1.02,a)
        X,Z=pt(3.96,a)
        bar((u,0,v),(X,0,Z),.158,.52,'stone')
        bar((u,-.25,v),(X,-.25,Z),.059,.07,'light')
        # Loops of stone spring outward from the spokes. Only a few panes survived.
        if k==0 or k==3: continue
        b=a+pi/12
        def uv(x,y):return x*cos(b)-y*sin(b),z+x*sin(b)+y*cos(b)
        for sign in (-1,1):
            spline=[uv(1.1,0),uv(1.99,.384*sign),uv(2.573,.563*sign),
                    uv(2.86,.48*sign),uv(3.13,.304*sign),uv(3.33,0)]
            for j in range(len(spline)-1):
                x,h=spline[j]
                xx,hh=spline[j+1]
                bar((x,0,h),(xx,0,hh),.096,.329,'light')
                if k in (4,5,7,10,11) and (sign==1 or k%2==0):
                    f=uv(2.45,0)
                    face([(x,0,h),(xx,0,hh),(f[0],0,f[1])],_pane[(k+j)%4])
        for j in range(8):
            a0=tau*j/8
            a1=tau*(j+1)/8
            x,h=uv(3.551+.217*cos(a0),.217*sin(a0))
            xx,hh=uv(3.551+.217*cos(a1),.217*sin(a1))
            bar((x,0,h),(xx,0,hh),.08,.28,'stone')
    # The oculus retains a small six-petalled bronze boss.
    for k in range(6):
        a=k*pi/3
        points=[pt(.13,a),pt(.5,a-.31),pt(.876,a),pt(.5,a+.31)]
        solid(points,-.09,.09,'copper')
    ball(0,0,z,.214,.218,.214,'gold',10)


def _choir():
    group('District • Saint-Rémy / Broken choir')
    with frame(0,10.8):
        _buttress(-5.05,18.83,True)
        _buttress(5.05,11.37,False)
        _lancet(0,2.03,3.69,1.34,head=8.57)
        for s in (-1,1):
            box(s*3.97,0,4.315,.57,1.37,8.63,'stone')
            block(s*3.97,0,.67,1.45)
            cyl(3.72*s,-.67,1.05,.183,2.14,'light',9)
        # Outer radius solid extends to the jagged rectangular wall boundary.
        center=13.1
        def edge(k,r=4.45):
            a=tau*k/48
            return r*cos(a),center+r*sin(a)
        rims=[]
        for i in range(48):
            u,v=cos(tau*i/48),sin(tau*i/48)
            factor=4.97/max(abs(u),abs(v))
            x,h=edge(i,factor)
            if v>.71:h+=_rng.uniform(.21,1.12)+max(-x,0)*.32
            if v<-.71:h=8.52
            rims.append((x,h))
        for i in range(48):
            if 1<=i<10:continue
            solid([edge(i),edge(i+1),rims[(i+1)%48],rims[i]],-.69,.69,'stone')
        _rose(center)
        _ivy(-3.6,-.98,16.66,4.18,1.5)
        _ivy(.24,-.94,17.62,2.91,1.24)
        _ivy(-1.42,-.87,8.59,1.63,1.21)
        for s in (-1,1):
            with frame(s*9.39,0):
                for j in (-1,0,1):
                    x=2.33*j
                    if s!=1 or j<1:
                        _lancet(x,5.08,1.08,.74,head=8.55)
                    else:
                        _lancet(x,5.08,1.08,.74,(.49,.18))
                for j in range(4):
                    x=(j-1.5)*2.33
                    z=8.53 if s==-1 or j!=3 else 5.1
                    box(x,0,z/2,.32,.76,z,'stone')
                    cyl(x,-.36,2.6,.185,5.19,'light',7)
                    block(x,0,.43,1.05)
                if s==-1:
                    box(0,0,8.62,7.62,1.06,.21,'light')
                    for j in range(12):
                        box(j*.58-3.23,.04,8.83,.571,.74,_rng.uniform(.18,.7),'stone')
                    _ivy(-.92,-.61,9.12,3.4,1.7)
                else:
                    _ivy(-2.45,-.61,8.48,3.12)
            # Returned springers into the surviving buttress.
            x=5.745*s
            box(x,0,4.26,.45,.89,8.56,'stone')
            block(x,0,.48,.89)


def _pier(h=4.2):
    block(0,0,1.18,1.18)
    box(0,0,.174,1.21,1.21,.35,'shade')
    cyl(0,0,.412,.646,.169,'light',8,.49)
    cyl(0,0,(h+.42)*.5,.421,h-.42,'stone',10,.382)
    for i in range(4):
        a=i*pi/2
        x,y=.387*cos(a),.387*sin(a)
        cyl(x,y,(h+.46)*.5,.142,h-.46,'light',7,.127)
    for z,r in ((.65,.588),(h-.47,.576),(h-.22,.587)):
        cyl(0,0,z,r,.119,'shade',10)
    if h>3:
        cyl(0,0,h-.113,.553,.32,'stone',10,.768)
        box(0,0,h+.044,1.29,1.29,.135,'light')
        for i in range(8):
            a=i*tau/8
            u,v=cos(a),sin(a)
            beam((u*.476,v*.476,h-.393),(u*.69,v*.69,h-.057),.104,'light',5,.054)
    else:
        for i in range(4):
            cyl(.25*cos(i*1.57),.25*sin(i*1.57),h+.045,.17,_rng.uniform(.13,.39),'shade',6,.104)


def _relief():
    for s in (-1,1):
        with frame(0,.447*s,0,0 if s<0 else pi):
            for x in (-1.62,1.62):
                n=10
                for j in range(n):
                    a=tau*j/n
                    def p(a):return x+.614*cos(a),-.036,7.866+.614*sin(a)
                    bar(p(a),p(a+tau/n),.107,.218,'light')
                for i in range(6):
                    a=i*pi/3
                    def leaf(r,t):return x+r*cos(t),7.866+r*sin(t)
                    solid([leaf(.127,a),leaf(.346,a-.251),leaf(.533,a),leaf(.346,a+.251)],-.085,.196,'shade')
                ball(x,-.089,7.866,.136,.11,.136,'light',7)


def _ambulatory():
    group('District • Saint-Rémy / Colonnade')
    for s in (-1,1):
        with frame(s*13.51,0,0,pi/2):
            for j in range(5):
                with frame(-10.8+5.4*j,0):
                    _pier(1.31 if j==1 and s==1 else 4.2)
                    if j in (0,3): _ivy(.18,-.54,4.32,2.03)
            for j in range(4):
                with frame(-8.1+5.4*j,0):
                    cut=({0:(.55,.18),2:(.33,.65)} if s<0 else {0:(.44,0),1:(0,.41)}).get(j)
                    if cut:
                        _lancet(0,4.21,2.48,.662,cut)
                    else:
                        _lancet(0,4.21,2.48,.662,head=8.96)
                        _relief()
                        box(0,0,8.995,5.42,.882,.195,'shade')
                        box(0,0,9.127,5.43,1,.121,'light')
                        _ivy(-1.62,-.51,9.23,2.31)
                        for i in range(8):
                            box((i-3.5)*.674,0,9.21,.661,.608,_rng.uniform(.091,.392),'stone')
                    for sign in (-1,1):
                        if cut is None or cut[int(sign>0)]>0:
                            box(sign*2.59,0,6.54 if cut is None else 4.28,.22,.623,
                                4.78 if cut is None else .21,'stone')
        # A pair of falling ribs at the entrance to the original nave.
        x=s*8.11
        with frame(x,-10.8):
            _pier(4.2)
            _ivy(-.16,-.49,3.66,1.98)
        _l=s*10.802
        with frame(_l,-10.8):
            _lancet(0,4.21,2.49,.69,head=8.96)
            _relief()
            box(0,0,9.01,5.39,1,.176,'shade')
            for end in (-1,1):box(end*2.583,0,6.65,.21,.629,4.61,'stone')
        with frame(s*5.37,-10.8):
            _lancet(0,4.21,2.57,.69,(.56,0) if s<0 else (0,.39))


def _basin():
    group('District • Saint-Rémy / Water lilies')
    with frame(0,-1.18):
        n=12
        for i in range(3):
            block(0,0,5.66,2.91,i*pi/3)
        cyl(0,0,.101,3.21,.212,'shade',n)
        cyl(0,0,.229,3.01,.183,'rock',n)
        cyl(0,0,.361,2.962,.118,'water',n)
        for i in range(n):
            with frame(0,0,0,tau*i/n):
                box(0,-2.837,.365,1.529,.271,.296,'stone')
                box(0,-2.833,.537,1.531,.326,.093,'light')
                for j in range(3):
                    u=_rng.uniform(-.492,.5)
                    v=_rng.uniform(-2.41,-1.54)
                    cyl(u,v,.43,.137,.012,_rng.choice(('#527142','#5f934f','#486543')),8)
                    if j==0:
                        garden._rosette(u,v,.448,.089,'linen')
        for i in range(72):
            a=i*tau/72
            box(3.506*sin(a),-3.506*cos(a),.028,.274,.459,.042,'light' if i%2 else 'rock',a)


def _shard(x,y,a):
    with frame(x,y,0,a):
        beam((-1.44,0,.438),(1.44,0,.49),.44,'stone',9,.41)
        block(0,0,3.17,.98)
        for x in (-1.337,-1.18,1.32):
            beam((x-.058,0,.481),(x+.066,0,.481),.531,'shade',9)
        for j in range(26):
            a=_rng.random()*tau
            x=_rng.uniform(-1.9,1.9)
            y=_rng.choice([-1,1])*_rng.uniform(.48,.98)
            box(x,y,.078,_rng.uniform(.09,.38),_rng.uniform(.16,.36),
                _rng.uniform(.075,.25),_rng.choice(_rock),a)


def _parterre(x,y):
    with frame(x,y):
        box(0,0,.051,5.73,5.21,.09,'grass')
        for s in (-1,1):
            for a in (0,pi/2):
                with frame(0,0,0,a):
                    sign=.25 if not a else 0
                    box(0,(2.76-sign)*s,.127,5.62-sign*2,.178,.219,'shade')
        for i in range(42):
            a=_rng.random()*tau
            u,v=_rng.uniform(-2.33,2.33),_rng.uniform(-2.06,2.06)
            for j in range(3):
                garden._spray((u,v,.08),a+tau*j/3,_rng.uniform(.51,1.21),
                              _rng.uniform(-.6,.6),.655,.79,'#df6175' if j==0 else '#50723b')


def build():
    _rng.seed(25161)
    _choir()
    _ambulatory()
    _basin()
    group('District • Saint-Rémy / Orchard')
    for s in (-1,1):
        for y in (-5.51,3.71):
            _parterre(7.78*s,y)
        garden.tree(17.65*s,7.31,0,1.39,2)
        garden.tree(17.41*s,-4.21,0,1.08,1 if s<0 else 0)
        box(16.94*s,0,.014,5.61,22.11,.043,'grass')
        for _ in range(125):
            x=_rng.uniform(14.35,19.22)*s
            y=_rng.uniform(-10.68,10.68)
            a=_rng.uniform(-pi,pi)
            r=_rng.uniform(.33,.94)
            for i in range(4):
                garden._spray((x,y,.025),a+i*pi/2,_rng.uniform(.25,1.07),
                              _rng.uniform(-.79,.79),r*.83,r,
                              '#50723b' if _rng.random()>.21 else '#df6175')
        for y in (10.67,-10.63,5.39):
            _ivy(13.49*s,y-.56,4.17,2.57,1.28)
        for i in range(18):
            z=_rng.uniform(.062,.15)
            x=s*_rng.uniform(14.25,18.88)
            y=_rng.uniform(-10.55,10.55)
            box(x,y,z/2,.37,.45,z,_rng.choice(_rock),i*.15)
    _shard(12.96,-5.49,-1.01)
    _shard(-16.62,1.82,.47)
    _shard(5.84,7.58,.24)
    _shard(-6.97,-8.98,.29)
