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
    hv=set(hand_vert_indices(me))
    return B,E,hv,body
A,E,hv,_=load(a[0]); Bx,_,_,_=load(a[1])
l0=np.linalg.norm(A[E[:,0]]-A[E[:,1]],axis=1); l1=np.linalg.norm(Bx[E[:,0]]-Bx[E[:,1]],axis=1)
hm=np.array([ (e[0] in hv and e[1] in hv) for e in E])
r=(l1+1e-6)/(l0+1e-6)
bad=np.where(hm & ((r>2.0)|(r<0.5)) & (l0>0.0005))[0]
print('ST', a[1].split('/')[-1], 'hand edges', hm.sum(), 'stretched >2x or <0.5x:', len(bad))
for k in bad[np.argsort(-np.abs(np.log(r[bad])))][:8]:
    print('ST  ', E[k], 'l0 %.2f l1 %.2f mm'%(l0[k]*1000,l1[k]*1000), np.round(A[E[k][0]],3), 'side', 'L' if A[E[k][0]][0]>0 else 'R')
