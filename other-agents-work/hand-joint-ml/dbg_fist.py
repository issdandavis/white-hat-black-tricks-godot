import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
rm=RigMap(a)
M=json.load(open('/workspace/hand-joint-ml/hand_pose_model.json'))
for pn in ['typing','fist']:
    pose=M['decoded'][pn]['pose']
    rm.apply_anatomical(pose)
    br=rm.bone_rotations()
    print(pn, {k:v['euler_xyz_deg'] for k,v in br.items() if k.endswith('_l')})
