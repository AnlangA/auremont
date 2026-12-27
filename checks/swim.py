"""Bake the playable lake at swimmer height from the glTF triangle soup.

Run python3 checks/swim.py after art/build.py. The headerless mask uses
Blender east/north physical metres, 4 cells/metre, origin (-1728,-1728).
A set bit is traversable. Rows run south to north and bits are LSB first.
"""
import json
import mmap
from pathlib import Path
import struct

import numpy as np
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parent.parent / 'assets'
SIZE = 13824
CELLS = 4
SEA = -4.5
HEAD = -3.60
# The surface itself, the wakes of the lake traders and cascade spray.
PASS_THROUGH = {
    'water', '#94c9c2', '#318791', '#56a5a7', '#71b8bc',
    '#8ac8c9', '#a5dbda', '#c5e7e4', '#e2f5ed', '#f9fcf4'
}


def cell(x):
    return int(np.floor(x * CELLS + SIZE // 2))


def clip(points, plane, keep_above):
    """Clip one triangle/polygon to a horizontal halfspace in glTF Y-up space."""
    clipped = []
    a = points[-1]
    keep_a = a[1] >= plane if keep_above else a[1] <= plane
    for b in points:
        keep_b = b[1] >= plane if keep_above else b[1] <= plane
        if keep_a != keep_b:
            t = (plane - a[1]) / (b[1] - a[1])
            clipped.append((a[0] + t*(b[0]-a[0]), plane, a[2] + t*(b[2]-a[2])))
        if keep_b:
            clipped.append(b)
        a, keep_a = b, keep_b
    return clipped


def rasterize(binary, draw):
    magic, version, length, size, tag = struct.unpack_from('<4sIII4s', binary)
    assert (magic, version, length, tag) == (b'glTF', 2, len(binary), b'JSON')
    data = json.loads(binary[20:20+size])

    def read(acc, width):
        view = data['bufferViews'][acc['bufferView']]
        dtype = np.dtype({5126:'<f4', 5125:'<u4', 5123:'<u2', 5121:'u1'}[acc['componentType']])
        start = 28 + size + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        return np.ndarray((acc['count'], width), dtype=dtype, buffer=binary, offset=start,
                          strides=(view.get('byteStride', dtype.itemsize*width), dtype.itemsize))

    count = 0
    for node in data['nodes']:
        name = node.get('name', '')
        # Skiffs are mobile. Only the runtime knows their current footprints.
        if 'mesh' not in node or name.startswith(('Door_', 'Window_', 'Mill rotor', 'Swim ladder', 'Skiff_')):
            continue
        if any(k in node for k in ('rotation', 'scale', 'matrix')):
            raise ValueError(f'Apply the object transform before baking {name}')
        offset = np.asarray(node.get('translation', (0, 0, 0)), dtype=np.float32)
        for prim in data['meshes'][node['mesh']]['primitives']:
            if data['materials'][prim['material']]['name'] in PASS_THROUGH:
                continue
            # Terrain is a surface mesh. Its banks may be open at their
            # seams, so fill the footprint above the waterline explicitly.
            # Do not do this for jetties and bridges with space underneath.
            terrain = name.startswith(('Lake |', 'Alps |')) or name.endswith(' spring')
            ceiling = float('inf') if terrain else HEAD
            acc = data['accessors'][prim['attributes']['POSITION']]
            if acc['min'][1] + offset[1] > ceiling or acc['max'][1] + offset[1] < SEA:
                continue
            indices = read(data['accessors'][prim['indices']], 1).reshape(-1,3)
            points = read(acc, 3) + offset
            heights = points[:,1][indices]
            hits = indices[(heights.min(axis=1) <= ceiling) & (heights.max(axis=1) >= SEA)]
            for tri in points[hits].tolist():
                poly = clip(clip(tri, SEA, True), ceiling, False)
                # glTF -Z corresponds to north in Blender. Vertical walls
                # project to line segments, so keep even zero-area polygons.
                xy = [(int(x*CELLS + SIZE//2), int(-z*CELLS + SIZE//2)) for x, _, z in poly]
                if len(xy) >= 3:
                    draw.polygon(xy, fill=1)
                elif xy:
                    draw.line(xy + [xy[0]], fill=1)
            count += len(hits)
    pier_count = sum(node.get('name', '').startswith('Bathing pier') for node in data['nodes'])
    return count, pier_count


def connected(water, starts):
    """Four-way flood over horizontal runs, avoiding a Python loop per cell."""
    parents = []

    def root(i):
        while i != parents[i]:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    rows = []
    previous = []
    seeds = {}
    for y, row in enumerate(water):
        changes = np.flatnonzero(row[:-1] != row[1:]).tolist()
        current = []
        k = 0
        for left, right in zip(changes[::2], changes[1::2]):
            i = len(parents)
            parents.append(i)
            while k < len(previous) and previous[k][1] <= left:
                k += 1
            j = k
            while j < len(previous) and previous[j][0] < right:
                a, b = root(i), root(previous[j][2])
                if a != b:
                    parents[a] = b
                j += 1
            current.append((left, right, i))
            for start in starts:
                if y == start[1] and left < start[0] <= right:
                    seeds[start] = i
        previous = current
        rows.append(current)
    assert len(seeds) == len(starts), f'Obstructed lake seeds: {set(starts)-seeds.keys()}'
    selected = {root(i) for i in seeds.values()}
    lake = np.zeros_like(water)
    for y, row in enumerate(rows):
        for left, right, i in row:
            if root(i) in selected:
                lake[y, left+1:right+1] = True
    return lake


def main():
    plan = json.loads((ASSETS/'town.json').read_text())['plan_scale']
    c = lambda x: cell(x * plan)
    obstacles = Image.new('L', (SIZE, SIZE), 0)
    with (ASSETS/'auremont.glb').open('rb') as file, mmap.mmap(
            file.fileno(), 0, access=mmap.ACCESS_READ) as binary:
        count, pier_count = rasterize(binary, ImageDraw.Draw(obstacles))
    # The Alpine shoreline closes the outer lake. Keep an empty border so
    # each scan line of the run-length flood has matched start/end pairs.
    water = np.ones((SIZE, SIZE), dtype=bool)
    water[[0, -1], :] = False
    water[:, [0, -1]] = False
    blocked = np.asarray(obstacles, dtype=bool)
    # One cell of clearance in all directions, including the diagonals.
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            water &= ~np.roll(blocked, (dy,dx), axis=(0,1))
    # County embankments and the Alpine ridges separate the inner lake,
    # the outer bay and the water along the far side of the mountains.
    lake = connected(water, [(c(61),c(-42)), (c(520),c(60)), (c(1300),c(0))])
    for x0, y0, x1, y1 in [(-480, -408, 480, -224), (-480, 344, 480, 462),
                            (-480, -224, -344, 344), (344, -224, 480, 344),
                            (-180, -574, 180, -442)]:
        assert not lake[c(y0):c(y1), c(x0):c(x1)].any(), ('Water under dry land', x0, y0)
    packet = np.packbits(lake, axis=1, bitorder='little').tobytes()
    assert len(packet) == SIZE*SIZE//8

    def can_swim(x,y):
        i = c(y)*SIZE + c(x)
        return bool(packet[i//8] & (1 << (i % 8)))

    # Local coordinates here are before PLAN scaling.
    clear = [(61,-42), (-61,-42), (0,-51.5), (0,-60.75), (165,-46),
             (0,185), (-200,0), (200,0), (58.3675,-5), (-58.3675,-5),
             (0,-219), (-520,60), (520,60), (0,505), (0,-610),
             (-210,-508), (210,-508), (-45,-426), (45,-426),
             (-1300,0), (1300,0), (0,-1300), (0,1300)]
    land = [(0,0), (0,138), (0,-113), (0,-171), (21,-187), (-49,-171), (125,0), (-125,0), (112,123),
            (-112,123), (119,-153), (-119,-153), (0,253), (268,0), (-268,0),
            (165,-55), (0,-56.125), (0,-65.375), (66,29), (-62,53),
            (353,0), (0,-257), (0,375), (0,-508), (900,0), (-900,0), (0,900), (0,-900)]
    docks = []
    # Every berth, including the old cargo-skiff locations, must be navigable.
    for x,y,yaw in json.loads((ASSETS.parent/'art'/'skiffs.json').read_text()):
        for side in (-.92,0,.92):
            for length in (-2.35,0,2.55):
                clear.append((x+(side*np.cos(yaw)+length*np.sin(yaw))/plan,
                              y+(length*np.cos(yaw)-side*np.sin(yaw))/plan))
    piers = json.loads((ASSETS.parent/'art'/'piers.json').read_text())
    assert pier_count == len(piers), (pier_count, len(piers))
    for x, y, angle in piers:
        # Approach and ladder alignment. Also check the centre path
        # under a raised pier while excluding its two outer piles.
        s, co = np.sin(angle), np.cos(angle)
        docks.extend((x+s*t, y-co*t) for t in (-3.86, -.3, .8/plan, 1., 1.5, 2.))
        land.extend((x+dx*co-.3*s, y+dx*s+.3*co) for dx in (-2.335, 2.335))

    failed = [(p,'wet') for p in clear + docks if not can_swim(*p)]
    failed += [(p,'dry') for p in land if can_swim(*p)]
    assert not failed, f'Swimming mask probes failed (position, expected): {failed}'
    temporary = ASSETS/'lake.bin.new'
    temporary.write_bytes(packet)
    temporary.replace(ASSETS/'lake.bin')
    print(f'{count:,} intersecting triangles, {int(lake.sum()):,} connected water cells, '
          f'{lake.sum()/CELLS**2:,.2f} m², {len(packet):,} bytes')
    print(f'Passed {len(clear)+len(docks)+len(land)} probes including all {len(piers)} pier ladders.')


if __name__ == '__main__':
    main()
