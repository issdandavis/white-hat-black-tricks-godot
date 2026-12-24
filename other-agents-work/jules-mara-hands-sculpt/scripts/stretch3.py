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
A,E,hv,W=load(a[0])
for p in a[1:]:
    Bx,_,_,_=load(p)
    l0=np.linalg.norm(A[E[:,0]]-A[E[:,1]],axis=1); l1=np.linalg.norm(Bx[E[:,0]]-Bx[E[:,1]],axis=1)
    r=(l1+1e-6)/(l0+1e-6)
    hm=np.array([ (e[0] in hv and e[1] in hv) for e in E]) & (l0>0.0005)
    # non-thumb fingers
    nt=np.array([any(w>0.3 and ('thumb' not in b) and any(f in b for f in ['index','middle','ring','pinky']) for b,w in W[e[0]].items()) for e in E])
    print('S3',p.split('/')[-1],'nonthumb-finger edges',int((hm&nt).sum()),' >1.8x:',int((hm&nt&(r>1.8)).sum()),' <0.55x:',int((hm&nt&(r<0.55)).sum()), ' max ratio', round(r[hm&nt].max(),2))
    thumb=np.array([any(w>0.3 and 'thumb' in b for b,w in W[e[0]].items()) for e in E])
    print('S3   thumb edges >1.8x:',int((hm&thumb&(r>1.8)).sum()),'<0.55x',int((hm&thumb&(r<0.55)).sum()))
