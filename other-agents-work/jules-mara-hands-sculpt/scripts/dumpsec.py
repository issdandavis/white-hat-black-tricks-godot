import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
B=np.array([tuple(k.co) for k in me.shape_keys.key_blocks[0].data])
W=bone_weights(body)
side='l'
HF=HandFrame(arm,side)
out={}
for f in ['index','middle','ring','pinky','thumb']:
    ch=HF.chains[f]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[i for i in range(len(B)) if B[i][0]>0 and sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    tip_s=max(total+(B[i]-ch[3]).dot(dl) for i in mem)
    rows=[]
    for i in mem:
        s,c,d,_=closest_on_polyline(B[i],ch)
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=B[i]-c
        rows.append((i, s/tip_s, r.dot(lat), r.dot(dn)))
    out[f]=np.array(rows)
np.savez(sys.argv[sys.argv.index('--')+1], **out)
print('DUMPED')
