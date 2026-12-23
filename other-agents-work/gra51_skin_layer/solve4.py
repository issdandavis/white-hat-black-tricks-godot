"""GRA-51 solver v4: triangle-translation pushes (local / 'theta' neighbourhood only).

Diagnosis v5: in concave spots (crotch, underarm, folds) the three corners of a cloth triangle sit on
different sides of the fold, so each corner's own outward direction points a different way. Pushing
corners along their own normals pulls the triangle apart sideways while its interior stays ~8-9 mm inside.

v4: every violating sample (corner / edge / interior point of a cloth triangle) asks for a displacement
vector (gap - s) * its own outward direction. That vector is applied to ALL THREE corners of the sample's
triangle (a small translation of the triangle), so the interior moves with the corners. A corner takes the
LARGEST-magnitude demand among the samples of its incident triangles; demands are not averaged, so opposite
demands cannot cancel. Steps are small (<= step_max), displacement is smoothed lightly, and only vertices
within a few mesh rings of the contact zone may move.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs
from solve2 import Samples

def solve4(layer, C0, TC, gap, n_edge=3, step_max=0.0005, smooth_iters=1, smooth_lam=0.25,
           max_iter=300, spread_rings=3, tol=2e-5, max_total=0.05, body=None, extra_gap=0.0001,
           verbose=False, patience=40):
    C = np.array(C0, np.float64).copy()
    SP = Samples(C0, TC, n_edge)
    inv, CW, TW = weld(C0, TC)
    nw = len(CW)
    E = adjacency_w(TW)
    deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
    SPinv = inv[SP.vi]
    hist = []
    target = gap + extra_gap
    best = None; stall = 0
    it = 0
    for it in range(max_iter):
        P = SP.points(C)
        s, CP, fi, N, d = layer.signed(P, method='rim')
        a, b = overlap_pairs(layer.mesh, TriMesh(C, TC))
        bp = len(overlap_pairs(body, TriMesh(C, TC))[0]) if body is not None else None
        viol = s < gap - tol
        h = dict(it=it, n_viol=int(viol.sum()), shell_pairs=len(a), body_pairs=bp,
                 max_pen_mm=float((gap - s[viol]).max() * 1000) if viol.any() else 0.0,
                 max_move_mm=float(np.linalg.norm(C - C0, axis=1).max() * 1000))
        hist.append(h)
        if verbose: print(h, flush=True)
        if not viol.any() and len(a) == 0 and bp in (None, 0):
            break
        score = (bp if bp is not None else len(a)) + int(viol.sum())
        if best is None or score < best:
            best = score; stall = 0
        else:
            stall += 1
            if stall > patience:
                break
        dirs = outward_dirs(P, s, CP, N, N)
        need = np.where(viol, target - s, 0.0)
        if len(b):
            tri_bad = np.zeros(len(TC), bool); tri_bad[np.unique(b)] = True
            tri_has = np.zeros(len(TC), bool); tri_has[SP.ti[viol]] = True
            nudge = tri_bad[SP.ti] & ~tri_has[SP.ti]
            need[nudge] = np.maximum(need[nudge], 0.2 * step_max)
        act = need > 0
        dem = need[:, None] * dirs
        # per triangle: demand of its most demanding sample
        tri_need = np.zeros(len(TC)); np.maximum.at(tri_need, SP.ti[act], need[act])
        tri_vec = np.zeros((len(TC), 3))
        idx = np.where(act)[0]
        order = idx[np.argsort(need[idx], kind='stable')]
        tri_vec[SP.ti[order]] = dem[order]
        # per corner: triangle demand with the largest magnitude among incident triangles
        cw = np.zeros(nw); vec = np.zeros((nw, 3))
        tb = np.where(tri_need > 0)[0]
        order_t = tb[np.argsort(tri_need[tb], kind='stable')]
        for k in range(3):
            ids = inv[TC[order_t, k]]
            cw[ids] = tri_need[order_t]
            vec[ids] = tri_vec[order_t]
        ln = np.linalg.norm(vec, axis=1)
        step = vec * np.minimum(1.0, step_max / np.maximum(ln, 1e-12))[:, None]
        if smooth_iters > 0:
            sm = smooth_welded(step.copy(), E, deg, smooth_iters, smooth_lam)
            # keep smoothing only where it does not shrink the demanded step
            use = np.where((np.linalg.norm(sm, axis=1) >= np.linalg.norm(step, axis=1))[:, None], sm, step)
        else:
            use = step
        nearv = np.linalg.norm(step, axis=1) > 0
        mk = nearv.astype(float)
        for _ in range(spread_rings):
            mk = smooth_welded(mk, E, deg, 1, 1.0); mk[nearv] = 1.0
        use = use * np.clip(mk * 2, 0, 1)[:, None]
        Cn = C + use[inv]
        tot = Cn - C0
        tl = np.linalg.norm(tot, axis=1)
        over = tl > max_total
        if over.any():
            Cn[over] = C0[over] + tot[over] * (max_total / tl[over])[:, None]
        C = Cn
    P = SP.points(C)
    s = layer.signed(P, method='rim')[0]
    a, b = overlap_pairs(layer.mesh, TriMesh(C, TC))
    bp = len(overlap_pairs(body, TriMesh(C, TC))[0]) if body is not None else None
    viol = s < gap - tol
    hist.append(dict(it=it + 1, n_viol=int(viol.sum()), shell_pairs=len(a), body_pairs=bp,
                     max_pen_mm=float((gap - s[viol]).max() * 1000) if viol.any() else 0.0))
    mv = np.linalg.norm(C - C0, axis=1)
    res = dict(iters=len(hist) - 1, final_sample_viol=int(viol.sum()), final_shell_pairs=len(a), final_body_pairs=bp,
               final_max_pen_mm=hist[-1]['max_pen_mm'], moved_verts=int((mv > 1e-6).sum()), max_move_mm=float(mv.max() * 1000),
               mean_move_moved_mm=float(mv[mv > 1e-6].mean() * 1000) if (mv > 1e-6).any() else 0.0,
               min_sample_clear_mm=float(s.min() * 1000))
    return C, hist, res
