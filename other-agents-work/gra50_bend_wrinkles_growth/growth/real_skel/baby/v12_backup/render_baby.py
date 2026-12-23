"""Blender driver: real-skeleton growth stages with baby skull + curled baby pose.

blender -b --factory-startup -P render_baby.py -- stages [fit|adult]
blender -b --factory-startup -P render_baby.py -- sequence [fit]
blender -b --factory-startup -P render_baby.py -- seqframes 3,4,5     (re-render missing sequence frames)

Outputs: ../renders/baby/real_baby_{normal,disuse}_<age>.png (fit camera)
         ../renders/baby/realseq_{normal,disuse}_NNN.png
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BABY = HERE
RS = os.path.dirname(HERE)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
sys.argv = sys.argv[:sys.argv.index('--')] + ['--', 'none'] if '--' in sys.argv else sys.argv
src = open(os.path.join(RS, 'grow_real_skeleton.py')).read().split("if MODE in ('stages', 'all'):")[0]
__file__ = os.path.join(RS, 'grow_real_skeleton.py')
exec(src)
sys.path.insert(0, BABY)
from baby_growth import morph_skull, pose_baby, measure, curl_amount, baby_amount, head_fraction, recline_amount

OUTB = os.path.join(RS, 'renders', 'baby'); os.makedirs(OUTB, exist_ok=True)
MODE = ARGS[0] if ARGS else 'stages'
CAM = ARGS[1] if len(ARGS) > 1 else 'fit'

def front_elev(age):
    # lying-on-the-back stages: look straight down from above so the face reads; upright stages: horizontal front
    return 90.0 * float(recline_amount(age))

def get_stage():
    return {o.name: np.array([v.co[:] for v in o.data.vertices]) for o in bpy.data.objects if o.type == 'MESH' and o.name in BASESET}

def put_stage(stage):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name in stage:
            o.data.vertices.foreach_set('co', stage[o.name].astype(np.float32).ravel())
            o.data.update()

def build(data, age, baby=True):
    stature, H = apply_stage(base, data, age)
    info = {'stature': stature, 'height_straight_m': H}
    if baby:
        st = get_stage()
        info.update(morph_skull(st, age))
        info.update(pose_baby(st, age))
        put_stage(st)
        info.update(measure(st))
    return stature, H, info

def bounds():
    # world-space bounds. Cartilage markers are unit spheres (radius 1 m) shrunk by object scale, so
    # local vertex coords made the bounds ~2 m wide and babies rendered tiny in the middle of the frame.
    lo = np.array([1e9] * 3); hi = -lo
    # newly added cartilage markers have a stale matrix_world (identity, scale 1 = 1 m spheres) until the
    # depsgraph is evaluated; the first render of each stage (the front view) was framed on those and
    # came out tiny. Evaluate first.
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type == 'MESH':
            V = np.array([v.co[:] for v in o.data.vertices])
            if len(V) == 0: continue
            M = np.array(o.matrix_world)
            V = V @ M[:3, :3].T + M[:3, 3]
            lo = np.minimum(lo, V.min(0)); hi = np.maximum(hi, V.max(0))
    return lo, hi

def render_cam(sc, path, res, cam='fit', view='front', yaw=0.0, elev=None):
    sc.render.resolution_x, sc.render.resolution_y = res
    ELEV = 0.0 if elev is None else elev
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'
    lo, hi = bounds()
    if cam == 'adult':
        cd.ortho_scale = FRAME_H
        ctr = Vector((0, -0.1, FRAME_H / 2 - 0.10))
    else:
        aspect = res[0] / res[1]
        hgt = hi[2] - lo[2]
        # extent in the view plane
        el = math.radians(ELEV)
        if view == 'side':
            wid = hi[1] - lo[1]; hgt = hi[2] - lo[2]
        else:
            wid = (hi[0] - lo[0]) * abs(math.cos(yaw)) + (hi[1] - lo[1]) * abs(math.sin(yaw))
            # vertical extent in the image = projected height + projected depth along the view
            dep = (hi[1] - lo[1]) * abs(math.cos(yaw)) + (hi[0] - lo[0]) * abs(math.sin(yaw))
            hgt = (hi[2] - lo[2]) * abs(math.cos(el)) + dep * abs(math.sin(el))
        span = max(hgt, wid / aspect) * 1.14
        cd.ortho_scale = span
        ctr = Vector((0.5 * (lo[0] + hi[0]), 0.5 * (lo[1] + hi[1]), 0.5 * (lo[2] + hi[2])))
    co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co)
    # A baby lying on its back has its face pointing up, so a horizontal front camera sees the crown.
    # Pitch the front / three-quarter camera up by ELEV degrees (90 = straight above, looking down);
    # ELEV follows how far the body is tipped onto its back (recline_amount).
    el = math.radians(ELEV)
    if view == 'side': d = Vector((-1, 0, 0))
    else: d = Vector((math.sin(yaw) * math.cos(el), -math.cos(yaw) * math.cos(el), math.sin(el)))
    co.location = ctr + d * 6
    if view != 'side' and yaw != 0.0 and ELEV > 45:
        # 19:30 PT Dec 20: three-quarter from above. With up-reference 'Y', Blender rolls the image by
        # the yaw when the camera looks down steeply (newborn elev 89.8 deg -> rolled 35 deg, the
        # diagonal newborn three-quarter; fetus at exactly 90 took the other branch... same result
        # only because yaw has no effect at exactly 90). Build the orientation explicitly: camera -Z
        # toward the target, camera up = world +Y projected onto the image plane, so the head stays up.
        fwd = (ctr - co.location).normalized()
        up = Vector((0, 1, 0))
        up = up - fwd * up.dot(fwd)
        if up.length < 1e-4: up = Vector((0, 0, 1))
        up.normalize()
        right = fwd.cross(up).normalized()
        up = right.cross(fwd).normalized()
        from mathutils import Matrix
        M = Matrix((right, up, -fwd)).transposed()
        co.rotation_euler = M.to_euler()
    else:
        co.rotation_euler = (ctr - co.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.cameras.remove(cd)

STAGES = [(-0.5, 'fetus ~5 mo'), (0.0, 'newborn'), (0.75, 'crawling ~9 mo'), (1.5, 'walking toddler'),
          (4.0, '4 y'), (8.0, '8 y'), (13.0, '13 y'), (18.0, '18 y adult')]

sc, base = setup()
BASESET = set(base)

if MODE == 'stages':
    info = {}
    for cond, data in (('normal', N), ('disuse', D)):
        for age, lab in STAGES:
            stature, H, inf = build(data, age)
            ms = add_cartilage_markers(base, data, age, stature)
            ev = front_elev(age)
            render_cam(sc, os.path.join(OUTB, 'real_baby_%s_%+.2f.png' % (cond, age)), (520, 900), CAM, elev=ev)
            if age <= 1.5:
                render_cam(sc, os.path.join(OUTB, 'real_baby_%s_%+.2f_side.png' % (cond, age)), (520, 900), CAM, view='side')
                render_cam(sc, os.path.join(OUTB, 'real_baby_%s_%+.2f_tq.png' % (cond, age)), (520, 900), CAM, yaw=math.radians(35), elev=ev)
            clear_markers(ms)
            info['%s_%s' % (cond, age)] = {k: (float(v) if not isinstance(v, str) else v) for k, v in inf.items()}
            print('STAGE', cond, age, json.dumps(info['%s_%s' % (cond, age)]))
    json.dump(info, open(os.path.join(OUTB, 'baby_stages_info.json'), 'w'), indent=1)

if MODE in ('sequence', 'seqframes', 'seqside'):
    seq = os.path.join(OUTB, 'seq'); os.makedirs(seq, exist_ok=True)
    ages = np.linspace(-0.55, 19.0, 80)
    frames = range(80) if MODE == 'sequence' else [int(x) for x in ARGS[1].split(',')]
    infos = {}
    for f in frames:
        age = float(ages[f])
        for cond, data in (('normal', N), ('disuse', D)):
            stature, H, inf = build(data, age)
            ms = add_cartilage_markers(base, data, age, stature)
            render_cam(sc, os.path.join(seq, '%s_%03d.png' % (cond, f)), (440, 800), 'fit', elev=front_elev(age))
            if MODE == 'seqside':   # 20:5x PT Dec 20: side view of the same sequence frame, to check the tuck
                render_cam(sc, os.path.join(seq, '%s_%03d_side.png' % (cond, f)), (520, 900), 'fit', view='side')
            clear_markers(ms)
            infos['%s_%d' % (cond, f)] = {k: float(v) for k, v in inf.items()}
        print('SEQ', f)
    json.dump(infos, open(os.path.join(seq, 'info_%s.json' % MODE), 'w'), indent=1)
print('DONE', MODE)
