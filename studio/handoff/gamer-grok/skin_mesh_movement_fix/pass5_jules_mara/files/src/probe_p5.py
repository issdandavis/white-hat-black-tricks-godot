import bpy, sys, json
argv = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
out = {}
for o in bpy.data.objects:
    d = {"type": o.type, "parent": o.parent.name if o.parent else None}
    if o.type == "MESH":
        me = o.data
        d["v"] = len(me.vertices); d["f"] = len(me.polygons)
        d["mats"] = [m.name for m in me.materials if m]
        d["keys"] = len(me.shape_keys.key_blocks) if me.shape_keys else 0
        import mathutils
        ws = [o.matrix_world @ v.co for v in me.vertices]
        if ws:
            d["bb"] = [round(min(p[i] for p in ws),3) for i in range(3)] + [round(max(p[i] for p in ws),3) for i in range(3)]
        d["vg"] = len(o.vertex_groups)
    if o.type == "ARMATURE":
        d["bones"] = len(o.data.bones); d["bonenames"] = [b.name for b in o.data.bones]
    out[o.name] = d
body = [o for o in bpy.data.objects if o.type=="MESH" and o.data.shape_keys]
if body:
    out["_keys"] = [k.name for k in body[0].data.shape_keys.key_blocks]
out["_actions"] = [a.name for a in bpy.data.actions]
out["_images"] = [(i.name, list(i.size)) for i in bpy.data.images]
json.dump(out, open(argv[1], "w"), indent=1)
