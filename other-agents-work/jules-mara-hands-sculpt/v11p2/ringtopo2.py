exec(open('ringtopo.py').read().split('for f in')[0])
import numpy as np
from mathutils import Vector
M=np.array(body.matrix_world)
print('matrix', np.round(M,3).tolist())
co=np.array([tuple(body.matrix_world@v.co) for v in me.vertices])
for f in ['middle']:
    ch=[np.array(x) for x in HF.chains[f]]
    print('chain', np.round(ch,3).tolist())
    d=np.min([np.linalg.norm(co-c,axis=1) for c in ch],axis=0)
    idx=np.argsort(d)[:5]; print('nearest', np.round(d[idx],4), np.round(co[idx],3).tolist())
