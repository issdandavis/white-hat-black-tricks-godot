import bpy, sys
import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
N=len(me.vertices)
CO=np.array([tuple(basis.data[i].co) for i in range(N)])@M[:3,:3].T+M[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
# edge->faces count overall (nonmanifold)
ec=Counter()
for p in me.polygons:
    for ek in p.edge_keys: ec[ek]+=1
print('edges by face count', Counter(ec.values()))
HF=HandFrame(arm,'r')
bvh=BVHTree.FromPolygons([tuple(x) for x in CO],[tuple(p.vertices) for p in me.polygons], all_triangles=False)
def grp(i):
    best=max(W[i].items(), key=lambda kv: kv[1]) if W[i] else ('?',0)
    return best[0]
for f in ['index','middle','ring','pinky']:
    fw={i: sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3)) for i in hv if CO[i][0]<0}
    ids=set(i for i in fw if fw[i]>0.25)
    polys=[p for p in me.polygons if all(v in ids for v in p.vertices)]
    ef={}
    for p in polys:
        for ek in p.edge_keys: ef.setdefault(ek,[]).append(p)
    folds=[]
    for ek,ps in ef.items():
        if len(ps)==2:
            a=np.array(ps[0].normal); b=np.array(ps[1].normal)
            ang=np.degrees(np.arccos(np.clip(a.dot(b),-1,1)))
            if ang>100: folds.append((round(ang), ps[0].index, ps[1].index, [grp(v) for v in ek]))
    print(f, 'folds', len(folds))
    for x in folds[:8]: print('    fold', x)
    # close non-adjacent pairs: classify
    kinds=Counter(); ex={}
    for p in polys:
        c0=np.mean([CO[v] for v in p.vertices],axis=0); vs=set(p.vertices)
        for (loc,nor,idx,dist) in bvh.find_nearest_range(tuple(c0), 0.0006):
            q=me.polygons[idx]
            if q.index==p.index or (vs & set(q.vertices)): continue
            qg=Counter(grp(v) for v in q.vertices).most_common(1)[0][0]
            # opposite facing?
            dp=float(np.dot(np.array(p.normal), np.array(q.normal)))
            k=(qg.split('_0')[0] if '_0' in qg else qg, 'opp' if dp< -0.5 else ('same' if dp>0.5 else 'perp'))
            kinds[k]+=1; ex.setdefault(k,(p.index, idx, round(dist*1000,2), tuple(np.round(c0,3))))
    print('   close pairs by other-face group:', dict(kinds))
    for k,v in list(ex.items())[:6]: print('     ex', k, v)
