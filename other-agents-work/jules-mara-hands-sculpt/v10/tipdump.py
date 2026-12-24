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
side='r'; HF=HandFrame(arm,side)
for f in FINGERS:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[g[0] for g in groups if sum(W[g[0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    S=[]
    for i in mem:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total)
        S.append((s,i,c))
    tip=max(x[0] for x in S)
    print(f, 'tip_s mm', round(tip*1000,1), 'n', len(mem))
    for lo in np.arange(0.86,1.001,0.02):
        sel=[x for x in S if lo-0.01<=x[0]/tip<lo+0.01]
        if not sel: print('   ',round(lo,2),'none'); continue
        rs=[np.linalg.norm(CO[i]-c) for s,i,c in sel]
        print('   t',round(lo,2),'n',len(sel),'r mm mean %.2f max %.2f'%(np.mean(rs)*1000,np.max(rs)*1000))
