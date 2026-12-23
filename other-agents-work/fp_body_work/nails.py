import json,struct
import numpy as np
from scipy.spatial import cKDTree
exec(open('cmp.py').read().split("H=")[0])
H="/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_hands_sculpt"
for c in ['jules','mara']:
  cur=load('/workspace/college-hacker-game/godot_slice/assets/characters/%s/%s.glb'%(c,c))
  v=load(H+'/v11_wip/meshes/%s_v11_nailfix.glb'%c)
  def bodyP(J):
    j,bn=J
    for n in j['nodes']:
        if n.get('name')==c.capitalize()+'_Body':
            return arr(j,bn,j['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION'])
  Pc=bodyP(cur); Pv=bodyP(v)
  j,bn=v
  for n in j['nodes']:
    if 'Nail' in n.get('name','') and n['name'].endswith('_r'):
        pn=arr(j,bn,j['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION'])
        dv,_=cKDTree(Pv).query(pn); dc,_=cKDTree(Pc).query(pn)
        print(c,n['name'],'center',np.round(pn.mean(0),3),'dist to v11 skin mean %.4f max %.4f'%(dv.mean(),dv.max()),'| dist to CURRENT skin mean %.4f max %.4f'%(dc.mean(),dc.max()))
