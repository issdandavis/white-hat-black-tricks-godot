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
    polys=[tuple(p.vertices) for p in me.polygons]
    return B,arm,body,polys
A,arm,body,polys=load(a[0]); W=bone_weights(body)
HVS=set(hand_vert_indices(body.data))
HF=HandFrame(arm,"l")
chains={f:HF.chains[f].copy() for f in FINGERS}
for p in a[1:]:
  Bx,_,_,_=load(p)
  hv=HVS
  flipped=[]
  for pv in polys:
    if not all(v in hv for v in pv): continue
    pts0=A[list(pv)]; pts1=Bx[list(pv)]
    n0=np.zeros(3); n1=np.zeros(3)
    for k in range(len(pv)):
        n0+=np.cross(pts0[k],pts0[(k+1)%len(pv)]); n1+=np.cross(pts1[k],pts1[(k+1)%len(pv)])
    if np.linalg.norm(n0)<1e-12: continue
    if n0.dot(n1) < 0:
        flipped.append(pv)
  from collections import Counter
  c=Counter()
  for pv in flipped:
    v=pv[0]
    best=max(W[v].items(), key=lambda kv: kv[1])[0] if W[v] else '?'
    c[best]+=1
  print('FL',p.split('/')[-1],'flipped hand faces:',len(flipped), c.most_common(8))
