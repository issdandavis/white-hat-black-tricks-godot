import bpy, sys, math
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='models/jules_src_v11fix.glb')
rig=[x for x in bpy.data.objects if x.type=='ARMATURE'][0]
if rig.animation_data: rig.animation_data.action=None
for b in rig.pose.bones:
    b.rotation_mode='QUATERNION'; b.rotation_quaternion=(1,0,0,0); b.location=(0,0,0); b.scale=(1,1,1)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
for nm in ['Jules_Cap','Jules_CapBrim','Jules_CapButton','Jules_Hair']:
    o=bpy.data.objects[nm]; eo=o.evaluated_get(dg); me=eo.to_mesh()
    V=np.array([tuple(eo.matrix_world@v.co) for v in me.vertices])
    print(nm, len(V), 'min', V.min(0).round(3), 'max', V.max(0).round(3))
    if nm=='Jules_CapBrim':
        c=np.array([0,-0.05])
        ang=np.degrees(np.arctan2(V[:,0]-c[0], -(V[:,1]-c[1])))
        rad=np.hypot(V[:,0]-c[0], V[:,1]-c[1])
        for a0 in range(-180,180,15):
            m=(ang>=a0)&(ang<a0+15)
            if m.sum(): print('  ang',a0, 'n',m.sum(), 'rmax', round(rad[m].max(),3), 'z', V[m,2].min().round(3), V[m,2].max().round(3))
    print('  mats', [m.name for m in o.data.materials], 'parent', o.parent.name if o.parent else None, o.parent_type, o.parent_bone)
