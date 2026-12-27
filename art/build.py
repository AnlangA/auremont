"""Run with Blender in background, see README. Generates .blend, GLB and matching walk data."""
import sys, os, json, time
from pathlib import Path
from math import *
import bpy
import numpy as np
from mathutils import Vector
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
import world, atelier as lib, surfaces
from landscape import SCREE, SNOW
from county import PLAN

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.use_global_undo=False
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.name='Auremont'
collections={}
def put(obj,category):
    if category not in collections:
        coll=bpy.data.collections.new(category)
        scene.collection.children.link(coll)
        collections[category]=coll
    collections[category].objects.link(obj)
    return obj

sizes={'stone':4,'rock':4,'paving':4,'gravel':4,'grass':5,'slate':3,'blue':3,'tile':3,'floor':3,'oak':2}
sizes.update(dict(plaza=4,marble=3,basalt=4,ochre=3,sage=3,rose=3,linen=2,pine=2,navy=2,timber=2, light=2,shade=2,plaster=3,red=2,copper=2,iron=1,gold=1,bark=2))
sizes.update({m:info[1] for m,info in surfaces.PBR.items()})
cutouts=lib.cutouts
mats={}
def linear(s):
    rgb=bytes.fromhex(s.lstrip('#'))
    return tuple(((v/255+.055)/1.055)**2.4 if v>10 else v/3294.6 for v in rgb)+(1.,)

def material(m):
    if m in mats: return mats[m]
    mat=bpy.data.materials.new(m)
    mats[m]=mat
    color=linear(lib.palette.get(m,m))
    mat.diffuse_color=color
    mat.use_nodes=True
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=color
    bs.inputs['Roughness'].default_value={'water':.19,'marble':.35,'plaza':.74,'basalt':.85,'gold':.28,'glass':.22,'copper':.44,'iron':.44}.get(m,.81)
    bs.inputs['Metallic'].default_value={'water':.23,'gold':.66,'copper':.28,'glass':.32,'iron':.55}.get(m,0.)
    if m=='glow':
        bs.inputs['Emission Color'].default_value=color
        bs.inputs['Emission Strength'].default_value=4.
    if m in cutouts:
        tx=tree.nodes.new('ShaderNodeTexImage')
        tx.location=(-720,300)
        tx.image=bpy.data.images.load(str(HERE/'maps'/(cutouts[m]+'.png')))
        tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
        tree.links.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
    if m in surfaces.PBR:
        surfaces.attach(tree,bs,m)
        if m == 'snowfield':
            bs.inputs['Normal'].links[0].from_node.inputs['Strength'].default_value=.24
    elif m in sizes:
        for normal in (False,True):
            tx=tree.nodes.new('ShaderNodeTexImage')
            tx.location=(-820,360 if not normal else -40)
            tx.image=bpy.data.images.load(str(HERE/'maps'/(m+('_n' if normal else '')+'.png')))
            if normal:
                tx.image.colorspace_settings.name='Non-Color'
                n=tree.nodes.new('ShaderNodeNormalMap')
                n.location=(-420,-40)
                tree.links.new(tx.outputs[0],n.inputs['Color'])
                tree.links.new(n.outputs[0],bs.inputs['Normal'])
            else: tree.links.new(tx.outputs[0],bs.inputs['Base Color'])
    return mat

def section(name):
    for k,title in [('County','14   •   Countryside'), ('March','13   •   Outer provinces'),('Outer marches','13   •   Outer provinces'),('District','10   •   Outer wards'), ('Port','11   •   Harbour'),('West','12   •   University district'),('Citadel','08   •   High citadel'),('Viaduct','09   •   Bridges'),('Royal chambers','01   •   Château'),('Door_','07   •   Hinged doors'),('Crown Court','01   •   Château'),('Borough','02   •   Old town'),
                    ('Hamlet','03   •   Abbey Vale'),('Bastion','04   •   Fortifications'),('Curtain','04   •   Fortifications'),
                    ('Gate','04   •   Fortifications'),('Saint','03   •   Abbey Vale'),('Throne','01   •   Château')]:
        if name.startswith(k): return title
    return '05   •   Grounds & mountains'

window_meshes = {}

def window_mesh(name, data):
    # Repeated windows differ only by their hinge transform. Keep one material
    # and encode the lead, wood, glass and gilding as per-corner colours.
    key = tuple((m,tuple((round(x,5),round(y,5),round(z,5)) for x,y,z in pts))
                for m,pts in data)
    if key in window_meshes:
        return window_meshes[key]
    vertices, faces, colors = {}, [], []
    for m,points in key:
        poly = [vertices.setdefault(p,len(vertices)) for p in dict.fromkeys(points)]
        if len(poly) >= 3:
            faces.append(poly)
            colors.extend([linear(lib.palette.get(m,m))] * len(poly))
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x*PLAN,y*PLAN,z) for x,y,z in vertices], [], faces)
    attr = me.color_attributes.new(name='Glazing', type='BYTE_COLOR', domain='CORNER')
    attr.data.foreach_set('color', np.asarray(colors,dtype=np.float32).reshape(-1))
    if 'WindowGlass' not in mats:
        lib.palette['WindowGlass'] = 'ffffff'
        tree = material('WindowGlass').node_tree
        vertex = tree.nodes.new('ShaderNodeVertexColor')
        vertex.layer_name = 'Glazing'
        bs = tree.nodes.get('Principled BSDF')
        tree.links.new(vertex.outputs[0],bs.inputs['Base Color'])
        bs.inputs['Metallic'].default_value = .23
        bs.inputs['Roughness'].default_value = .31
    me.materials.append(mats['WindowGlass'])
    me.validate()
    me.update()
    window_meshes[key] = me
    return me

def object_from_faces(name,data):
    if not data: return
    if name.startswith('Window_'):
        me = window_mesh(name,data)
        obj = put(bpy.data.objects.new(name,me),'07   •   Hinged windows')
        x,y,z,a,_ = lib.pivots[name]
        obj.location = (x*PLAN,y*PLAN,z)
        obj.rotation_euler.z = a
        return obj
    vertex_ids={}
    faces=[]
    indices=[]
    uv=[]
    materials={}
    for m,pts in data:
        if m=='paving' and name.startswith(('Port','West','Outer marches','District','Hamlet','Citadel','March','North')):
            m='plaza'
        if m=='rock' and name.startswith(('Bastion','Curtain','Citadel','Viaduct','Crown','District','West')):
            m='basalt'
        if m=='floor' and name.startswith(('Academy','District • Opera','Arsenal')):
            m='marble'
        if m in ('#334754','#475762','#596770','#6d7475','#89897d'): m='cliff'
        if m=='paving' and name.startswith(('Chapel','Crown Court - Cathedral','Astral College')): m='ceramic'
        if m=='stone' and 'Kiln' in name: m='oldbrick'
        if m=='stone' and 'Quarry' in name: m='fieldstone'
        if name.startswith('Alps |'):
            if m in SCREE: m='scree'
            elif m in SNOW: m='snowfield'
            elif m in ('#41554b','#435a3c','#516546'): m='grass'
        if name.startswith(('Alps |','Skerry','Lake |','Falls','Boundary')) and m in ('rock','shade'):
            m='cliff'
        if m=='stone' and name.startswith(('Bastion','Curtain','Viaduct','Citadel','Crown Gate','North Gate','West Gate','East Gate')):
            m='ashlar'
        elif m=='stone' and name.startswith(('Borough','Hamlet','Port','District • Vind','March • Ordnance')):
            m='rock'
        elif m=='stone' and name.startswith(('Maritime Guild','Saint','Abbey')):
            m='chapelstone'
        if m=='paving' and name.startswith(('County','Garden','Orchard')): m='mossy'
        if m=='light' and name.startswith(('District • Ruin','March • Kiln')): m='fieldstone'
        if m=='tile' and name.startswith(('March • Furnace','March • Potters')): m='oldbrick'
        if m=='paving' and name.startswith(('Royal chambers','Museum','Loggia')): m='ceramic'
        poly=tuple(vertex_ids.setdefault(p,len(vertex_ids)) for p in pts)
        if len(poly)!=len(set(poly)):
            poly=tuple(dict.fromkeys(poly))
            pts=list(dict.fromkeys(pts))
            if len(poly)<3: continue
        faces.append(poly)
        indices.append(materials.setdefault(m,len(materials)))
        if m in cutouts:
            uv.extend([(0.,0.),(1.,0.),(1.,1.),(0.,1.)][:len(pts)])
            continue
        if m not in sizes:
            uv.extend([(0,0)]*len(pts))
            continue
        # Project all adjacent pieces on the same metre grid. Roof tiles face the eaves.
        a,b,c=map(Vector,pts[:3])
        n=(b-a).cross(c-b).normalized()
        size=sizes[m]
        if m in ('tile','slate','blue') and abs(n.z)<.993:
            if n.z<0: n=-n
            t=Vector((-n.y,n.x,0)).normalized()
            up=n.cross(t)
            uv.extend([(t.dot(p)/size,up.dot(p)/size) for p in pts])
        elif abs(n.z)>.73:
            uv.extend([(x/size,y/size) for x,y,z in pts])
        elif m in ('oak','timber','pine') and max(p[2] for p in pts)-min(p[2] for p in pts)>.52:
            uv.extend([(z/size,(x+y)/size) for x,y,z in pts])
        elif abs(n.y)>abs(n.x):
            uv.extend([(x/size,z/size) for x,y,z in pts])
        else:
            uv.extend([(y/size,z/size) for x,y,z in pts])
    me=bpy.data.meshes.new(name)
    me.from_pydata(list(vertex_ids),[],faces)
    for m in materials: me.materials.append(material(m))
    me.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
    if not (sizes.keys() | cutouts.keys()).isdisjoint(materials):
        layer=me.uv_layers.new(name='Metres')
        layer.data.foreach_set('uv',np.asarray(uv,dtype=np.float32).reshape(-1))
    # Repeated architectural modules can share cap faces. Remove coincident
    # caps before triangulation so the render and the glTF use the same mesh.
    me.validate()
    from mathutils import Matrix
    if name.startswith('Alps |'):
        me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=np.bool_))
    me.transform(Matrix.Diagonal((PLAN,PLAN,1,1)))
    me.update()
    obj=put(bpy.data.objects.new(name,me),section(name))
    # The glTF exporter needs triangular or quad faces to compute tangent frames.
    if any(len(f)>4 for f in faces):
        mod=obj.modifiers.new('Portable triangulation','TRIANGULATE')
        mod.min_vertices=5
    if name=='Mill rotor':
        from mill import HUB
        from mathutils import Matrix
        from expansion import PLOTS
        _,x,y=next(entry for entry in PLOTS if entry[0]=='mill')
        pivot=Vector(((HUB[0]+x)*PLAN,(HUB[1]+y+2)*PLAN,HUB[2]))
        me.transform(Matrix.Translation(-pivot))
        obj.location=pivot
    if name in lib.pivots:
        x,y,z,a,side=lib.pivots[name]
        obj.location=(x*PLAN,y*PLAN,z)
        obj.rotation_euler.z=a
    return obj

def camera(name,eye,target,lens):
    cam=put(bpy.data.objects.new(name,bpy.data.cameras.new(name)),'00   •   Views & illumination')
    eye=(eye[0]*PLAN,eye[1]*PLAN,eye[2])
    target=(target[0]*PLAN,target[1]*PLAN,target[2])
    cam.location=eye
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.clip_end=3700
    cam.data.clip_start=.045
    return cam

def lamp(name,pos,w,kind='POINT'):
    l=bpy.data.lights.new(name,kind)
    l.energy=w
    l.color=(1.0,.67,.375)
    obj=put(bpy.data.objects.new(name,l),'00   •   Views & illumination')
    obj.location=pos
    if kind=='POINT': l.shadow_soft_size=.68
    else:
        l.color=(1.,.798,.531)
        l.angle=radians(2.4)
        obj.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return obj

def studio():
    lamp('October sun',(-81,-61,46),7.45,'SUN')
    for x,y,z,p in lib.lights: lamp('Candlelight',(x*PLAN,y*PLAN,z),p*1.21)
    env=bpy.data.worlds.new('High alpine light')
    scene.world=env
    env.use_nodes=True
    tree=env.node_tree
    sky=tree.nodes.get('Background')
    sky.inputs[1].default_value=.50
    def add(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    coord=add('ShaderNodeTexCoord',-1050,100)
    sep=add('ShaderNodeSeparateXYZ',-810,100)
    tree.links.new(coord.outputs['Generated'],sep.inputs[0])
    ma=add('ShaderNodeMath',-615,140)
    ma.operation='MULTIPLY'
    ma.inputs[1].default_value=-3.34
    tree.links.new(sep.outputs[2],ma.inputs[0])
    ramp=add('ShaderNodeValToRGB',-387,126)
    ramp.color_ramp.elements[0].color=(1.27,1.66,2,1)
    ramp.color_ramp.elements[1].color=(.18,.46,.98,1)
    tree.links.new(ma.outputs[0],ramp.inputs[0])
    cloud=add('ShaderNodeTexNoise',-585,-180)
    cloud.inputs['Scale'].default_value=6.0
    cloud.inputs['Detail'].default_value=6
    vec=add('ShaderNodeVectorMath',-865,-260)
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(1.,1.,3.6)
    tree.links.new(coord.outputs['Generated'],vec.inputs[0])
    tree.links.new(vec.outputs[0],cloud.inputs['Vector'])
    cr=add('ShaderNodeValToRGB',-292,-240)
    cr.color_ramp.elements[0].position=.48
    cr.color_ramp.elements[1].position=.64
    tree.links.new(cloud.outputs[0],cr.inputs[0])
    mix=add('ShaderNodeMixRGB',-81,58)
    tree.links.new(cr.outputs[0],mix.inputs[0])
    tree.links.new(ramp.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=(2.57,2.76,2.89,1.)
    # Keep the softer illumination model for indirect bounces. Use the
    # photographed sky for direct camera rays without adding a second sun.
    hdr=add('ShaderNodeTexEnvironment',-676,-614)
    hdr.image=bpy.data.images.load(str(ROOT/'assets'/'sky.hdr'),check_existing=True)
    project=add('ShaderNodeVectorMath',-938,-586)
    project.operation='MULTIPLY'
    project.inputs[1].default_value=(1.,1.,1.85)
    tree.links.new(coord.outputs['Generated'],project.inputs[0])
    tree.links.new(project.outputs[0],hdr.inputs[0])
    skycam=add('ShaderNodeMixRGB',175,-359)
    lightpath=add('ShaderNodeLightPath',-336,-679)
    mult=add('ShaderNodeMath',-95,-585)
    mult.operation='MULTIPLY'
    mult.inputs[1].default_value=.83
    tree.links.new(lightpath.outputs['Is Camera Ray'],mult.inputs[0])
    tree.links.new(mult.outputs[0],skycam.inputs[0])
    lift=add('ShaderNodeVectorMath',-396,-471)
    lift.operation='SCALE'
    lift.inputs['Scale'].default_value=3.2
    tree.links.new(hdr.outputs[0],lift.inputs[0])
    tree.links.new(mix.outputs[0],skycam.inputs[1])
    tree.links.new(lift.outputs[0],skycam.inputs[2])
    tree.links.new(skycam.outputs[0],sky.inputs[0])
    sky.location=(445,160)
    tree.nodes.get('World Output').location=(716,160)

    # Aerial perspective using the distance travelled by a camera ray.
    # The diffuse contributions and all shadow rays remain unaltered.
    for m,mat in mats.items():
        tree=mat.node_tree
        bs=tree.nodes.get('Principled BSDF')
        out=tree.nodes.get('Material Output')
        if m in cutouts:
            opaque=add('ShaderNodeMath',-362,-92)
            opaque.operation='GREATER_THAN'
            opaque.inputs[1].default_value=.32
            tree.links.new(bs.inputs['Alpha'].links[0].from_socket,opaque.inputs[0])
            tree.links.new(opaque.outputs[0],bs.inputs['Alpha'])
        if m=='glow':continue
        dist=add('ShaderNodeCameraData',-260,-642)
        mr=add('ShaderNodeMapRange',10,-623)
        mr.name='Atmosphere'
        mr.inputs[1].default_value=254
        mr.inputs[2].default_value=1150
        mr.inputs[4].default_value=.65
        tree.links.new(dist.outputs['View Distance'],mr.inputs[0])
        if m in cutouts:
            fac=add('ShaderNodeMath',234,-640)
            fac.operation='MULTIPLY'
            tree.links.new(opaque.outputs[0],fac.inputs[0])
            tree.links.new(mr.outputs[0],fac.inputs[1])
        else: fac=mr
        mist=add('ShaderNodeEmission',440,-180)
        mist.inputs[0].default_value=(.49,.77,1.12,1.)
        mix_sh=add('ShaderNodeMixShader',670,40)
        tree.links.new(fac.outputs[0],mix_sh.inputs[0])
        tree.links.new(bs.outputs[0],mix_sh.inputs[1])
        tree.links.new(mist.outputs[0],mix_sh.inputs[2])
        tree.links.new(mix_sh.outputs[0],out.inputs[0])
        out.location=(916,40)

    # Contact and edge shading in the Cycles master. Normal maps remain portable.
    for m in ['stone','marble','basalt','light','shade','paving','plaza','oak','timber']:
        if m not in mats: continue
        tree=mats[m].node_tree
        bs=tree.nodes.get('Principled BSDF')
        bevel=add('ShaderNodeBevel',-195,-198)
        bevel.samples=3
        bevel.inputs['Radius'].default_value=.012 if m not in ['oak','timber'] else .006
        tree.links.new(bs.inputs['Normal'].links[0].from_socket,bevel.inputs['Normal'])
        tree.links.new(bevel.outputs[0],bs.inputs['Normal'])
    # Very slight lake surface relief. Keep the portable glTF shader simple.
    tree=mats['water'].node_tree
    bs=tree.nodes.get('Principled BSDF')
    bump=add('ShaderNodeBump',-440,10)
    tex=add('ShaderNodeTexNoise',-670,0)
    tex.inputs['Scale'].default_value=1.2
    tex.inputs['Detail'].default_value=3
    co=add('ShaderNodeTexCoord',-1110,0)
    mul=add('ShaderNodeVectorMath',-890,0)
    mul.operation='MULTIPLY'
    mul.inputs[1].default_value=(.52,2.22,1)
    tree.links.new(co.outputs['Object'],mul.inputs[0])
    tree.links.new(mul.outputs[0],tex.inputs[0])
    tree.links.new(tex.outputs[0],bump.inputs['Height'])
    bump.inputs['Strength'].default_value=.29
    bump.inputs['Distance'].default_value=.068
    tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    scene.camera=camera('01 • Lake approach',(65,-165,51),(0,27,31),34)
    camera('02 • Upper court',(-3.4,-13,6.5),(0,24,17.2),17.5)
    camera('03 • Merchant quarter',(0,-30.2,1.7),(0,12,15),16)
    camera('04 • Hall of the crown',(1.75,21.01,6.43),(-.41,31,8.28),18)
    camera('05 • Abbey Vale',(28,-158,29),(-7,-92,13),26)
    camera('06 • The gateway',(1.71,-67,2.23),(0,-30,11.55),25)
    camera('07 • At the inn',(8.17,-24.47,1.65),(13.56,-23.29,1.37),17)

    camera('08 • High court',(24,34,42),(0,138,60),20)
    camera('09 • Maritime guilds',(105,-66,20),(151,-24,7),28)
    camera('10 • Royal library',(-132,-28,13),(-156,23,14),28)
    camera('11 • The Isles',(55,-509,1595),(0,30,1),27.5)
    camera('12 • Sainte Aurélie',(-19.4,-117.15,1.7),(-37,-118.21,4.52),16)
    camera('13 • Sanctuary',(0,122.86,26.88),(0,153,35.98),18)
    camera('14 • Sunset on the lake',(-98,-187,68),(0,28,33),36)

    camera('15 • The opera',(-158,137.32,1.79),(-158,152.5,4.42),17)
    camera('16 • The seven springs',(-156.65,94.85,1.85),(-158,106.24,4.59),17)
    camera('17 • Whitelace glasshouse',(-100.95,137.79,1.76),(-102,150.2,4.62),18)
    camera('18 • The harbour fleet',(50.5,5.5,6.8),(66,29,4),30)
    camera('19 • The mill',(-125,-188,12),(-149,-152,12),24)
    camera('20 • Mistfall',(8,51,12),(31,96,7.6),37)
    camera('21 • Library',(-157.1,17.2,1.7),(-159,32,6),16)
    camera('22 • West court',(-142,-56,2.1),(-152,-27,5),27)
    camera('23 • Highlands',(76,-115,48),(0,36,26),27)

    camera('24 • Summer palace',(91,228,13),(77,275,16.6),19.7)
    camera('25 • Master weavers',(248,89,7),(242,122,12),19)
    camera('26 • The dockyard',(277,-27,15),(244,11,5),25)
    camera('27 • Castle gate',(-38,-139,31),(0,19,14),42)
    camera('28 • East bank',(19,-158,32),(0,26,30.8),31.5)

    camera('29 • Trophy gallery',(-441,91,1.81),(-443,121,4.1),20)
    camera('30 • The redwoods',(-362,399,7),(-366,374,8.6),22)
    camera('31 • Hunting lodge',(306,419.7,1.7),(309,432,3.52),18)
    camera('32 • Merchants',(124,-322,2.1),(122,-346,5.2),23)
    camera('33 • The west gate',(-21,-74,6),(1,-20,12),37)
    camera('34 • Masonry',(1.1,-52,2.8),(0,-31.5,5.6),30)
    camera('35 • Citadel front',(6,59,9),(0,127,42),19)
    camera('36 • The royal city',(47,-146,43),(0,34,30),35)

    camera('37 • Suburban gardens',(91,-574,59),(0,-502,3),21)
    camera('38 • Market gardens',(3,-514,4),(-40,-475,5),25)

def mask_leaves():
    # Preserve embedded PNG data verbatim when setting glTF alpha-cutout semantics.
    import struct
    f=ROOT/'assets'/'auremont.glb'
    with open(f,'rb') as inp:
        head=inp.read(20)
        old_size=struct.unpack_from('<I',head,12)[0]
        body=json.loads(inp.read(old_size))
        for mat in body['materials']:
            if mat.get('name') in cutouts:
                mat.update(alphaMode='MASK',alphaCutoff=.32,doubleSided=True)
            if mat.get('name') in surfaces.PBR:
                pbr=mat['pbrMetallicRoughness']
                pbr['baseColorFactor']=[*surfaces.PBR[mat['name']][2],1.]
                if 'metallicRoughnessTexture' in pbr:
                    mat['occlusionTexture']=dict(pbr['metallicRoughnessTexture'],strength=.85)
        js=json.dumps(body,separators=(',',':')).encode()
        js+=b' '*((-len(js))%4)
        out=f.with_suffix('.new')
        with open(out,'wb') as dst:
            dst.write(struct.pack('<4sIII4s',b'glTF',2,f.stat().st_size+len(js)-old_size,len(js),b'JSON'))
            dst.write(js)
            import shutil
            shutil.copyfileobj(inp,dst,1024*1024)
    os.replace(out,f)

def animate_skiffs():
    """Preview short departures on the timeline. The game owns the GLB poses."""
    from mathutils import Quaternion
    import docks
    berths = json.loads((HERE / 'skiffs.json').read_text())
    for index, (x, y, yaw) in enumerate(berths):
        name = f'Skiff_{index}'
        hull = bpy.data.objects[name + '_Hull']
        route = put(bpy.data.objects.new(name + '_Route', None), hull.users_collection[0].name)
        route.location = hull.location.copy()
        route.rotation_euler.z = -yaw
        route.empty_display_size = .4
        hull.parent = route
        hull.location = (0, 0, 0)
        hull.rotation_euler.z = 0
        # Moving the hull by hand also carries its fitted pair of oars.
        oars = []
        for side, label in ((-1, 'L'), (1, 'R')):
            oar = bpy.data.objects[f'{name}_{label}']
            oar.parent = hull
            oar.location = (side*.92, -.34, .57)
            oar.rotation_mode = 'QUATERNION'
            oars.append((side, oar))
        moored = any(hypot(x-u,y-v)*PLAN <= 5.5 for u,v,_ in docks.PIERS)
        origin = route.location.copy()
        forward = Vector((sin(yaw), cos(yaw), 0))
        for frame in range(1, scene.frame_end+1, 2):
            t = tau * (frame-1) / (scene.frame_end-2)
            progress = (1-cos(t))*.5 if moored else 0.
            route.location = origin + forward * (3.2*progress)
            # The lowest floorboard sits 27 mm above the water plane.
            route.location.z += .018*sin(2*t+index)
            route.keyframe_insert('location', frame=frame)
            # Same rowlock, grip length and blade feathering as the client.
            phase = tau*(.75 + 2*progress)
            lift, sweep = .155+.132*sin(phase), .21*cos(phase)
            reach = sqrt(.76**2-lift**2-sweep**2)
            for side, oar in oars:
                shaft = Vector((side*reach, sweep, -lift)).normalized()
                swing = Vector((side,0,0)).rotation_difference(shaft)
                feather = max(0., min(1., -3*sin(phase)))
                oar.rotation_quaternion = swing @ Quaternion((1,0,0), side*feather*1.43)
                oar.keyframe_insert('rotation_quaternion', frame=frame)

def main():
    data=world.build()
    print('Built components:',len(lib.parts),'objects',sum(len(p)-2 for f in lib.parts.values() for m,p in f),'triangles',flush=True)
    for name in list(lib.parts):
        object_from_faces(name,lib.parts.pop(name))
    bpy.context.view_layer.update()
    if not os.getenv('NO_GLB'):
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'assets'/'auremont.glb'),export_format='GLB',
             export_yup=True, export_animations=False, export_cameras=False, export_lights=False,
             export_apply=True,export_tangents=True,export_image_format='AUTO')
        mask_leaves()
    (ROOT/'assets'/'town.json').write_text(json.dumps(data,indent=1))
    for obj in list(scene.objects): obj.modifiers.clear()
    studio()
    scene.frame_start=1
    scene.frame_end=144
    animate_skiffs()
    initially_open = {'Window_'+pane['key'] for pane in data['windows'] if pane.get('open')}
    for key,(_,_,_,a,sign) in lib.pivots.items():
        if not sign:
            continue
        obj=bpy.data.objects[key]
        for f,v in ((1,0),(36,0),(62,1),(104,1),(130,0)):
            if key in initially_open:
                v = 1-v
            obj.rotation_euler.z=a+sign*pi/2*v
            obj.keyframe_insert('rotation_euler',index=2,frame=f)
    for f,t in [(1,'Closed'),(36,'Open doors and windows'),(62,'Enter'),(104,'Close doors and windows')]:
        scene.timeline_markers.new(t,frame=f)
    rotor=bpy.data.objects['Mill rotor']
    driver=rotor.driver_add('rotation_euler',1).driver
    driver.expression='(frame-1)*0.015'
    scene.frame_set(1)
    scene.render.engine='CYCLES'
    scene.cycles.transparent_max_bounces=32
    scene.cycles.samples=24
    scene.cycles.max_bounces=5
    scene.cycles.diffuse_bounces=2
    scene.cycles.use_denoising=True
    scene.render.resolution_x=2160
    scene.render.resolution_y=1350
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.31
    scene.render.filepath='//previews/auremont.png'
    bpy.ops.file.pack_all()
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.clip_end=3700
                view.region_3d.view_perspective='CAMERA'
                view.region_3d.view_camera_zoom=0
                view.overlay.show_overlays=False
                view.shading.color_type='MATERIAL'
                view.shading.show_cavity=True
                view.shading.cavity_type='WORLD'
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Auremont.blend'),compress=True)
if __name__=='__main__': main()
