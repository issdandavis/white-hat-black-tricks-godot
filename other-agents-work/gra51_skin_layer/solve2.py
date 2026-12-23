"""GRA-51 solver v2: rim sign fix (in fastlayer) + long-edge/interior samples + capped total move.

The cloth meshes are closed solids ~3 mm thick with long triangles (edges up to ~10 cm). A long cloth
triangle can have all three corners outside the skin layer while an edge or its interior cuts through the
body, so checking cloth vertices alone misses clipping. v2 also checks edge points and interior points of
every cloth triangle, and shares each sample's push out to the triangle corners.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs

def bary_list(n):
    B = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    for k in range(1, n + 1):
        t = k / (n + 1)
        B += [(1 - t, t, 0), (0, 1 - t, t), (t, 0, 1 - t)]
    for i in range(1, n + 1):
        for j in range(1, n + 1 - i):
            a = i / (n + 1); b = j / (n + 1)
            B.append((a, b, 1 - a - b))
    B.append((1/3, 1/3, 1/3))
    return np.unique(np.round(np.array(B), 6), axis=0)

class Samples:
    def __init__(self, C, TC, n=3):
        self.TC = TC
        Bw = bary_list(n)
        nt = len(TC)
        self.bw = np.repeat(Bw, nt, axis=0)           # (m,3)
        self.ti = np.tile(np.arange(nt), len(Bw))
        self.vi = TC[self.ti]                        # (m,3) vertex ids of sample's triangle
        self.nsp = len(Bw)
    def points(self, C):
        return np.einsum('mk,mkd->md', self.bw, C[self.vi])

def sample_measure(layer, C, TC, SP, gap, body=None):
    P = SP.points(C)
    s, CP, fi, N, d = layer.signed(P, method='rim')
    viol = s < gap - 1e-7
    a, b = overlap_pairs(layer.mesh, TriMesh(C, TC))
    return dict(P=P, s=s, CP=CP, N=N, d=d, viol=viol, pairs=len(a), ctris=np.unique(b),
                n_viol=int(viol.sum()), max_pen=float((gap - s[viol]).max()) if viol.any() else 0.0)

def solve2(layer, C0, TC, gap, n_edge=3, step_max=0.0004, relax=0.8, smooth_iters=2, smooth_lam=0.5,
           max_iter=200, spread_rings=2, tol=1e-6, max_total=0.03, body=None, verbose=False):
    C = np.array(C0, np.float64).copy()
    SP = Samples(C0, TC, n_edge)
    inv, CW, TW = weld(C0, TC)
    nw = len(CW)
    E = adjacency_w(TW)
    deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
    cnt = np.bincount(inv, minlength=nw).astype(float)
    hist = []
    it = 0
    for it in range(max_iter):
        m = sample_measure(layer, C, TC, SP, gap)
        bp = len(overlap_pairs(body, TriMesh(C, TC))[0]) if body is not None else None
        hist.append(dict(it=it, n_viol=m['n_viol'], shell_pairs=m['pairs'], body_pairs=bp, max_pen_mm=m['max_pen'] * 1000))
        if verbose: print(hist[-1], flush=True)
        if m['n_viol'] == 0 and m['pairs'] == 0 and (bp in (None, 0)):
            break
        need = gap - m['s']
        push_s = np.zeros(len(need))
        v = need > tol
        push_s[v] = np.minimum(step_max, relax * need[v] + 0.05 * step_max)
        dirs = outward_dirs(m['P'], m['s'], m['CP'], m['d'], m['N'])
        # overlap triangles whose samples are all outside: nudge their samples out a little
        if len(m['ctris']):
            tri_bad = np.zeros(len(TC), bool); tri_bad[m['ctris']] = True
            tri_has_viol = np.zeros(len(TC), bool); tri_has_viol[SP.ti[v]] = True
            nudge = tri_bad[SP.ti] & ~tri_has_viol[SP.ti] & (m['s'] > 0)
            push_s[nudge] = np.maximum(push_s[nudge], 0.25 * step_max)
        act = push_s > 0
        # distribute each sample push to its triangle corners, weighted by barycentric weight (min share)
        w = np.maximum(SP.bw, 0.25)
        disp_acc = np.zeros((len(C), 3)); wsum = np.zeros(len(C))
        for k in range(3):
            vids = SP.vi[act, k]
            wk = w[act, k]
            np.add.at(disp_acc, vids, (wk * push_s[act])[:, None] * dirs[act])
            np.add.at(wsum, vids, wk)
        disp = np.where(wsum[:, None] > 0, disp_acc / np.maximum(wsum, 1e-12)[:, None], 0)
        # welded
        dw = np.zeros((nw, 3)); np.add.at(dw, inv, disp); dw /= np.maximum(cnt, 1)[:, None]
        sm = smooth_welded(dw.copy(), E, deg, smooth_iters, smooth_lam)
        use = np.where((np.linalg.norm(dw, axis=1) >= np.linalg.norm(sm, axis=1))[:, None], dw, sm)
        nearv = np.zeros(nw, bool); nearv[inv[wsum > 0]] = True
        mk = nearv.astype(float)
        for _ in range(spread_rings):
            mk = smooth_welded(mk, E, deg, 1, 1.0); mk[nearv] = 1.0
        use = use * np.clip(mk * 2, 0, 1)[:, None]
        # cap step
        ln = np.linalg.norm(use, axis=1)
        use = use * np.where(ln > step_max, step_max / np.maximum(ln, 1e-12), 1)[:, None]
        Cn = C + use[inv]
        # cap total displacement from original
        tot = Cn - C0
        tl = np.linalg.norm(tot, axis=1)
        over = tl > max_total
        if over.any():
            Cn[over] = C0[over] + tot[over] * (max_total / tl[over])[:, None]
        C = Cn
    m = sample_measure(layer, C, TC, SP, gap)
    bp = len(overlap_pairs(body, TriMesh(C, TC))[0]) if body is not None else None
    hist.append(dict(it=it + 1, n_viol=m['n_viol'], shell_pairs=m['pairs'], body_pairs=bp, max_pen_mm=m['max_pen'] * 1000))
    mv = np.linalg.norm(C - C0, axis=1)
    res = dict(iters=len(hist) - 1, final_sample_viol=m['n_viol'], final_shell_pairs=m['pairs'], final_body_pairs=bp,
               final_max_pen_mm=m['max_pen'] * 1000, moved_verts=int((mv > 1e-6).sum()), max_move_mm=float(mv.max() * 1000),
               mean_move_moved_mm=float(mv[mv > 1e-6].mean() * 1000) if (mv > 1e-6).any() else 0.0)
    return C, hist, res
