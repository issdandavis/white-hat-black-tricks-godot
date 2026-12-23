"""GRA-51 solver v6: hand-side contact relaxation (local neighbourhood only).

Why v5 stalled: it pushed hand vertices out of the thin (~3 mm) cloth solid along the direction to the
closest cloth point. Across a thin shell that direction flips from sample to sample (front wall vs back
wall vs rim), neighbouring demands cancelled, and smoothing spread the motion over the hand: inside
hand vertices moved only ~0.24 mm along their push over 3 iterations, and pairs stayed ~890.

v6 treats the contact as a constraint on the SIGNED distance from each hand vertex to the cloth solid:
we want s_i >= gap. Each iteration computes, per hand vertex, the deficit (gap - s) clipped at >= 0 and
the direction that increases s (gradient). The per-vertex deficits are smoothed over the hand mesh
(a smooth displacement field, 'local' = only vertices within a band of the cloth), converted to a
displacement along the gradient, and repeated in small steps. Only vertices within 'band' of any cloth
move. Cloth can take a share of the correction by moving inward along the same contact normal.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded
from solve5 import ClosedField

def solve6(V0, T, cloths, gap, band=0.012, step_max=0.0003, smooth_iters=6, smooth_lam=0.5,
           max_iter=200, tol=1e-5, extra_gap=0.0001, verbose=False, hand_labels=None, labels=None,
           over_relax=1.0, patience=25):
    V = np.array(V0, np.float64).copy()
    Cs = {k: np.array(c[0], np.float64).copy() for k, c in cloths.items()}
    inv, VW, TW = weld(V0, T); nw = len(VW)
    E = adjacency_w(TW); deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
    lab_w = labels[inv] if labels is not None else None
    target = gap + extra_gap
    hist = []; best = None; stall = 0
    def pairs_all(Vx):
        bm = TriMesh(Vx, T)
        return {k: len(overlap_pairs(bm, TriMesh(Cs[k], cloths[k][1]))[0]) for k in Cs}
    it = 0
    for it in range(max_iter):
        pr = pairs_all(V)
        deficit = np.zeros(len(V)); direc = np.zeros((len(V), 3)); best_s = np.full(len(V), np.inf)
        active = np.zeros(len(V), bool)
        min_s = np.inf
        for k in Cs:
            F = ClosedField(Cs[k], cloths[k][1])
            s, CP, dv = F.signed(V)
            near = s < band
            if hand_labels is not None:
                near &= np.isin(labels, hand_labels)
            active |= near
            dfc = np.where(near & (s < target), target - s, 0.0)
            take = dfc > deficit
            deficit[take] = dfc[take]; direc[take] = dv[take]
            min_s = min(min_s, float(s[near].min()) if near.any() else np.inf)
        n_viol = int((deficit > tol).sum())
        tot = sum(pr.values())
        mv = np.linalg.norm(V - V0, axis=1)
        h = dict(it=it, pairs=pr, total_pairs=tot, viol_verts=n_viol, min_s_mm=round(min_s * 1000, 3),
                 max_skin_move_mm=round(float(mv.max() * 1000), 3))
        hist.append(h)
        if verbose: print(h, flush=True)
        if tot == 0 and n_viol == 0:
            break
        score = tot + n_viol
        if best is None or score < best:
            best = score; stall = 0
        else:
            stall += 1
            if stall > patience: break
        # welded deficits
        dw = np.zeros(nw); np.maximum.at(dw, inv, deficit)
        # direction per welded vertex
        dirw = np.zeros((nw, 3)); dirw[inv] = direc
        # smooth deficit over the mesh but only within active region
        act_w = np.zeros(nw, bool); act_w[inv[active]] = True
        sm = dw.copy()
        for _ in range(smooth_iters):
            acc = np.zeros(nw); np.add.at(acc, E[:, 0], sm[E[:, 1]])
            avg = acc / deg
            sm = (1 - smooth_lam) * sm + smooth_lam * avg
            sm = np.maximum(sm, dw)  # never reduce below the vertex's own deficit
            sm[~act_w] = 0.0
        step = np.minimum(sm * over_relax, step_max)
        # direction: use own gradient if any, else neighbour average of directions
        dl = np.linalg.norm(dirw, axis=1)
        dd = dirw.copy()
        for _ in range(smooth_iters):
            acc = np.zeros((nw, 3)); np.add.at(acc, E[:, 0], dd[E[:, 1]])
            avg = acc / deg[:, None]
            miss = np.linalg.norm(dd, axis=1) < 1e-9
            dd[miss] = avg[miss]
        nl = np.linalg.norm(dd, axis=1)
        dd = dd / np.maximum(nl, 1e-12)[:, None]
        V = V + (step[:, None] * dd)[inv]
    pr = pairs_all(V)
    mv = np.linalg.norm(V - V0, axis=1)
    res = dict(iters=len(hist), final_pairs=pr, final_total_pairs=sum(pr.values()),
               max_skin_move_mm=float(mv.max() * 1000), moved_verts=int((mv > 1e-6).sum()))
    return V, Cs, hist, res
