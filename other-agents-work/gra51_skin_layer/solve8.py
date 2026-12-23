"""GRA-51 solver v8: move CLOTH out of the hands, locally, with a consistent direction.

Why earlier solvers failed on the hand contacts:
 * hands on the hips press into the clothes from OUTSIDE; cloth samples sit up to ~11 mm inside a hand,
   while hand samples are at most ~2 mm inside the ~3 mm cloth shell;
 * inside the thin cloth shell, the exit direction of a hand sample flips between the two walls, and a
   hand triangle that cuts through the shell has samples wanting opposite exits (dbg_v14), so moving the
   hand cannot clear those triangles by translation;
 * v7 also had a corner-assignment bug (fixed) that made corners of one triangle move apart.
v8 keeps the hands fixed and moves the cloth: each cloth sample (corner / edge / interior) inside the body
or closer than the gap asks to move (gap - s) along the BODY's outward direction at that sample. The
request goes to all three corners of its triangle; each corner takes the largest request. Only cloth
within the contact neighbourhood moves.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs
from fastlayer import SkinLayer
from solve2 import Samples
from solve7 import tri_translate_steps

def solve8(V, T, cloths, gap, n_edge=3, step_max=0.0004, smooth_iters=2, smooth_lam=0.4, max_iter=200,
           tol=1e-5, extra_gap=0.0001, verbose=False, patience=30, delta=0.0002, max_total=0.03):
    Cs = {k: np.array(c[0], np.float64).copy() for k, c in cloths.items()}
    C0s = {k: Cs[k].copy() for k in Cs}
    TCs = {k: c[1] for k, c in cloths.items()}
    LB = SkinLayer(V, T, delta=delta)
    info = {}
    for k in Cs:
        inv, CW, TW = weld(Cs[k], TCs[k]); nw = len(CW)
        E = adjacency_w(TW); deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
        SP = Samples(Cs[k], TCs[k], n_edge)
        info[k] = dict(inv=inv, nw=nw, E=E, deg=deg, SP=SP, SPinv=inv[SP.vi])
    target = gap + extra_gap
    hist = []; best = {k: None for k in Cs}; stall = {k: 0 for k in Cs}; done = {k: False for k in Cs}
    body = TriMesh(V, T)
    def pairs(k):
        return len(overlap_pairs(body, TriMesh(Cs[k], TCs[k]))[0])
    it = 0
    for it in range(max_iter):
        h = dict(it=it)
        for k in Cs:
            ci = info[k]
            P = ci['SP'].points(Cs[k])
            s, CP, fi, N, d = LB.signed(P, method='rim')
            viol = s < gap - tol
            pr = pairs(k)
            h[k] = dict(pairs=pr, viol=int(viol.sum()), max_depth_mm=round(float(-s.min() * 1000), 3),
                        max_move_mm=round(float(np.linalg.norm(Cs[k] - C0s[k], axis=1).max() * 1000), 3))
            if done[k]:
                continue
            if pr == 0 and not viol.any():
                done[k] = True; continue
            score = pr + int(viol.sum())
            if best[k] is None or score < best[k]:
                best[k] = score; stall[k] = 0
            else:
                stall[k] += 1
                if stall[k] > patience:
                    done[k] = True; continue
            od = outward_dirs(P, s, CP, N, N)
            need = np.where(viol, target - s, 0.0)
            st = tri_translate_steps(need, od, ci['SP'].ti, ci['SPinv'], len(TCs[k]), ci['nw'], step_max)
            if smooth_iters:
                sm = smooth_welded(st.copy(), ci['E'], ci['deg'], smooth_iters, smooth_lam)
                st = np.where((np.linalg.norm(sm, axis=1) >= np.linalg.norm(st, axis=1))[:, None], sm, st)
            Cn = Cs[k] + st[ci['inv']]
            tot = Cn - C0s[k]; tl = np.linalg.norm(tot, axis=1); over = tl > max_total
            if over.any():
                Cn[over] = C0s[k][over] + tot[over] * (max_total / tl[over])[:, None]
            Cs[k] = Cn
        hist.append(h)
        if verbose: print(h, flush=True)
        if all(done.values()):
            break
    res = {k: dict(final_pairs=pairs(k), max_move_mm=float(np.linalg.norm(Cs[k] - C0s[k], axis=1).max() * 1000),
                   moved_verts=int((np.linalg.norm(Cs[k] - C0s[k], axis=1) > 1e-6).sum())) for k in Cs}
    return Cs, hist, res
