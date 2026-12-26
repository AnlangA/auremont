"""Auremont coloured lime renders, woven textiles and Scots pine.
Run python3 art/finishes.py from the project root with Pillow and NumPy.
Coordinates are periodic in both axes. Height fields are in texels.
"""
import numpy as np
import materials as m
from materials import ease, noise
from atelier import palette

TAU = np.pi * 2


def colour(key):
    return np.asarray(list(bytes.fromhex(palette[key])), dtype='f')


def finish(name, colour_field, height):
    """Preserve the original design tint even where ornament changes the dye."""
    rgb = colour_field.astype('f')
    rgb += colour(name) - rgb.mean((0, 1), dtype='d')
    m.store(name, rgb, height)


def stucco(name, seed):
    m.field(1024, seed)
    u, v = m.u, m.v
    brush = noise(4, 17)*.66 + noise(7, 43)*.34
    coarse = noise(6)*.62 + noise(11)*.42 + noise(34)*.34
    sand = noise(244)*.8 + noise(743)*.49
    lime = .57*noise(23) + .46*noise(67) + .35*noise(135) + .25*sand
    # Moisture follows vertical runnels in the soft mortar. Hairline cracks
    # widen and crumble in the areas where the colour wash is lifting.
    uw = u + .003*noise(7, 12) + .0012*noise(21, 43)
    runoff = .68*noise(66, 6, uw, v) + .33*noise(154, 14, uw, v) + .16*noise(321, 17, uw, v)
    stain = ease(.61*coarse + .41*runoff + .18*lime - .39)
    soil = ease(.39*noise(21) + .32*coarse + .31*lime + .13*sand - .52)
    fleck = ease((.83*lime + .42*sand + .14*coarse - 1.61)*1.45)
    pit = ease((.78*noise(420) + .29*lime + .35*sand - 1.58)*1.16)
    warp = .005*noise(22) + .0017*noise(58) + .00076*noise(126) + .0003*sand
    a = noise(9, 7, u+warp, v-warp*.69)
    b = noise(21, 17, u-warp*.66, v+warp*.68)
    fissure = np.exp(-np.abs(a)*54) + .72*np.exp(-np.abs(b)*29)*ease(.66 - abs(a)*1.85)
    fissure *= ease(.78*coarse + .51*stain + .30*lime - 1.10)
    flake = ease((.64*coarse + .34*lime + .23*brush + .14*sand + .43*fissure - 1.58)*2.9)
    # Soft arcs left by the float. Scratch marks break up the large motifs at
    # walking distance without introducing a preferred diagonal to the wall.
    float_marks = np.sin(TAU*(noise(4, 8)*.95 + .053*brush + .043*lime))
    float_marks *= ease(.74*noise(10) - .23)
    lum = 1 + .017*coarse + .014*brush + .013*lime + .019*sand + .012*float_marks
    lum -= .102*stain + .055*soil + .113*pit + .26*fissure
    rgb = lum[..., None]*colour(name)
    bleached = .17*fleck + .58*flake + .075*ease(coarse*.65 - .48)
    rgb += bleached[..., None]*(np.array([218, 201, 174], dtype='f') - rgb)
    rgb += np.array([-9., -5., -3.], dtype='f')*soil[..., None]
    height = .42*coarse + .28*brush + .17*lime + .112*sand + .11*float_marks
    height -= .44*pit + .19*fleck + .87*flake + .79*fissure
    finish(name, rgb, height)


def damask(name, seed):
    m.field(512, seed)
    u, v = m.u, m.v
    # Warp and weft pass alternately over one another. A shallow diagonal
    # rib and occasional unbleached flax slub show through the figured cloth.
    x = u + noise(10, 8)*.00089 + noise(81, 4)*.00048
    y = v + noise(7, 7)*.00097 + noise(8, 72)*.00032
    warp = np.cos(x*TAU*121)
    weft = np.cos(y*TAU*127)
    weave = .46*warp + .42*weft + .33*np.sin(x*TAU*60)*np.sin(y*TAU*64)
    slub = .58*noise(8, 191) + .42*noise(231, 6)
    twill = np.cos(TAU*(81*y + 114*x))*.47
    grain = noise(392)
    # A repeated four-leaf rosette in a chain of lozenges. The same figure
    # appears as navy brocade and as tone-on-tone unbleached linen.
    a = np.abs((x*5+.5) % 1 - .5)
    b = np.abs((y*5+.5) % 1 - .5)
    r = np.hypot(a, b)
    angle = np.arctan2(b, a)
    inner = .137 + .074*np.cos(angle*4)
    petals = ease((inner-r)*62)*ease((r-.036)*74)
    outline = ease((.025-abs(r-inner))*57)
    pistil = ease((.053-r)*69)
    link = ease((.025-abs(a+b-.5))*54)
    fine = ease((.017-abs(a+b-.404))*58)
    bud = ease((.045-np.hypot(a-.25, b-.25))*56)
    dash = np.maximum(ease((.037-b-.5*abs(a-.339))*76),
                      ease((.037-a-.5*abs(b-.339))*76))
    motif = np.maximum.reduce((petals*.41, outline, pistil, link*.70, fine*.53, bud, dash))
    direction = 1 - 1.6*motif
    cloth = .043*weave + .017*slub + .016*twill*direction + .016*grain
    fade = .022*noise(9, 8) + .007*noise(41)
    if name == 'linen':
        rgb = colour(name)*(1 + .64*cloth + .53*fade)[..., None]
        rgb -= motif[..., None]*np.array([11, 17, 25], dtype='f')
    else:
        rgb = colour(name)*(1 + 1.35*cloth + fade)[..., None]
        rgb += (motif*(.98+.26*warp))[..., None]*np.array([27, 24, 18], dtype='f')
    height = .20*weave + .061*slub + .079*twill*direction + .044*grain + .38*motif
    finish(name, rgb, height)


def pine():
    m.field(1024, 4468)
    u, v = m.u, m.v
    # Grain diverts above and below long knot eyes. Measure each offset with
    # toroidal distance so eyes can straddle a UV seam.
    shift = .0046*noise(3, 8) + .0019*noise(6, 17) + .00058*noise(12, 45)
    eyes = np.zeros_like(u)
    hearts = np.zeros_like(u)
    for cx, cy in m.rng.random((11, 2)):
        dx, dy = (u-cx+.5) % 1 - .5, (v-cy+.5) % 1 - .5
        r = np.hypot(dx*m.rng.uniform(18, 46), dy*m.rng.uniform(48, 95))
        shift -= .89*dy*np.exp(-.23*r*r)
        eyes += np.exp(-.94*r*r)*(.35+.15*np.cos(14*r))
        hearts += np.exp(-12*r*r)
    z = v + shift
    growth = z*65 + .46*noise(3, 11, u, z) + .08*noise(8, 67, u, z)
    latewood = ease((np.sin(TAU*growth)-.28)*1.54)
    fine = noise(12, 366, u, z)*.65 + .37*noise(32, 655, u, z)
    thread = noise(5, 159, u, z)
    split = ease((-thread - .41*fine - 1.92)*2.35)*ease(noise(9, 33)+.15)
    pore = ease((noise(176, 722, u, z)+.23*fine-1.76)*2)
    resin = ease(.8*noise(9, 128, u, z) - 1.01)*ease(.4*thread+.13)
    glow = noise(3, 30, u, z)
    lum = 1 + .029*glow + .043*fine + .022*thread - .13*latewood + .04*resin
    lum -= eyes + .28*hearts + .46*split + .11*pore
    warmth = 3.4*latewood + 6*resin + 16*eyes - 1.4*glow
    height = .068*thread - .14*latewood + .121*fine - .82*split - .17*pore
    height += .16*resin - .68*hearts - .23*eyes
    m.save('pine', palette['pine'], lum, warmth, height)


def build():
    m.OUT.mkdir(parents=True, exist_ok=True)
    for name, seed in [('ochre', 134), ('sage', 941), ('rose', 542)]:
        stucco(name, seed)
    damask('linen', 839)
    damask('navy', 162)
    pine()


if __name__ == '__main__':
    build()
