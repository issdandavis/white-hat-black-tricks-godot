import bpy, sys, numpy as np, math
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
M=np.array(body.matrix_world)
CO=np.array([tuple(v.co) for v in me.vertices])@M[:3,:3].T+M[:3,3]
hv=set(hand_vert_indices(me)); W=bone_weights(body)
side='r'; f=sys.argv[sys.argv.index('--')+1]
HF=HandFrame(arm,side)
ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
ids=[i for i in hv if sum(W[i].get(f"{f}_0{j}_{side}",0.0) for j in (1,2,3))>0.3]
C={}
for i in ids:
    p=CO[i]; s,c,d,_=closest_on_polyline(p,ch)
    dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
    r=p-c; C[i]=(s, r.dot(lat), r.dot(-dn))  # v palm positive
adj=defaultdict(set)
for e in me.edges:
    a,b=e.vertices; adj[a].add(b); adj[b].add(a)
for jt in (1,2):
    js=seg[0] if jt==1 else seg[0]+seg[1]
    print('joint',jt)
    for i in ids:
        s,u,v=C[i]
        if abs(s-js)<0.006 and v>0.004 and abs(u)<0.006:
            nb=[]
            for j in adj[i]:
                if j in C:
                    sj,uj,vj=C[j]; nb.append('(ds%+.1f du%+.1f dv%+.1f L%.1f)'%((sj-s)*1000,(uj-u)*1000,(vj-v)*1000,np.linalg.norm(CO[j]-CO[i])*1000))
                else:
                    nb.append('(other L%.1f)'%(np.linalg.norm(CO[j]-CO[i])*1000))
            print('  s %.1f u %.1f v %.1f id %d deg %d: '%(s*1000,u*1000,v*1000,i,len(adj[i]))+' '.join(nb))
# edge length stats on palm side of finger
L=[]
for e in me.edges:
    a,b=e.vertices
    if a in C and b in C and C[a][2]>0.004 and C[b][2]>0.004:
        L.append(np.linalg.norm(CO[a]-CO[b])*1000)
L=np.array(L); print('palm edge lengths mm pct', np.percentile(L,[5,50,95,100]).round(2), 'n>4mm', (L>4).sum())
