"""Eastern Strand, Northern Marches and the pottery coast."""
from atelier import *
import highroad, province

NEIGHBOURHOODS=[
    ('pottery',-264,-105),('aqueduct',-264,4),('college',-264,113),
    ('glassworks',264,-105),('shipyard',264,4),('bazaar',264,113),
    ('monastery',-171,253),('joust',-57,253),('palatine',57,253),('barracks',171,253)
]
def build(manor):
    province.build()
    for side,shore in ((1,'East'),(-1,'West')):
        highroad.span(side*130,168,0,0,34,shore+' • Highlands')
        highroad.span(side*186,124,0,-side*pi/2,32,shore+' • Upper canal')
        highroad.span(side*175,-132,0,-side*pi/2,43,shore+' • Lower canal')
    for i,(district,x,y) in enumerate(NEIGHBOURHOODS):
        with frame(x,y):
            __import__(district).build(manor,64+i*3)

