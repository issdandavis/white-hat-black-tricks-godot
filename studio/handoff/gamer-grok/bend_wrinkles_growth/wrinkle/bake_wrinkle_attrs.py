"""Bake per-vertex wrinkle coordinates for the hand skin (rest pose) as vertex colours, and export GLB.
blender -b --factory-startup -P bake_wrinkle_attrs.py -- in_char.glb out_char.glb out_joints.json
Colour 'wrinkle_a' -> glTF COLOR_0: R = distance along finger axis from joint centre (m, + toward fingertip)
                                   G = signed distance from joint axis toward the PALM side (m)
                                   B = palm-side factor 0..1 (1 palm surface, 0 back-of-hand surface)
                                   A = (slot + 0.5)/32, slot 1..30, 0 = not finger skin
Colour 'wrinkle_b' -> glTF COLOR_1: R = ownership weight 0..1 (fades at finger edges), G = joint zone half length (m)
Slots: side*15 + finger*3 + (j-1) + 1, fingers thumb,index,middle,ring,pinky; j=1 MCP/thumb CMC-MCP, 2 PIP/MP, 3 DIP/IP.
The runtime (Blender driver or Godot shader) sets one flexion angle per slot and evaluates the wrinkle formula."""
import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import HandAxes, npv, unit
a = sys.argv[sys.argv.index('--')+1:]
IN, OUT, REP = a[:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=IN)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
FING = ['thumb', 'index', 'middle', 'ring', 'pinky']
me = body.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(n, 3)
rmw = np.array(body.matrix_world)
V = co @ rmw[:3, :3].T + rmw[:3, 3]
nm = np.empty(n * 3); me.vertices.foreach_get('normal', nm); nm = nm.reshape(n, 3)
N = nm @ np.linalg.inv(rmw[:3, :3]); N /= np.linalg.norm(N, axis=1, keepdims=True)
gn = {g.index: g.name for g in body.vertex_groups}
W = {}
for v in me.vertices:
    for g in v.groups:
        W.setdefault(gn[g.group], {})[v.index] = g.weight
def warr(name):
    out = np.zeros(n)
    for i, w in W.get(name, {}).items(): out[i] = w
    return out
def bw(name, tail=False):
    b = arm.data.bones[name]
    return npv(arm.matrix_world @ (b.tail_local if tail else b.head_local))
A = np.zeros((n, 4), np.float32); Bc = np.zeros((n, 4), np.float32)
best = np.zeros(n)
joints = []
axes = {s: HandAxes(arm, s) for s in 'lr'}
slot = 0
for si, s in enumerate('lr'):
    # rest palm normal in world
    hp = arm.pose.bones['hand_' + s]
    palm_w = axes[s].posed(arm)[1]
    for fi, f in enumerate(FING):
        names = [f'{f}_0{j}_{s}' for j in (1, 2, 3)]
        heads = [bw(x) for x in names]; tails = [bw(x, True) for x in names]
        wts = [warr(x) for x in names]
        whand = warr('hand_' + s)
        for j in (1, 2, 3):
            slot += 1
            c = heads[j - 1]
            d_d = unit(tails[j - 1] - heads[j - 1])
            d_p = unit(c - bw('hand_' + s)) if j == 1 else unit(tails[j - 2] - heads[j - 2])
            ax = unit(d_p + d_d)
            # palm direction perpendicular to axis: palm normal of the hand projected (thumb: palm normal still ok-ish)
            pd = palm_w - ax * np.dot(palm_w, ax); pd = unit(pd)
            if j == 1:
                own = np.clip(wts[0] + 0.5 * whand, 0, 1)
                prox = whand
            else:
                own = np.clip(wts[j - 1] + wts[j - 2], 0, 1)
            seg_p = np.linalg.norm(c - (bw('hand_' + s) if j == 1 else heads[j - 2]))
            seg_d = np.linalg.norm(tails[j - 1] - heads[j - 1])
            rel = V - c
            t = rel @ ax
            rad = rel - np.outer(t, ax)
            r = np.linalg.norm(rad, axis=1)
            half = 0.5 * min(seg_p, seg_d) + 0.004
            # finger skin only: belongs to this finger's bones (or hand for MCP)
            fing_w = wts[0] + wts[1] + wts[2] + (whand if j == 1 else 0)
            near = (np.abs(t) < half * 1.6) & (own > 0.02) & (fing_w > 0.3) & (r < 0.02)
            idx = np.where(near)[0]
            score = own[idx] * (1 - np.abs(t[idx]) / (half * 1.6))
            take = score > best[idx]
            idx = idx[take]; score = score[take]
            best[idx] = score
            depth = rad[idx] @ pd
            rr = np.maximum(r[idx], 1e-6)
            palm_factor = np.clip(0.5 + 0.5 * depth / rr, 0, 1)
            # soften with normal orientation: surface facing palm
            palm_factor = np.clip(0.5 * palm_factor + 0.5 * np.clip(0.5 + 0.5 * (N[idx] @ pd), 0, 1), 0, 1)
            A[idx, 0] = t[idx]
            A[idx, 1] = depth
            A[idx, 2] = palm_factor
            Bc[idx, 2] = (slot + 0.5) / 32.0
            Bc[idx, 0] = np.clip(own[idx] * 1.5, 0, 1)
            Bc[idx, 1] = half
            radius = float(np.median(r[idx])) if len(idx) else 0.008
            joints.append(dict(slot=slot, bone=names[j - 1], side=s, finger=f, j=j, centre=c.tolist(), axis=ax.tolist(),
                               palm=pd.tolist(), nverts=int(len(idx)), half=float(half), radius=radius,
                               prox_dir=d_p.tolist(), dist_dir=d_d.tolist()))
# UV maps are 32-bit float in glTF; vertex colours get quantized to 8 bit on export (0.39 mm steps -> jagged creases).
# UV 'wrinkle_a' = (t, depth) in metres; UV 'wrinkle_b' = (palm factor, (slot+0.5)/32)
# colour 'wrinkle_b' (COLOR_1 after the default COLOR_0) = (ownership, half-length m, slot code, 0)
uvsrc = {'wrinkle_a': A[:, :2], 'wrinkle_b': np.stack([A[:, 2], Bc[:, 2]], 1)}
for name, data in uvsrc.items():
    if name in me.uv_layers: me.uv_layers.remove(me.uv_layers[name])
    uv = me.uv_layers.new(name=name)
    loop_v = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', loop_v)
    uv.data.foreach_set('uv', np.ascontiguousarray(data[loop_v], np.float32).ravel())
for name in ('wrinkle_a',):
    if name in me.color_attributes: me.color_attributes.remove(me.color_attributes[name])
name = 'wrinkle_b'
if name in me.color_attributes: me.color_attributes.remove(me.color_attributes[name])
ca = me.color_attributes.new(name=name, type='FLOAT_COLOR', domain='POINT')
ca.data.foreach_set('color', Bc.ravel())
json.dump(joints, open(REP, 'w'), indent=1)
print('BAKED slots', slot, 'verts tagged', int((Bc[:, 2] > 0).sum()))
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_animations=True, export_all_vertex_colors=True,
                         export_vertex_color='MATERIAL', export_skins=True, export_texcoords=True, export_morph=True)
print('EXPORTED', OUT)
