import bpy, sys, json
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
a.animation_data_clear()
for _o in bpy.data.objects:
    if _o.animation_data: _o.animation_data_clear()
bpy.context.scene.frame_set(0)
for b in a.pose.bones:
    b.rotation_mode='QUATERNION'
    b.matrix_basis.identity()
bpy.context.view_layer.update()
rm=RigMap(a)
print('spread signs', rm.spread_sign)
for side in 'lr':
    print('rest', side, {f:[round(v,1) for v in rm.rest[side][f]['flex']]+[round(rm.rest[side][f]['spread'],1)] for f in ['index','middle','ring','pinky']}, {k:round(v,1) for k,v in rm.rest[side]['thumb'].items()})
M=json.load(open('/workspace/hand-joint-ml/hand_pose_model.json'))
for pn in ['relaxed','open_palm','typing','phone','fist']:
    pose=M['decoded'][pn]['pose']
    rep=rm.apply_anatomical(pose)
    for side in 'lr':
        m=rep[side]
        print(pn, side, 'target', [round(pose[f'{f}_{j}'],0) for f in ['index','middle','ring','pinky'] for j in ['mcp_flex','pip_flex','dip_flex']], 'spread tgt', [round(pose[f'{f}_spread'],0) for f in ['index','middle','ring','pinky']])
        print('     got   ', [round(m[f]['flex'][j],0) for f in ['index','middle','ring','pinky'] for j in range(3)], 'spread', [round(m[f]['spread'],0) for f in ['index','middle','ring','pinky']], 'thumb tgt', [round(pose[k],0) for k in ['thumb_mcp_flex','thumb_ip_flex','thumb_cmc_palmar','thumb_cmc_across']], 'got', [round(m['thumb'][k],0) for k in ['mcp','ip','palmar','across']])
