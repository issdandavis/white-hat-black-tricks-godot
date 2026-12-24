import bpy
for o in bpy.data.objects:
    if o.type=='MESH':
        for s in o.material_slots:
            m=s.material
            if m and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type=='BSDF_PRINCIPLED':
                        for inp in ('Base Color','Normal'):
                            for l in list(n.inputs[inp].links): m.node_tree.links.remove(l)
                        n.inputs['Base Color'].default_value=(0.8,0.6,0.5,1)
