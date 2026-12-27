"""Merchant quarter. Coordinates in each plan start at the street door."""
from atelier import *
from garden import _spray, _flowers, _oak
import atelier
import stairs


# Each merchant has its own stocking, guild badge, shutters and roofline.
_MERCHANTS = [
    # name                 plaster   roof     shutters    rise  form
    ("Golden Sheaf Bakery", "ochre",  "tile",  "#326169",  3.56, "gable"),
    ("The Copper Stag",     "plaster","slate", "#7b3038",  3.82, "side"),
    ("Apothecary",          "sage",   "blue",  "#205244",  4.29, "hip"),
    ("Archive of Maps",     "plaster","slate", "#2e5569",  3.95, "gable"),
    ("Crown Jeweller",      "rose",   "blue",  "#672c45",  3.68, "clip"),
    ("Silk and Brocade",    "ochre",  "tile",  "#723641",  3.18, "side"),
    ("Rose Garden",         "plaster","tile",  "#336448",  3.85, "gable"),
    ("Vintner",             "sage",   "slate", "#50364e",  4.15, "clip"),
    ("Chandler",            "ochre",  "tile",  "#365d58",  3.56, "gable"),
    ("Inn of the Swan",     "plaster","blue",  "#32556e",  4.03, "hip"),
    ("Cinder Forge",        "rose",   "slate", "#39485b",  3.55, "side"),
    ("Luthier",             "plaster","tile",  "#236067",  3.22, "side"),
    ("Garden Tea Room",     "sage",   "tile",  "#873e42",  3.44, "clip"),
    ("Joiners' Hall",       "ochre",  "blue",  "#3b5d45",  3.88, "gable"),
    ("Orchard Cider",       "rose",   "tile",  "#446149",  3.15, "hip"),
    ("The Fox and Fern",    "sage",   "tile",  "#7b3038",  3.77, "gable"),
    ("Lavender Farm",       "plaster","blue",  "#50364e",  3.52, "side"),
    ("Lakeside Lodge",      "ochre",  "slate", "#672c45",  4.23, "clip"),
    ("Miller's Oven",       "rose",   "blue",  "#326169",  3.42, "side"),
    ("Linen Weaver",        "plaster","tile",  "#32556e",  3.81, "gable"),
    ("Cartwright",          "sage",   "slate", "#3b5d45",  3.05, "side"),
    ("Wayside Books",       "ochre",  "tile",  "#873e42",  3.78, "hip"),
]
_TRADE = (*range(14), 7,1,6,9,0,5,13,3)
_NAMES = (
    "Honey Crust", "The White Hart", "Herbalist", "Cabinet of Letters", "The Gilt Crown",
    "The Velvet Ribbon", "Wild Thyme", "Cellar of Oaks", "Beeswax and Tallow", "The Wyvern Inn",
    "Anvil and Bellows", "Fife Maker", "Tea and Spice", "Oak and Ash", "Apple Press",
    "The Red Fox", "The Primrose", "Silver Birch Inn", "Poppy Loaf", "The Spinning Wheel",
    "Wheelwright", "The Scriptorium",
    "The Barley Ear", "The Merry Ox", "Physician's House", "The Bindery", "Goldsmith",
    "Ribbon Merchant", "Iris and Fern", "The Wine Cellar", "The Wick Shop", "Wild Duck Inn",
    "The Iron Rose", "Piper's Loft", "The Tea Chest", "Fine Carpentry", "Pear Grove",
    "The Raven", "Honeysuckle", "Resting Lion", "Fresh Rye", "The Indigo Loom",
    "Hawthorn Cooperage", "The Illuminator",
    "The Walnut Loaf", "The Speckled Trout", "The Mortar and Pestle", "Vellum and Quill",
    "Sunstone and Silver", "The Embroiderer", "Gentian and Poppy", "Vine and Laurel",
    "The Amber Flame", "The Grey Heron", "The Rivet and Tongs", "The Silver Flute",
    "Saffron House", "The Carver", "Harvest Cider", "The Black Pine", "The Rosemary Garden",
    "The Golden Hind", "Sourdough Hearth", "The Damask Shuttle", "The Wainwright", "Ink and Oak",
    "Baker of the Marches", "The Blue Boar", "The Nightingale Dispensary",
    "Atlas and Compass", "The Pearl Setting", "The Scarlet Shuttle",
    "The Herb Garden", "South Slope Wines", "Tapers of Saint Anne", "The Rusted Key",
    "The Copper Smithy", "The Viol Maker", "The Cinnamon Jar", "Cedar Joinery",
    "Pomona's Orchard", "The Stoat and Crown", "Heather and Heatherbell", "The Rivergate Inn",
    "The Malted Loaf", "The Linen Draper", "The Coach House", "The Bookbinder",
    "Hearthstone Bread", "The Wild Goose", "Salves and Tonics", "The Antiquary",
    "The Signet Ring", "The Weavers' Row", "Wild Rose", "The Vineyard Vault",
    "Wax and Wick", "The Timber Wolf", "The Silver Hammer", "The Music Room",
    "The Smoked Tea Leaf", "The Oak Cabinet", "The Perennial Orchard", "The Crooked Elbow",
    "Orchid House", "The King's Arms", "The Flour Sieve", "The Velvet Loom",
    "The Timber Wheel", "Letters and Maps", "The Grain Mill", "The Crown and Wren",
    "The Meadow Dispensary", "Paddock Almanacs",
    "The Petal Brooch", "The Garden Ribbon",
    "Market Blooms", "The Cider Wagon",
    "Wishing Well Candles", "The Ivy Court Inn",
    "The Honeycomb Smithy", "The Willow Harp",
    "The Sailor's Tea Room", "The Boatyard Joiner",
    "Lavender Cordials", "The Fountain and Vine",
    "The Rose Orchard", "The Baker's Rest",
    "The Bandstand Bakery", "Silks of the Promenade",
    "The Chestnut Cooper", "The Coffeehouse Library",
    "The Millstone Hearth", "The Saw and Plane",
    "The Vintner's Apothecary", "The Vineyard Chronicle",
)
_TRADE = tuple(_TRADE[i % len(_TRADE)] for i in range(len(_MERCHANTS)+len(_NAMES)))
for _i,_name in enumerate(_NAMES,22):
    _,_paint,_roof,_accent,_rise,_form = _MERCHANTS[_i%22]
    _variation = _MERCHANTS[(_i*3+_i//22*7)%22]
    if _i>=64:
        _roof = ("blue","slate","tile","slate","blue","tile","tile")[_i%7]
    _MERCHANTS.append((_name,_variation[1],_roof,_variation[3],_rise+.11*(_i%4-1),_variation[5]))


def _weathered(pigment):
    """Muted, chalked paint for shutters and shopfronts."""
    rgb=bytes.fromhex(pigment[1:])
    grey=sum(rgb)/3
    return '#'+bytes(round(.64*v+.24*grey+.12*t) for v,t in zip(rgb,(119,101,82))).hex()


def _leaded(x,z,w,h,inside,lit):
    # Inset diamond and half-diamond panes, leaving thin lead seams between pieces.
    nx,nz=max(2,round(w/.38)),max(2,round(h/.48))
    dx,dz=w/(2*nx),h/(2*nz)
    glass = (("#936c4d","#b99468","#cfb087") if lit else
             ("#667778","#a1a89d","#c4bda8") if inside else
             ("#243036","#37464a","#536268"))
    for j in range(nz*2+1):
        for k in range(j%2,nx*2+1,2):
            u=x-w/2+k*dx
            v=z+j*dz
            p=[(u,-.101,v)] if k in (0,nx*2) and j in (0,nz*2) else []
            # Start the winding at an inward-pointing edge on each cropped corner.
            edges=[(1,0),(0,1),(-1,0),(0,-1)]
            if p and k==0 and j>0:
                edges=edges[-1:]+edges[:-1]
            p.extend((u+a*(dx-.011),-.101,v+b*(dz-.013)) for a,b in edges
                     if 0<=k+a<=nx*2 and 0<=j+b<=nz*2)
            idx=min(2, (j*2)//(nz*2) + int((j*31+k*77)%11==2))
            face(p,glass[idx])


def _casement(x,z,w,h,colour=None,inside=False,sill=True,lit=False,balcony=False):
    for sign in (-1,1):
        box(x+sign*(w/2+.037),-.037,z+h/2,.075,.09,h+.15,"timber")
        box(x,-.037,z+h/2+sign*(h/2+.037),w,.09,.075,"timber")
    if not inside:
        # The thickest street wall is .32 deep behind the .085 inset.
        # Stop there so the stair stringer cannot be mistaken for a wall skin.
        with sash(x,-.085,z,w,h,max_depth=.42,passage=balcony):
            box(x,-.085,z+h/2,w,.021,h,"iron")
            _leaded(x,z,w,h,False,lit)
            with frame(0,-.17,0,pi):
                _leaded(-x,z,w,h,True,lit)
            box(x,-.109,z+h/2,.054,.043,h,"oak")
            box(x,-.108,z+h*.63,w,.044,.06,"oak")
            if balcony:
                # Low kick plate and latch on both sides of the French window.
                box(x,-.085,z+.097,w,.076,.194,"oak")
                box(x+w*.45,-.085,z+h*.48,.091,.064,.245,"iron")
                for side in (-1,1):
                    ball(x+w*.45,-.085+side*.061,z+h*.48,.045,.042,.045,"gold")
            if w > 1.5:
                for k in (-1,1):
                    box(x+k*w*.247,-.106,z+h/2,.047,.047,h,"oak")
    if sill:
        box(x,-.097,z-.085,w+.31,.26,.105,"light" if inside else "oak")
    if colour:
        for s in (-1,1):
            xx=x+s*(w*.68+.082)
            box(xx,-.056,z+h/2,w*.345,.078,h+.055,colour)
            for t in (-1,1):
                u=xx+t*w*.054
                face([(a,-.097,b) for a,b in ((u-.006,z),(u+.006,z),(u+.006,z+h),(u-.006,z+h))],"timber")
            for zz in (.17,.83):
                box(xx,-.099,z+h*zz,w*.346,.037,.053,"iron")


def _boxgarden(x,w,z,seed):
    box(x,-.22,z,w,.325,.225,"oak")
    box(x,-.22,z+.105,w+.068,.368,.047,"timber")
    box(x,-.22,z+.129,w-.035,.29,.048,"timber")
    # Branch cutouts and hand-folded petals share the courtyard planting palette.
    rng=random.Random(43+seed)
    for k in range(7):
        xx=x+w*(k-3)*.139
        zz=z+.22+rng.uniform(-.006,.088)
        r=rng.uniform(.038,.075)
        for tilt in (.34,1.26):
            _spray((xx,-.253,z+.14),-pi/2+rng.uniform(-.33,.33),tilt,rng.uniform(-.71,.71),
                   rng.uniform(.287,.432),rng.uniform(.293,.524),_flowers if (seed+k)%3 else _oak)
        col=("red","#a84439","#dbcfaf","#b38a4b")[(seed+k//2)%4]
        face([(xx-r*.53,-.373,zz),(xx,-.438,zz-.056),(xx+r*.72,-.356,zz+.01),
              (xx+.01,-.32,zz+.057)],col)
        face([(xx-r*.5,-.404,zz+.045),(xx+.013,-.432,zz-.066),(xx+r*.48,-.386,zz+.065)],col)


def _awning(x,w,colour):
    for j in range(7):
        a=x-w*.5+w*j/7
        b=a+w/7
        c=colour if j%2==0 else "linen"
        face([(a,-.068,2.74),(a,-.713,2.39),(b,-.713,2.39),(b,-.068,2.74)],c)
        face([(a,-.713,2.39),(a,-.719,2.288),(a+(b-a)*.24,-.72,2.228),
              (b-(b-a)*.24,-.72,2.228),(b,-.719,2.288),(b,-.713,2.39)],c)
    for s in (-1,1):
        xx=x+s*w*.46
        beam((xx,-.035,2.17),(xx,-.703,2.41),.023,"iron",5)


def _badge(i,x,colour):
    # The shop sign hangs in a turned oak frame, bound with brass.
    z=2.265
    box(x,-.226,2.91,.093,.497,.104,"iron")
    box(x,-.474,2.91,.878,.08,.072,"iron")
    for s in (-1,1):
        box(x+s*.195,-.467,2.734,.03,.032,.344,"gold")
    def roundel(u,v,r,col,depth=-.519,n=10):
        face([(x+u+r*cos(t*tau/n),depth,z+v+r*sin(t*tau/n)) for t in range(n)],col)
    def icon(poly,col="gold"):
        face([(x+u,-.529,z+v) for u,v in poly],col)
    solid([(x+.417*cos((t+.5)*pi/4),z+.417*sin((t+.5)*pi/4)) for t in range(8)],-.509,-.43,"oak")
    roundel(0,0,.367,"gold",-.511,n=12)
    roundel(0,0,.355,"timber",-.513,n=12)
    roundel(0,0,.333,colour,n=12)
    for j in range(8):
        a=j*pi/4
        roundel(.311*cos(a),.311*sin(a),.011,'gold',-.534,6)
    if i==0:  # wheat
        box(x,-.53,z-.012,.025,.025,.506,"gold")
        for s in (-1,1):
            for j in range(3):
                zz=j*.098-.126
                icon([(0,zz),(.126*s,zz+.056),(.152*s,zz+.167),(.029*s,zz+.091)])
    elif i in (1,12):
        roundel(.128,.011,.1,"gold")
        roundel(.128,.011,.072,colour,-.523)
        icon([(-.2,.125),(.117,.125),(.077,-.122),(-.031,-.192),(-.147,-.123)])
        if i==12:
            icon([(-.219,-.167),(.21,-.167),(.156,-.206),(-.176,-.206)])
        else:
            icon([(-.195,.123),(-.195,.191),(.112,.191),(.112,.123)],"linen")
    elif i==2:
        icon([(-.088,.207),(.088,.207),(.058,.063),(.2,-.116),(.151,-.193),(-.151,-.193),(-.2,-.116),(-.058,.063)])
    elif i==3:
        for s in (-1,1):
            icon([(.016*s,-.158),(.016*s,.131),(.198*s,.196),(.198*s,-.1)])
    elif i==4:
        icon([(-.222,.114),(-.1,.208),(.1,.208),(.222,.114),(0,-.211)])
    elif i==5:
        for s in (-1,1):
            roundel(.08*s,-.115,.078,"gold")
            roundel(.08*s,-.115,.041,colour,-.523)
            icon([(-.062*s,-.079),(-.086*s,-.068),(.104*s,.237),(.117*s,.126)])
    elif i==6:
        for k in range(5):
            roundel(.132*cos(k*tau/5),.132*sin(k*tau/5),.088,"linen")
        roundel(0,0,.084,"gold",-.526)
    elif i==7:
        for j in range(3):
            for k in range(j+1):
                roundel(.116*(k-j*.5),.124*(j-1)-.033,.054,"gold")
        icon([(0,.143),(.076,.239),(.189,.236),(.114,.171)])
    elif i==8:
        icon([(-.088,-.191),(.088,-.191),(.088,.056),(-.088,.056)],"linen")
        icon([(-.057,.14),(0,.259),(.057,.14),(0,.079)])
    elif i==9:
        icon([(-.228,.03),(-.004,-.06),(.081,.014),(.015,.162),(.116,.226),(.22,.155),(.118,.146),(.173,-.02),(.09,-.15),(-.105,-.141)])
    elif i==11:
        roundel(-.125,-.141,.082,"gold")
        roundel(.105,-.09,.082,"gold")
        icon([(-.086,-.143),(-.086,.17),(.172,.216),(.172,-.099),(.131,-.099),(.131,.137),(-.049,.1),(-.049,-.144)])
    else:
        icon([(-.034,-.242),(.034,-.242),(.034,.086),(.175,.086),(.175,.198),(-.204,.198),(-.204,.086),(-.034,.086)])


def _doorwork(i,accent):
    # Polychrome stone voussoirs separated by cut mortar joints.
    for j in range(13):
        a=(j+.036)*pi/13
        b=(j+.961)*pi/13
        r=.989+.044*(j%2)
        solid([(t*cos(q),1.85+t*sin(q)) for t,q in ((.807,a),(r,a),(r,b),(.807,b))],
              -.201,-.164,"light" if j%3 else "stone")
    for s in (-1,1):
        for k in range(6):
            box(s*.899,-.174,.151+k*.309,.188+(k%2)*.051,.049,.287,"light" if k%3 else "stone")
        for z in (.09,1.826):
            box(s*.899,-.151,z,.267,.202,.133,'shade')
            box(s*.899,-.153,z+.061,.286,.239,.037,'light')
    # Add the coat of arms and small rivets in hinge-local space so they
    # follow the animated door, including when the shop is rotated.
    leaf=parts["Door_Shop%02d_L"%i]
    def inlay(poly,y,c):
        leaf.append((c,[(.8+u,y,2.033+v) for u,v in poly]))
    for j,mat in enumerate(("iron","gold",accent)):
        r=.254-j*.021
        inlay([(r*cos(t*tau/12),r*sin(t*tau/12)) for t in range(12)],-.078-j*.005,mat)
    n=4+i%4
    for k in range(n):
        a=tau*k/n
        inlay([(u*cos(a)-v*sin(a),v*cos(a)+u*sin(a)) for u,v in
               ((.022,0),(.099,-.043),(.179,0),(.099,.043))],-.092,'gold')
    for k in range(8):
        for height in (-.957,-.562):
            inlay([(.2*(k-3.5)+.026*cos(a*pi/3),height+.026*sin(a*pi/3))
                   for a in range(6)],-.077,'iron')


def _crate(x,y,seed):
    # Hoop-bound oak barrel topped with a shallow basket of loose fruit.
    with frame(x,y):
        block(0,0,.605,.605)
        for k in range(2):
            cyl(0,0,.221+k*.415,.276 if k==0 else .321,.415,"oak",10,.321 if k==0 else .276)
        for z in (.088,.367,.503,.779):
            cyl(0,0,z,.297 if z<.11 or z>.65 else .335,.041,"iron",10)
        for j in range(10):
            a=tau*j/10
            for z in (.018,.845):
                face([(.278*cos(a),.278*sin(a),z),(.323*cos(a),.323*sin(a),.43),
                      (.323*cos(a+.029),.323*sin(a+.029),.43),(.278*cos(a+.03),.278*sin(a+.03),z)],"timber")
        cyl(0,0,.906,.203,.147,"pine",10,.28)
        cyl(0,0,.977,.29,.03,"timber",10)
        for k in range(9):
            t=tau*k/7
            r=.177 if k<7 else .067
            ball(r*cos(t),r*sin(t),1.044 if k<7 else 1.144,.086,.086,.084,
                 ("autumn","leaf","red")[(seed+(k//5))%3],5)


def _ivy(x,z,s,seed):
    rng=random.Random(seed)
    for k in range(6):
        h=rng.uniform(.39,1.85)
        a=x+s*k*.102
        prev=(a,-.061,z+.015)
        for j in range(4):
            xx=a+.064*sin(k*.97+j*1.068)
            yy=-.147-j*.018-k*.009
            zz=z-h*j/5
            face([prev,(prev[0]+.016,prev[1],prev[2]),(xx+.016,yy,zz),(xx,yy,zz)],'timber')
            prev=(xx,yy,zz)
            _spray(prev,rng.uniform(-2.31,-.84),rng.uniform(-1.58,-1.135),rng.uniform(-.58,.58),
                   rng.uniform(.26,.42),rng.uniform(.34,.55),_oak)


def _drapes(x,z,w,h,cloth):
    """Two folded curtains tied at the lower third of the window."""
    with frame(x,0,z):
        beam((-w*.59,-.171,h+.09),(w*.59,-.171,h+.09),.027,'gold',6)
        for s in (-1,1):
            # (height, inset from frame, fabric width) from hem to rod.
            sections=((.03,-.025,.21),(.35,.006,.11),(.68,.016,.183),(1+.09/h,-.026,.385))
            prev=None
            for level,margin,width in sections:
                row=[]
                for j in range(7):
                    xx=s*w*(.5-margin-j*width/6)
                    yy=-.176-.041*(j%2)-.013*sin(j*pi/6)
                    zz=level*h-.019*(j%2) if level<.05 else level*h
                    row.append((xx,yy,zz))
                if prev:
                    for j in range(6):
                        quad=[prev[j],prev[j+1],row[j+1],row[j]]
                        face(quad if s<0 else quad[::-1],cloth)
                prev=row
            box(s*w*.44,-.218,h*.35,w*.141,.058,.051,'gold')
            cyl(s*w*.388,-.249,h*.35-.082,.036,.128,'gold',5,.008)


def _balcony(i,accent):
    """Street-side wooden gallery with a forged diamond guard and carved posts."""
    # Leave clearance for a full quarter-turn of the outward-swinging leaf.
    box(0,-.759,.011,2.376,1.54,.129,'floor')
    box(0,-1.52,0,2.42,.082,.193,'timber')
    box(0,-1.566,.049,2.42,.021,.032,'pine')
    box(0,-1.456,.97,2.354,.139,.095,'oak')
    box(0,-1.456,.378,2.264,.059,.074,'iron')
    for s in (-1,1):
        x=s*1.077
        box(x,-1.458,.605,.106,.119,1.093,'timber')
        cyl(x,-1.458,1.157,.095,.134,'gold',6,.012)
        box(x,-.743,.962,.121,1.434,.102,'oak')
        for y in (-.29,-.61,-.93,-1.25):
            box(x,y,.504,.053,.057,.84,'iron')
        # Cantilever nestled into the timber course just above the door.
        box(s*.98,-.741,-.127,.144,1.481,.168,'oak')
        bar((s*.98,-.128,-.466),(s*.98,-1.195,-.157),.131,.116,'timber')
    for k in range(-2,3):
        x=k*.426
        if i%2:
            box(x,-1.46,.657,.078,.065,.559,accent)
            solid([(x,.474),(x+.111,.659),(x,.844),(x-.111,.659)],-1.518,-1.494,'gold')
        else:
            for s in (-1,1):
                bar((x+s*.212,-1.45,.384),(x-s*.212,-1.45,.94),.042,.042,'iron')
            solid([(x,.55),(x+.069,.66),(x,.77),(x-.069,.66)],-1.509,-1.472,'gold')


def _landscape(seed):
    """A framed veduta of the valley, in shallow layers like a painted wood panel."""
    rng=random.Random(502+seed)
    z=1.88
    sky,cloud,ridge=(('#536268','#c4bda8','#37464a'),
                     ('#936c4d','#cfb087','#536268'),
                     ('#667778','#c4bda8','#37464a'))[seed%3]
    for w,h,y,d,m in ((.847,1.089,.026,.126,'timber'),(.803,1.045,-.044,.025,'gold'),
                      (.78,1.02,-.058,.021,'oak'),(.718,.958,-.072,.017,'gold'),
                      (.689,.93,-.081,.013,sky)):
        box(0,y,z,w,d,h,m)
    for t in (-1,1):
        beam((t*.318,.031,z+.54),(0,.039,z+.72),.009,'iron',4)
    beam((0,.088,z+.72),(0,.014,z+.72),.018,'iron',6)
    def paint(layer,poly,m):
        face([(x,-.089-layer*.001,z+v) for x,v in poly],m)
    def band(i,points,bottom,m):
        paint(i,[(points[0][0],bottom),(points[-1][0],bottom)]+points[::-1],m)
    sun=rng.uniform(-.183,.183)
    paint(0,[(sun+.061*cos(t*tau/12),.31+.061*sin(t*tau/12)) for t in range(12)],cloud)
    for k in range(6):
        u,v=rng.uniform(-.197,.197),rng.uniform(.223,.416)
        paint(1+k,[(u-.107,v),(u+.068,v-.007),(u+.121,v+.012),(u+.028,v+.023)],cloud)
    peaks=[(-.34+i*.085,rng.uniform(.022,.161)+(i%2)*.103) for i in range(9)]
    band(7,peaks,-.15,ridge)
    for u,v in peaks[1::2]:
        paint(8,[(u-.034,v-.065),(u,v),(u+.031,v-.078),(u+.006,v-.041)],cloud)
    band(9,[(-.34,.052),(-.185,.028),(-.055,-.034),(.153,.083),(.34,.105)],-.21,'#243036')
    # Water, a narrow causeway, and a pointed chapel reflected in the lake.
    band(10,[(-.34,-.078),(.34,-.078)],-.458,'#536268')
    band(11,[(-.34,-.206),(.044,-.137),(.057,-.077),(.34,-.058)],-.212,'#243036')
    band(12,[(.155,.134),(.214,.134)],-.093,'#b99468')
    paint(13,[(.136,.131),(.224,.131),(.189,.262)],'#243036')
    for k in range(12):
        u,v=rng.uniform(-.222,.222),rng.uniform(-.394,-.216)
        paint(14+k,[(u-.075,v),(u+.081,v+.003),(u+.024,v+.009)],cloud)
    for k in range(7):
        u=-.282+k*.069
        paint(26+k,[(u-.058,-.458),(u+.061,-.458),(u,rng.uniform(-.34,-.071))],'#243036')


def _stairwell(w, d):
    # Leave landing space at both ends, even in the shallowest cottage.
    return w/2-1.25, d/2, 1.24, min(4.6, d-2.6)


def _street(i,w,d,accent):
    hw=w/2
    portal(0,0,0,1.6,2.65,.32,"stone",w,3.21)
    door("Shop%02d"%i,_MERCHANTS[i][0],0,0,0,1.6,2.65)
    for s in (-1,1):
        box(s*(hw-.155),d*.5+.08,1.605,.31,d-.16,3.21,"stone")
        block(s*(hw-.155),d*.5,.31,d)
    box(0,d-.154,1.605,w-.62,.308,3.21,"stone")
    block(0,d-.154,w-.62,.308)
    box(0,d*.5,.0,w-.59,d-.28,.07,"floor")
    box(0,-.016,.0,1.605,.335,.069,"light")
    for k in (1,3,5):
        stairs.slab(0,d*k/6,3.124,w-.512,.168,*_stairwell(w,d),"timber",.154)
    for s in (-1,1):
        box(s*(hw-.312),d/2,3.006,.154,d,.211,"timber")
        box(s*(hw-.327),d/2,.19,.106,d-.42,.326,"oak")
        box(s*(hw-.327),d/2,1.041,.089,d-.42,.135,"oak")
        for k in (1,3,5):
            uu=s*(hw-.337)
            vv=d*k/6
            box(uu,vv,1.578,.117,.145,2.985,"timber")
            if s < 0 or k != 3:
                bar((uu,vv,2.339),(uu-s*.542,vv,3.034),.126,.101,"oak")
        # Hang the guild pennant and landscape between the upper casements.
        with frame(s*hw*.25,d-.035,3.01):
            if s == (1 if i%2 else -1):
                _landscape(i)
                continue
            beam((-.426,0,2.55),(.426,0,2.55),.032,"gold")
            for a,b,m in ((.354,0,"gold"),(.315,1,accent)):
                v=-.029-b*.01
                face([(-a,v,2.542),(-a,v,1.42+.027*b),(0,v,1.137+.058*b),
                      (a,v,1.42+.027*b),(a,v,2.542)],m)
            for j in range(4):
                aa=j*tau/4
                face([(x*cos(aa)-z*sin(aa),-.055,1.959+x*sin(aa)+z*cos(aa))
                      for x,z in ((0,.024),(.086,.116),(0,.248),(-.086,.116))],"gold")
            box(0,-.061,1.531,.097,.032,.097,"gold")
            for k in range(-4,5):
                xx=k*.071
                zz=1.14+.824*abs(xx)
                face([(xx-.014,-.052,zz),(xx,-.077,zz-.084),(xx+.017,-.051,zz)],'gold')

    # Plinth, openings, posts and diagonal overhang brackets on all sides.
    for j,(x,y,a,span) in enumerate([(0,-.16,0,w),(hw,d/2,pi/2,d),(0,d,pi,w),(-hw,d/2,-pi/2,d)]):
        with frame(x,y,0,a):
            u=span/2
            box(0,-.035,3.058,span+.112,.18,.219,"timber")
            if j!=0:
                box(0,-.034,.256,span+.11,.175,.53,"shade")
                box(0,-.07,.54,span+.167,.232,.083,"light")
                if j!=2:
                    for t in (-1,1):
                        _casement(t*.464*u,1.259,.887,1.23)
                        with frame(0,.312,0,pi):
                            _casement(t*.464*u,1.259,.887,1.23,inside=True)
                else:
                    for t in (-1,1):
                        _casement(t*.612*u,1.125,.814,1.354)
                box(0,-.029,1.752,.161,.17,2.406,"timber")
            for t in (-1,1):
                xx=t*(u-.062)
                box(xx,-.017,1.725,.187,.185,2.865,"timber")
                if j!=0:
                    bar((xx,0,2.108),(xx-t*.816,0,2.969),.124,.185,"timber")
                if j!=2:
                    box(xx,-.071,.249,.319,.271,.483,"light")
    with frame(0,-.16):
        trim(0,-.065,0,1.6,2.65,.217,.169,"light",10)
        _doorwork(i,accent)
        solid([(-.089,2.618),(.089,2.618),(.156,2.91),(-.156,2.91)],-.238,-.095,"shade")
        for s in (-1,1):
            sw=hw-1.09
            sx=s*(1.045+sw*.5)
            box(sx,-.05,.347,sw,.169,.695,"shade")
            # Weathering at the base of the stone plinth and the sill.
            rng=random.Random(i*124+s)
            for k in range(18):
                xx=sx+rng.uniform(-.44,.44)*sw
                zz=rng.uniform(.037,.549)
                r=rng.uniform(.01,.087)
                face([(xx-r,-.136,zz),(xx+r,-.136,zz-.017),(xx+.022,-.136,zz+r*.32)],
                     "#94816e" if k%2 else "#b09b86")
            box(sx,-.074,.676,sw+.069,.217,.108,"light")
            box(s*1.062,-.067,1.626,.134,.155,2.626,"timber")
            ww=sw-.555
            _casement(sx,.934,ww,1.57,lit=(i%4 in (0,1)))
            with frame(0,.32,0,pi):
                _casement(sx,.934,ww,1.57,inside=True)
                _drapes(sx,.934,ww,1.57,("red","linen","navy","linen")[i%4])
            if (i+s)%3!=1 or i in (0,6,12):
                _awning(sx,sw-.25,accent)
            if _TRADE[i] in (0,2,5,6,8,9,12):
                _boxgarden(sx,ww+.109,.824,i+s)
                block(sx,-.217,ww+.112,.325)
        box(1.123,-.197,2.91,.11,.412,.113,"iron")
        with frame(0,-.36):
            _badge(_TRADE[i],1.123,accent)
        box(-.998,-.166,2.685,.038,.327,.051,"iron")
        lantern(-.998,-.295,2.286)
        if i%3!=2:
            _crate((hw-.484)*(1 if i%2 else -1),-.615, i)
    with frame(0,.16,0,pi):
        trim(0,-.027,0,1.6,2.65,.131,.107,"oak",10)


def _upper(i,w,d,paint,accent):
    levels=2 if i%22 in (3,8,9,11) else 1
    has_balcony = i%4 in (1,2) or levels==2
    h=2.53 if levels==2 else 2.65
    if has_balcony and levels==1 and _MERCHANTS[i][-1]=="side":
        # A side-facing roof drops its rafter ends over the balcony doorway.
        h += .35
    base=3.2
    x, y, width, run = _stairwell(w,d)
    start, end = y-run/2, y+run/2
    # The overhanging storeys carry the coloured plaster in a dark oak grid.
    for k in range(levels):
        z=base+k*h
        u=w/2+.12
        v=d/2+.18
        rise = h if k else base-.035
        stairs.slab(0,d/2,z,2*u,2*v,x,y,width,run)
        stairs.flight(x,start,z-rise,0,width,run,rise)
        # Suspend a brass lantern beside the flight, over the inner balustrade.
        lx, ly = x-width/2, end-.68
        beam((lx,ly,z+1.99),(lx,ly,z+h-.04),.019,"iron",6)
        lantern(lx,ly,z+1.97)
        lights.append((*atelier._world(lx,ly,z+1.75),126))
        for side in (-1,1):
            edge=x+side*width/2
            stairs.rail((edge,start,z),(edge,end,z))
        if k == levels-1:
            stairs.rail((x-width/2,start,z),(x+width/2,start,z))
        # A rug marks the unobstructed route back to the next flight.
        box(0,d/2,z+.008,1.87,d-2.66,.016,accent)
        for side in (-1,1):
            box(side*.85,d/2,z+.018,.032,d-2.73,.005,"pine")
        if k:
            with frame(-w*.307,d/2,z):
                box(0,0,.256,1.38,2.29,.50,"oak")
                box(0,0,.565,1.35,2.271,.18,"linen")
                box(0,-.29,.683,1.36,1.67,.078,accent)
                box(0,.8,.727,1.01,.52,.162,"linen")
        for j,(wall_x,wall_y,a,f) in enumerate(((0,-.18,0,u),(u,d/2,pi/2,v),(0,d+.18,pi,u),(-u,d/2,-pi/2,v))):
            with frame(wall_x,wall_y,z,a):
                balcony = j==0 and k==0 and has_balcony
                box(0,.10,h/2,2*f,.20,h,paint if k==0 else "plaster")
                for y0,z0,w0,d0,h0,m in ((0,.09,2*f+.175,.175,.197,"timber"),
                                         (0,.221,2*f+.19,.19,.053,"oak"),
                                         (-.049,.847,2*f,.122,.096,"timber")):
                    if balcony:
                        for side in (-1,1):
                            box(side*(w0+1.16)/4,y0,z0,(w0-1.16)/2,d0,h0,m)
                    else:
                        box(0,y0,z0,w0,d0,h0,m)
                # Corner posts / braces. Side and rear façades get fewer lights.
                for s in (-1,1):
                    xx=s*(f-.081)
                    box(xx,-.038,h/2,.165,.136,h,"timber")
                    box(s*f/3,-.039,h/2,.152,.138,h,"timber")
                    if j==0:
                        bar((xx,-.039,.286),(s*(f/3+.067),-.039,.792),.119,.135,"timber")
                        if not balcony and (i+k)%2==0:
                            bar((s*f/3,-.039,.288),(s*.034,-.039,.777),.097,.133,"timber")
                    else:
                        bar((xx,-.039,.313),(s*(f/3+.068),-.039,.848),.123,.127,"timber")
                        bar((s*.039,-.04,.273),(s*f/3,-.04,h-.119),.139,.129,"timber")
                    if not k and j!=2:
                        box(s*f/3,-.017,-.133,.143,.37,.274,"oak")
                for t in range(-1,2):
                    if t==0 and j!=0:
                        continue
                    if balcony and t==0:
                        _casement(0,.076,1.16,2.1,accent,sill=False,balcony=True)
                        continue
                    ww=min(1.084,f*.304) if j==0 else .913
                    xx=t*f*.665
                    _casement(xx,1.008,ww,h-1.292,accent if j==0 else None,sill=j==0,
                              lit=(i*7+t*13+k*3+j*5)%9<2)
                    if j==0 and (t==0 or (i+k)%2==1):
                        _boxgarden(xx,ww+.166,.825,i+t)
                if j==0:
                    if balcony:
                        _balcony(i,accent)
                    for t in (-1,1):
                        xx=t*(f-.079)
                        bar((xx,-.049,h-.534),(xx-t*.401,-.049,h-.067),.118,.132,"timber")
                    if k==0 and i%3!=0:
                        t=1 if i%2 else -1
                        _ivy(t*(f-.059),h-.097,-t,i)
                elif (k+i)%2==0:
                    box(0,-.047,h*.522,.156,.134,h*.923,"timber")
    z=base+levels*h
    box(0,d/2,z-.04,w+.515,d+.621,.231,"timber")
    return z


def _dormer(x,y,z,roof):
    with frame(x,y,z):
        solid([(-.56,0),(.56,0),(.56,.99),(0,1.51),(-.56,.99)],0,2.55,"plaster")
        _casement(0,.171,.654,.664)
        for s in (-1,1):
            box(s*.511,-.013,.47,.108,.104,.974,"timber")
            bar((0,1.17,1.558),(s*.715,1.17,.907),.116,2.763,roof)
            bar((0,-.222,1.558),(s*.715,-.222,.907),.111,.088,"oak")
        box(0,-.039,.997,1.176,.092,.107,"timber")


def _roof(i,w,d,z,paint,accent,roof,rise,form):
    turn=form=="side"
    u,v=(d/2+.18,w/2+.12) if turn else (w/2+.12,d/2+.18)
    X,Y=u+.385,v+.356
    A=rise/(u+.001)
    E=-A*(X-u)
    high=rise*.576 if form=="clip" else (0 if form=="hip" else rise)
    cut=(rise-high)/A
    ridge=Y if cut==0 else max(.725,v-cut*(.68 if form=="hip" else 1))
    edge="oak" if roof=="tile" else "timber"
    with frame(0,d/2,z,pi/2 if turn else 0):
        if high:
            b=u-high/A
            poly=[(-u,0),(u,0)]
            if high==rise:
                poly.append((0,rise))
            else:
                poly.extend([(b,high),(-b,high)])
            solid(poly,-v,v,paint)
            for s in (-1,1):
                with frame(0,s*v,0,0 if s<0 else pi):
                    box(0,-.039,.046,2*u,.16,.185,"timber")
                    box(0,-.039,.233,.141,.149,.466,"timber")
                    if high>1.571:
                        box(0,-.039,(high+1.571)*.5,.141,.149,high-1.571,"timber")
                    if form=="clip":
                        box(0,-.08,high-.074,2*b+.258,.197,.165,edge)
                    for t in (-1,1):
                        bar((t*(u-.062),-.057,.071),(t*(b if form=="clip" else 0),-.057,high),.142,.131,"timber")
                        xx=t*u*.472
                        box(xx,-.039,rise*.245,.129,.146,rise*.49,"timber")
                        bar((xx,-.056,.124),(t*.808,-.056,rise*.405),.121,.114,"timber")
                    _casement(0,.466,.834,1.105,accent if s<0 else None)
        # Sagging shadows under the fascia, solid slopes and clipped or full hips.
        if form=="hip":
            high=E
        b=X if form=="hip" else (u-high/A if form=="clip" else 0)
        for s in (-1,1):
            sx=s*X
            points=[(sx,-Y,E),(sx,Y,E)]
            if form=="clip":
                points.append((s*b,Y,high))
            points.extend([(0,ridge,rise),(0,-ridge,rise)])
            if form=="clip":
                points.append((s*b,-Y,high))
            face(points if s>0 else points[::-1],roof)
            box(sx,0,E-.058,.156,2*Y+.06,.163,edge)
            box(sx,0,E+.031,.168,2*Y+.063,.047,"copper")
            for k in range(13):
                y=(k-6)*Y*.15
                box(sx-s*.2,y,E-.139,.455,.113,.127,edge)
                box(sx-s*.066,y,E-.158,.117,.143,.155,"oak")
            if form in ("hip","clip"):
                face([(-s*b,s*Y,high),(0,s*ridge,rise),(s*b,s*Y,high)],roof)
                box(0,s*Y,high-.061,2*b,.153,.147,edge)
                for t in (-1,1):
                    beam((t*b,s*Y,high),(0,s*ridge,rise),.095,edge,6)
            if form!="hip":
                for t in (-1,1):
                    bar((t*X,s*Y,E),(t*b,s*Y,high),.144,.168,edge)
            with frame(s*u,0,0,s*pi/2):
                positions=[-v*.395,v*.395] if (turn and s<0) or (i in (0,3,7,9)) else [0]
                if form=="hip":
                    positions=[0]
                for offset in positions:
                    _dormer(offset,.405,.426*A,roof)
        if form=="hip":
            _dormer(0,-v+.357,E+.698*(rise-E)/(Y-ridge),roof)
        beam((0,-ridge-.144,rise),(0,ridge+.144,rise),.119,edge,8)
        # Overlapping section caps on the ridge, tapered to shed water.
        count=max(5,round(ridge*4.8))
        for k in range(count):
            y=-ridge+2*ridge*k/count
            beam((0,y,rise),(0,y+2*ridge/count+.017,rise),.143,roof,6,.119)
        if i%3!=1:
            for t in (-1,1):
                cyl(0,t*ridge,rise+.261,.059,.688,"iron",7,.037)
                ball(0,t*ridge,rise+.489,.102,.102,.11,"gold",6)
        if i in (0,3,9,11,13):
            yy=-ridge
            cyl(0,yy,rise+.769,.027,.763,"iron",6)
            box(0,yy,rise+.899,1.146,.048,.044,"gold")
            solid([(-.634,rise+.902),(-.347,rise+.765),(-.347,rise+1.039)],yy-.026,yy+.026,"gold")
            solid([(.311,rise+.895),(.622,rise+.762),(.539,rise+.915),(.622,rise+1.04)],yy-.026,yy+.026,"gold")
        # Stack, stepped cornice and chimney pots.
        with frame(u*-.37,.603*v if i%2 else -.592*v):
            h=rise+.582
            box(0,0,h*.567,.704,.627,h*.866,"stone")
            for j in range(4):
                box(-.167+(.201 if j%2 else .0),-.314,h-.27-j*.258,.298,.032,.13,"shade")
            box(0,0,h-.106,.814,.736,.11,edge)
            box(0,0,h+.016,.91,.799,.127,"light")
            for s in (-1,1):
                cyl(s*.179,0,h+.249,.137,.4,"tile",8,.115)
                cyl(s*.179,0,h+.445,.149,.089,"tile",8)
                cyl(s*.179,0,h+.493,.111,.012,"iron",8)


def _hearth(accent):
    block(0, 0, 1.74, 1.04)
    box(0, 0, .117, 1.74, 1.04, .164, 'shade')
    box(0, 0, .227, 1.67, .996, .065, 'light')
    box(0, .358, .946, 1.49, .286, 1.39, 'stone')
    arch(0, .197, .249, 1.22, 1.296, .056, '#261716', 8)
    trim(0, -.102, .25, 1.116, 1.229, .60, .148, 'shade', 8)
    trim(0, -.412, .25, 1.116, 1.229, .05, .096, 'light', 8)
    for s in (-1, 1):
        for z in (.349, .921):
            box(s*.648, -.085, z, .263, .772, .127, 'light')
        box(s*.655, -.05, 1.272, .19, .66, .589, 'stone')
        box(s*.648, -.419, .633, .089, .048, .31, accent)
    box(0, -.435, 1.548, .176, .092, .233, 'light')
    box(0, 0, 1.658, 1.71, 1.001, .121, 'light')
    box(0, 0, 1.751, 1.652, .94, .071, 'oak')
    solid([(-.724, 1.781), (.724, 1.781), (.372, 2.68), (.372, 3.12), (-.372, 3.12), (-.372, 2.68)], -.25, .495, 'stone')
    def lozenge(r,y,m):
        solid([(-r,2.248),(0,2.248-r),(r,2.248),(0,2.248+r)],y,-.244,m)
    lozenge(.318,-.271,'gold')
    lozenge(.276,-.285,accent)
    lozenge(.114,-.292,'gold')
    for k in (-1, 0, 1):
        beam((-.44, -.122+.121*k, .334), (.44, -.122+.121*k, .354), .078, 'timber', 7)
        beam((-.352, -.199+.121*k, .353), (.364, -.199+.121*k, .366), .024, 'glow', 5)
    for k in range(-2, 3):
        x = k*.145
        h = .512-.108*abs(k)+.082*sin(k*2)
        beam((x, -.094, .399), (x+.067, -.043, .399+h), .122, 'glow', 6, .004)
        beam((x, -.207, .396), (x-.041, -.205, .396+h*.61), .071, '#f26320', 5, .004)
    for x in (-.413, .413):
        cyl(x, -.389, .439, .031, .36, 'iron', 6)
        cyl(x, -.389, .645, .063, .082, 'gold', 6, .015)
    box(0, -.389, .452, .875, .038, .036, 'iron')
    # A wrought iron grate, with short irons and a kettle over the embers.
    for j in range(-3,4):
        box(j*.113,-.41,.382,.022,.035,.243,'iron')
    for k in range(2):
        beam((-.545,-.472,.22+k*.042),(-.187,-.472,.27+k*.042),.013,'iron',5)
    cyl(.144,-.185,.738,.106,.108,'iron',8,.175)
    cyl(.144,-.185,.844,.175,.104,'iron',8,.144)
    cyl(.144,-.185,.905,.155,.031,'gold',8)
    for sign in (-1,1):
        beam((.144+sign*.161,-.185,.865),(.144,-.185,1.162),.012,'iron',4)
    beam((.144,-.185,1.162),(.144,-.185,1.52),.012,'iron',4)


def _dresser(seed):
    """Earthenware on a bracketed shelf, in the bay between the side windows."""
    box(0,-.182,1.592,1.642,.359,.093,'oak')
    box(0,-.355,1.555,1.678,.073,.056,'timber')
    box(0,-.093,1.865,1.598,.023,.521,'timber')
    for s in (-1,1):
        x=.659*s
        box(x,-.088,1.378,.078,.142,.374,'timber')
        beam((x,-.092,1.236),(x,-.324,1.56),.052,'oak',4)
    # The decorative glaze follows the rim; each town has its own motif.
    colour=('navy','red','copper')[seed%3]
    for j in (-1,0,1):
        x=.392*j
        r=.172 if j else .196
        z=1.636+r
        def point(a,radius,depth):
            return x+r*radius*cos(a),-.143-depth-.031*(1-radius*sin(a)),z+r*radius*sin(a)
        face([point(i*tau/14,.69,.005) for i in range(14)],'linen')
        for i in range(14):
            a=i*tau/14
            b=(i+1)*tau/14
            for p,q,h,k,m in ((.69,.81,.005,.029,colour),(.81,.958,.029,.062,'linen'),(.958,1.,.062,.066,colour)):
                face([point(a,p,h),point(a,q,k),point(b,q,k),point(b,p,h)],m)
        for i in range(5+seed%4):
            a=i*tau/(5+seed%4)
            face([point(a,.064,.007),point(a-.214,.294,.007),point(a,.58,.007),point(a+.214,.294,.007)],colour)
    # A glazed ewer and a salt cellar.
    for s in (-1,1):
        x=s*.673
        cyl(x,-.252,1.698,.074,.12,'linen',8,.094)
        cyl(x,-.252,1.774,.094,.032,colour,8,.09)
        cyl(x,-.252,1.821,.09,.062,'linen',8,.043)
        if s==1:
            cyl(x,-.252,1.894,.042,.085,'linen',8,.055)
            beam((x+.039,-.252,1.903),(x+.113,-.252,1.881),.013,colour,5)
            beam((x+.113,-.252,1.881),(x+.079,-.252,1.777),.013,colour,5)
        else:
            cyl(x,-.252,1.856,.053,.022,'oak',8)
    box(0,-.331,1.658,1.591,.036,.053,'oak')


def _basket(seed):
    # Herringbone weave in alternating courses around a tapering wooden form.
    sides=14
    def point(i,j):
        a=i*tau/sides
        r=.77+.034*j+.041*((i+j)%2)
        return (.233*r*cos(a),.153*r*sin(a),j*.027)
    for j in range(7):
        for i in range(sides):
            face([point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1)],
                 'oak' if (i+j)%3==0 else 'pine')
    face([point(i,5) for i in range(sides)],'timber')
    for i in range(sides):
        beam(point(i,7),point(i+1,7),.014,'oak',4)
    for j in range(6):
        a=j*tau/6+seed
        ball(.129*cos(a),.077*sin(a),.19,.061,.058,.054,
             ('red','#b38a4b','moss')[(j+seed)%3],5)
    ball(0,0,.224,.073,.064,.065,'#b38a4b',5)
    for k in range(6):
        a,b=k*pi/6,(k+1)*pi/6
        beam((.233*cos(a),0,.18+.187*sin(a)),(.233*cos(b),0,.18+.187*sin(b)),.014,'pine',4)


def _joinery(w,d,seed,cloth):
    # Pegged ceiling joints and a panelled dado below the casements.
    for s in (-1,1):
        x=s*w*.211
        box(x,d/2,3.068,.154,d-.34,.117,'oak')
        for t in (1,3,5):
            y=d*t/6
            box(x,y,2.972,.209,.204,.075,'timber')
            cyl(x,y,2.935,.057,.047,'iron',6,.068)
        with frame(s*(w*.5-.311),d/2,0,-s*pi/2):
            box(0,-.008,.665,d-.56,.029,.671,'oak')
            box(0,-.059,.963,d-.57,.067,.049,'timber')
            box(0,-.056,.373,d-.55,.055,.047,'timber')
            for j in range(-6,7):
                xx=j*(d-.73)/12
                box(xx,-.041,.655,.051,.064,.579,'timber')
    # Strap hinges on ledged counter doors and three small, used drawers.
    for k in (-1,0,1):
        with frame(k,d-1.719):
            box(0,-.017,.831,.872,.047,.146,'oak')
            box(0,-.049,.836,.201,.023,.069,'iron')
            beam((0,-.057,.839),(0,-.102,.839),.027,'gold',7,.041)
            for h in (.365,.666):
                box(-.34,-.019,h,.173,.025,.028,'iron')
    # A fringed runner with a separate worn selvedge.
    for s in (-1,1):
        y=d/2-.56+s*(d-2.33)*.5
        for j in range(28):
            x=(j-13.5)*.06
            tip=y+s*(.071+.022*sin(5.43*j+seed))
            face([(x-.021,y,.048),(x+.021,y,.048),(x+.016,tip,.037),(x-.014,tip,.037)],'linen')
        box(0,y-s*.067,.059,1.68,.028,.004,'linen')
    with frame(-.489,d-1.333,1.045,-.09):
        _basket(seed)
    # Wrapped purchases and hand-tied twine on the top ledge.
    for j in range(4):
        with frame((j-1.5)*.523,d-.596,2.529,.061*cos(seed+j)):
            h=.131+.065*((seed+j)%3)
            box(0,0,h*.5,.416,.327,h,'linen' if j%2 else cloth)
            box(0,0,h*.5,.022,.339,h+.011,'pine')
            box(0,0,h*.5,.429,.021,h+.016,'pine')


def _furnish(i, w, d, accent, seed):
    # The shop's livery is repeated on the runner, the counter and the bedspread.
    colors = ('#612f2c', '#946c39', '#405f59', '#414f5b', '#9c815c', '#844a38')
    cloth=('red','navy','navy','red','red')[seed%5]
    _joinery(w,d,seed,cloth)
    with frame(.08-w*.5,d/2,3.2,pi/2):
        _dresser(seed)
    rng=random.Random(seed+141)
    def stock(j, kind=i):
        c = colors[(j + i) % len(colors)]
        if kind == 0:  # scored rye loaves
            ball(0, 0, .1, .25, .145, .112, '#c78037', 6)
            for x in (-.095, 0, .095):
                box(x, 0, .205 - abs(x)*.17, .024, .12, .012, 'pine', -.38)
        elif kind in (1, 11):  # pewter tankards and reed pipes
            if kind == 1:
                cyl(0, 0, .125, .114, .25, 'oak', 8, .098)
                for z in (.04, .229):
                    cyl(0, 0, z, .118, .027, 'gold', 8)
                box(.11, 0, .13, .09, .052, .127, 'iron')
            else:
                for k in range(5):
                    h = .25 + k*.045
                    cyl((k-2)*.07, 0, h/2, .034, h, 'pine', 5)
                box(0, 0, .18, .36, .08, .042, accent)
        elif kind in (2, 7, 12):  # corked, labelled bottles
            col = 'hedge' if kind == 7 else c
            cyl(0, 0, .13, .103, .26, col, 7)
            cyl(0, 0, .29, .103, .06, col, 7, .047)
            cyl(0, 0, .366, .047, .105, col, 6)
            cyl(0, 0, .43, .052, .048, 'gold', 6)
            box(0, -.098, .15, .107, .018, .117, 'linen')
        elif kind == 3:
            for k in range(4):
                h = .32 + .041*((k+j)%4)
                x = (k-1.5)*.115
                box(x, 0, h/2, .11, .26, h, colors[(k+j)%6])
                box(x, -.134, h-.065, .09, .012, .024, 'gold')
        elif kind == 4:
            cyl(0, 0, .046, .166, .092, 'navy', 8)
            cyl(0, 0, .104, .149, .026, 'gold', 8)
            cyl(0, 0, .20, .025, .17, c, 6, .143)
            cyl(0, 0, .32, .143, .07, c, 6, .072)
        elif kind == 5:
            for k in range(3):
                box(0, 0, .05 + k*.091, .49, .32, .09, colors[(k+j)%6])
            box(0, 0, .14, .052, .33, .28, 'linen')
        elif kind == 6:
            cyl(0, 0, .09, .084, .18, 'tile', 6, .14)
            for k in (-1, 0, 1):
                p = (k*.124, -.024*k, .409-.083*abs(k))
                beam((0, 0, .165), p, .023, 'leaf', 4)
                ball(*p, .079, .079, .075, ('linen', 'flower', 'autumn')[(j+k)%3], 5)
        elif kind == 8:
            cyl(0, 0, .027, .13, .054, 'gold', 7)
            h = .18 + (j%4)*.044
            cyl(0, 0, .046+h/2, .071, h, 'linen', 7)
            cyl(0, 0, h+.101, .037, .11, 'glow', 5, .002)
        elif kind in (9, 10):  # linens or ingots
            for k in (-1, 1, 0):
                box(.107*k, 0, .065 if k else .19, .196, .32, .124,
                    'linen' if kind == 9 else ('gold' if j%3 == 0 else 'iron'))
        else:
            box(0, 0, .045, .082, .40, .09, 'pine')
            box(0, .12, .122, .341, .134, .182, 'oak')

    length = d - 2.33
    box(0, d/2-.56, .045, 1.75, length, .017, cloth)
    for s in (-1, 1):
        box(s*.772, d/2-.56, .056, .042, length, .007, 'gold')
    for j in (-1, 0, 1):
        box(0, d/2-.56+j*length*.34, .058, .37, .37, .008, 'gold', pi/4)
        box(0, d/2-.56+j*length*.34, .064, .282, .282, .008, cloth, pi/4)
        for k in range(8):
            a=k*pi/4
            r=.415 if k%2 else .578
            face([(x*cos(a)-y*sin(a),d/2-.56+j*length*.34+x*sin(a)+y*cos(a),.061)
                  for x,y in ((.29,0),(.384,-.064),(r,0),(.384,.064))],"gold" if k%2 else "linen")
    for s in (-1,1):
        for j in range(16):
            x=.645*s
            y=d/2-.56+length*(j-7.5)/16
            face([(x-.056,y,.058),(x,y-.084,.058),(x+.056,y,.058),(x,y+.084,.058)],"gold")

    with frame(0, d*.45, 2.27):
        cyl(0, 0, .441, .038, .88, 'iron', 6)
        cyl(0, 0, 0, .172, .19, 'gold', 8, .078)
        for j in range(4):
            with frame(0, 0, 0, j*pi/2 + pi/4):
                beam((0, 0, 0), (.39, 0, .09), .029, 'iron', 5)
                cyl(.39, 0, .102, .067, .064, 'gold', 6, .112)
                cyl(.39, 0, .217, .052, .18, 'glow', 6)

    with frame(0, d-.593):
        box(0, .21, 1.25, 3.05, .11, 2.37, 'timber')
        for s in (-1, 1):
            box(1.477*s, 0, 1.23, .11, .46, 2.38, 'oak')
        for k in range(3):
            z = 1.23 + k*.585
            box(0, 0, z, 3.12, .484, .075, 'pine')
            if k < 2:
                for j in range(4):
                    with frame((j-1.5)*.696+rng.uniform(-.044,.044), -.032, z+.038, rng.uniform(-.13,.13)):
                        stock(j+4*k,i if (j+seed+3*k)%4 else (7,8,3,2,4,6)[(j+seed)%6])
        box(0,0,2.482,3.256,.546,.092,'oak')
        box(0,-.281,2.471,3.271,.029,.031,'gold')
        for s in (-1,1):
            cyl(s*1.455,0,2.582,.082,.152,'oak',8,.053)
            ball(s*1.455,0,2.677,.101,.101,.111,'gold',6)
            for k in range(2):
                bar((s*1.455,-.257,1.018+.579*k),(s*1.217,-.257,1.237+.579*k),.068,.045,'oak')
        block(0, 0, 3.12, .49)
    with frame(0, d-1.342):
        box(0, 0, .503, 3.20, .636, .935, 'oak')
        box(0, 0, .994, 3.36, .741, .099, 'pine')
        box(0, 0, .14, 3.29, .687, .161, 'timber')
        for k in (-1, 0, 1):
            box(k, -.328, .564, .846, .037, .524, 'timber')
            box(k, -.353, .51, .762, .026, .365, 'oak')
            box(k, -.378, .517, .104, .026, .117, 'iron')
            beam((k, -.39, .517), (k, -.433, .517),.03,'gold',6,.044)
            with frame(k, .032, 1.045, rng.uniform(-.25,.25)):
                stock(k+8)
        # Open ledger, brass inkwell and feather quill.
        with frame(.504,-.028,1.049,-.14):
            box(0,0,0,.437,.318,.023,'timber')
            for s in (-1,1):
                box(s*.099,0,.026,.188,.292,.034,'linen')
                for k in range(7):
                    yy=k*.033-.09
                    width=rng.uniform(.074,.141)
                    face([(s*.099+dx,.003+yy+dy,.044) for dx,dy in
                          ((-.07,0),(-.07+width,0),(-.07+width,.005),(-.07,.005))],"oak")
            cyl(-.151,.209,.057,.06,.119,'gold',7,.041)
            beam((-.151,.209,.105),(-.312,.246,.416),.008,'timber',5)
            face([(-.217,.223,.209),(-.215,.23,.328),(-.312,.246,.416),(-.293,.24,.284)],'linen')
        for x in (-1.46,1.46):
            cyl(x,0,1.09,.105,.093,'gold',8,.063)
            cyl(x,0,1.218,.059,.204,'linen',8)
            cyl(x,0,1.37,.044,.134,'glow',6,.003)
        block(0, 0, 3.36, .741)

    for s in (-1, 1):
        if s==-1 and i in (0,1,3,5,7,9,12):
            with frame(.83-w/2,d*.5,0,pi/2):
                _hearth(accent)
            continue
        # Move the right-hand display upstairs, clear of the stair. Only
        # ground-floor furnishings belong to the planar collision grid.
        upstairs = s == 1
        with frame(-w*.307, d*.445, 3.2 if upstairs else 0, pi/2):
            if i == 9:  # twin bedsteads
                box(0, 0, .279, 2.13, 1.11, .44, 'oak')
                box(0, 0, .562, 2.09, 1.095, .184, 'linen')
                box(-.274, 0, .612, 1.516, 1.117, .145, cloth)
                box(.757, 0, .734, .466, .832, .16, 'linen')
                box(1.032, 0, .516, .095, 1.18, .956, 'timber')
                if not upstairs:
                    block(0, 0, 2.16, 1.18)
            elif i == 10 and not upstairs:
                cyl(0, 0, .379, .558, .702, 'rock', 10)
                cyl(0, 0, .764, .447, .079, 'glow', 10)
                for k in range(7):
                    cyl(.25*cos(k), .25*sin(k), .955, .108, .333+.135*sin(k), 'glow', 5, .004)
                cyl(0, 0, 2.066, .658, .783, 'iron', 8, .232)
                cyl(0, 0, 2.8, .232, .74, 'iron', 8)
                block(0, 0, 1.13, 1.13)
            else:
                box(0, 0, .865, 1.71, 1.01, .105, 'oak')
                box(0,0,.921,.526,1.033,.011,cloth)
                box(0,-.516,.769,.526,.017,.311,cloth)
                box(0,-.531,.645,.526,.009,.028,"gold")
                for k in (-1, 1):
                    for t in (-1, 1):
                        box(.724*k, .386*t, .435, .11, .11, .8, 'timber')
                if not upstairs:
                    block(0, 0, 1.71, 1.01)
                for j in (-1, 1):
                    with frame(.512*j, rng.uniform(-.13,.13), .918, rng.uniform(-.38,.38)):
                        stock(7+j+s, 1 if i == 12 and j < 0 else i)
                with frame(0,0,.93):
                    stock(seed, 0 if i in (1,7,12) else 8)
                if i in (1, 3, 7, 12):
                    for k in (-1, 1):
                        cyl(1.21*k, 0, .253, .183, .426, 'timber', 7, .118)
                        cyl(1.21*k, 0, .50, .266, .09, 'pine', 8)
                        if not upstairs:
                            block(1.21*k, 0, .50, .50)


def house(i,x,y,a,w,d):
    name,paint,roof,accent,rise,form=_MERCHANTS[i]
    accent=_weathered(accent)
    with frame(x,y,0,a):
        group(("Borough" if i<14 else "Hamlet")+" · "+name)
        _street(i,w,d,accent)
        _furnish(_TRADE[i],w,d,accent,i)
        z=_upper(i,w,d,paint,accent)
        _roof(i,w,d,z,paint,accent,roof,rise,form)
