"""Blender: map anatomical angles JSON to Jules/Mara finger bone rotations.
Usage: blender -b --python angles_to_rig.py -- <jules|mara> <angles.json> <out.json>
"""
import bpy, sys, json
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap, FG
char, angles, out = sys.argv[-3], sys.argv[-2], sys.argv[-1]
mesh = f'/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_mesh_upgrade/{char}.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=mesh)
a = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
for o in bpy.data.objects:
    if o.animation_data: o.animation_data_clear()
for b in a.pose.bones:
    b.rotation_mode = 'QUATERNION'; b.matrix_basis.identity()
bpy.context.view_layer.update()
rm = RigMap(a)
pose = json.load(open(angles))
rm.apply_anatomical(pose)
res = {'character': char, 'anatomical_angles_deg': pose, 'bones': rm.bone_rotations(),
       'achieved': {s: {f: [round(v, 1) for v in rm.measure(s)[f]['flex']] for f in FG} for s in 'lr'}}
json.dump(res, open(out, 'w'), indent=1)
