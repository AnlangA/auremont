"""Auremont decorative floors and dark ashlar. Run with python3 art/floors.py.
Generates seamless 4 m plaza and basalt, 3 m marble inlaid pavement.
"""
import numpy as np
import materials as maps

S = 1024
smooth = maps.ease
noise = maps.noise


def tone(hex_string):
    return np.array(list(bytes.fromhex(hex_string)), np.float32)


def tint(col, other, factor):
    return col + (other - col) * factor[..., None]


def finish(name, rgb, h, tint_hex):
    rgb += tone(tint_hex) - rgb.mean(axis=(0, 1), dtype=np.float64)
    maps.store(name, rgb, h)


def rounds(x, y, r):
    """Signed interior distance to two perpendicular, worn paving joints."""
    return r - np.hypot(np.maximum(r - x, 0), np.maximum(r - y, 0)) + np.maximum(np.minimum(x, y) - r, 0)


def plaza():
    maps.field(S, 26167)
    u, v = maps.u, maps.v
    flake = noise(470)
    grit = noise(870)
    dust = noise(51)*.52 + noise(187)*.39 + flake*.21
    tide = noise(7)*.73 + noise(23)*.28
    x = u*S + .73*noise(17) + .29*noise(86) + .12*flake
    y = v*S + .82*noise(13) + .31*noise(87) + .13*grit
    # Each scallop springs from the meeting point of the two below it.
    pitch = S / 6
    radius = np.sqrt(2) * pitch

    def metric(row):
        dx = (x + (1 - row % 2) * pitch) % (2*pitch) - pitch
        dy = y - row*pitch
        return dx, dy, radius - np.hypot(dx, dy)

    row = np.floor(y / pitch).astype(np.int32)
    row -= np.int32(metric(row - 1)[2] >= 0)
    dx, dy, outer = metric(row)
    nearest = metric(row - 1)[2]
    r = np.hypot(dx, dy)
    phi = np.arctan2(dx, dy)
    # Consecutive radial courses stagger the joints. The last course has
    # warmer granite blocks and a narrow dark binding line.
    rings = 8
    course = np.floor(r / radius * rings).astype('i')
    run = radius / rings
    radial = (r/run - course)
    step = np.pi / np.maximum(1, np.rint((course + .5)*np.pi*.884))
    side = (phi / step + .5*(course%2)) % 1
    around = np.minimum(side,1-side) * step * r
    around = np.where(course==0,radius,around)
    across = np.minimum(1-radial, radial) * run
    across = np.where(course==0,run-r,across)
    around = np.minimum(around, -nearest)
    i = np.rint((x-dx) / pitch).astype('i') % 6
    j = row%6
    index = np.where(course==0,0,np.floor(phi/step+.5*(course%2))).astype('i') + 20
    salt = maps.rng.uniform(-1,1,(6,6,8,40,4)).astype('f')[j,i,course,index]
    p, q, s, t = np.moveaxis(salt,-1,0)
    d = rounds(around,across,5+1.3*p) - 1.28 - .27*s
    d -= np.maximum(0,dust + .23*grit - .56)*1.3
    d -= .43*flake + smooth((noise(88)+.14*grit-1.2)*1.7)*2.36
    rim = smooth((d + .81)*.61)
    shoulder = smooth((d + .27)/5.5)
    travertine = np.abs(noise(64,23,u+.0018*dust,v+.002*dust))
    gouge = np.exp(-travertine*4)*smooth(.6*noise(24))
    pits = smooth((grit+flake*.54-1.52)*1.76)
    moss = smooth((noise(27) + .4*dust + .37*flake - 1.18)*1.2)*(1-shoulder)
    h = (2.1 + t*.39)*shoulder + 1.19*rim
    h += .36*dust + .071*grit + .25*gouge - .35*pits
    h += .28*p*shoulder*(dx*.003 + radial)
    base = tint(tone('899099'),tone('c2a27d'),.5+.5*q)
    base = tint(base,tone('e3c295'),.56*np.float32(course==7))
    light = .91 + .102*p + .073*s + .052*dust + .037*grit + .035*tide - .15*pits + .088*gouge
    light += .087*np.exp(-((d-3.1)/1.5)**2)
    light += .09*maps.derivative(h,0) + .062*maps.derivative(h,1)
    stone = base * (light*(.8+.2*shoulder))[...,None]
    sand = tone('62553f') * (1+.13*dust+.11*grit)[...,None]
    rgb = tint(sand,stone,rim)
    rgb = tint(rgb,tone('465131'),.72*moss)
    finish('plaza',rgb,h,'aa9d8b')


def basalt():
    maps.field(S, 7021)
    u, v = maps.u, maps.v
    coarse = noise(7)*.54 + noise(14)*.233
    grain = noise(650)
    grit = noise(941)
    pits = noise(230)*.61 + .39*grit
    chip = noise(81)*.46 + .45*noise(141) + .27*grain
    cloud = .86*noise(23) + chip*.54 + coarse
    x = u*S + 2.8*noise(13,17) + noise(63)*1.2 + .41*pits
    y = v*S + 2.95*noise(22,9) + noise(57)*1.05 + .34*grain
    # Offset, variable height courses with random split half-heights.
    bounds = np.array([0,.097,.248,.374,.551,.654,.756,.91,1.],dtype='f')
    row = np.searchsorted(bounds,y%S/S)-1
    hx = np.zeros_like(x)
    hy = np.zeros_like(y)
    tile = np.zeros_like(row)
    for j in range(8):
        idx=row==j
        count = maps.rng.integers(4,7)
        edge=(np.arange(count+1)+maps.rng.uniform(-.31,.31,count+1))/count
        edge[-1]=edge[0]+1
        t=(x[idx]/S-edge[0])%1+edge[0]
        column=np.searchsorted(edge,t)-1
        hx[idx] = S*np.minimum(t-edge[column],edge[column+1]-t)
        q = (y[idx]%S/S - bounds[j])/(bounds[j+1]-bounds[j])
        split = maps.rng.choice([1.,1.,.43,.61],count)[column] if bounds[j+1]-bounds[j]>.12 else 1.
        hy[idx] = np.minimum(np.minimum(q,1-q),np.abs(q-split))*S*(bounds[j+1]-bounds[j])
        tile[idx] = 20*j + 2*column + (q>split)
    a,b,c=maps.rng.uniform(-1,1,(3,160)).astype('f')[:,tile]
    d=rounds(hx,hy,13+4.2*c)
    damaged = smooth((chip-.45+cloud*.25)*1.05)
    d-=1.9+4.55*damaged+.89*grain+1.47*pits
    face=smooth((d+1.12)*.42)
    edge=smooth((d-.84)/8)
    relief=smooth((d+.9)/20)
    flake=smooth(1.7*(noise(59)+chip*.47-.76))
    vein=noise(17,19,u+.0042*chip,v+.0042*cloud)
    seam=np.exp(-np.abs(vein*16))*smooth((noise(22)-.17)*1.41)
    scratch=noise(248,25,u+.003*cloud+v*.25,v)
    # Chisel nicks and mineral inclusions interrupt the stratified stone.
    fleck=smooth(2.18*(grit+pits*.48-1.21))
    pin=smooth(1.26*(grain-.13*chip-1.35))
    h=(1.87+1.13*a)*relief+1.99*edge+1.3*face
    h+=.32*cloud+.09*grain+.08*grit-.44*damaged-.39*pin-.83*seam
    h+=.39*flake+.19*scratch*(1-relief)+.16*pits
    light = .81+.086*edge+.13*relief+.12*b+.055*a+.053*grain+.054*grit
    light+=.078*cloud-.11*pin+.21*fleck+.11*flake-.37*seam+.11*scratch*(1-relief)
    light+=.092*maps.derivative(h,1)+.135*maps.derivative(h,0)
    rgb = tint(tone('4d5156'),tone('796753'),.5+c*.45)*light[...,None]
    rgb=tint(tone('423e38')*(1+.14*grit+.085*cloud)[...,None],rgb,face)
    body=noise(9)+.56*noise(34)+.3*noise(109)+.26*grit+.47*(1-relief)
    growth=smooth((body-1.55)*1.3)
    lichen=tint(tone('4a4f30'),tone('bbb976'),.32+.5*chip+.32*grain)
    h+=growth*.62
    rgb=tint(rgb,lichen,growth*.76)
    finish('basalt',rgb,h,'645e58')


def marble():
    maps.field(S,3917)
    u,v=maps.u,maps.v
    grit=noise(685)
    dust=noise(139)*.35+noise(312)*.28+.24*grit
    bed=noise(7)*.77+noise(25)*.38+noise(67)*.21+dust*.28
    bend=noise(4)*.66 + noise(11)*.27 + noise(32)*.14 + noise(98)*.065 + dust*.053
    grain=noise(8,5,u+.125*bend,v+.054*bed)
    rim=np.abs(grain)+.019*grit
    vein=(np.exp(-rim*26)*.37+np.exp(-rim*8)*.26 + np.exp(-rim*2)*.43)
    groove=noise(23,12,u+.057*bend,v+.032*bed)
    fissure=np.exp(-np.abs(groove)*22)*smooth((bed+.6)*.71)
    fleck=smooth((grain+grit*.48-1.35)*1.03)
    # Large chamfered squares. Diamond plaques straddle all four corners.
    n=3
    size=S/n
    x,y=np.abs((u*n+.5)%1-.5)*size,np.abs((v*n+.5)%1-.5)*size
    i,j=np.floor(u*n).astype('i')%n,np.floor(v*n).astype('i')%n
    a=maps.rng.uniform(-1,1,(n,n)).astype('f')[j,i]
    edge=np.minimum(x,y)
    r=(x+y)/np.sqrt(2)
    dx=np.abs(x-y)/np.sqrt(2)
    outer=64
    d=np.where(r<outer,outer-r,np.minimum(edge,r-outer))
    d+=.15*dust
    base=tint(tone('f4e9d4'),tone('d7b88c'),.38+.11*bed+.3*vein-.26*a)
    light=1+.017*bed+.016*dust+.011*grit-.17*vein-.19*fissure+.026*fleck
    light+=.024*a
    stone=base*light[...,None]
    green=tone('2c4e4b')*(.93+.13*bed+.47*vein+.43*fissure+.041*grit)[...,None]
    brass=tone('c38f36')*(.94+.05*dust+.067*grit+.12*vein)[...,None]
    stone=tint(stone,green,smooth((outer-r)+.45))
    # Twin lines circling the chamfers, each linked across the corner.
    accent=np.minimum(np.abs(d-8)-1.95,np.abs(d-14)-.62)
    point=np.minimum(np.maximum(np.minimum(x,y)-7+np.maximum(x,y)*.156,np.maximum(x,y)-44),
                     np.maximum(dx-7+r*.17,r-42))
    gilt=np.minimum(accent,np.minimum(point,np.hypot(x,y)-10))
    inlay=smooth(.5-gilt)
    stone=tint(stone,brass,inlay)
    grout=smooth((1.4-d)*.82)
    stone=tint(stone,tone('88705d'),.89*grout)
    h=.55*smooth((d-.21)*.61)+.37*smooth(d*.22)+.105*inlay+.04*grit+.057*bed-.083*vein
    edge_shine=.11*maps.derivative(h,1)+.19*maps.derivative(h,0)+.04*np.exp(-((d-2.41)*.89)**2)
    rgb=stone*(1+edge_shine)[...,None]
    finish('marble',rgb,h,'ded0b7')


if __name__=='__main__':
    for fn in (plaza,basalt,marble):
        fn()
