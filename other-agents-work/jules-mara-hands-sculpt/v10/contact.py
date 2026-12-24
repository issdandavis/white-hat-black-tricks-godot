# per-finger lowest skin z and key position. Usage: blender -b --factory-startup -P contact.py -- char anim clip tn cfg
import bpy, sys, json, math
from mathutils import Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
import numpy as np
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
res={}
for side in 'lr':
    res[side]={}
    for f in ['index','middle','ring','pinky','thumb','hand']:
        pts=[]
        for v in body.data.vertices:
            best=None; bw=0
            for g in v.groups:
                if g.weight>bw: bw=g.weight; best=vg.get(g.group,'')
            if best is None or not best.endswith('_'+side): continue
            if f=='hand':
                if not best.startswith('hand'): continue
            elif not best.startswith(f): continue
            pts.append(np.array(be.matrix_world @ mev.vertices[v.index].co))
        if not pts: continue
        P=np.array(pts); k=np.argmin(P[:,2])
        res[side][f]=[round(float(x),4) for x in P[k]]
print('CONTACT', json.dumps(res))
print('key top z 0.787; laptop base top 0.783; desk top 0.765')
