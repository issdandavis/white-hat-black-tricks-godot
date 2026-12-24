import sys
import bpy, numpy as np, bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
me=body.data
hv=set(hand_vert_indices(me))
# split faces into islands
bm=bmesh.new(); bm.from_mesh(me)
bm.faces.ensure_lookup_table()
seen=set(); isl=[]
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; comp=[]; seen.add(f.index)
    while st:
        x=st.pop(); comp.append(x)
        for e in x.edges:
            for g in e.link_faces:
                if g.index not in seen: seen.add(g.index); st.append(g)
    isl.append(comp)
print('face islands', sorted([len(c) for c in isl], reverse=True)[:8])
# for hand islands, compute overlap: for each hand face, ray along normal inward and see other face
from collections import Counter
vg={g.index:g.name for g in body.vertex_groups}
for comp in sorted(isl,key=len,reverse=True)[:6]:
    vs=set(v.index for f in comp for v in f.verts)
    co=np.array([tuple(me.vertices[i].co) for i in vs])
    c=Counter()
    for i in vs:
        gs=sorted(me.vertices[i].groups,key=lambda g:-g.weight)
        if gs: c[vg[gs[0].group]]+=1
    mats=Counter(f.material_index for f in comp)
    print('island faces',len(comp),'verts',len(vs),'bbox',np.round(co.min(0),3),np.round(co.max(0),3),'mats',mats.most_common(2),'groups',c.most_common(4))
