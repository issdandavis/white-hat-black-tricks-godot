import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath='/workspace/jules-mara-hands-sculpt/v11/jules_v11sub.blend')
o=bpy.data.objects['Jules_Body']; me=o.data
kb=me.shape_keys.key_blocks
B=np.array([k.co[:] for k in kb['Basis'].data])
B0=np.load('/workspace/jules-mara-hands-sculpt/v11/diag/blend_jules_basis.npy')
from mathutils.kdtree import KDTree
kd=KDTree(len(B0))
for i,p in enumerate(B0): kd.insert(p,i)
kd.balance()
res=[kd.find(p) for p in B]
d=np.array([r[2] for r in res])*1000
idx=np.array([r[1] for r in res])
orig=d<0.01
print('SUB orig verts kept in place', int(orig.sum()), 'of', len(B0), 'new verts', int((~orig).sum()))
dn=d[~orig]
print('new vert dist to nearest orig vert mm: median', np.median(dn).round(2), 'p99', np.percentile(dn,99).round(2), 'max', dn.max().round(2))
# compare shape key deltas of original verts
K=np.array([k.co[:] for k in kb['exp_smirk'].data])
print('smirk delta on orig verts max mm', (np.linalg.norm((K-B)[orig],axis=1).max()*1000).round(2))
