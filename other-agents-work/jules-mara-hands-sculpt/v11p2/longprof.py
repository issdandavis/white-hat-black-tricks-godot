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
side='r'; HF=HandFrame(arm,side)
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and CO[i][0]<0]
    T=[]
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; T.append((s,r.dot(lat),r.dot(dn)))
    T=np.array(T); tip=T[:,0].max(); tt=T[:,0]/tip
    bins=np.arange(0.70,1.0001,0.02)
    out={'dors':[],'palm':[],'lat+':[],'lat-':[]}
    for b in bins:
        m=(tt>=b)&(tt<b+0.02)
        if m.sum()<3:
            for k in out: out[k].append(np.nan)
            continue
        out['dors'].append(T[m,2].max()*1000); out['palm'].append(-T[m,1-1].min()*1000)
        out['lat+'].append(T[m,1].max()*1000); out['lat-'].append(-T[m,1].min()*1000)
    print(f,'t   ',' '.join('%5.2f'%b for b in bins))
    for k in out: print('  %-5s'%k,' '.join('%5.1f'%x for x in out[k]))
