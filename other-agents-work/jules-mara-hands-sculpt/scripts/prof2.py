import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data; kb=me.shape_keys.key_blocks[0]
CO=np.array([tuple(k.co) for k in kb.data])
side='r'; HF=HandFrame(arm,side); W=bone_weights(body)
for f in ['index','middle','ring']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[i for i in range(len(CO)) if sum(W[i].get(f"{f}_0{j}_{side}",0) for j in (1,2,3))>0.5 and CO[i][0]<0]
    tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
    rows=[]
    for i in mem:
        ss,c,d,_=closest_on_polyline(CO[i],ch)
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        rel=CO[i]-c
        rows.append((ss/tip_s, np.linalg.norm(rel-rel.dot(d)*d), rel.dot(dn)))
    R=np.array(rows)
    out=[]
    for k in range(8,40):
        t=k/40
        m=np.abs(R[:,0]-t)<0.013
        if m.sum()<3: out.append(f"{t:.3f}:-"); continue
        dors=R[m][:,2]>0.003
        out.append(f"{t:.2f}:{np.percentile(R[m][:,1],90)*1000:.1f}/{np.percentile(R[m][dors][:,2],90)*1000 if dors.sum() else 0:.1f}")
    print('PF', f, ' '.join(out))
    print('PF joints', f, [round(seg[0]/tip_s,2), round((seg[0]+seg[1])/tip_s,2)], 'tip_s', round(tip_s,4))
