import bpy, numpy as np, sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks
B=np.array([tuple(k.co) for k in kb[0].data]); M=np.array([tuple(v.co) for v in me.vertices])
d=np.linalg.norm(B-M,axis=1)
idx=np.where(d>0.0005)[0]
print('BSC diff verts x range', M[idx][:,0].min().round(3), M[idx][:,0].max().round(3), 'z range', M[idx][:,2].min().round(3), M[idx][:,2].max().round(3))
print('BSC all z', M[:,2].min().round(3), M[:,2].max().round(3), 'x', M[:,0].min().round(3), M[:,0].max().round(3))
