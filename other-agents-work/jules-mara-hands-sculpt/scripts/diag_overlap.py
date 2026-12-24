import bpy, sys
import numpy as np
from mathutils.kdtree import KDTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks[0]
B=np.array([tuple(k.co) for k in kb.data])
hv=hand_vert_indices(me)
groups=weld_groups(me,hv)
print('DO hand verts', len(hv), 'weld groups', len(groups))
reps=[g[0] for g in groups]
P=B[reps]
kd=KDTree(len(P))
for i,p in enumerate(P): kd.insert(p,i)
kd.balance()
cnt=0; ds=[]
for i,p in enumerate(P):
    for (co,j,d) in kd.find_range(p, 0.0006):
        if j>i: cnt+=1; ds.append(d)
print('DO close pairs (<0.6mm) between distinct welded positions:', cnt)
# components
import collections
adj=collections.defaultdict(set)
idx={v:k for k,v in enumerate(reps)}
gidx={}
for k,g in enumerate(groups):
    for v in g: gidx[v]=k
hs=set(hv)
for e in me.edges:
    a,b=e.vertices
    if a in hs and b in hs: adj[gidx[a]].add(gidx[b]); adj[gidx[b]].add(gidx[a])
seen=set(); comps=[]
for k in range(len(groups)):
    if k in seen: continue
    st=[k]; seen.add(k); n=0
    while st:
        x=st.pop(); n+=1
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    comps.append(n)
print('DO components', sorted(comps, reverse=True)[:10])
