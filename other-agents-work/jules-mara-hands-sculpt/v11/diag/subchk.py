import bpy, numpy as np
from mathutils.kdtree import KDTree
for f in ['v11/jules_v11subS.blend','v11/jules_v11sm.blend']:
    bpy.ops.wm.open_mainfile(filepath='/workspace/jules-mara-hands-sculpt/'+f)
    o=bpy.data.objects['Jules_Body']; me=o.data
    P=np.array([v.co[:] for v in me.vertices])
    B0=np.load('/workspace/jules-mara-hands-sculpt/v11/diag/blend_jules_basis.npy')
    kd=KDTree(len(B0))
    for i,p in enumerate(B0): kd.insert(p,i)
    kd.balance()
    d=np.array([kd.find(p)[2] for p in P])*1000
    print('SUBCHK', f, 'verts', len(P), 'dist to orig surface verts mm: median', np.median(d).round(3), 'p99', np.percentile(d,99).round(3), 'max', d.max().round(3), 'n>1mm', int((d>1).sum()))
    # nails
    for n in [x for x in bpy.data.objects if 'Nail' in x.name][:2]:
        print('   nail', n.name, len(n.data.vertices), 'parent', n.parent.name if n.parent else None)
