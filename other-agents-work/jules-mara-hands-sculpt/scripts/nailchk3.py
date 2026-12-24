import bpy, numpy as np
from mathutils.bvhtree import BVHTree
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
V=np.array([tuple(k.co) for k in me.shape_keys.key_blocks[0].data])
for o in bpy.data.objects:
    if 'Nail' in o.name and o.name.lower().endswith('_l'):
        nv=np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        c=nv.mean(0)
        d=np.linalg.norm(V-c,axis=1)
        near=np.argsort(d)[:12]
        print('N3',o.name,'centroid',np.round(c,4),'scale',tuple(round(s,3) for s in o.scale),'nearest body dist mm',round(d.min()*1000,2),'nail bbox',np.round(nv.max(0)-nv.min(0),4))
