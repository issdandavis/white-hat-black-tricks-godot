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
nails=[o for o in bpy.data.objects if '_nail_' in o.name.lower()]
side='r'; sgn=-1.0
HF=HandFrame(arm,side)
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3 and CO[i][0]*sgn>0]
    T=[]
    for i in ids:
        p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        r=p-c; u=r.dot(lat); v=r.dot(dn)
        T.append((s,u,v,i))
    T=np.array(T); tip=T[:,0].max(); tipmm=tip*1000
    print(f,'len mm %.1f'%tipmm,'chain total mm %.1f'%(total*1000), 'n',len(T))
    line=[]
    for tc in np.arange(0.70,1.001,0.02):
        m=np.abs(T[:,0]/tip-tc)<0.012
        if m.sum()<2: line.append('  .'); continue
        w=(T[m,1].max()-T[m,1].min())*1000; th=(T[m,2].max()-T[m,2].min())*1000
        line.append('%4.1f/%4.1f'%(w,th))
    print('   w/th 0.70..1.00 step .02:', ' '.join(line))
    # end cap: verts within 1mm of tip
    m=T[:,0]>tip-0.0015
    print('   verts within 1.5mm of tip:', int(m.sum()), 'spread u %.1f v %.1f mm'%((T[m,1].max()-T[m,1].min())*1000,(T[m,2].max()-T[m,2].min())*1000) if m.sum() else '')
    # nail
    for no in nails:
        if f in no.name and no.name.endswith('_'+side):
            NM=np.array(no.matrix_world); P=np.array([tuple(v.co) for v in no.data.vertices])@NM[:3,:3].T+NM[:3,3]
            S=[];V=[]
            for p in P:
                s,c,d,_=closest_on_polyline(p,ch)
                if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
                dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
                S.append(s); V.append((p-c).dot(dn))
            S=np.array(S)/tip
            print('   nail',no.name,'t %.2f..%.2f'%(S.min(),S.max()),'dorsal offset %.1f..%.1f mm'%(min(V)*1000,max(V)*1000), 'nv',len(P), 'parent', no.parent.name if no.parent else None)
