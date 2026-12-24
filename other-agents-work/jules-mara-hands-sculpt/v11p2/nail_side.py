import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
HF=HandFrame(arm,'r')
print('FILE', bpy.data.filepath.split('/')[-1], 'dorsal_n', np.round(HF.dorsal_n,3))
for o in bpy.data.objects:
    if '_nail_' in o.name.lower() and o.name.endswith('_r'):
        Mw=np.array(o.matrix_world); c=np.mean([tuple(v.co) for v in o.data.vertices],axis=0)@Mw[:3,:3].T+Mw[:3,3]; print(o.name,'centroid',np.round(c,3),'parent',o.parent.name if o.parent else None)
        f=o.name.split('_')[-2]
        ch=HF.chains[f]
        s,cc,d,_=closest_on_polyline(c,ch)
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        r=c-cc; u=r.dot(np.cross(d,dn)); print(o.name,'angle %.0f'%np.degrees(np.arctan2(u,-r.dot(dn))), 'nail centre dorsal-component mm %.2f'%((c-cc).dot(dn)*1000))
