import bpy, sys, json, math
import numpy as np
from mathutils import Quaternion, Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim, clip, tn, cfg_path, roll, drop = sys.argv[sys.argv.index('--')+1:][:7]
roll=float(roll); drop=float(drop)
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
axes = {s: HandAxes(arm, s) for s in 'lr'}
for s_, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones[f'clavicle_{s_}']; pb.rotation_mode = 'QUATERNION'
    for ax, ang in rots:
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion({'x': (1,0,0), 'y': (0,1,0), 'z': (0,0,1)}[ax], math.radians(ang))
bpy.context.view_layer.update()
for side, c in cfg.get('arms', {}).items():
    w=list(c['wrist']); w[2]+=drop
    if 'wrist' in c: solve_arm_ik(arm, side, w, c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    bpy.context.view_layer.update()
    # roll about world forward axis of hand (fwd dir)
    hb = arm.pose.bones['hand_'+side]
    M = arm.matrix_world @ hb.matrix
    fwd = Vector(c['fwd']).normalized()
    R = Quaternion(fwd, math.radians(roll if side=='l' else -roll)).to_matrix().to_4x4()
    piv = M.translation.copy()
    T = Matrix_ = None
    from mathutils import Matrix
    newM = Matrix.Translation(piv) @ R @ Matrix.Translation(-piv) @ M
    hb.matrix = arm.matrix_world.inverted() @ newM
    bpy.context.view_layer.update()
    if 'fingers' in c:
        fg = c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
vg = {g.index: g.name for g in body.vertex_groups}
out={}
for side in 'l':
    for gn in ['index_03_l','middle_03_l','ring_03_l','pinky_03_l','thumb_03_l','hand_l']:
        zs=[]
        for v in body.data.vertices:
            best=None; bw=0
            for g in v.groups:
                if g.weight>bw: bw=g.weight; best=vg.get(g.group,'')
            if best==gn: zs.append((be.matrix_world @ mev.vertices[v.index].co).z)
        out[gn]=round(min(zs),4) if zs else None
print('ROLL', roll, drop, json.dumps(out))
