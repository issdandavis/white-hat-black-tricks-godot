import bpy, numpy as np, sys, time
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastgeom import TriMesh, overlap_pairs
for who, act, frame, cloths in [('jules','idle',55,['Jules_Hoodie','Jules_Jeans']), ('mara','idle',65,['Mara_Top','Mara_Pants','Mara_Apron']), ('mara','walk',29,['Mara_Apron'])]:
    W = who.capitalize()
    D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
    fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
    V = D[f'{W}_Body|' + act][fi].astype(np.float64); T = D[f'{W}_Body|tris']
    bb = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in T], all_triangles=True)
    MB = TriMesh(V, T)
    for c in cloths:
        C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
        cb = BVHTree.FromPolygons([tuple(v) for v in C], [tuple(t) for t in TC], all_triangles=True)
        o1 = set(map(tuple, bb.overlap(cb)))
        t0 = time.time(); a, b = overlap_pairs(MB, TriMesh(C, TC)); o2 = set(zip(a.tolist(), b.tolist()))
        print(who, act, frame, c, 'blender', len(o1), 'fast', len(o2), 'common', len(o1 & o2), 'time', round(time.time()-t0, 2), flush=True)
