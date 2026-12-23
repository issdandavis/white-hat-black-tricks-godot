"""GRA-51 small-step anti-clip solver on the fast skin layer (numpy/scipy only)."""
import numpy as np, sys, time
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld
from fastgeom import TriMesh, overlap_pairs
from fastlayer import SkinLayer

def adjacency_w(TW):
    E = np.vstack([TW[:, [0, 1]], TW[:, [1, 2]], TW[:, [2, 0]]])
    return np.vstack([E, E[:, ::-1]])

def smooth_welded(x, E, deg, iters, lam):
    for _ in range(iters):
        acc = np.zeros_like(x)
        np.add.at(acc, E[:, 0], x[E[:, 1]])
        x = (1 - lam) * x + lam * (acc / deg.reshape((-1,) + (1,) * (x.ndim - 1)))
    return x

def outward_dirs(C, s, CP, d, N):
    """Unit direction that moves a cloth point away from the body interior."""
    v = C - CP
    n = np.linalg.norm(v, axis=1)
    dirv = np.where(n[:, None] > 1e-9, v / np.maximum(n, 1e-12)[:, None], N)
    dirv = np.where((s < 0)[:, None], -dirv, dirv)
    # if the closest-point direction disagrees with the pseudonormal (rim), trust the pseudonormal side
    flip = np.einsum('ij,ij->i', dirv, N) < 0
    dirv[flip] = N[flip]
    return dirv

def measure(layer, C, TC, gap):
    s, CP, fi, N, d = layer.signed(C)
    MC = TriMesh(C, TC)
    a, b = overlap_pairs(layer.mesh, MC)
    viol = s < gap - 1e-7
    return dict(s=s, CP=CP, N=N, d=d, pairs=len(a), ctris=np.unique(b), n_viol=int(viol.sum()),
                max_pen=float((gap - s[viol]).max()) if viol.any() else 0.0,
                sum_pen=float((gap - s[viol]).sum()) if viol.any() else 0.0,
                n_inside=int((s < 0).sum()), min_s=float(s.min()))

def solve(layer, C0, TC, gap, step_max=0.00025, relax=0.6, smooth_iters=3, smooth_lam=0.5,
          max_iter=300, spread_rings=3, tol=1e-6, verbose=False):
    C = np.array(C0, np.float64).copy()
    inv, CW, TW = weld(C0, TC)
    nw = len(CW)
    E = adjacency_w(TW)
    deg = np.bincount(E[:, 0], minlength=nw).astype(float); deg[deg == 0] = 1
    cnt = np.bincount(inv, minlength=nw).astype(float)
    hist = []
    it = 0
    for it in range(max_iter):
        m = measure(layer, C, TC, gap)
        hist.append(dict(it=it, n_viol=m['n_viol'], tri_pairs=m['pairs'], max_pen_mm=m['max_pen'] * 1000,
                         sum_pen_mm=m['sum_pen'] * 1000, n_inside=m['n_inside']))
        if m['n_viol'] == 0 and m['pairs'] == 0:
            break
        s = m['s']
        need = gap - s
        viol = need > tol
        push = np.zeros(len(C))
        push[viol] = np.minimum(step_max, relax * need[viol] + 0.1 * step_max)
        if len(m['ctris']):
            cv = np.unique(TC[m['ctris']].ravel())
            push[cv] = np.maximum(push[cv], 0.5 * step_max)
        dirv = outward_dirs(C, s, m['CP'], m['d'], m['N'])
        disp = push[:, None] * dirv
        dw = np.zeros((nw, 3)); np.add.at(dw, inv, disp); dw /= np.maximum(cnt, 1)[:, None]
        sm = smooth_welded(dw, E, deg, smooth_iters, smooth_lam)
        use = np.where((np.linalg.norm(dw, axis=1) >= np.linalg.norm(sm, axis=1))[:, None], dw, sm)
        # limit spread to a neighbourhood of the contact zone
        nearv = np.zeros(nw, bool); nearv[inv[push > 0]] = True
        mk = nearv.astype(float)
        for _ in range(spread_rings):
            mk = smooth_welded(mk, E, deg, 1, 1.0)
            mk[nearv] = 1.0
        use = use * np.clip(mk * 2, 0, 1)[:, None]
        C = C + use[inv]
        if verbose:
            print(hist[-1], flush=True)
    mf = measure(layer, C, TC, gap)
    hist.append(dict(it=it + (0 if (mf['n_viol'] == 0 and mf['pairs'] == 0) else 1), n_viol=mf['n_viol'], tri_pairs=mf['pairs'],
                     max_pen_mm=mf['max_pen'] * 1000, sum_pen_mm=mf['sum_pen'] * 1000, n_inside=mf['n_inside']))
    mv = np.linalg.norm(C - C0, axis=1)
    res = dict(iters=len(hist) - 1, final_tri_pairs=mf['pairs'], final_n_viol=mf['n_viol'],
               final_max_pen_mm=mf['max_pen'] * 1000, moved_verts=int((mv > 1e-6).sum()),
               max_move_mm=float(mv.max() * 1000), mean_move_moved_mm=float(mv[mv > 1e-6].mean() * 1000) if (mv > 1e-6).any() else 0.0)
    return C, hist, res
