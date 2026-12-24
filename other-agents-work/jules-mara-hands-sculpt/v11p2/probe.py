import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char = sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=f'/workspace/jules-mara-hands-sculpt/v10/{char}_v10hns.blend')
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
A = arm.matrix_world; B = arm.data.bones
# basis
sk = body.data.shape_keys
basis = np.array([v.co[:] for v in sk.key_blocks['Basis'].data])
mesh = np.array([v.co[:] for v in body.data.vertices])
print('basis vs mesh max diff', np.abs(basis-mesh).max())
M = np.array(body.matrix_world)
P = basis @ M[:3,:3].T + M[:3,3]
vg = {g.index: g.name for g in body.vertex_groups}
for side in 'lr':
  ax = HandAxes(arm, side)
  h = lambda n: npv(A @ B[n].head_local); t = lambda n: npv(A @ B[n].tail_local)
  for f in ['index','middle','ring','pinky']:
    names = [f'{f}_0{j}_{side}' for j in (1,2,3)]
    idx = []
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if vg.get(g.group) in names+[f'hand_{side}'])
        wf = sum(g.weight for g in v.groups if vg.get(g.group) in names)
        ws = [g.weight for g in v.groups if vg.get(g.group) in names]
        if sum(ws) > 0.5: idx.append(v.index)
    idx = np.array(idx)
    p0 = h(names[0]); p3 = t(names[2])
    d = p3-p0; L = np.linalg.norm(d); d/=L
    fwd = unit(h(f'middle_01_{side}') - h(f'hand_{side}'))
    across = unit(h(f'index_01_{side}') - h(f'pinky_01_{side}'))
    n = unit(np.cross(fwd, across)); pc = (h(f'hand_{side}') + h(f'middle_01_{side}'))*0.5
    palm = n*np.sign((t(f'thumb_03_{side}')-pc).dot(n))
    Q = P[idx]-p0
    tt = Q @ d
    u = Q - np.outer(tt, d)
    lat = u @ across; dor = u @ (-palm)
    print(f'{char} {side} {f}: nverts {len(idx)} len {L*1000:.1f}mm')
    for tb in np.arange(0.05, 1.05, 0.05):
        m = np.abs(tt/L - tb) < 0.03
        if m.sum()<3: continue
        w = lat[m].max()-lat[m].min(); th = dor[m].max()-dor[m].min()
        print(f'   t={tb:.2f} n={m.sum():3d} width={w*1000:5.2f} thick={th*1000:5.2f} palm_depth={-dor[m].min()*1000:5.2f} dorsal={dor[m].max()*1000:5.2f}')
