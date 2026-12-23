import bpy, sys, numpy as np
args = sys.argv[sys.argv.index('--')+1:]
glb, who, out = args[0], args[1], args[2]
POSES = args[3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name == 'Icosphere':
        bpy.data.objects.remove(o)
rig = bpy.data.objects[who + '_Rig']
names = [o.name for o in bpy.data.objects if o.type == 'MESH']
def topo(o):
    me = o.data; me.calc_loop_triangles()
    return np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int32)
def eval_pos(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    M = np.array(oe.matrix_world)
    co = co @ M[:3, :3].T + M[:3, 3]
    oe.to_mesh_clear()
    return co.astype(np.float32)
data = {}
for nm in names: data[nm + '|tris'] = topo(bpy.data.objects[nm])
# skin weights (top 4) for runtime skinning in Godot
bones = [b.name for b in rig.data.bones]
for nm in names:
    o = bpy.data.objects[nm]
    gi = {g.index: g.name for g in o.vertex_groups}
    idx = np.zeros((len(o.data.vertices), 4), np.int32); wts = np.zeros((len(o.data.vertices), 4), np.float32)
    for v in o.data.vertices:
        gs = sorted([(g.weight, gi.get(g.group, '')) for g in v.groups if gi.get(g.group, '') in bones], reverse=True)[:4]
        tot = sum(w for w, _ in gs) or 1.0
        for k, (w, bn) in enumerate(gs):
            idx[v.index, k] = bones.index(bn); wts[v.index, k] = w / tot
    data[nm + '|bone_idx'] = idx; data[nm + '|bone_w'] = wts
data['bones'] = np.array(bones)
rest_inv = {b.name: np.array(b.matrix_local) for b in rig.data.bones}
data['bone_rest'] = np.array([rest_inv[b] for b in bones])
def save_bones(tag):
    data['pose_bones|' + tag] = np.array([np.array(rig.pose.bones[b].matrix) for b in bones])
# rest
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
for nm in names: data[nm + '|rest'] = eval_pos(bpy.data.objects[nm])
save_bones('rest')
print('rest body bbox', data[who+'_Body|rest'].min(0).round(3), data[who+'_Body|rest'].max(0).round(3))
for spec in POSES:
    act, fr = spec.split(':'); fr = float(fr)
    a = bpy.data.actions.get(who.lower() + '_' + act)
    if a is None: print('no action', act); continue
    if rig.animation_data is None: rig.animation_data_create()
    rig.animation_data.action = a
    try:
        if hasattr(a, 'slots') and len(a.slots): rig.animation_data.action_slot = a.slots[0]
    except Exception as e: print('slot', e)
    bpy.context.scene.frame_set(int(fr), subframe=fr - int(fr))
    bpy.context.view_layer.update()
    for nm in names: data[nm + '|' + spec] = eval_pos(bpy.data.objects[nm])
    save_bones(spec)
    print('posed', spec, data[who+'_Body|' + spec].min(0).round(3), data[who+'_Body|' + spec].max(0).round(3))
np.savez_compressed(out, **data)
print('saved', out)
