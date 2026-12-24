import bpy, bmesh
from mathutils.kdtree import KDTree
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
bm=bmesh.new(); bm.from_mesh(me)
# islands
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
isl.sort(key=len, reverse=True)
print('islands', len(isl), [len(c) for c in isl[:30]])
for c in isl[1:30]:
    xs=[v.co for v in c]
    cx=sum(xs, xs[0]*0)/len(xs)
    print('  island n',len(c),'center',tuple(round(a,3) for a in cx))
