import json,struct
import numpy as np
from scipy.spatial import cKDTree
exec(open('cmp.py').read().split("H=")[0])
H="/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_hands_sculpt"
def meshes(J):
    j,bn=J; out={}
    for n in j['nodes']:
        if 'mesh' in n:
            m=j['meshes'][n['mesh']]
            out[n['name']]=[ (j['materials'][p['material']]['name'] if 'material' in p else '', arr(j,bn,p['attributes']['POSITION']), p) for p in m['primitives']]
    return out
for c in ['jules','mara']:
  cur=load('/workspace/college-hacker-game/godot_slice/assets/characters/%s/%s.glb'%(c,c))
  v=load(H+'/v11_wip/meshes/%s_v11_nailfix.glb'%c)
  A=meshes(cur); B=meshes(v)
  for name in A:
    if name not in B: print(c,name,'missing'); continue
    for (ma,pa,_),(mb,pb,_) in zip(A[name],B[name]):
        t=cKDTree(pb); d,_=t.query(pa)
        if len(pa)!=len(pb) or d.max()>0.0005:
            print(c, name, ma, len(pa), len(pb), 'max',round(float(d.max()),4),'mean',round(float(d.mean()),5))
  ja,ba=cur; jv,bv=v
  print(c,'images cur',len(ja.get('images',[])),'v11',len(jv.get('images',[])), 'body rough in v11:', any('rough' in (i.get('name') or '') for i in jv.get('images',[])))
