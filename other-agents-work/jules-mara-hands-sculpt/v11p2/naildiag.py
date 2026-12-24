import bpy, numpy as np
for o in bpy.data.objects:
    if '_nail_' in o.name.lower() and o.name.endswith('_l'):
        print(o.name, 'hide_render', o.hide_render, 'mats', [m.name if m else None for m in o.data.materials], 'mods', [(m.type) for m in o.modifiers], 'verts', len(o.data.vertices), 'scale', tuple(round(s,3) for s in o.scale))
        me=o.data
        if me.color_attributes:
            for ca in me.color_attributes:
                cols=np.array([tuple(c.color) for c in ca.data])
                print('   color attr', ca.name, ca.domain, 'mean', np.round(cols.mean(0),3), 'min', np.round(cols.min(0),3), 'max', np.round(cols.max(0),3))
        for m in o.data.materials:
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type=='BSDF_PRINCIPLED':
                        print('   bsdf base', tuple(round(x,3) for x in n.inputs['Base Color'].default_value), 'linked', n.inputs['Base Color'].is_linked, 'rough', round(n.inputs['Roughness'].default_value,2))
                    if n.type in ('VERTEX_COLOR','ATTRIBUTE'): print('   node', n.type)
