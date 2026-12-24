import bpy, bmesh, sys
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
hv=set(hand_vert_indices(me))
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
hf=[f for f in bm.faces if all(v.index in hv for v in f.verts)]
print('FILE', bpy.data.filepath.split('/')[-1], 'hand faces', len(hf), 'hand verts', len(hv))
sub=bmesh.new()
vm={}
for f in hf:
    vs=[]
    for v in f.verts:
        if v.index not in vm: vm[v.index]=sub.verts.new(v.co); vm[v.index].index=v.index
        vs.append(vm[v.index])
    try: sub.faces.new(vs)
    except: pass
sub.verts.index_update(); sub.faces.ensure_lookup_table()
bvh=BVHTree.FromBMesh(sub)
ov=[(a,b) for a,b in bvh.overlap(bvh) if a<b]
# exclude adjacent faces
adj=set()
for f in sub.faces:
    for e in f.edges:
        for g in e.link_faces:
            adj.add((min(f.index,g.index),max(f.index,g.index)))
ov2=[p for p in ov if p not in adj]
print('hand overlap pairs (non-adjacent)', len(ov2))
HF=HandFrame(arm,'r')
M=np.array(body.matrix_world)
def wp(co):
    c=np.array(co); return c@M[:3,:3].T+M[:3,3]
wr=HF.h('hand_r')
for a,b in ov2[:40]:
    fa=sub.faces[a]; fb=sub.faces[b]
    ca=wp(fa.calc_center_median()); 
    # which finger
    best=None
    for side in 'lr':
      H=HandFrame(arm,side)
      for f in FINGERS:
        s,c,d,_=closest_on_polyline(ca,H.chains[f])
        dd=np.linalg.norm(ca-c)
        if best is None or dd<best[0]: best=(dd,side,f,s)
    print('  pair', a,b, 'center', np.round(ca,3), 'near', best[1], best[2], 'dist mm %.1f'%(best[0]*1000), 'normals dot %.2f'%fa.normal.dot(fb.normal), 'area', round(fa.calc_area()*1e6,2), round(fb.calc_area()*1e6,2))
# boundary edges in hand
bnd=[e for e in sub.edges if e.is_boundary]
print('hand boundary edges', len(bnd))
for e in bnd[:15]:
    c=wp((e.verts[0].co+e.verts[1].co)/2); print('   bnd', np.round(c,3))
