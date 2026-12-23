"""Blender script: rebuild pose libraries with video-model poses and DIP-coupled poses.
Usage: blender -b --python build_poses_v2.py -- <char> <mesh.glb>
"""
import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap, FG
from hand_pose_model import HandPoseModel
char = sys.argv[-2]; path = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
a = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
a.animation_data_clear()
for _o in bpy.data.objects:
    if _o.animation_data: _o.animation_data_clear()
bpy.context.scene.frame_set(0)
for b in a.pose.bones:
    b.rotation_mode = 'QUATERNION'; b.matrix_basis.identity()
bpy.context.view_layer.update()
rm = RigMap(a)
model = HandPoseModel()
old = json.load(open(f'/workspace/hand-joint-ml/pose_library_{char}_v1_backup.json'))

def achieved():
    out = {}
    for side in 'lr':
        m = rm.measure(side)
        out[side] = {f: [round(v, 1) for v in m[f]['flex']] for f in FG}
        out[side+'_spread'] = {f: round(m[f]['spread'], 1) for f in FG}
        out[side+'_fp_dip'] = {f: round(rm.fp_dip(side, f), 1) for f in FG}
        out[side+'_thumb'] = {k: round(v, 1) for k, v in m['thumb'].items()}
    return out

def clean(p):
    return {k: round(float(v), 2) for k, v in p.items()}

lib = {'character': char, 'source_mesh': path,
       'format': 'bones[name] = {quat_xyzw:[x,y,z,w], euler_xyz_deg:[x,y,z]} local pose rotation relative to the rest pose',
       'poses': {}}
rm.reset()
lib['rest_pose_measured'] = achieved()
lib['poses']['rig_rest'] = old['poses']['rig_rest']
NAMES = ['relaxed', 'typing', 'phone', 'open_palm', 'fist', 'wave']
for pn in NAMES:
    ctrl = model.named_controls(pn)
    pv = model.named(pn, dip='video')
    rm.apply_anatomical(pv)
    lib['poses']['ml_' + pn + '_video'] = {
        'description': 'Video model only: decoded from tracked reference-video hands (DIP as tracked by MediaPipe).',
        'controls': ctrl, 'anatomical_angles_deg': clean(pv), 'bones': rm.bone_rotations(), 'achieved': achieved()}
    pc = model.named(pn, dip='coupled')
    rm.apply_anatomical(pc)
    lib['poses']['ml_' + pn] = {
        'description': 'Recommended: video model + DIP coupling from CC0 Quaternius UAL finger animation (only raises DIP where the video model under-bends the fingertip).',
        'controls': ctrl, 'anatomical_angles_deg': clean(pc), 'bones': rm.bone_rotations(), 'achieved': achieved()}
for k, v in old['poses'].items():
    if k.startswith('preset_'):
        lib['poses'][k] = v
json.dump(lib, open(f'/workspace/hand-joint-ml/pose_library_{char}.json', 'w'), indent=1)
for k, v in lib['poses'].items():
    ac = v['achieved']
    print(k, 'flex', [ac['r'][f] for f in FG], 'fpdip', ac['r_fp_dip'])
