import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
hv=hand_vert_indices(me); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
side='r'
HF=HandFrame(arm,side)
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.4 and CO[i][0]<0]
    T=[]
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; u=r.dot(lat); v=r.dot(dn)
        T.append((s, np.degrees(np.arctan2(u,-v)), np.hypot(u,v), u, v))
    T=np.array(T); tip=T[:,0].max(); T[:,0]/=tip
    print(f, 'PIP %.2f DIP %.2f'%((seg[0]/(total+seg[2]*0.4)), ((seg[0]+seg[1])/(total+seg[2]*0.4))))
    for nm,(a0,a1) in {'palmC':(150,181),'palmS':(110,150),'side':(60,110),'dors':(0,60)}.items():
        line=[]
        for tc in np.arange(0.10,0.96,0.04):
            m=(np.abs(T[:,0]-tc)<0.022)&(np.abs(T[:,1])>=a0)&(np.abs(T[:,1])<a1)
            line.append('%4.1f'%(np.percentile(T[m,2],90)*1000) if m.sum()>=2 else '   .')
        print('  ',nm.ljust(5),' '.join(line))
    line=[]
    for tc in np.arange(0.10,0.96,0.04):
        m=(np.abs(T[:,0]-tc)<0.022)
        line.append('%4.1f'%((T[m,3].max()-T[m,3].min())*1000) if m.sum()>=2 else '   .')
    print('   width',' '.join(line))
