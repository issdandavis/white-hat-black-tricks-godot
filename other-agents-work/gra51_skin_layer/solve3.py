"""GRA-51 solver v3.

Cloth triangles are long and flat; on curved body parts (hip, crotch, thigh) a triangle can have all
corners outside the skin while its interior cuts several mm into the body. Moving corners out by the
corner deficit does not lift the interior. v3 computes, for sample points on every cloth triangle
(corners, edge points, interior points), the push needed to reach the gap, gives each corner the
LARGEST push demanded by any sample of its neighbouring triangles (instead of an average), applies it
in small steps (<= step_max per iteration), smooths the displacement a little, and repeats.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs
from solve2 import Samples

def max_share(vals, vids, n):
    """vals (m,3), vids (m,) -> per-vertex max over contributions (componentwise not needed: scalar)."""
    out = np.zeros(n)
    np.maximum.at(out, vids, vals)
    return out

def solve3(layer, C0, TC, gap, n_edge=3, step_max=0.0005, relax=1.0, smooth_iters=1, smooth_lam=0.3,
           max_iter=150, spread_rings=2, tol=2e-5, max_total=0.04, body=None, extra_gap=0.00005,
           verbose=False, margin_scale=1.0):
    C = np.array(C0, np.float64).copy()
    SP = Samples(C0, TC, n_edge)
    inv, CW, TW = weld(C0, TC)
    nw = len(CW)
    E = adjacency_w(TW)
    deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
    # welded id per sample corner
    SPinv = inv[SP.vi]
    hist = []
    it = 0
    target = gap + extra_gap
    for it in range(max_iter):
        P = SP.points(C)
        s, CP, fi, N, d = layer.signed(P, method='rim')
        a, b = overlap_pairs(layer.mesh, TriMesh(C, TC))
        bp = len(overlap_pairs(body, TriMesh(C, TC))[0]) if body is not None else None
        viol = s < gap - tol
        hist.append(dict(it=it, n_viol=int(viol.sum()), shell_pairs=len(a), body_pairs=bp,
                         max_pen_mm=float((gap - s[viol]).max() * 1000) if viol.any() else 0.0))
        if verbose: print(hist[-1], flush=True)
        if not viol.any() and len(a) == 0 and bp in (None, 0):
            break
        dirs = outward_dirs(P, s, CP, N * 0 + N, N)
        need = np.where(viol, (target - s) * margin_scale, 0.0)
        # overlap triangles with no violating sample (grazing / numerical): small nudge
        if len(b):
            tri_bad = np.zeros(len(TC), bool); tri_bad[np.unique(b)] = True
            tri_has = np.zeros(len(TC), bool); tri_has[SP.ti[viol]] = True
            nudge = tri_bad[SP.ti] & ~tri_has[SP.ti]
            need[nudge] = np.maximum(need[nudge], 0.1 * step_max)
        act = need > 0
        # demanded displacement vectors per sample
        dem = need[:, None] * dirs
        # corner demand = largest |demand| among samples of triangles incident to the corner; use that vector
        cw = np.zeros(nw); vec = np.zeros((nw, 3))
        for k in range(3):
            ids = SPinv[act, k]
            mag = need[act]
            # take max magnitude
            order = np.argsort(mag)  # ascending so larger overwrite later
            ids_o = ids[order]; mag_o = mag[order]; dem_o = dem[act][order]
            cw[ids_o] = mag_o
            vec[ids_o] = dem_o
        ln = np.linalg.norm(vec, axis=1)
        step = vec * np.minimum(1.0, np.minimum(step_max, relax * ln + 0.05 * step_max) / np.maximum(ln, 1e-12))[:, None]
        sm = smooth_welded(step.copy(), E, deg, smooth_iters, smooth_lam)
        use = np.where((np.linalg.norm(step, axis=1) >= np.linalg.norm(sm, axis=1))[:, None], step, sm)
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
