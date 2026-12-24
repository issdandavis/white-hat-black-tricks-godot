import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
from mathutils.bvhtree import BVHTree
body = [o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me = body.data
basis = me.shape_keys.key_blocks[0] if me.shape_keys else None
co = np.array([tuple(basis.data[i].co) if basis else tuple(v.co) for i,v in enumerate(me.vertices)])
bvh = BVHTree.FromPolygons([tuple(c) for c in co], [tuple(p.vertices) for p in me.polygons])
W = bone_weights(body)
out = {}
for side in 'lr':
    HF = HandFrame(arm, side)
    for f in FINGERS:
        ch = HF.chains[f]
        seglen=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
        total=sum(seglen)
        names=[f"{f}_0{j}_{side}" for j in (1,2,3)]
        idx=[i for i in range(len(co)) if sum(W[i].get(n,0) for n in names)>0.5]
        # tip extent
        dl=(ch[3]-ch[2])/seglen[2]
        tip_s=max(total+np.dot(co[i]-ch[3],dl) for i in idx)
        def pt(s):
            if s>=total: return ch[3]+dl*(s-total), dl
            acc=0
            for k in range(3):
                if s<=acc+seglen[k] or k==2: return ch[k]+(ch[k+1]-ch[k])/seglen[k]*(s-acc), (ch[k+1]-ch[k])/seglen[k]
                acc+=seglen[k]
        prof=[]
        for t in np.linspace(0.1,1.0,19):
            s=t*tip_s
            c,d=pt(s)
            dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
            lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
            vals=[]
            for vec in (lat,-lat,dn,-dn):
                hit=bvh.ray_cast(__import__('mathutils').Vector(c), __import__('mathutils').Vector(vec), 0.05)
                vals.append(round(float(np.linalg.norm(np.array(hit[0])-c))*1000,1) if hit[0] is not None else None)
            prof.append((round(float(t),2),)+tuple(vals))
        out[f'{side}_{f}']=dict(total=round(total*1000,1), tip=round(tip_s*1000,1), joints=[round(x*1000,1) for x in (0, seglen[0], seglen[0]+seglen[1])], prof=prof)
    # palm thickness
    wrist=HF.h(f'hand_{side}')
    kn=np.mean([HF.h(f'{x}_01_{side}') for x in ['index','middle','ring','pinky']],axis=0)
    palm_len=np.linalg.norm(kn-wrist); fwd=(kn-wrist)/palm_len
    pp=[]
    for a in (0.0,0.2,0.4,0.6,0.8):
        c=wrist+fwd*palm_len*a
        vals=[]
        from mathutils import Vector
        for vec in (HF.dorsal_n, HF.palm_n):
            hit=bvh.ray_cast(Vector(c), Vector(vec), 0.06)
            vals.append(round(float(np.linalg.norm(np.array(hit[0])-c))*1000,1) if hit[0] is not None else None)
        acr=HF.across-fwd*HF.across.dot(fwd); acr/=np.linalg.norm(acr)
        for vec in (acr,-acr):
            hit=bvh.ray_cast(Vector(c), Vector(vec), 0.08)
            vals.append(round(float(np.linalg.norm(np.array(hit[0])-c))*1000,1) if hit[0] is not None else None)
        pp.append((a,)+tuple(vals))
    out[f'{side}_palm(a, dorsal, palm, idxside, pinkyside)']=pp
for k,v in out.items():
    print(k, v)
