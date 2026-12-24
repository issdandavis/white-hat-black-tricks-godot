import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks[0]
B=np.array([tuple(k.co) for k in kb.data])
W=bone_weights(body); side='r'
HF=HandFrame(arm,side)
f='middle'
ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
mem=[i for i in range(len(B)) if sum(W[i].get(f"{f}_0{j}_{side}",0) for j in (1,2,3))>0.3 and B[i][0]<0]
tip_s=max(total+(B[i]-ch[3]).dot(dl) for i in mem)
rows=[]
for i in mem:
    ss,c,d,_=closest_on_polyline(B[i],ch)
    dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
    rel=B[i]-c
    rows.append((ss/tip_s, rel.dot(lat)*1000, rel.dot(dn)*1000, np.degrees(np.arctan2(rel.dot(dn), rel.dot(lat)))))
R=np.array(rows)
# dorsal strip: angle within 60..120 deg
m=(R[:,3]>60)&(R[:,3]<120)
S=R[m]; S=S[np.argsort(S[:,0])]
print('RG dorsal strip n', len(S))
print('RG ' + ' '.join(f"{t:.2f}:{v:.1f}" for t,u,v,a in S))
