import bpy, sys, json, math
import numpy as np
from mathutils import Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim, clip, tn, cfg_path = sys.argv[sys.argv.index('--')+1:][:5]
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
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg = c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
vg = {g.index: g.name for g in body.vertex_groups}
out={}
for side in 'lr':
    for f in ['index','middle','ring','pinky']:
        for j in (1,2,3):
            gn=f"{f}_0{j}_{side}"; zs=[]
            for v in body.data.vertices:
                best=None; bw=0
                for g in v.groups:
                    if g.weight>bw: bw=g.weight; best=vg.get(g.group,'')
                if best==gn: zs.append((be.matrix_world @ mev.vertices[v.index].co).z)
            out[f"{gn}"]=round(min(zs),4) if zs else None
    pb=arm.pose.bones['pinky_03_'+side]
    out['tip_'+side]=[round(x,4) for x in (arm.matrix_world @ pb.tail)]
print('SEG', json.dumps(out))
