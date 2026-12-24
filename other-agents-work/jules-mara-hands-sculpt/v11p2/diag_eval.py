import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
print('FILE', bpy.data.filepath.split('/')[-1])
print('arm action', arm.animation_data.action.name if arm.animation_data and arm.animation_data.action else None)
nz=[pb.name for pb in arm.pose.bones if not np.allclose(np.array(pb.matrix_basis), np.eye(4), atol=1e-5)]
print('posed bones', len(nz), nz[:8])
hv=hand_vert_indices(me)
dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg).to_mesh()
B=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])
E=np.array([tuple(v.co) for v in ev.vertices])
d=np.linalg.norm(E-B,axis=1)
print('eval vs basis: all max mm %.2f, hand max mm %.2f'%(d.max()*1000, d[list(hv)].max()*1000))
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg).to_mesh()
E=np.array([tuple(v.co) for v in ev.vertices]); d=np.linalg.norm(E-B,axis=1)
print('after reset: all max mm %.2f, hand max mm %.2f'%(d.max()*1000, d[list(hv)].max()*1000))
# split normals / sharp edges
print('sharp edges', sum(1 for e in me.edges if not e.use_edge_sharp)==0, 'n sharp', sum(1 for e in me.edges if e.sharp) if hasattr(me.edges[0],'sharp') else 'na')
print('smooth polys', sum(p.use_smooth for p in me.polygons), '/', len(me.polygons))
