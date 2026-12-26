"""Generate Auremont's repeatable surface maps with python3 art/materials.py.
Dependencies are numpy and Pillow. All fields live on a 2D torus, including
the mortar joints, wood knots and individual grass blades. The horizontal
image axis is +U and the vertical screen axis points in the -V direction.
"""
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / 'maps'


def ease(t):
    x = np.clip(t, 0, 1)
    return x*x*(3-2*x)


def field(size, seed):
    global res, rng, u, v
    res = size
    rng = np.random.default_rng(seed)
    grid = (np.arange(size, dtype=np.float32) + .5) / size
    u, v = np.meshgrid(grid, grid)


def noise(w, h=None, x=None, y=None):
    """Smoothed random lattice with wrapped boundaries, approx unit variance."""
    h = h or w
    z = rng.normal(size=(h, w)).astype('f')
    x = (u if x is None else x) * w
    y = (v if y is None else y) * h
    i, j = np.floor(x).astype('i'), np.floor(y).astype('i')
    a, b = ease(x-i), ease(y-j)
    i0, i1, j0, j1 = i%w, (i+1)%w, j%h, (j+1)%h
    t = ((1-a)*z[j0,i0] + a*z[j0,i1])*(1-b)
    t += ((1-a)*z[j1,i0] + a*z[j1,i1])*b
    return t.astype('f')*1.35


def derivative(arr, axis):
    return .5*(np.roll(arr, -1, axis) - np.roll(arr, 1, axis))


def save(name, tint, luminance, warmth, height):
    """Store sRGB albedo with hand-painted highlights and tangent-space normals.
    Heights are in texels. Correct only the global exposure to align materials.
    """
    base = np.array(list(bytes.fromhex(tint)), dtype='f')
    t = np.expand_dims(warmth, 2)*np.array([1, .18, -.88], dtype='f')
    rgb = base * np.expand_dims(luminance, 2) + t
    rgb += base-rgb.mean(axis=(0, 1), dtype='d')
    store(name, rgb, height)


def store(name, rgb, height):
    nx, ny = -derivative(height, 1), derivative(height, 0)
    nz = 1 / np.sqrt(nx**2 + ny**2 + 1)
    normal = np.stack((nx*nz, ny*nz, nz), 2)
    for suffix, raw in (('', rgb), ('_n', (normal+1)*127.5)):
        px = np.uint8(np.clip(np.rint(raw), 0, 255))
        Image.fromarray(px).save(OUT / f'{name}{suffix}.png', compress_level=4)
    print(f'{name:8} {res} x {res}', flush=True)


def courses(rows, columns, x, y, jitter, running_bond=False):
    """Variable-length blocks; signed distances to the edges in texels."""
    offset = (np.arange(rows+1) + rng.uniform(-.45,.45,rows+1)*jitter)/rows
    offset[-1] = offset[0]+1
    y = (y - offset[0]) % 1 + offset[0]
    row = np.searchsorted(offset, y) - 1
    dy = np.minimum(offset[row+1]-y, y-offset[row])*res
    dx = np.zeros_like(x)
    stone = np.zeros_like(row)
    for j in range(rows):
        idx = row == j
        n = rng.integers(*columns)
        shift = .5*(j%2) if running_bond else rng.uniform()
        edges = (np.arange(n+1) + shift + rng.uniform(-1,1,n+1)*jitter)/n
        edges[-1] = edges[0]+1
        s = (x[idx]-edges[0])%1 + edges[0]
        index = np.searchsorted(edges, s) - 1
        dx[idx] = np.minimum(s-edges[index], edges[index+1]-s)*res
        stone[idx] = j*columns[1] + index
    return dx, dy, stone


def masonry(name, tint, rows, columns, jitter, warp, joint, radius, relief, shadow):
    dust = noise(42)*.58 + noise(99)*.3 + noise(270)*.19
    freckles = noise(520)
    chips = noise(190)
    broad = noise(9)
    x = u + warp*(noise(9, 15)+.38*noise(47)+.16*noise(137)+.06*noise(325))/res
    y = v + warp*(noise(15, 9)+.36*noise(47)+.18*noise(137)+.08*noise(325))/res
    dx, dy, index = courses(rows, columns, x, y, jitter, name == 'stone')
    variation = rng.uniform(-1,1,(3,rows*columns[1])).astype('f')[:,index]
    rad = radius * (1+.35*variation[0])
    d = rad - np.hypot(np.maximum(rad-dx, 0), np.maximum(rad-dy, 0))
    d -= joint*(1+.18*variation[2]) + .8*np.maximum(.75*chips + dust - 1, 0)
    # Erosion follows the softer seams of limestone. Oxidation and grunge
    # gather where water seeps under a block or into an existing cavity.
    seed = rng.bit_generator.state
    fine = noise(815)
    chips_field = noise(88) + .37*chips + .23*fine
    damage = ease((chips_field + .42*dust - 1)*.91)
    lip = ease((12-d)/9)
    gouge = ease((noise(41)+.28*chips_field+.13*fine-1.2)*1.49)
    d -= lip*(2.7*damage + .68*freckles + 4.2*gouge)
    runoff = noise(61,9)*.68 + noise(146,17)*.35 + noise(337,26)*.17
    patina = noise(15)*.65 + .37*noise(29) + dust*.41 + fine*.19
    stain = ease((patina*.68 + runoff*.48 + .69*lip - .37)*.85)
    masks = ease((noise(13,24)+.48*patina-1.22)*1.53)
    seams = noise(14,17,u+.006*dust+.0007*chips,v+.002*dust)
    cracks = np.exp(-np.abs(seams)*16)*masks
    rng.bit_generator.state = seed
    # Inner edges erode at a different rate to the bevel above the mortar.
    blend = ease((d+1.2)/2.6)
    roll = ease((d+.95)/(radius*.73 + 1.7))
    bevel = ease((d+2)/(radius*1.8 + 2.3))
    ao = .42*blend + .36*roll + .22*bevel
    height = relief * (.47*roll + .26*bevel + .27*blend)
    height += dust * .24 + (chips+freckles)*.052
    height += roll * (variation[0]*.37 + noise(23)*.14)
    # Small cavities and fossil seams in the faces of individual stones.
    pits = ease((chips+.55*freckles-1.65)*1.6)
    height -= pits*.27 + .52*damage + .43*cracks + .26*gouge
    height += .099*fine + .25*patina + .13*chips_field + lip*.139*freckles
    vein_field = noise(18,28,u+.003*dust,v-.004*dust)
    vein = np.exp(-np.square(vein_field*5))*ease(dust*.92)
    hue = 4*variation[2]*blend + 1.8*broad + dust
    hue += 3*runoff + 3.2*patina + 4.7*stain
    sun = .056*derivative(height, 1)+.092*derivative(height, 0)
    lum = 1 - shadow*(1-ao) + sun + .08*variation[1]*blend
    lum += .021*broad + .029*dust + .017*freckles - .081*pits - .043*vein
    lum += .05*np.exp(-((d-radius*.68)/1.45)**2)
    lum += .031*fine + .032*chips_field - .094*stain - .085*damage - .24*cracks
    lum += .021*patina - .042*gouge - .068*lip*ease(dust)
    save(name, tint, lum, hue, height)


def shingle(name, tint):
    cols, rows = 10, 12
    sx, sy = res/cols, res/rows
    x = u*cols + .012*noise(14, 13) + .003*noise(90)
    y = v*rows + .036*noise(10, 20) + .011*noise(60)
    row = np.floor(y).astype('i')
    ty = y-row
    var = rng.uniform(-1, 1, (3, rows, cols)).astype('f')

    def piece(line):
        xx = x + .5*(line%2)
        col = np.floor(xx).astype('i')
        diff = np.abs(2*(xx-col)-1)
        # Truncated arc meets the short straight vertical side of each scale.
        sag = .64 * (np.sqrt(1-.92*diff**2) - np.sqrt(.08))
        return (1-diff)*sx*.5, sag, var[:,line%rows,col%cols]

    edge, arc, color = piece(row)
    above_edge, above_arc, above_color = piece(row-1)
    overlap = (above_arc-ty)*sy
    mx = np.where(overlap>0, above_edge, edge)
    my = np.where(overlap>0, overlap, (1+arc-ty)*sy)
    age, variant, warmth = np.where(overlap>0, above_color, color)
    shadow = np.where(overlap>0, 0, np.exp(overlap/3.8))
    seam = ease((mx-.1)/1.55)
    lip = ease(my/1.5)
    level = np.where(overlap>0, ty+1, ty)
    flecks = noise(116, 256)
    grain = noise(40,24)*.54 + noise(80,34)*.34 + flecks*.25
    height = level*1.72 + age*.24 + grain*.16 - .91*(1-seam) - .73*(1-lip)
    light = .155*np.exp(-((my-1.6)/.92)**2)
    lum = .88 + level*.21 + .11*variant + .027*age + .044*grain
    lum += light - .32*shadow - .33*(1-seam) - .16*(1-lip) + .021*flecks
    lum += .023*noise(6,9)
    seed = rng.bit_generator.state
    dust = noise(433)
    chip = ease(.96*(noise(137)+.71*dust-1.11))
    edge_age = ease((6-np.minimum(mx,my))/5)
    drip = noise(66,13)*.55 + noise(143,29)*.38 + noise(333,54)*.25
    oxidation = ease(.81*(grain+drip*.56+.73*noise(21)+.29*dust-1.1))
    lichen = oxidation*(.21+.79*edge_age)
    h = (.69*chip+.29*grain)*edge_age
    height += .122*drip + .086*dust + .21*oxidation - h
    lum += .041*drip + .046*dust + .04*grain + .052*variant
    lum += .16*lichen - .109*h - .11*edge_age*chip
    rng.bit_generator.state = seed
    save(name, tint, lum, warmth*4+2*grain+7.8*lichen+2.4*oxidation, height)


def wood(name, tint, planks=False):
    warp = .0018*noise(3, 5) + .0013*noise(6, 14) + .00023*noise(28, 58)
    knot = np.zeros_like(u)
    for x, y in rng.random((14 if planks else 6, 2)):
        sx = (u-x+.5)%1-.5
        sy = (v-y+.5)%1-.5
        dist = np.hypot(sx*40, sy*135)
        warp += np.exp(-np.square(dist/2.7)) * sy * .8
        knot += np.exp(-dist**2) * (.22 + .19*np.cos(dist*11))
    sy = v + warp
    fibers = noise(11, 255, u, sy)
    rays = noise(45, 220, u, sy)
    stripes = np.sin((sy*96 + .7*noise(5,14,u,sy))*np.pi*2)
    vein = ease((stripes+.24*fibers-.61)*1.9)
    curl = noise(6, 54, u, sy) + .44*noise(27, 90, u, sy)
    grain = .061*fibers + .036*rays + .052*curl - .075*vein - knot
    height = grain * 1.27
    lum = 1 + grain + .037*noise(8, 19)
    hue = curl*2
    if planks:
        dx, dy, plank = courses(14, (2,4), u+.0007*noise(15,56), v+.0005*noise(32), .26)
        shift, variety = rng.uniform(-1, 1, (2, 14*4))[:,plank]
        edge = np.minimum(dx, dy)
        grout = 1-ease((edge-.42)/1.5)
        ridge = np.exp(-((edge-2.45)/1.13)**2)
        bolt = np.hypot(dx-7, dy-11)
        nail = 1-ease((bolt-1.65)/.85)
        edge_light = ease((bolt-1.78)/.9) - ease((bolt-2.65)/.88)
        height += shift*.27 + .05*ridge - 1.74*grout - .68*nail
        lum += shift*.105 + .081*ridge - .5*grout - .5*nail + .067*edge_light
        hue += 4*variety
    save(name, tint, lum, hue, height)


def meadow(name, tint, grass):
    # Rasterize sparse blade tips and small stones by scattering a local
    # footprint around random points. Modulo both axes for boundary crossings.
    n = 16400 if grass else 7500
    px, py = rng.integers(0, res, (2, n))
    phi = rng.normal(1.18, .68, n) if grass else rng.uniform(-np.pi,np.pi,n)
    cs, sn = np.cos(phi), np.sin(phi)
    length = rng.uniform(1.6, 4.8, n) if grass else rng.uniform(.9,3.65,n)
    width = length*rng.uniform(.14,.41,n) if grass else length*rng.uniform(.49,.94,n)
    tinting = rng.uniform(-.14, .17, n)
    bed = noise(6)*.56 + noise(13)*.29 + noise(42)*.24 + noise(103)*.16
    details = noise(242)
    hit = np.zeros_like(u)
    chroma = np.zeros_like(u)
    for ix in range(-5,6):
        for iy in range(-5,6):
            a, b = (ix*cs+iy*sn)/length, (-ix*sn+iy*cs)/width
            if grass:
                b = b*(1-.52*a)
            dist = np.sqrt(a*a+b*b)
            coverage = ease((1.22-dist)*2.25)
            value = coverage * (tinting - .052*a)
            np.maximum.at(hit, ((iy+py)%res, (ix+px)%res), coverage)
            np.add.at(chroma, ((iy+py)%res, (ix+px)%res), value)
    strength = 1 if grass else .66
    height = hit*(.42 if grass else .72) + .095*details + .5*bed
    lum = 1 + strength*(.107*bed + .04*details + chroma) + .054*derivative(height,0)
    save(name, tint, lum, 4.5*bed + 13*chroma, height)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    field(1024, 3387)
    masonry('stone', 'd6be99', 11, (5,7), .19, 1.1, 1.65, 5.5, 2.7, .28)
    masonry('rock', '887d71', 9, (4,7), .32, 3.1, 2.2, 11, 4.5, .42)
    masonry('paving', 'b6a995', 22, (12,16), .24, 1.27, 1.4, 7.8, 3.2, .42)
    wood('floor', '986439', True)
    field(512, 812)
    for name, tint in [('slate', '2f4b69'), ('blue', '486884'), ('tile', 'aa4e31')]:
        shingle(name, tint)
    wood('oak', '95603d')
    meadow('grass', '83964c', True)
    meadow('gravel', 'ceb893', False)


if __name__ == '__main__':
    build()
