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
def bh(n): return np.array(arm.matrix_world@arm.pose.bones[n].head)
def bt(n): return np.array(arm.matrix_world@arm.pose.bones[n].tail)
def P(x): return Mi@Vector(x.tolist())
def D(x): return (Mi.to_3x3()@Vector(x.tolist())).normalized()
def hit(o, d):
    h=bvh.ray_cast(P(o), D(d), 0.06)
    if h[0] is None: return None
    return np.array(be.matrix_world@h[0])
for f in ['index','middle','ring','pinky']:
    ch=[bh(f'{f}_0{j}_{side}') for j in (1,2,3)]+[bt(f'{f}_03_{side}')]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
    W_=[];H_=[];ts=[]
    for t in np.arange(0.15,1.0,0.025):
        ss=t*total*1.0
        acc=0; pos=None; tang=None
        for k in range(3):
            if ss<=acc+seg[k] or k==2:
                tt=(ss-acc)/seg[k]; pos=ch[k]+(ch[k+1]-ch[k])*tt; tang=(ch[k+1]-ch[k])/seg[k]; break
            acc+=seg[k]
        if ss>total: continue
        pv=np.array(palm); pv=pv-tang*pv.dot(tang); pv/=np.linalg.norm(pv)
        lat=np.cross(tang,pv); lat/=np.linalg.norm(lat)
        a=hit(pos+lat*0.03, -lat); b=hit(pos-lat*0.03, lat)
        c=hit(pos+pv*0.03, -pv); d=hit(pos-pv*0.03, pv)
        w=(a-b).dot(lat)*1000 if a is not None and b is not None else np.nan
        h=(c-d).dot(pv)*1000 if c is not None and d is not None else np.nan
        ts.append(ss/total*1000/ (total*1000) ); W_.append(w); H_.append(h)
    print(f, 'total %.1f'%(total*1000))
    print('  s mm :', ' '.join('%4.0f'%(0.15*total*1000 + i*0.025*total*1000) for i in range(len(W_))))
    print('  width:', ' '.join('%4.1f'%w for w in W_))
    print('  thick:', ' '.join('%4.1f'%w for w in H_))
