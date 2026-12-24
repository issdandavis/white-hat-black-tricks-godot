import bpy, sys, bmesh
import numpy as np
from collections import Counter, defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
me=body.data
hv=set(hand_vert_indices(me))
bm=bmesh.new(); bm.from_mesh(me)
print('FILE', bpy.data.filepath.split('/')[-1])
# weld coincident vertices (UV seam splits) and re-check boundary
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
nm=[e for e in bm.edges if e.is_boundary]
print('after welding coincident verts: boundary edges', len(nm), 'nonmanifold>2', sum(1 for e in bm.edges if len(e.link_faces)>2))
M=np.array(body.matrix_world)
HF=HandFrame(arm,'r')
cnt=Counter()
for e in nm:
    c=(np.array(e.verts[0].co)+np.array(e.verts[1].co))/2; c=c@M[:3,:3].T+M[:3,3]
    best=None
    for f in FINGERS:
        s,cc,d,_=closest_on_polyline(c,HF.chains[f]); dd=np.linalg.norm(c-cc)
        if best is None or dd<best[0]: best=(dd,f)
    cnt[best[1] if best[0]<0.03 else ('other side' if c[0]>0 else 'body/palm')]+=1
print(' remaining boundary edges by nearest finger:', dict(cnt))
# UV seams
print('uv seam edges (orig mesh)', sum(1 for e in me.edges if e.use_seam))
