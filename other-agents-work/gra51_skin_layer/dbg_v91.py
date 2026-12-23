"""dbg_v91: for each of the deepest clusters of the current v16 state, try v16's candidates plus
more directions / radii / smaller steps, and record which guard rejects each and what it does to the
cluster's own depth and the global deepest."""
import numpy as np, sys, collections
sys.path.insert(0, '.')
from fastgeom import TriMesh
from fastlayer import SkinLayer
from solve2 import Samples
from solve11 import pair_through_shell
from solve13 import weld_pos, FastSigned, smooth_w
from scipy.spatial import cKDTree

snap = sys.argv[1]
D = np.load('data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
Z = np.load(snap); c = 'Jules_Hoodie'
C0 = Z[c+'_C0'].astype(float); C = Z[c+'_C'].astype(float); TC = Z[c+'_TC']
gap = 0.001; max_total = 0.030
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
    if (np.abs(th[shell_pair] - th_orig[shell_pair]) > 0.0006).any(): return 'thickness'
    el = np.linalg.norm(Cn[E[:, 0]] - Cn[E[:, 1]], axis=1); r = el / np.maximum(el0, 1e-9)
    if (r < 0.6).any() or (r > 1.6).any(): return 'stretch'
    fn = np.cross(Cn[TC[:, 1]] - Cn[TC[:, 0]], Cn[TC[:, 2]] - Cn[TC[:, 0]])
    if (np.einsum('ij,ij->i', fn, fn0) < 0).any(): return 'fold'
    if np.linalg.norm(Cn - C0, axis=1).max() > max_total + 1e-9: return 'cap'
    return ''

cur = evaluate(C); s = cur['s']; P = SP.points(C)
print('state: deepest %.3f pen %.1f max move %.2f' % (cur['depth'], cur['pen'], np.linalg.norm(C - C0, axis=1).max()*1000))
deep = np.where(s < gap)[0]; order = deep[np.argsort(s[deep])]
clusters = []
for j in order:
    if any(np.linalg.norm(P[j] - P[cc]) < 0.012 for cc in clusters): continue
    clusters.append(j)
    if len(clusters) >= 8: break
CWw = np.zeros((len(CW0), 3)); CWw[inv] = C

def fib(n=26):
    i = np.arange(n) + 0.5; phi = np.arccos(1 - 2*i/n); th = np.pi*(1+5**0.5)*i
    return np.c_[np.cos(th)*np.sin(phi), np.sin(th)*np.sin(phi), np.cos(phi)]

for ci, j in enumerate(clusters):
    ex = cur['CP'][j] - P[j]; d0 = ex / np.linalg.norm(ex)
    v16dirs = [d0]
    nb = order[np.linalg.norm(P[order] - P[j], axis=1) < 0.02][:40]
    if len(nb):
        ee = cur['CP'][nb] - P[nb]; nn = np.linalg.norm(ee, axis=1); ok = nn > 1e-9
        if ok.any():
            md = (ee[ok]/nn[ok, None]).mean(0)
            if np.linalg.norm(md) > 1e-6: v16dirs.append(md/np.linalg.norm(md))
    a = np.array([1.0, 0, 0]) if abs(d0[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(d0, a); u /= np.linalg.norm(u); v = np.cross(d0, u)
    for w_ in (u, -u, v, -v):
        t_ = d0 + 0.5*w_; v16dirs.append(t_/np.linalg.norm(t_))
    moved = np.linalg.norm(P[j] - SP.points(C0)[j]) * 1000
    near = np.linalg.norm(P - P[j], axis=1) < 0.012
    print('\n== cluster %d tri %d pos %s depth %.2f (orig %.2f) sample move %.2f mm exit %s; local deepest %.2f' % (
        ci, SP.ti[j], P[j].round(3), -s[j]*1000, -s0[j]*1000, moved, d0.round(2), -s[near].min()*1000))
    dist = np.linalg.norm(CWw - P[j], axis=1)
    res = collections.defaultdict(list)
    for setname, dirs, radii, steps in (
        ('v16', v16dirs, (0.015, 0.025, 0.035), (0.001, 0.0015, 0.002)),
        ('wide', list(fib(26)) + v16dirs, (0.008, 0.015, 0.025, 0.035, 0.05), (0.0005, 0.001, 0.002))):
        cnt = collections.Counter(); bestloc = None; bestglob = None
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
                    loc = -ev['s'][near].min()*1000
                    if ev['depth'] > cur['depth'] + 1e-3: why = 'deeper'
                    elif (clear0 & (ev['s'] < -0.003)).sum() > (clear0 & (s < -0.003)).sum(): why = 'new_deep'
                    else: why = 'ok'
                    cnt[why] += 1
                    rec = (round(loc, 3), round(ev['depth'], 3), round(ev['pen'], 1), why, R, round(st*1000, 1), np.round(dv, 2))
                    if bestloc is None or (why == 'ok', -loc) > (bestloc[3] == 'ok', -bestloc[0]):
                        bestloc = rec
                    if why == 'ok' and (bestglob is None or (rec[1], rec[2]) < (bestglob[1], bestglob[2])):
                        bestglob = rec
        print('  [%s] rejects %s' % (setname, dict(cnt)))
        print('     best for local spot (loc_depth, global_depth, pen, verdict, R, step, dir):', bestloc)
        print('     best acceptable overall:', bestglob)
