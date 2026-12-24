import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
M=np.array(body.matrix_world)
CO=np.array([tuple(v.co) for v in me.vertices])@M[:3,:3].T+M[:3,3]
hv=list(hand_vert_indices(me)); W=bone_weights(body)
side='r'
HF=HandFrame(arm,side)
f=sys.argv[sys.argv.index('--')+1]
ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
rows=[]
for i in ids:
    p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
    if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
    dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
    r=p-c; u=r.dot(lat); v=r.dot(dn)
    ang=math.degrees(math.atan2(u,-v))
    rows.append((s,ang,v,i))
rows=np.array(rows); tip=rows[:,0].max()
for jt,jn in ((seg[0],'PIP/MCP? j1'),(seg[0]+seg[1],'j2')):
    print(f, jn, 'joint s %.1f mm'%(jt*1000))
    for b0 in np.arange(-12,12.1,2):
        m=(np.abs(rows[:,0]-(jt+b0/1000))<0.0011)&(np.abs(rows[:,1])<40)
        if m.sum()==0: continue
        ws=[]
        for k in np.where(m)[0]:
            i=int(rows[k,3]); w=W[i]
            ws.append('/'.join('%.2f'%w.get(f"{f}_0{j}_{side}",0) for j in (1,2,3)) + ('|h%.2f'%w.get(f'hand_{side}',0)))
        print('  ds %+5.1f mm n%2d palm-centre weights (b1/b2/b3):'%(b0,m.sum()), ' '.join(sorted(ws)))
