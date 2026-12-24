import bpy, sys
import numpy as np
from mathutils import Vector
paths = sys.argv[sys.argv.index('--')+1:]
ref = None
for p in paths:
    bpy.ops.wm.open_mainfile(filepath=p)
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    me=body.data
    print('=====', p.split('/')[-1], 'body', body.name, 'verts', len(me.vertices))
    print(' shape keys:', [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else None,
          'values', [round(k.value,3) for k in me.shape_keys.key_blocks] if me.shape_keys else None,
          'use_relative', me.shape_keys.use_relative if me.shape_keys else None)
    print(' custom normals:', me.has_custom_normals, 'autosmooth?', getattr(me,'use_auto_smooth',None))
    print(' modifiers:', [(m.type, m.name, getattr(m,'levels',None), m.show_render) for m in body.modifiers])
    print(' mats:', [s.material.name if s.material else None for s in body.material_slots])
    print(' objs:', sorted(o.name for o in bpy.data.objects if o.type=='MESH'))
    print(' hidden render:', [o.name for o in bpy.data.objects if o.hide_render])
    basis = me.shape_keys.key_blocks[0] if me.shape_keys else None
    CO = np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))]) if basis else np.array([tuple(v.co) for v in me.vertices])
    MV = np.array([tuple(v.co) for v in me.vertices])
    print(' mesh verts vs basis max diff mm', round(float(np.linalg.norm(MV-CO,axis=1).max())*1000,4))
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); em = ev.to_mesh()
    EV = np.array([tuple(v.co) for v in em.vertices])
    print(' evaluated verts', len(EV), 'vs mesh max diff mm', round(float(np.linalg.norm(EV-MV,axis=1).max())*1000,4) if len(EV)==len(MV) else 'n/a')
    if me.shape_keys:
        for k in me.shape_keys.key_blocks[1:]:
            K = np.array([tuple(k.data[i].co) for i in range(len(me.vertices))])
            d = np.linalg.norm(K-CO,axis=1)
            if d.max()>1e-6: print('   key', k.name, 'differs from basis max mm', round(d.max()*1000,3), 'n', int((d>1e-5).sum()))
    if ref is None: ref = CO
    elif len(ref)==len(CO):
        d = np.linalg.norm(CO-ref,axis=1)
        print(' vs first file: moved verts', int((d>1e-6).sum()), 'max mm', round(d.max()*1000,3), 'mean of moved mm', round(d[d>1e-6].mean()*1000,3) if (d>1e-6).any() else 0)
    # materials nodes: normal map / AO
    for s in body.material_slots:
        m=s.material
        if m and m.use_nodes:
            print(' mat nodes', m.name, sorted(set(n.type for n in m.node_tree.nodes)))
