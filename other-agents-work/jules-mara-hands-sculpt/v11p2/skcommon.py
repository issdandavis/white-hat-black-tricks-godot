import bpy, numpy as np, sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import hand_vert_indices
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
kb=body.data.shape_keys.key_blocks
B=np.array([tuple(k.co) for k in kb[0].data])
hv=sorted(hand_vert_indices(body.data))
D=[]
for k in kb[1:]:
    X=np.array([tuple(q.co) for q in k.data]); D.append(X-B)
D=np.array(D)
Hd=D[:,hv,:]
mean=Hd.mean(0)
res=np.linalg.norm(Hd-mean,axis=2)
print('hand verts',len(hv),'per-key hand displacement: mean magnitude mm, residual after removing per-vert mean across keys mm')
for i,k in enumerate(kb[1:]):
    print('  ',k.name.ljust(18),'mean|d| %.2f'%(np.linalg.norm(Hd[i],axis=1).mean()*1000),'max|d| %.2f'%(np.linalg.norm(Hd[i],axis=1).max()*1000),'resid max %.3f'%(res[i].max()*1000))
print('across-key std of hand delta max mm', Hd.std(0).max()*1000)
# non-hand
nh=[i for i in range(len(B)) if i not in set(hv)]
print('nonhand across-key std max mm', D[:,nh,:].std(0).max()*1000)
