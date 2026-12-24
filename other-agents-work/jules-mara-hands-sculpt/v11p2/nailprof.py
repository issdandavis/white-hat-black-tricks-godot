import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for pb in arm.pose.bones: pb.matrix_basis.identity()
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); be=body.evaluated_get(dg); bvh=BVHTree.FromObject(be,dg)
side='r'; HF=HandFrame(arm,side)
for f in ['index','middle']:
    o=[o for o in bpy.data.objects if o.name.lower().endswith(f'nail_{f}_{side}')][0]
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    P=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
    rows=[]
    for k,p in enumerate(P):
        s,c,d,_=closest_on_polyline(p,ch)
        if s>=total-1e-9: s=total+(p-ch[3]).dot(dl); c=ch[3]+dl*(s-total); d=dl
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn)
        r=p-c
        loc,nor,idx,dist=bvh.find_nearest(Vector(p.tolist()))
        sg=1 if (Vector(p.tolist())-loc).dot(nor)>=0 else -1
        rows.append((s*1000, r.dot(lat)*1000, r.dot(dn)*1000, sg*dist*1000))
    R=np.array(rows)
    print(o.name, 'nv',len(R), 's %.1f..%.1f'%(R[:,0].min(),R[:,0].max()), 'u %.1f..%.1f'%(R[:,1].min(),R[:,1].max()))
    # centre line |u|<1.5
    for s0 in np.arange(R[:,0].min(), R[:,0].max()+0.01, 1.0):
        m=(np.abs(R[:,0]-s0)<0.5)&(np.abs(R[:,1])<1.5)
        m2=(np.abs(R[:,0]-s0)<0.5)&(np.abs(R[:,1])>4)
        if m.sum(): print('   s %5.1f centre dorsal %.2f signed %.2f | edge n %d signed %s'%(s0, R[m,2].max(), R[m,3].max(), m2.sum(), np.round(np.sort(R[m2,3])[-2:],2) if m2.sum() else ''))
    # boundary edges
    from collections import Counter
    cnt=Counter()
    for p in o.data.polygons:
        vs=list(p.vertices)
        for a in range(len(vs)): cnt[tuple(sorted((vs[a],vs[(a+1)%len(vs)])))]+=1
    bnd=set(v for e,c_ in cnt.items() if c_==1 for v in e)
    print('   boundary verts', len(bnd), 'signed dist of boundary pct', np.percentile(R[sorted(bnd),3],[0,25,50,75,100]).round(2))
