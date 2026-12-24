import bpy, numpy as np
for o in bpy.data.objects:
    if '_nail_' not in o.name.lower() or not o.name.endswith('_r'): continue
    a=o.data.attributes['Col']
    cols=np.array([tuple(d.color) for d in a.data])
    print(o.name, len(cols), 'mean', np.round(cols.mean(0),3), 'p5', np.round(np.percentile(cols,5,axis=0),3), 'p95', np.round(np.percentile(cols,95,axis=0),3))
    # boundary vs interior by topology
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data)
    bnd=set()
    for e in bm.edges:
        if e.is_boundary:
            for v in e.verts: bnd.add(v.index)
    if bnd:
        b=np.array(sorted(bnd)); inner=[i for i in range(len(cols)) if i not in bnd]
        print('   boundary n',len(b),'mean',np.round(cols[b].mean(0),3),' interior mean', np.round(cols[inner].mean(0),3))
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
for s in body.material_slots:
    m=s.material
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image and 'albedo' in n.image.name:
            img=n.image; px=np.array(img.pixels[:]).reshape(-1,4)
            print(m.name, 'albedo mean', np.round(px[:,:3].mean(0),3))
