import bpy, numpy as np, sys
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld, vertex_normals, winding_number, components_of
who, act, frame = 'jules', 'idle', 55
D = np.load(f'/workspace/gra51_skin_layer/data/{who}_anim.npz')
fi = int(np.argmin(np.abs(D['frames|' + act] - frame)))
V = D['Jules_Body|' + act][fi].astype(np.float64); T = D['Jules_Body|tris']
inv, VW, TW = weld(V, T)
NW = vertex_normals(VW, TW)
N = NW[inv]
print('welded', len(V), len(VW))
def bvh(P, TT): return BVHTree.FromPolygons([tuple(v) for v in P], [tuple(t) for t in TT], all_triangles=True)
for delta in [0.0002, 0.001]:
  for mode in ['vert', 'tri']:
    S = V + delta * N
    bs = bvh(S, T)
    for c in ['Jules_Hoodie', 'Jules_Jeans']:
        C = D[c + '|' + act][fi].astype(np.float64); TC = D[c + '|tris']
        bc = bvh(C, TC)
        ov = bs.overlap(bc)
        # sample points on intersecting cloth triangles: centroid + edge midpoints; winding vs ORIGINAL body
        ct = sorted(set(b for a, b in ov))
        pts = []
        for t in ct:
            p = C[TC[t]]; pts += [p.mean(0), (p[0]+p[1])/2, (p[1]+p[2])/2, (p[2]+p[0])/2]
        pts = np.array(pts) if pts else np.zeros((0, 3))
        if len(pts):
            n, lab = components_of(len(VW), TW)
            best = np.zeros(len(pts))
            for k in range(n):
                Tk = TW[lab[TW[:, 0]] == k]
                if len(Tk) < 20: continue
                best = np.maximum(best, np.abs(winding_number(pts, VW, Tk)))
            inside = best > 0.5
        else: inside = np.zeros(0, bool)
        # also cloth vertices inside body
        print(f'delta {delta*1000}mm {mode}: {c} overlap pairs {len(ov)} cloth tris {len(ct)} samples {len(pts)} samples inside body {int(inside.sum())}')
