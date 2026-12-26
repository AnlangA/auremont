"""The Apiaries of St. Ambrose, with a mead-brewing hall under a gilded skep."""
from atelier import *
import atelier, garden
from woodland import fir

AMBER='#b9651c'
WAX='#ffcb68'
STRAW='#ca953f'
PETROL='#1a4b50'


def _hex(x,y,z,r,m):
    face([(x+r*cos(i*pi/3),y,z+r*sin(i*pi/3)) for i in range(6)],m)


def _bee(y,z,s):
    # The brewers' device, a gilt bee with four plique-à-jour wings.
    with frame(0,y,z):
        for sign in (-1,1):
            for a,r in [(.56,1.08),(-.15,.83)]:
                def wing(f):
                    return [(sign*s*r*(cos(a)*u-sin(a)*v*f),s*r*(sin(a)*u+cos(a)*v*f))
                            for u,v in [(.14,0),(.46,-.19),(.93,-.2),(1.1,-.03),
                                        (1.08,.12),(.85,.245),(.54,.19)]]
                solid(wing(1),-.1,.01,'gold')
                solid(wing(.7),-.112,-.091,'linen')
            beam((0,-.16,.3*s),(.33*s*sign,-.16,.76*s),.035*s,'gold')
            ball(.33*s*sign,-.16,.76*s,.066*s,.065*s,.069*s,'gold',6)
        ball(0,-.15,.36*s,.235*s,.16*s,.23*s,'iron')
        ball(0,-.19,-.13*s,.285*s,.17*s,.57*s,'gold')
        for i in range(3):
            z=(-.045-i*.202)*s
            cyl(0,-.192,z,s*(.302-.043*i),.098*s,'iron',10)


def _skep(x,y,z,s=1):
    with frame(x,y,z):
        cyl(0,0,.458*s,.478*s,.91*s,STRAW,10,.326*s)
        for i in range(7):
            cyl(0,0,(i*.14+.067)*s,(.506-.024*i)*s,.093*s,'pine',10)
        cyl(0,0,.989*s,.338*s,.21*s,STRAW,10,.084*s)
        cyl(0,0,1.11*s,.107*s,.09*s,'timber',8)
        arch(0,-.466*s,0,.185*s,.199*s,.109*s,'iron',6)
        box(0,-.541*s,.045*s,.298*s,.233*s,.063*s,'timber')


def _cupola():
    # Copper scales with gold separator courses echo the woven straw hives.
    with frame(0,7):
        for j in range(8):
            a=j*pi/4
            with frame(0,0,0,a):
                box(0,-3.36,11.35,2.85,.34,4.5,'plaster')
                window(0,-3.55,10.14,1.39,2.69)
                for s in (-1,1):
                    box(1.35*s,-3.52,11.64,.19,.22,3.37,'timber')
        cyl(0,0,13.36,4.12,.46,'timber',16)
        for i in range(5):
            h=13.59+i*.96
            r=[4.32,3.49,2.99,2.5,1.63][i]
            rr=[3.27,2.71,2.26,1.45,.16][i]
            cyl(0,0,h+.479,r,.96,'copper' if i%2==0 else 'slate',24,rr)
            cyl(0,0,h,r+.03,.122,'gold',24)
            for j in range(12):
                c,s=cos(pi*j/6),sin(pi*j/6)
                beam((r*c,r*s,h),(rr*c,rr*s,h+.96),.04,'gold',4)
        ball(0,0,18.55,.3,.3,.37,'gold',10)
        flag(0,0,18.69,1.22)


def _structure():
    portal(0,0,0,3.4,4.44,.52,'ochre',19,7.36)
    door('HoneyHall','House of Saint Ambrose',0,0,0,3.4,4.44,True)
    box(0,7,-.044,19,14,.157,'floor')
    atelier.roof(0,7,20.6,16.6)
    for x,y,w,d in [(0,14,19,.52),(-9.25,7,.5,14),(9.25,7,.5,14)]:
        box(x,y,3.68,w,d,7.36,'ochre')
        block(x,y,w,d)
    for y in (-.239,.247):
        trim(0,y,0,3.4,4.44,.49,.38,'light')
        trim(0,y,0,4.16,4.82,.432,.125,'timber')
    for x,y,a,length in [(0,0,0,19),(0,14,pi,19),(9.25,7,pi/2,14),(-9.25,7,-pi/2,14)]:
        with frame(x,y,0,a):
            for h,m,t in [(6.6,'timber',.32),(7.12,'pine',.19),(7.36,'timber',.29)]:
                box(0,0,h,length+.59,.89,t,m)
            for s in (-1,1):
                L=length/2
                box(s*(L-.33),0,3.47,.48,.85,6.97,'timber')
                box(s*(L-.37),0,.72,.77,.94,1.42,'stone')
                box(s*(L*.5+1.08) if not y else s*L/2,0,.39,
                    L-2.14 if not y else L,.666,.78,'stone')
            for k in (-1,0,1):
                if k==0 and not y: continue
                u=k*length*.312
                window(u,-.269,1.5,1.94,4.31)
                for side in (-1,1):
                    box(u+side*1.43,0,3.67,.19,.72,5.85,'timber')
                    bar((u+side*1.43,0,5.6),(u+side*2.27,0,6.5),.19,.68,'timber')
                with frame(u,.27,0,pi):
                    arch(0,-.021,1.73,1.9,3.98,.12,'glow')
                    trim(0,-.123,1.73,1.9,3.98,.17,.155,'oak')
                    for q in (-.46,0,.46):
                        box(q,-.14,3.6,.072,.08,3.83,'timber')
                    for q in (2.41,3.17,3.93,4.71):
                        box(0,-.14,q,1.91,.08,.047,'timber')
            for i in range(-3,4):
                u=length*i/7
                bar((u,-.31,6.21),(u,-1.01,7.2),.211,.246,'timber')
    for s in (-1,1):
        # Swept hipped roof and copper hip caps.
        face([(-10.74,7+s*8.34,7.3),(10.74,7+s*8.34,7.3),
              (3.28,7+s*2.06,11.16),(-3.28,7+s*2.06,11.16)],'tile')
        face([(s*10.74,-1.34,7.3),(s*10.74,15.34,7.3),
              (s*3.28,9.06,11.16),(s*3.28,4.94,11.16)],'tile')
        for t in (-1,1):
            beam((s*10.74,7+t*8.34,7.3),(s*3.28,7+t*2.06,11.16),.133,'copper')
        box(0,7+s*8.34,7.3,21.59,.2,.29,'timber')
        box(s*10.74,7,7.3,.2,16.68,.29,'timber')
        box(2.88*s,0,3.3,.32,.94,6.63,'timber')
        lantern(2.88*s,-.681,3.18)
        banner(8.46*s,-.415,6.25,1.02,3.86)
    box(0,7,7.29,19,14,.18,'oak')
    solid([(-4.46,6.65),(4.46,6.65),(0,11.91)],-1.36,.99,'plaster')
    for s in (-1,1):
        bar((s*4.57,-1.44,6.6),(0,-1.44,12.06),.349,.31,'timber')
        bar((s*4.57,-.07,6.65),(0,-.07,12.13),.222,3.29,'slate')
        bar((s*4.57,-1.72,6.65),(0,-1.72,12.13),.098,.08,'gold')
    _hex(0,-1.414,8.49,1.953,'gold')
    _hex(0,-1.448,8.49,1.77,PETROL)
    _bee(-1.55,8.49,1.42)
    for i in range(-2,3):
        _hex(i*.761,-.446,5.819,.48,'gold')
        _hex(i*.761,-.463,5.819,.396,'timber')
    _cupola()


def _pot(x,y,z,k):
    cyl(x,y,z+.158,.139,.316,('glow',AMBER,STRAW)[k%3],8,.156)
    cyl(x,y,z+.325,.17,.094,'linen' if k%2 else 'red',8,.138)
    cyl(x,y,z+.373,.14,.025,'gold',8)
    box(x,y-.148,z+.176,.156,.032,.126,'linen')


def _press():
    # Hand press, upright spindle and comb frames, brass collecting tap.
    block(0,0,2.51,1.66)
    for s in (-1,1):
        for q in (-1,1): box(1.021*s,.652*q,.38,.28,.28,.76,'timber')
        box(s*1.04,0,1.877,.298,.398,2.32,'timber')
    box(0,0,.74,2.51,1.66,.182,'oak')
    box(0,0,2.92,2.64,.58,.244,'timber')
    cyl(0,0,1.255,.711,.864,'oak',14)
    for h in (.882,1.48,1.72): cyl(0,0,h,.749,.084,'iron',14)
    for i in range(14):
        t=tau*i/14
        box(.711*cos(t),.711*sin(t),1.224,.052,.048,.701,'pine',t)
    cyl(0,0,1.75,.62,.21,'pine')
    cyl(0,0,2.592,.113,1.788,'iron',10)
    for i in range(7): cyl(0,0,1.939+i*.129,.152,.051,'gold',8)
    beam((-.91,0,3.245),(.91,0,3.245),.073,'oak')
    beam((0,-.6,1.11),(0,-1,1.1),.082,'gold')
    beam((0,-1,1.1),(0,-1,.91),.076,'gold')


def _inside():
    box(0,6.29,.047,3.16,12.1,.021,PETROL)
    for s in (-1,1):
        for t in (.97,1.43):
            box(t*s,6.29,.061,.061,12.09,.012,'gold')
    for i in range(8):
        a=i*1.43+.9
        cyl(0,a,.068,.412,.012,'gold',6)
        cyl(0,a,.078,.335,.011,'navy',6)
        cyl(0,a,.087,.216,.011,'gold',6)
    for y in (1,4,7,10,13):
        box(0,y,6.81,18.26,.302,.45,'timber')
        for s in (-1,1):
            bar((s*8.94,y,4.33),(s*6.51,y,6.79),.323,.3,'timber')
    for y in (4,10):
        for x in (-4.2,4.2):
            beam((x,y,6.98),(x,y,4.65),.07,'iron')
            cyl(x,y,4.614,.978,.137,'gold',6)
            cyl(x,y,4.531,.781,.049,'timber',6)
            for i in range(6):
                u=x+.903*cos(i*pi/3)
                v=y+.903*sin(i*pi/3)
                beam((u,v,4.61),(x,y,5.59),.028,'iron')
                cyl(u,v,4.878,.066,.41,'linen',6)
                ball(u,v,5.107,.05,.05,.116,'glow',6)
            lights.append((*atelier._world(x,y,4.32),855))
    for s in (-1,1):
        with frame(s*6.56,6.42,0,-s*pi*.5):
            _press()
        with frame(s*4.88,12.978):
            block(0,0,4.95,1.1)
            box(0,.302,1.49,4.95,.31,2.95,'timber')
            for x in (-2.407,0,2.407):
                box(x,-.066,1.49,.155,1.032,2.95,'oak')
            for i in range(5):
                box(0,-.085,.18+i*.672,4.95,1.083,.128,'oak')
            for i in range(4):
                for j in range(10):
                    _pot((j-4.5)*.457,-.254,.244+i*.672,i+j)
            box(0,-.081,3.02,5.22,1.16,.21,'pine')
            for k in range(3):
                _skep((k-1)*1.32,0,3.125,.926)
        with frame(s*5.22,2.82):
            block(0,0,2.43,1.21)
            for u in (-1,1):
                for v in (-1,1): box(u*.997,v*.411,.564,.12,.14,1.126,'timber')
            box(0,0,1.119,2.43,1.21,.141,'oak')
            _skep(-.491,0,1.19,.901)
            for k in range(3): _pot(.348+k*.285,.15,1.19,k)
            box(.62,-.27,1.254,1.05,.338,.111,'linen',.11)
    block(0,10.59,5.914,1.42)
    box(0,10.59,.63,5.91,1.42,1.26,'timber')
    box(0,10.59,1.297,6.16,1.62,.183,'oak')
    for i in range(9):
        _hex((i-4)*.62,9.87,.73,.336,'gold')
        _hex((i-4)*.62,9.853,.73,.256,AMBER if i%3 else WAX)
    for s in (-1,1):
        for k in range(4):
            _pot(s*(1.56+k*.398),10.51,1.39,k)
        lantern(1.16*s,10.5,1.681)
    box(0,10.5,1.442,1.19,.689,.101,'red',.16)
    box(0,10.5,1.522,1.045,.662,.091,'linen',.16)
    # Reverse emblem faces the guests as they leave.
    with frame(0,.34,0,pi):
        _hex(0,-.03,5.53,1.109,'gold')
        _hex(0,-.048,5.53,1.016,PETROL)
        _bee(-.055,5.53,.79)
    lights.append((*atelier._world(0,9.37,3.64),542))


def _apiary(x,y,a,n=5):
    with frame(x,y,0,a):
        block(0,0,n*1.23,1.025)
        for sign in (-1,1):
            for t in (-1,1): box(sign*(n*.61-.2),.32*t,.32,.17,.17,.66,'timber')
        box(0,0,.638,n*1.23,1.02,.119,'oak')
        for i in range(n): _skep((i-(n-1)*.5)*1.22,0,.7,.95)


def _field(x,y,w,d,rng):
    for i in range(int(w*d*.47)):
        px=x+w*rng.uniform(-.5,.5)
        py=y+d*rng.uniform(-.5,.5)
        a=rng.uniform(0,tau)
        h=rng.uniform(.364,.914)
        for t in (a,a+1.54):
            garden._spray((px,py,-.042),t,1.494,.19,h*1.73,h,'#df6175')
        if i%4==0:
            garden._rosette(px,py,h*.721,.17,rng.choice(['linen',WAX,'flower','#d488ea']))


def build(manor,start):
    rng=random.Random(726)
    for j,(x,y,a) in enumerate([(-19,21,0),(-38,21,0),(17,-32,pi),(38,-32,pi)]):
        manor(start+j,x,y,a,8.3,8)
    group('County • Ambrose guildhall')
    with frame(27,26):
        _structure()
        _inside()
    group('County • Beeches village walks')
    for x,y,w,d in [(27,14.8,6,22.5),(-28,12.25,5,17.2),(27,-17.8,5,28.4),
                    (-19,18,3.6,6),(-38,18,3.6,6),(17,-28,4,8),(38,-28,4,8)]:
        box(x,y,-.034,w,d,.071,'gravel')
    for x,y,w,d in [(27,20,32,10),(-28,15,32,4),(27,-23,31,4)]:
        box(x,y,-.028,w,d,.08,'plaza')
    for s in (-1,1):
        for y in (11,19): garden.bed(27+s*6.9,y,0,7.66,1.84)
        garden.tree(27+s*13.33,19,0,1.24,0)
    garden.tree(-29.46,20,0,1.33,1)
    garden.tree(27,-29,0,1.31,3)
    group('County • Ambrose apiaries')
    for j in range(3):
        for k in range(3):
            _apiary(-47+14*k,-44+j*12,.16*sin(k+j))
    box(-31.5,-11.48,-.034,5.54,15.74,.079,'gravel')
    box(-17.41,-10.86,-.025,27.7,4.15,.08,'plaza')
    _apiary(-38.6,39.6,-.22)
    _apiary(14,54,.48)
    group('County • Ambrose meadows')
    for x,y,w,d in [(-32,-55,41,13),(-32,-37,42,6),(-32,-25,42,6),(-32,-15,41,5),
                    (-27,59,39,28),(25,60,42,30),(27,-55,44,20),(18,-12,11,13),
                    (39,-12,12,13),(-19,9,11,5),(-38,9,11,6),(13,8,12,4),(40,8,11,5)]:
        _field(x,y,w,d,rng)
    group('County • Blackwood rides')
    for s in (-1,1):
        for t in (-1,1):
            for i in range(49):
                h=rng.uniform(6.8,15.8)
                if i<24:
                    x=rng.uniform(8,55)
                    y=rng.uniform(73,83)
                else:
                    x=rng.uniform(50,56)
                    y=rng.uniform(9,78)
                fir(x*s,y*t,h)
    for x,y in [(-12,-10),(-43,42),(-25,39),(-13,37),(-8,47),(10,-19),(48,-32)]:
        fir(x,y,rng.uniform(8.2,12.8))
