import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data
kb=me.shape_keys.key_blocks[0]
import os
if os.environ.get("USE_MESH"): kb=me.vertices
SRC = list(kb.data) if not os.environ.get("USE_MESH") else list(me.vertices)
CO=np.array([tuple(SRC[i].co) for i in range(len(me.vertices))])
W=bone_weights(body)
side='l'
HF=HandFrame(arm, side)
for f in ['index','middle','ring']:
    ch=HF.chains[f]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
    dl=(ch[3]-ch[2])/seg[2]
    idx=[i for i in range(len(CO)) if CO[i][0]>0]
    mem=[i for i in idx if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
    dat=[]
    for i in mem:
        s,c,d,_=closest_on_polyline(CO[i],ch); t=s/tip_s
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=CO[i]-c; dat.append((t,r.dot(lat),r.dot(dn)))
    dat=np.array(dat)
    out=[]
    for tt in np.arange(0.15,1.0,0.05):
        m=np.abs(dat[:,0]-tt)<0.025
        if m.sum()<4: continue
        u=dat[m,1]; v=dat[m,2]
        # dorsal: top  ; use max v of central verts
        cu=m & (np.abs(dat[:,1])<0.004)
        dv = dat[cu,2].max() if cu.sum() else np.nan
        pv = v.min()
        out.append(f"{tt:.2f}:d{dv*1000:.1f}/p{pv*1000:.1f}/w{(np.percentile(u,95)-np.percentile(u,5))*1000:.1f}")
    print('P3',f,' '.join(out))
