"""Two northern garden wards and two southern coastal wards."""
from atelier import *
import highroad

PLOTS = [
    ('opera',-158,146), ('conservatory',-102,146),
    ('bathhouse',-158,102), ('ruins',-102,102),
    ('arena',102,102), ('stables',158,102),
    ('clockworks',102,146), ('mint',158,146),
    ('winery',-96,-152), ('mill',-148,-152),
    ('armoury',96,-152), ('lighthouse',148,-152)
]

def build():
    import north,south,flotilla,cascades,procession,meadow
    north.build()
    south.build()
    for x in [-130,130]:
        highroad.span(x,59,0,0,21,'Opera' if x<0 else 'Arena')
    for x in [-98,119]:
        highroad.span(x,-128,0,0,11,'Harvest' if x<0 else 'Beacon')
    for module,x,y in PLOTS:
        with frame(x,y):
            __import__(module).build()
    for m in [flotilla,cascades,procession,meadow]: m.build()
