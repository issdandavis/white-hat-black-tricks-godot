import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data
kb=me.shape_keys.key_blocks[0]
CO=np.array([tuple(kb.data[i].co) for i in range(len(me.vertices))])
W=bone_weights(body)
side='l'; f=sys.argv[sys.argv.index('--')+1]
HF=HandFrame(arm, side)
ch=HF.chains[f]
seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
dl=(ch[3]-ch[2])/seg[2]
idx=[i for i in range(len(CO)) if CO[i][0]>0]
mem=[i for i in idx if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
rows=[]
for i in mem:
    s,c,d,_=closest_on_polyline(CO[i],ch); t=s/tip_s
    if 0.45<t<0.60:
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=CO[i]-c
        rows.append((t, r.dot(lat)*1000, r.dot(dn)*1000, i, round(sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3)),2), [k for k,v in W[i].items() if v>0.1]))
rows.sort()
for r in rows: print('DN %.2f u%6.1f v%6.1f i%d w%.2f'%(r[0],r[1],r[2],r[3],r[4]), r[5])
print('DN tip_s',tip_s,'total',total, 'seg',seg)
