"""GRA-51 solve16.py: local refinement near finger contacts + bending relaxation so the cloth wraps the fingers.
Start from ORIGINAL cloth. Body/hands unchanged.
 1. refine (1->4 split, conforming) cloth triangles near contacts, repeated levels times; shell pairing recomputed on refined mesh
 2. iterate: dense samples -> for samples with s < gap, demand (gap - s) along exit direction;
    distribute to triangle vertices by barycentric weights; average; smooth over welded adjacency;
    inner/outer shell move together (pair groups share displacement) to keep thickness
 3. guards: shell thickness change <= 0.6 mm vs refined rest, edge stretch vs rest within [0.6, 1.6],
    no flipped normals vs rest, total move <= cap, no new spots deeper than 3 mm that were originally clear
Saves intermediate states.
"""
import numpy as np, sys, time
sys.path.insert(0, '/workspace/gra51_skin_layer')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos, FastSigned
from solve12 import subdivide_local

def rings(TC, sel, n):
    sel = set(int(x) for x in sel)
    vt = {}
    for ti, t in enumerate(TC):
        for v in t: vt.setdefault(int(v), []).append(ti)
    for _ in range(n):
        add = set()
        for ti in sel:
            for v in TC[ti]: add.update(vt[int(v)])
        sel |= add
    return sel

def solve16(V, T, C, TC, gap=0.001, levels=2, region_rings=2, n_edge=6, max_iter=200, step_max=0.0015,
            smooth_iters=4, smooth_lam=0.5, max_total=0.030, snap_prefix=None, snap_every=10, verbose=True,
            time_budget=4800):
    t_start = time.time()
    L = SkinLayer(V, T); FS = FastSigned(L, V, band=0.08)
    C = np.array(C, float).copy(); TC = np.array(TC, int).copy()
    C_orig = C.copy(); TC_orig = TC.copy()
    SP0 = Samples(C, TC, 3)
    s0tri = FS(SP0.points(C))[0]
    contact = np.unique(SP0.ti[s0tri < gap + 0.002])
    region = rings(TC, contact, region_rings)
    C, TC = subdivide_local(C, TC, region, levels)
    C = np.asarray(C, float); TC = np.asarray(TC, int)
    if verbose: print('refined: verts %d -> %d, tris %d -> %d, contact tris %d region %d' % (len(C_orig), len(C), len(TC_orig), len(TC), len(contact), len(region)), flush=True)
    Crest = C.copy()
    inv, CW0 = weld_pos(Crest)
    TW = inv[TC]
    pair = pair_through_shell(CW0, TW)
    rep = np.arange(len(CW0))
    for a in range(len(CW0)):
        b = pair[a]
        if rep[a] != rep[b]:
            rb = rep[b]; rep[rep == rb] = rep[a]
    pm = pair != np.arange(len(pair))
    th_rest = np.linalg.norm(CW0 - CW0[pair], axis=1)
    shell_pair = pm & (th_rest > 0.0025) & (th_rest < 0.0055)
    Ea = np.concatenate([TW[:, [0, 1]], TW[:, [1, 2]], TW[:, [2, 0]]])
    Ea = np.unique(np.concatenate([Ea, Ea[:, ::-1]]), axis=0)
    deg = np.bincount(Ea[:, 0], minlength=len(CW0)).astype(float); deg[deg == 0] = 1
    SP = Samples(C, TC, n_edge)
    srest = FS(SP.points(Crest))[0]
    clear0 = srest > -0.001
    fn_rest = np.cross(Crest[TC[:, 1]] - Crest[TC[:, 0]], Crest[TC[:, 2]] - Crest[TC[:, 0]])
    E = np.concatenate([TC[:, [0, 1]], TC[:, [1, 2]], TC[:, [2, 0]]])
    el_rest = np.linalg.norm(Crest[E[:, 0]] - Crest[E[:, 1]], axis=1)

    def measure(Cx):
        P = SP.points(Cx)
        s, CP, m = FS(P)
        return s, CP, P
    def stats(Cx, s):
        return dict(depth=round(max(0.0, -s.min()) * 1000, 3), inside=int((s < 0).sum()), deep3=int((s < -0.003).sum()),
                    viol=int((s < gap - 1e-5).sum()), newly_deep=int((clear0 & (s < -0.003)).sum()),
                    max_move=round(float(np.linalg.norm(Cx - Crest, axis=1).max() * 1000), 2))
    def guards(Cn, s_new):
        CWn = np.zeros_like(CW0); CWn[inv] = Cn
        th = np.linalg.norm(CWn - CWn[pair], axis=1)
        if (np.abs(th[shell_pair] - th_rest[shell_pair]) > 0.0006).any(): return 'thickness'
        el = np.linalg.norm(Cn[E[:, 0]] - Cn[E[:, 1]], axis=1); r = el / np.maximum(el_rest, 1e-9)
        if (r < 0.6).any() or (r > 1.6).any(): return 'stretch'
        fn = np.cross(Cn[TC[:, 1]] - Cn[TC[:, 0]], Cn[TC[:, 2]] - Cn[TC[:, 0]])
        if (np.einsum('ij,ij->i', fn, fn_rest) < 0).any(): return 'fold'
        if np.linalg.norm(Cn - Crest, axis=1).max() > max_total + 1e-9: return 'cap'
        if (clear0 & (s_new < -0.003)).sum() > 0: return 'new_deep'
        return ''
    def save(tag):
        if snap_prefix:
            np.savez(f'{snap_prefix}_{tag}.npz', V0=V, V=V, T=T, Jules_Hoodie_C0=C_orig, Jules_Hoodie_origC=C_orig,
                     Jules_Hoodie_C=C, Jules_Hoodie_TC=TC, Jules_Hoodie_Crest=Crest)

    s, CP, P = measure(C)
    if verbose: print('it 0', stats(C, s), flush=True)
    save('it0')
    best = (max(0.0, -s.min()), C.copy())
    stall = 0
    for it in range(1, max_iter + 1):
        if time.time() - t_start > time_budget:
            print('time budget reached', flush=True); break
        viol = np.where(s < gap)[0]
        if not len(viol):
            print('all samples at gap', flush=True); break
        ex = CP[viol] - P[viol]; n = np.linalg.norm(ex, axis=1)
        out = s[viol] >= 0
        ex[out] = -ex[out]
        d = ex / np.maximum(n, 1e-12)[:, None]
        need = np.minimum(gap - s[viol], step_max * 2)
        bw = SP.bw[viol]
        disp = np.zeros_like(C); wsum = np.zeros(len(C))
        for k in range(3):
            np.add.at(disp, SP.vi[viol][:, k], bw[:, k:k+1] * d * need[:, None])
            np.add.at(wsum, SP.vi[viol][:, k], bw[:, k] ** 2)
        vtx = disp / np.maximum(wsum, 1e-9)[:, None]
        DW = np.zeros_like(CW0); DW[inv] = vtx
        for _ in range(smooth_iters):
            avg = np.zeros_like(DW)
            np.add.at(avg, Ea[:, 0], DW[Ea[:, 1]])
            avg /= deg[:, None]
            DW = (1 - smooth_lam) * DW + smooth_lam * avg
        g = np.zeros((rep.max() + 1, 3)); cnt = np.zeros(rep.max() + 1)
        np.add.at(g, rep, DW); np.add.at(cnt, rep, 1)
        DW = (g / np.maximum(cnt, 1)[:, None])[rep]
        ln = np.linalg.norm(DW, axis=1)
        sc = np.minimum(1.0, step_max / np.maximum(ln, 1e-12))
        DW = DW * sc[:, None]
        accepted = False; why = ''
        for frac in (1.0, 0.5, 0.25):
            Cn = C + (DW * frac)[inv]
            sn, CPn, Pn = measure(Cn)
            why = guards(Cn, sn)
            if not why:
                accepted = True; break
        if not accepted:
            print('it %d: no acceptable step, last reject %s' % (it, why), stats(C, s), flush=True)
            stall += 1
            if stall >= 3: break
            step_max *= 0.5
            continue
        C = Cn; s, CP, P = sn, CPn, Pn
        dep = max(0.0, -s.min())
        if dep < best[0] - 1e-6: best = (dep, C.copy())
        if verbose and (it % 5 == 0 or it < 5):
            print('it %d' % it, stats(C, s), 'frac', frac, 'elapsed', round(time.time() - t_start), flush=True)
        if it % snap_every == 0: save('it%d' % it)
    save('final')
    print('FINAL', stats(C, s), 'best depth', round(best[0]*1000, 3), flush=True)
    return C, TC, best[1]
