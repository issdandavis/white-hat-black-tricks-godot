"""Measure fingertip/thumb geometry relative to the placed phone (no render).
Usage: blender -b --factory-startup -P phone_measure.py -- char anim clip tn cfg.json"""
import bpy, sys, json, math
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
side = 'r'
fwd, palm, acr = axes[side].posed(arm)
fwd = unit(fwd); palm = unit(palm)
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
P = np.array([npv(be.matrix_world @ v.co) for v in mev.vertices])
vg = {g.index: g.name for g in body.vertex_groups}
def wsum(v, keys, sd=side):
    return sum(g.weight for g in v.groups if any(k in vg.get(g.group, '') for k in keys) and vg.get(g.group, '').endswith('_' + sd))
palm_idx = [v.index for v in body.data.vertices if wsum(v, ['hand']) > 0.6]
fing_idx = [v.index for v in body.data.vertices if wsum(v, ['index_01','middle_01','ring_01','pinky_01','index_02','middle_02','ring_02','pinky_02']) > 0.6]
Q = P[palm_idx + fing_idx]; pc = P[palm_idx].mean(0)
surf = np.percentile((Q - pc) @ palm, 97)
ph = cfg.get('phone', {})
L, Wd, T = ph.get('size', [0.150, 0.072, 0.008])
up = unit(ph.get('up', fwd)); n = unit(palm - up * np.dot(palm, up)); x = np.cross(up, n)
center = pc + palm * (surf + T / 2 + ph.get('gap', 0.001)) + np.array(ph.get('offset', [0, 0, 0])) + up * ph.get('slide', 0.03)
back = center - n * T / 2; top = center + n * T / 2
def loc(p):
    d = p - center
    return np.array([d @ x, d @ up, (p - back) @ n])  # lateral, along, height above back plane
out = {'phone': {'L': L, 'W': Wd, 'T': T, 'far_edge_along': L/2, 'near_edge_along': -L/2, 'side_edge_lat': Wd/2}}
for f in ['index','middle','ring','pinky']:
    idx = [v.index for v in body.data.vertices if wsum(v, [f+'_03']) > 0.5]
    if not idx: continue
    Lp = np.array([loc(p) for p in P[idx]])
    k = np.argmax(Lp[:,1])
    out[f] = {'tip_lat': round(float(Lp[k,0]),4), 'tip_along': round(float(Lp[k,1]),4), 'tip_h_above_back': round(float(Lp[k,2]),4),
              'max_along': round(float(Lp[:,1].max()),4), 'max_h': round(float(Lp[:,2].max()),4),
              'past_far_mm': round(float(Lp[:,1].max() - L/2)*1000,1)}
idx = [v.index for v in body.data.vertices if wsum(v, ['thumb']) > 0.4]
Lp = np.array([loc(p) for p in P[idx]])
# thumb tip = farthest from thumb base; use bone tail
tt = bone_pos(arm, 'thumb_03_r', True)
tl = loc(tt)
out['thumb_tip_bone'] = [round(float(v),4) for v in tl]
# thumb verts: extreme along lateral (thumb side sign)
sgn = np.sign(tl[0])
k = np.argmax(Lp[:,0]*sgn)
out['thumb_extreme_lat'] = [round(float(v),4) for v in Lp[k]]
# thumb verts near the phone side edge: min distance of thumb verts to side plane |lat|=W/2 within phone along range and height range
near = Lp[(Lp[:,1] > -L/2) & (Lp[:,1] < L/2)]
if len(near):
    # distance to side surface: lateral beyond edge -> outside; height
    dl = np.abs(near[:,0]) - Wd/2
    # closest thumb point to the side edge line (lat=sgn*W/2, h in [0,T])
    dh = np.where(near[:,2] < 0, -near[:,2], np.where(near[:,2] > T, near[:,2]-T, 0))
    dist = np.sqrt(np.maximum(np.abs(dl),0)**2 + dh**2) + np.where(dl<0, 0, 0)
    kk = np.argmin(np.abs(dl) + dh)
    out['thumb_closest_to_side'] = {'lat': round(float(near[kk,0]),4), 'along': round(float(near[kk,1]),4), 'h': round(float(near[kk,2]),4), 'dl_mm': round(float(dl[kk])*1000,1), 'dh_mm': round(float(dh[kk])*1000,1)}
# penetration: any hand vertex inside phone box
allh = [v.index for v in body.data.vertices if wsum(v, ['hand','index','middle','ring','pinky','thumb']) > 0.5]
La = np.array([loc(p) for p in P[allh]])
inside = (np.abs(La[:,0]) < Wd/2) & (np.abs(La[:,1]) < L/2) & (La[:,2] > 0.0005) & (La[:,2] < T - 0.0005)
above = (np.abs(La[:,0]) < Wd/2) & (np.abs(La[:,1]) < L/2) & (La[:,2] >= T - 0.0005)
out['hand_verts_inside_phone'] = int(inside.sum()); out['hand_verts_above_screen_over_phone'] = int(above.sum())
tv = [v.index for v in body.data.vertices if wsum(v, ['thumb_02','thumb_03']) > 0.4]
Lt = np.array([loc(p) for p in P[tv]])
# distance of distal thumb verts to phone box (outside distance), and count inside / above screen
def boxdist(Q):
    dx = np.maximum(np.abs(Q[:,0]) - Wd/2, 0); dy = np.maximum(np.abs(Q[:,1]) - L/2, 0)
    dz = np.where(Q[:,2] < 0, -Q[:,2], np.maximum(Q[:,2] - T, 0))
    return np.sqrt(dx*dx + dy*dy + dz*dz)
bd = boxdist(Lt); k = np.argmin(bd)
out['thumb_distal_min_dist_to_phone_mm'] = round(float(bd[k])*1000, 1)
out['thumb_distal_closest_pt'] = [round(float(v),4) for v in Lt[k]]
out['thumb_distal_inside_phone'] = int(((np.abs(Lt[:,0])<Wd/2)&(np.abs(Lt[:,1])<L/2)&(Lt[:,2]>0)&(Lt[:,2]<T)).sum())
out['thumb_distal_above_screen_over_phone'] = int(((np.abs(Lt[:,0])<Wd/2-0.002)&(np.abs(Lt[:,1])<L/2)&(Lt[:,2]>=T)).sum())
out['thumb_distal_max_h'] = round(float(Lt[:,2].max()),4)

allidx = [v.index for v in body.data.vertices if wsum(v, ['hand','index','middle','ring','pinky','thumb']) > 0.4]
LA = np.array([loc(p) for p in P[allidx]])
inspan = (LA[:,1] > -L/2) & (LA[:,1] < L/2)
for nm, m in [('pos_side', inspan & (LA[:,0] > Wd/2)), ('neg_side', inspan & (LA[:,0] < -Wd/2)), ('past_far', LA[:,1] >= L/2)]:
    if m.any():
        sub = LA[m]; ids=[allidx[i] for i in np.where(m)[0]]
        grp={}
        for vi in ids:
            best=max(body.data.vertices[vi].groups, key=lambda g:g.weight); gname=vg.get(best.group,'?')
            grp[gname]=grp.get(gname,0)+1
        ext = float(sub[:,0].max()-Wd/2) if nm=='pos_side' else (float(-Wd/2-sub[:,0].min()) if nm=='neg_side' else float(sub[:,1].max()-L/2))
        out['sil_'+nm]={'n':int(m.sum()),'extent_mm':round(ext*1000,1),'along_range':[round(float(sub[:,1].min()),3),round(float(sub[:,1].max()),3)],'groups':grp}
    else: out['sil_'+nm]={'n':0}

ab_ids=[allh[i] for i in np.where(above)[0]]
grp={}
for vi in ab_ids:
    best=max(body.data.vertices[vi].groups, key=lambda g:g.weight); gname=vg.get(best.group,'?')
    grp[gname]=grp.get(gname,0)+1
print('ABOVEGROUPS', grp, [ [round(float(x),4) for x in loc(P[vi])] for vi in ab_ids][:8])
# highest hand verts within lateral span of phone, any along
inlat = np.abs(LA[:,0]) < Wd/2
if inlat.any():
    k=np.argsort(-LA[inlat,2])[:5]
    print('TOPH', [[round(float(x),4) for x in r] for r in LA[inlat][k]])

print('HISIDE')
for nm, m in [('pos', LA[:,0] > Wd/2), ('neg', LA[:,0] < -Wd/2)]:
    sub=LA[m]; ids=[allidx[i] for i in np.where(m)[0]]
    hi=np.where(sub[:,2] > T-0.001)[0]
    gg={}
    for i in hi:
        vi=ids[i]; best=max(body.data.vertices[vi].groups, key=lambda g:g.weight); gname=vg.get(best.group,'?')
        gg[gname]=gg.get(gname,0)+1
    print(' ', nm, 'n_above_screen_plane', len(hi), gg, 'maxh', round(float(sub[:,2].max()),4) if len(sub) else None, 'along', [round(float(sub[hi,1].min()),3), round(float(sub[hi,1].max()),3)] if len(hi) else None)
print('PHONEMEAS', json.dumps(out))
