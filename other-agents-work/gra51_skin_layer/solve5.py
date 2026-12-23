"""GRA-51 solver v5: two-sided local contact.

Finding (comp_pairs.py / dbg_hand.py): on the worst frames almost every cloth-body overlap is a HAND
resting on the hip pressing into the clothes from OUTSIDE (Jules jeans 370 pairs: 370 with the hands,
0 with torso/legs; Mara apron idle 578: all with one hand). The earlier solvers only moved cloth and
always pushed it to the 'outside' of the body, so cloth vertices stuck inside a finger were driven
through the finger and out its far side, and the long cloth triangles were dragged into spikes.

v5 moves both sides, locally (only vertices within a few mesh rings of a contact, the 'theta' local
neighbourhood):
  * skin side: body/hand vertices (and edge/interior samples of hand triangles) that are inside a cloth
    solid or closer than the gap are pushed OUT of the cloth along the cloth's outward direction;
  * cloth side: cloth samples inside the body or closer than the gap are pushed OUT of the body, unless
    they sit inside the garment's own volume (then the skin side takes care of it);
  * share: each side gets a fraction of the correction (skin_share), split so the two surfaces end up
    'gap' apart.
Cloth solids are closed, so the sign to a cloth uses the reliable winding number.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld, vertex_normals
from fastgeom import TriMesh, overlap_pairs
from fastsolve import adjacency_w, smooth_welded, outward_dirs
from fastlayer import winding_batch
from solve2 import Samples

class ClosedField:
    """signed distance to a closed mesh (+ outside)."""
    def __init__(self, V, T):
        self.inv, self.VW, self.TW = weld(V, T)
        self.mesh = TriMesh(V, T)
        self.V = V; self.T = T
    def signed(self, Q, band=0.02):
        # winding only for points within 'band' of the surface (farther points are outside)
        d, CP, fi, reg = self.mesh.closest(Q)
        sg = np.ones(len(Q))
        near = np.where(d < band)[0]
        if len(near):
            w = winding_batch(Q[near], self.VW, self.TW)
            sg[near] = np.where(np.abs(w) > 0.5, -1.0, 1.0)
        v = Q - CP; n = np.linalg.norm(v, axis=1)
        dirv = np.where(n[:, None] > 1e-9, v / np.maximum(n, 1e-12)[:, None], 0.0)
        dirv = np.where((sg < 0)[:, None], -dirv, dirv)
        return sg * d, CP, dirv

def distribute(need, dirs, SPinv, nw, step_max):
    """sample demands -> per welded vertex vector: largest-magnitude demand over samples of incident triangles."""
    act = need > 0
    dem = need[:, None] * dirs
    vec = np.zeros((nw, 3))
    idx = np.where(act)[0]
    order = idx[np.argsort(need[idx], kind='stable')]
    for k in range(3):
        vec[SPinv[order, k]] = dem[order]
    ln = np.linalg.norm(vec, axis=1)
    return vec * np.minimum(1.0, step_max / np.maximum(ln, 1e-12))[:, None]

def local_mask(step, E, deg, rings):
    nearv = np.linalg.norm(step, axis=1) > 0
    mk = nearv.astype(float)
    for _ in range(rings):
        mk = smooth_welded(mk, E, deg, 1, 1.0); mk[nearv] = 1.0
    return np.clip(mk * 2, 0, 1)

def solve5(layer, V0, T, cloths, gap, skin_share=1.0, n_edge=2, step_max=0.0004, smooth_iters=2, smooth_lam=0.5,
           max_iter=250, rings=3, tol=2e-5, extra_gap=0.0001, verbose=False, patience=30, cloth_samples=3):
    """cloths: dict name -> (C0, TC). Returns Vnew, {name: Cnew}, hist, res."""
    V = np.array(V0, np.float64).copy()
    Cs = {k: np.array(c[0], np.float64).copy() for k, c in cloths.items()}
    TCs = {k: c[1] for k, c in cloths.items()}
    invB, VW, TW = weld(V0, T)
    nwB = len(VW)
    EB = adjacency_w(TW); degB = np.bincount(EB[:, 0], minlength=nwB).astype(float); degB[degB == 0] = 1
    SPB = Samples(V0, T, n_edge); SPBinv = invB[SPB.vi]
    cinfo = {}
    for k, (C0, TC) in cloths.items():
        inv, CW, TW_ = weld(C0, TC); nw = len(CW)
        E = adjacency_w(TW_); deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
        SP = Samples(C0, TC, cloth_samples)
        cinfo[k] = dict(inv=inv, nw=nw, E=E, deg=deg, SP=SP, SPinv=inv[SP.vi], C0=np.array(C0, np.float64))
    target = gap + extra_gap
    body = TriMesh(V, T)
    hist = []; best = None; stall = 0; it = 0
    def pairs_all(Vx):
        bm = TriMesh(Vx, T)
        return {k: len(overlap_pairs(bm, TriMesh(Cs[k], TCs[k]))[0]) for k in Cs}
    for it in range(max_iter):
        pr = pairs_all(V)
        # skin samples vs cloths
        PB = SPB.points(V)
        skin_need = np.zeros(len(PB)); skin_dir = np.zeros((len(PB), 3))
        n_skin_viol = 0
        cfields = {}
        for k in Cs:
            F = ClosedField(Cs[k], TCs[k]); cfields[k] = F
            s, CP, dv = F.signed(PB)
            viol = s < gap - tol
            n_skin_viol += int(viol.sum())
            nd = np.where(viol, target - s, 0.0) * skin_share
            take = nd > skin_need
            skin_need[take] = nd[take]; skin_dir[take] = dv[take]
        n_cloth_viol = 0; cloth_push = {}
        lb = SkinLayer_signed(layer, V, T)
        for k in Cs:
            ci = cinfo[k]
            P = ci['SP'].points(Cs[k])
            s, CP, fi, N, d = lb.signed(P, method='rim')
            viol = s < gap - tol
            n_cloth_viol += int(viol.sum())
            dirs = outward_dirs(P, s, CP, N, N)
            cloth_push[k] = (np.where(viol, (target - s) * (1.0 - skin_share), 0.0), dirs)
        tot_pairs = sum(pr.values())
        h = dict(it=it, pairs=pr, total_pairs=tot_pairs, skin_viol=n_skin_viol, cloth_viol=n_cloth_viol,
                 max_skin_move_mm=float(np.linalg.norm(V - V0, axis=1).max() * 1000),
                 max_cloth_move_mm=float(max(np.linalg.norm(Cs[k] - cinfo[k]['C0'], axis=1).max() for k in Cs) * 1000))
        hist.append(h)
        if verbose: print(h, flush=True)
        if tot_pairs == 0 and n_skin_viol == 0 and n_cloth_viol == 0:
            break
        score = tot_pairs + n_skin_viol + n_cloth_viol
        if best is None or score < best - 0.5:
            best = score; stall = 0
        else:
            stall += 1
            if stall > patience: break
        # skin step
        if skin_share > 0 and (skin_need > 0).any():
            st = distribute(skin_need, skin_dir, SPBinv, nwB, step_max)
            st = smooth_welded(st, EB, degB, smooth_iters, smooth_lam)
            st = st * local_mask(st, EB, degB, rings)[:, None]
            V = V + st[invB]
        if skin_share < 1.0:
            for k in Cs:
                nd, dirs = cloth_push[k]
                if not (nd > 0).any(): continue
                ci = cinfo[k]
                st = distribute(nd, dirs, ci['SPinv'], ci['nw'], step_max)
                st = smooth_welded(st, ci['E'], ci['deg'], smooth_iters, smooth_lam)
                st = st * local_mask(st, ci['E'], ci['deg'], rings)[:, None]
                Cs[k] = Cs[k] + st[ci['inv']]
    pr = pairs_all(V)
    res = dict(iters=len(hist), final_pairs=pr, final_total_pairs=sum(pr.values()),
               max_skin_move_mm=float(np.linalg.norm(V - V0, axis=1).max() * 1000),
               skin_moved_verts=int((np.linalg.norm(V - V0, axis=1) > 1e-6).sum()),
               max_cloth_move_mm={k: float(np.linalg.norm(Cs[k] - cinfo[k]['C0'], axis=1).max() * 1000) for k in Cs})
    return V, Cs, hist, res

class _LayerAt:
    def __init__(self, layer, V, T):
        from fastlayer import SkinLayer
        self.L = SkinLayer(V, T, delta=layer.delta)
    def signed(self, P, method='rim'):
        return self.L.signed(P, method=method)

def SkinLayer_signed(layer, V, T):
    return _LayerAt(layer, V, T)
