import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
B=np.array([tuple(k.co) for k in me.shape_keys.key_blocks[0].data])
W=bone_weights(body)
for side in ['l']:
  HF=HandFrame(arm,side)
  for f in ['index','middle','ring','pinky','thumb']:
    ch=HF.chains[f]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[i for i in range(len(B)) if B[i][0]*(1 if side=='l' else -1)>0 and sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    tip_s=max(total+(B[i]-ch[3]).dot(dl) for i in mem)
    # centroid of vertices per t bin, compare to axis
    cents=[]
    for tt in np.arange(0.1,0.95,0.1):
        pts=[]
        for i in mem:
            s,c,d,_=closest_on_polyline(B[i],ch)
            if abs(s/tip_s-tt)<0.05: pts.append(B[i])
        if len(pts)>5:
            cen=np.mean(pts,0)
            s,c,d,_=closest_on_polyline(cen,ch)
            cents.append((tt, np.linalg.norm(cen-c)*1000))
    # bend angle between segments
    d0=(ch[1]-ch[0])/seg[0]; d1=(ch[2]-ch[1])/seg[1]; d2=(ch[3]-ch[2])/seg[2]
    a1=np.degrees(np.arccos(np.clip(d0.dot(d1),-1,1))); a2=np.degrees(np.arccos(np.clip(d1.dot(d2),-1,1)))
    print('ANG',f,'bend %.0f %.0f'%(a1,a2),'centroid-axis dist mm:',' '.join('%.2f:%.1f'%c for c in cents))
