import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print('body mw', np.round(np.array(body.matrix_world),3).tolist())
print('action', arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None, 'frame', bpy.context.scene.frame_current)
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg)
bvh=BVHTree.FromObject(be,dg)
HF=HandFrame(arm,'r')
ch=HF.chains['index']; pos=np.array(ch[1])
print('pos', pos, 'palm', HF.palm_n)
M=np.array([tuple(v.co) for v in be.data.vertices]); print('eval bbox', M.min(0), M.max(0))
for d in [HF.palm_n, -np.array(HF.palm_n)]:
    o=pos+np.array(d)*0.03
    print(bvh.ray_cast(Vector(o.tolist()), Vector((-np.array(d)).tolist()), 0.06))
    print(bvh.find_nearest(Vector(pos.tolist())))
