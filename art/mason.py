"""Carved stone, gate hoists and wall vegetation for the royal enceinte."""
from atelier import *


def _carve(poly, y, projection, material, bevel=.014, depth=.07):
    """Bedded block in a south-facing wall, with a chamfer on the exposed edges."""
    cx = sum(x for x,z in poly)/len(poly)
    cz = sum(z for x,z in poly)/len(poly)
    def cut(x,z):
        shrink=bevel / max(.001, hypot(x-cx,z-cz))
        return (x+shrink*(cx-x), y-projection, z+shrink*(cz-z))
    exposed=[cut(x,z) for x,z in poly]
    shoulder=[(x,y-projection+bevel,z) for x,z in poly]
    bed=[(x,y+depth,z) for x,z in poly]
    face(exposed,material)
    for i in range(len(poly)):
        face([exposed[i],exposed[i-1],shoulder[i-1],shoulder[i]], material)
        face([shoulder[i],shoulder[i-1],bed[i-1],bed[i]], material)


def _ashlar(x,y,z,w,h,projection,m,bevel=.017):
    _carve([(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)],y,projection,m,bevel)


def _arch_band(x,y,z,r,t,n,projection,rand):
    """Segmented, slightly uneven voussoirs including a projecting keystone."""
    for j in range(n):
        a,b=pi*(j+.019)/n,pi*(j+.981)/n
        key=j==n//2
        root=r+rand(-.007,.007)
        tip=r+t+rand(-.012,.012)+(.113 if key else 0.)
        _carve([(x+cos(q)*k,z+sin(q)*k) for k,q in
                ((root,a),(tip,a),(tip,b),(root,b))],y,projection+rand(-.011,.011)+(.069 if key else 0.),
                'light' if key or j%4 else 'stone',.021)


def _ivy(x,y,z,drop,rand,weight=1.):
    """Foliage sprays descend in uneven, forking paths from a mortar joint."""
    n=max(4,round(drop/.27))
    tr=rand(-.08,.08)
    phase=rand(0,tau)
    for stem in range(3):
        last=None
        k=1. if stem==0 else rand(.38,.83)
        spread=(0,-1,1)[stem]
        for i in range(n):
            t=i/n
            dx=tr*drop*t+(.087+spread*.04)*sin(phase+t*8)+spread*weight*(1-exp(-t*5))*.45
            depth=.042+.056*abs(sin(phase+t*11))
            p=(x+dx,y-depth,z-t*drop*k)
            if last and not stem:
                w=.018*(1-.62*t)
                face([(last[0]-w,last[1],last[2]),(last[0]+w,last[1],last[2]),
                      (p[0]+w,p[1],p[2]),(p[0]-w,p[1],p[2])],'bark')
            last=p
            for v in (-1,1):
                length=rand(.48,.81)*weight*(1.09-.6*t)
                a=v*rand(.11,1.19)+.06*spread
                l=length*rand(.25,.56)
                c,s=cos(a),sin(a)
                lean=length*rand(.04,.36)
                twist=rand(-.5,.5)
                face([(p[0]+s*length*h+w*c*l,p[1]-h*lean+w*twist*l,p[2]-length*c*h+w*s*l)
                      for w,h in ((-1,0),(1,0),(1,1),(-1,1))], '#50723b')


def _arcade(x,pitch,z,rand):
    # Segmental arch carried on a pair of projecting brackets.
    span=pitch*.489
    width=.154
    h=span*.619
    radius=(span*span+h*h)/(2*h)
    base=z-.55-radius
    arc=atan2(span,radius-h)
    for i in range(7):
        a,b=pi/2-arc+2*arc*(i+.023)/7,pi/2-arc+2*arc*(i+.977)/7
        _carve([(x+r*cos(t),base+r*sin(t)) for t,r in
                ((a,radius),(a,radius+width),(b,radius+width),(b,radius))],-1.154,
               (.202 if i==3 else .139)+rand(-.013,.013),'light' if i==3 else 'stone',.011)


def _curtain(x,y,a,length,z,rand):
    with frame(x,y,0,a):
        n=round(length/1.94)
        pitch=length/n
        count=round(length/5.5)
        bay=length/count
        for i in range(1,n):
            u=i*pitch-length*.5
            _arcade(u,pitch,z,rand)
            if i%4==1:
                _ivy(u+.04,-1.262,z-.61,rand(1.12,3.25),rand,rand(.72,1.17))
        for j in range(1,count):
            u=j*bay-length*.5
            # Alternating dressed headers on each buttress.
            for s in (-1,1):
                for k in range(max(1,int((z-2.1)/.55))):
                    if j==count//2 and k>0: continue
                    _ashlar(u+s*(.385 if k%2 else .277),-1.835,1.19+k*.55,
                            .344 if k%2 else .54,.536,rand(.023,.066),'shade' if k%5==0 else 'light')
            _ashlar(u,-1.865,z-1.03,1.27,.13,.071,'shade')
            if j!=count//2:
                _ivy(u+rand(-.29,.29),-1.918,z-1.14,rand(1.33,3.24),rand,1.25)
        for k in range(int(length*1.42)):
            u=rand(.47,length-.47)
            if abs(u-round(u/bay)*bay)<.865: continue
            level=rand(.92,z-1.69)
            if abs(level-(z-2.37))<.86: continue
            _ashlar(u-length/2,-1.16,level,rand(.37,.74),rand(.182,.277),
                    rand(.021,.043),'shade' if k%4==0 else 'stone',.009)


def _tower(x,y,angle,r,z,spire,rand,gate=False):
    edge=-r*cos(pi/24)
    with frame(x,y,0,angle):
        for i in range(24):
            with frame(0,0,0,i*tau/24):
                w=2*r*sin(pi/24)
                # Segmented coping ring, drip mould and tapered bracket tails.
                _ashlar(0,-(r+.35)*cos(pi/24),z-.03,w*1.077,.164,rand(.051,.079),'light')
                solid([(-.109,z-.89),(.109,z-.89),(.065,z-1.14),(-.065,z-1.14)],
                      edge-.166,edge+.035,'light')
                if i%2==0 or gate:
                    _ashlar(0,edge,z*.49-.022,w*.934,.138,rand(.125,.142),'shade')
                # Leaded glass and tiny recessed stone transoms.
                if spire and i%2==0:
                    fy=-(r+.24)*cos(pi/24)-.088
                    box(0,fy,z+1.208,.594,.036,.04,'iron')
                    for u in (-.165,.165):
                        box(u,fy-.006,z+1.011,.023,.023,1.172,'iron')
                    _ashlar(0,fy-.095,z+.253,.809,.126,.061,'shade')
                # Battered tower skirts and individual worn stones.
                if i%3!=0:
                    for j in range(2+(1 if gate else 0)):
                        h=rand(1.31,z*.49-.37) if j<2 else rand(z*.49+.34,z-1.74)
                        _ashlar(rand(-.044,.045),edge,h,w*rand(.54,.83),rand(.16,.335),
                                rand(.028,.052),'stone' if j%2 else 'shade',.01)
                if i in (3,7,12,15,22) and not (gate and i in (3,7,15)):
                    _ivy(0,edge-.09,z-.27,rand(2.35,5.15),rand,rand(.86,1.3))
                if i in (2,8,13,20):
                    _ivy(0,edge-.105,z*.49+.018,rand(1.12,3.5),rand,rand(.83,1.26))
                if i%5==0:
                    _ivy(0,edge-.278,.65,rand(.72,2.84),rand,.89)
                # Corroded pattress anchors below the arrow slits.
                if gate and i%3==0:
                    for sign in (-1,1):
                        bar((-.14,edge-.073,1.396+sign*.176),(.14,edge-.073,1.396-sign*.176),.064,.048,'iron')
                    beam((0,edge-.077,1.396),(0,edge-.159,1.396),.077,'iron',6)


def _chain(x,p,q):
    """Hand-forged elliptic links in alternating planes, with a catenary sag."""
    def path(t):
        return (p[0]*(1-t)+q[0]*t,p[1]*(1-t)+q[1]*t-.466*t*(1-t))
    links=39
    for i in range(links):
        y,z=path((i+.5)/links)
        yy,zz=path((i+.55)/links)
        a=atan2(zz-z,yy-y)
        c,s=cos(a),sin(a)
        # Tangent and two mutually perpendicular transverse directions.
        u=(0,c,s)
        v=(1,0,0) if i%2 else (0,-s,c)
        n=(0,s,-c) if i%2 else (1,0,0)
        rings=[]
        for j in range(12):
            b=j*tau/12
            co,si=cos(b),sin(b)
            k=hypot(co*.056,si*.111)
            outward=[(.056*co*d+.111*si*e)/k for d,e in zip(u,v)]
            rings.append([tuple(m+.111*co*d+.056*si*e+.016*(cos(t)*f+sin(t)*g)
                                for m,d,e,f,g in zip((x,y,z),u,v,n,outward))
                          for t in (0,pi/2,pi,3*pi/2)])
        for j,ring in enumerate(rings):
            prev=rings[j-1]
            for l in range(4):
                face([prev[l-1],ring[l-1],ring[l],prev[l]],'iron')


def _gate(rand):
    group('Crown Gate / Machicolations and lifting gear')
    for side in (-1,1):
        # The moulding continues around each face of the vaulted passage.
        with frame(0,-34+3.25*side,0,pi if side>0 else 0):
            _arch_band(0,-.184,3.75,2.856,.438,17,.088,rand)
            _arch_band(0,-.083,3.75,3.481,.192,25,.071,rand)
            for s in (-1,1):
                for i in range(8):
                    _ashlar(3.076*s,-.222,(i+.5)*3.75/8,.462,.442,rand(.036,.086),'light',.027)
                for u in (-.21,.21):
                    cyl(s*3.096+u,-.298,2.034,.058,2.86,'shade',10)
                    for h in (.64,3.416):
                        cyl(s*3.096+u,-.298,h,.093,.137,'light',10)
                _ivy(s*1.91,-.106,9.437,rand(.98,1.95),rand,.78)
                # Half-round iron gutter outlets between the arched windows.
                with frame(s*3.15,0,9.447):
                    beam((0,-.058,0),(0,-.561,-.059),.104,'copper',8,.119)
                    beam((0,-.548,-.059),(0,-.581,-.068),.089,'iron',8)
        # Stone cheeks anchor the upper chain pulleys. Both hoists clear the bridge.
        x=3.847*side
        _ashlar(x,-37.25,5.77,.743,1.384,.156,'shade')
        box(x,-37.434,5.8,.429,.085,1.149,'iron')
        for dz in (-.42,.42):
            for dx in (-.128,.128):
                beam((x+dx,-37.446,5.8+dz),(x+dx,-37.523,5.8+dz),.045,'iron',6)
        for sign in (-1,1):
            box(x+sign*.125,-37.538,5.77,.073,.32,.568,'iron')
        beam((x-.098,-37.703,5.77),(x+.098,-37.703,5.77),.204,'oak',16)
        beam((x-.219,-37.703,5.77),(x+.219,-37.703,5.77),.069,'iron',10)
        box(x,-42.49,1.079,.314,.384,.139,'iron')
        beam((x-.067,-42.49,1.113),(x+.067,-42.49,1.113),.119,'iron',9)
        _chain(x,(-42.49,1.148),(-37.876,5.806))


def build():
    rand=random.Random(1772).uniform
    _gate(rand)
    for s,tag in ((-1,'West'),(1,'East')):
        group('Bastion / '+tag+' carved eaves')
        for x,y,a,r,z,spire in (
            (6.12,-34.5,0,3.09,10.05,True),
            (42,-34,pi/4,3.48,8.8,True),
            (42,42,3*pi/4,3.52,11.28,True),
            (23,-34,0,2.78,7.48,False),
            (42,-14,pi/2,2.74,7.18,True),
            (42,13,pi/2,2.76,8.49,False),
            (18,42,pi,2.76,10.43,False)):
            _tower(x*s,y,a*s,r,z,spire,rand,x<7)
        group('Curtain / '+tag+' carved cornices')
        for x,y,a,length,z in (
            (14.56,-34,0,13.8,5.16),(32.5,-34,0,15.3,5.16),
            (30,42,pi,20,8.69),(42,-24,pi/2,16,5.16),
            (42,5.52,pi/2,11.04,5.55),(42,27.5,pi/2,25,7.36),
            (10.54,42,pi,11,8.69)):
            _curtain(s*x,y,s*a,length,z,rand)
