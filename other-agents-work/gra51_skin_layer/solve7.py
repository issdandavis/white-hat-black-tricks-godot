"""GRA-51 solver v7: two-sided, sample-based, local contact solve.

Findings so far:
 * worst-frame overlaps are mostly hands on hips pressing into clothes from outside;
 * v5/v6 moved hand vertices out of the cloth solid, but afterwards every corner of the still-
   overlapping hand triangles was outside the cloth while edge midpoints / centroids were up to
   ~2 mm inside: the ~5 mm hand triangles chord through the ~3 mm cloth shell. Vertex-only tests miss it.

v7:
 * skin side: sample points on body triangles (corners, edge points, interior). A sample that is inside a
   cloth solid or closer than the gap asks for a displacement (gap - s) along the direction that
   increases its signed distance to the cloth. The request is applied to all three corners of its
   triangle; a corner takes the largest request among its incident triangles. Only body triangles within
   'band' of a cloth are sampled (local contact neighbourhood).
 * cloth side: optional share; cloth samples that are inside the body / closer than gap move along the
   body outward direction, but only where that direction points OUT of the garment (cloth pressed from
   inside). Where the body (a hand) presses from outside, the cloth must not be pushed outward.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs
from solve2 import Samples
from solve5 import ClosedField
from dbg_sides import outer_faces

def tri_translate_steps(need, dirs, SPti, SPinv, ntri, nw, step_max):
    act = need > 0
    if not act.any():
        return np.zeros((nw, 3))
    dem = need[:, None] * dirs
    tri_need = np.zeros(ntri); np.maximum.at(tri_need, SPti[act], need[act])
    tri_vec = np.zeros((ntri, 3))
    idx = np.where(act)[0]
    order = idx[np.argsort(need[idx], kind='stable')]
    tri_vec[SPti[order]] = dem[order]
    vec = np.zeros((nw, 3))
    tb = np.where(tri_need > 0)[0]
    ot = tb[np.argsort(tri_need[tb], kind='stable')]
    # FIXED 18:10: gather all (corner, triangle) demands, then assign each corner the demand with the
    # largest magnitude. The old per-corner-slot loop let a later slot overwrite a corner with a
    # SMALLER demand from a neighbouring triangle, often one pointing the opposite way (thin shell:
    # front wall vs back wall), so corners of one triangle moved in opposite directions.
    ids = np.concatenate([SPinv[ot, k] for k in range(3)])
    mags = np.tile(tri_need[ot], 3)
    vecs = np.tile(tri_vec[ot], (3, 1))
    o2 = np.argsort(mags, kind='stable')
    vec[ids[o2]] = vecs[o2]
    ln = np.linalg.norm(vec, axis=1)
    return vec * np.minimum(1.0, step_max / np.maximum(ln, 1e-12))[:, None]

def solve7(layer_delta, V0, T, cloths, gap, skin_share=1.0, n_edge_body=2, n_edge_cloth=3,
           step_max=0.0003, smooth_iters=1, smooth_lam=0.3, max_iter=200, band=0.012, tol=1e-5,
           extra_gap=0.0001, verbose=False, patience=25, rings=2):
    from fastlayer import SkinLayer
    V = np.array(V0, np.float64).copy()
    Cs = {k: np.array(c[0], np.float64).copy() for k, c in cloths.items()}
    TCs = {k: c[1] for k, c in cloths.items()}
    invB, VW, TW = weld(V0, T); nwB = len(VW)
    EB = adjacency_w(TW); degB = np.bincount(EB[:, 0], minlength=nwB).astype(float); degB[degB == 0] = 1
    target = gap + extra_gap
    # body triangles near any cloth (local neighbourhood), from the initial pose
    near_tri = np.zeros(len(T), bool)
    for k in Cs:
        F = ClosedField(Cs[k], TCs[k])
        d = F.mesh.closest(V[T].mean(1))[0]
        near_tri |= d < band + 0.03
    TB = T[near_tri]
    SPB = Samples(V0, TB, n_edge_body); SPBinv = invB[SPB.vi]
    cinfo = {}
    for k in Cs:
        C0, TC = cloths[k]
        inv, CW, TWw = weld(C0, TC); nw = len(CW)
        E = adjacency_w(TWw); deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
        SP = Samples(C0, TC, n_edge_cloth)
        cinfo[k] = dict(inv=inv, nw=nw, E=E, deg=deg, SP=SP, SPinv=inv[SP.vi], C0=np.array(C0, float))
    hist = []; best = None; stall = 0; it = 0
    def pairs_all(Vx):
        bm = TriMesh(Vx, T)
        return {k: len(overlap_pairs(bm, TriMesh(Cs[k], TCs[k]))[0]) for k in Cs}
    for it in range(max_iter):
        pr = pairs_all(V)
        PB = SPB.points(V)
        need = np.zeros(len(PB)); dirs = np.zeros((len(PB), 3))
        nviol_s = 0; min_s = np.inf
        for k in Cs:
            F = ClosedField(Cs[k], TCs[k])
            s, CP, dv = F.signed(PB)
            viol = s < gap - tol
            nviol_s += int(viol.sum())
            nd = np.where(viol, target - s, 0.0) * skin_share
            take = nd > need
            need[take] = nd[take]; dirs[take] = dv[take]
            min_s = min(min_s, float(s.min()))
        nviol_c = 0
        cloth_req = {}
        if skin_share < 1.0:
            LB = SkinLayer(V, T, delta=layer_delta)
            for k in Cs:
                ci = cinfo[k]
                P = ci['SP'].points(Cs[k])
                s, CP, fi, N, d = LB.signed(P, method='rim')
                viol = s < gap - tol
                nviol_c += int(viol.sum())
                od = outward_dirs(P, s, CP, N, N)
                cloth_req[k] = (np.where(viol, (target - s) * (1 - skin_share), 0.0), od)
        tot = sum(pr.values())
        mvB = np.linalg.norm(V - V0, axis=1)
        h = dict(it=it, pairs=pr, total_pairs=tot, skin_sample_viol=nviol_s, cloth_sample_viol=nviol_c,
                 min_skin_sample_s_mm=round(min_s * 1000, 3), max_skin_move_mm=round(float(mvB.max() * 1000), 3),
                 max_cloth_move_mm=round(float(max(np.linalg.norm(Cs[k] - cinfo[k]['C0'], axis=1).max() for k in Cs) * 1000), 3))
        hist.append(h)
        if verbose: print(h, flush=True)
        if tot == 0 and nviol_s == 0 and nviol_c == 0:
            break
        score = tot * 1.0 + nviol_s + nviol_c
        if best is None or score < best - 0.5:
            best = score; stall = 0
        else:
            stall += 1
            if stall > patience: break
        if skin_share > 0:
            st = tri_translate_steps(need, dirs, SPB.ti, SPBinv, len(TB), nwB, step_max)
            if smooth_iters:
                sm = smooth_welded(st.copy(), EB, degB, smooth_iters, smooth_lam)
                st = np.where((np.linalg.norm(sm, axis=1) >= np.linalg.norm(st, axis=1))[:, None], sm, st)
            V = V + st[invB]
        if skin_share < 1.0:
            for k in Cs:
                nd, od = cloth_req[k]
                ci = cinfo[k]
                st = tri_translate_steps(nd, od, ci['SP'].ti, ci['SPinv'], len(TCs[k]), ci['nw'], step_max)
                Cs[k] = Cs[k] + st[ci['inv']]
    pr = pairs_all(V)
    mvB = np.linalg.norm(V - V0, axis=1)
    res = dict(iters=len(hist), final_pairs=pr, final_total_pairs=sum(pr.values()),
               max_skin_move_mm=float(mvB.max() * 1000), skin_moved_verts=int((mvB > 1e-6).sum()),
               max_cloth_move_mm={k: float(np.linalg.norm(Cs[k] - cinfo[k]['C0'], axis=1).max() * 1000) for k in Cs},
               body_tris_in_neighbourhood=int(near_tri.sum()))
    return V, Cs, hist, res
