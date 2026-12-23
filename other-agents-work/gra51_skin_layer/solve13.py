"""GRA-51 v14 (solve13.py): move the cloth as a smooth surface.
 * displacement field is shared by paired inner/outer shell vertices (thickness preserved ~4 mm)
 * candidate moves are smooth patch shifts: weight = smoothstep of distance to a contact cluster,
   so long triangles tilt/translate together instead of buckling
 * each iteration, for each cluster, try directions x distances; keep the candidate that lowers
   (deepest interior-sample depth, then violations, then pairs), rejecting moves that raise deepest depth
 * depth measured on edge + interior samples (n_edge=3)
Cloth only; body and hands fixed.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastgeom import TriMesh, overlap_pairs
from fastlayer import SkinLayer
from solve2 import Samples
from solve10 import sphere
from solve11 import pair_through_shell
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def weld_pos(C):
    key = np.round(C, 6)
    u, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    CW = np.zeros((len(u), 3)); CW[inv] = C
    return inv, CW

class FastSigned:
    """signed distance to body, exact only for samples that could be within `band` of the body."""
    def __init__(self, L, V, band=0.06):
        self.L = L; self.tree = cKDTree(V); self.band = band
    def __call__(self, P):
        dv = self.tree.query(P)[0]
        m = dv < self.band
        s = dv.copy()  # far points: positive and large
        CP = np.zeros_like(P)
        if m.any():
            ss, cp = self.L.signed(P[m], method='rim')[:2]
            s[m] = ss; CP[m] = cp
        return s, CP, m

def smooth_w(dist, R):
    w = np.clip(1 - dist / R, 0, 1)
    return w * w * (3 - 2 * w)

def solve13(V, T, C, TC, gap=0.001, radii=(0.035, 0.055, 0.08), dists=(0.002, 0.004, 0.007, 0.010, 0.014, 0.018, 0.024, 0.030),
            n_dir=26, max_iter=30, max_total=0.035, n_edge=3, verbose=True, snap_cb=None, cluster_link=0.035,
            depth_tol=0.00005):
    L = SkinLayer(V, T); body = TriMesh(V, T)
    FS = FastSigned(L, V)
    C = np.array(C, float).copy(); C0 = C.copy()
    inv, CW0 = weld_pos(C0)
    TW = inv[TC]
    pair = pair_through_shell(CW0, TW)
    # union pairs into groups
    rep = np.arange(len(CW0))
    for a in range(len(CW0)):
        b = pair[a]
        if rep[a] != rep[b]:
            rb = rep[b]; ra = rep[a]
            rep[rep == rb] = ra
    SP = Samples(C, TC, n_edge)
    target = gap
    hist = []
    state = {}
    def evaluate(Cx, base=None):
        """incremental: only samples on triangles whose vertices moved since `base` are recomputed."""
        p = len(overlap_pairs(body, TriMesh(Cx, TC))[0])
        P = SP.points(Cx)
        if base is None:
            s, CP, m = FS(P)
        else:
            s = base['s'].copy(); CP = base['CP'].copy()
            movedv = np.linalg.norm(Cx - base['C'], axis=1) > 1e-12
            mt = movedv[TC].any(1)
            ms = mt[SP.ti]
            if ms.any():
                ss, cp, mm = FS(P[ms])
                s[ms] = ss; CP[ms] = cp
        depth = max(0.0, -s.min()) * 1000
        viol = int((s < target - 1e-5).sum())
        return dict(pairs=p, viol=viol, depth=depth, s=s, CP=CP, C=Cx)
    cur = evaluate(C)
    for it in range(max_iter):
        mv = float(np.linalg.norm(C - C0, axis=1).max() * 1000)
        rec = dict(it=it, pairs=cur['pairs'], viol=cur['viol'], max_depth_mm=round(cur['depth'], 3), max_move_mm=round(mv, 2))
        hist.append(rec)
        if verbose: print(rec, flush=True)
        if snap_cb: snap_cb(it, C)
        if cur['pairs'] == 0 and cur['viol'] == 0:
            break
        s = cur['s']
        bad = np.where(s < target)[0]
        # cluster seeds: welded vertices of triangles carrying bad samples
        seeds = np.unique(inv[TC[np.unique(SP.ti[bad])].ravel()])
        CWw = np.zeros((len(CW0), 3)); CWw[inv] = C
        pts = CWw[seeds]
        tr = cKDTree(pts)
        prs = list(tr.query_pairs(cluster_link))
        M = coo_matrix((np.ones(len(prs)), ([p[0] for p in prs], [p[1] for p in prs])), shape=(len(seeds), len(seeds)))
        ncl, lab = connected_components(M, directed=False)
        best = None
        for k in range(ncl):
            sd = pts[lab == k]
            dist = cKDTree(sd).query(CWw)[0]
            # candidate directions: exits of this cluster's bad samples + sphere
            P = SP.points(C)
            inb = bad[np.isin(inv[TC[SP.ti[bad]][:, 0]], seeds[lab == k])]
            exits = []
            if len(inb):
                ex = cur['CP'][inb] - P[inb]
                nn = np.linalg.norm(ex, axis=1)
                ok = nn > 1e-9
                exits = list(ex[ok] / nn[ok, None])
                # deepest few
            dirs = list(sphere(n_dir))
            if exits:
                E = np.array(exits)
                # mean exit and a few individual exits of deepest samples
                order = np.argsort(s[inb])
                for q in order[:6]:
                    e = cur['CP'][inb[q]] - P[inb[q]]; n = np.linalg.norm(e)
                    if n > 1e-9: dirs.append(e / n)
                me = E.mean(0)
                if np.linalg.norm(me) > 1e-6: dirs.append(me / np.linalg.norm(me))
            for R in radii:
                w = smooth_w(dist, R)
                # share across shell pairs: average weight within group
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
                        ev = evaluate(Cn, cur)
                        if ev['depth'] > cur['depth'] + depth_tol * 1000:
                            continue
                        score = (round(ev['depth'], 2), ev['viol'] + ev['pairs'], dd)
                        if best is None or score < best[0]:
                            best = (score, Cn, ev, k, R, dd, dv)
        if best is None:
            if verbose: print('no improving smooth patch move', flush=True)
            break
        C = best[1]; cur = best[2]
        if verbose: print('  apply cluster', best[3], 'R', best[4], 'dist mm', best[5] * 1000, 'dir', np.round(best[6], 2), flush=True)
    mv = float(np.linalg.norm(C - C0, axis=1).max() * 1000)
    res = dict(pairs=cur['pairs'], viol=cur['viol'], max_depth_mm=cur['depth'], max_move_mm=mv)
    hist.append(dict(it='final', **res))
    if verbose: print('FINAL', res, flush=True)
    return C, hist, res
