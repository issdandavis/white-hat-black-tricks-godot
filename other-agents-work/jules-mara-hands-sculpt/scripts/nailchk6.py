import bpy, numpy as np, sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
HF=HandFrame(arm,'l')
for o in bpy.data.objects:
    if 'nail' in o.name.lower() and o.name.lower().endswith('_l'):
        f=o.name.lower().split('_')[2]
        nv=np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        c=nv.mean(0)
        ch=HF.chains[f]
        s,cc,d,_=closest_on_polyline(c,ch)
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        rel=c-cc
        ext=(nv-cc)@dn
        print('N6',o.name,'centroid dorsal offset mm %.2f'%(rel.dot(dn)*1000),'nail dorsal range %.2f..%.2f'% (ext.min()*1000, ext.max()*1000), 'along s %.3f'%s)
