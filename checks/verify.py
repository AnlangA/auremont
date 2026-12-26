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
