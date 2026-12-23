"""dbg_v94: on the v16 final state, for the deepest clusters, which guard rejects cloth-only small moves,
and how much can the global deepest drop in one small step (v16 set vs wider dirs/radii)."""
import numpy as np, sys, collections
sys.path.insert(0, '.')
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos, FastSigned, smooth_w

snap = sys.argv[1]
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load(snap); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
gap = 0.001
L = SkinLayer(V, T); FS = FastSigned(L, V, band=0.08)
inv, CW0 = weld_pos(C0); TW = inv[TC]
pair = pair_through_shell(CW0, TW)
rep = np.arange(len(CW0))
for a in range(len(CW0)):
    b = pair[a]
    if rep[a] != rep[b]:
        rb = rep[b]; rep[rep == rb] = rep[a]
pm = pair != np.arange(len(pair))
th_orig = np.linalg.norm(CW0 - CW0[pair], axis=1)
shell_pair = pm & (th_orig > 0.0025) & (th_orig < 0.0055)
SP = Samples(C, TC, 6)
s0 = FS(SP.points(C0))[0]; clear0 = s0 > -0.001
fn0 = np.cross(C0[TC[:, 1]] - C0[TC[:, 0]], C0[TC[:, 2]] - C0[TC[:, 0]])
E = np.concatenate([TC[:, [0, 1]], TC[:, [1, 2]], TC[:, [2, 0]]])
el0 = np.linalg.norm(C0[E[:, 0]] - C0[E[:, 1]], axis=1)

def evaluate(Cx, base=None):
    P = SP.points(Cx)
    if base is None:
        s, CP, m = FS(P)
    else:
        s = base['s'].copy(); CP = base['CP'].copy()
        movedv = np.linalg.norm(Cx - base['C'], axis=1) > 1e-12
        ms = movedv[TC].any(1)[SP.ti]
        if ms.any():
            ss, cp, mm = FS(P[ms]); s[ms] = ss; CP[ms] = cp
    return dict(depth=max(0.0, -s.min()) * 1000, pen=float(np.maximum(gap - s, 0).sum() * 1000), s=s, CP=CP, C=Cx)

def shape_why(Cn):
    CWn = np.zeros_like(CW0); CWn[inv] = Cn
    th = np.linalg.norm(CWn - CWn[pair], axis=1)
    dth = np.abs(th[shell_pair] - th_orig[shell_pair]).max()*1000
    if dth > 0.6: return 'thickness'
    el = np.linalg.norm(Cn[E[:, 0]] - Cn[E[:, 1]], axis=1); r = el / np.maximum(el0, 1e-9)
    if (r < 0.6).any() or (r > 1.6).any(): return 'stretch'
    fn = np.cross(Cn[TC[:, 1]] - Cn[TC[:, 0]], Cn[TC[:, 2]] - Cn[TC[:, 0]])
    if (np.einsum('ij,ij->i', fn, fn0) < 0).any(): return 'fold'
    if np.linalg.norm(Cn - C0, axis=1).max() > 0.030 + 1e-9: return 'cap'
    return ''

cur = evaluate(C); s = cur['s']; P = SP.points(C)
print('state deepest %.3f pen %.1f maxmove %.2f newly_deep %d' % (cur['depth'], cur['pen'], np.linalg.norm(C-C0, axis=1).max()*1000, (clear0 & (s < -0.003)).sum()))
# shape stats of current state
CWn = np.zeros_like(CW0); CWn[inv] = C
th = np.linalg.norm(CWn - CWn[pair], axis=1)
mv = np.linalg.norm(CWn - CW0, axis=1) > 0.001
print('thickness change on shell pairs, moved: max %.2f mm; thickness now pct' % (np.abs(th[shell_pair & mv] - th_orig[shell_pair & mv]).max()*1000 if (shell_pair & mv).any() else 0), np.round(np.percentile(th[shell_pair]*1000, [0, 5, 50, 95, 100]), 2))
el = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1); rr = el/np.maximum(el0, 1e-9)
print('edge stretch pct', np.round(np.percentile(rr, [0, 1, 50, 99, 100]), 3))

deep = np.where(s < gap)[0]; order = deep[np.argsort(s[deep])]
clusters = []
for j in order:
    if any(np.linalg.norm(P[j] - P[cc]) < 0.012 for cc in clusters): continue
    clusters.append(j)
    if len(clusters) >= 5: break
CWw = np.zeros((len(CW0), 3)); CWw[inv] = C

def fib(n=26):
    i = np.arange(n) + 0.5; phi = np.arccos(1 - 2*i/n); th = np.pi*(1+5**0.5)*i
    return np.c_[np.cos(th)*np.sin(phi), np.sin(th)*np.sin(phi), np.cos(phi)]

for ci, j in enumerate(clusters):
    ex = cur['CP'][j] - P[j]; d0 = ex / np.linalg.norm(ex)
    v16dirs = [d0]
    a = np.array([1.0, 0, 0]) if abs(d0[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(d0, a); u /= np.linalg.norm(u); v = np.cross(d0, u)
    for w_ in (u, -u, v, -v):
        t_ = d0 + 0.5*w_; v16dirs.append(t_/np.linalg.norm(t_))
    near = np.linalg.norm(P - P[j], axis=1) < 0.012
    print('\n== cluster %d tri %d pos %s depth %.2f exit %s' % (ci, SP.ti[j], P[j].round(3), -s[j]*1000, d0.round(2)))
    dist = np.linalg.norm(CWw - P[j], axis=1)
    for setname, dirs, radii, steps in (
        ('v16', v16dirs, (0.015, 0.025, 0.035), (0.001, 0.0015, 0.002)),
        ('wide', list(fib(26)) + v16dirs, (0.008, 0.015, 0.025, 0.035, 0.05), (0.001, 0.002))):
        cnt = collections.Counter(); best = None; bestloc = None
        deeper_by = []
        for R in radii:
            w = smooth_w(dist, R)
            wg = np.zeros(rep.max()+1); cc = np.zeros(rep.max()+1)
            np.add.at(wg, rep, w); np.add.at(cc, rep, 1)
            w = (wg/np.maximum(cc, 1))[rep]
            for dv in dirs:
                dv = np.asarray(dv, float)
                for st in steps:
                    Cn = C + (w[:, None]*dv*st)[inv]
                    why = shape_why(Cn)
                    if why: cnt[why] += 1; continue
                    ev = evaluate(Cn, cur)
                    if ev['depth'] > cur['depth'] + 1e-3:
                        why = 'deeper'
                        k = np.argmin(ev['s'])
                        deeper_by.append((round(ev['depth'], 2), round(np.linalg.norm(P[k] - P[j])*1000, 1)))
                    elif (clear0 & (ev['s'] < -0.003)).sum() > (clear0 & (s < -0.003)).sum(): why = 'new_deep'
                    else: why = 'ok'
                    cnt[why] += 1
                    if why == 'ok' and (best is None or ev['depth'] < best[0]):
                        best = (round(ev['depth'], 3), round(ev['pen'], 1), R, round(st*1000, 1), np.round(dv, 2).tolist())
                    loc = -ev['s'][near].min()*1000
                    if bestloc is None or loc < bestloc[0]:
                        bestloc = (round(loc, 2), round(ev['depth'], 2), why, R, round(st*1000, 1), np.round(dv, 2).tolist())
        print('  [%s] verdicts %s' % (setname, dict(cnt)))
        print('     best acceptable global depth:', best)
        print('     best local-spot depth (loc, global, verdict, R, step, dir):', bestloc)
        if deeper_by:
            db = np.array([x[1] for x in deeper_by])
            print('     "deeper" rejections: distance of the new deepest sample from this cluster centre: median %.1f mm, share within 12 mm %.0f%%' % (np.median(db), 100*(db < 12).mean()))
