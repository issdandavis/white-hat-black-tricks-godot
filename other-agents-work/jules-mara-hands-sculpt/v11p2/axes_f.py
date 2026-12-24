import bpy, numpy as np
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='v11p2/jules_p2m2.blend')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for n in ['index_01_r','index_02_r','index_03_r','ring_01_r','hand_r']:
    b=arm.data.bones[n]
    M=np.array(arm.matrix_world@b.matrix_local)
    print(n,'X',np.round(M[:3,0],2),'Y',np.round(M[:3,1],2),'Z',np.round(M[:3,2],2))
