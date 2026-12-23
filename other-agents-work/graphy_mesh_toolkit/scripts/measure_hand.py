#!/usr/bin/env python3
"""Score a hand mesh against anatomical shape targets.

Input: an .npz made by export_hands.py (hands + rig joints). The MPFB base hand npz
       was built from reference_mesh/mpfb_base_hand_r_joints.json.
Output: reports/<name>.json, reports/<name>.txt and renders/<name>_profiles.png

Run:
  blender -b -P scripts/export_hands.py -- <copy.blend> inputs/<name>.hands.npz
  python3 scripts/measure_hand.py inputs/<name>.hands.npz --name <name>

Metrics (per finger, averaged over index/middle/ring/pinky unless noted):
  pip_bead, dip_bead : knuckle bump prominence = how far the finger's half-thickness at the
                      joint rises above the straight line between the thinner spots on either
                      side, divided by finger thickness. 0 = smooth shaft, high = bead.
  bead_width        : half-width prominence at the same joints (beads bulge sideways too).
  mcp_knuckle       : dorsal rise of the knuckle row on the back of the hand just behind the
                      finger base, relative to the back of the hand, / palm length.
  tip_fullness      : mean finger radius at 88-94% of finger length / radius at 78%.
                      Higher = fuller, rounder tip; lower = tip narrowing to a point.
  tip_point_pos     : where the tip radius falls to 40% of its 78% value (fraction of length).
                      Smaller = the tip narrows earlier (pointier).
  taper             : radius at 80% / radius at 40%. ~0.75-0.9 is a gentle even taper.
  palm_pad          : palm-side depth of the thenar (thumb) pad and hypothenar (pinky) pad
                      relative to the palm centre, / palm length.
Targets are heuristics taken from the look of Issac's reference (soft low knuckles, rounded
tips, gentle taper, full palm pads). They are guides for judging, not anatomy measurements.
"""
import sys, os, json, argparse
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import handmesh as HM

ROOT = '/workspace/graphy_mesh_toolkit'
FOUR = ['index', 'middle', 'ring', 'pinky']

TARGETS = {
    # key: (low, high, what the range means)
    'pip_bead':     (0.00, 0.05, 'soft PIP knuckle, not a bead'),
    'dip_bead':     (0.00, 0.04, 'soft DIP knuckle, not a bead'),
    'bead_width':   (0.00, 0.04, 'no sideways bead bulge at joints'),
    'shaft_dip':    (0.00, 0.06, 'shaft between joints not pinched / flattened'),
    'tip_fullness': (0.72, 1.00, 'rounded fingertip that keeps its width'),
    'taper':        (0.72, 0.90, 'gentle even taper from base to tip'),
    'thenar_pad':   (0.06, 0.20, 'full thumb-side palm pad'),
    'hypothenar_pad': (0.03, 0.15, 'full pinky-side palm pad'),
}

def smooth(a, k=3):
    if k <= 1: return a
    ker = np.ones(k) / k
    return np.convolve(np.pad(a, (k//2,), mode='edge'), ker, mode='valid')

def prominence(t, y, tj, half_win=0.13, gap=0.035):
    """peak near tj minus the straight line joining the minima on each side."""
    near = np.abs(t - tj) <= 0.05
    if not near.any(): return np.nan, np.nan
    ip = np.where(near)[0][np.argmax(y[near])]
    left = (t >= t[ip] - half_win) & (t <= t[ip] - gap)
    right = (t >= t[ip] + gap) & (t <= t[ip] + half_win)
    if left.sum() == 0 or right.sum() == 0: return np.nan, t[ip]
    il = np.where(left)[0][np.argmin(y[left])]
    ir = np.where(right)[0][np.argmin(y[right])]
    base = np.interp(t[ip], [t[il], t[ir]], [y[il], y[ir]])
    return float(y[ip] - base), float(t[ip])

def valley(t, y, t0, t1):
    """deepest dip of y between t0 and t1 below the line joining its ends."""
    m = (t >= t0) & (t <= t1)
    if m.sum() < 3: return np.nan
    tt = t[m]; yy = y[m]
    line = np.interp(tt, [tt[0], tt[-1]], [yy[0], yy[-1]])
    return float(np.max(line - yy))

def finger_metrics(h, f, nb=120):
    s = h.sections(f, nb=nb)
    t = s['t']
    thick = s['dor'] + s['pal']
    width = s['wu'] + s['wd']
    half_t = thick / 2; half_w = width / 2
    rad = (half_t + half_w) / 2
    ok = ~np.isnan(rad)
    # true tip: last station where radius is still > 8% of shaft radius
    shaft = np.nanmedian(rad[(t > 0.35) & (t < 0.6)])
    valid = ok & (rad > 0.08 * shaft)
    tip_end = t[valid].max() if valid.any() else 1.0
    # rescale t so the mesh tip is 1.0 (bone tail is not always the mesh tip)
    tn = t / tip_end
    joints = s['joints']
    pip_t = joints[1] / tip_end; dip_t = joints[2] / tip_end
    hs = smooth(half_t); hw = smooth(half_w); rr = smooth(rad)
    ref_th = np.nanmedian(thick[(tn > 0.3) & (tn < 0.75)])
    pip_p, pip_at = prominence(tn, hs, pip_t)
    dip_p, dip_at = prominence(tn, hs, dip_t)
    pip_w, _ = prominence(tn, hw, pip_t)
    dip_w, _ = prominence(tn, hw, dip_t)
    dip_shaft = valley(tn, hs, pip_t + 0.05, dip_t - 0.04)
    prox_shaft = valley(tn, hs, 0.22, pip_t - 0.04)
    def at(arr, x): return float(np.interp(x, tn, arr))
    r78 = at(rr, 0.78)
    tip_full = float(np.mean([at(rr, x) for x in (0.88, 0.91, 0.94)]) / r78)
    below = np.where((tn > 0.78) & (rr < 0.4 * r78))[0]
    tip_point = float(tn[below[0]]) if len(below) else 1.0
    taper = float(at(rr, 0.80) / at(rr, 0.40))
    return dict(
        pip_bead=pip_p / ref_th, dip_bead=dip_p / ref_th,
        pip_bead_mm=pip_p * 1000, dip_bead_mm=dip_p * 1000,
        bead_width=float(np.nanmean([pip_w, dip_w]) / ref_th),
        shaft_dip=float(np.nanmax([dip_shaft, prox_shaft]) / ref_th),
        tip_fullness=tip_full, tip_point_pos=tip_point, taper=taper,
        thickness_mm=float(ref_th * 1000), tip_end_frac=float(tip_end),
        pip_t=float(pip_t), dip_t=float(dip_t),
    ), dict(t=tn, half_t=half_t, half_w=half_w, rad=rr, pip=pip_t, dip=dip_t)

def mcp_metrics(h):
    """Dorsal rise of the knuckle heads on the back of the hand, per finger."""
    hf = h.hf; dn = hf['dorsal_n']
    T = h.tri
    out = {}
    for f in FOUR:
        mcp = h.d[f'{h.side}_{f}_chain'][0]
        ch = h.d[f'{h.side}_{f}_chain']
        fd = HM.unit(ch[1] - ch[0])
        prof = []
        xs = np.linspace(-0.035, 0.012, 48)
        for x in xs:
            p = mcp + fd * x
            # start above the surface on the dorsal side and cast toward the palm
            o = p + dn * 0.04
            hit = HM.ray_first_hit(o, -dn, T, 0.08)
            prof.append(np.nan if hit is None else 0.04 - hit)
        prof = np.array(prof)
        ok = ~np.isnan(prof)
        if ok.sum() < 10: out[f] = np.nan; continue
        # baseline: back of hand around 25-35 mm behind the knuckle
        back = np.nanmedian(prof[(xs > -0.035) & (xs < -0.025)])
        kn = np.nanmax(prof[(xs > -0.015) & (xs < 0.006)])
        out[f] = float(kn - back)
    return out

def palm_metrics(h):
    d = h.d; hf = h.hf; wrist = hf['wrist']
    kn = np.mean([d[f'{h.side}_{f}_chain'][0] for f in FOUR], axis=0)
    pl = float(np.linalg.norm(kn - wrist)); fwd = HM.unit(kn - wrist)
    acr = HM.unit(hf['across'] - fwd * hf['across'].dot(fwd))
    tb = d[f'{h.side}_thumb_chain'][0]
    if (tb - wrist).dot(acr) < 0: acr = -acr   # +b = thumb side
    T = h.tri
    def depth(a, b):
        c = wrist + fwd * pl * a + acr * b * pl
        return HM.ray_first_hit(c, hf['palm_n'], T, 0.08)
    def best(a_rng, b_rng):
        vals = [depth(a, b) for a in a_rng for b in b_rng]
        vals = [v for v in vals if v is not None]
        return max(vals) if vals else np.nan
    centre = np.nanmedian([depth(a, b) for a in (0.5, 0.6) for b in (-0.05, 0.0, 0.05)])
    thenar = best((0.25, 0.3, 0.35, 0.4, 0.45), (0.18, 0.22, 0.26, 0.30, 0.34))
    hypo = best((0.3, 0.35, 0.4, 0.45, 0.5, 0.55), (-0.30, -0.26, -0.22, -0.18))
    return dict(palm_len_mm=pl * 1000, palm_centre_mm=centre * 1000,
                thenar_mm=thenar * 1000, hypothenar_mm=hypo * 1000,
                thenar_pad=float((thenar - centre) / pl),
                hypothenar_pad=float((hypo - centre) / pl))

def grade(key, v):
    if v is None or (isinstance(v, float) and np.isnan(v)): return 'n/a'
    lo, hi, _ = TARGETS[key]
    if lo <= v <= hi: return 'ok'
    return 'LOW' if v < lo else 'HIGH'

def analyse(path, side=None):
    d = HM.load(path)
    sides = [s for s in 'lr' if f'{s}_V' in d]
    if side is None: side = 'r' if 'r' in sides else sides[0]
    h = HM.Hand(d, side)
    fingers = {}; profiles = {}
    for f in HM.FINGERS:
        try:
            m, p = finger_metrics(h, f)
            fingers[f] = m; profiles[f] = p
        except Exception as e:
            fingers[f] = {'error': str(e)}
    avg = {}
    for k in ['pip_bead', 'dip_bead', 'bead_width', 'shaft_dip', 'tip_fullness', 'tip_point_pos', 'taper']:
        vals = [fingers[f][k] for f in FOUR if k in fingers[f]]
        avg[k] = float(np.nanmean(vals)) if vals else float('nan')
    mcp = mcp_metrics(h)
    avg['mcp_knuckle_mm'] = float(np.nanmean(list(mcp.values()))) * 1000
    palm = palm_metrics(h)
    avg['thenar_pad'] = palm['thenar_pad']; avg['hypothenar_pad'] = palm['hypothenar_pad']
    grades = {k: grade(k, avg.get(k)) for k in TARGETS}
    return dict(source=path, side=side, average=avg, grades=grades, fingers=fingers, mcp_mm={k: v*1000 for k, v in mcp.items()}, palm=palm), profiles

def fmt_report(name, R):
    L = [f'Hand check: {name}  (side {R["side"]})', f'  source: {R["source"]}', '']
    L.append('  %-15s %8s   %-12s %s' % ('metric', 'value', 'target', 'grade'))
    for k, (lo, hi, what) in TARGETS.items():
        v = R['average'].get(k, float('nan'))
        L.append('  %-15s %8.3f   %.2f..%.2f    %-4s  %s' % (k, v, lo, hi, R['grades'][k], what))
    L.append('  %-15s %8.2f   (mm, dorsal rise of knuckle row vs back of hand)' % ('mcp_knuckle_mm', R['average']['mcp_knuckle_mm']))
    L.append('')
    L.append('  per finger:')
    L.append('  %-7s %8s %8s %8s %8s %8s %8s %8s' % ('finger', 'pip_bead', 'dip_bead', 'bead_w', 'shaft', 'tip_full', 'tip_pt', 'taper'))
    for f, m in R['fingers'].items():
        if 'error' in m: L.append(f'  {f}: error {m["error"]}'); continue
        L.append('  %-7s %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f %8.3f' % (f, m['pip_bead'], m['dip_bead'], m['bead_width'], m['shaft_dip'], m['tip_fullness'], m['tip_point_pos'], m['taper']))
    p = R['palm']
    L.append('')
    L.append('  palm: length %.1f mm, centre depth %.1f mm, thenar %.1f mm, hypothenar %.1f mm' % (p['palm_len_mm'], p['palm_centre_mm'], p['thenar_mm'], p['hypothenar_mm']))
    return '\n'.join(L)

def plot_profiles(name, profiles, out):
    from PIL import Image, ImageDraw
    W, Hh = 520, 300
    img = Image.new('RGB', (W * 2, Hh * 2 + 30), 'white')
    dr = ImageDraw.Draw(img)
    dr.text((10, 8), f'{name}: finger profiles. blue = half thickness (palm-to-back), red = half width. dashed = PIP / DIP joints', fill='black')
    for i, f in enumerate(FOUR):
        if f not in profiles: continue
        p = profiles[f]
        ox = (i % 2) * W; oy = 30 + (i // 2) * Hh
        t = p['t']; ht = p['half_t'] * 1000; hw = p['half_w'] * 1000
        ymax = max(12.0, np.nanmax(ht[(t > 0.2)]) * 1.15, np.nanmax(hw[(t > 0.2)]) * 1.15)
        def X(tt): return ox + 40 + tt * (W - 60)
        def Y(v): return oy + Hh - 30 - v / ymax * (Hh - 60)
        dr.rectangle([ox + 40, oy + 20, ox + W - 20, oy + Hh - 30], outline='gray')
        for g in range(0, int(ymax) + 1, 2):
            dr.line([ox + 36, Y(g), ox + 40, Y(g)], fill='gray'); dr.text((ox + 18, Y(g) - 5), str(g), fill='gray')
        for tt in np.arange(0, 1.01, 0.1):
            dr.line([X(tt), oy + Hh - 30, X(tt), oy + Hh - 26], fill='gray'); dr.text((X(tt) - 8, oy + Hh - 24), '%.1f' % tt, fill='gray')
        for jt in (p['pip'], p['dip']):
            for yy in range(int(oy + 20), int(oy + Hh - 30), 6):
                dr.line([X(jt), yy, X(jt), yy + 3], fill='black')
        m = t >= 0.15
        pts = [(X(a), Y(b)) for a, b in zip(t[m], ht[m]) if not np.isnan(b)]
        if len(pts) > 1: dr.line(pts, fill=(30, 60, 200), width=2)
        pts = [(X(a), Y(b)) for a, b in zip(t[m], hw[m]) if not np.isnan(b)]
        if len(pts) > 1: dr.line(pts, fill=(200, 40, 40), width=2)
        dr.text((ox + 46, oy + 24), f, fill='black')
    img.save(out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('npz')
    ap.add_argument('--name', default=None)
    ap.add_argument('--side', default=None)
    ap.add_argument('--outdir', default=os.path.join(ROOT, 'reports'))
    a = ap.parse_args()
    name = a.name or os.path.basename(a.npz).replace('.hands.npz', '').replace('.npz', '')
    R, profiles = analyse(a.npz, a.side)
    os.makedirs(a.outdir, exist_ok=True)
    txt = fmt_report(name, R)
    open(os.path.join(a.outdir, f'{name}.txt'), 'w').write(txt + '\n')
    json.dump(R, open(os.path.join(a.outdir, f'{name}.json'), 'w'), indent=1, default=float)
    pout = os.path.join(ROOT, 'renders', f'{name}_profiles.png')
    plot_profiles(name, profiles, pout)
    print(txt)
    print('profiles:', pout)

if __name__ == '__main__':
    main()
