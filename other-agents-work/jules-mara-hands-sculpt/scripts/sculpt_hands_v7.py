"""Sculpt Jules/Mara hands: subdivide hand islands, add knuckle bumps, joint creases,
finger taper, rounded fingertips, nail beds, thumb web and palm heel volume.
Usage: blender -b --factory-startup -P sculpt_hands.py -- <in.glb> <out.blend> [strength]"""
import bpy, sys, math, json
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *

args = sys.argv[sys.argv.index('--')+1:]
IN, OUT = args[0], args[1]
K = float(args[2]) if len(args) > 2 else 1.0   # global strength multiplier

arm, body = import_char(IN)
me = body.data
hv = subdivide_hands(body)
groups = weld_groups(me, hv)
W = bone_weights(body)
basis = me.shape_keys.key_blocks[0] if me.shape_keys else None

def vco(i):
    return np.array(basis.data[i].co if basis else me.vertices[i].co)

# ---------- parameters (metres) ----------
import os
P = dict(
    mcp_bump=0.0026, pip_bump=0.0017, dip_bump=0.0010,
    pip_crease=0.0013, dip_crease=0.0009, mcp_palm_crease=0.0008,
    taper_lat=0.17, taper_dor=0.13,
    tip_round=0.70,
    nail_raise=0.0009, nail_flat=0.55,
)
for k in list(P):
    if 'P_'+k in os.environ: P[k]=float(os.environ['P_'+k])
KB = float(os.environ.get('P_knuckle', K))   # knuckle/crease multiplier
KT = float(os.environ.get('P_taperk', K))
SHAFT = float(os.environ.get('P_shaft', 0.0))  # shaft slimming between joints (fraction)
print('PARAMS', P, 'KB', KB, 'KT', KT, 'SHAFT', SHAFT)

def region_weights(i, side):
    w = W[i]
    fw = {f: sum(w.get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3)) for f in FINGERS}
    fw_all = {f: sum(w.get(f"{f}_0{j}_{side}", 0.0) for j in (1, 2, 3, 4)) for f in FINGERS}
    return w, fw

stats = {}
nail_info = []
displ = {}

for side in 'lr':
    HF = HandFrame(arm, side)
    sgn = 1.0 if side == 'l' else -1.0
    side_groups = [g for g in groups if vco(g[0])[0] * sgn > 0]
    # ---- gather per-finger geometry to estimate cross-section centres and tip ----
    finfo = {}
    for f in FINGERS:
        ch = HF.chains[f]
        seglen = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
        total = sum(seglen)
        members = []
        for g in side_groups:
            i = g[0]
            w, fw = region_weights(i, side)
            if fw[f] > 0.5:
                members.append(i)
        # tip extent along last segment dir
        dl = (ch[3]-ch[2]) / seglen[2]
        tip_s = total
        for i in members:
            tip_s = max(tip_s, total + (vco(i) - ch[3]).dot(dl))
        # cross-section centre offsets per slice
        slices = defaultdict(list)
        for i in members:
            p = vco(i)
            s, c, d, _ = closest_on_polyline(p, ch)
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn /= np.linalg.norm(dn)
            lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
            r = p - c
            slices[int(np.clip(s / total, 0, 1.2) * 20)].append((r.dot(lat), r.dot(dn)))
        centres = {}
        for k, arr in slices.items():
            a = np.array(arr)
            centres[k] = ((a[:,0].min()+a[:,0].max())*0.5, (a[:,1].min()+a[:,1].max())*0.5)
        finfo[f] = dict(ch=ch, seglen=seglen, total=total, tip_s=tip_s, members=members, centres=centres,
                        joints=[0.0, seglen[0], seglen[0]+seglen[1]])
    for f in FINGERS:
        nail_info.append(dict(side=side, f=f, ch=[list(map(float, x)) for x in finfo[f]['ch']], total=float(finfo[f]['total']),
                              tip_s=float(finfo[f]['tip_s']), joints=[float(x) for x in finfo[f]['joints']],
                              dorsal=[float(x) for x in HF.dorsal_n]))
    stats[side] = {f: dict(total=round(finfo[f]['total']*1000,1), tip=round(finfo[f]['tip_s']*1000,1), n=len(finfo[f]['members'])) for f in FINGERS}

    for g in side_groups:
        i = g[0]
        p = vco(i)
        w, fw = region_weights(i, side)
        n = np.array(me.vertices[i].normal)
        delta = np.zeros(3)
        # ---------- fingers ----------
        best_f = max(FINGERS, key=lambda f: fw[f])
        if fw[best_f] > 0.35:
            f = best_f
            fi = finfo[f]
            ch = fi['ch']; total = fi['total']; tip_s = fi['tip_s']
            infl = smoothstep(0.35, 0.7, fw[f])
            s, c, d, _ = closest_on_polyline(p, ch)
            dn = HF.dorsal_n - d*HF.dorsal_n.dot(d); dn /= np.linalg.norm(dn)
            lat = np.cross(d, dn); lat /= np.linalg.norm(lat)
            r = p - c
            u = r.dot(lat); v = r.dot(dn)
            k = int(np.clip(s / total, 0, 1.2) * 20)
            cu, cv = fi['centres'].get(k, (0.0, 0.0))
            ru = u - cu; rv = v - cv
            t = s / tip_s
            dors = smoothstep(-0.1, 0.6, n.dot(dn))
            palm = smoothstep(-0.1, 0.6, -n.dot(dn))
            # fade in from the knuckle / base so the palm join stays put
            base_fade = smoothstep(0.02, 0.18, t) if f != 'thumb' else smoothstep(0.30, 0.45, t)
            # --- taper: narrow toward the tip, stronger laterally ---
            tt = smoothstep(0.40, 0.97, t)
            su = 1.0 - P['taper_lat'] * tt * KT
            sv = 1.0 - P['taper_dor'] * tt * KT
            # --- rounded fingertip: shrink cross-section near the end ---
            t_round_start = 0.84
            if t > t_round_start:
                q = np.clip((t - t_round_start) / (1.0 - t_round_start), 0, 1)
                rr = math.sqrt(max(0.0, 1.0 - (q ** 2.2) * P['tip_round']))
                su *= rr; sv *= rr
            new_ru = ru * (1 + (su - 1) * base_fade)
            new_rv = rv * (1 + (sv - 1) * base_fade)
            delta += lat * (new_ru - ru) + dn * (new_rv - rv)
            if SHAFT > 0 and f != 'thumb':
                js_ = fi['joints']
                mids = [(js_[0]+js_[1])*0.5, (js_[1]+js_[2])*0.5]
                wids = [(js_[1]-js_[0])*0.28, (js_[2]-js_[1])*0.28]
                sh = sum(gauss(s, m, w_) for m, w_ in zip(mids, wids))
                sh = min(sh, 1.0) * base_fade
                delta += lat * (-ru * SHAFT * sh) + dn * (-rv * SHAFT * 0.8 * sh)
            # --- knuckles (dorsal bumps) at MCP, PIP, DIP ---
            js = fi['joints']
            L = total
            if f != 'thumb':
                bumps = [(js[0] + 0.02*L, P['mcp_bump'], 0.075*L),
                         (js[1], P['pip_bump'], 0.06*L),
                         (js[2], P['dip_bump'], 0.045*L)]
            else:
                bumps = [(js[1], P['pip_bump']*1.1, 0.06*L),
                         (js[2], P['dip_bump'], 0.05*L)]
            rad_dir = r / max(np.linalg.norm(r), 1e-6)
            for (sj, amp, wid) in bumps:
                g_ = gauss(s, sj, wid)
                # knuckle is widest mid-dorsal
                mid = 1.0 - 0.35 * smoothstep(0.5, 1.0, abs(ru) / 0.009)
                delta += dn * (amp * KB * g_ * dors * mid)
                # slight lateral widening at the knuckle
                delta += lat * (np.sign(ru) * amp * 0.35 * KB * g_ * (1 - dors*0.5))
            # dorsal crease just proximal to PIP / DIP knuckle
            for (sj, amp, wid) in ([(js[1] - 0.055*L, 0.00055, 0.022*L), (js[2] - 0.04*L, 0.0004, 0.018*L)] if f != 'thumb' else [(js[2] - 0.05*L, 0.0004, 0.02*L)]):
                delta += dn * (-amp * KB * gauss(s, sj, wid) * dors)
            # --- joint creases on the palm side ---
            if f != 'thumb':
                creases = [(js[1], P['pip_crease'], 0.035*L), (js[2], P['dip_crease'], 0.03*L)]
            else:
                creases = [(js[1], P['pip_crease'], 0.04*L), (js[2], P['dip_crease']*0.8, 0.035*L)]
            for (sj, amp, wid) in creases:
                delta += dn * (-amp * KB * gauss(s, sj, wid) * palm)
            # --- nail bed: flatten + raise dorsal distal area, with rim groove ---
            if f != 'thumb':
                ns0 = js[2] + 0.22 * (tip_s - js[2]); ns1 = tip_s - 0.10 * (tip_s - js[2])
            else:
                ns0 = js[2] + 0.18 * (tip_s - js[2]); ns1 = tip_s - 0.10 * (tip_s - js[2])
            if ns0 < s < ns1 + 0.002 and dors > 0.2:
                halfw = 0.0062 if f != 'pinky' else 0.0050
                if f == 'thumb': halfw = 0.0075
                lon = smoothstep(ns0, ns0 + 0.003, s) * (1 - smoothstep(ns1 - 0.002, ns1 + 0.002, s))
                across_w = 1 - smoothstep(halfw * 0.75, halfw * 1.05, abs(ru))
                m = lon * across_w * dors
                # flatten: pull dorsal surface toward a plane
                delta += dn * (P['nail_raise'] * K * m)
                # rim groove around nail edges
                rim_side = gauss(abs(ru), halfw * 1.1, halfw * 0.18) * lon
                rim_base = gauss(s, ns0, 0.0016) * (1 - smoothstep(halfw*0.9, halfw*1.3, abs(ru)))
                delta += dn * (-0.0006 * K * (rim_side + rim_base) * dors)
            delta *= infl
        displ[tuple(g)] = delta

    # ---------- palm: heel, thenar, hypothenar, thumb web ----------
    palm_members = []
    for g in side_groups:
        i = g[0]
        w, fw = region_weights(i, side)
        if w.get(f'hand_{side}', 0) > 0.45 and sum(fw.values()) < 0.5:
            palm_members.append((g, i))
    wrist = HF.h(f'hand_{side}')
    kn = np.mean([HF.h(f'{f}_01_{side}') for f in ['index','middle','ring','pinky']], axis=0)
    palm_len = np.linalg.norm(kn - wrist)
    fwd = (kn - wrist) / palm_len
    for g, i in palm_members:
        p = vco(i)
        n = np.array(me.vertices[i].normal)
        rel = p - wrist
        a = rel.dot(fwd) / palm_len          # 0 wrist .. 1 knuckles
        latv = rel - fwd * rel.dot(fwd)
        acr = HF.across - fwd * HF.across.dot(fwd); acr /= np.linalg.norm(acr)   # toward index/thumb side
        b = latv.dot(acr)
        palm_facing = smoothstep(-0.1, 0.6, -n.dot(HF.dorsal_n))
        d = np.zeros(3)
        # palm heel (hypothenar + heel pad) near wrist on palm side
        heel = gauss(a, 0.25, 0.22) * (1 - smoothstep(0.0, 0.035, b) * 0.3)
        d += HF.palm_n * (0.0016 * K * heel * palm_facing)
        # thenar eminence (thumb base) palm side
        thenar = gauss(a, 0.42, 0.22) * smoothstep(0.005, 0.03, b)
        d += HF.palm_n * (0.0018 * K * thenar * palm_facing)
        PCV = float(os.environ.get('P_palmcrease', 0.0))
        if PCV > 0 and palm_facing > 0:
            bn = np.clip(b / 0.035, -1, 1)
            head = gauss(a - (0.84 - 0.16 * (0.5 + bn * 0.5)), 0.0, 0.030) * (1 - smoothstep(0.028, 0.036, b)) * smoothstep(-0.030, -0.022, b)
            life = gauss(b - (0.004 + 0.022 * math.sin(math.pi * np.clip(a, 0.15, 1.0) * 0.9)), 0.0, 0.030) * smoothstep(0.20, 0.30, a) * (1 - smoothstep(0.90, 0.98, a))
            d += HF.palm_n * (-0.0009 * PCV * (head + life) * palm_facing)
        prev = displ.get(tuple(g), np.zeros(3))
        displ[tuple(g)] = prev + d


    # ---------- wrist: slim near the wrist, with low styloid bumps on the sides ----------
    WRV = float(os.environ.get('P_wrist', 0.0))
    if WRV > 0:
        for g in side_groups:
            i = g[0]
            p = vco(i)
            w = W[i]
            hw = w.get(f'hand_{side}', 0) + w.get(f'lowerarm_{side}', 0)
            if hw < 0.6 or sum(w.get(f'{ff}_0{j}_{side}',0.0) for ff in FINGERS for j in (2,3,4)) > 0.3:
                continue
            rel = p - wrist
            a = rel.dot(fwd) / palm_len
            m = gauss(a, -0.02, 0.20) * (1 - smoothstep(0.25, 0.45, a))
            radial = rel - fwd * rel.dot(fwd)
            rl = np.linalg.norm(radial)
            if rl < 1e-6: continue
            n = np.array(me.vertices[i].normal)
            acr = HF.across - fwd * HF.across.dot(fwd); acr /= np.linalg.norm(acr)
            side_amt = abs(n.dot(acr))
            dd = -radial / rl * (0.0013 * WRV * m * (0.6 + 0.4*(1-side_amt)))
            dd = dd + radial / rl * (0.0009 * WRV * gauss(a, -0.08, 0.10) * side_amt)
            prev = displ.get(tuple(g), np.zeros(3))
            displ[tuple(g)] = prev + dd

# apply
for g, dlt in displ.items():
    for i in g:
        co = vco(i) + dlt
        if basis:
            basis.data[i].co = co
            for kb in me.shape_keys.key_blocks[1:]:
                pass
        else:
            me.vertices[i].co = co
# shape keys are stored relative to basis in Blender; facial keys don't touch hands, keep as is.
me.update()
if len(args) > 3:
    json.dump(nail_info, open(args[3], 'w'))
print("STATS", json.dumps(stats, default=float))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
