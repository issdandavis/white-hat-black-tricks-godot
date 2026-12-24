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
        r=p-c; ang=np.degrees(np.arctan2(r.dot(lat), r.dot(dn)))  # 0 dorsal, +-180 palm
        T.append((s, ang, np.hypot(r.dot(lat), r.dot(dn))))
    T=np.array(T); tip=T[:,0].max(); t=T[:,0]/tip
    print(f, 'joints t pip %.2f dip %.2f'%((seg[0])/tip,(seg[0]+seg[1])/tip), 'len mm %.1f'%(tip*1000))
    rows={'dorsal':(0,50),'side':(50,130),'palm':(130,181)}
    for rn,(a0,a1) in rows.items():
        line=[]
        for tc in np.arange(0.05, 0.98, 0.05):
            m=(np.abs(t-tc)<0.03)&(np.abs(T[:,1])>=a0)&(np.abs(T[:,1])<a1)
            line.append('%4.1f'%(np.percentile(T[m,2],90)*1000) if m.sum()>=3 else '   .')
        print('  ',rn.ljust(6),' '.join(line))
print('cols t=.05...95 step .05 ; radius mm (90th pct) from bone polyline')
