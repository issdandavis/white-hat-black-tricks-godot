import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data; basis=me.shape_keys.key_blocks[0]
CO=np.array([tuple(basis.data[i].co) for i in range(len(me.vertices))])
hv=hand_vert_indices(me); groups=weld_groups(me,hv)
W=bone_weights(body)
side='r'; sgn=-1.0
HF=HandFrame(arm,side)
ids=np.array([g[0] for g in groups if CO[g[0]][0]*sgn>0])
for f in ['index','middle','ring','pinky']:
    ch=HF.chains[f]; d0=(ch[1]-ch[0]); d0/=np.linalg.norm(d0)
    dn=HF.dorsal_n-d0*HF.dorsal_n.dot(d0); dn/=np.linalg.norm(dn); lat=np.cross(d0,dn); lat/=np.linalg.norm(lat)
    R=CO[ids]-ch[0]; s=R@d0; u=R@lat; v=R@dn
    sel=(np.abs(u)<0.007)
    print(f, 'centre strip |u|<7mm: s(mm from MCP) -> palm depth / dorsal height (mm), n')
    line=[]
    for s0 in np.arange(-0.045,0.040,0.005):
        m=sel&(np.abs(s-s0)<0.0026)
        pm=m&(v<0); dm=m&(v>=0)
        a_= -v[pm].max()*1000 if pm.sum() else float('nan'); b_= v[dm].max()*1000 if dm.sum() else float('nan')
        line.append('%d:%.0f/%.0f'%(s0*1000,a_,b_))
    print('   ',' '.join(line))
    # across profile at s=-15mm
    row=[]
    for u0 in np.arange(-0.020,0.021,0.004):
        m=(np.abs(s+0.015)<0.003)&(np.abs(u-u0)<0.0022)&(v<0)
        row.append('%d:%.0f'%(u0*1000, -v[m].max()*1000) if m.sum() else '%d:.'%(u0*1000))
    print('    across at s=-15mm palm depth:',' '.join(row))
