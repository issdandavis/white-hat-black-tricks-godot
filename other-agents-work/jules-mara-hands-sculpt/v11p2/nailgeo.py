import bpy, numpy as np
from mathutils.bvhtree import BVHTree
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
dg=bpy.context.evaluated_depsgraph_get()
bvh=BVHTree.FromObject(body,dg)
for o in bpy.data.objects:
    if '_nail_' in o.name.lower() and o.name.endswith('_r'):
        ev=o.evaluated_get(dg); m=ev.to_mesh()
        ds=[];inside=0
        P=[ev.matrix_world @ v.co for v in m.vertices]
        cen=sum(P, P[0]*0)/len(P)
        for p in P:
            loc,n,idx,dist=bvh.find_nearest(p)
            s=1 if (p-loc).dot(n)>=0 else -1
            ds.append(dist*s*1000)
            if s<0: inside+=1
        ds=np.array(ds)
        print(o.name, 'dist to skin mm: min %.2f p10 %.2f median %.2f max %.2f'%(ds.min(),np.percentile(ds,10),np.median(ds),ds.max()), 'verts inside skin', inside, '/', len(ds))
