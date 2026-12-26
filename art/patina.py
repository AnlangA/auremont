"""Generate the handworked, aged detail materials. Run with python3 art/patina.py.
Requires NumPy and Pillow. Each colour and normal pair tiles in both directions.
"""
import numpy as np
import materials as m
from materials import noise, ease, derivative, save


def strata(f, octaves=5, decay=.58):
    """Octaves of periodic rock or oxide inclusions."""
    return sum(decay**k * noise(f*2**k) for k in range(octaves))


def voronoi(x, y, cols, rows):
    """Periodic nearest and second-nearest squared distances to impact sites."""
    x, y = x*cols, y*rows
    i, j = np.floor(x).astype('i'), np.floor(y).astype('i')
    u, v = x-i, y-j
    offsets = m.rng.uniform(.07,.93,(2,rows,cols)).astype('f')
    nearest = second = np.full_like(x, 3)
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            a,b = offsets[:,(j+dy)%rows,(i+dx)%cols]
            t = (a+dx-u)**2 + (b+dy-v)**2
            second = np.minimum(second,np.maximum(nearest,t))
            nearest = np.minimum(nearest,t)
    return nearest, second


def scratches(n):
    # Knife scratches or saw strokes, spanning the torus at arbitrary angles.
    x,y = m.rng.integers(0,m.res,(2,n))
    theta = m.rng.random(n)*np.pi
    length = m.rng.integers(3,39,n)
    dst = np.zeros_like(m.u)
    for k in range(39):
        t = k/length
        u, v = x+k*np.cos(theta), y+k*np.sin(theta)
        i, j = np.floor(u).astype('i'), np.floor(v).astype('i')
        for di in (0,1):
            for dj in (0,1):
                w = (1-np.abs(u-i-di))*(1-np.abs(v-j-dj))
                np.maximum.at(dst, ((j+dj)%m.res,(i+di)%m.res), w*4*t*(1-t))
    return dst


def timber():
    x,y = m.u,m.v
    warp = noise(4,7)*.0025 + noise(9,22)*.00083 + noise(26,95)*.00028
    knots = np.zeros_like(x)
    for cx,cy in m.rng.random((19,2)):
        dx,dy = (x-cx+.5)%1-.5, (y-cy+.5)%1-.5
        r = np.hypot(dx*35,dy*83)
        warp -= .77*dy*np.exp(-.24*r*r)
        knots += np.exp(-1.25*r*r)*(.3+.26*np.cos(r*12))
    z = y+warp
    fiber = noise(16,495,x,z)
    veins = noise(7,177,x,z)+.46*noise(19,327,x,z)
    late = ease((np.sin((z*97 + noise(4,18,x,z)*.56)*np.pi*2)-.23)*1.5)
    grain = .058*veins + .075*fiber + .059*noise(118,448,x,z) - .089*late
    split = ease((-veins-.26*fiber-1.64)*1.47)
    pores = ease((noise(164,480,x,z)-1.43)*1.65)
    sunbleach = ease((noise(4,28)+.53*noise(21,78)+.14*noise(119)-.5)*.86)
    tool = scratches(1290)
    tone = .95 + grain + .098*noise(5,61,x,z) - .34*split - .175*pores - knots
    tone += .18*sunbleach + tool*.205 + .053*noise(717)
    relief = grain*1.69 - .84*split - .22*pores - .29*tool - .67*knots
    save('timber','4b3028',tone,1.7*veins-5*sunbleach,relief)


def bark():
    warp = .008*noise(7,6) + .003*noise(28,21) + .0013*noise(72,42)
    x = m.u+warp
    y = m.v+.011*noise(15,7)
    first, second = voronoi(x,y,23,7)
    fissure = np.exp(-7*(second-first))
    groove = ease((noise(45,10,x,y)+.48*noise(97,16,x,y)-.57)*1.15)
    ridges = noise(139,32,x,y)*.66 + .38*noise(226,47,x,y)+.26*noise(263)
    rough = strata(16,4)
    moss = ease(.72*(strata(7,5,.68)-1.28))
    height = -.74*first - 1.63*fissure - .87*groove + .37*ridges + .3*rough
    tone = 1-.42*fissure-.285*groove+.135*ridges+.1*rough+.16*moss+.06*noise(385)
    save('bark','644533',tone,3*rough-11*moss,height)


def masonry(name,tint):
    large = strata(4,7,.65)
    medium = strata(27,4)
    sand = noise(365)
    matter = noise(123,81)+.62*sand
    inclusions = ease((matter+medium*.37-1.65)*1.75)
    streaks = noise(54,6)*.49 + noise(117,9)*.37 + noise(251,21)*.21
    staining = ease((large*.75 + medium*.29 + streaks*.53 - .59)*.75)
    hatch = noise(182,27,m.u+.39*np.sin(m.v*np.pi*2)/4,m.v)
    # Orient the tooth marks of the stone cutter slightly off axis.
    tooth = hatch*ease(.45*noise(13,10)+.18)
    fossil = np.exp(-(9*(noise(9,12,m.u+medium*.003,m.v+matter*.001)+.49))**2)
    fossil *= ease(.86*medium)
    lum = 1 + .032*large + .027*medium + .03*sand - .08*staining
    lum += .037*tooth - .14*inclusions - .053*fossil
    height = .23*large+.19*medium + .074*sand + .18*tooth -.29*inclusions-.12*fossil
    save(name,tint,lum,1.8*large+2.5*staining+.89*medium,height)


def plaster():
    stucco = strata(8,7,.65)
    trowel = noise(7,18)*.64 + noise(11,57)*.28 + .15*noise(35,149)
    grains = noise(719)
    flecks = noise(265)
    pores = ease((flecks+.63*grains-1.28)*1.26)
    dirt = ease((.56*stucco+.54*noise(32,5)+.33*noise(174,8)-.37)*.85)
    flake = ease((.88*stucco+.35*flecks+grains*.19-1.96)*2.8)
    crack_warp = .002*noise(27)+.00072*noise(86)+.00024*flecks
    a,b = voronoi(m.u+crack_warp,m.v+crack_warp,11,13)
    fracture = np.exp(-68*(b-a))*ease((stucco-1.32)*1.16)
    h = .42*stucco+.43*trowel+.12*grains+.107*flecks-.21*pores-.81*flake-.77*fracture
    lum = .995+.013*stucco+.016*trowel+.018*grains-.058*pores-.091*dirt-.13*flake-.33*fracture
    save('plaster','eae6dc',lum,dirt*4.5+7.8*flake+stucco,h)


def metals():
    for name,hexcode in [('copper','468783'),('iron','302e35'),('gold','edb347')]:
        specks = noise(329)
        oxide = strata(5,6,.7)+.14*specks
        roll = strata(17,4,.65)
        attrition = scratches(460)
        flecks = ease((noise(233)+specks*.4-1.44)*1.34)
        pits = ease((oxide-.88)*1.3)
        if name == 'copper':
            wear = ease((-oxide*.83+.29*roll+.31*specks-.85)*1.15)
            lum = 1+.11*oxide+.055*roll+.044*specks-.18*wear-.22*flecks-.09*pits
            warmth = -2*oxide+45*wear+9*flecks+attrition*33
            relief = .28*oxide+.13*roll+.064*specks-.25*flecks-.22*attrition
        else:
            count = 25 if name=='iron' else 43
            a,b = voronoi(m.u+.0014*roll,m.v+.00081*oxide,count,count)
            dents = np.minimum(a*.86,.52)-.075*np.exp(-7.3*(b-a))
            amp = 1 if name=='iron' else .45
            lum = 1+amp*(.067*oxide+.053*roll+.048*specks+.11*dents-.19*flecks-.21*pits+.38*attrition)
            warmth = (4*oxide+13*pits-3*attrition)*amp
            relief = amp*(1.95*dents+.14*roll+.043*specks-.17*flecks-.19*attrition)
        save(name,hexcode,lum,warmth,relief)


def brocade():
    # Repeating ogee with paired fronds and a lily, woven on a diagonal twill.
    x,y = m.u*5,m.v*4
    thread = np.sin((m.u*101+m.v*95)*np.pi*2)*np.cos(m.v*124*np.pi*2)
    slub = noise(4,182)*.57 + noise(209,9)*.48
    def motif(x,y):
        a,b = np.abs((x+.5)%1-.5), (y+.5)%1-.5
        rim = np.abs(a-.125*(1+np.cos(2*np.pi*b)))
        stroke = ease((.018-rim)/.011)
        blade = ease((.058-a-.34*np.abs(b+.14))*79)*ease((.15-b)*74)
        foot = ease((.044-a-.54*np.abs(b-.15))*70)
        stem = ease((.017-a)*63)*ease((.15-np.abs(b))*35)
        crown = ease((.021-np.abs(b-.064)-a*.069)*85)*ease((.093-a)*84)
        petal = ease((.029-np.abs(a-.11+.092*np.sin(b*19)))*76)*ease((.098-np.abs(b+.044))*51)
        tip = ease((.03-np.hypot(a-.19,b+.05))*43)
        tail = ease((.018-np.abs(a-.104+.074*np.cos((b-.068)*34)))*62)*ease((.035-np.abs(b-.111))*54)
        berry = ease((.024-np.hypot(a,b-.29))*54)
        return np.maximum.reduce([stroke,foot,blade,tip,stem,crown,petal,tail,berry])
    damask = np.maximum(motif(x,y),motif(x+.5,y+.5))
    relief = .155*thread+.061*slub+.33*damask
    lum = 1+.042*thread+.032*slub+.04*noise(17,8)+.16*damask
    # A small amount of old gold silk in the raised pattern.
    tint = np.array([163,25,45],dtype='f')
    rgb = tint*lum[:,:,None] + (damask*(1+.16*thread))[:,:,None]*np.array([12,56,8])
    m.store('red',rgb,relief)


def build():
    m.OUT.mkdir(parents=True,exist_ok=True)
    m.field(1024,823)
    timber()
    plaster()
    m.field(512,194)
    masonry('light','eed9af')
    masonry('shade','a28c76')
    metals()
    bark()
    brocade()


if __name__ == '__main__':
    build()
