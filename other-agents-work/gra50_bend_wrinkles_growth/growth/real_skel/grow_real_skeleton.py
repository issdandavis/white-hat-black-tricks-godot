"""Growth stages on a real adult skeleton (BodyParts3D, CC BY 4.0), driven by the growth simulation.

blender -b --factory-startup -P grow_real_skeleton.py -- [stages|compare|sequence]

- Overall size: simulation stature fraction at that age.
- Proportions: the adult mesh is re-mapped vertically, segment by segment (skull, trunk, thigh, shank, foot),
  to age-typical segment proportions (head ~1/4 of height at birth -> ~1/7.5 adult; legs relatively short in infants).
  The same z-map moves every bone, so joints stay connected.
- Bone thickness: each bone is scaled across its shaft (perpendicular to its long axis) by the simulation's
  bone radius relative to adult, divided by the stature fraction, so loading history controls robustness.
- Growth plates: long-bone ends are marked cartilage-blue while unossified (simulation cartilage fraction).
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
G = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = args[0] if args else 'stages'

N = np.load(os.path.join(G, 'out_normal', 'growth_history.npz'))
D = np.load(os.path.join(G, 'out_disuse', 'growth_history.npz'))
SIM_NAMES = list(N['names'])

# age-typical proportions (approx., standard growth references): head ~1/4 of length at birth, ~1/7.5-1/8 adult;
# leg (hip joint to sole) ~0.30 of stature at birth, ~0.48 adult.
PROP = {  # age: (head fraction of stature, leg fraction)
    -0.6: (0.250, 0.300), -0.25: (0.250, 0.305), 0.0: (0.245, 0.310), 0.75: (0.225, 0.325),
    1.5: (0.210, 0.340), 4.0: (0.180, 0.380), 8.0: (0.155, 0.420), 13.0: (0.140, 0.460),
    18.0: (0.130, 0.480), 25.0: (0.130, 0.480)}
def prop(age):
    ks = sorted(PROP)
    h = np.interp(age, ks, [PROP[k][0] for k in ks]); l = np.interp(age, ks, [PROP[k][1] for k in ks])
    return float(h), float(l)

SOLE, ANKLE, KNEE, HIP, NECK, VERTEX = -0.0705, 0.000, 0.380, 0.830, 1.400, 1.636
ADULT_H = VERTEX - SOLE

def zmap_builder(age, H):
    head_f, leg_f = prop(age)
    a_ank = (ANKLE - SOLE) / ADULT_H; a_knee = (KNEE - SOLE) / ADULT_H; a_hip = (HIP - SOLE) / ADULT_H
    a_neck = (NECK - SOLE) / ADULT_H
    t_ank = a_ank / a_hip * leg_f; t_knee = a_knee / a_hip * leg_f; t_hip = leg_f
    t_neck = 1.0 - head_f
    src = np.array([0.0, a_ank, a_knee, a_hip, a_neck, 1.0]) * ADULT_H + SOLE
    dst = np.array([0.0, t_ank, t_knee, t_hip, t_neck, 1.0]) * H
    return lambda z: np.interp(z, src, dst)

def region_of(name):
    n = name.lower()
    if any(k in n for k in ['frontal', 'parietal', 'occipital', 'temporal', 'sphenoid', 'ethmoid', 'maxilla', 'mandible',
                            'zygomatic', 'nasal', 'lacrimal', 'palatine', 'vomer', 'concha', 'hyoid']): return 'head'
    if any(k in n for k in ['finger', 'thumb', 'metacarpal', 'capitate', 'hamate', 'lunate', 'scaphoid', 'pisiform',
                            'trapez', 'triquetral']): return 'hand_L'
    if any(k in n for k in ['humerus', 'radius', 'ulna']): return 'upperarm_L'
    if any(k in n for k in ['femur', 'patella']): return 'thigh_L'
    if any(k in n for k in ['tibia', 'fibula']): return 'shank_L'
    if any(k in n for k in ['toe', 'metatarsal', 'calcaneus', 'talus', 'cuboid', 'cuneiform', 'navicular', 'sesamoid']): return 'foot_L'
    if 'hip bone' in n or 'sacrum' in n: return 'pelvis'
    return 'spine_mid'

SHELL = {'head', 'pelvis', 'spine_mid'}
LONG = ['humerus', 'radius', 'ulna', 'femur', 'tibia', 'fibula', 'metacarpal', 'metatarsal', 'phalanx', 'clavicle']

def sim_at(data, age):
    return int(np.argmin(abs(data['age'] - age)))

def thickness_factor(data, age, region, stature):
    # skull, pelvis, hands: the sim's radius for these is not a shaft radius, so use the limb/spine bones instead
    region = {'head': 'spine_up', 'pelvis': 'spine_low', 'hand_L': 'finger1_L'}.get(region, region)
    k = sim_at(data, age); i = SIM_NAMES.index(region); ka = sim_at(data, 18.0)
    r = data['radius'][k, i] / N['radius'][ka, i]   # relative to the normal adult
    return float(np.clip(r / max(stature, 0.05), 0.15, 1.6))

def cartilage_frac(data, age):
    k = sim_at(data, age)
    return float(np.mean(data['cartilage'][k]))

def setup():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, 'bp3d_skeleton.blend'))
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'OBJECT'
    sc.display.shading.show_shadows = True; sc.display.shading.show_cavity = True
    sc.display.shading.cavity_type = 'BOTH'
    w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.10, 0.11, 0.13)
    sc.view_settings.view_transform = 'Standard'
    dup = bpy.data.objects.get('FJ3201|Hyoid bone')
    if dup: bpy.data.objects.remove(dup, do_unlink=True)
    base = {}
    for o in bpy.data.objects:
        if o.type == 'MESH':
            base[o.name] = np.array([v.co[:] for v in o.data.vertices])
    return sc, base

BONE_COL = (0.90, 0.85, 0.72, 1.0)
CART_COL = (0.42, 0.68, 0.95, 1.0)

def apply_stage(base, data, age):
    k = sim_at(data, age)
    stature = float(data['stature_frac'][k])
    H = ADULT_H * stature
    zmap = zmap_builder(age, H)
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name not in base: continue
        V = base[o.name].copy()
        tf = thickness_factor(data, age, region_of(o.name), stature)
        if region_of(o.name) in SHELL:
            # skull, jaw, pelvis, ribs, vertebrae, scapulae: plate bones. Scaling them across their own long axis
            # collapsed the skull and pelvis into slivers, so they keep their shape and only change mildly.
            tf = 1.0 - 0.30 * (1.0 - tf)
        c = V.mean(0); X = V - c
        _, _, vt = np.linalg.svd(X, full_matrices=False)
        ax = vt[0]
        along = np.outer(X @ ax, ax)
        perp = X - along
        V2 = c + along + perp * tf
        V2[:, 0] *= stature; V2[:, 1] *= stature
        V2[:, 2] = zmap(V2[:, 2])
        o.data.vertices.foreach_set('co', V2.astype(np.float32).ravel())
        o.data.update()
        o.color = BONE_COL
    return stature, H

def add_cartilage_markers(base, data, age, stature):
    cart = cartilage_frac(data, age)
    made = []
    if cart < 0.12: return made
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name not in base: continue
        nm = o.name.lower()
        if not any(kk in nm for kk in LONG): continue
        V = np.array([v.co[:] for v in o.data.vertices])
        c = V.mean(0); X = V - c
        _, _, vt = np.linalg.svd(X, full_matrices=False); ax = vt[0]
        t = X @ ax
        width = np.percentile(np.linalg.norm(X - np.outer(t, ax), axis=1), 90)
        rad = np.linalg.norm(X - np.outer(t, ax), axis=1)
        for end in (t.min(), t.max()):
            sel = np.abs(t - end) < 0.08 * (t.max() - t.min())
            w_end = float(np.percentile(rad[sel], 85)) if sel.sum() > 3 else width
            p = c + ax * (end - np.sign(end) * w_end * 0.25)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=1.0, location=tuple(p))
            sp = bpy.context.active_object
            f = 0.45 + 0.55 * cart
            sp.scale = (w_end * 1.0 * f, w_end * 1.0 * f, w_end * 0.42 * f)
            sp.rotation_mode = 'QUATERNION'
            sp.rotation_quaternion = Vector(ax).to_track_quat('Z', 'Y')
            sp.color = CART_COL
            made.append(sp)
    return made

def clear_markers(ms):
    for s in ms:
        me = s.data; bpy.data.objects.remove(s, do_unlink=True); bpy.data.meshes.remove(me)

FRAME_H = 1.95
def render(sc, path, res=(520, 900)):
    sc.render.resolution_x, sc.render.resolution_y = res
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'
    cd.ortho_scale = FRAME_H
    co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co)
    ctr = Vector((0, -0.1, FRAME_H / 2 - 0.10))
    co.location = ctr + Vector((0, -1, 0)) * 6
    co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)

STAGES = [(-0.5, 'fetus ~5 mo'), (0.0, 'newborn'), (0.75, 'crawling ~9 mo'), (1.5, 'walking toddler'),
          (4.0, '4 y'), (8.0, '8 y'), (13.0, '13 y'), (18.0, '18 y adult')]

if MODE in ('stages', 'all'):
    sc, base = setup()
    info = {}
    for cond, data in (('normal', N), ('disuse', D)):
        for age, lab in STAGES:
            stature, H = apply_stage(base, data, age)
            ms = add_cartilage_markers(base, data, age, stature)
            render(sc, os.path.join(OUT, 'real_%s_%+.2f.png' % (cond, age)))
            clear_markers(ms)
            info['%s_%s' % (cond, age)] = dict(stature=stature, height_m=H, cartilage=cartilage_frac(data, age))
            print('STAGE', cond, age)
    json.dump(info, open(os.path.join(OUT, 'real_stages_info.json'), 'w'), indent=1)

if MODE in ('sequence', 'all'):
    sc, base = setup()
    seq = os.path.join(OUT, 'seq'); os.makedirs(seq, exist_ok=True)
    ages = np.linspace(-0.55, 19.0, 80)
    for f, age in enumerate(ages):
        for cond, data in (('normal', N), ('disuse', D)):
            stature, H = apply_stage(base, data, age)
            ms = add_cartilage_markers(base, data, age, stature)
            render(sc, os.path.join(seq, '%s_%03d.png' % (cond, f)), res=(440, 800))
            clear_markers(ms)
        print('SEQ', f)
print('DONE', MODE)
