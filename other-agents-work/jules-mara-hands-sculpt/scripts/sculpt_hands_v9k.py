"""v9 hand sculpt pass on top of v8 (with nails).
Goals: remove bead-like knuckle bulges -> smooth, gently tapering fingers with only subtle low
joint definition; rounded dome fingertips (no points); fuller palm (thenar / hypothenar pads);
re-seat nail plates on the new fingertip surface.
Usage: blender -b <v8.blend> -P sculpt_hands_v9.py -- <out.blend> <nails_v8.json>
Env: V9_<param>
"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *

args = sys.argv[sys.argv.index('--')+1:]
OUT, NJ = args[0], args[1]
def E(k, d): return float(os.environ.get('V9_'+k, d))
P = dict(
    smooth_win=E('smooth_win', 0.11),   # profile smoothing window (fraction of finger length)
    tip_start=E('tip_start', 0.84),
    tip_pow=E('tip_pow', 2.4),         # superellipse exponent of tip dome (2 = ellipse)
    tip_full=E('tip_full', 1.0),
    knuckle=E('knuckle', 0.00025),     # subtle dorsal joint definition (m)
    pad=E('pad', 0.0006),
    thenar=E('thenar', 0.0030), hypo=E('hypo', 0.0024), palm_mid=E('palm_mid', 0.0012),
    crease=E('crease', 0.0005),
    lap=E('lap', 2),
)
print('V9 PARAMS', P)

arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me = body.data
basis = me.shape_keys.key_blocks[0]
N = len(me.vertices)
CO = np.array([tuple(basis.data[i].co) for i in range(N)])
NRM = np.array([tuple(v.normal) for v in me.vertices])
hv = hand_vert_indices(me)
groups = weld_groups(me, hv)
gidx = {}
for gi, g in enumerate(groups):
    for i in g: gidx[i] = gi
W = bone_weights(body)
NB = 80

def fw_of(i, side):
    w = W[i]
    return {f: sum(w.get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3)) for f in FINGERS}

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0); return t * t * (3 - 2 * t)
def gauss(x, m, s): return math.exp(-0.5 * ((x - m) / s) ** 2)

displ = defaultdict(lambda: np.zeros(3))
nail_jobs = []

for side in 'lr':
    HF = HandFrame(arm, side)
    sgn = 1.0 if side == 'l' else -1.0
    side_groups = [g for g in groups if CO[g[0]][0] * sgn > 0]
    side_idx = [g[0] for g in side_groups]
    for f in FINGERS:
        ch = HF.chains[f]
        seg = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total = sum(seg)
        dl = (ch[3]-ch[2]) / seg[2]
        fw = {i: fw_of(i, side) for i in side_idx}
        members = [i for i in side_idx if fw[i][f] > 0.5]
        tip_s = max(total + (CO[i]-ch[3]).dot(dl) for i in members)
        thumb = (f == 'thumb')
        # thumb frame: PCA thickness axis
        base_dn = HF.dorsal_n
        if thumb:
            TP = CO[members]; X = TP - TP.mean(0)
            ev, evec = np.linalg.eigh(np.cov(X.T)); tn = evec[:, 0]
            if tn.dot(HF.dorsal_n) < 0: tn = -tn
            base_dn = tn
        def axis_at(s):
            if s >= total: return ch[3] + dl*(s-total), dl
            acc = 0
            for q in range(3):
                if s <= acc + seg[q] or q == 2:
                    d = (ch[q+1]-ch[q]) / seg[q]; return ch[q] + d*(s-acc), d
                acc += seg[q]
        def frame(s):
            c, d = axis_at(s)
            dn = base_dn - d*base_dn.dot(d); dn /= np.linalg.norm(dn)
            lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
            return c, d, dn, lat
        # per-vertex finger coords
        vc = {}
        bins = defaultdict(list)
        for i in members:
            p = CO[i]
            s, c, d, _ = closest_on_polyline(p, ch)
            _, _, dn, lat = frame(s)
            r = p - c
            t = s / tip_s
            vc[i] = (t, r.dot(lat), r.dot(dn))
            bins[int(np.clip(t, 0, 0.9999) * NB)].append(i)
        # slice centres and extents from vertices (robust)
        C = np.zeros((NB, 2)); EX = np.full((NB, 4), np.nan)
        for b in range(NB):
            ids = bins.get(b, [])
            if len(ids) < 4: continue
            u = np.array([vc[i][1] for i in ids]); v = np.array([vc[i][2] for i in ids])
            C[b] = [(np.percentile(u, 3) + np.percentile(u, 97))/2, (np.percentile(v, 3) + np.percentile(v, 97))/2]
            EX[b] = [np.percentile(u, 97) - C[b][0], C[b][0] - np.percentile(u, 3),
                     np.percentile(v, 97) - C[b][1], C[b][1] - np.percentile(v, 3)]
        tb = (np.arange(NB) + 0.5) / NB
        # interpolate missing bins
        for k in range(4):
            ok = ~np.isnan(EX[:, k])
            EX[:, k] = np.interp(tb, tb[ok], EX[ok, k])
        for k in range(2):
            ok = ~np.isnan(EX[:, 0]) & (np.abs(C[:, 0]) + np.abs(C[:, 1]) > 0)
            C[:, k] = np.interp(tb, tb[ok], C[ok, k])
        # smooth extents strongly along the finger (kills beads), keep centre smooth too
        sig = P['smooth_win'] * NB
        ker = np.exp(-0.5 * (np.arange(-int(3*sig), int(3*sig)+1) / sig) ** 2); ker /= ker.sum()
        def sm(a):
            pad = np.pad(a, (len(ker)//2,), mode='edge'); return np.convolve(pad, ker, mode='valid')
        S = np.stack([sm(EX[:, k]) for k in range(4)], 1)
        CS = np.stack([sm(C[:, k]) for k in range(2)], 1)
        # target: smoothed profile up to tip_start, then dome
        T = S.copy()
        ts = P['tip_start']
        tref = ts - 0.02
        for b in range(NB):
            t = tb[b]
            if t > ts:
                q = np.clip((t - ts) / (1.0 - ts), 0, 1)
                n_ = P['tip_pow']
                dome = max(0.0, 1.0 - q ** n_) ** (1.0 / n_)
                ref = np.array([np.interp(tref, tb, S[:, k]) for k in range(4)])
                T[b] = ref * (1 - P['tip_full'] + P['tip_full'] * dome)
                # never shrink below smoothed current? allow both
        # slight extra even taper? none; the smoothed profile already tapers
        t0 = 0.40 if thumb else 0.13
        joints = [0.0, seg[0]/tip_s, (seg[0]+seg[1])/tip_s]
        def interp_rows(M, t):
            return np.array([np.interp(t, tb, M[:, k]) for k in range(M.shape[1])])
        for i in side_idx:
            wfi = fw[i][f]
            if wfi < 0.25: continue
            p = CO[i]
            s, c, d, _ = closest_on_polyline(p, ch)
            t = s / tip_s
            if t < t0 - 0.08 or t > 1.05: continue
            _, _, dn, lat = frame(s)
            r = p - c
            cs = interp_rows(CS, t)
            ru = r.dot(lat) - cs[0]; rv = r.dot(dn) - cs[1]
            ex = interp_rows(S, t); tg = interp_rows(T, t)
            ku = 0 if ru >= 0 else 1
            kv = 2 if rv >= 0 else 3
            su = tg[ku] / max(ex[ku], 1e-4); sv = tg[kv] / max(ex[kv], 1e-4)
            # beyond tip_start the dome may need to expand; elsewhere only reshape toward smooth
            su = np.clip(su, 0.6, 1.8); sv = np.clip(sv, 0.6, 1.8)
            infl = smoothstep(0.25, 0.6, wfi) * smoothstep(t0 - 0.08, t0 + 0.04, t)
            # fade at very end? keep
            dlt = lat * (ru * (su - 1)) + dn * (rv * (sv - 1))
            # centre shift toward smoothed centre (straightens waviness of the axis)
            c0 = np.array([np.interp(t, tb, C[:, 0]), np.interp(t, tb, C[:, 1])])
            dlt += (lat * (cs[0] - c0[0]) + dn * (cs[1] - c0[1])) * 0.8
            # subtle low joint definition: tiny dorsal swell at PIP/DIP, tiny only
            n = NRM[i]
            dors = smoothstep(0.0, 0.6, n.dot(dn))
            palm = smoothstep(0.0, 0.6, -n.dot(dn))
            for jt in (joints[1], joints[2]):
                dlt += dn * (P['knuckle'] * gauss(t, jt, 0.045) * dors)
            dlt += dn * (-P['pad'] * gauss(t, 0.90, 0.05) * palm)
            displ[i] += dlt * infl
        nail_jobs.append((side, f, ch, total, tip_s, members))

    # ---------- palm ----------
    wrist = HF.h(f'hand_{side}')
    kn = np.mean([HF.h(f'{f}_01_{side}') for f in ['index','middle','ring','pinky']], axis=0)
    palm_len = np.linalg.norm(kn - wrist); fwd = (kn - wrist) / palm_len
    acr = HF.across - fwd * HF.across.dot(fwd); acr /= np.linalg.norm(acr)
    for g in side_groups:
        i = g[0]; p = CO[i]; w = W[i]; n = NRM[i]
        fwv = fw_of(i, side)
        if w.get(f'hand_{side}', 0.0) < 0.35 or sum(fwv.values()) > 0.6: continue
        rel = p - wrist; a = rel.dot(fwd) / palm_len
        b = (rel - fwd * rel.dot(fwd)).dot(acr)
        pf = smoothstep(-0.1, 0.6, -n.dot(HF.dorsal_n))
        pw = smoothstep(0.35, 0.6, w.get(f'hand_{side}', 0.0))
        d = np.zeros(3)
        d += HF.palm_n * (P['thenar'] * gauss(a, 0.40, 0.26) * smoothstep(-0.006, 0.020, b) * pf * pw)
        d += HF.palm_n * (P['hypo'] * gauss(a, 0.45, 0.28) * smoothstep(0.004, 0.020, -b) * pf * pw)
        d += HF.palm_n * (P['palm_mid'] * gauss(a, 0.75, 0.18) * gauss(b, 0.0, 0.03) * pf * pw)
        # subtle palm creases
        life = math.exp(-0.5 * ((b - (0.012 - 0.030 * a)) / 0.004) ** 2) * smoothstep(0.1, 0.25, a) * (1 - smoothstep(0.75, 0.9, a))
        head = math.exp(-0.5 * ((a - (0.78 - 2.0 * b)) / 0.035) ** 2) * smoothstep(-0.03, -0.01, -b) * (1 - smoothstep(0.02, 0.035, -b))
        d += HF.palm_n * (-P['crease'] * (life + head) * pf * pw)
        displ[i] += d

# apply
for o in [o for o in bpy.data.objects if '_Nail_' in o.name]:
    bpy.data.objects.remove(o, do_unlink=True)
NEW = CO.copy()
maxd = 0
for g in groups:
    ds = [displ[i] for i in g if i in displ]
    if not ds: continue
    d = np.mean(ds, axis=0)
    maxd = max(maxd, float(np.linalg.norm(d)))
    for i in g: NEW[i] = CO[i] + d
print('MAXDISP mm', round(maxd*1000, 2))

# laplacian smoothing on finger vertices (welded), keeps volume roughly
if P['lap'] > 0:
    adj = defaultdict(set)
    hvs = set(hv)
    for e in me.edges:
        a, b = e.vertices
        if a in hvs and b in hvs:
            adj[gidx[a]].add(gidx[b]); adj[gidx[b]].add(gidx[a])
    rep = {gi: g[0] for gi, g in enumerate(groups)}
    pos = {gi: NEW[g[0]].copy() for gi, g in enumerate(groups)}
    # weight: finger verts only, fade near base
    for it in range(int(P['lap'])):
        newp = {}
        for gi, nb in adj.items():
            i = rep[gi]
            side = 'l' if CO[i][0] > 0 else 'r'
            fwm = max(fw_of(i, side).values())
            wgt = 0.5 * smoothstep(0.3, 0.6, fwm)
            if wgt <= 0 or not nb: continue
            avg = np.mean([pos[j] for j in nb], axis=0)
            newp[gi] = pos[gi] + (avg - pos[gi]) * wgt
        pos.update(newp)
    for gi, g in enumerate(groups):
        for i in g: NEW[i] = pos[gi]

# ---------- longitudinal smoothing: even out ring corrugation along each finger ----------
LS_IT = int(E('ls_it', 0)); LS_W = E('ls_w', 0.6); LS_WIN = E('ls_win', 0.07)
if LS_IT > 0:
    for side in 'lr':
        HF = HandFrame(arm, side)
        sgn = 1.0 if side == 'l' else -1.0
        sgroups = [g for g in groups if CO[g[0]][0] * sgn > 0]
        sidx = [g[0] for g in sgroups]
        for f in FINGERS:
            ch = HF.chains[f]
            seg = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total = sum(seg)
            dl = (ch[3]-ch[2]) / seg[2]
            members = [i for i in sidx if sum(W[i].get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3)) > 0.5]
            tip_s = max(total + (NEW[i]-ch[3]).dot(dl) for i in members)
            base_dn = HF.dorsal_n
            if f == 'thumb':
                TP = NEW[members]; X = TP - TP.mean(0)
                ev, evec = np.linalg.eigh(np.cov(X.T)); tn = evec[:, 0]
                if tn.dot(HF.dorsal_n) < 0: tn = -tn
                base_dn = tn
            info = {}
            for i in members:
                ss, c, d, _ = closest_on_polyline(NEW[i], ch)
                dn = base_dn - d*base_dn.dot(d); dn /= np.linalg.norm(dn)
                lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
                r = NEW[i] - c
                info[i] = [ss / tip_s, r.dot(lat), r.dot(dn), c, lat, dn]
            if os.environ.get('V9_center', '0') == '1':
                # v9k: the bone axis sits close to the dorsal surface, so radii measured from the axis
                # are tiny on the dorsal side and radius smoothing drags dorsal verts through the axis
                # (Mara dents). Measure from the smoothed cross-section centre instead.
                nb_ = 40
                tb_ = (np.arange(nb_) + 0.5) / nb_
                CU = np.full(nb_, np.nan); CV = np.full(nb_, np.nan)
                for b_ in range(nb_):
                    ids_ = [i for i in info if int(np.clip(info[i][0], 0, 0.999) * nb_) == b_]
                    if len(ids_) >= 4:
                        uu = np.array([info[i][1] for i in ids_]); vv = np.array([info[i][2] for i in ids_])
                        CU[b_] = (np.percentile(uu, 3) + np.percentile(uu, 97)) / 2
                        CV[b_] = (np.percentile(vv, 3) + np.percentile(vv, 97)) / 2
                for arr_ in (CU, CV):
                    ok_ = ~np.isnan(arr_); arr_[:] = np.interp(tb_, tb_[ok_], arr_[ok_])
                sg_ = 0.08 * nb_
                kk_ = np.exp(-0.5 * (np.arange(-int(3*sg_), int(3*sg_)+1) / sg_) ** 2); kk_ /= kk_.sum()
                CU = np.convolve(np.pad(CU, (len(kk_)//2,), mode='edge'), kk_, mode='valid')
                CV = np.convolve(np.pad(CV, (len(kk_)//2,), mode='edge'), kk_, mode='valid')
                for i in info:
                    cu_ = np.interp(info[i][0], tb_, CU); cv_ = np.interp(info[i][0], tb_, CV)
                    info[i][1] -= cu_; info[i][2] -= cv_
                    info[i].append((cu_, cv_))
            t0 = 0.42 if f == 'thumb' else 0.14
            for it in range(LS_IT):
                ids = list(info.keys())
                T = np.array([info[i][0] for i in ids]); U = np.array([info[i][1] for i in ids]); V = np.array([info[i][2] for i in ids])
                A = np.arctan2(V, U)
                newUV = {}; AR = {}
                for k, i in enumerate(ids):
                    t = T[k]
                    if t < t0 or t > 0.97: continue
                    da = np.abs(np.angle(np.exp(1j * (A - A[k]))))
                    m = (np.abs(T - t) < LS_WIN) & (da < 0.55)
                    if m.sum() < 3: continue
                    wgt = np.exp(-0.5 * ((T[m] - t) / (LS_WIN * 0.5)) ** 2) * np.exp(-0.5 * (da[m] / 0.3) ** 2)
                    au = (U[m] * wgt).sum() / wgt.sum(); av = (V[m] * wgt).sum() / wgt.sum()
                    ar = (np.hypot(U[m], V[m]) * wgt).sum() / wgt.sum()   # mean radius (radius of averaged coords would shrink)
                    fade = smoothstep(t0, t0 + 0.06, t) * (1 - smoothstep(0.93, 0.98, t))
                    newUV[i] = (U[k] + (au - U[k]) * LS_W * fade, V[k] + (av - V[k]) * LS_W * fade)
                    AR[i] = ar
                if os.environ.get('V9_ls_mode', 'uv') == 'rad':
                    # radius-only smoothing: moves each vertex along its own radial direction,
                    # so angular averaging can never pull the surface toward the axis (no shrink)
                    for i, (u, v) in newUV.items():
                        k = ids.index(i)
                        ru = math.hypot(U[k], V[k]); rn = AR[i]
                        if ru < 1e-6: continue
                        sc = rn / ru
                        info[i][1] = U[k] * sc; info[i][2] = V[k] * sc
                else:
                    for i, (u, v) in newUV.items():
                        info[i][1] = u; info[i][2] = v
            for i, vals_ in info.items():
                t, u, v, c, lat, dn = vals_[:6]
                if len(vals_) > 6:
                    u += vals_[6][0]; v += vals_[6][1]
                g = groups[gidx[i]]
                for jj in g:
                    NEW[jj] = c + lat * u + dn * v

# optional: keep a copy before LS (for debugging)
if LS_IT > 0 and os.environ.get('V9_tipw'):
    pass
# ---------- volume restore: bring smoothed finger sections back to a fraction of the v8 size ----------
RESTORE = E('restore', 0.0)
if RESTORE > 0:
    for side in 'lr':
        HF = HandFrame(arm, side)
        sgn = 1.0 if side == 'l' else -1.0
        sidx = [g[0] for g in groups if CO[g[0]][0] * sgn > 0]
        for f in FINGERS:
            ch = HF.chains[f]
            seg = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total = sum(seg)
            dl = (ch[3]-ch[2]) / seg[2]
            members = [i for i in sidx if sum(W[i].get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3)) > 0.5]
            base_dn = HF.dorsal_n
            if f == 'thumb':
                TP = NEW[members]; X = TP - TP.mean(0)
                ev, evec = np.linalg.eigh(np.cov(X.T)); tn = evec[:, 0]
                if tn.dot(HF.dorsal_n) < 0: tn = -tn
                base_dn = tn
            t0 = 0.40 if f == 'thumb' else 0.12
            nb = 40
            acc_o = [[] for _ in range(nb)]; acc_n = [[] for _ in range(nb)]
            dat = {}
            tip_s = max(total + (CO[i]-ch[3]).dot(dl) for i in members)
            for i in members:
                ss, c, d, _ = closest_on_polyline(NEW[i], ch)
                dn = base_dn - d*base_dn.dot(d); dn /= np.linalg.norm(dn)
                lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
                t = ss / tip_s
                ro = CO[i] - c; rn = NEW[i] - c
                dat[i] = (t, c, lat, dn, rn.dot(lat), rn.dot(dn))
                b = int(np.clip(t, 0, 0.999) * nb)
                acc_o[b].append((ro.dot(lat), ro.dot(dn))); acc_n[b].append((rn.dot(lat), rn.dot(dn)))
            tb = (np.arange(nb) + 0.5) / nb
            def ext(acc):
                E_ = np.full((nb, 2), np.nan)
                for b in range(nb):
                    if len(acc[b]) >= 4:
                        a = np.array(acc[b])
                        E_[b] = [(np.percentile(a[:, 0], 95) - np.percentile(a[:, 0], 5)) / 2,
                                 (np.percentile(a[:, 1], 95) - np.percentile(a[:, 1], 5)) / 2]
                for k in range(2):
                    ok = ~np.isnan(E_[:, k]); E_[:, k] = np.interp(tb, tb[ok], E_[ok, k])
                return E_
            EO = ext(acc_o); EN = ext(acc_n)
            sig = 0.06 * nb
            ker = np.exp(-0.5 * (np.arange(-int(3*sig), int(3*sig)+1) / sig) ** 2); ker /= ker.sum()
            EOS = np.stack([np.convolve(np.pad(EO[:, k], (len(ker)//2,), mode='edge'), ker, mode='valid') for k in range(2)], 1)
            ratio = np.clip(EOS / np.maximum(EN, 1e-5), 0.8, 1.5)
            for i, (t, c, lat, dn, u, v) in dat.items():
                if t < t0 - 0.06 or t > 1.0: continue
                fade = smoothstep(t0 - 0.06, t0 + 0.06, t)
                ru = 1 + (np.interp(t, tb, ratio[:, 0]) - 1) * RESTORE * fade
                rv = 1 + (np.interp(t, tb, ratio[:, 1]) - 1) * RESTORE * fade
                wfi = sum(W[i].get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3))
                infl = smoothstep(0.25, 0.6, wfi)
                ru = 1 + (ru - 1) * infl; rv = 1 + (rv - 1) * infl
                P_new = c + lat * (u * ru) + dn * (v * rv)
                for jj in groups[gidx[i]]: NEW[jj] = P_new
    print('RESTORE applied', RESTORE)

# ---------- second longitudinal smoothing (radius mode) after volume restore: even out ring corrugation along each finger ----------
LS_IT = int(E('ls2_it', 0)); LS_W = E('ls_w', 0.6); LS_WIN = E('ls_win', 0.07)
if LS_IT > 0:
    for side in 'lr':
        HF = HandFrame(arm, side)
        sgn = 1.0 if side == 'l' else -1.0
        sgroups = [g for g in groups if CO[g[0]][0] * sgn > 0]
        sidx = [g[0] for g in sgroups]
        for f in FINGERS:
            ch = HF.chains[f]
            seg = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total = sum(seg)
            dl = (ch[3]-ch[2]) / seg[2]
            members = [i for i in sidx if sum(W[i].get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3)) > 0.5]
            tip_s = max(total + (NEW[i]-ch[3]).dot(dl) for i in members)
            base_dn = HF.dorsal_n
            if f == 'thumb':
                TP = NEW[members]; X = TP - TP.mean(0)
                ev, evec = np.linalg.eigh(np.cov(X.T)); tn = evec[:, 0]
                if tn.dot(HF.dorsal_n) < 0: tn = -tn
                base_dn = tn
            info = {}
            for i in members:
                ss, c, d, _ = closest_on_polyline(NEW[i], ch)
                dn = base_dn - d*base_dn.dot(d); dn /= np.linalg.norm(dn)
                lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
                r = NEW[i] - c
                info[i] = [ss / tip_s, r.dot(lat), r.dot(dn), c, lat, dn]
            if os.environ.get('V9_center', '0') == '1':
                # v9k: the bone axis sits close to the dorsal surface, so radii measured from the axis
                # are tiny on the dorsal side and radius smoothing drags dorsal verts through the axis
                # (Mara dents). Measure from the smoothed cross-section centre instead.
                nb_ = 40
                tb_ = (np.arange(nb_) + 0.5) / nb_
                CU = np.full(nb_, np.nan); CV = np.full(nb_, np.nan)
                for b_ in range(nb_):
                    ids_ = [i for i in info if int(np.clip(info[i][0], 0, 0.999) * nb_) == b_]
                    if len(ids_) >= 4:
                        uu = np.array([info[i][1] for i in ids_]); vv = np.array([info[i][2] for i in ids_])
                        CU[b_] = (np.percentile(uu, 3) + np.percentile(uu, 97)) / 2
                        CV[b_] = (np.percentile(vv, 3) + np.percentile(vv, 97)) / 2
                for arr_ in (CU, CV):
                    ok_ = ~np.isnan(arr_); arr_[:] = np.interp(tb_, tb_[ok_], arr_[ok_])
                sg_ = 0.08 * nb_
                kk_ = np.exp(-0.5 * (np.arange(-int(3*sg_), int(3*sg_)+1) / sg_) ** 2); kk_ /= kk_.sum()
                CU = np.convolve(np.pad(CU, (len(kk_)//2,), mode='edge'), kk_, mode='valid')
                CV = np.convolve(np.pad(CV, (len(kk_)//2,), mode='edge'), kk_, mode='valid')
                for i in info:
                    cu_ = np.interp(info[i][0], tb_, CU); cv_ = np.interp(info[i][0], tb_, CV)
                    info[i][1] -= cu_; info[i][2] -= cv_
                    info[i].append((cu_, cv_))
            t0 = 0.42 if f == 'thumb' else 0.14
            for it in range(LS_IT):
                ids = list(info.keys())
                T = np.array([info[i][0] for i in ids]); U = np.array([info[i][1] for i in ids]); V = np.array([info[i][2] for i in ids])
                A = np.arctan2(V, U)
                newUV = {}; AR = {}
                for k, i in enumerate(ids):
                    t = T[k]
                    if t < t0 or t > 0.97: continue
                    da = np.abs(np.angle(np.exp(1j * (A - A[k]))))
                    m = (np.abs(T - t) < LS_WIN) & (da < 0.55)
                    if m.sum() < 3: continue
                    wgt = np.exp(-0.5 * ((T[m] - t) / (LS_WIN * 0.5)) ** 2) * np.exp(-0.5 * (da[m] / 0.3) ** 2)
                    au = (U[m] * wgt).sum() / wgt.sum(); av = (V[m] * wgt).sum() / wgt.sum()
                    ar = (np.hypot(U[m], V[m]) * wgt).sum() / wgt.sum()   # mean radius (radius of averaged coords would shrink)
                    fade = smoothstep(t0, t0 + 0.06, t) * (1 - smoothstep(0.93, 0.98, t))
                    newUV[i] = (U[k] + (au - U[k]) * LS_W * fade, V[k] + (av - V[k]) * LS_W * fade)
                    AR[i] = ar
                if True:
                    # radius-only smoothing: moves each vertex along its own radial direction,
                    # so angular averaging can never pull the surface toward the axis (no shrink)
                    for i, (u, v) in newUV.items():
                        k = ids.index(i)
                        ru = math.hypot(U[k], V[k]); rn = AR[i]
                        if ru < 1e-6: continue
                        sc = rn / ru
                        info[i][1] = U[k] * sc; info[i][2] = V[k] * sc
                else:
                    for i, (u, v) in newUV.items():
                        info[i][1] = u; info[i][2] = v
            for i, vals_ in info.items():
                t, u, v, c, lat, dn = vals_[:6]
                if len(vals_) > 6:
                    u += vals_[6][0]; v += vals_[6][1]
                g = groups[gidx[i]]
                for jj in g:
                    NEW[jj] = c + lat * u + dn * v

# optional: keep a copy before LS (for debugging)
if LS_IT > 0 and os.environ.get('V9_tipw'):
    pass

for i in range(N):
    basis.data[i].co = NEW[i]
me.update()

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
