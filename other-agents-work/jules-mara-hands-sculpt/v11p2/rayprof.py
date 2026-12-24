import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
side='r'
HF=HandFrame(arm,side); pn=np.array(HF.palm_n); pn/=np.linalg.norm(pn)
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
be=body.evaluated_get(dg)
bvh=BVHTree.FromObject(be,dg)
Mi=be.matrix_world.inverted()
Mi=body.matrix_world.inverted()
def P(x): return Mi@Vector(x.tolist())
def D(x): return (Mi.to_3x3()@Vector(x.tolist())).normalized()
print('FILE', bpy.data.filepath.split('/')[-1])
for f in ['index','middle','ring','pinky']:
    ch=[np.array(x) for x in HF.chains[f]]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
    out={k:[] for k in ['palm','dorsal','sideA','sideB']}
    ts=np.arange(0.10,0.99,0.015)
    for tc in ts:
        ss=tc*total; acc=0
        for k in range(3):
            if ss<=acc+seg[k] or k==2:
                pos=ch[k]+(ch[k+1]-ch[k])*(ss-acc)/seg[k]; tang=(ch[k+1]-ch[k])/seg[k]; break
            acc+=seg[k]
        pv=pn-tang*pn.dot(tang); pv/=np.linalg.norm(pv)
        lat=np.cross(tang,pv); lat/=np.linalg.norm(lat)
        for nm,dd in (('palm',pv),('dorsal',-pv),('sideA',lat),('sideB',-lat)):
            h=bvh.ray_cast(P(pos+dd*0.03), D(-dd), 0.06)
            if h[0] is None: out[nm].append(np.nan); continue
            hp=np.array(be.matrix_world@h[0])
            out[nm].append((hp-pos).dot(dd)*1000)
    print(f, 'len %.1f mm'%(total*1000), 'joints', round(seg[0]/total,2), round((seg[0]+seg[1])/total,2))
    for nm in out: print('  %-6s'%nm, ' '.join('  . ' if np.isnan(q) else '%4.1f'%q for q in out[nm]))
    print('  t     ', ' '.join('%4.2f'%q for q in ts))
