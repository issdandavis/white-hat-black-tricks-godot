import bpy, sys, bmesh
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
bm=bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
mw=o.matrix_world
seen=set(); hv=set()
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; comp=[]; seen.add(v.index)
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            w=e.other_vert(x)
            if w.index not in seen: seen.add(w.index); st.append(w)
    if len(comp)==1817: hv.update(x.index for x in comp)
print("hand verts", len(hv))
dl=bm.verts.layers.deform.active
print("deform layer", dl)
dlayers=[l for l in bm.verts.layers.shape.keys()]
print("shape layers", dlayers)
# record skin weights of hand verts before
bpy.context.view_layer.objects.active=o
o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.object.mode_set(mode='OBJECT')
for v in me.vertices: v.select = v.index in hv
for e in me.edges: e.select = e.vertices[0] in hv and e.vertices[1] in hv
for p in me.polygons: p.select = p.vertices[0] in hv
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.subdivide(number_cuts=1, smoothness=0.0)
bpy.ops.object.mode_set(mode='OBJECT')
print("after verts", len(me.vertices), "faces", len(me.polygons), "shapekeys", len(me.shape_keys.key_blocks) if me.shape_keys else 0)
# check new verts weights
unw=0; over=0; nonnorm=0
for v in me.vertices:
    ws=[g.weight for g in v.groups if g.weight>1e-6]
    if not ws: unw+=1
    if len(ws)>4: over+=1
    if ws and abs(sum(ws)-1)>1e-3: nonnorm+=1
print("unweighted", unw, ">4", over, "nonnorm", nonnorm)
# shape key integrity: face shape keys should still move face
kb=me.shape_keys.key_blocks
b=kb[0]
for k in kb[1:3]:
    print(k.name, max((k.data[i].co-b.data[i].co).length for i in range(len(me.vertices))))
