# usage: blender -b blend -P posedslice.py -- <char> <blend> <clip> <t> <cfg> <side> <finger>
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
from handlib import *
exec(open('lbsdiag.py').read().split('# manual LBS')[0])
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg)
bvh=BVHTree.FromObject(be,dg)
Mi=be.matrix_world.inverted()
fwd,palm,acr=axes[side].posed(arm)
f=A_[6]
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
ch=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
def P(x): return Mi@Vector(x.tolist())
def D(x): return (Mi.to_3x3()@Vector(x.tolist())).normalized()
print('FILE',A_[1],'finger',f,'len mm',round(total*1000,1),'seg',[round(s*1000,1) for s in seg])
for smm in np.arange(2,total*1000+1,1.0):
    ss=smm/1000; acc=0
    for k in range(3):
        if ss<=acc+seg[k] or k==2:
            pos=ch[k]+(ch[k+1]-ch[k])*(ss-acc)/seg[k]; tang=(ch[k+1]-ch[k])/seg[k]; break
        acc+=seg[k]
    pv=np.array(palm); pv=pv-tang*pv.dot(tang); pv/=np.linalg.norm(pv)
    lat=np.cross(tang,pv); lat/=np.linalg.norm(lat)
    out=[]
    for nm,d in (('P',pv),('S1',lat),('D',-pv),('S2',-lat)):
        h=bvh.ray_cast(P(pos+d*0.03), D(-d), 0.06)
        out.append(np.nan if h[0] is None else (np.array(be.matrix_world@h[0])-pos).dot(d)*1000)
    print('%5.1f '%smm,' '.join('%5.1f'%x for x in out))
