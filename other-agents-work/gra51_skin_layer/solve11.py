"""GRA-51 solver v12 (file solve11.py): per-triangle shortest clearing translations, realised by a least-squares
vertex field so that the three corners of each active triangle move by (about) the SAME translation.
 * candidates: as v10 (TriSearch), directions consistent with neighbours chosen as in v10
 * vertex targets: minimise sum_t w_t sum_{corners v of t} ||x_v - T_t||^2 + lam * sum_edges ||x_i - x_j||^2
   + eps ||x||^2, solved sparsely. w_t grows with the triangle's clearing distance.
 * optional shell coupling: paired inner/outer vertices (through the ~3-4 mm thickness) share displacement.
 * step: try fractions, keep the candidate that best lowers (pairs + violations), preferring no depth increase.
Cloth only; body and hands fixed.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w
from fastlayer import SkinLayer
from solve2 import Samples
from solve10 import TriSearch
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, eye
from scipy.sparse.linalg import spsolve

def pair_through_shell(CW, TW, maxd=0.008):
    fn = np.cross(CW[TW[:, 1]] - CW[TW[:, 0]], CW[TW[:, 2]] - CW[TW[:, 0]])
    N = np.zeros_like(CW)
    for k in range(3):
        np.add.at(N, TW[:, k], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-15
    tr = cKDTree(CW)
    d, j = tr.query(CW, k=12)
    pair = np.arange(len(CW))
    for a in range(len(CW)):
        na = N[a]
        for kk in range(1, 12):
            b = j[a, kk]; v = CW[b] - CW[a]; dist = np.linalg.norm(v)
            if dist < 1e-9 or dist > maxd:
                continue
            if (v @ na) / dist < -0.7 and N[b] @ na < -0.5:
                pair[a] = b; break
    return pair

def solve11(V, T, cloths, gap, n_edge=3, max_iter=40, lam=1.0, shell_couple=True, fracs=(1.0, 0.7, 0.45, 0.25),
            snap_cb=None, verbose=False, n_dir=48, patience=8, extra_margin=0.002, max_total=0.03,
            depth_tol=0.0003, weight_depth=True, eval_cb=None):
    LB = SkinLayer(V, T)
    body = TriMesh(V, T)
    search = TriSearch(V, T, n_dir=n_dir)
    target_gap = gap + 0.0002
    Cs = {k: np.array(c[0], float).copy() for k, c in cloths.items()}
    C0 = {k: Cs[k].copy() for k in Cs}
    TC = {k: cloths[k][1] for k in Cs}
    info = {}
    for k in Cs:
        inv, CW, TW = weld(Cs[k], TC[k]); nw = len(CW)
        E = adjacency_w(TW)
        emap = {}
        fw = inv[TC[k]]
        for ti, t in enumerate(fw):
            for q in range(3):
                emap.setdefault(tuple(sorted((t[q], t[(q + 1) % 3]))), []).append(ti)
        tadj = [set() for _ in range(len(fw))]
        for e, ts in emap.items():
            for a in ts:
                for b in ts:
                    if a != b: tadj[a].add(b)
        SP = Samples(Cs[k], TC[k], n_edge)
        # map welded vertices to a shell-pair representative
        if shell_couple:
            pr = pair_through_shell(CW, TW)
            # union
            rep = np.arange(nw)
            for a in range(nw):
                b = pr[a]
                ra, rb = rep[a], rep[b]
                if ra != rb:
                    rep[rep == rb] = ra
            # compress
            u, rep = np.unique(rep, return_inverse=True)
        else:
            rep = np.arange(nw)
        info[k] = dict(inv=inv, nw=nw, E=E, fw=fw, tadj=tadj, SP=SP, prev={}, rep=rep, nr=int(rep.max()) + 1)
    def stats(k):
        a, b = overlap_pairs(body, TriMesh(Cs[k], TC[k]))
        P = info[k]['SP'].points(Cs[k])
        s = LB.signed(P, method='rim')[0]
        return len(a), int((s < gap - 1e-5).sum()), float(-s.min() * 1000), b, s
    hist = []
    stall = {k: 0 for k in Cs}; best = {k: None for k in Cs}; done = {k: False for k in Cs}
    for it in range(max_iter):
        h = dict(it=it)
        for k in Cs:
            ci = info[k]
            pr, viol, depth, btri, s = stats(k)
            h[k] = dict(pairs=pr, viol=viol, max_depth_mm=round(depth, 3),
                        max_move_mm=round(float(np.linalg.norm(Cs[k] - C0[k], axis=1).max() * 1000), 3))
            if done[k]:
                continue
            if pr == 0 and viol == 0:
                done[k] = True; continue
            score = pr + viol
            if best[k] is None or score < best[k]:
                best[k] = score; stall[k] = 0
            else:
                stall[k] += 1
                if stall[k] > patience:
                    done[k] = True; continue
            SP = ci['SP']
            bad = s < target_gap
            active = sorted(set(np.unique(btri).tolist()) | set(np.unique(SP.ti[bad]).tolist()))
            cands = {}
            for t in active:
                j = np.where(SP.ti == t)[0]
                extra = [ci['prev'][t]] if t in ci['prev'] else []
                cands[t] = search.candidates(Cs[k][TC[k][t]], SP.bw[j], LB, target_gap, extra)
            choice = {t: min(cands[t], key=lambda c: c[0]) for t in active if cands[t]}
            for sweep in range(4):
                for t in active:
                    if t not in choice:
                        continue
                    nb = [choice[u][1] * choice[u][0] for u in ci['tadj'][t] if u in choice]
                    if not nb:
                        continue
                    ref = np.sum(nb, axis=0); nr = np.linalg.norm(ref)
                    if nr < 1e-12:
                        continue
                    ref /= nr
                    dmin = min(c[0] for c in cands[t])
                    pool = [c for c in cands[t] if c[0] <= dmin + extra_margin]
                    choice[t] = max(pool, key=lambda c: (c[1] @ ref) - 0.03 * (c[0] - dmin) / 0.001)
            for t in choice:
                ci['prev'][t] = choice[t][1]
            # least squares
            rep = ci['rep']; nr = ci['nr']
            rows = []; cols = []; vals = []
            rhs = np.zeros((nr, 3))
            diag = np.zeros(nr)
            for t, (dist, dr) in choice.items():
                w = 1.0 + (dist / 0.002 if weight_depth else 0.0)
                Tt = dr * dist
                for v in ci['fw'][t]:
                    r = rep[v]
                    diag[r] += w
                    rhs[r] += w * Tt
            E = ci['E']
            ea = rep[E[:, 0]]; eb = rep[E[:, 1]]
            m = ea != eb
            ea, eb = ea[m], eb[m]
            # Laplacian
            L = coo_matrix((np.concatenate([np.ones(len(ea)), np.ones(len(ea)), -np.ones(len(ea)), -np.ones(len(ea))]),
                            (np.concatenate([ea, eb, ea, eb]), np.concatenate([ea, eb, eb, ea]))), shape=(nr, nr)).tocsr()
            A = coo_matrix((diag, (np.arange(nr), np.arange(nr))), shape=(nr, nr)).tocsr() + lam * L + 1e-4 * eye(nr)
            X = np.stack([spsolve(A.tocsc(), rhs[:, d]) for d in range(3)], 1)
            xw = X[rep]  # welded
            # evaluate fractions
            base_depth = depth
            trials = []
            for f in fracs:
                Cn = Cs[k] + f * xw[ci['inv']]
                tot = Cn - C0[k]; tl = np.linalg.norm(tot, axis=1); over = tl > max_total
                if over.any():
                    Cn[over] = C0[k][over] + tot[over] * (max_total / tl[over])[:, None]
                a, b = overlap_pairs(body, TriMesh(Cn, TC[k]))
                ss = LB.signed(SP.points(Cn), method='rim')[0]
                p2 = len(a); v2 = int((ss < gap - 1e-5).sum()); d2 = float(-ss.min() * 1000)
                trials.append((f, p2, v2, d2, Cn))
            ok = [t for t in trials if t[3] <= base_depth + depth_tol * 1000]
            pool = ok if ok else trials
            pick = min(pool, key=lambda t: (t[1] + t[2], t[3]))
            Cs[k] = pick[4]
            h[k].update(active_tris=len(active), no_cand=int(sum(1 for t in active if not cands[t])),
                        frac=pick[0], field_max_mm=round(float(np.linalg.norm(xw, axis=1).max() * 1000), 2),
                        trials=[(t[0], t[1], t[2], round(t[3], 2)) for t in trials])
            if eval_cb: eval_cb(it, k, choice, xw)
        hist.append(h)
        if snap_cb: snap_cb(it, Cs)
        if verbose: print(h, flush=True)
        if all(done.values()):
            break
    res = {}
    for k in Cs:
        pr, viol, depth, btri, s = stats(k)
        res[k] = dict(final_pairs=pr, viol=viol, max_depth_mm=depth,
                      max_move_mm=float(np.linalg.norm(Cs[k] - C0[k], axis=1).max() * 1000),
                      moved_verts=int((np.linalg.norm(Cs[k] - C0[k], axis=1) > 1e-6).sum()))
    return Cs, hist, res
