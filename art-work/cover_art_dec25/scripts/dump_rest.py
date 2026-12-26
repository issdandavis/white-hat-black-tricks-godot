import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
who = sys.argv[sys.argv.index('--')+1]
rig, objs = import_char(f'models/{who.lower()}_src_v11fix.glb', who)
data = {}
for o in objs:
    if o.type != 'MESH': continue
    V, T, N, UV = eval_mesh(o)
    data[o.name+'__V'] = V.astype(np.float32); data[o.name+'__T'] = T.astype(np.int32); data[o.name+'__N'] = N.astype(np.float32)
    if UV is not None: data[o.name+'__UV'] = UV.astype(np.float32)
    data[o.name+'__MI'] = np.array([p.material_index for p in o.data.polygons], dtype=np.int32)
    print(o.name, len(V), [m.name if m else None for m in o.data.materials])
body = bpy.data.objects[f'{who}_Body']
gn = {g.index: g.name for g in body.vertex_groups}
names = sorted(gn.values())
W = np.zeros((len(body.data.vertices), len(names)), dtype=np.float32)
idx = {n: i for i, n in enumerate(names)}
for i, v in enumerate(body.data.vertices):
    for g in v.groups:
        W[i, idx[gn[g.group]]] = g.weight
data['body_W'] = W; data['body_groups'] = np.array(names)
c, r, f, u = head_frame(who)
print('frame c', c.round(4), 'right', r.round(3), 'fwd', f.round(3))
data['frame'] = np.stack([c, r, f, u])
np.savez(f'work/{who.lower()}_rest.npz', **data)
