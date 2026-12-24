import bpy, sys, bmesh
path = sys.argv[-3]; body = sys.argv[-2]; out = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
bm=bmesh.new(); bm.from_mesh(me)
# islands
seen=set(); keep=set()
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; comp=[]; seen.add(v.index)
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            w=e.other_vert(x)
            if w.index not in seen: seen.add(w.index); st.append(w)
    if len(comp) in (1817,):
        keep.update(x.index for x in comp)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS')
bm.to_mesh(me)
# strip shape keys
if me.shape_keys:
    o.shape_key_clear()
for m in list(bpy.data.objects):
    if m is not o: bpy.data.objects.remove(m, do_unlink=True)
o.parent=None
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
bpy.ops.wm.obj_export(filepath=out, export_selected_objects=True, export_materials=False)
print("exported", out, len(me.vertices))
