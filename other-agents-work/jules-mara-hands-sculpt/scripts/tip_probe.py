"""Measure fingertip pad positions vs key plane for a pose cfg.
Usage: blender -b --factory-startup -P tip_probe.py -- char anim clip tn cfg.json"""
import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path = args[:5]
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
axes = {s: HandAxes(arm, s) for s in 'lr'}
for side, c in cfg.get('arms', {}).items():
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg = c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
_b = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis = _b[pb.name]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
P = np.array([npv(be.matrix_world @ v.co) for v in mev.vertices])
vg = {g.index: g.name for g in body.vertex_groups}
Wt = [ {vg.get(g.group,''): g.weight for g in v.groups} for v in body.data.vertices]
nails = {o.name: o for o in bpy.data.objects if '_Nail_' in o.name}
out = {}
for side in cfg.get('arms', {}):
    fwd, palm, acr = axes[side].posed(arm)
    for f in FINGERS:
        idx = [i for i in range(len(P)) if sum(Wt[i].get(f'{f}_0{j}_{side}',0) for j in (2,3)) > 0.6 and Wt[i].get(f'{f}_03_{side}',0) > 0.5]
        if not idx: continue
        Q = P[idx]
        # distal tip region: furthest along the distal bone direction
        h = bone_pos(arm, f'{f}_03_{side}'); t = bone_pos(arm, f'{f}_03_{side}', True)
        d = unit(t - h)
        proj = (Q - h) @ d
        tipreg = Q[proj > proj.max() - 0.012]
        # lowest point (min z) in tip region and its pad: point furthest along palm normal
        k = np.argmin(tipreg[:,2])
        pad = tipreg[np.argmax(tipreg @ palm)]
        out[f'{side}_{f}'] = dict(n=len(idx), lowest=np.round(tipreg[k],4).tolist(), pad=np.round(pad,4).tolist(), bone_tip=np.round(t,4).tolist(),
            joint_angles=None)
    # joint positions
    jp = {}
    for f in FINGERS:
        jp[f] = [np.round(bone_pos(arm, f'{f}_0{j}_{side}'),4).tolist() for j in (1,2,3)] + [np.round(bone_pos(arm, f'{f}_03_{side}', True),4).tolist()]
    out[side+'_joints'] = jp
    out[side+'_wrist'] = np.round(bone_pos(arm, f'hand_{side}'),4).tolist()
    out[side+'_axes'] = dict(fwd=np.round(fwd,3).tolist(), palm=np.round(palm,3).tolist(), acr=np.round(acr,3).tolist())
print('PROBE', json.dumps(out))
