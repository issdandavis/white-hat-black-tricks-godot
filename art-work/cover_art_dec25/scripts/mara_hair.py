import bpy, math, random, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from hair_build import *

P = dict(
    scalp_n=9000, scalp_len=0.16, r_root=0.00042, r_tip=0.00012,
    bang_n=2600, bang_len=0.058, fly_n=260,
    bun_n=3500, color=(0.030, 0.017, 0.011), rough=0.27,
)

def build_mara_hair(seed=7, prm=None):
    prm = {**P, **(prm or {})}
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    F = Frame('Mara')
    for nm in ('Mara_HairCards',):
        bpy.data.objects[nm].hide_render = True
    hair = bpy.data.objects['Mara_Hair']
    bun = bpy.data.objects['Mara_HairBun']
    body = bpy.data.objects['Mara_Body']
    # smooth bun & shell
    for ob, lv in ((bun, 2), (hair, 1)):
        m = ob.modifiers.new('cover_sub', 'SUBSURF'); m.levels = lv; m.render_levels = lv
        for p in ob.data.polygons: p.use_smooth = True
    bpy.context.view_layer.update()
    Vh, Th, Nh, _ = eval_mesh(hair)
    Vb, Tb, Nb, _ = eval_mesh(bun)
    Vs, Ts, Ns, _ = eval_mesh(body)
    SH = Surf(Vh, Th); SB = Surf(Vb, Tb); SS = Surf(Vs, Ts)
    bun_c = Vb.mean(0)
    bunL = F.L(bun_c)[0]
    mat = hair_mat('Cover_Hair_Strand_Mara', prm['color'], prm['rough'])
    _h = [n for n in mat.node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'][0]
    _h.inputs['Coat'].default_value = 0.05
    _h.inputs['Melanin'].default_value = 0.95
    # combined collision surface: hair shell + bun + head skin (for bangs)
    strands, radii = [], []
    HL = F.L(Vh)

    # ---------- scalp strands combed back into bun ----------
    def dir_back(loc, s):
        L = F.L(loc)[0]
        tgt = bun_c
        d = tgt - loc
        # add slight sideways sweep so strands wrap
        return d
    made = 0; tries = 0
    while made < prm['scalp_n'] and tries < prm['scalp_n'] * 4:
        tries += 1
        smp = SH.sample(rng)
        if smp is None: break
        p, n = smp
        L = F.L(p)[0]
        # skip underside of shell if normals point inward: check normal outward from head centre
        if np.dot(n, p - F.W([0, -0.07, 0.0])[0]) < 0:
            continue
        dist = np.linalg.norm(bun_c - p)
        length = min(prm['scalp_len'], dist * rng.uniform(0.75, 1.05)) + 0.01
        npts = 14
        wig_ph = rng.uniform(0, 6.28); wig_amp = rng.uniform(0.0004, 0.0016); wig_f = rng.uniform(1.5, 3.5)
        side = F.right * (1 if L[0] > 0 else -1)
        def dfn(loc, s, wig_ph=wig_ph, wig_amp=wig_amp, wig_f=wig_f):
            d = bun_c - loc
            d = d / (np.linalg.norm(d) + 1e-9)
            # sideways wave
            lat = np.cross(d, F.up)
            return d + lat * 0.25 * math.sin(wig_ph + s * wig_f * 6.28)
        base_off = rng.uniform(0.0008, 0.0032)
        pts = trace_on_surface(SH, p, dfn, length, npts, lambda s, b=base_off: b * (1 - 0.3 * s) + 0.0004)
        # once strand reaches bun area, let it ride onto bun: if close to bun, lift
        strands.append(pts)
        radii.append(taper(len(pts), prm['r_root'] * rng.uniform(0.8, 1.2), prm['r_tip']))
        made += 1
    print('scalp strands', made)

    # ---------- bangs ----------
    # front hairline = outer boundary vertices on the front half, ordered by x
    from collections import Counter, defaultdict
    cnt = Counter()
    for t in Th:
        for a_, b_ in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            cnt[(min(a_, b_), max(a_, b_))] += 1
    adj = defaultdict(set)
    for (a_, b_), n_ in cnt.items():
        if n_ == 1:
            adj[a_].add(b_); adj[b_].add(a_)
    seen = set(); comps = []
    for s0 in list(adj):
        if s0 in seen: continue
        comp = [s0]; seen.add(s0); st = [s0]
        while st:
            x_ = st.pop()
            for y_ in adj[x_]:
                if y_ not in seen:
                    seen.add(y_); comp.append(y_); st.append(y_)
        comps.append(comp)
    outer = max(comps, key=len)
    OL = F.L(Vh[outer])
    front_ids = [outer[i] for i in range(len(outer)) if OL[i, 1] > -0.03 and OL[i, 2] > 0.0]
    FL = F.L(Vh[front_ids])
    order = np.argsort(FL[:, 0])
    line_x = FL[order, 0]; line_pts = Vh[front_ids][order]
    def hairline_at(x):
        x = float(np.clip(x, line_x[0], line_x[-1]))
        j = int(np.searchsorted(line_x, x))
        j = min(max(j, 1), len(line_x) - 1)
        t = (x - line_x[j - 1]) / max(line_x[j] - line_x[j - 1], 1e-9)
        return line_pts[j - 1] * (1 - t) + line_pts[j] * t
    print('hairline x range', line_x[0].round(3), line_x[-1].round(3), 'n', len(line_x))
    # clumps
    ncl = prm.get('bang_clumps', 26)
    clump_x = np.linspace(-0.066, 0.066, ncl) + nrng.uniform(-0.002, 0.002, ncl)
    part = prm.get('bang_part', 0.012)
    bangs = 0
    per = max(1, prm['bang_n'] // ncl)
    for ci, cx in enumerate(clump_x):
        side = abs(cx) / 0.066
        sgn = 1.0 if cx > part else -1.0
        # length profile: shorter near the part, longer toward temples, with random variation
        cl_len = prm['bang_len'] * (0.62 + 0.55 * side) * rng.uniform(0.8, 1.15)
        cl_sweep = sgn * (0.25 + 0.55 * side) + rng.uniform(-0.12, 0.12)
        for k in range(per):
            x = cx + rng.gauss(0, 0.0022)
            root = hairline_at(x)
            # roots sit slightly back on the shell so bangs emerge from the hair mass
            root = root - F.fwd * rng.uniform(0.004, 0.014) + F.up * rng.uniform(0.006, 0.016)
            loc, nor, _ = SH.closest(root); root = loc
            ln = cl_len * rng.uniform(0.85, 1.12)
            if rng.random() < 0.15:
                ln *= rng.uniform(0.55, 0.8)
            npts = 12
            sweep = cl_sweep + rng.gauss(0, 0.08)
            lift = rng.uniform(0.0, 0.006)
            off0 = rng.uniform(0.0025, 0.006)
            pts = []
            p = root + nor * 0.001
            step = ln / (npts - 1)
            for j in range(npts):
                s_ = j / (npts - 1)
                locb, norb, db = SS.closest(p)
                loch, norh, dh = SH.closest(p)
                if dh < db - 0.0005 and s_ < 0.3:
                    loc_, nor_ = loch, norh
                else:
                    loc_, nor_ = locb, norb
                off = off0 * (1 - 0.45 * s_) + 0.0008 + lift * s_ * s_
                pts.append(loc_ + nor_ * off)
                d = -F.up * 1.0 + F.fwd * (0.35 * max(0.0, 0.5 - s_)) + F.right * sweep * (0.4 + 0.8 * s_)
                t_ = tangent(d, nor_)
                t_ /= (np.linalg.norm(t_) + 1e-12)
                p = loc_ + t_ * step
            pts = np.array(pts)
            # keep every bang point outside the skin and outside the hair shell
            fixed = []
            for q in pts:
                locb, norb, db = SS.closest(q)
                if np.dot(norb, norb) > 0 and np.dot(q - locb, norb) < 0.0022:
                    q = locb + norb * 0.0022
                loch, norh, dh = SH.closest(q)
                if np.dot(q - loch, norh) < 0.0012 and dh < 0.02:
                    q = loch + norh * 0.0012
                fixed.append(q)
            pts = np.array(fixed)
            strands.append(pts)
            radii.append(taper(len(pts), prm['r_root'] * 0.85, 0.000025, 1.6))
            bangs += 1
    print('bangs', bangs)

    # ---------- bun strands ----------
    bmade = 0
    while bmade < prm['bun_n']:
        smp = SB.sample(rng)
        if smp is None: break
        p, n = smp
        if np.dot(n, p - bun_c) < 0:
            continue
        # swirl around bun axis (fwd axis)
        axis = F.fwd
        rel = p - bun_c
        tang = np.cross(axis, rel)
        if np.linalg.norm(tang) < 1e-6: tang = F.right
        tang /= np.linalg.norm(tang)
        if rng.random() < 0.5: tang = -tang
        drift = rng.uniform(-0.4, 0.4)
        ln = rng.uniform(0.05, 0.11)
        npts = 12
        def dfn(loc, s, tang=tang, drift=drift):
            rel = loc - bun_c
            t = np.cross(axis, rel)
            if np.dot(t, tang) < 0: t = -t
            t /= (np.linalg.norm(t) + 1e-9)
            return t + axis * drift
        off = rng.uniform(0.001, 0.004)
        pts = trace_on_surface(SB, p, dfn, ln, npts, lambda s, b=off: b + 0.0005)
        strands.append(pts)
        radii.append(taper(len(pts), prm['r_root'], prm['r_tip']))
        bmade += 1
    print('bun strands', bmade)

    # ---------- flyaways ----------
    fl = 0
    for i in range(prm['fly_n']):
        kind = rng.random()
        if kind < 0.45:
            smp = SH.sample(rng)
        elif kind < 0.7:
            smp = SB.sample(rng)
        else:
            k = rng.choice(front_ids); smp = (Vh[k], Nh[k])
        if smp is None: continue
        p, n = smp
        ln = rng.uniform(0.02, 0.07)
        npts = 8
        d0 = n * rng.uniform(0.3, 0.9) + F.up * rng.uniform(-0.2, 0.8) + F.right * rng.uniform(-0.6, 0.6) - F.fwd * rng.uniform(-0.3, 0.5)
        d0 /= np.linalg.norm(d0)
        pts = [p + n * 0.001]
        d = d0
        for j in range(npts - 1):
            d = d + (-F.up) * 0.12 + np.array([rng.uniform(-0.1, 0.1) for _ in range(3)])
            d /= np.linalg.norm(d)
            pts.append(pts[-1] + d * ln / (npts - 1))
        strands.append(np.array(pts))
        radii.append(taper(npts, prm['r_root'] * 0.6, 0.00002))
        fl += 1
    print('flyaways', fl)
    ob = add_curves('Mara_CoverHair', strands, radii, mat)
    # base shell material: dark brown, slightly rough
    for ob2, col in ((hair, prm['color']), (bun, prm['color'])):
        m = bpy.data.materials.new('Cover_HairBase_' + ob2.name)
        m.use_nodes = True
        b = m.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (col[0] * 0.8, col[1] * 0.8, col[2] * 0.8, 1)
        b.inputs['Roughness'].default_value = 0.55
        ob2.data.materials.clear(); ob2.data.materials.append(m)
    tie = bpy.data.objects.get('Mara_HairTie')
    return ob
