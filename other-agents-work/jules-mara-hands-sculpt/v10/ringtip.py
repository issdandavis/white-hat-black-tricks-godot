import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])
hv=hand_vert_indices(me); groups=weld_groups(me,hv)
W=bone_weights(body)
print('FILE', bpy.data.filepath, 'nails', [o.name for o in bpy.data.objects if 'nail' in o.name.lower()])
for side in 'lr':
  HF=HandFrame(arm,side)
  for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[g[0] for g in groups if sum(W[g[0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    S=[]
    for i in mem:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=p-c
        S.append((s,i,r.dot(lat),r.dot(dn), len(groups[[g[0] for g in groups].index(i)]) if i in [g[0] for g in groups] else 0))
    tip=max(x[0] for x in S)
    print(side,f,'tip',round(tip*1000,2),'nverts',len(mem))
    for s,i,u,v,ng in sorted(S):
        if s/tip>0.955: print('   s/tip %.4f  lat %6.2f  dn %6.2f  weld %d  vi %d'%(s/tip,u*1000,v*1000,ng,i))
