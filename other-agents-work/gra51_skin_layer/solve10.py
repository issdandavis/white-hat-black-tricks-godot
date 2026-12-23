"""GRA-51 solver v10: move cloth by per-triangle SHORTEST clearing translations, chosen consistently.

Findings (dbg_v43/v44, 20:35-20:45):
 * each overlapping cloth triangle has a minimum translation that clears it; hoodie median 5.2 mm, max 14 mm;
   directions differ a lot from the cloth normal and from sample exit directions;
 * adjacent overlapping triangles sometimes have opposite best directions (22 of 86 pairs), but in most cases
   one of them has an alternative clearing direction within 1-3 mm of its minimum that agrees with the neighbour.
v10:
 * for every cloth triangle that overlaps the body or has a sample closer than the gap, search directions on a
   sphere (+ previous choice) for translations that clear the triangle (no intersection, all its samples >= gap);
 * choose among near-shortest candidates the one closest to the neighbours' / previous choice (consistency);
 * vertex target = average of chosen translations of incident active triangles, spread smoothly to neighbours;
 * move a fraction toward the target each iteration (small steps), repeat.
Cloth only; body and hands fixed.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs, tri_tri
from fastsolve import adjacency_w
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.spatial import cKDTree

def sphere(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)

class TriSearch:
    def __init__(self, V, T, n_dir=40, max_dist=0.026, step=0.0005):
        self.V = V; self.T = T
        self.bc = V[T].mean(1)
        self.tree = cKDTree(self.bc)
        self.br = np.linalg.norm(V[T] - self.bc[:, None, :], axis=2).max(1)
        self.brmax = self.br.max()
        self.dirs = sphere(n_dir)
        self.max_dist = max_dist; self.step = step
    def clears(self, P3, cand, SP_pts_bary, L, gap):
        Q = np.broadcast_to(P3, (len(cand), 3, 3))
        B = self.V[self.T[cand]]
        if tri_tri(B, Q).any():
            return False
        if SP_pts_bary is not None:
            pts = np.einsum('mk,kd->md', SP_pts_bary, P3)
            s = L.signed(pts, method='rim')[0]
            if (s < gap).any():
                return False
        return True
    def _hit(self, P, cand):
        """P: (n,3,3) translated triangles. returns bool (n,) any intersection with body cand."""
        n = len(P); nc = len(cand)
        if nc == 0:
            return np.zeros(n, bool)
        B = self.V[self.T[cand]]
        BB = np.broadcast_to(B[None], (n, nc, 3, 3)).reshape(-1, 3, 3)
        QQ = np.broadcast_to(P[:, None], (n, nc, 3, 3)).reshape(-1, 3, 3)
        return tri_tri(BB, QQ).reshape(n, nc).any(1)

    def _gap_ok(self, P, bary, L, gap):
        if bary is None or len(bary) == 0:
            return np.ones(len(P), bool)
        pts = np.einsum('mk,nkj->nmj', bary, P).reshape(-1, 3)
        s = L.signed(pts, method='rim')[0].reshape(len(P), -1)
        return (s >= gap).all(1)

    def candidates(self, tri, bary, L, gap, extra_dirs=()):
        cc = tri.mean(0); rr = np.linalg.norm(tri - cc, axis=1).max()
        cand = np.array(self.tree.query_ball_point(cc, rr + self.brmax + self.max_dist + 0.002), int)
        if len(cand):
            dd = np.linalg.norm(self.bc[cand] - cc, axis=1)
            cand = cand[dd <= rr + self.br[cand] + self.max_dist + 0.002]
        dirs = [np.asarray(d, float) for d in self.dirs] + [np.asarray(d, float) for d in extra_dirs]
        D = np.array([d / max(np.linalg.norm(d), 1e-12) for d in dirs])
        nd = len(D)
        coarse = 0.002
        cs = np.arange(coarse, self.max_dist + 1e-9, coarse)
        P = tri[None, None] + cs[None, :, None, None] * D[:, None, None, :]
        hit = self._hit(P.reshape(-1, 3, 3), cand).reshape(nd, len(cs))
        first = np.full(nd, -1)
        for di in range(nd):
            ks = np.where(~hit[di])[0]
            # find first coarse position that clears intersection and gap, checking gap lazily
            for k in ks:
                if self._gap_ok(P[di, k][None], bary, L, gap)[0]:
                    first[di] = k; break
        res = []
        fine = np.arange(self.step, coarse, self.step)
        for di in range(nd):
            k = first[di]
            if k < 0:
                continue
            base = cs[k] - coarse  # previous coarse (or 0) did not clear
            found = cs[k]
            for f in fine:
                dist = base + f
                if dist <= 0:
                    continue
                Q = tri + D[di] * dist
                if (not self._hit(Q[None], cand)[0]) and self._gap_ok(Q[None], bary, L, gap)[0]:
                    found = dist; break
            res.append((found, D[di]))
        return res

def solve10(V, T, cloths, gap, n_edge=3, max_iter=60, step_frac=0.5, step_max=0.0015, smooth_rings=6, assign='avg', snap_cb=None,
            smooth_lam=0.5, tol_extra=0.0002, verbose=False, n_dir=48, patience=12, extra_margin=0.002,
            max_total=0.03):
    LB = SkinLayer(V, T)
    body = TriMesh(V, T)
    search = TriSearch(V, T, n_dir=n_dir)
    target_gap = gap + tol_extra
    Cs = {k: np.array(c[0], float).copy() for k, c in cloths.items()}
    C0 = {k: Cs[k].copy() for k in Cs}
    TC = {k: cloths[k][1] for k in Cs}
    info = {}
    for k in Cs:
        inv, CW, TW = weld(Cs[k], TC[k]); nw = len(CW)
        E = adjacency_w(TW)
        # triangle adjacency via shared welded edges
        emap = {}
        fw = inv[TC[k]]
        for ti, t in enumerate(fw):
            for q in range(3):
                e = tuple(sorted((t[q], t[(q + 1) % 3])))
                emap.setdefault(e, []).append(ti)
        tadj = [set() for _ in range(len(fw))]
        for e, ts in emap.items():
            for a in ts:
                for b in ts:
                    if a != b: tadj[a].add(b)
        SP = Samples(Cs[k], TC[k], n_edge)
        # barycentric coords of samples grouped by triangle: SP is ordered by bary list, tile triangles
        info[k] = dict(inv=inv, nw=nw, E=E, fw=fw, tadj=tadj, SP=SP, prev={})
    hist = []
    def stats(k):
        a, b = overlap_pairs(body, TriMesh(Cs[k], TC[k]))
        P = info[k]['SP'].points(Cs[k])
        s = LB.signed(P, method='rim')[0]
        return len(a), int((s < gap - 1e-5).sum()), float(-s.min() * 1000), b, s
    done = {k: False for k in Cs}; stall = {k: 0 for k in Cs}; best = {k: None for k in Cs}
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
            P = SP.points(Cs[k])
            bad_samples = s < target_gap
            active = set(np.unique(btri).tolist()) | set(np.unique(SP.ti[bad_samples]).tolist())
            active = sorted(active)
            # barycentric weights per triangle: samples of triangle t
            bary_of = {}
            for t in active:
                j = np.where(SP.ti == t)[0]
                bary_of[t] = SP.bw[j]
            cands = {}
            for t in active:
                tri = Cs[k][TC[k][t]]
                extra = []
                if t in ci['prev']:
                    extra.append(ci['prev'][t])
                cands[t] = search.candidates(tri, bary_of[t], LB, target_gap, extra)
            # choose consistent direction
            choice = {}
            for t in active:
                if not cands[t]:
                    continue
                dmin = min(c[0] for c in cands[t])
                choice[t] = min(cands[t], key=lambda c: c[0])
            for sweep in range(4):
                for t in active:
                    if t not in choice:
                        continue
                    nb = [choice[u][1] * choice[u][0] for u in ci['tadj'][t] if u in choice]
                    if t in ci['prev']:
                        nb.append(ci['prev'][t] * 0.002)
                    if not nb:
                        continue
                    ref = np.sum(nb, axis=0); nr = np.linalg.norm(ref)
                    if nr < 1e-12:
                        continue
                    ref /= nr
                    dmin = min(c[0] for c in cands[t])
                    pool = [c for c in cands[t] if c[0] <= dmin + extra_margin]
                    # prefer alignment with neighbours, then shortness
                    choice[t] = max(pool, key=lambda c: (c[1] @ ref) - 0.3 * (c[0] - dmin) / 0.001 * 0.1)
            for t in choice:
                ci['prev'][t] = choice[t][1]
            # vertex targets
            nw = ci['nw']
            acc = np.zeros((nw, 3)); wsum = np.zeros(nw)
            for t, (dist, dr) in choice.items():
                for v in ci['fw'][t]:
                    acc[v] += dr * dist; wsum[v] += 1
            tgt = np.zeros((nw, 3))
            m = wsum > 0
            tgt[m] = acc[m] / wsum[m, None]
            if assign == 'max':
                # each vertex takes the translation of its incident active triangle with the largest |translation|
                bestmag = np.full(nw, -1.0)
                for t, (dist, dr) in choice.items():
                    for v in ci['fw'][t]:
                        if dist > bestmag[v]:
                            bestmag[v] = dist; tgt[v] = dr * dist
            # smooth spread: averaging with neighbours, keep anchors at active vertices partially
            E = ci['E']; deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
            fixed = m.copy()
            x = tgt.copy()
            for r in range(smooth_rings):
                a2 = np.zeros_like(x); np.add.at(a2, E[:, 0], x[E[:, 1]])
                avg = a2 / deg[:, None]
                x = np.where(fixed[:, None], 0.5 * x + 0.5 * avg, avg)
                # grow fixed? no: anchors are active vertices, neighbours follow by diffusion
            # move fraction
            mv = step_frac * x
            ln = np.linalg.norm(mv, axis=1)
            big = ln > step_max
            mv[big] *= (step_max / ln[big])[:, None]
            Cn = Cs[k] + mv[ci['inv']]
            tot = Cn - C0[k]; tl = np.linalg.norm(tot, axis=1); over = tl > max_total
            if over.any():
                Cn[over] = C0[k][over] + tot[over] * (max_total / tl[over])[:, None]
            Cs[k] = Cn
            h[k]['active_tris'] = len(active); h[k]['no_cand'] = int(sum(1 for t in active if not cands[t]))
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
