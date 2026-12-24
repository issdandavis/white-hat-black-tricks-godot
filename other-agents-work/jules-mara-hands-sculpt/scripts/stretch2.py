import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
a=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    me=body.data
    B=np.array([tuple(k.co) for k in me.shape_keys.key_blocks[0].data])
    E=np.array([tuple(e.vertices) for e in me.edges])
    return B,E,set(hand_vert_indices(me)),bone_weights(body)
A,E,hv,W=load(a[0]); Bx,_,_,_=load(a[1])
l0=np.linalg.norm(A[E[:,0]]-A[E[:,1]],axis=1); l1=np.linalg.norm(Bx[E[:,0]]-Bx[E[:,1]],axis=1)
r=(l1+1e-6)/(l0+1e-6)
from collections import Counter
cnt=Counter()
for k in range(len(E)):
    if E[k][0] in hv and E[k][1] in hv and l0[k]>0.0005 and (r[k]>1.8 or r[k]<0.55):
        ws=Counter()
        for v in E[k]:
            for b,w in W[v].items():
                if w>0.3: ws[b]+=1
        key=tuple(sorted(ws))
        cnt[key]+=1
print('S2',a[1].split('/')[-1])
for k,v in cnt.most_common(20): print('S2  ',v,k)
