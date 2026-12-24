import bpy
for o in bpy.data.objects:
    if 'nail' in o.name.lower():
        ms=[]
        for m in o.data.materials:
            if m and m.use_nodes:
                b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
                ms.append((m.name, tuple(round(x,3) for x in b[0].inputs['Base Color'].default_value) if b else None, [ (l.from_node.type) for l in m.node_tree.links if l.to_socket.name=='Base Color']))
        print('N4',o.name, ms, 'hide_render',o.hide_render, 'visible', o.visible_get(), 'parent', o.parent.name if o.parent else None, [ (md.type) for md in o.modifiers])
