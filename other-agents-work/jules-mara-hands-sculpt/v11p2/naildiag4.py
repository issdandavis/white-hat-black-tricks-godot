import bpy, numpy as np
for o in bpy.data.objects:
    if '_nail_' not in o.name.lower(): continue
    me=o.data
    info=[]
    for s in o.material_slots:
        m=s.material
        if m and m.use_nodes:
            b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
            bc=b.inputs['Base Color']
            info.append((m.name, tuple(round(x,3) for x in bc.default_value), [l.from_node.type+':'+l.from_node.name for l in bc.links]))
    print(o.name, info, 'attrs', [(a.name,a.domain,a.data_type) for a in me.attributes if not a.name.startswith('.')])
    for a in me.attributes:
        if a.data_type in ('FLOAT_COLOR','BYTE_COLOR'):
            cols=np.array([tuple(d.color) for d in a.data])
            print('   ', a.name, 'mean', np.round(cols.mean(0),3), 'min', np.round(cols.min(0),3), 'max', np.round(cols.max(0),3))
    break
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
for s in body.material_slots:
    m=s.material
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image: print('skin tex', n.image.name, n.image.size[:], n.image.filepath)
