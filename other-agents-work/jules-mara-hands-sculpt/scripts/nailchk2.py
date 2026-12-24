import bpy, numpy as np
from mathutils.bvhtree import BVHTree
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
V=[tuple(k.co) for k in me.shape_keys.key_blocks[0].data]
P=[tuple(p.vertices) for p in me.polygons]
bvh=BVHTree.FromPolygons(V,P)
for o in bpy.data.objects:
    if 'Nail' in o.name and o.name.lower().endswith('_l'):
        nv=np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        ds=[]
        for p in nv:
            loc,n,idx,d=bvh.find_nearest(p)
            if loc is not None:
                sgn=np.sign((p-np.array(loc)).dot(np.array(n)))
                ds.append(sgn*d*1000)
        ds=np.array(ds)
        print('NC',o.name,'verts',len(nv),'signed dist to body mm: min %.2f med %.2f max %.2f outside frac %.2f'%(ds.min(),np.median(ds),ds.max(),(ds>0).mean()), 'mats',[m.name if m else None for m in o.data.materials], 'hide',o.hide_render)
