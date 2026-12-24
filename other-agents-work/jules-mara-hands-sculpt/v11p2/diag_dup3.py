import bpy, bmesh
import numpy as np
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
bm=bmesh.new(); bm.from_mesh(me)
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; comp=[]; seen.add(v.index)
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            o=e.other_vert(x)
            if o.index not in seen: seen.add(o.index); st.append(o)
    isl.append(comp)
big=[c for c in isl if len(c)==6829]
for c in big:
    P=np.array([v.co[:] for v in c]); print('bbox', np.round(P.min(0),3), np.round(P.max(0),3), 'mats', set(f.material_index for v in c for f in v.link_faces))
A=np.array([v.co[:] for v in big[0]]); Bm=np.array([v.co[:] for v in big[1]])
# mirror?
Am=A*np.array([-1,1,1])
from mathutils.kdtree import KDTree
kd=KDTree(len(Bm))
for i,p in enumerate(Bm): kd.insert(p,i)
kd.balance()
d=[kd.find(p)[2] for p in Am]
print('mirror match median mm', np.median(d)*1000, 'max', np.max(d)*1000)
# material assignment per island
print('slots', [s.material.name for s in body.material_slots])
for c in isl:
    mats=set(f.material_index for v in c for f in v.link_faces)
    P=np.array([v.co[:] for v in c])
    print(len(c), mats, np.round(P.min(0),2), np.round(P.max(0),2))
