"""Background Cycles proofs from the saved cameras. E.g. VIEWS=1,2 RES=50 SAMPLES=8 …"""
import bpy,os
from pathlib import Path
root=Path(__file__).resolve().parent.parent
s=bpy.context.scene
try:
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='METAL'
    p.get_devices()
    for device in p.devices: device.use=device.type=='METAL'
    if any(device.use for device in p.devices): s.cycles.device='GPU'
except Exception:
    pass
s.render.resolution_percentage=int(os.getenv('RES','100'))
s.cycles.samples=int(os.getenv('SAMPLES','24'))
names=['auremont','court','market','throne','village','gate','inn','citadel','harbor','academy','isles','sanctuary','nave','sunset','opera','baths','conservatory','fleet','mill','falls','library','cloister','highlands','summer-palace','weavers','shipyard','wings','twilight','trophies','redwoods','hunting','caravan','westgate','masonry','citadelfront','royalcity','suburb','suburban-lane']
for i in map(int,os.getenv('VIEWS','1').split(',')):
    for material in bpy.data.materials:
        tree=material.node_tree
        if tree and (node:=tree.nodes.get('Atmosphere')):
            node.inputs[1].default_value=1950 if i==11 else 254
            node.inputs[2].default_value=3000 if i==11 else 1150
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('%02d'%i))
    s.frame_set(80 if i in (2,3,4,7) else 1)
    s.render.filepath=str(root/'previews'/(os.getenv('PREFIX','')+names[i-1]+'.png'))
    bpy.ops.render.render(write_still=True)
