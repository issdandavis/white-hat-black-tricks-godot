"""GRA-51 v15 (solve14.py): faster smooth-surface patch solver.
Changes vs solve13:
 * depth measured with dense interior samples (n_edge=6); signed distance cached and recomputed only for
   samples on triangles that moved;
 * score = (deepest depth, sum of penetration of samples deeper than the gap, move size), so a move that
   leaves the deepest spot untouched but pushes other cloth in is not preferred;
 * fewer candidates: 14 sphere directions + exits of the deepest samples + +-axis, 2 radii, distances up to 20 mm;
 * move cap 30 mm.
Smooth patch weights, inner/outer shell pairing kept (thickness preserved). Cloth only.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastgeom import TriMesh, overlap_pairs
from fastlayer import SkinLayer
from solve2 import Samples
from solve10 import sphere
from solve11 import pair_through_shell
from solve13 import weld_pos, FastSigned, smooth_w
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def solve14(V, T, C, TC, gap=0.001, radii=(0.04, 0.065), dists=(0.002, 0.004, 0.006, 0.009, 0.012, 0.016, 0.020),
            n_dir=14, max_iter=30, max_total=0.030, n_edge=6, verbose=True, snap_cb=None, cluster_link=0.035):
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
    SP = Samples(C, TC, n_edge)
    def evaluate(Cx, base=None):
        p = len(overlap_pairs(body, TriMesh(Cx, TC))[0])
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
        viol = int((s < gap - 1e-5).sum())
        pen = float(np.maximum(gap - s, 0).sum() * 1000)
        return dict(pairs=p, viol=viol, depth=depth, pen=pen, s=s, CP=CP, C=Cx)
    cur = evaluate(C)
    hist = []
    for it in range(max_iter):
        mv = float(np.linalg.norm(C - C0, axis=1).max() * 1000)
        rec = dict(it=it, pairs=cur['pairs'], viol=cur['viol'], max_depth_mm=round(cur['depth'], 3),
                   pen_mm=round(cur['pen'], 1), max_move_mm=round(mv, 2))
        hist.append(rec)
        if verbose: print(rec, flush=True)
        if snap_cb: snap_cb(it, C)
        if cur['pairs'] == 0 and cur['viol'] == 0:
            break
        s = cur['s']
        bad = np.where(s < gap)[0]
        seeds = np.unique(inv[TC[np.unique(SP.ti[bad])].ravel()])
        CWw = np.zeros((len(CW0), 3)); CWw[inv] = C
        pts = CWw[seeds]
        prs = list(cKDTree(pts).query_pairs(cluster_link))
        M = coo_matrix((np.ones(len(prs)), ([p[0] for p in prs], [p[1] for p in prs])), shape=(len(seeds), len(seeds)))
        ncl, lab = connected_components(M, directed=False)
        P = SP.points(C)
        best = None
        n_eval = 0
        for k in range(ncl):
            sd = pts[lab == k]
            dist = cKDTree(sd).query(CWw)[0]
            inb = bad[np.isin(inv[TC[SP.ti[bad]][:, 0]], seeds[lab == k])]
            dirs = list(sphere(n_dir)) + [np.array(a, float) for a in ([1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1])]
            if len(inb):
                order = np.argsort(s[inb])
                for q in order[:4]:
                    e = cur['CP'][inb[q]] - P[inb[q]]; n = np.linalg.norm(e)
                    if n > 1e-9: dirs.append(e / n)
            for R in radii:
                w = smooth_w(dist, R)
                wg = np.zeros(rep.max() + 1); cnt = np.zeros(rep.max() + 1)
                np.add.at(wg, rep, w); np.add.at(cnt, rep, 1)
                w = (wg / np.maximum(cnt, 1))[rep]
                for dv in dirs:
                    dv = np.asarray(dv, float); dv = dv / max(np.linalg.norm(dv), 1e-12)
                    for dd in dists:
                        Cn = C + (w[:, None] * dv * dd)[inv]
                        tot = Cn - C0; tl = np.linalg.norm(tot, axis=1); over = tl > max_total
                        if over.any():
                            Cn[over] = C0[over] + tot[over] * (max_total / tl[over])[:, None]
                        ev = evaluate(Cn, cur); n_eval += 1
                        move = float(np.linalg.norm(Cn - C0, axis=1).max() * 1000)
                        score = (round(ev['depth'], 2), round(ev['pen'], 0), move)
                        if best is None or score < best[0]:
                            best = (score, Cn, ev, k, R, dd, dv)
        curs = (round(cur['depth'], 2), round(cur['pen'], 0))
        if best is None or (best[0][0], best[0][1]) >= curs:
            if verbose: print('no improving smooth patch move; evals', n_eval, flush=True)
            break
        C = best[1]; cur = best[2]
        if verbose: print('  apply cluster', best[3], 'R', best[4], 'dist mm', best[5] * 1000, 'dir', np.round(best[6], 2), 'evals', n_eval, flush=True)
    mv = float(np.linalg.norm(C - C0, axis=1).max() * 1000)
    res = dict(pairs=cur['pairs'], viol=cur['viol'], max_depth_mm=cur['depth'], max_move_mm=mv)
    if verbose: print('FINAL', res, flush=True)
    return C, hist, res
