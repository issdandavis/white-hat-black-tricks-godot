"""GRA-51 v16 (solve15.py): small smooth steps along local skin exit directions.
 * start from the original cloth
 * each round: take the deepest dense samples (n_edge 6), cluster them spatially; for each cluster use the
   exit direction of its deepest sample (toward the closest body surface point, then out) plus a few
   neighbour directions (exit of nearby deep samples, small tilts)
 * candidate = smooth falloff bump (radius R) around the cluster, step 0.5-2 mm, same displacement for
   paired inner/outer shell vertices (thickness kept)
 * reject if: deepest dense overlap increases; a sample that was clear originally (s0 > -1 mm) becomes
   deeper than 3 mm; shell thickness leaves [3.0, 5.0] mm where it was ~4 mm originally; triangle normal flips
   or edge stretch leaves [0.6, 1.6]; total move exceeds cap
 * accept the candidate that lowers (deepest, then total penetration below the gap) most
Cloth only; body and hands fixed.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastgeom import TriMesh, overlap_pairs
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos, FastSigned, smooth_w
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def solve15(V, T, C, TC, gap=0.001, radii=(0.015, 0.025, 0.035), steps=(0.001, 0.0015, 0.002),
            max_iter=60, max_total=0.030, n_edge=6, n_clusters=6, verbose=True, snap_cb=None,
            cluster_link=0.012, patience=4):
    L = SkinLayer(V, T); body = TriMesh(V, T)
    FS = FastSigned(L, V, band=0.08)
    C = np.array(C, float).copy(); C0 = C.copy()
    inv, CW0 = weld_pos(C0)
    TW = inv[TC]
    pair = pair_through_shell(CW0, TW)
    rep = np.arange(len(CW0))
    for a in range(len(CW0)):
        b = pair[a]
        if rep[a] != rep[b]:
            rb = rep[b]; rep[rep == rb] = rep[a]
    pm = pair != np.arange(len(pair))
    th_orig = np.linalg.norm(CW0 - CW0[pair], axis=1)
    shell_pair = pm & (th_orig > 0.0025) & (th_orig < 0.0055)   # genuine ~4 mm shell pairs
    SP = Samples(C, TC, n_edge)
    s0 = FS(SP.points(C0))[0]
    clear0 = s0 > -0.001
    fn0 = np.cross(C0[TC[:, 1]] - C0[TC[:, 0]], C0[TC[:, 2]] - C0[TC[:, 0]])
    E = np.concatenate([TC[:, [0, 1]], TC[:, [1, 2]], TC[:, [2, 0]]])
    el0 = np.linalg.norm(C0[E[:, 0]] - C0[E[:, 1]], axis=1)

    def evaluate(Cx, base=None):
        P = SP.points(Cx)
        if base is None:
            s, CP, m = FS(P)
        else:
            s = base['s'].copy(); CP = base['CP'].copy()
            movedv = np.linalg.norm(Cx - base['C'], axis=1) > 1e-12
            ms = movedv[TC].any(1)[SP.ti]
            if ms.any():
                ss, cp, mm = FS(P[ms])
                s[ms] = ss; CP[ms] = cp
        depth = max(0.0, -s.min()) * 1000
        pen = float(np.maximum(gap - s, 0).sum() * 1000)
        return dict(depth=depth, pen=pen, s=s, CP=CP, C=Cx)

    def shape_ok(Cn):
        CWn = np.zeros_like(CW0); CWn[inv] = Cn
        th = np.linalg.norm(CWn - CWn[pair], axis=1)
        # compare with each pair's ORIGINAL thickness (some genuine pairs are 2.5-3 or 5-5.5 mm)
        if (np.abs(th[shell_pair] - th_orig[shell_pair]) > 0.0006).any():
            return False, 'thickness'
        el = np.linalg.norm(Cn[E[:, 0]] - Cn[E[:, 1]], axis=1)
        r = el / np.maximum(el0, 1e-9)
        if (r < 0.6).any() or (r > 1.6).any():
            return False, 'stretch'
        fn = np.cross(Cn[TC[:, 1]] - Cn[TC[:, 0]], Cn[TC[:, 2]] - Cn[TC[:, 0]])
        if (np.einsum('ij,ij->i', fn, fn0) < 0).any():
            return False, 'fold'
        if np.linalg.norm(Cn - C0, axis=1).max() > max_total + 1e-9:
            return False, 'cap'
        return True, ''

    cur = evaluate(C)
    hist = []; stall = 0
    best_depth = cur['depth']
    for it in range(max_iter):
        p = len(overlap_pairs(body, TriMesh(C, TC))[0])
        mv = float(np.linalg.norm(C - C0, axis=1).max() * 1000)
        s = cur['s']
        rec = dict(it=it, pairs=p, viol=int((s < gap - 1e-5).sum()), max_depth_mm=round(cur['depth'], 3),
                   pen_mm=round(cur['pen'], 1), max_move_mm=round(mv, 2),
                   newly_deep=int((clear0 & (s < -0.003)).sum()))
        hist.append(rec)
        if verbose: print(rec, flush=True)
        if snap_cb: snap_cb(it, C)
        if p == 0 and rec['viol'] == 0:
            break
        P = SP.points(C)
        deep = np.where(s < gap)[0]
        if not len(deep):
            break
        order = deep[np.argsort(s[deep])]
        # cluster deep samples spatially, deepest first
        clusters = []
        for j in order:
            if any(np.linalg.norm(P[j] - P[c]) < cluster_link for c in clusters):
                continue
            clusters.append(j)
            if len(clusters) >= n_clusters:
                break
        CWw = np.zeros((len(CW0), 3)); CWw[inv] = C
        best = None; rejects = {}
        n_eval = 0
        for ci, j in enumerate(clusters):
            ex = cur['CP'][j] - P[j]; n = np.linalg.norm(ex)
            if n < 1e-9:
                continue
            d0 = ex / n
            dirs = [d0]
            # neighbour exits
            nb = order[np.linalg.norm(P[order] - P[j], axis=1) < 0.02][:40]
            if len(nb):
                ee = cur['CP'][nb] - P[nb]; nn = np.linalg.norm(ee, axis=1); ok = nn > 1e-9
                if ok.any():
                    mdir = (ee[ok] / nn[ok, None]).mean(0)
                    if np.linalg.norm(mdir) > 1e-6:
                        dirs.append(mdir / np.linalg.norm(mdir))
            # small tilts
            a = np.array([1.0, 0, 0]) if abs(d0[0]) < 0.9 else np.array([0, 1.0, 0])
            u = np.cross(d0, a); u /= np.linalg.norm(u); v = np.cross(d0, u)
            for w_ in (u, -u, v, -v):
                t_ = d0 + 0.5 * w_; dirs.append(t_ / np.linalg.norm(t_))
            dist = np.linalg.norm(CWw - P[j], axis=1)
            for R in radii:
                w = smooth_w(dist, R)
                wg = np.zeros(rep.max() + 1); cnt = np.zeros(rep.max() + 1)
                np.add.at(wg, rep, w); np.add.at(cnt, rep, 1)
                w = (wg / np.maximum(cnt, 1))[rep]
                for dv in dirs:
                    for st in steps:
                        Cn = C + (w[:, None] * dv * st)[inv]
                        n_eval += 1
                        ok, why = shape_ok(Cn)
                        if not ok:
                            rejects[why] = rejects.get(why, 0) + 1; continue
                        ev = evaluate(Cn, cur)
                        if ev['depth'] > cur['depth'] + 1e-3:
                            rejects['deeper'] = rejects.get('deeper', 0) + 1; continue
                        if (clear0 & (ev['s'] < -0.003)).sum() > (clear0 & (s < -0.003)).sum():
                            rejects['new_deep'] = rejects.get('new_deep', 0) + 1; continue
                        score = (round(ev['depth'], 3), round(ev['pen'], 1), st)
                        if best is None or score < best[0]:
                            best = (score, Cn, ev, ci, R, st, dv)
        curs = (round(cur['depth'], 3), round(cur['pen'], 1))
        if best is None or (best[0][0], best[0][1]) >= curs:
            if verbose: print('no acceptable improving move; evals', n_eval, 'rejects', rejects, flush=True)
            break
        C = best[1]; cur = best[2]
        if verbose: print('  apply cluster', best[3], 'R', best[4], 'step mm', best[5] * 1000, 'dir', np.round(best[6], 2),
                          'evals', n_eval, 'rejects', rejects, flush=True)
    p = len(overlap_pairs(body, TriMesh(C, TC))[0])
    res = dict(pairs=p, viol=int((cur['s'] < gap - 1e-5).sum()), max_depth_mm=cur['depth'],
               max_move_mm=float(np.linalg.norm(C - C0, axis=1).max() * 1000),
               newly_deep=int((clear0 & (cur['s'] < -0.003)).sum()))
    if verbose: print('FINAL', res, flush=True)
    return C, hist, res
