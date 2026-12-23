"""dbg_v92: geometry of the deepest v16 spots: which body parts are near, clearance on both sides,
and whether paired (simultaneous) small bumps on the tied deepest clusters lower the global deepest."""
import numpy as np, sys, itertools
sys.path.insert(0, '.')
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
    if (np.abs(th[shell_pair] - th_orig[shell_pair]) > 0.0006).any(): return 'thickness'
    el = np.linalg.norm(Cn[E[:, 0]] - Cn[E[:, 1]], axis=1); r = el / np.maximum(el0, 1e-9)
    if (r < 0.6).any() or (r > 1.6).any(): return 'stretch'
    fn = np.cross(Cn[TC[:, 1]] - Cn[TC[:, 0]], Cn[TC[:, 2]] - Cn[TC[:, 0]])
    if (np.einsum('ij,ij->i', fn, fn0) < 0).any(): return 'fold'
    if np.linalg.norm(Cn - C0, axis=1).max() > 0.030 + 1e-9: return 'cap'
    return ''

cur = evaluate(C); s = cur['s']; P = SP.points(C)
print('state deepest %.3f pen %.1f' % (cur['depth'], cur['pen']))
# body components
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
n = len(V)
rows = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); cols = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
nc, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
print('body comps', [(int(k), int((lab == k).sum()), V[lab == k].mean(0).round(3).tolist(), (V[lab == k].max(0)-V[lab == k].min(0)).round(3).tolist()) for k in range(nc) if (lab == k).sum() > 20])
vt = cKDTree(V)
deep = np.where(s < -0.0085)[0]
seen = []
for j in deep[np.argsort(s[deep])]:
    if any(np.linalg.norm(P[j] - q) < 0.006 for q in seen): continue
    seen.append(P[j])
    ex = cur['CP'][j] - P[j]; ex /= np.linalg.norm(ex)
    # distinct body vertices within 25 mm, grouped by component, and distance along +/- exit
    idx = vt.query_ball_point(P[j], 0.025)
    comps = collections = {}
    for k in idx:
        comps.setdefault(int(lab[k]), []).append(k)
    info = []
    for k, ks in comps.items():
        ks = np.array(ks); dd = np.linalg.norm(V[ks] - P[j], axis=1)
        info.append((k, len(ks), round(dd.min()*1000, 1)))
    # ray-ish: nearest body vertex in front (along exit) and behind (-exit)
    idx2 = np.array(vt.query_ball_point(P[j], 0.04))
    front = back = None
    if len(idx2):
        rel = V[idx2] - P[j]; proj = rel @ ex; perp = np.linalg.norm(rel - proj[:, None]*ex, axis=1)
        tube = perp < 0.006
        f = proj[tube & (proj > 0)]; b = -proj[tube & (proj < 0)]
        front = round(f.min()*1000, 1) if len(f) else None
        back = round(b.min()*1000, 1) if len(b) else None
    print('deep %.2f tri %d pos %s exit %s comps(k,nverts,mindist_mm) %s  body ahead along exit %s mm, behind %s mm' % (
        -s[j]*1000, SP.ti[j], P[j].round(3), ex.round(2), sorted(info), front, back))
    if len(seen) >= 10: break

# paired bumps
CWw = np.zeros((len(CW0), 3)); CWw[inv] = C
order = np.where(s < gap)[0]; order = order[np.argsort(s[order])]
clusters = []
for j in order:
    if any(np.linalg.norm(P[j] - P[cc]) < 0.012 for cc in clusters): continue
    clusters.append(j)
    if len(clusters) >= 6: break

def bump(center, R, dv, st):
    dist = np.linalg.norm(CWw - center, axis=1)
    w = smooth_w(dist, R)
    wg = np.zeros(rep.max()+1); cc = np.zeros(rep.max()+1)
    np.add.at(wg, rep, w); np.add.at(cc, rep, 1)
    w = (wg/np.maximum(cc, 1))[rep]
    return (w[:, None]*np.asarray(dv)*st)[inv]

def dirs_for(j):
    ex = cur['CP'][j] - P[j]; d0 = ex/np.linalg.norm(ex)
    out = [d0]
    a = np.array([1.0, 0, 0]) if abs(d0[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(d0, a); u /= np.linalg.norm(u); v = np.cross(d0, u)
    for w_ in (u, -u, v, -v):
        t_ = d0 + 0.5*w_; out.append(t_/np.linalg.norm(t_))
    return out

# tied clusters: those whose local deepest is within 0.3 mm of global
tied = [j for j in clusters if -s[np.linalg.norm(P - P[j], axis=1) < 0.012].min()*1000 > cur['depth'] - 0.3]
print('tied clusters', [int(SP.ti[j]) for j in tied], [P[j].round(3).tolist() for j in tied])
best = {}
import collections
cnt = collections.Counter()
for a_, b_ in itertools.combinations(tied, 2):
    for R in (0.025, 0.035):
        for st in (0.001, 0.002):
            for da in dirs_for(a_):
                for db in dirs_for(b_):
                    Cn = C + bump(P[a_], R, da, st) + bump(P[b_], R, db, st)
                    why = shape_why(Cn)
                    if not why:
                        ev = evaluate(Cn, cur)
                        if ev['depth'] > cur['depth'] + 1e-3: why = 'deeper'
                        elif (clear0 & (ev['s'] < -0.003)).sum() > (clear0 & (s < -0.003)).sum(): why = 'new_deep'
                        else: why = 'ok'
                    cnt[why] += 1
                    if why == 'ok':
                        key = (round(ev['depth'], 3), round(ev['pen'], 1))
                        if 'best' not in best or key < best['best'][0]:
                            best['best'] = (key, int(SP.ti[a_]), int(SP.ti[b_]), R, st, np.round(da, 2), np.round(db, 2))
print('paired bumps verdicts', dict(cnt))
print('best paired', best.get('best'))
