import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
side='r'
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks[0]
CO=np.array([tuple(k.co) for k in kb.data])
hv=hand_vert_indices(me); groups=weld_groups(me,hv); W=bone_weights(body)
HF=HandFrame(arm,side)
sg=[g[0] for g in groups if CO[g[0]][0]<0]
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[i for i in sg if sum(W[i].get(f"{f}_0{j}_{side}",0) for j in (1,2,3))>0.5]
    tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
    out=[]
    for k in range(6,39):
        t=k/40; s=t*tip_s
        near=[]
        for i in mem:
            ss,c,d,_=closest_on_polyline(CO[i],ch)
            if abs(ss-s)<tip_s/40*0.8:
                dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
                r=CO[i]-c; near.append((r.dot(lat), r.dot(dn), np.linalg.norm(CO[i]-c-(CO[i]-c).dot(d)*d)))
        if len(near)<4: continue
        a=np.array(near)
        out.append(f"{t:.2f}:w{(a[:,0].max()-a[:,0].min())/2*1000:.1f} h{(a[:,1].max()-a[:,1].min())/2*1000:.1f} r{np.percentile(a[:,2],90)*1000:.1f}")
    print('VP', f, ' '.join(out))
