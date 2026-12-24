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
side='r'; HF=HandFrame(arm,side)
print('FILE', bpy.data.filepath)
for f in ['index','middle','ring','pinky','thumb']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[g[0] for g in groups if sum(W[g[0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    T=[]
    dn0=HF.dorsal_n
    for i in mem:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=dn0-d*dn0.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=p-c; T.append((s, r.dot(lat), r.dot(dn)))
    T=np.array(T); tip=T[:,0].max()
    out=[]
    for t in [0.3,0.45,0.6,0.7,0.78,0.84,0.88,0.91,0.94,0.96,0.975,0.99]:
        m=np.abs(T[:,0]/tip-t)<0.015
        if m.sum()<3: out.append('  -  '); continue
        hu=(np.percentile(T[m,1],97)-np.percentile(T[m,1],3))/2
        hv_=(np.percentile(T[m,2],97)-np.percentile(T[m,2],3))/2
        out.append('%4.1f/%4.1f'%(hu*1000,hv_*1000))
    print('%-7s len%5.1f  '%(f,tip*1000)+' '.join(out))
print('t cols: 0.3 .45 .6 .7 .78 .84 .88 .91 .94 .96 .975 .99 ; each = halfwidth_lat/halfthick (mm)')
