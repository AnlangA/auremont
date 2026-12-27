"""Surveyed materials, CC0, see scans/index.json for individual artists and links."""
from pathlib import Path
import json
import bpy
DIR=Path(__file__).parent/'scans'
FILES=json.loads((DIR/'index.json').read_text())
# Names in the architectural kit map to physical finishes, in metres.
PBR={
    'stone':('white_sandstone_bricks_03',3.6,(1.,.965,.92)),
    'rock':('medieval_blocks_03',3.15,(.72,.75,.8)),
    'basalt':('castle_brick_01',3.4,(.65,.72,.75)),
    'cliff':('marble_rock_01',5.2,(.52,.57,.62)),
    # The outer ridges can now be explored at walking distance. Reuse the
    # existing rock and fine mineral scans at a larger, terrain-scale repeat.
    'scree':('marble_rock_01',14.,(.51,.61,.74)),
    'snowfield':('white_plaster_rough_02',8.5,(.92,.97,1.)),
    'ashlar':('large_sandstone_blocks_01',3.6,(.86,.92,1.)),
    'oldbrick':('castle_brick_07',3.,(1.,1.,1.)),
    'chapelstone':('medieval_wall_01',3.5,(.91,.92,.91)),
    'fieldstone':('old_sandstone_02',2.3,(.89,1.,1.)),
    'mossy':('cobblestone_01',3.8,(.78,.84,.76)),
    'tile':('clay_roof_tiles_03',3.5,(.84,.88,.91)),
    'slate':('roof_slates_03',3.3,(.40,.51,.62)),
    'blue':('roof_slates_02',3.3,(.39,.47,.58)),
    'paving':('cobblestone_floor_02',3.6,(.92,.95,.99)),
    'plaza':('patterned_cobblestone_02',4.,(.96,.97,.96)),
    'ceramic':('marble_mosaic_tiles',3.,(1.,1.,1.)),
    'plaster':('medieval_wall_01',3.1,(1.,1.,1.)),
    'ochre':('medieval_wall_01',3.1,(.86,.65,.44)),
    'sage':('worn_plaster_wall',3.25,(.66,.87,.86)),
    'rose':('medieval_wall_01',3.1,(.84,.49,.39)),
    'shade':('white_plaster_rough_02',2.6,(.93,.86,1.)),
    'oak':('oak_wood_planks',2.5,(.68,.63,.54)),
    'pine':('oak_veneer_02',2.,(.67,.61,.54)),
    'timber':('medieval_wood',2.5,(.36,.29,.24)),
    'floor':('old_wooden_floor_01',3.4,(.85,.93,1.)),
    'grass':('grass_ground',4.8,(.72,1.,.73)),
    'gravel':('brown_mud_rocks_01',4.2,(1.,1.,1.)),
    'bark':('jolcham_oak_bark_01',2.4,(.98,.87,.74)),
}
def attach(tree,bs,m):
    asset,_,tint=PBR[m]
    def node(category,x,y):
        n=tree.nodes.new(category)
        n.location=(x,y)
        return n
    def tex(key,y):
        n=node('ShaderNodeTexImage',-980,y)
        n.image=bpy.data.images.load(str(DIR/FILES[asset][key]),check_existing=True)
        if key!='Diffuse': n.image.colorspace_settings.name='Non-Color'
        return n
    link=tree.links.new
    albedo=tex('Diffuse',455)
    tintnode=node('ShaderNodeMixRGB',-515,418)
    tintnode.blend_type='MULTIPLY'
    tintnode.inputs[0].default_value=1.
    tintnode.inputs[2].default_value=(*tint,1)
    link(albedo.outputs[0],tintnode.inputs[1])
    link(tintnode.outputs[0],bs.inputs['Base Color'])
    normal=node('ShaderNodeNormalMap',-513,-245)
    link(tex('nor_gl',-208).outputs[0],normal.inputs['Color'])
    link(normal.outputs[0],bs.inputs['Normal'])
    orm=node('ShaderNodeSeparateColor',-524,97)
    link(tex('arm',129).outputs[0],orm.inputs[0])
    link(orm.outputs[1],bs.inputs['Roughness'])
    link(orm.outputs[2],bs.inputs['Metallic'])
    # The red (AO) channel is explicitly referenced in the exported glTF.
