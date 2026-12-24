# print cross-section outlines (u lateral, v dorsal) of right fingers at given t values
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
HF=HandFrame(arm,'r')
f='middle'
ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3))>0.4 and CO[i][0]<0]
T=[]
for i in ids:
    p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
    if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
    dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
    r=p-c; T.append((s, r.dot(lat), r.dot(dn)))
T=np.array(T); tip=T[:,0].max(); T[:,0]/=tip
for tc in [0.14,0.22,0.30,0.34,0.38,0.46,0.54,0.61,0.66,0.74]:
    m=np.abs(T[:,0]-tc)<0.015
    pts=T[m][:,1:]*1000
    pts=pts[np.argsort(np.arctan2(pts[:,0],pts[:,1]))]
    print('t=%.2f n=%d'%(tc,m.sum()), ' '.join('(%.1f,%.1f)'%(u,v) for u,v in pts))
