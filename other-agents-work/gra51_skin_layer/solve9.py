"""GRA-51 solver v9: cloth-only, local, constraint-projection (Gauss-Seidel) solve.

Why v8 stalled (dbg_v21/v22, 19:30): the deepest hoodie sample improved 0.40 mm on the 'good' steps but
was pushed back 0.33 mm on every other step. Cloth triangles are long (edges 20-60 mm) and span across a
finger, so samples on ONE triangle want nearly opposite exits (tri 2234: interior sample -11.2 mm, exit
[-0.45,-0.88,-0.14]; its corner -10.2 mm, exit [0.7,0.63,-0.34], dot -0.82). v8 gave the whole triangle the
direction of its single largest-need sample and gave each corner the largest incident demand, so whenever
the corner sample became the deeper one the direction flipped and the interior went back in.

v9: every violating cloth sample (corner/edge/interior) is its own constraint
      sum_k b_k * x_{v_k} . d  >=  need        (b = barycentric weights, d = body outward/exit dir)
and constraints are projected one by one (deepest first), distributing the correction to the triangle's
corners in proportion to b_k^2. Samples at different places on a long triangle can then move its corners
differently (the triangle may tilt/bend locally) instead of fighting over one translation.
Only cloth moves; body and hands stay fixed. Only the contact neighbourhood (samples closer than
'band' to the body, plus a few adjacency rings) is involved.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs
from fastlayer import SkinLayer
from solve2 import Samples

def project(x, act, B, VI, D, need, step_max, sweeps, omega=1.0):
    bw2 = (B[act] ** 2).sum(1)
    idx = np.where(act)[0]
    idx = idx[np.argsort(-need[idx], kind='stable')]
    for sw in range(sweeps):
        for i in idx:
            b = B[i]; v = VI[i]; d = D[i]
            cur = sum(b[k] * (x[v[k]] @ d) for k in range(3))
            viol = need[i] - cur
            if viol <= 0:
                continue
            den = (b ** 2).sum()
            for k in range(3):
                if b[k] > 0:
                    x[v[k]] += omega * viol * b[k] / den * d
        ln = np.linalg.norm(x, axis=1)
        big = ln > step_max
        if big.any():
            x[big] *= (step_max / ln[big])[:, None]
    return x

def solve9(V, T, cloths, gap, n_edge=3, step_max=0.0004, sweeps=6, smooth_iters=1, smooth_lam=0.3,
           max_iter=300, tol=1e-5, extra_gap=0.0001, verbose=False, patience=40, delta=0.0002,
           max_total=0.04, band=0.03, rings=3, rest_pull=0.0, snap_cb=None):
    Cs = {k: np.array(c[0], np.float64).copy() for k, c in cloths.items()}
    C0s = {k: Cs[k].copy() for k in Cs}
    TCs = {k: c[1] for k, c in cloths.items()}
    LB = SkinLayer(V, T, delta=delta)
    info = {}
    for k in Cs:
        inv, CW, TW = weld(Cs[k], TCs[k]); nw = len(CW)
        E = adjacency_w(TW); deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
        SP = Samples(Cs[k], TCs[k], n_edge)
        info[k] = dict(inv=inv, nw=nw, E=E, deg=deg, SP=SP, VI=inv[SP.vi], B=SP.bw)
    target = gap + extra_gap
    hist = []; best = {k: None for k in Cs}; stall = {k: 0 for k in Cs}; done = {k: False for k in Cs}
    body = TriMesh(V, T)
    def pairs(k):
        return len(overlap_pairs(body, TriMesh(Cs[k], TCs[k]))[0])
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
            # local neighbourhood (theta section): samples within 'band' of body, grown by rings on the cloth
            near = s < band
            od = np.zeros_like(P)
            if near.any():
                od[near] = outward_dirs(P[near], s[near], CP[near], N[near], N[near])
            need = np.where(viol, np.minimum(target - s, step_max * 2.0), 0.0)
            x = np.zeros((ci['nw'], 3))
            project(x, viol, ci['B'], ci['VI'], od, need, step_max, sweeps)
            if smooth_iters:
                xs = smooth_welded(x.copy(), ci['E'], ci['deg'], smooth_iters, smooth_lam)
                # smoothing may spread the motion but must not undo constraints: re-project after
                project(xs, viol, ci['B'], ci['VI'], od, need, step_max * 1.5, max(2, sweeps // 2))
                x = xs
            Cn = Cs[k] + x[ci['inv']]
            tot = Cn - C0s[k]; tl = np.linalg.norm(tot, axis=1); over = tl > max_total
            if over.any():
                Cn[over] = C0s[k][over] + tot[over] * (max_total / tl[over])[:, None]
            Cs[k] = Cn
        hist.append(h)
        if verbose: print(h, flush=True)
        if snap_cb: snap_cb(it, Cs)
        if all(done.values()):
            break
    res = {k: dict(final_pairs=pairs(k), max_move_mm=float(np.linalg.norm(Cs[k] - C0s[k], axis=1).max() * 1000),
                   moved_verts=int((np.linalg.norm(Cs[k] - C0s[k], axis=1) > 1e-6).sum())) for k in Cs}
    return Cs, hist, res
