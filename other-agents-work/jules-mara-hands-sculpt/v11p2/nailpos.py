import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
M=np.array(body.matrix_world)
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])@M[:3,:3].T+M[:3,3]
hv=list(hand_vert_indices(me)); W=bone_weights(body)
side=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'l'; HF=HandFrame(arm,side)
print('FILE',bpy.data.filepath.split('/')[-1])
for o in bpy.data.objects:
    n=o.name.lower()
    if '_nail_' not in n or not n.endswith('_r'): continue
    f=[x for x in ['index','middle','ring','pinky','thumb'] if x in n][0]
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    def st(p):
        s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        return s,c,d,dn,(p-c).dot(dn)
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and True]
    tip=max(st(CO[i])[0] for i in ids)
    P=[np.array(o.matrix_world @ v.co) for v in o.data.vertices]
    S=np.array([(x[0],x[4]) for x in [st(p) for p in P]])
    print('%-22s tip %.1f  nail s/tip %.3f..%.3f  dorsal v %.1f..%.1f mm'%(o.name,tip*1000,S[:,0].min()/tip,S[:,0].max()/tip,S[:,1].min()*1000,S[:,1].max()*1000))
    # skin dorsal extent near nail
