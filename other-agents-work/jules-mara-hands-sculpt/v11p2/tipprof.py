import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
hv=list(hand_vert_indices(me)); W=bone_weights(body)
print('FILE', bpy.data.filepath.split('/')[-1])
side='l'; sgn=1.0
HF=HandFrame(arm,side)
for f in ['index','middle','ring','pinky','thumb']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and CO[i][0]*sgn>0]
    T=[]
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; u=r.dot(lat); v=r.dot(dn)
        T.append((s,u,v))
    T=np.array(T); tip=T[:,0].max()
    print(f,'len %.1f'%(tip*1000),'chain',np.round(np.cumsum(seg)*1000,1))
    for tc in np.arange(0.80,1.0001,0.0125):
        m=np.abs(T[:,0]/tip-tc)<0.0065
        if m.sum()<2: print('   %.3f  .'%tc); continue
        u=T[m,1]; v=T[m,2]
        print('   %.3f n%3d  u %5.1f..%5.1f  v(dorsal+) %5.1f..%5.1f'%(tc,m.sum(),u.min()*1000,u.max()*1000,v.min()*1000,v.max()*1000))
