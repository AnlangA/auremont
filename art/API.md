Auremont. Blender meters, x east, y north, z UP. SOUTH = front facing -Y. Only write your assigned module, use from atelier import * (also imports math.*, random). No bpy or dependencies in components. Use a local rng=random.Random(seed). Core implemented by root.
Geometry is batched by material in each group. Normals automatically double sided, use outward winding if possible. API exact:
group(name) # start new Blender object; use unique English name before each major building/section
with frame(x,y,z=0,a=0): # transforms nested geometry, collisions and doors; translations then rotation radians CCW around Z, local -Y outward
    box(x,y,z,w,d,h,m,a=0) # xyz CENTER, a radians CCW around Z
    cyl(x,y,z,r,h,m,n=16,top=None) # xyz CENTER, optional top radius
    ball(x,y,z,rx,ry,rz,m,n=8) # low poly ellipsoid
    beam(p,q,r,m,n=6,r2=None) # circular, p,q triples
    bar(p,q,w,d,m) # rectangular beam width perpendicular to line in XZ, depth approx along Y, for gables etc.
    face(points,m) # single polygon 3d tuples
    solid(poly,y1,y2,m) # polygon in XZ as [(x,z),...] extrude in y from y1 to y2
    arch(x,y,z,w,h,d,m,n=12) # FILLED arch semicircular top w/ straight sides total h, z BOTTOM, center y
    trim(x,y,z,w,h,d,t,m,n=12) # arch outline surround extends t outside w,h, z bottom
    window(x,y,z,w,h) # fancy mullioned arched window + surround, z BOTTOM, on surface y, projects toward -Y, exterior
    lantern(x,y,z) # ornate vertical glowing lamp, center
    banner(x,y,z,w,h) # red gold heraldic hanging banner height h, z TOP, facing -Y
    flag(x,y,z,s=1) # billowing pennant on pole, z BOTTOM, overall height 3*s
    block(x,y,w,d,a=0) # BOX 2D collider centered x,y rotates a relative frame; for all impassable things on walking level
    door(key,label,x,y,z,w=1.65,h=2.65,double=False) # generates furnished animated arched door width w total height h z BOTTOM y CENTER; opens INWARDS toward +Y. exact arch opening supplied by you, trim by you, no threshold block. key unique ASCII like Inn; label readable English
    portal(x,y,z,w,h,d,m,span,height) # like centered box width span depth d height height with centered arched cutout of w,h starting at bottom z. ALSO generates matching colliders, NO door, NO trim.
Palette m is str. stone (ivory warm castle limestone textured ashlar), light (cut golden cream limestone), shade (muted taupe stone), rock (dark neutral stone blocks textured), plaster (vanilla stucco), ochre (saffron plaster), rose (clay pink plaster), sage (muted turquoise plaster), slate (midnight blue shingled roof textured), blue (lighter denim blue shingled roof textured), copper (aged verdigris), tile (textured fired red tile roof), timber (dark walnut), oak (medium wood), pine (light honey wood), gold, iron, red (crimson), linen (offwhite), navy, glass (dark blue), glow (emissive warm gold), grass, hedge, leaf, moss, autumn, flower, water, paving, gravel, floor (wood planks). Can also use custom '#rrggbb' for flat colors.
