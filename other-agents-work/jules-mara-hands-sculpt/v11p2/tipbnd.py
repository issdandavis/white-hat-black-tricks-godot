import bpy, sys, numpy as np, bmesh
from collections import Counter
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
M=np.array(body.matrix_world)
CO=np.array([tuple(v.co) for v in me.vertices])@M[:3,:3].T+M[:3,3]
bm=bmesh.new(); bm.from_mesh(me)
bnd=[e for e in bm.edges if len(e.link_faces)==1]
print('FILE', bpy.data.filepath.split('/')[-1], 'boundary edges', len(bnd), 'verts', len(me.vertices))
vg={g.index:g.name for g in body.vertex_groups}
c=Counter()
for e in bnd:
    for v in e.verts:
        gs=sorted(body.data.vertices[v.index].groups, key=lambda g:-g.weight)
        if gs: c[vg[gs[0].group]]+=1
print(c.most_common(20))
# loops
import collections
adj=collections.defaultdict(list)
for e in bnd:
    a,b=e.verts[0].index,e.verts[1].index; adj[a].append(b); adj[b].append(a)
seen=set(); loops=[]
for v in adj:
    if v in seen: continue
    st=[v]; comp=[]
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x); comp.append(x); st+=adj[x]
    loops.append(comp)
for comp in sorted(loops, key=len, reverse=True):
    P=CO[comp]; gs=Counter()
    for i in comp:
        g=sorted(body.data.vertices[i].groups, key=lambda g:-g.weight)
        if g: gs[vg[g[0].group]]+=1
    print('  loop verts', len(comp), 'extent mm', np.round((P.max(0)-P.min(0))*1000,1), 'groups', gs.most_common(3))
