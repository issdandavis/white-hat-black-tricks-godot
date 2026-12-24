# blender -b --factory-startup -P glb_cmp.py -- <blend> <glb>
import bpy, numpy as np, sys
a = sys.argv[sys.argv.index('--')+1:]
blend, glb = a
bpy.ops.wm.open_mainfile(filepath=blend)
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
B=np.array([tuple(k.co) for k in body.data.shape_keys.key_blocks[0].data]); M=np.array([tuple(v.co) for v in body.data.vertices])
nb=len(B)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
g=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
G=np.array([tuple(v.co) for v in g.data.vertices])
print('GCMP glb n', len(G), 'blend n', nb)
G2=np.stack([G[:,0],-G[:,2],G[:,1]],1)
for nm,GG in (('raw',G),('yup->zup',G2)):
  if len(GG)==nb: print('GCMP',nm,'vs basis', round(np.linalg.norm(GG-B,axis=1).max()*1000,2),'vs mesh', round(np.linalg.norm(GG-M,axis=1).max()*1000,2))
if len(G)==nb:
    print('GCMP glb vs basis max mm', round(np.linalg.norm(G-B,axis=1).max()*1000,2), ' glb vs mesh max mm', round(np.linalg.norm(G-M,axis=1).max()*1000,2))
print('GCMP bbox blend basis', B.min(0).round(3), B.max(0).round(3))
print('GCMP bbox glb', G.min(0).round(3), G.max(0).round(3))
print('GCMP obj matrix', [round(x,3) for r in g.matrix_world for x in r])
from mathutils.kdtree import KDTree
def nn(A,Q):
    kd=KDTree(len(A))
    for i,p in enumerate(A): kd.insert(p,i)
    kd.balance()
    return max(kd.find(q)[2] for q in Q)
print('GCMP NN blendbasis->glb mm', round(nn(G,B)*1000,2), ' blendmesh->glb mm', round(nn(G,M)*1000,2), ' glb->blendbasis', round(nn(B,G)*1000,2), ' glb->blendmesh', round(nn(M,G)*1000,2))
