import bpy, sys, numpy as np
args = sys.argv[sys.argv.index('--')+1:]
glb, who, out = args[0], args[1], args[2]
acts = args[3].split(',')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name == 'Icosphere': bpy.data.objects.remove(o)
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
for act in acts:
    a = bpy.data.actions.get(who.lower() + '_' + act)
    if rig.animation_data is None: rig.animation_data_create()
    rig.animation_data.action = a
    if hasattr(a, 'slots') and len(a.slots): rig.animation_data.action_slot = a.slots[0]
    f0, f1 = a.frame_range
    frames = np.arange(np.ceil(f0), np.floor(f1) + 1)
    data['frames|' + act] = frames
    buf = {nm: [] for nm in names}
    pb = []
    for f in frames:
        bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update()
        for nm in names: buf[nm].append(eval_pos(bpy.data.objects[nm]))
        pb.append(np.array([np.array(rig.pose.bones[b.name].matrix) for b in rig.data.bones]))
    for nm in names: data[nm + '|' + act] = np.array(buf[nm])
    data['pose_bones|' + act] = np.array(pb)
    print(act, len(frames), f0, f1)
np.savez_compressed(out, **data)
print('saved', out)
