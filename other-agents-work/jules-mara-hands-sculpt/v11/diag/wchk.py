import bpy, numpy as np
from mathutils.kdtree import KDTree
B0=np.load('/workspace/jules-mara-hands-sculpt/v11/diag/blend_jules_basis.npy')
kd=KDTree(len(B0))
for i,p in enumerate(B0): kd.insert(p,i)
kd.balance()
for f in ['jules_v11sub.blend','jules_v11subS.blend']:
    bpy.ops.wm.open_mainfile(filepath='/workspace/jules-mara-hands-sculpt/v11/'+f)
    o=bpy.data.objects['Jules_Body']; me=o.data
    B=np.array([k.co[:] for k in me.shape_keys.key_blocks['Basis'].data])
    d=np.array([kd.find(p)[2] for p in B])*1000
    new=d>=0.01
    ws=np.array([sum(g.weight for g in v.groups) for v in me.vertices])
    ng=np.array([len(v.groups) for v in me.vertices])
    print('WCHK', f, 'new', int(new.sum()), 'weight sum new: min', ws[new].min().round(3), 'median', np.median(ws[new]).round(3), 'zero', int((ws[new]<0.01).sum()), '| orig zero', int((ws[~new]<0.01).sum()), 'groups new median', np.median(ng[new]))
    # uv
    uv=me.uv_layers.active
    if uv:
        u=np.zeros(len(me.loops)*2); uv.data.foreach_get('uv',u); u=u.reshape(-1,2)
        lv=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',lv)
        print('   uv zero loops on new verts', int(((np.abs(u).sum(1)<1e-6)&new[lv]).sum()), 'of', int(new[lv].sum()))
