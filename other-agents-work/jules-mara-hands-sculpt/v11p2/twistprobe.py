"""Place phone prop in Mara's right palm (palm-up cradle) using evaluated hand geometry; optionally render.
Usage: blender -b --factory-startup -P phone_place.py -- char anim clip tn cfg.json outprefix|- [render]"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
args = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path, outprefix = args[:6]
do_render = len(args) > 6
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
        for f, a in fg.get('spread', {}).items():
            pb = arm.pose.bones[f'{f}_01_{side}']; pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0,0,1), math.radians(a))
        bpy.context.view_layer.update()
_b = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis = _b[pb.name]
bpy.context.view_layer.update()



# twist probe
side='r'
fg=cfg['arms']['r']['fingers']
tw=fg.get('twist',{})
for f,a in tw.items():
    for j in fg.get('twist_joints',[1]):
        pb=arm.pose.bones[f'{f}_0{j}_{side}']; pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0,1,0), math.radians(a))
bpy.context.view_layer.update()
fwd, palm, acr = axes[side].posed(arm)
fwd = unit(fwd); palm = unit(palm)
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
P = np.array([npv(be.matrix_world @ v.co) for v in mev.vertices])
vg = {g.index: g.name for g in body.vertex_groups}
def wsum(v, keys):
    return sum(g.weight for g in v.groups if any(k in vg.get(g.group, '') for k in keys) and vg.get(g.group, '').endswith('_' + side))
palm_idx = [v.index for v in body.data.vertices if wsum(v, ['hand']) > 0.6]
fing_idx = [v.index for v in body.data.vertices if wsum(v, ['index_01','middle_01','ring_01','pinky_01','index_02','middle_02','ring_02','pinky_02']) > 0.6]
Q = P[palm_idx + fing_idx]
pc = P[palm_idx].mean(0)
h = (Q - pc) @ palm
surf = np.percentile(h, 97)
ph = cfg.get('phone', {})
L, Wd, T = ph.get('size', [0.150, 0.072, 0.008])
up = unit(ph.get('up', fwd))
n = unit(palm - up * np.dot(palm, up))
x = np.cross(up, n)
center = pc + palm * (surf + T / 2 + ph.get('gap', 0.001)) + np.array(ph.get('offset', [0, 0, 0]))
center = center + up * ph.get('slide', 0.03)
def loc(p):
    d=np.array(p)-center
    return np.array([d@x, d@up, d@n])*1000
for f in ['index','middle','ring','pinky','thumb']:
    pts=[bone_pos(arm,f'{f}_0{j}_{side}') for j in (1,2,3)]+[bone_pos(arm,f'{f}_03_{side}',True)]
    print('J',f, ' '.join('(%5.1f %5.1f %5.1f)'%tuple(loc(p)) for p in pts))
for f in ['index','middle','ring','pinky']:
    ii=[v.index for v in body.data.vertices if wsum(v, [f]) > 0.6]
    F=np.array([loc(P[i]) for i in ii])
    ins=(np.abs(F[:,0])<Wd*500)&(np.abs(F[:,1])<L*500)
    over = F[(np.abs(F[:,0])<Wd*500)&(np.abs(F[:,1])<L*500)&(F[:,2]>T*500)]
    print('S',f,'skin n max %.1f inside n max %.1f n>screen count %d'%(F[:,2].max(), F[ins,2].max() if ins.any() else float('nan'), len(over)))

