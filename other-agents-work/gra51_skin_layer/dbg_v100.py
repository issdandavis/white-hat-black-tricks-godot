"""dbg_v100: best combined dent (both, 4 mm, R 25) + small cloth moves. Also larger dents 6/8 mm for the cost curve.
Cloth moves: smooth bumps (R 15/25/35 mm) at the remaining deep clusters, along exit and tilted dirs, 1-2 mm."""
import numpy as np, sys, collections
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos, smooth_w
D = np.load('data/jules_anim.npz')
T = D['Jules_Body|tris']
Z = np.load('data/snapcopy_v16_final.npz'); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
B = np.load('data/dbg_v99_both_d4_R25.npz'); Vd = B['V']; V = B['V0']
Ld = SkinLayer(Vd, T)
SP = Samples(C, TC, 6)
s0 = SkinLayer(V, T).signed(SP.points(C0), method='rim')[0]
P = SP.points(C)
sd, CP, fi, N, ddd = Ld.signed(P, method='rim')
print('dented body, cloth v16: deepest %.2f' % (-sd.min()*1000), flush=True)

inv, CW0 = weld_pos(C0)
pair = pair_through_shell(CW0, inv[TC])
rep = np.arange(len(CW0))
for a in range(len(CW0)):
    b = pair[a]
    if rep[a] != rep[b]:
        rb = rep[b]; rep[rep == rb] = rep[a]
pm = pair != np.arange(len(pair))
th_orig = np.linalg.norm(CW0 - CW0[pair], axis=1)
shell_pair = pm & (th_orig > 0.0025) & (th_orig < 0.0055)
fn0 = np.cross(C0[TC[:, 1]] - C0[TC[:, 0]], C0[TC[:, 2]] - C0[TC[:, 0]])
E = np.concatenate([TC[:, [0, 1]], TC[:, [1, 2]], TC[:, [2, 0]]])
el0 = np.linalg.norm(C0[E[:, 0]] - C0[E[:, 1]], axis=1)
clear0 = s0 > -0.001
def shape_why(Cn):
    CWn = np.zeros_like(CW0); CWn[inv] = Cn
    th = np.linalg.norm(CWn - CWn[pair], axis=1)
    if (np.abs(th[shell_pair] - th_orig[shell_pair]) > 0.0006).any(): return 'thickness'
    el = np.linalg.norm(Cn[E[:, 0]] - Cn[E[:, 1]], axis=1); r = el / np.maximum(el0, 1e-9)
    if (r < 0.6).any() or (r > 1.6).any(): return 'stretch'
    fn = np.cross(Cn[TC[:, 1]] - Cn[TC[:, 0]], Cn[TC[:, 2]] - Cn[TC[:, 0]])
    if (np.einsum('ij,ij->i', fn, fn0) < 0).any(): return 'fold'
    if np.linalg.norm(Cn - C0, axis=1).max() > 0.030 + 1e-9: return 'cap'
    return ''
CWw = np.zeros((len(CW0), 3)); CWw[inv] = C
def fib(n=18):
    i = np.arange(n) + 0.5; phi = np.arccos(1 - 2*i/n); th = np.pi*(1+5**0.5)*i
    return list(np.c_[np.cos(th)*np.sin(phi), np.sin(th)*np.sin(phi), np.cos(phi)])

cur_s = sd.copy(); cur_cp = CP.copy(); Cc = C.copy()
cur_depth = -cur_s.min()*1000
base_new = ((cur_s < -0.003) & clear0).sum()
for it in range(6):
    Pc = SP.points(Cc)
    order = np.where(cur_s < -0.002)[0]; order = order[np.argsort(cur_s[order])]
    clusters = []
    for j in order:
        if any(np.linalg.norm(Pc[j]-Pc[k]) < 0.012 for k in clusters): continue
        clusters.append(j)
        if len(clusters) >= 5: break
    best = None; cnt = collections.Counter()
    for j in clusters:
        ex = cur_cp[j]-Pc[j]; ex /= np.linalg.norm(ex)
        dirs = [ex] + fib(18)
        dist = np.linalg.norm(CWw - Pc[j], axis=1)
        for R in (0.015, 0.025, 0.035):
            w = smooth_w(dist, R)
            wg = np.zeros(rep.max()+1); cc = np.zeros(rep.max()+1)
            np.add.at(wg, rep, w); np.add.at(cc, rep, 1)
            w = (wg/np.maximum(cc, 1))[rep]
            for dv in dirs:
                for st in (0.001, 0.002):
                    Cn = Cc + (w[:, None]*np.asarray(dv)*st)[inv]
                    why = shape_why(Cn)
                    if why: cnt[why] += 1; continue
                    Pn = SP.points(Cn)
                    movedv = np.linalg.norm(Cn - Cc, axis=1) > 1e-12
                    ms = movedv[TC].any(1)[SP.ti]
                    sn = cur_s.copy()
                    sn[ms] = Ld.signed(Pn[ms], method='rim')[0]
                    if -sn.min()*1000 > cur_depth + 1e-3: cnt['deeper'] += 1; continue
                    if ((sn < -0.003) & clear0).sum() > base_new: cnt['new_deep'] += 1; continue
                    cnt['ok'] += 1
                    pen = np.maximum(0.001 - sn, 0).sum()
                    key = (round(-sn.min()*1000, 3), round(pen*1000, 1))
                    if best is None or key < best[0]:
                        best = (key, Cn, sn, ms, Pn)
    if best is None:
        print('it %d: no acceptable cloth move' % it, dict(cnt), flush=True); break
    Cc = best[1]
    Pn = SP.points(Cc)
    cur_s, cur_cp = Ld.signed(Pn, method='rim')[:2]
    cur_depth = -cur_s.min()*1000
    print('it %d: cloth move accepted, deepest %.3f, max cloth move from orig %.2f, newly deep %d, verdicts %s' % (
        it, cur_depth, np.linalg.norm(Cc-C0, axis=1).max()*1000, ((cur_s < -0.003) & clear0).sum(), dict(cnt)), flush=True)
np.savez('data/dbg_v100_dent4_cloth.npz', V=Vd, T=T, V0=V, Jules_Hoodie_C0=C0, Jules_Hoodie_C=Cc, Jules_Hoodie_TC=TC)
