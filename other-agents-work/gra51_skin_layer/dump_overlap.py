import bpy, numpy as np, sys
from mathutils.bvhtree import BVHTree
out = {}
for who, act, frame, cloths in [('jules','idle',55,['Jules_Hoodie','Jules_Jeans']), ('mara','idle',65,['Mara_Top','Mara_Pants','Mara_Apron']), ('mara','walk',29,['Mara_Apron'])]:
    W = who.capitalize()
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
    fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(np.float64); T = D[f'{W}_Body|tris']
    bb = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in T], all_triangles=True)
    for c in cloths:
        C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
        cb = BVHTree.FromPolygons([tuple(v) for v in C], [tuple(t) for t in TC], all_triangles=True)
        out[f'{who}|{act}|{c}'] = np.array(bb.overlap(cb), dtype=np.int64).reshape(-1, 2)
        # closest point sample for validation
        cp = [bb.find_nearest(tuple(p)) for p in C]
        out[f'{who}|{act}|{c}|d'] = np.array([x[3] for x in cp]); out[f'{who}|{act}|{c}|f'] = np.array([x[2] for x in cp])
np.savez('data/blender_overlap_ref.npz', **out)
print('ok')
