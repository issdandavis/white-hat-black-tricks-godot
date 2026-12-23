import bpy, sys, numpy as np
argv = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
out = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    n = len(o.data.vertices)
    co = np.empty(n*3, np.float32); o.data.vertices.foreach_get("co", co)
    M = np.array(o.matrix_world)
    out[o.name + "|co"] = co.reshape(-1,3); out[o.name + "|M"] = M
    if o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks:
            a = np.empty(n*3, np.float32); k.data.foreach_get("co", a); out[o.name + "|k|" + k.name] = a.reshape(-1,3)
    # vertex groups weights for Body
    if o.name.endswith("_Body"):
        names = [g.name for g in o.vertex_groups]
        W = np.zeros((n, len(names)), np.float32)
        for v in o.data.vertices:
            for g in v.groups: W[v.index, g.group] = g.weight
        out[o.name + "|vg"] = W; out[o.name + "|vgnames"] = np.array(names)
        uv = o.data.uv_layers.active
        mi = np.zeros(n, np.int32)
        for p in o.data.polygons:
            for vi in p.vertices: mi[vi] = max(mi[vi], p.material_index)
        out[o.name + "|matidx"] = mi
np.savez_compressed(argv[1], **out)
print("DUMP_OK", len(out))
