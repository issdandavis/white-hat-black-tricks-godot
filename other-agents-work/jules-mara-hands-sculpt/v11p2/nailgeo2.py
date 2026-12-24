import bpy, numpy as np
from mathutils.bvhtree import BVHTree
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
dg=bpy.context.evaluated_depsgraph_get()
bvh=BVHTree.FromObject(body,dg)
for o in bpy.data.objects:
    if '_nail_' in o.name.lower() and o.name.endswith('_r') and 'index' in o.name:
        # boundary verts
        me=o.data
        from collections import Counter
        ec=Counter()
        for p in me.polygons:
            for ek in p.edge_keys: ec[ek]+=1
        bnd=set(i for ek,c in ec.items() if c==1 for i in ek)
        ev=o.evaluated_get(dg); m=ev.to_mesh()
        rows=[]
        for i,v in enumerate(m.vertices):
            p=ev.matrix_world @ v.co
            loc,n,idx,dist=bvh.find_nearest(p)
            s=1 if (p-loc).dot(n)>=0 else -1
            rows.append((i, s*dist*1000, i in bnd, v.normal.z))
        b=[r[1] for r in rows if r[2]]; nb=[r[1] for r in rows if not r[2]]
        print(o.name,'boundary verts',len(b),'dist %.2f..%.2f median %.2f'%(min(b),max(b),np.median(b)) if b else '')
        print('  interior verts',len(nb),'dist %.2f..%.2f median %.2f'%(min(nb),max(nb),np.median(nb)))
        # thickness: pair nearest? print bbox dims
        P=np.array([tuple(v.co) for v in me.vertices]); print('  local dims mm', np.round((P.max(0)-P.min(0))*1000,2))
