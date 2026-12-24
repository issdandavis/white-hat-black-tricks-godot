import bpy, bmesh, sys
A = sys.argv[sys.argv.index('--')+1:]
body_name, out = A[0], A[1]
o = bpy.data.objects[body_name]; me = o.data
hg = {g.index for g in o.vertex_groups if any(k in g.name for k in ['hand_', 'index_', 'middle_', 'ring_', 'pinky_', 'thumb_'])}
hw = {}
for v in me.vertices:
    hw[v.index] = sum(g.weight for g in v.groups if g.group in hg)
skin_slots = {i for i, m in enumerate(me.materials) if m and 'Skin' in m.name}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
sel_faces = []
for f in bm.faces:
    if f.material_index not in skin_slots: continue
    if all(hw[v.index] > 0.3 for v in f.verts):
        sel_faces.append(f)
sel_edges = set()
for f in sel_faces:
    for e in f.edges: sel_edges.add(e)
print('hand faces', len(sel_faces), 'edges', len(sel_edges), 'shapekeys', len(me.shape_keys.key_blocks) if me.shape_keys else 0)
res = bmesh.ops.subdivide_edges(bm, edges=list(sel_edges), cuts=1, use_grid_fill=True, use_single_edge=False, smooth=float(A[2]) if len(A) > 2 else 0.0)
bm.to_mesh(me); bm.free()
me.update()
print('after verts', len(me.vertices), 'polys', len(me.polygons))
for p in me.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=out)
print('SAVED', out)
