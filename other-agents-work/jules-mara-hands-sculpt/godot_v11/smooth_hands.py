import bpy, sys
import numpy as np
A = sys.argv[sys.argv.index('--')+1:]
body_name, out, iters, lam = A[0], A[1], int(A[2]), float(A[3])
o = bpy.data.objects[body_name]; me = o.data
hg = {g.index for g in o.vertex_groups if any(k in g.name for k in ['hand_', 'index_', 'middle_', 'ring_', 'pinky_', 'thumb_'])}
hw = np.array([sum(g.weight for g in v.groups if g.group in hg) for v in me.vertices])
skin_slots = {i for i, m in enumerate(me.materials) if m and 'Skin' in m.name}
skin_v = np.zeros(len(me.vertices), bool)
for p in me.polygons:
    if p.material_index in skin_slots:
        for vi in p.vertices: skin_v[vi] = True
E = np.zeros((len(me.edges), 2), int); me.edges.foreach_get('vertices', E.ravel())
n = len(me.vertices)
# adjacency
from collections import defaultdict
nb = defaultdict(list)
for a, b in E:
    nb[a].append(b); nb[b].append(a)
# boundary verts of hand region (hand vert connected to non-hand vert) stay fixed
sel = (hw > 0.3) & skin_v
fixed = np.zeros(n, bool)
for i in np.nonzero(sel)[0]:
    for j in nb[i]:
        if not sel[j]: fixed[i] = True
w = np.clip((hw - 0.3) / 0.4, 0, 1) * sel * (~fixed)
keys = me.shape_keys.key_blocks if me.shape_keys else None
layers = []
if keys:
    for k in keys:
        arr = np.zeros(n * 3); k.data.foreach_get('co', arr); layers.append(arr.reshape(n, 3))
else:
    arr = np.zeros(n * 3); me.vertices.foreach_get('co', arr); layers.append(arr.reshape(n, 3))
idx = np.nonzero(w > 0)[0]
print('smoothing verts', len(idx), 'layers', len(layers))
for L in layers:
    P = L.copy()
    for it in range(iters):
        Q = P.copy()
        for i in idx:
            ns = nb[i]
            if not ns: continue
            avg = P[ns].mean(0)
            Q[i] = P[i] + lam * w[i] * (avg - P[i])
        P = Q
    L[:] = P
if keys:
    for k, L in zip(keys, layers):
        k.data.foreach_set('co', L.ravel())
else:
    me.vertices.foreach_set('co', layers[0].ravel())
me.update()
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
