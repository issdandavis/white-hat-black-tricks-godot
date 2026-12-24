"""v8 hand sculpt pass, applied on top of the v7 sculpt .blend (hands already subdivided).
Goals (from Issac's reference, shape only): even taper from knuckle to a rounded, slightly
flattened tip; fuller rounded fingertip pads on the palm side; soft knuckle bumps at MCP/PIP/DIP;
palm-side joint creases; fuller thenar / hypothenar palm pads; palm creases; fuller webbing.
Usage: blender -b <v7.blend> -P sculpt_hands_v8.py -- <out.blend> <nails.json>
Env overrides: V8_<param>=value
"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *

args = sys.argv[sys.argv.index('--')+1:]
OUT, NJ = args[0], args[1]

def E(k, d):
    return float(os.environ.get('V8_'+k, d))
P = dict(
    tip_fill=E('tip_fill', 1.0),      # fingertip rounding strength
    tip_start=E('tip_start', 0.84),
    tip_keep_lat=E('tip_keep_lat', 1.0),  # fraction of the width at tip_start kept at t=0.965
    tip_keep_dor=E('tip_keep_dor', 0.85),
    tip_keep_palm=E('tip_keep_palm', 1.0),
    pad=E('pad', 0.0011),            # palm-side fingertip pad bulge (m)
    taper=E('taper', 0.0),           # extra even taper (fraction at tip)
    mcp=E('mcp', 0.0019), pip=E('pip', 0.0013), dip=E('dip', 0.0007),
    pip_crease=E('pip_crease', 0.0005),
    palm_pip_crease=E('palm_pip_crease', 0.0010), palm_dip_crease=E('palm_dip_crease', 0.0007),
    thenar=E('thenar', 0.0032), hypo=E('hypo', 0.0026),
    palm_crease=E('palm_crease', 0.0007),
    web=E('web', 0.0022),
    wrist=E('wrist', 0.0008),
    shaft_slim=E('shaft_slim', 0.0),
)
print('V8 PARAMS', P)

arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me = body.data
basis = me.shape_keys.key_blocks[0] if me.shape_keys else None
N = len(me.vertices)
CO = np.array([tuple(basis.data[i].co) if basis else tuple(me.vertices[i].co) for i in range(N)])
NRM = np.array([tuple(v.normal) for v in me.vertices])
hv = hand_vert_indices(me)
groups = weld_groups(me, hv)
W = bone_weights(body)

def gauss(x, m, s):
    return math.exp(-0.5 * ((x - m) / s) ** 2)
def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)

displ = {}
nail_info = []
stats = {}

for side in 'lr':
    HF = HandFrame(arm, side)
    sgn = 1.0 if side == 'l' else -1.0
    side_groups = [g for g in groups if CO[g[0]][0] * sgn > 0]
    # BVH of this hand (rest)
    bvh = BVHTree.FromPolygons([tuple(c) for c in CO], [tuple(p.vertices) for p in me.polygons])

    def fw_of(i):
        w = W[i]
        return {f: sum(w.get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3)) for f in FINGERS}

    finfo = {}
    for f in FINGERS:
        ch = HF.chains[f]
        seglen = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
        total = sum(seglen)
        members = [g[0] for g in side_groups if fw_of(g[0])[f] > 0.5]
        dl = (ch[3]-ch[2]) / seglen[2]
        tip_s = max(total + (CO[i] - ch[3]).dot(dl) for i in members)
        # centres from vertices
        slices = defaultdict(list)
        for i in members:
            p = CO[i]
            s, c, d, _ = closest_on_polyline(p, ch)
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn /= np.linalg.norm(dn)
            lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
            r = p - c
            slices[int(np.clip(s / tip_s, 0, 1.2) * 25)].append((r.dot(lat), r.dot(dn)))
        centres = {}
        for k, arr in slices.items():
            a = np.array(arr)
            centres[k] = ((a[:,0].min()+a[:,0].max())*0.5, (a[:,1].min()+a[:,1].max())*0.5)
        # measure half extents by ray cast from centre line
        def point_at(s):
            if s >= total:
                return ch[3] + dl * (s - total), dl
            acc = 0
            for k in range(3):
                if s <= acc + seglen[k] or k == 2:
                    dd = (ch[k+1]-ch[k]) / seglen[k]
                    return ch[k] + dd * (s - acc), dd
                acc += seglen[k]
        prof = {}
        for k in range(0, 26):
            t = k / 25
            s = t * tip_s
            c, d = point_at(s)
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn /= np.linalg.norm(dn)
            lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
            cu, cv = centres.get(k, centres.get(k-1, (0.0, 0.0)))
            cc = c + lat * cu + dn * cv
            ext = []
            for vec in (lat, -lat, dn, -dn):
                hit = bvh.ray_cast(Vector(cc + d * 0.0), Vector(vec), 0.03)
                ext.append(float((np.array(hit[0]) - cc).dot(vec)) if hit[0] is not None else np.nan)
            prof[k] = ext
        finfo[f] = dict(ch=ch, seglen=seglen, total=total, tip_s=tip_s, centres=centres, prof=prof,
                        joints=[0.0, seglen[0], seglen[0]+seglen[1]], point_at=point_at)
        nail_info.append(dict(side=side, f=f, ch=[list(map(float, x)) for x in ch], total=float(total),
                              tip_s=float(tip_s), joints=[float(x) for x in finfo[f]['joints']],
                              dorsal=[float(x) for x in HF.dorsal_n]))
    stats[side] = {f: {k: [None if (x is None or np.isnan(x)) else round(x*1000, 1) for x in v] for k, v in finfo[f]['prof'].items() if k % 2 == 0} for f in FINGERS}

    def prof_at(fi, t):
        k = np.clip(t, 0, 1) * 25
        k0 = int(math.floor(k)); k1 = min(k0 + 1, 25); a = k - k0
        p0 = np.array(fi['prof'][k0]); p1 = np.array(fi['prof'][k1])
        p = p0 * (1 - a) + p1 * a
        return p

    for g in side_groups:
        i = g[0]
        p = CO[i]
        n = NRM[i]
        fw = fw_of(i)
        delta = np.zeros(3)
        best_f = max(FINGERS, key=lambda f: fw[f])
        if fw[best_f] > 0.35:
            f = best_f
            fi = finfo[f]
            ch = fi['ch']; tip_s = fi['tip_s']; total = fi['total']
            infl = smoothstep(0.35, 0.7, fw[f])
            s, c, d, _ = closest_on_polyline(p, ch)
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn /= np.linalg.norm(dn)
            lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
            r = p - c
            k = int(np.clip(s / tip_s, 0, 1.2) * 25)
            cu, cv = fi['centres'].get(k, (0.0, 0.0))
            ru = r.dot(lat) - cu; rv = r.dot(dn) - cv
            t = s / tip_s
            dors = smoothstep(-0.15, 0.55, n.dot(dn))
            palm = smoothstep(-0.15, 0.55, -n.dot(dn))
            base_fade = smoothstep(0.02, 0.16, t) if f != 'thumb' else smoothstep(0.30, 0.45, t)
            L = total
            # ---- fingertip rounding: keep width up to the tip, then round ----
            ts = P['tip_start']
            if t > ts and P['tip_fill'] > 0:
                ex = prof_at(fi, t); exs = prof_at(fi, ts)
                q = np.clip((t - ts) / (1.0 - ts), 0, 1)
                # target half extents: linear taper to tip_keep at t=0.965, then elliptical cap to the end
                def target_ratio(keep):
                    # elliptical dome: starts at 1 at ts, ends at 0 at t=1.0; 'keep' sets fullness (1 = circle)
                    qq = np.clip((t - ts) / (1.0 - ts), 0, 1)
                    ex_ = 2.0 / max(keep, 0.2)
                    return max(0.0, 1.0 - qq ** ex_) ** (1.0 / ex_)
                keep_v = P['tip_keep_dor'] * dors + P['tip_keep_palm'] * palm + (1 - dors - palm) * (P['tip_keep_lat'] * 0.9 + 0.05)
                keep_v = np.clip(keep_v, 0.3, 1.0)
                tr_u = target_ratio(P['tip_keep_lat'])
                tr_v = target_ratio(keep_v)
                # current ratio
                def ratio(cur, ref):
                    if np.isnan(cur) or np.isnan(ref) or ref < 1e-5: return 1.0
                    return cur / ref
                hu_cur = (ex[0] + ex[1]) * 0.5; hu_ref = (exs[0] + exs[1]) * 0.5
                ru_ratio = ratio(hu_cur, hu_ref)
                # vertical: use side facing
                hv_cur = ex[2] * dors + ex[3] * palm + (1 - dors - palm) * (ex[2] + ex[3]) * 0.5
                hv_ref = exs[2] * dors + exs[3] * palm + (1 - dors - palm) * (exs[2] + exs[3]) * 0.5
                rv_ratio = ratio(hv_cur, hv_ref)
                su = np.clip(tr_u / max(ru_ratio, 0.05), 1.0, 2.2)
                sv = np.clip(tr_v / max(rv_ratio, 0.05), 1.0, 2.2)
                su = 1 + (su - 1) * P['tip_fill']; sv = 1 + (sv - 1) * P['tip_fill']
                delta += lat * (ru * (su - 1)) + dn * (rv * (sv - 1))
            # ---- optional even taper along the shaft ----
            if P['taper'] > 0:
                tt = smoothstep(0.35, 0.95, t)
                delta += lat * (-ru * P['taper'] * tt * base_fade) + dn * (-rv * P['taper'] * 0.7 * tt * base_fade)
            # ---- palm-side fingertip pad ----
            if f != 'thumb' or True:
                padm = gauss(t, 0.885, 0.055) * palm * base_fade
                delta += dn * (-P['pad'] * padm * (1.0 if f != 'thumb' else 1.1))
            # ---- knuckles (soft dorsal bumps) ----
            js = fi['joints']
            if f != 'thumb':
                bumps = [(js[0] + 0.03 * L, P['mcp'], 0.085 * L), (js[1], P['pip'], 0.065 * L), (js[2], P['dip'], 0.05 * L)]
            else:
                bumps = [(js[1], P['pip'] * 1.0, 0.07 * L), (js[2], P['dip'], 0.055 * L)]
            across_soft = 1.0 - 0.45 * smoothstep(0.45, 1.0, abs(ru) / 0.0085)
            for (sj, amp, wid) in bumps:
                g_ = gauss(s, sj, wid)
                delta += dn * (amp * g_ * dors * across_soft)
                delta += lat * (np.sign(ru) * amp * 0.30 * g_ * smoothstep(0.3, 0.9, abs(n.dot(lat))))
            # subtle dorsal crease just proximal to PIP / DIP
            if f != 'thumb':
                for (sj, amp, wid) in [(js[1] - 0.06 * L, P['pip_crease'], 0.025 * L), (js[2] - 0.045 * L, P['pip_crease'] * 0.6, 0.02 * L)]:
                    delta += dn * (-amp * gauss(s, sj, wid) * dors)
                for (sj, amp, wid) in [(js[1], P['palm_pip_crease'], 0.035 * L), (js[2], P['palm_dip_crease'], 0.03 * L)]:
                    delta += dn * (amp * gauss(s, sj, wid) * palm)
            delta *= infl
        displ[tuple(g)] = delta

    # ---------- palm pads, creases, wrist ----------
    wrist = HF.h(f'hand_{side}')
    kn = np.mean([HF.h(f'{f}_01_{side}') for f in ['index','middle','ring','pinky']], axis=0)
    palm_len = np.linalg.norm(kn - wrist)
    fwd = (kn - wrist) / palm_len
    acr = HF.across - fwd * HF.across.dot(fwd); acr /= np.linalg.norm(acr)   # toward index/thumb side
    th_base = HF.h(f'thumb_01_{side}')
    for g in side_groups:
        i = g[0]
        p = CO[i]
        w = W[i]
        fw = fw_of(i)
        n = NRM[i]
        rel = p - wrist
        a = rel.dot(fwd) / palm_len
        latv = rel - fwd * rel.dot(fwd)
        b = latv.dot(acr)
        pf = smoothstep(-0.1, 0.6, -n.dot(HF.dorsal_n))
        d = np.zeros(3)
        hand_w = w.get(f'hand_{side}', 0.0)
        if hand_w > 0.3 and sum(fw.values()) < 0.6:
            pw = smoothstep(0.3, 0.6, hand_w)
            # thenar eminence: palm side, thumb side, from wrist crease to thumb base
            thenar = gauss(a, 0.38, 0.24) * smoothstep(-0.004, 0.022, b)
            d += HF.palm_n * (P['thenar'] * thenar * pf * pw)
            # hypothenar: palm side, pinky side, elongated
            hypo = gauss(a, 0.42, 0.27) * smoothstep(0.004, 0.022, -b)
            d += HF.palm_n * (P['hypo'] * hypo * pf * pw)
            # palm creases (subtle): head line and life line
            if pf > 0:
                bn = np.clip(b / 0.035, -1, 1)
                head = gauss(a - (0.80 - 0.14 * (0.5 + bn * 0.5)), 0.0, 0.028) * (1 - smoothstep(0.026, 0.036, b)) * smoothstep(-0.032, -0.024, b)
                life = gauss(b - (0.003 + 0.024 * math.sin(math.pi * np.clip(a, 0.12, 1.0) * 0.9)), 0.0, 0.028) * smoothstep(0.16, 0.28, a) * (1 - smoothstep(0.88, 0.98, a))
                d += HF.palm_n * (-P['palm_crease'] * (head + life) * pf * pw)
        # wrist slimming
        hw = hand_w + w.get(f'lowerarm_{side}', 0.0)
        if hw > 0.6 and sum(w.get(f'{ff}_0{j}_{side}', 0.0) for ff in FINGERS for j in (2, 3)) < 0.3:
            m = gauss(a, -0.02, 0.18)
            radial = rel - fwd * rel.dot(fwd)
            rl = np.linalg.norm(radial)
            if rl > 1e-6:
                d += -radial / rl * (P['wrist'] * m)
        prev = displ.get(tuple(g), np.zeros(3))
        displ[tuple(g)] = prev + d

    # ---------- webbing: deepen? no -> fill the web between fingers by moving valley verts distally ----------
    # find vertices in the gaps between adjacent fingers near the MCP line
    fing_list = ['index', 'middle', 'ring', 'pinky']
    for g in side_groups:
        i = g[0]
        p = CO[i]
        fw = fw_of(i)
        srt = sorted(fw.items(), key=lambda kv: -kv[1])
        (f1, w1), (f2, w2) = srt[0], srt[1]
        if f1 in fing_list and f2 in fing_list and w2 > 0.15 and w1 < 0.85 and abs(fing_list.index(f1) - fing_list.index(f2)) == 1:
            # position along hand
            a = (p - wrist).dot(fwd) / palm_len
            m = gauss(a, 1.02, 0.10) * smoothstep(0.15, 0.35, w2)
            prev = displ.get(tuple(g), np.zeros(3))
            displ[tuple(g)] = prev + fwd * (P['web'] * m)

# apply to basis (shape keys are relative to basis, facial keys don't touch hands)
maxd = 0
for g, dlt in displ.items():
    maxd = max(maxd, float(np.linalg.norm(dlt)))
    for i in g:
        co = CO[i] + dlt
        if basis:
            basis.data[i].co = co
        else:
            me.vertices[i].co = co
me.update()
print('MAXDISP mm', round(maxd * 1000, 2))
json.dump(nail_info, open(NJ, 'w'))
print('PROF', json.dumps(stats))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
