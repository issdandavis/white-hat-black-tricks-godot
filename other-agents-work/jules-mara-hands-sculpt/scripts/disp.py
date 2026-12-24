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
    return B,arm,body
A,arm,body=load(a[0]); W=bone_weights(body)
HF=HandFrame(arm,'l')
chains={f:HF.chains[f].copy() for f in FINGERS}; DN=HF.dorsal_n.copy()
Bx,_,_=load(a[1])
for f in ['index','middle','ring']:
  ch=chains[f]
  seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
  mem=[i for i in range(len(A)) if A[i][0]>0 and sum(W[i].get(f"{f}_0{j}_l",0.0) for j in (1,2,3))>0.5]
  tip_s=max(total+(A[i]-ch[3]).dot(dl) for i in mem)
  rows=[]
  for i in mem:
    s,c,d,_=closest_on_polyline(A[i],ch)
    dn=DN-d*DN.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
    dd=Bx[i]-A[i]
    rows.append((s/tip_s, dd.dot(d)*1000, dd.dot(lat)*1000, dd.dot(dn)*1000, i))
  rows.sort()
  # print those with big along displacement
  big=[r for r in rows if abs(r[1])>3]
  print('DP',f,'members',len(mem),'|along|>3mm:',len(big))
  for r in big[:14]: print('DP   t%.2f along%6.1f lat%6.1f dn%6.1f i%d'%r)
