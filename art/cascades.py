"""The stepped springs beneath the north court.

Bookmatched sluices feed two different river beds. Each lower run starts in a
shallow plunge pool, whose front edge is the lip of the next fall.
"""
from atelier import *
from landscape import _boulder, _fir, _meadow, SPRUCE, LARCH

_STREAM = ('#318791','#56a5a7','#71b8bc','#8ac8c9','#a5dbda','#c5e7e4','#e2f5ed','#f9fcf4')
_ROCK = ('#2b434b','#374b53','#465b5f','#556260','#67706d','#737a72')
_MOSS = ('#395434','#4f6b43','#67824f','grass')


def _gate(x):
    """Small sluice set into one of the existing bays of the curtain wall."""
    with frame(x, 106.95, 14.26):
        arch(0,0,-.47,4.66,6.11,1.32,'rock',18)
        arch(0,-.701,-.16,4.14,5.38,.15,'#182c30',18)
        trim(0,-.82,-.21,4.14,5.45,.49,.28,'shade',18)
        trim(0,-.934,-.25,4.59,5.72,.47,.19,'copper',18)
        for i in range(-6,7):
            u=.298*i
            h=2.99 + sqrt(2.02**2-u*u)
            cyl(u,-.88,h/2,.049,h,'iron',7)
            cyl(u,-.88,.82,.078,.22,'gold',7)
        for z in (1.3,2.84): box(0,-.92,z,4.19,.12,.115,'iron')
        for i in range(15):
            poly=[]
            for j,k in [(0,0),(0,1),(1,1),(1,0)]:
                a=pi*(i+.019+.962*j)/15
                r=2.46+k*(.77 if i==7 else .45)
                poly.append((r*cos(a),3.13+r*sin(a)))
            solid(poly,-1.3 if i==7 else -1.16,-.54,'light' if i%2 else 'stone')
        for s in (-1,1):
            for k in range(5):
                box(s*2.787,-.77,.09+k*.64,.44,.88,.617,'stone')
            box(s*2.63,-.93,2.97,1.16,.81,.32,'light')
            box(s*2.31,-1.95,.22,.65,3.51,.89,'rock')
            box(s*2.31,-1.97,.68,.79,3.65,.19,'light')
            cyl(s*2.31,-3.47,.99,.301,.56,'copper',10,.16)
            ball(s*2.31,-3.47,1.33,.176,.235,.217,'gold')
        box(0,-1.97,-.41,5.52,3.5,.78,'rock')
        box(0,-1.97,-.82,5.77,3.72,.24,'shade')
        for u in (-2.06,-.69,.69,2.06):
            bar((u,-3.39,-.95),(u,.0,-3.9),.48,.52,'shade')


def _cliff(rng,x,y,w,d,z,cap=False):
    """Column of bedrock fractured along strata, partially mantled by turf."""
    n=8
    az=rng.uniform(0,tau)
    cross=[(cos(az+i*tau/n)*rng.uniform(.84,1.1),sin(az+i*tau/n)*rng.uniform(.85,1.1)) for i in range(n)]
    tilt=rng.uniform(-.33,.33)
    dark=rng.randrange(2)
    for k,(height,scale) in enumerate(((-5.68,1.28),(z-1.21,1.03),(z-.49,1.05),(z,.76))):
        edge=[]
        for a,b in cross:
            edge.append((min(15.34,max(-15.34,x+w*(a*scale+rng.uniform(-.07,.07)))),
                         min(107.91,y+d*(b*scale+rng.uniform(-.07,.07))),
                         height+tilt*a+rng.uniform(-.085,.085)))
        if k:
            for j in range(n):
                m=rng.choice(_MOSS) if k==3 and cap else _ROCK[min(5,dark+k+rng.randrange(2))]
                face((prev[j-1],prev[j],edge[j],edge[j-1]),m)
        prev=edge
    for j in range(n):
        face((prev[j-1],prev[j],(x,y,z+.09)),rng.choice(_MOSS) if cap else _ROCK[-1])


def _splash(rng,x,y,z,w):
    """Elliptical low combs of foam and fine air-entrained droplets."""
    for k in range(6):
        length=(.6+.097*k)*w
        depth=.49+.55*k
        a=rng.uniform(0,tau)
        prev=None
        for j in range(46):
            u=a+tau*j/45
            cs,sn=cos(u),sin(u)
            offset=rng.uniform(.89,1.03)
            thick=rng.uniform(.04,.43)*(1-.146*k)
            edge=[(x+cs*(length*offset+b),y+sn*(depth*offset+b),z+.038+.018*k+rng.uniform(-.007,.007)) for b in (0,thick)]
            if prev and rng.random()>.066*k:
                face((prev[0],prev[1],edge[1],edge[0]),rng.choice(_STREAM[4:]))
            prev=edge
    for _ in range(int(14*w)):
        r=rng.uniform(.09,.47)
        h=rng.uniform(.5,1.27)*r
        ball(x+rng.uniform(-.62,.62)*w,y+rng.uniform(-.7,.7),z+.05,r,r*.68,h,
             rng.choice(_STREAM[4:]),5)
    for _ in range(int(33*w)):
        u=rng.uniform(-.62,.62)*w
        d=rng.uniform(-1.17,1.0)
        h=rng.random()**1.8*(1.36-.34*abs(d))+.16
        px,py=x+u,y+d
        r=rng.uniform(.016,.059)
        face(((px-r,py,z+h),(px,py-r,z+h-.79*r),(px+r,py,z+h),(px,py,z+h+1.57*r)),rng.choice(_STREAM[5:]))


def _sheet(rng,x,y,z,w,dx,dy,drop,spread):
    """Surface of ballistic sheet, with scalloped lip and free spray ribbons."""
    bands=max(12,round(w*5.35))
    phase=rng.uniform(-pi,pi)
    def point(u,t,offset=0):
        # t parameterizes time since water cleared the lip.
        xx=x+dx*t+u*(w+spread*t*t)
        ripple=sin(56*u+phase)*.12+.05*sin(103*u)+.043*cos(23*u+29*t)
        yy=y-dy*t+(.07+t*.82)*ripple
        zz=z-drop*t*t+(.063+.033*t)*sin(49*u+phase+21*t)
        return xx,yy-offset*(.14+t),zz+offset*(1.-t)
    stops=[.0,.05,.12,.19,.29,.4,.54,.7,.81,.9,.96,1.025]
    for i in range(len(stops)):
        line=[point(j/bands-.5,stops[i]) for j in range(bands+1)]
        if i:
            for j in range(bands):
                value=1.5+sin(46*j/bands+phase)+2.9*stops[i]+rng.uniform(-.4,.52)
                idx=max(1,min(6,round(value)))
                face((prev[j],line[j],line[j+1],prev[j+1]),_STREAM[idx])
        prev=line
    for j in range(bands*3):
        t0=rng.uniform(0,.84)
        t1=min(1.0,t0+rng.uniform(.064,.66))
        u=rng.uniform(-.51,.51)
        dw=rng.uniform(.007,.069)/w
        gap=rng.uniform(.036,.21)
        cols=[]
        for k in range(6):
            f=k/5
            t=t0+(t1-t0)*f
            size=dw*(.23+sin(f*pi))
            cols.append([point(u+size*s,t,gap) for s in (-1,1)])
        col=rng.choice(_STREAM[4:])
        for a,b in zip(cols,cols[1:]): face((a[0],b[0],b[1],a[1]),col)
    _splash(rng,x+dx,y-dy,z-drop,w+spread)


def _race(rng,back,front,z,from_x,to_x,from_w,to_w):
    """Shallow river terrace between successive falls."""
    for j in range(11):
        t=j/10
        x=from_x+(to_x-from_x)*t
        y=back+(front-back)*t
        w=from_w*(1.-t)+to_w*t
        bend=sin(t*pi)*.52
        row=[]
        for k in range(26):
            b=k/25-.5
            row.append((x+w*b+bend,y,z+rng.uniform(-.015,.015)))
        if j:
            for i in range(25):
                face((prev[i],row[i],row[i+1],prev[i+1]),'water')
            for k in (0,25):
                a,b=prev[k],row[k]
                face((a,b,(b[0],b[1],z-.94),(a[0],a[1],z-.94)),_STREAM[0])
        prev=row
    for _ in range(round((back-front)*to_w*1.82)):
        t=rng.uniform(.12,.94)
        x=from_x+(to_x-from_x)*t+sin(t*pi)*.52+rng.uniform(-.48,.48)*(from_w*(1-t)+to_w*t)
        y=back+(front-back)*t
        length=rng.uniform(.075,.449)
        face(((x-.037,y,z+.028),(x,y-length,z+.026),(x+.024,y,z+.029),
              (x+.007,y+.146,z+.027)),rng.choice(_STREAM[2:5]))


def _cascade(rng,s):
    # The curtain's six bays on each side are 51.11 / 6 metres wide.
    mid=s*31.43
    with frame(mid,0):
        for sign in (-1,1):
            _gate(sign*51.11/12)
        for u in (-1,1):
            x=u*51.11/12
            _race(rng,106.14,103.12,14.34,x,x,3.94,3.85)
            _sheet(rng,x,103.2,14.34,3.88,-.47*u,3.37,6.76,1.25)
        # Mossy river shelves jut out of the bastion. One river branches around
        # a central needle, the other skirts a rock garden to the west.
        bend=1.48*s
        _race(rng,103.44,95.4,7.58,0,bend,15.7,11.62)
        _race(rng,95.66,87.61,1.03,bend,-bend*.8,15.4,9.36)
        for side in (-1,1):
            u=bend+side*2.89
            _sheet(rng,u,95.47,7.58,4.43+side*.77,side*.49-1.21*s,3.82,6.55,1.02)
        _sheet(rng,-bend*.8,87.68,1.03,7.23,-1.2*s,4.24,5.53,2.94)
        # Narrow rivulets passing the stones on the downstream lip.
        _sheet(rng,4.18-bend*.8,87.66,1.03,.77,.36,3.0,5.53,.28)
        for row in range(3):
            for i in range(-3,4):
                xx=2.31*i
                y=(105.31,99.23,91.86)[row]
                z=(13.31,7.15,.47)[row]
                depth=(1.87,4.2,4.28)[row]
                _cliff(rng,xx,y,2.18,depth,z-.29*rng.random())
        for x,y,z in ((0,101.9,8.21),(bend,96.2,8.99),(bend,94.93,7.26),
                      (5.85,95.96,8.43),(-6.73,96.,8.23),(-5.91,88.19,2.3),
                      (4.16-bend*.8,88.59,1.69),(-2.59,90.04,1.4)):
            _cliff(rng,x,y,1.15,1.11,z,True)
            _meadow(rng,x,y,z,.97)
        for side in (-1,1):
            for row in range(10):
                y=103.83-row*2.25
                x=(8.87-.18*row)*side+sin(row*.76)*1.03
                for j in (0,1):
                    xx=x+side*j*3.19
                    yy=y+rng.uniform(-.96,1.25)
                    z=(12.73,11.08,9.18,9.42,8.09,5.28,3.65,3.37,1.01,-1.17)[row]+rng.uniform(-.94,1.83)
                    if j: z-=rng.uniform(.49,2.84)
                    _cliff(rng,xx,yy,2.47,2.74,z,True)
                    if rng.random()<.7:
                        _fir(rng,xx,yy,z-.38,rng.uniform(3,7.3),LARCH if rng.random()<.22 else SPRUCE)
                    _meadow(rng,xx+.51,yy-.41,z,1.4)
                    for k in range(4):
                        height=rng.uniform(.42,1.29)
                        mat=rng.choice(('#50723b','#224831','#df6175'))
                        angle=rng.random()*tau
                        dx,dy=.64*cos(angle),.64*sin(angle)
                        face(((xx-dx,yy-dy,z-.13),(xx+dx,yy+dy,z-.13),
                              (xx+dx,yy+dy,z+height),(xx-dx,yy-dy,z+height)),mat)
            for j in range(19):
                x=side*rng.uniform(6.91,12.63)
                y=rng.uniform(80.7,87.12)
                _boulder(rng,x,y,-4.58,rng.uniform(.53,2.36),rng.uniform(.63,4.),True)
        for i in range(27):
            x=rng.uniform(-11,11)
            y=rng.uniform(77.84,80.36)
            _boulder(rng,x,y,-4.62,rng.uniform(.09,1.04),rng.uniform(.14,.7),True)

        # Dark wet stone sockets directly beneath the bright ribbon edges.
        for px,py,pz,width in ((bend,95.4,7.58,11.62),(-bend*.8,87.61,1.03,9.36)):
            box(px,py+1.55,pz-3.42,width,3.06,6.68,_ROCK[0])
            for i in range(12):
                u=px+width*((i+.5)/12-.5)
                _cliff(rng,u,py+.11,.73,.62,pz-rng.uniform(.01,.13),False)
            for u in (-1,1):
                _cliff(rng,px+u*width*.49,py+.79,1.29,1.71,pz+.62,True)
        # Frost cracks form shelves for low shrubs and trailing vines.
        for side in (-1,1):
            for row in range(10):
                y=104.-row*2.36
                x=(11.44-.19*row)*side+sin(row*.76)*1.03
                z=(11.89,10.03,8.46,8.41,7.18,4.76,3.53,2.14,.43,-1.37)[row]
                for k in range(3):
                    xx=x+side*rng.uniform(.16,1.96)
                    yy=y-rng.uniform(.65,1.82)
                    zz=z-rng.uniform(.55,1.87)
                    _cliff(rng,xx,yy,1.1,1.42,zz,True)
                    for j in range(9):
                        a=rng.uniform(.0,tau)
                        h=rng.uniform(.64,2.3)
                        dx,dy=.59*cos(a),.59*sin(a)
                        mat=rng.choice(('#50723b','#50723b','#50723b','#df6175','#224831'))
                        run=side*h*.48
                        rise=h*.65 if j%3 else -h
                        face(((xx-dx,yy-dy,zz-.23),(xx+dx,yy+dy,zz-.23),
                              (xx+dx+run,yy+dy-.32,zz+rise),(xx-dx+run,yy-dy-.32,zz+rise)),mat)
                for _ in range(5):
                    _boulder(rng,x+side*.71,y-1.27,z-rng.uniform(1.,2.18),rng.uniform(.46,1.3),rng.uniform(.52,1.73))

def build():
    for side,name in ((-1,'Western spring'),(1,'Eastern spring')):
        group('Citadel • '+name)
        _cascade(random.Random(465+side),side)
