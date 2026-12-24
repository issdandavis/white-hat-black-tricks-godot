import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
a=sys.argv[sys.argv.index('--')+1:]
def load(p):
    bpy.ops.wm.open_mainfile(filepath=p)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
    me=body.data
    B=np.array([tuple(k.co) for k in me.shape_keys.key_blocks[0].data])
    return B,arm,body,me
A,arm,body,me=load(a[0]); W=bone_weights(body)
edges=[tuple(e.vertices) for e in me.edges]
HF=HandFrame(arm,'l')
chains={f:HF.chains[f].copy() for f in FINGERS}; DN=HF.dorsal_n.copy()
for p in a[1:]:
  Bx,_,_,_=load(p)
  for f in ['index','middle','ring','pinky']:
    ch=chains[f]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=set(i for i in range(len(A)) if A[i][0]>0 and sum(W[i].get(f"{f}_0{j}_l",0.0) for j in (1,2,3))>0.5)
    tip_s=max(total+(A[i]-ch[3]).dot(dl) for i in mem)
    info={}
    for i in mem:
        s,c,d,_=closest_on_polyline(A[i],ch)
        dn=DN-d*DN.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        dd=Bx[i]-A[i]
        info[i]=(s/tip_s, dd.dot(lat)*1000, dd.dot(dn)*1000, dd.dot(d)*1000)
    bad=[]
    for x,y in edges:
        if x in mem and y in mem:
            dl_=np.hypot(info[x][1]-info[y][1], info[x][2]-info[y][2])
            if dl_>3.0: bad.append((info[x][0], x, y, dl_, info[x], info[y]))
    bad.sort()
    print('DQ',p.split('/')[-1],f,'edges with >3mm relative lateral/dorsal displacement:',len(bad))
    for b in bad[:6]:
        print('DQ   t%.2f %d-%d rel %.1f  a:(lat%.1f dn%.1f al%.1f) b:(lat%.1f dn%.1f al%.1f)'%(b[0],b[1],b[2],b[3],b[4][1],b[4][2],b[4][3],b[5][1],b[5][2],b[5][3]))
