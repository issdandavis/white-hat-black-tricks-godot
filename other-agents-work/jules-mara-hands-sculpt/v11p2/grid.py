import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])
hv=hand_vert_indices(me); groups=weld_groups(me,hv)
side='r'; sgn=-1.0
HF=HandFrame(arm,side)
ids=[g[0] for g in groups if CO[g[0]][0]*sgn>0]
P=CO[ids]
wr=HF.h(f'hand_{side}')
# coordinates: s along fwd from wrist, u across, v toward palm
S=(P-wr)@HF.fwd; U=(P-wr)@HF.across; V=(P-wr)@HF.palm_n
# finger base positions
for f in ['index','middle','ring','pinky']:
    b=HF.chains[f][0]; print(f, 'base s %.3f u %.3f'%((b-wr)@HF.fwd,(b-wr)@HF.across))
# grid of max palm-side V (palm surface) per (s,u)
ss=np.arange(-0.005,0.075,0.005); uu=np.arange(-0.05,0.055,0.005)
print('palm-side surface height v(mm); rows s from wrist, cols u across')
print('      '+' '.join('%4d'%(x*1000) for x in uu))
for s0 in ss:
    row=[]
    for u0 in uu:
        m=(np.abs(S-s0)<0.0035)&(np.abs(U-u0)<0.0035)&(V>0)
        row.append('%4d'%(np.percentile(V[m],90)*1000) if m.sum()>=1 else '   .')
    print('%5d '%(s0*1000)+' '.join(row))
print('dorsal surface height -v(mm)')
for s0 in ss:
    row=[]
    for u0 in uu:
        m=(np.abs(S-s0)<0.0035)&(np.abs(U-u0)<0.0035)&(V<0)
        row.append('%4d'%(-np.percentile(V[m],10)*1000) if m.sum()>=1 else '   .')
    print('%5d '%(s0*1000)+' '.join(row))
