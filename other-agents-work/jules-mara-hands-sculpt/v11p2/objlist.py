import bpy
for o in bpy.data.objects:
    print('OBJ', o.name, o.type, 'hide_render', o.hide_render, 'verts', len(o.data.vertices) if o.type=='MESH' else '', 'mods', [m.type for m in o.modifiers], 'parent', o.parent.name if o.parent else None)
