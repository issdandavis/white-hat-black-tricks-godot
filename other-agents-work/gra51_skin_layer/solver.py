"""GRA-51 anti-clip solver: second skin layer (offset shell) + iterative small-step separation.
Runs inside Blender (BVH closest points / overlap), numpy only."""
import numpy as np, sys, json, time
from mathutils.bvhtree import BVHTree
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld, vertex_normals, winding_number, components_of, adjacency

def bvh(P, T):
    return BVHTree.FromPolygons([tuple(v) for v in P], [tuple(t) for t in T], all_triangles=True)

class SkinLayer:
    """Second, very thin skin layer: body duplicated and offset along outward normals by delta."""
    def __init__(self, V, T, delta=0.0002):
        self.V0 = np.asarray(V, np.float64); self.T = np.asarray(T, np.int64)
        self.inv, self.VW, self.TW = weld(self.V0, self.T)
        self.NW = vertex_normals(self.VW, self.TW)
        self.ncomp, self.lab = components_of(len(self.VW), self.TW)
        self.comps = []
        for c in range(self.ncomp):
            Tc = self.TW[self.lab[self.TW[:, 0]] == c]
            if len(Tc) >= 20: self.comps.append(Tc)
        self.set_delta(delta)
    def set_delta(self, delta):
        self.delta = delta
        self.S = self.V0 + delta * self.NW[self.inv]
        self.bvh = bvh(self.S, self.T)
        self.bvh_body = bvh(self.V0, self.T)
    def inside(self, Q, thr=0.5):
        if len(Q) == 0: return np.zeros(0, bool)
        best = np.zeros(len(Q))
        for Tc in self.comps:
            best = np.maximum(best, np.abs(winding_number(Q, self.VW, Tc)))
        return best > thr
    def signed(self, Q, near=0.05):
        """Signed distance to the shell (+ outside, - inside). Near the shell the inside/outside
        decision uses the winding number against the body pieces (robust for open rims)."""
        n = len(Q); s = np.empty(n); CP = np.empty((n, 3)); NN = np.empty((n, 3))
        for i, p in enumerate(Q):
            loc, nrm, fi, dist = self.bvh.find_nearest(tuple(p))
            CP[i] = loc; NN[i] = nrm
            sgn = 1.0 if (p - np.array(loc)).dot(np.array(nrm)) >= 0 else -1.0
            s[i] = sgn * dist
        cand = np.where(np.abs(s) < near)[0]
        if len(cand):
            ins = self.inside(Q[cand])
            d = np.linalg.norm(Q[cand] - CP[cand], axis=1)
            s[cand] = np.where(ins, -d, d)
        return s, CP, NN
    def intersections(self, C, TC):
        ov = self.bvh.overlap(bvh(C, TC))
        return len(ov), sorted(set(b for a, b in ov)), sorted(set(a for a, b in ov))

def adjacency_w(n, TW):
    E = np.vstack([TW[:, [0, 1]], TW[:, [1, 2]], TW[:, [2, 0]]])
    return np.vstack([E, E[:, ::-1]])

def smooth_welded(x, E, iters, lam):
    n = len(x)
    deg = np.bincount(E[:, 0], minlength=n).astype(float); deg[deg == 0] = 1
    for _ in range(iters):
        acc = np.zeros_like(x)
        np.add.at(acc, E[:, 0], x[E[:, 1]])
        x = (1 - lam) * x + lam * (acc / deg.reshape((-1,) + (1,) * (x.ndim - 1)))
    return x

def solve(layer, C0, TC, gap, step_max=0.00025, relax=0.6, smooth_iters=4, smooth_lam=0.5,
          max_iter=400, band=0.03, spread_rings=2):
    """Iterative small-step separation. Each pass:
    - cloth vertices closer to the shell than 'gap' (or inside it) get a small outward push along the
      shell normal, capped at step_max (the 'small magnitude' step);
    - vertices of cloth triangles that cross the shell get at least half a step;
    - the push field is spread over neighbouring cloth vertices (smooth_iters) so the cloth stays smooth;
    - stop when no vertex is closer than gap and no triangle crosses the shell."""
    C = np.array(C0, np.float64).copy()
    inv, CW, TW = weld(C0, TC)
    E = adjacency_w(len(CW), TW); nw = len(CW)
    cnt = np.bincount(inv, minlength=nw).astype(float)
    hist = []
    for it in range(max_iter):
        s, CP, NN = layer.signed(C)
        viol = s < gap - 1e-7
        npair, ctris, btris = layer.intersections(C, TC)
        need = gap - s
        hist.append(dict(it=it, n_viol=int(viol.sum()), tri_pairs=int(npair),
                         max_pen_mm=float(need[viol].max() * 1000) if viol.any() else 0.0))
        if not viol.any() and npair == 0:
            break
        push = np.zeros(len(C))
        push[viol] = np.minimum(step_max, relax * np.maximum(need[viol], 0) + 0.25 * step_max)
        if ctris:
            cv = np.zeros(len(C), bool); cv[TC[ctris].ravel()] = True
            push[cv] = np.maximum(push[cv], 0.5 * step_max)
        disp = push[:, None] * NN
        dw = np.zeros((nw, 3)); np.add.at(dw, inv, disp); dw /= np.maximum(cnt, 1)[:, None]
        sm = smooth_welded(dw, E, smooth_iters, smooth_lam)
        # never smooth away a needed push: keep the larger magnitude
        use = np.where((np.linalg.norm(dw, axis=1) > np.linalg.norm(sm, axis=1))[:, None], dw, sm)
        nearv = np.zeros(nw, bool); nearv[inv[(s < band) | (push > 0)]] = True
        m = nearv.astype(float)
        for _ in range(spread_rings + smooth_iters):
            m = smooth_welded(m, E, 1, 0.5)
            m[nearv] = 1.0
        use[m < 0.02] = 0
        C = C + use[inv]
    s, CP, NN = layer.signed(C)
    npair, ctris, btris = layer.intersections(C, TC)
    mv = np.linalg.norm(C - C0, axis=1)
    res = dict(iters=len(hist) - (1 if hist and hist[-1]['n_viol'] == 0 and hist[-1]['tri_pairs'] == 0 else 0),
               final_tri_pairs=int(npair), final_n_viol=int((s < gap - 1e-6).sum()),
               moved_verts=int((mv > 1e-6).sum()), max_move_mm=float(mv.max() * 1000))
    return C, hist, res

