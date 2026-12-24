import bpy, sys, numpy as np, json
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char, blend, anim, clip, tn, cfgp = A_[:6]
arm, body, clips = load_char_with_anims(blend, anim)
if clip != '-':
    set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
    set_frame(f0 + (f1 - f0) * float(tn))
cfg = json.load(open(cfgp)) if cfgp != '-' else {}
for s, rots in cfg.get('clav', {}).items():
    pb = arm.pose.bones.get(f'clavicle_{s}')
    pb.rotation_mode='QUATERNION'
    for ax, ang in rots:
        v = {'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(v, math.radians(ang))
bpy.context.view_layer.update()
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
for side in 'lr':
  for f in ['index','middle','ring','pinky']:
    names = [f'{f}_0{j}_{side}' for j in (1,2,3)]
    idx = np.array([v.index for v in body.data.vertices if sum(g.weight for g in v.groups if vg.get(g.group) in names) > 0.5])
    j1 = bone_pos(arm, names[0]); j2 = bone_pos(arm, names[1]); j3 = bone_pos(arm, names[2]); tip = bone_pos(arm, names[2], True)
    d = unit(j3 - j1 + (tip-j3))
    # use chain: parameter by distance along polyline
    seglen = [np.linalg.norm(j2-j1), np.linalg.norm(j3-j2), np.linalg.norm(tip-j3)]
    L = sum(seglen)
    # lateral axis
    acr = unit(bone_pos(arm, f'index_01_{side}') - bone_pos(arm, f'pinky_01_{side}'))
    fwd, palm, _ = axes[side].posed(arm)
    print(f'{char} {side} {f}: n={len(idx)} joints t={0:.2f},{seglen[0]/L:.2f},{(seglen[0]+seglen[1])/L:.2f},1 L={L*1000:.0f}')
    # assign each vertex to nearest segment, param
    pts = [j1, j2, j3, tip]
    Q = P[idx]
    best = np.full(len(Q), 1e9); par = np.zeros(len(Q)); rad = np.zeros((len(Q),3))
    for k in range(3):
        a = pts[k]; b = pts[k+1]; dd = b-a; ll = np.linalg.norm(dd); dd/=ll
        s = np.clip((Q-a)@dd, 0, ll)
        proj = a + np.outer(s, dd)
        r = Q - proj
        dist = np.linalg.norm(r, axis=1)
        m = dist < best
        best[m] = dist[m]; par[m] = (sum(seglen[:k]) + s[m]) / L
        rad[m] = r[m]
    for tb in np.arange(0.05, 1.0, 0.05):
        m = np.abs(par - tb) < 0.03
        if m.sum() < 3: continue
        lat = rad[m] @ acr
        # palm/dorsal: component perpendicular to lateral and segment dir
        dn = unit(np.cross(acr, d)); pd = rad[m] @ dn
        sgn = np.sign(dn @ palm)
        pdp = pd * sgn  # positive = palm side
        print(f'   t={tb:.2f} w={(lat.max()-lat.min())*1000:5.2f} palm={pdp.max()*1000:5.2f} dors={-pdp.min()*1000:5.2f}')
