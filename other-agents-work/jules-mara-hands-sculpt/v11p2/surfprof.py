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
f=A_[6] if len(A_)>6 else 'index'
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
ch=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
def P(x): return Mi@Vector(x.tolist())
def D(x): return (Mi.to_3x3()@Vector(x.tolist())).normalized()
for jt in ([1,2] if len(A_)<8 else ['tip']):
    print('joint',jt,'bend', )
    line=[]
    for b0 in np.arange(-7,7.01,0.5):
        # point on chain
        ss=(sum(seg)+b0/1000) if jt=='tip' else (seg[0] if jt==1 else seg[0]+seg[1])+b0/1000
        # locate
        acc=0; pos=None; tang=None
        for k in range(3):
            if ss<=acc+seg[k] or k==2:
                t=(ss-acc)/seg[k]; pos=ch[k]+(ch[k+1]-ch[k])*t; tang=(ch[k+1]-ch[k])/seg[k]
                if ss>=acc or k==2: break
            acc+=seg[k]
        pv=np.array(palm); pv=pv-tang*pv.dot(tang); pv/=np.linalg.norm(pv)
        lat=np.cross(tang,pv); lat/=np.linalg.norm(lat)
        vals=[]
        for lo in (-0.002,0,0.002):
            o=pos+pv*0.03+lat*lo
            hit=bvh.ray_cast(P(o), D(-pv), 0.06)
            if hit[0] is None: vals.append(np.nan); continue
            hw=np.array(be.matrix_world@hit[0]); vals.append((hw-pos).dot(pv)*1000)
        line.append('%4.1f'%np.nanmax(vals) if not np.all(np.isnan(vals)) else '  . ')
    print('  ds  :',' '.join('%4.1f'%b for b in np.arange(-7,7.01,0.5)))
    print('  palm:',' '.join(line))
