import bpy, sys
import numpy as np
from collections import Counter, defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
def grp(i):
    return max(W[i].items(), key=lambda kv: kv[1])[0] if W[i] else '?'
ec=Counter(); ef=defaultdict(list)
for p in me.polygons:
    for ek in p.edge_keys: ec[ek]+=1; ef[ek].append(p.index)
bnd=[ek for ek,c in ec.items() if c==1]
# loop components
adj=defaultdict(list)
for a,b in bnd: adj[a].append(b); adj[b].append(a)
seen=set(); loops=[]
for v in adj:
    if v in seen: continue
    st=[v]; comp=[]; seen.add(v)
    while st:
        x=st.pop(); comp.append(x)
        for y in adj[x]:
            if y not in seen: seen.add(y); comp.append(y)
    loops.append(comp)
loops.sort(key=len, reverse=True)
print('boundary loops', len(loops))
for L in loops:
    if not any(CO[v][0]<0 for v in L) and grp(L[0])!='head': continue
    P=CO[L]; c=P.mean(0)
    rad=np.linalg.norm(P-c,axis=1).max()*1000
    g=Counter(grp(v) for v in L).most_common(2)
    print('  loop n=%d cen=%s radius %.1fmm groups=%s'%(len(L), np.round(c,3), rad, g))
# duplicate faces: same vertex set
fs=Counter(tuple(sorted(p.vertices)) for p in me.polygons)
print('duplicate face sets', sum(1 for v in fs.values() if v>1))
# coincident verts (same position) not connected
from mathutils.kdtree import KDTree
kd=KDTree(len(CO))
for i,p in enumerate(CO): kd.insert(p,i)
kd.balance()
coin=0
edgeset=set(tuple(sorted(e.vertices)) for e in me.edges)
for i,p in enumerate(CO):
    for (co,j,d) in kd.find_range(p, 1e-5):
        if j>i: coin+=1
print('coincident vert pairs', coin)
