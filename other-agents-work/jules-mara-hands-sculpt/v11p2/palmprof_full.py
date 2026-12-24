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
print('FILE', bpy.data.filepath)
for side in ['r','l']:
  HF=HandFrame(arm,side)
  for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[g[0] for g in groups if sum(W[g[0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    T=[]
    for i in mem:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=p-c; T.append((s,r.dot(lat),r.dot(dn)))
    T=np.array(T); tip=T[:,0].max(); t=T[:,0]/tip
    out=[]
    for tc in [0.15,0.25,0.36,0.45,0.55,0.68,0.75,0.80,0.86,0.90,0.93,0.95,0.965]:
        m=np.abs(t-tc)<0.012
        if m.sum()<3: out.append('  -  '); continue
        sub=T[m]
        palm=sub[sub[:,2]<np.median(sub[:,2])]; dor=sub[sub[:,2]>=np.median(sub[:,2])]
        wp=(np.percentile(palm[:,1],95)-np.percentile(palm[:,1],5))/2
        wd=(np.percentile(dor[:,1],95)-np.percentile(dor[:,1],5))/2
        out.append('%4.1f/%4.1f'%(wp*1000,wd*1000))
    print(side,'%-7s'%f,' '.join(out))
print('cols t .15 .25 .36 .45 .55 .68 .75 .80 .86 .90 .93 .95 .965 ; palm-half-width / dorsal-half-width mm')
