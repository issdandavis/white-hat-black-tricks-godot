import bpy, sys, json
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap, FG
char, lib, pose = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/{char}.glb')
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in bpy.data.objects:
    if o.animation_data: o.animation_data_clear()
rm=RigMap(a)
L=json.load(open(lib))
for side in 'lr':
    for f in FG+['thumb']:
        for j in (1,2,3):
            n=f'{f}_0{j}_{side}'; q=L['bones'][n]['quat_xyzw']
            from mathutils import Quaternion
            pb=a.pose.bones[n]; pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion((q[3],q[0],q[1],q[2]))
bpy.context.view_layer.update()
print('FPCHECK', pose, {f: round(rm.fp_dip('r', f),1) for f in FG}, 'palmplane', {f:[round(v,1) for v in rm.measure('r')[f]['flex']] for f in FG})
