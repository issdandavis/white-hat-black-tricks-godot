# Run inside Blender: exact closest-point signed distances from cloth verts to body triangles, per pose.
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--')+1:]
who = args[0]; cloths = args[1].split(','); poses = args[2].split(',')
W = who.capitalize()
D = np.load(f'/workspace/gra51_skin_layer/data/{who}.npz')
out = {}
for pose in poses:
    V = D[f'{W}_Body|{pose}'].astype(np.float64); T = D[f'{W}_Body|tris']
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(t) for t in T], all_triangles=True)
    for c in cloths:
        C = D[f'{c}|{pose}'].astype(np.float64)
        S = np.empty(len(C)); CP = np.empty((len(C), 3)); NN = np.empty((len(C), 3)); FI = np.empty(len(C), np.int32)
        for i, p in enumerate(C):
            loc, n, fi, dist = bvh.find_nearest(tuple(p))
            CP[i] = loc; NN[i] = n; FI[i] = fi
            sgn = 1.0 if (np.array(p) - np.array(loc)).dot(np.array(n)) >= 0 else -1.0
            S[i] = sgn * dist
        out[f'{c}|{pose}|s'] = S; out[f'{c}|{pose}|cp'] = CP; out[f'{c}|{pose}|n'] = NN; out[f'{c}|{pose}|fi'] = FI
        near = np.abs(S) < 0.05
        print(who, pose, c, 'within5cm', near.sum(), 'inside', (S < -1e-5).sum(), 'inside&near', ((S < -1e-5) & near).sum(),
              'maxpen_near_mm', round(float(-S[(S < 0) & near].min() * 1000), 2) if ((S < 0) & near).any() else 0,
              'pct_s_mm', np.percentile(S * 1000, [0.5, 2, 5, 10, 25, 50]).round(1).tolist())
np.savez_compressed(f'/workspace/gra51_skin_layer/data/{who}_bvh.npz', **out)
