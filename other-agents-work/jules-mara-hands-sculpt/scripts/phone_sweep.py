"""Sweep phone-pose candidates, measuring fit (no render).
Usage: blender -b --factory-startup -P phone_sweep.py -- char anim clip tn base_cfg.json sweep.json
sweep.json: list of {"name":..., "curls":{...}?, "adduct":?, "thumb":[..]?, "slide":?, "offset":[..]?}"""
import bpy, sys, json, copy
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, base_path, sweep_path = a[:6]
base = json.load(open(base_path)); sweep = json.load(open(sweep_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
tf = f0 + (f1 - f0) * float(tn)
axes = {s: HandAxes(arm, s) for s in 'lr'}
side = 'r'
vg = {g.index: g.name for g in body.vertex_groups}
def wsum(v, keys):
    return sum(g.weight for g in v.groups if any(k in vg.get(g.group, '') for k in keys) and vg.get(g.group, '').endswith('_' + side))
groups = {}
for f in ['index','middle','ring','pinky']:
    groups[f] = [v.index for v in body.data.vertices if wsum(v, [f+'_02', f+'_03']) > 0.5]
groups['thumb'] = [v.index for v in body.data.vertices if wsum(v, ['thumb_02','thumb_03']) > 0.4]
palm_idx = [v.index for v in body.data.vertices if wsum(v, ['hand']) > 0.6]
fing_idx = [v.index for v in body.data.vertices if wsum(v, ['index_01','middle_01','ring_01','pinky_01','index_02','middle_02','ring_02','pinky_02']) > 0.6]
allh = [v.index for v in body.data.vertices if wsum(v, ['hand','index','middle','ring','pinky','thumb']) > 0.5]
for cand in sweep:
    cfg = copy.deepcopy(base)
    armc = cfg['arms']['r']; fg = armc['fingers']
    for k in ('curls','adduct','thumb'):
        if k in cand: fg[k] = cand[k]
    for k in ('slide','offset'):
        if k in cand: cfg.setdefault('phone', {})[k] = cand[k]
    set_action(arm, clips[clip]); set_frame(tf)
    for sd, c in cfg['arms'].items():
        if 'wrist' in c: solve_arm_ik(arm, sd, c['wrist'], c.get('pole', [0, 0.3, 0]))
        if 'fwd' in c: orient_hand(arm, sd, axes[sd], c['fwd'], c['palm'])
        if 'fingers' in c:
            f_ = c['fingers']; set_fingers(arm, sd, f_['curls'], f_.get('adduct', 0), tuple(f_.get('thumb', (5,4,3,10))))
    _b = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
    arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis = _b[pb.name]
    bpy.context.view_layer.update()
    fwd, palm, acr = axes[side].posed(arm); fwd = unit(fwd); palm = unit(palm)
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg); mev = be.to_mesh()
    P = np.array([npv(be.matrix_world @ v.co) for v in mev.vertices])
    pc = P[palm_idx].mean(0)
    surf = np.percentile((P[palm_idx + fing_idx] - pc) @ palm, 97)
    ph = cfg.get('phone', {})
    L, Wd, T = ph.get('size', [0.150, 0.072, 0.008])
    up = unit(ph.get('up', fwd)); n = unit(palm - up * np.dot(palm, up)); x = np.cross(up, n)
    center = pc + palm * (surf + T / 2 + ph.get('gap', 0.001)) + np.array(ph.get('offset', [0, 0, 0])) + up * ph.get('slide', 0.03)
    back = center - n * T / 2
    def loc(Q):
        d = Q - center
        return np.column_stack([d @ x, d @ up, (Q - back) @ n])
    o = {'name': cand.get('name')}
    for f in ['index','middle','ring','pinky']:
        Lf = loc(P[groups[f]])
        o[f] = [round(float(Lf[:,0].min())*1000), round(float(Lf[:,0].max())*1000), round(float(Lf[:,1].max())*1000), round(float(Lf[:,2].max())*1000,1)]
    Lt = loc(P[groups['thumb']])
    o['thumb_lat_max'] = round(float(Lt[:,0].max())*1000,1)
    o['thumb_h_max'] = round(float(Lt[:,2].max())*1000,1)
    dx = np.maximum(np.abs(Lt[:,0]) - Wd/2, 0); dy = np.maximum(np.abs(Lt[:,1]) - L/2, 0)
    dz = np.where(Lt[:,2] < 0, -Lt[:,2], np.maximum(Lt[:,2] - T, 0))
    o['thumb_dist'] = round(float(np.sqrt(dx*dx+dy*dy+dz*dz).min())*1000,1)
    La = loc(P[allh])
    o['above_over'] = int(((np.abs(La[:,0]) < Wd/2) & (np.abs(La[:,1]) < L/2) & (La[:,2] >= T - 0.0005)).sum())
    near = (np.abs(La[:,0]) < Wd/2 + 0.015) & (np.abs(La[:,1]) < L/2 + 0.015) & (La[:,2] > T + 0.004)
    o['rise_near'] = int(near.sum())
    o['rise_max_h'] = round(float(La[near][:,2].max())*1000,1) if near.sum() else 0
    print('SWEEP', json.dumps(o))
