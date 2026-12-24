import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
hv=list(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
HF=HandFrame(arm,'r')
angs=[-180,-150,-120,-90,-60,-30,0,30,60,90,120,150]
print('   angle bins (deg, 0=dorsal, +-180=palm centre):', ' '.join('%5d'%a for a in angs))
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    fw={i: sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3)) for i in hv if CO[i][0]<0}
    ids=[i for i in fw if fw[i]>0.3]
    T=[]
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; u=r.dot(lat); v=r.dot(dn)
        T.append((s, np.degrees(np.arctan2(u,-v)), np.hypot(u,v)))
    T=np.array(T); tip=T[:,0].max(); T[:,0]/=tip
    print(f, 'PIP t=%.2f DIP t=%.2f  n=%d'%((seg[0]/(total+seg[2]*0.4)), ((seg[0]+seg[1])/(total+seg[2]*0.4)), len(ids)))
    for tc in np.arange(0.06,0.98,0.04):
        row=[]
        for a in angs:
            da=np.abs((T[:,1]-a+180)%360-180)
            m=(np.abs(T[:,0]-tc)<0.02)&(da<15)
            row.append('%5.1f'%(np.median(T[m,2])*1000) if m.sum()>=1 else '    .')
        print('  t%.2f '%tc+' '.join(row))
