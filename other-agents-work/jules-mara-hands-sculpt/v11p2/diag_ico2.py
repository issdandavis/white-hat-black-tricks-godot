import bpy
o=bpy.data.objects['Icosphere']
print('ICO', o.display_type, [ (s.material.name if s.material else None) for s in o.material_slots], 'verts', len(o.data.vertices), 'visible_camera', o.visible_camera, 'collections', [c.name for c in o.users_collection], [ (c.name, c.hide_render) for c in o.users_collection])
for s in o.material_slots:
    m=s.material
    if m: print('  mat', m.name, getattr(m,'blend_method',None), [n.type for n in m.node_tree.nodes] if m.use_nodes else None)
print('vlayers', [ (l.name, l.use) for l in bpy.context.scene.view_layers])
