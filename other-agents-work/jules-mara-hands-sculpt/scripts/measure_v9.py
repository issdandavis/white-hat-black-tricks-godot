"""Measure finger cross-section half-extents along each finger. Usage: blender -b <blend> -P measure_v9.py -- <side>"""
import bpy, sys, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
side = sys.argv[sys.argv.index('--')+1]
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me = body.data
kb = me.shape_keys.key_blocks[0]
CO = np.array([tuple(k.co) for k in kb.data])
hv = hand_vert_indices(me); groups = weld_groups(me, hv); W = bone_weights(body)
bvh = BVHTree.FromPolygons([tuple(c) for c in CO], [tuple(p.vertices) for p in me.polygons])
for sd in side:
  sgn = 1 if sd=='l' else -1
  HF = HandFrame(arm, sd)
  sg = [g[0] for g in groups if CO[g[0]][0]*sgn > 0]
  for f in FINGERS:
    ch = HF.chains[f]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
    mem=[i for i in sg if sum(W[i].get(f"{f}_0{j}_{sd}",0) for j in (1,2,3))>0.5]
    dl=(ch[3]-ch[2])/seg[2]
    tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
    row=[]
    for k in range(0,41):
        t=k/40; s=t*tip_s
        # locate
        if s>=total: c=ch[3]+dl*(s-total); d=dl
        else:
            acc=0
            for q in range(3):
                if s<=acc+seg[q] or q==2:
                    d=(ch[q+1]-ch[q])/seg[q]; c=ch[q]+d*(s-acc); break
                acc+=seg[q]
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn)
        lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        # centre from nearby verts
        near=[i for i in mem if abs((CO[i]-c).dot(d))<tip_s/40]
        if near:
            P=np.array([CO[i] for i in near]); u=(P-c)@lat; v=(P-c)@dn
            c=c+lat*(u.min()+u.max())/2+dn*(v.min()+v.max())/2
        ext=[]
        for vec in (lat,-lat,dn,-dn):
            hit=bvh.ray_cast(Vector(c),Vector(vec),0.03)
            ext.append(round(float((np.array(hit[0])-c).dot(vec))*1000,1) if hit[0] is not None else None)
        row.append((round(t,2),ext))
    js=[0, seg[0]/tip_s, (seg[0]+seg[1])/tip_s]
    print('PROF', sd, f, 'tip_s', round(tip_s*1000,1), 'joints', [round(x,2) for x in js])
    print('   ', ' '.join(f"{t}:{e}" for t,e in row))
