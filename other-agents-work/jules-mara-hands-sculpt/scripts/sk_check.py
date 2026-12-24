import bpy, sys
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
kb=me.shape_keys.key_blocks
print("KEYS", [k.name for k in kb])
basis=kb[0]
# hand verts
mw=o.matrix_world
hv=[v.index for v in me.vertices if abs((mw@v.co).x)>0.3 and (mw@v.co).z<1.27]
for k in kb[1:]:
    d=max((k.data[i].co-basis.data[i].co).length for i in hv)
    if d>1e-6: print("  moves hand:", k.name, d)
print("custom normals", me.has_custom_normals)
print("color attrs", [a.name for a in me.color_attributes], "uvs", [u.name for u in me.uv_layers])
