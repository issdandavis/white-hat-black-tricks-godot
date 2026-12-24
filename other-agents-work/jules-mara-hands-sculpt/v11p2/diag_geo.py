import bpy, bmesh
import numpy as np
from mathutils.bvhtree import BVHTree
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
print('FILE', bpy.data.filepath.split('/')[-1], 'verts', len(me.vertices), 'polys', len(me.polygons), 'sk', [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None)
bm=bmesh.new(); bm.from_mesh(me)
nm=[e for e in bm.edges if not e.is_manifold]
print('nonmanifold edges', len(nm), 'boundary', sum(1 for e in nm if e.is_boundary))
# loose / duplicate verts
from collections import Counter
c=Counter(tuple(round(x,6) for x in v.co) for v in me.vertices)
print('dup positions', sum(v-1 for v in c.values() if v>1))
# overlapping faces: bvh overlap
bvh=BVHTree.FromBMesh(bm, epsilon=0.0)
ov=bvh.overlap(bvh)
print('self overlap pairs', len(ov))
# faces with flipped normal relative to neighbours
bad=0
for e in bm.edges:
    if len(e.link_faces)==2:
        a,b=e.link_faces
        if a.normal.dot(b.normal)<-0.3: bad+=1
print('sharp-flip edges', bad)
# degenerate faces
print('tiny faces', sum(1 for f in bm.faces if f.calc_area()<1e-9))
