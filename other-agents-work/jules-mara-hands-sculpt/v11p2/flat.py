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
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_r",0.0) for j in (1,2,3))>0.4 and CO[i][0]<0]
    T=[]
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; T.append((s, r.dot(lat), r.dot(dn)))
    T=np.array(T); tip=T[:,0].max(); T[:,0]/=tip
    out=[]
    for tc in [0.2,0.3,0.4,0.5,0.6,0.7,0.8]:
        m=np.abs(T[:,0]-tc)<0.02
        P=T[m]
        # palm-side points: v > 0 ; measure flatness: palm depth at centre vs at 60% halfwidth
        pal=P[P[:,2]>0]
        hw=(P[:,1].max()-P[:,1].min())/2
        cen=pal[np.abs(pal[:,1])<0.3*hw][:,2]
        edg=pal[(np.abs(pal[:,1])>0.55*hw)&(np.abs(pal[:,1])<0.85*hw)][:,2]
        cd=np.percentile(cen,90) if len(cen) else np.nan; ed=np.percentile(edg,90) if len(edg) else np.nan
        out.append('%.2f: c%.1f e%.1f hw%.1f'%(tc,cd*1000,ed*1000,hw*1000))
    print(f, ' | '.join(out))
