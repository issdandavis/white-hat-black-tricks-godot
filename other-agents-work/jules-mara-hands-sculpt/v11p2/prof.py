import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])
M=np.array(body.matrix_world); CO = CO @ M[:3,:3].T + M[:3,3]
hv=hand_vert_indices(me); groups=weld_groups(me,hv)
W=bone_weights(body)
print('FILE', bpy.data.filepath)
side='r'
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
    line=[]
    for tc in np.arange(0.10, 0.96, 0.05):
        m=np.abs(t-tc)<0.025
        sub=T[m]
        if len(sub)<4: line.append('  .  '); continue
        palm=sub[sub[:,2]<0]; dor=sub[sub[:,2]>=0]
        pd = -np.percentile(palm[:,2],5) if len(palm) else 0
        dd = np.percentile(dor[:,2],95) if len(dor) else 0
        wl = np.percentile(sub[:,1],97)-np.percentile(sub[:,1],3)
        line.append('%4.1f/%4.1f/%4.1f'%(pd*1000, dd*1000, wl*1000))
    print(f, ' '.join(line))
print('cols t=.10...95 step .05 : palm_depth / dorsal_height / width mm')
