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
for side in 'lr':
  HF=HandFrame(arm, side)
  for f in FINGERS:
    ch=HF.chains[f]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
    dl=(ch[3]-ch[2])/seg[2]
    idx=[i for i in range(len(CO)) if CO[i][0]*(1 if side=='l' else -1)>0]
    mem=[i for i in idx if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
    out=[]
    for tt in np.arange(0.1,1.0,0.05):
      us=[];vs=[]
      for i in mem:
        s,c,d,_=closest_on_polyline(CO[i],ch); t=s/tip_s
        if abs(t-tt)<0.025:
          dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
          r=CO[i]-c; us.append(r.dot(lat)); vs.append(r.dot(dn))
      if len(us)>3:
        out.append(f"{tt:.2f}:{1000*(np.percentile(us,95)-np.percentile(us,5)):.1f}/{1000*(np.percentile(vs,95)-np.percentile(vs,5)):.1f}")
    print('TH',side,f,' '.join(out))
