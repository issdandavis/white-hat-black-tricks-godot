"""GRA-51 solver v13 (solve12.py): subdivide the cloth near the contacts so it can bend around fingers,
then push cloth vertices that are inside the body (or closer than gap) out along the shortest exit
(to the closest body-surface point), spread smoothly, iterate. Cloth only.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w
from fastlayer import SkinLayer
from solve2 import Samples
from scipy.spatial import cKDTree

def subdivide_local(C, TC, rings_tris, levels):
    """4-split triangles in rings_tris, plus neighbour triangles as needed for conformity (red-green not used:
    non-selected triangles sharing split edges are fan-split so the mesh stays conforming)."""
    C = [np.asarray(p, float) for p in C]
    TC = [tuple(int(x) for x in t) for t in TC]
    sel = set(rings_tris)
    for lv in range(levels):
        # edges to split: edges of selected triangles
        split_edges = set()
        for ti in sel:
            t = TC[ti]
            for q in range(3):
                split_edges.add(tuple(sorted((t[q], t[(q + 1) % 3]))))
        mid = {}
        def mp(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                mid[k] = len(C); C.append((np.asarray(C[a]) + np.asarray(C[b])) / 2)
            return mid[k]
        newT = []; child_sel = set(); parent_of = []
        for ti, t in enumerate(TC):
            a, b, c = t
            e = [tuple(sorted((a, b))) in split_edges, tuple(sorted((b, c))) in split_edges, tuple(sorted((c, a))) in split_edges]
            ns = sum(e)
            start = len(newT)
            if ns == 0:
                newT.append(t)
            elif ns == 3:
                ab, bc, ca = mp(a, b), mp(b, c), mp(c, a)
                newT += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
            else:
                # fan split from the opposite vertex / midpoint: handle 1 or 2 split edges
                # build polygon around triangle with midpoints inserted
                poly = []
                vs = [a, b, c]
                for q in range(3):
                    poly.append(vs[q])
                    if e[q]:
                        poly.append(mp(vs[q], vs[(q + 1) % 3]))
                # triangulate fan from poly[0]
                for q in range(1, len(poly) - 1):
                    newT.append((poly[0], poly[q], poly[q + 1]))
            for k in range(start, len(newT)):
                parent_of.append(ti)
                if ti in sel:
                    child_sel.add(k)
        TC = newT
        # next level: children of selected plus... keep same region
        sel = child_sel
    return np.array(C), np.array(TC, int)

def solve12(V, T, cloths, gap, levels=2, region_radius=0.03, n_edge=2, max_iter=60, step_frac=0.6, step_max=0.002,
            smooth_rings=3, smooth_lam=0.5, snap_cb=None, verbose=False, max_total=0.03, push_samples=True):
    LB = SkinLayer(V, T); body = TriMesh(V, T)
    target = gap + 0.0002
    out = {}; hist_all = {}; res = {}
    Cs = {}
    info = {}
    for k, (C, TC) in cloths.items():
        C = np.asarray(C, float); TC = np.asarray(TC)
        SP = Samples(C, TC, 3)
        s = LB.signed(SP.points(C), method='rim')[0]
        a, b = overlap_pairs(body, TriMesh(C, TC))
        act = set(np.unique(b).tolist()) | set(np.unique(SP.ti[s < target]).tolist())
        # grow region by radius: triangles whose centroid is near active centroids
        cen = C[TC].mean(1)
        tree = cKDTree(cen)
        reg = set(act)
        if act:
            for lst in tree.query_ball_point(cen[sorted(act)], region_radius):
                reg.update(lst)
        C2, T2 = subdivide_local(C, TC, reg, levels)
        Cs[k] = C2; info[k] = dict(TC=T2, C0=C2.copy(), SP=Samples(C2, T2, n_edge))
    hist = []
    for it in range(max_iter + 1):
        h = dict(it=it)
        alldone = True
        for k in Cs:
            ci = info[k]; C = Cs[k]; TC = ci['TC']; SP = ci['SP']
            a, b = overlap_pairs(body, TriMesh(C, TC))
            P = SP.points(C)
            sP, CP, fi, N, dd = LB.signed(P, method='rim')
            viol = sP < gap - 1e-5
            h[k] = dict(pairs=len(a), viol=int(viol.sum()), max_depth_mm=round(float(-sP.min() * 1000), 3),
                        max_move_mm=round(float(np.linalg.norm(C - ci['C0'], axis=1).max() * 1000), 3), tris=len(TC))
            if it == max_iter or (len(a) == 0 and not viol.any()):
                continue
            alldone = False
            # displacement demands on vertices
            need = np.zeros_like(C); wsum = np.zeros(len(C))
            bad = np.where(sP < target)[0]
            # exit vector for sample: to closest point, then outward by target
            if len(bad):
                ex = CP[bad] - P[bad]
                n = np.linalg.norm(ex, axis=1)
                dirv = np.where(n[:, None] > 1e-9, ex / np.maximum(n[:, None], 1e-12), N[bad])
                # if sample is outside but closer than target, move along outward normal
                out_side = sP[bad] >= 0
                dirv[out_side] = N[bad][out_side]
                vec = dirv * (target - sP[bad])[:, None]
                bw = SP.bw[bad]; ti = SP.ti[bad]
                for q in range(3):
                    v = TC[ti, q]; w = bw[:, q] ** 2 + 1e-3
                    np.add.at(need, v, vec * w[:, None]); np.add.at(wsum, v, w)
            # intersecting triangles: push their vertices that are inside, or all vertices along exit of deepest sample
            for t in np.unique(b):
                for v in TC[t]:
                    if wsum[v] == 0:
                        sv, CPv, _, Nv, _ = LB.signed(C[v][None], method='rim')
                        if sv[0] < target:
                            ex = CPv[0] - C[v]; n = np.linalg.norm(ex)
                            dv = ex / n if n > 1e-9 else Nv[0]
                            need[v] += dv * (target - sv[0]); wsum[v] += 1
            x = np.zeros_like(C); m = wsum > 0
            x[m] = need[m] / wsum[m, None]
            # smooth spread over welded adjacency
            inv, CW, TW = weld(C, TC)
            E = adjacency_w(TW); nw = len(CW)
            xw = np.zeros((nw, 3)); xw[inv] = x
            deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
            fixed = np.zeros(nw, bool); fixed[inv[m]] = True
            for r in range(smooth_rings):
                a2 = np.zeros_like(xw); np.add.at(a2, E[:, 0], xw[E[:, 1]])
                avg = a2 / deg[:, None]
                xw = np.where(fixed[:, None], (1 - smooth_lam) * xw + smooth_lam * avg, avg)
            mv = step_frac * xw[inv]
            ln = np.linalg.norm(mv, axis=1); big = ln > step_max
            mv[big] *= (step_max / ln[big])[:, None]
            Cn = C + mv
            tot = Cn - ci['C0']; tl = np.linalg.norm(tot, axis=1); over = tl > max_total
            if over.any():
                Cn[over] = ci['C0'][over] + tot[over] * (max_total / tl[over])[:, None]
            Cs[k] = Cn
        hist.append(h)
        if snap_cb: snap_cb(it, Cs, info)
        if verbose: print(h, flush=True)
        if alldone: break
    for k in Cs:
        res[k] = hist[-1][k]
    return Cs, {k: info[k]['TC'] for k in Cs}, hist, res
