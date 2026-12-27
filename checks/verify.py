"""Verify the packed scene and walk data agree. Uses NumPy to check binary buffers."""
from pathlib import Path
import math, struct, json, mmap
import numpy as np
root = Path(__file__).resolve().parent.parent
data = json.loads((root/'assets/town.json').read_text())
with open(root/'assets/auremont.glb','rb') as file:
    binary = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
magic, ver, length, n, typ = struct.unpack_from('<4sIII4s',binary)
assert (magic,ver,length,typ)==(b'glTF',2,len(binary),b'JSON')
body = json.loads(binary[20:20+n])
assert struct.unpack_from('<I4s',binary,20+n)==(len(binary)-28-n,b'BIN\x00')
assert all('uri' not in item for item in body['images']+body['buffers'])
nodes={node['name']: node for node in body['nodes']}
assert len(nodes)==len(body['nodes'])
expected=set()
for d in data['doors']:
    a=d['a']
    for sign in ((1,-1) if d['double'] else (1,)):
        name='Door_'+d['key']+('_L' if sign==1 else '_R')
        expected.add(name)
        item=nodes[name]
        assert 'mesh' in item
        centre=(d['x']-sign*d['w']*.5*math.cos(a),d['z'],-d['y']+sign*d['w']*.5*math.sin(a))
        assert math.dist(centre,item['translation']) < .0003,(name,centre,item)
        rot=item.get('rotation',[0,0,0,1])
        assert abs(abs(rot[1]*math.sin(a/2)+rot[3]*math.cos(a/2))-1)<.00001
assert expected=={name for name in nodes if name.startswith('Door_')}
windows = data['windows']
assert windows
assert {name for name in nodes if name.startswith('Window_')} == {
    f'Window_W{i}' for i in range(len(windows))}
window_meshes = set()
for index, pane in enumerate(windows):
    assert pane['key'] == f'W{index}' and pane['w'] > 0 and pane['h'] > 0
    name = 'Window_' + pane['key']
    item = nodes[name]
    a = pane['a']
    # Runtime interaction targets the centre but the node rotates at the left jamb.
    hinge = (pane['x'] - math.cos(a)*pane['w']/2, pane['z'],
             -pane['y'] + math.sin(a)*pane['w']/2)
    assert math.dist(hinge,item['translation']) < .0003, (name,hinge,item)
    rot = item.get('rotation',[0,0,0,1])
    assert abs(abs(rot[1]*math.sin(a/2)+rot[3]*math.cos(a/2))-1) < .00001, name
    window_meshes.add(item['mesh'])
for mesh in window_meshes:
    primitives = body['meshes'][mesh]['primitives']
    assert len(primitives) == 1 and 'COLOR_0' in primitives[0]['attributes'], mesh
print(f"{len(windows):,} windows | {len(window_meshes):,} distinct pane meshes")
skiffs = json.loads((root/'art/skiffs.json').read_text())
piers = json.loads((root/'art/piers.json').read_text())
assigned = set()
for i,(x,y,yaw) in enumerate(skiffs):
    for part, side in [('Hull',0),('L',-1),('R',1)]:
        name = f'Skiff_{i}_{part}'
        item = nodes[name]
        dx,dy,z = (side*.92,-.34,.57) if side else (0.,0.,0.)
        u = x*data['plan_scale']+dx*math.cos(yaw)+dy*math.sin(yaw)
        v = y*data['plan_scale']-dx*math.sin(yaw)+dy*math.cos(yaw)
        assert 'mesh' in item and math.dist((u,z-4.5,-v),item['translation']) < .0003, name
for x,y,a in piers:
    nearby = [i for i,(u,v,_) in enumerate(skiffs)
              if math.hypot(u-x,v-y)*data['plan_scale'] <= 5.5
              and (u-x)*math.sin(a)-(v-y)*math.cos(a)>0]
    assert len(nearby)==1 and nearby[0] not in assigned, ('Unserved or duplicate berth',x,y)
    assigned.add(nearby[0])
print(f"{len(assigned)} stocked piers | {len(skiffs)} skiffs with paired oars")
assert 'Mill rotor' in nodes
def read(i):
    accessor=body['accessors'][i]
    view=body['bufferViews'][accessor['bufferView']]
    dt=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[accessor['componentType']])
    width={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[accessor['type']]
    offset=28+n+view['byteOffset']+accessor.get('byteOffset',0)
    pitch=view.get('byteStride',dt.itemsize*width)
    return np.ndarray((accessor['count'],width),dtype=dt,buffer=binary,offset=offset,strides=(pitch,dt.itemsize))
triangles=0
for mesh in body['meshes']:
    for primitive in mesh['primitives']:
        indices=read(primitive['indices'])
        assert indices.size%3==0
        triangles+=indices.size//3
        attrs=primitive['attributes']
        positions=read(attrs['POSITION'])
        assert indices.max()<len(positions),mesh['name']
        for k,i in attrs.items():
            array=read(i)
            assert len(array)==len(positions) and np.isfinite(array).all(),(mesh['name'],k)
print(f"{triangles:,} triangles | {len(nodes)} nodes | {len(expected)} hinges | {len(data['doors'])} entrances")
print(f"{len(data['lights'])} interior/accent lights | {len(data['blocks'])} blocks | {len(data['shelters'])} roof masks")
print(f"{len(body['images'])} embedded images | {len(body['materials'])} materials | {length/1048576:.1f} MiB GLB")

# The walk grid handles street level, then the mesh takes over on the first
# tread. Check both the approach clearance and the stacked storey coordinates.
flights = np.asarray(data['stairs'])
assert flights.ndim == 2 and flights.shape[1] == 7 and np.isfinite(flights).all()
assert np.all(flights[:, 4] >= 1) and np.all(flights[:, 5:] > 0)
bx, by, bw, bd, ba = np.asarray(data['blocks']).T
cos_a, sin_a = np.cos(ba), np.sin(ba)
for x, y, z, a, width, run, rise in flights:
    if min(abs(z-ground) for ground in (0, 4.5, 25)) > .1:
        continue
    dx, dy = x+.22*math.sin(a)-bx, y-.22*math.cos(a)-by
    gap_x = np.maximum(0, np.abs(dx*cos_a + dy*sin_a)-bw/2)
    gap_y = np.maximum(0, np.abs(dy*cos_a - dx*sin_a)-bd/2)
    assert np.min(gap_x**2 + gap_y**2) >= .28**2, ('Blocked stair approach', x, y, z)

for door in data['doors']:
    if not door['key'].startswith('Shop'):
        continue
    dx, dy = flights[:,0]-door['x'], flights[:,1]-door['y']
    c, s = math.cos(door['a']), math.sin(door['a'])
    right, inward = (dx*c + dy*s)/data['plan_scale'], (dy*c - dx*s)/data['plan_scale']
    runs = flights[(right > 1.5) & (right < 3.5) & (inward > .6) & (inward < 2.8)]
    upper_storeys = 2 if int(door['key'][4:]) % 22 in (3, 8, 9, 11) else 1
    assert len(runs) == upper_storeys, door['key']
    assert abs(runs[0,2]-door['z']) < .1, door['key']
    for lower, upper in zip(runs,runs[1:]):
        assert abs(lower[2]+lower[6]-upper[2]) < .01, door['key']
print(f"{len(flights)} stair flights with clear ground-level approaches")
