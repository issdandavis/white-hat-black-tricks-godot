"""Export both hand islands (rest pose, Basis shape key) + rig joints + nail objects from a
character .blend or .glb into a compressed .npz that measure_hand.py can read without Blender.
Only reads the input file; writes only the output npz.
Run: blender -b -P scripts/export_hands.py -- <file.blend|file.glb> <out.npz>
"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--')+1:]
src, out = a[0], a[1]
if src.endswith('.glb') or src.endswith('.gltf'):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
me = body.data
basis = me.shape_keys.key_blocks[0] if me.shape_keys else None
N = len(me.vertices)
MW = np.array(body.matrix_world)
def wco(co):
    v = MW @ np.array([co[0], co[1], co[2], 1.0]); return v[:3]
CO = np.array([wco(basis.data[i].co if basis else me.vertices[i].co) for i in range(N)])

# islands
from collections import defaultdict
adj = defaultdict(set)
for e in me.edges:
    x, y = e.vertices; adj[x].add(y); adj[y].add(x)
seen = set(); isl = []
for v in range(N):
    if v in seen: continue
    st = [v]; comp = []; seen.add(v)
    while st:
        i = st.pop(); comp.append(i)
        for j in adj[i]:
            if j not in seen: seen.add(j); st.append(j)
    isl.append(comp)
hands = [c for c in isl if len(c) >= 1500 and abs(CO[c].mean(0)[0]) > 0.3 and CO[c].mean(0)[2] < 1.2]

vg = {g.index: g.name for g in body.vertex_groups}
data = {'source': np.array(src)}
A = np.array(arm.matrix_world)
B = arm.data.bones
def bh(n): return (A @ np.array([*B[n].head_local, 1.0]))[:3]
def bt(n): return (A @ np.array([*B[n].tail_local, 1.0]))[:3]
FINGERS = ['index', 'middle', 'ring', 'pinky', 'thumb']
for comp in hands:
    side = 'l' if CO[comp].mean(0)[0] > 0 else 'r'
    remap = {vi: k for k, vi in enumerate(comp)}
    cs = set(comp)
    faces = [tuple(remap[i] for i in p.vertices) for p in me.polygons if p.vertices[0] in cs]
    # triangulate fan
    tris = []
    for f in faces:
        for k in range(1, len(f) - 1): tris.append((f[0], f[k], f[k+1]))
    W = np.zeros((len(comp), len(FINGERS)))
    WH = np.zeros(len(comp))
    for k, vi in enumerate(comp):
        for g in me.vertices[vi].groups:
            n = vg.get(g.group, '')
            for fi, f in enumerate(FINGERS):
                if n in [f"{f}_0{j}_{side}" for j in (1, 2, 3)]: W[k, fi] += g.weight
            if n == f'hand_{side}': WH[k] += g.weight
    data[f'{side}_V'] = CO[comp]
    data[f'{side}_F'] = np.array(tris, dtype=np.int64)
    data[f'{side}_W'] = W
    data[f'{side}_WH'] = WH
    data[f'{side}_wrist'] = bh(f'hand_{side}')
    for f in FINGERS:
        data[f'{side}_{f}_chain'] = np.array([bh(f'{f}_0{j}_{side}') for j in (1, 2, 3)] + [bt(f'{f}_03_{side}')])
    # nails
    for f in FINGERS:
        no = bpy.data.objects.get(f"{body.name.split('_')[0]}_Nail_{f}_{side}")
        if no:
            nm = np.array(no.matrix_world)
            nv = np.array([(nm @ np.array([*v.co, 1.0]))[:3] for v in no.data.vertices])
            data[f'{side}_{f}_nail'] = nv
    print('HAND', side, 'verts', len(comp), 'tris', len(tris))
np.savez_compressed(out, **data)
print('WROTE', out)
