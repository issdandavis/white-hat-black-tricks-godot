import bpy, sys, numpy as np, bmesh
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
print('FILE', bpy.data.filepath.split('/')[-1], 'verts', len(me.vertices), 'polys', len(me.polygons))
hv=sorted(hand_vert_indices(me))
print('hand verts', len(hv))
bm=bmesh.new(); bm.from_mesh(me)
# islands
bm.verts.ensure_lookup_table()
seen=set(); isl=[]
hvs=set(hv)
for i in hv:
    if i in seen: continue
    st=[bm.verts[i]]; comp=[]
    seen.add(i)
    while st:
        v=st.pop(); comp.append(v.index)
        for e in v.link_edges:
            o=e.other_vert(v)
            if o.index not in seen:
                seen.add(o.index); st.append(o)
    isl.append(comp)
print('islands touching hand', [(len(c)) for c in sorted(isl,key=len,reverse=True)][:10])
# duplicate positions
co=np.array([tuple(v.co) for v in me.vertices])
from collections import Counter
keys=Counter(tuple(np.round(co[i],6)) for i in hv)
dups=sum(c-1 for c in keys.values() if c>1)
print('duplicate-position hand verts', dups)
# nonmanifold
print('nonmanifold edges in hand', sum(1 for e in bm.edges if not e.is_manifold and e.verts[0].index in hvs))
# shape keys
print('shapekeys', [ (k.name, round(k.value,3)) for k in me.shape_keys.key_blocks] if me.shape_keys else None)
print('materials', [s.material.name if s.material else None for s in body.material_slots])
