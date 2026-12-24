import bpy, sys, numpy as np, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
HF=HandFrame(arm,'r'); pn=np.array(HF.palm_n); pn/=np.linalg.norm(pn)
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); bvh=BVHTree.FromObject(be,dg)
f=sys.argv[sys.argv.index('--')+1]
ch=[np.array(x) for x in HF.chains[f]]
seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
angs=np.arange(0,360,15)
print('FILE',bpy.data.filepath.split('/')[-1], f, 'len', round(total*1000,1))
print('ang:', ' '.join('%4d'%a for a in angs), '  (0=palm)')
prof=[]
for smm in np.arange(8, total*1000+4, 0.5):
    ss=smm/1000; acc=0
    for k in range(3):
        if ss<=acc+seg[k] or k==2:
            pos=ch[k]+(ch[k+1]-ch[k])*(ss-acc)/seg[k]; tang=(ch[k+1]-ch[k])/seg[k]; break
        acc+=seg[k]
    pv=pn-tang*pn.dot(tang); pv/=np.linalg.norm(pv)
    lat=np.cross(tang,pv); lat/=np.linalg.norm(lat)
    row=[]
    for a in angs:
        d=pv*np.cos(np.radians(a))+lat*np.sin(np.radians(a))
        h=bvh.ray_cast(Vector((pos+d*0.025).tolist()), Vector((-d).tolist()), 0.05)
        row.append(np.nan if h[0] is None else float((np.array(h[0])-pos).dot(d)*1000))
    prof.append((smm,row))
    print('%5.1f mm '%smm, ' '.join('  . ' if np.isnan(q) else '%4.1f'%q for q in row))
