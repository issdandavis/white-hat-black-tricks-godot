import bpy, sys
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    me=body.data; kb=me.shape_keys.key_blocks[0]
    return np.array([tuple(kb.data[i].co) for i in range(len(me.vertices))])
A=load(a[0]); B=load(a[1])
print('CMP', A.shape, B.shape)
d=np.linalg.norm(B-A,axis=1)
for i in [2666,12060,10836,9625]:
    print('CMP',i,np.round(A[i],4),np.round(B[i],4), round(d[i]*1000,2))
idx=np.argsort(-d)[:15]
for i in idx: print('CMP big',i,round(d[i]*1000,2),np.round(A[i],3),np.round(B[i],3))
