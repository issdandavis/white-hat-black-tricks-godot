import bpy, sys
import numpy as np
from mathutils.kdtree import KDTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
a=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    me=body.data
    B=np.array([tuple(k.co) for k in me.shape_keys.key_blocks[0].data])
    return B,set(hand_vert_indices(me)),me
A,hv,me=load(a[0])
H=sorted(hv)
kd=KDTree(len(H))
for k,i in enumerate(H): kd.insert(A[i],k)
kd.balance()
pairs=[]
for k,i in enumerate(H):
    for co,j,d in kd.find_range(A[i],0.0002):
        if j>k: pairs.append((i,H[j]))
pairs=np.array(pairs)
print('SEAM coincident hand pairs in v8:',len(pairs))
for p in a[1:]:
    Bx,_,_=load(p)
    d=np.linalg.norm(Bx[pairs[:,0]]-Bx[pairs[:,1]],axis=1)
    print('SEAM',p.split('/')[-1],'pairs split >0.5mm:',int((d>0.0005).sum()),'>2mm:',int((d>0.002).sum()),'max mm',round(d.max()*1000,2))
    ii=np.argsort(-d)[:5]
    for k in ii: print('SEAM   ',pairs[k], round(d[k]*1000,2), np.round(A[pairs[k][0]],3))
