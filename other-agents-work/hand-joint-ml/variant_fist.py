import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap, FG
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/jules.glb')
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
a.animation_data_clear()
for b in a.pose.bones:
    b.rotation_mode='QUATERNION'; b.matrix_basis.identity()
bpy.context.view_layer.update()
rm=RigMap(a)
M=json.load(open('/workspace/hand-joint-ml/hand_pose_model.json'))
L=json.load(open('/workspace/hand-joint-ml/pose_library_jules.json'))
base=dict(M['decoded']['fist']['pose'])
variants={}
for name,ratio in [('fist_dip055',0.55),('fist_dip070',0.70)]:
    p=dict(base)
    for f in FG:
        p[f'{f}_dip_flex']=round(ratio*p[f'{f}_pip_flex'],1)
    rm.apply_anatomical(p)
    L['poses']['ml_'+name]={'bones':rm.bone_rotations()}
json.dump(L, open('/workspace/hand-joint-ml/preview/lib_variants.json','w'))
