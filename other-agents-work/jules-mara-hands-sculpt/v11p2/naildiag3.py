import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
be=body.evaluated_get(dg)
bvh=BVHTree.FromObject(be,dg)
MWb=body.matrix_world
for o in sorted([o for o in bpy.data.objects if '_nail_' in o.name.lower()], key=lambda o:o.name):
    side=o.name[-1]; HF=HandFrame(arm,side)
    dn=Vector(HF.dorsal_n.tolist())
    ds=[]; inside=0
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        loc,nor,idx,dist=bvh.find_nearest(p)
        sgn=1 if (p-loc).dot(nor)>=0 else -1
        ds.append(sgn*dist*1000)
    ds=np.array(ds)
    print(o.name, 'signed dist to skin mm: min %.2f max %.2f mean %.2f; frac inside %.2f'%(ds.min(),ds.max(),ds.mean(),(ds<0).mean()))
