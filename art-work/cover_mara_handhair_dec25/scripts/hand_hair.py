import bpy, sys, math, random, os
import numpy as np
from mathutils import Vector
HERE = '/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25'
sys.path.append(HERE + '/scripts')
from common import *
from hair_build import Frame, hair_mat, add_curves, taper
from surf import Surf

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default=None):
    for a in ARGS:
        if a.startswith(name + '='):
            return a.split('=', 1)[1]
    return default

P = dict(
    # hairline height (local z above eye line) as function of azimuth a (deg, 0=front, 180=back)
    line=[(0, 0.050), (25, 0.049), (45, 0.040), (60, 0.022), (75, -0.004), (90, -0.020),
          (105, -0.012), (125, -0.030), (150, -0.070), (180, -0.092)],
    cap_off=0.0050, cap_thick=0.0025,
    strand_n=7000, strand_r=0.00040,
    bang_locks=17, bang_per_lock=110, part=0.010,
    bun_n=2600, fly_n=26,
    color=(0.030, 0.017, 0.011),
)
for a in ARGS:
    if a.startswith('set:'):
        k, v = a[4:].split('=')
        P[k] = eval(v)

def zline(a_deg):
    pts = P['line']
    a = abs(a_deg)
    for (a0, z0), (a1, z1) in zip(pts[:-1], pts[1:]):
        if a0 <= a <= a1:
            t = (a - a0) / (a1 - a0)
            t = t * t * (3 - 2 * t)
            return z0 + (z1 - z0) * t
    return pts[-1][1]

def dark_mat(name, col, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.35
    return m

def build():
    rng = random.Random(11)
    nrng = np.random.default_rng(11)
    F = Frame('Mara')
    for nm in ('Mara_HairCards', 'Mara_Hair'):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    body = bpy.data.objects['Mara_Body']
    bun = bpy.data.objects['Mara_HairBun']
    m = bun.modifiers.new('cover_sub', 'SUBSURF'); m.levels = 2; m.render_levels = 2
    for p in bun.data.polygons: p.use_smooth = True
    bpy.context.view_layer.update()
    Vb, Tb, Nb, _ = eval_mesh(body)
    S = Surf(Vb, Tb)
    Vbun, Tbun, _, _ = eval_mesh(bun)
    SB = Surf(Vbun, Tbun)
    bun_c = Vbun.mean(0)
    HC = np.array([0.0, -0.060, 0.012])  # local head centre
    HCw = F.W(HC)[0]

    def surf_dir(d):
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        loc, nor, idx, dist = S.bvh.ray_cast(Vector(HCw), Vector(F.Wv(d)))
        if loc is None:
            return None, None
        return F.L(np.array(loc))[0], F.Lv(np.array(nor))

    def dir_of(theta, phi):
        # theta from straight up, phi azimuth (0 front, + toward +x)
        return np.array([math.sin(theta) * math.sin(phi), math.sin(theta) * math.cos(phi), math.cos(theta)])

    # theta_max(phi): where surface z crosses hairline
    def theta_max(phi):
        a = math.degrees(phi)
        zl = zline(a)
        lo, hi = 0.05, 2.6
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            p, n = surf_dir(dir_of(mid, phi))
            if p is None or p[2] < zl:
                hi = mid
            else:
                lo = mid
        return lo

    NT, NP = 40, 160
    phis = np.linspace(-math.pi, math.pi, NP, endpoint=False)
    tmax = np.array([theta_max(ph) for ph in phis])
    # smooth theta_max a little around the ring
    k = np.array([1, 2, 3, 2, 1], float); k /= k.sum()
    tm = tmax.copy()
    for _ in range(3):
        tm = sum(k[j] * np.roll(tm, j - 2) for j in range(5))
    tmax = tm
    print('theta_max front/side/back deg', np.degrees([tmax[0], tmax[NP // 4], tmax[NP // 2]]))

    outer, inner = [], []
    grid = np.zeros((NT + 1, NP), int)
    for i in range(NT + 1):
        s = i / NT
        for j, ph in enumerate(phis):
            th = max(1e-3, s * tmax[j])
            p, n = surf_dir(dir_of(th, ph))
            if p is None:
                p = HC + dir_of(th, ph) * 0.09; n = dir_of(th, ph)
            n = n / (np.linalg.norm(n) + 1e-9)
            # volume: fuller on crown, taper to edge
            off = P['cap_off'] * (0.55 + 0.45 * math.sin(min(1, s) * math.pi / 2 * 1.0)) 
            edge_taper = 1.0 - 0.55 * s ** 6
            off *= edge_taper
            # extra fullness at back of crown where hair gathers
            grid[i, j] = len(outer)
            outer.append(p + n * off)
            inner.append(p + n * max(0.0006, off - P['cap_thick'] - 0.002))
    vertsL = outer + inner
    no = len(outer)
    faces = []
    for i in range(NT):
        for j in range(NP):
            j2 = (j + 1) % NP
            a, b, c, d = grid[i, j], grid[i, j2], grid[i + 1, j2], grid[i + 1, j]
            faces.append((a, b, c, d))
            faces.append((no + a, no + d, no + c, no + b))
    # rim at hairline
    for j in range(NP):
        j2 = (j + 1) % NP
        a, b = grid[NT, j], grid[NT, j2]
        faces.append((a, no + a, no + b, b))
    # collapse crown ring to avoid degenerate? theta starts at ~0 so first ring tiny; fine.
    me = bpy.data.meshes.new('Mara_HandCap')
    me.from_pydata([tuple(v) for v in F.W(np.array(vertsL))], [], faces)
    me.update()
    cap = bpy.data.objects.new('Mara_HandCap', me)
    bpy.context.scene.collection.objects.link(cap)
    for p in me.polygons: p.use_smooth = True
    sub = cap.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    cap.data.materials.append(dark_mat('Hand_HairCap', tuple(c * 0.55 for c in P['color']), 0.6))
    bpy.context.view_layer.update()

    # cap surface for strand placement (outer only)
    Vc, Tc, _, _ = eval_mesh(cap)
    SC = Surf(Vc, Tc)

    def on_cap_param(s, phi, extra=0.0):
        """point on cap outer surface at fraction s of way from crown to hairline"""
        j = int(round((phi + math.pi) / (2 * math.pi) * NP)) % NP
        # interpolate tmax between neighbours
        th = max(1e-3, s * tmax[j])
        p, n = surf_dir(dir_of(th, phi))
        if p is None: return None, None
        n = n / np.linalg.norm(n)
        loc, nor, dist = SC.closest(F.W(p)[0])
        return np.array(loc) + np.array(nor) * extra, np.array(nor)

    smat = hair_mat('Hand_HairStrand', P['color'], 0.30)
    h = [n for n in smat.node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'][0]
    h.inputs['Coat'].default_value = 0.08
    h.inputs['Melanin'].default_value = 0.95
    strands, radii = [], []

    # ---------- scalp strands: from crown/front, swept back toward the bun ----------
    bunL = F.L(bun_c)[0]
    made = 0
    tries = 0
    while made < P['strand_n'] and tries < P['strand_n'] * 3:
        tries += 1
        s0 = rng.random() ** 0.7
        phi = rng.uniform(-math.pi, math.pi)
        p, n = on_cap_param(s0, phi, rng.uniform(0.0003, 0.0016))
        if p is None: continue
        npts = 16
        # direction: toward bun, projected
        pts = [p]
        q = p.copy()
        total = 0.0
        wig_ph = rng.uniform(0, 6.28); wig_amp = rng.uniform(0.05, 0.18)
        for k2 in range(npts - 1):
            loc, nor, dist = SC.closest(q)
            d = bun_c - loc
            # front strands: go back over crown; use a guide that goes up/back first if in front
            Lq = F.L(loc)[0]
            if Lq[1] > -0.02 and np.dot(d, F.fwd) < 0:
                pass
            lat = np.cross(d, nor)
            lat /= (np.linalg.norm(lat) + 1e-9)
            d = d + lat * wig_amp * math.sin(wig_ph + k2 * 0.9) * np.linalg.norm(d)
            t = d - nor * np.dot(d, nor)
            t /= (np.linalg.norm(t) + 1e-9)
            step = 0.0075
            q = loc + t * step
            loc2, nor2, _ = SC.closest(q)
            # if we walked off the cap onto skin (below hairline), stop
            Lc = F.L(loc2)[0]
            az = math.degrees(math.atan2(Lc[0], Lc[1] - HC[1]))
            on_bun = np.linalg.norm(loc2 - bun_c) < 0.055
            if Lc[2] < zline(az) - 0.004 and not on_bun and dist < 0.01:
                break
            pts.append(loc2 + nor2 * (0.0006 + rng.uniform(0, 0.0004)))
            q = loc2
            if np.linalg.norm(loc2 - bun_c) < 0.03:
                break
        if len(pts) < 3: continue
        pts = np.array(pts)
        strands.append(pts)
        radii.append(taper(len(pts), P['strand_r'] * rng.uniform(0.85, 1.15), P['strand_r'] * 0.35))
        made += 1
    print('scalp strands', made)

    # ---------- bangs: shaped locks ----------
    # forehead surface helper: given x and z, find skin point on front of face
    def face_front(x, z):
        o = F.W([x, 0.30, z])[0]
        loc, nor, idx, dist = S.bvh.ray_cast(Vector(o), Vector(F.Wv(np.array([0, -1.0, 0]))))
        if loc is None: return None, None
        return np.array(loc), np.array(nor)

    nl = P['bang_locks']
    part = P['part']
    lock_x = np.linspace(-0.064, 0.064, nl)
    bang_count = 0
    for li, cx in enumerate(lock_x):
        u = cx / 0.064  # -1..1
        sgn = 1.0 if cx > part else -1.0
        side = abs(cx - part) / 0.07
        # tip height: uneven; shorter near the part, longer wisps toward temples
        tip_z = 0.036 - 0.020 * min(1.0, side) ** 1.3
        tip_z += [0.004, -0.006, 0.002, -0.003, 0.006, -0.004, 0.0, -0.007, 0.003, 0.005, -0.002, -0.006, 0.004, -0.003, 0.001, -0.005, 0.003][li % 17]
        if abs(u) > 0.85:
            tip_z -= 0.012  # longer face-framing pieces at the temples
        sweep = sgn * (0.006 + 0.020 * min(1.0, side))
        lock_w = 0.0095
        for k2 in range(P['bang_per_lock']):
            fx = rng.uniform(-1, 1)
            x0 = cx + fx * lock_w * 0.5
            # root starts back on the covered crown
            root_s = rng.uniform(0.62, 0.80)
            phi0 = math.atan2(x0, 0.075)
            # map x to phi on front: use direction
            pr, nr = on_cap_param(root_s, phi0, 0.0012 + 0.0012 * (1 - abs(fx)))
            if pr is None: continue
            npts = 18
            pts = []
            ztip = tip_z + rng.uniform(-0.004, 0.004) + 0.004 * abs(fx) ** 2
            Lr = F.L(pr)[0]
            ztop = Lr[2]
            for q in range(npts):
                t = q / (npts - 1)
                if t < 0.28:
                    # travel forward along the cap from root to just past the front hairline
                    tt = t / 0.28
                    s = root_s + (1.0 - root_s) * tt + 0.0
                    pp, nn = on_cap_param(min(s, 1.0), phi0, 0.0014 + 0.0010 * (1 - abs(fx)))
                    if pp is None: pp = pr
                    pts.append(pp)
                    continue
                tt = (t - 0.28) / 0.72
                z = 0.050 + (ztip - 0.050) * tt ** 0.95
                x = x0 + sweep * tt ** 1.3 + fx * lock_w * 0.35 * (1 - 0.5 * tt)
                fp, fn = face_front(x, z)
                if fp is None:
                    fp = pts[-1]; fn = F.fwd
                # locks lie on forehead; middle of lock thicker; tips lift slightly
                off = 0.0026 + 0.0016 * (1 - abs(fx)) * math.sin(min(1, tt * 1.4) * math.pi / 2) + 0.0012 * tt ** 3
                # curve the lock: centre strands ride a touch higher
                pts.append(fp + fn * off)
            pts = np.array(pts)
            strands.append(pts)
            radii.append(taper(npts, 0.00042, 0.00005, 1.8))
            bang_count += 1
    print('bang strands', bang_count)

    # ---------- bun strands: swirl, close to surface ----------
    bm = 0
    while bm < P['bun_n']:
        smp = SB.sample(rng)
        if smp is None: break
        p, n = smp
        if np.dot(n, p - bun_c) < 0: continue
        axis = F.fwd
        rel = p - bun_c
        tang = np.cross(axis, rel)
        if np.linalg.norm(tang) < 1e-6: tang = F.right
        tang /= np.linalg.norm(tang)
        if rng.random() < 0.5: tang = -tang
        ln = rng.uniform(0.05, 0.10)
        npts = 12
        pts = []
        q = p.copy()
        for k2 in range(npts):
            loc, nor, dist = SB.closest(q)
            pts.append(loc + nor * rng.uniform(0.0006, 0.0022))
            rel = loc - bun_c
            t = np.cross(axis, rel)
            if np.dot(t, tang) < 0: t = -t
            t /= (np.linalg.norm(t) + 1e-9)
            t = t + axis * rng.uniform(-0.25, 0.25)
            t = t - nor * np.dot(t, nor)
            t /= (np.linalg.norm(t) + 1e-9)
            q = loc + t * ln / (npts - 1)
        strands.append(np.array(pts))
        radii.append(taper(npts, P['strand_r'], 0.0001))
        bm += 1
    print('bun strands', bm)

    # ---------- a few flyaways ----------
    fl = 0
    for i in range(P['fly_n']):
        if rng.random() < 0.6:
            s0 = rng.uniform(0.2, 0.9); phi = rng.uniform(-math.pi, math.pi)
            p, n = on_cap_param(s0, phi, 0.001)
        else:
            smp = SB.sample(rng)
            if smp is None: continue
            p, n = smp
        ln = rng.uniform(0.015, 0.040)
        npts = 8
        d = n * rng.uniform(0.4, 0.8) + F.up * rng.uniform(0.0, 0.6) + F.right * rng.uniform(-0.4, 0.4) - F.fwd * rng.uniform(0.0, 0.5)
        d /= np.linalg.norm(d)
        pts = [p]
        for k2 in range(npts - 1):
            d = d + (-F.up) * 0.10 + np.array([rng.uniform(-0.05, 0.05) for _ in range(3)])
            d /= np.linalg.norm(d)
            pts.append(pts[-1] + d * ln / (npts - 1))
        strands.append(np.array(pts))
        radii.append(taper(npts, 0.00018, 0.00002))
        fl += 1
    print('flyaways', fl)
    add_curves('Mara_HandHair', strands, radii, smat)

    bun.data.materials.clear()
    bun.data.materials.append(dark_mat('Hand_Bun', tuple(c * 0.6 for c in P['color']), 0.55))
    return F

def setup_render(F):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.samples = int(arg('samples', '40')); sc.cycles.use_denoising = True
    sc.render.resolution_x = int(arg('rx', '640')); sc.render.resolution_y = int(arg('ry', '740'))
    sc.view_settings.view_transform = 'AgX'
    c = Vector(F.c)
    def area(name, loc, energy, size, color):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new(name, ld); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_euler = (c - lo.location).normalized().to_track_quat('-Z', 'Y').to_euler()
    area('key', c + Vector((0.9, -1.1, 0.7)), 90, 1.0, (1, 0.86, 0.72))
    area('fill', c + Vector((-1.0, -1.0, 0.1)), 18, 1.6, (0.68, 0.8, 1))
    area('rim', c + Vector((-0.3, 1.0, 0.8)), 160, 0.7, (0.8, 0.88, 1))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.04, 0.06, 0.10, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    return sc

def render_views(F, tag, views):
    sc = setup_render(F)
    c = Vector(F.c)
    c2 = c + Vector((0, 0, 0.035))
    dirs = {'front': Vector((0, -1, 0)), 'tq': Vector((0.62, -0.78, 0.05)).normalized(),
            'back': Vector((0.35, 0.93, 0.12)).normalized(), 'side': Vector((1, -0.05, 0)).normalized()}
    for v in views:
        cam_d = bpy.data.cameras.new('cam_' + v); cam = bpy.data.objects.new('cam_' + v, cam_d)
        sc.collection.objects.link(cam)
        cam_d.lens = 85
        cam.location = c2 + dirs[v] * 0.85
        cam.rotation_euler = (c2 - cam.location).normalized().to_track_quat('-Z', 'Y').to_euler()
        sc.camera = cam
        sc.render.filepath = f'{HERE}/work/{tag}_{v}.png'
        bpy.ops.render.render(write_still=True)
        print('rendered', sc.render.filepath)

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig, objs = import_char(HERE + '/models/mara_src_v11fix.glb', 'Mara')
    F = build()
    tag = arg('tag', 'h1')
    views = arg('views', 'front').split(',')
    render_views(F, tag, views)
    if arg('save', '0') == '1':
        bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/work/mara_handhair_{tag}.blend')
