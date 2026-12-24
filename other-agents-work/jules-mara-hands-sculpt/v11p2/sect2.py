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
print('FILE', bpy.data.filepath.split('/')[-1])
side='r'; HF=HandFrame(arm,side)
# sectors: palm-centre |ang|>150, palm-side 110..150, side 60..110, dorsal <60. radius from axis.
for f in ['index','middle','ring']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    print(f, 'joints at t: PIP %.2f DIP %.2f'%((seg[0]/ (total+seg[2]*0.4)), ((seg[0]+seg[1])/(total+seg[2]*0.4))))
    mem=[g[0] for g in groups if sum(W[g[0]].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.5]
    T=[]
    for i in mem:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=p-c; T.append((s, np.degrees(np.arctan2(r.dot(lat), -r.dot(dn))), np.hypot(r.dot(lat),r.dot(dn))))
    T=np.array(T); tip=T[:,0].max(); t=T[:,0]/tip
    for nm,(a0,a1) in {'palmC':(150,181),'palmS':(110,150),'side':(60,110)}.items():
        line=[]
        for tc in np.arange(0.10,0.96,0.04):
            m=(np.abs(t-tc)<0.022)&(np.abs(T[:,1])>=a0)&(np.abs(T[:,1])<a1)
            line.append('%4.1f'%(np.percentile(T[m,2],85)*1000) if m.sum()>=2 else '   .')
        print('  ',nm.ljust(5),' '.join(line))
