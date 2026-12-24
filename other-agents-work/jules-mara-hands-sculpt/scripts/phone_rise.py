import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path = a[:5]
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
side='r'
fwd, palm, acr = axes[side].posed(arm); fwd = unit(fwd); palm = unit(palm)
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); P = np.array([npv(be.matrix_world @ v.co) for v in be.to_mesh().vertices])
vg = {g.index: g.name for g in body.vertex_groups}
def wsum(v, keys):
    return sum(g.weight for g in v.groups if any(k in vg.get(g.group, '') for k in keys) and vg.get(g.group, '').endswith('_' + side))
palm_idx = [v.index for v in body.data.vertices if wsum(v, ['hand']) > 0.6]
fing_idx = [v.index for v in body.data.vertices if wsum(v, ['index_01','middle_01','ring_01','pinky_01','index_02','middle_02','ring_02','pinky_02']) > 0.6]
pc = P[palm_idx].mean(0); surf = np.percentile((P[palm_idx+fing_idx]-pc) @ palm, 97)
ph = cfg.get('phone', {}); L, Wd, T = ph.get('size', [0.150, 0.072, 0.008])
up = unit(ph.get('up', fwd)); n = unit(palm - up*np.dot(palm, up)); x = np.cross(up, n)
center = pc + palm*(surf + T/2 + ph.get('gap', 0.001)) + np.array(ph.get('offset', [0,0,0])) + up*ph.get('slide', 0.03)
back = center - n*T/2
for f in ['index','middle','ring','pinky','thumb_01','thumb_02','thumb_03','hand']:
    idx = [v.index for v in body.data.vertices if wsum(v, [f]) > 0.4]
    Q = P[idx]; d = Q - center
    La = np.column_stack([d@x, d@up, (Q-back)@n])
    hi = La[La[:,2] > T]
    hi2 = hi[(np.abs(hi[:,0]) < Wd/2+0.02) & (np.abs(hi[:,1]) < L/2+0.02)]
    k = np.argmax(La[:,2])
    print('RISE', f, 'maxh_mm', round(float(La[k,2])*1000,1), 'at lat,along', [round(float(La[k,0])*1000,1), round(float(La[k,1])*1000,1)],
          'n_above_screen_near', len(hi2), 'range lat', [round(float(hi2[:,0].min())*1000), round(float(hi2[:,0].max())*1000)] if len(hi2) else None,
          'along', [round(float(hi2[:,1].min())*1000), round(float(hi2[:,1].max())*1000)] if len(hi2) else None)
