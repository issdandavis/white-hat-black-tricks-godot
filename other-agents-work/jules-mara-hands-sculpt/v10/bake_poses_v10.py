"""Bake hand-keyed pose configs into animation clips of an animation-only GLB.
Usage: blender -b --factory-startup -P bake_poses.py -- anim_in.glb out.glb spec.json
spec: {"clips": {"clipname": cfg.json, ...}}"""
import bpy, sys, json, math
from mathutils import Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
IN, OUT, SPEC = a[:3]
spec = json.load(open(SPEC))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
clips = {}
for t in arm.animation_data.nla_tracks:
    for s in t.strips:
        if s.action: clips[t.name] = s.action
# detach NLA so actions can be edited directly
for t in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(t)
axes = {s: HandAxes(arm, s) for s in 'lr'}
FING = ['index','middle','ring','pinky','thumb']
report = {}
for clip, cfgp in spec['clips'].items():
    cfg = json.load(open(cfgp))
    act = clips[clip]
    set_action(arm, act)
    f0, f1 = act.frame_range
    frames = list(range(int(math.floor(f0)), int(math.ceil(f1)) + 1))
    sides = list(cfg.get('arms', {}).keys())
    bones = [f'clavicle_{s_}' for s_ in cfg.get('clav', {}) if f'clavicle_{s_}' in arm.pose.bones]
    bones_extra = list(bones)
    bones = []
    for s in sides:
        bones += [f'upperarm_{s}', f'lowerarm_{s}', f'hand_{s}'] + [f'{f}_0{j}_{s}' for f in FING for j in (1,2,3)]
    bones = bones_extra + [b for b in bones if b in arm.pose.bones]
    recorded = []
    for f in frames:
        set_action(arm, act)
        set_frame(f)
        for s_, rots in cfg.get('clav', {}).items():
            pb = arm.pose.bones[f'clavicle_{s_}']; pb.rotation_mode = 'QUATERNION'
            for ax, ang in rots:
                pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion({'x': (1,0,0), 'y': (0,1,0), 'z': (0,0,1)}[ax], math.radians(ang))
        bpy.context.view_layer.update()
        for side, c in cfg.get('arms', {}).items():
            if 'wrist' in c:
                solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
            if 'fwd' in c:
                orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
            if 'fingers' in c:
                fg = c['fingers']
                curls = fg['curls']
                tap = cfg.get('tap')
                if tap:
                    ph = (f - f0) / max(f1 - f0, 1)
                    curls = {k: [v[0] + (tap['amp'][side][k] * math.sin(2*math.pi*(tap['cycles']*ph + tap['phase'][side][k])) if j == 0 else v[j]) for j in range(3)] for k, v in curls.items()}
                set_fingers(arm, side, curls, fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
        bpy.context.view_layer.update()
        recorded.append((f, {b: (arm.pose.bones[b].rotation_quaternion.copy(), arm.pose.bones[b].location.copy(), arm.pose.bones[b].rotation_mode) for b in bones}))
    # write keys into the action
    set_action(arm, act)
    for f, rec in recorded:
        for b, (q, loc, mode) in rec.items():
            pb = arm.pose.bones[b]
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=f, group=b)
    report[clip] = dict(frames=len(frames), bones=len(bones), sides=sides)
# restore NLA tracks (one per clip) for export
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
for name, act in clips.items():
    tr = arm.animation_data.nla_tracks.new(); tr.name = name
    st = tr.strips.new(name, int(act.frame_range[0]), act)
    if hasattr(st, 'action_slot') and len(act.slots): st.action_slot = act.slots[0]
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS',
    export_nla_strips=True, export_force_sampling=True, export_skins=True)
print('BAKE', json.dumps(report))
