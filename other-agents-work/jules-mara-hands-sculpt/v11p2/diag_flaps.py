import bpy, sys
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter, defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])@M[:3,:3].T+M[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1], 'polys', len(me.polygons), 'verts', N)
def grp(i):
    return max(W[i].items(), key=lambda kv: kv[1])[0] if W[i] else '?'
# boundary edges
ec=Counter()
for p in me.polygons:
    for ek in p.edge_keys: ec[ek]+=1
bnd=[ek for ek,c in ec.items() if c==1]
bg=Counter(grp(v) for ek in bnd for v in ek)
print('boundary edge vertex groups:', bg.most_common(12))
# non-manifold >2
print('edges >2 faces', sum(1 for c in ec.values() if c>2))
# find faces that are "interior flaps": faces with a non-adjacent face within 0.6mm facing same way
bvh=BVHTree.FromPolygons([tuple(x) for x in CO],[tuple(p.vertices) for p in me.polygons], all_triangles=False)
HF=HandFrame(arm,'r')
flag=set()
for p in me.polygons:
    if not all(v in hv for v in p.vertices): continue
    c0=np.mean([CO[v] for v in p.vertices],axis=0)
    if c0[0]>0: continue
    vs=set(p.vertices)
    for (loc,nor,idx,dist) in bvh.find_nearest_range(tuple(c0), 0.0006):
        q=me.polygons[idx]
        if q.index==p.index or (vs & set(q.vertices)): continue
        flag.add(p.index)
print('right-hand faces near non-adjacent face (<0.6mm):', len(flag))
# cluster flagged faces by connectivity
adjf=defaultdict(set)
ef=defaultdict(list)
for p in me.polygons:
    for ek in p.edge_keys: ef[ek].append(p.index)
for ek,ps in ef.items():
    for a in ps:
        for b in ps:
            if a!=b: adjf[a].add(b)
seen=set(); comps=[]
for f0 in flag:
    if f0 in seen: continue
    st=[f0]; comp=[]; seen.add(f0)
    while st:
        x=st.pop(); comp.append(x)
        for y in adjf[x]:
            if y in flag and y not in seen: seen.add(y); comp.append(y)
    comps.append(comp)
comps.sort(key=len, reverse=True)
print('clusters', len(comps), [len(c) for c in comps[:20]])
for c in comps[:14]:
    vs=set(v for fi in c for v in me.polygons[fi].vertices)
    cen=np.mean([CO[v] for v in vs],axis=0)
    g=Counter(grp(v) for v in vs).most_common(2)
    # is cluster a separate component detached? count boundary edges of cluster
    print('   cluster n=%d verts=%d cen=%s groups=%s'%(len(c), len(vs), np.round(cen,3), g))
