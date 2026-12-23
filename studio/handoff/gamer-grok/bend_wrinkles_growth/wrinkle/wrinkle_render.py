"""Bend-driven wrinkle prototype (Blender). Renders a hand straight vs bent with procedural crease normals.
blender -b --factory-startup -P wrinkle_render.py -- char_wrinkle.glb joints.json params.json outprefix [poses]
poses: comma list of 'straight', 'half', 'bent', 'extend'
The material reads COLOR_1/COLOR_2 (wrinkle_a/wrinkle_b) baked by bake_wrinkle_attrs.py and 30 joint flexion
angles from the value node 'JointFlex' driven by a frame-change handler that measures the posed bones."""
import bpy, sys, json, math
import numpy as np
from mathutils import Quaternion, Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
CHAR, JOINTS, PARAMS, OUTP = a[:4]
poses = (a[4] if len(a) > 4 else 'straight,bent').split(',')
J = json.load(open(JOINTS)); P = json.load(open(PARAMS))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=CHAR)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
if arm.animation_data: arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.matrix_basis.identity()

# ---------- formula ----------
h = P['h_m']
Ebf = P['E_film_Pa'] / (1 - P['nu_film'] ** 2)
Ebs = P['E_substrate_Pa'] / (1 - P['nu_substrate'] ** 2)
LAM = 2 * math.pi * h * (Ebf / (3 * Ebs)) ** (1 / 3)
EPS_C = 0.25 * (3 * Ebs / Ebf) ** (2 / 3)
print('FORMULA lambda_mm %.3f eps_c %.4f' % (LAM * 1e3, EPS_C))

# ---------- joint flexion measurement ----------
axes = {s: HandAxes(arm, s) for s in 'lr'}
def posed_dir(pb):
    m = arm.matrix_world @ pb.matrix
    return unit(npv(m.to_3x3() @ Vector((0, 1, 0))))
def flexion_raw(jd):
    s = jd['side']
    pb = arm.pose.bones[jd['bone']]
    # proximal direction: parent bone direction (hand for j==1)
    parent = pb.parent
    dp = posed_dir(parent) if parent else unit(np.array(jd['prox_dir']))
    dd = posed_dir(pb)
    palm = axes[s].posed(arm)[1]
    ax = unit(dp + dd)
    pd = palm - ax * np.dot(palm, ax); pd = unit(pd)
    across = unit(np.cross(pd, ax))
    ang = math.atan2(np.dot(np.cross(dp, dd), across), np.dot(dp, dd))
    return ang  # raw signed angle
rest_raw = {}
FLEX_SIGN = {}
bpy.context.view_layer.update()
for jd in J:
    rest_raw[jd['slot']] = flexion_raw(jd)

# calibrate flexion sign per joint: apply +20 deg curl (toward palm) and see the measured sign
for pb in arm.pose.bones: pb.matrix_basis.identity()
for s_ in 'lr':
    set_fingers(arm, s_, {f: [20, 20, 20] for f in ('index', 'middle', 'ring', 'pinky')}, 0, (20, 20, 20, 0))
bpy.context.view_layer.update()
for jd in J:
    d = flexion_raw(jd) - rest_raw[jd['slot']]
    FLEX_SIGN[jd['bone']] = 1.0 if d >= 0 else -1.0
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
print('FLEXSIGN', {k: v for k, v in FLEX_SIGN.items() if k.endswith('_r')})
def flexion(jd):
    # bend of this joint = twist of its bone about its local X axis relative to rest (+X curl bends toward the palm,
    # same convention as poselib.set_fingers). Robust for large bends, unlike direction-based angles.
    pb = arm.pose.bones[jd['bone']]
    q = pb.matrix_basis.to_quaternion()
    return 2.0 * math.atan2(q.x, q.w)
    return flexion_raw(jd) * FLEX_SIGN[jd['bone']]
rest_flex = {jd['slot']: rest_raw[jd['slot']] * FLEX_SIGN[jd['bone']] for jd in J}

flex_img = bpy.data.images.new('JointFlex', 32, 1, float_buffer=True)
me_ = body.data
if 'wrinkle_flex' not in me_.color_attributes:
    me_.color_attributes.new(name='wrinkle_flex', type='FLOAT_COLOR', domain='CORNER')
_slot_loop = None
def update_flex(*_):
    global _slot_loop
    if _slot_loop is None:
        uv_ = me_.uv_layers['UVMap.002']
        arr = np.empty(len(uv_.data) * 2, np.float32); uv_.data.foreach_get('uv', arr)
        _slot_loop = np.floor(arr.reshape(-1, 2)[:, 1] * 32.0 + 1e-3).astype(int)
    lut = np.zeros(33, np.float32)
    px = [0.0] * (32 * 4)
    for jd in J:
        f = flexion(jd) - rest_flex[jd['slot']]
        lut[jd['slot']] = f
    vals = lut[_slot_loop]
    out = np.stack([vals, vals, vals, np.ones_like(vals)], 1).astype(np.float32)
    me_.color_attributes['wrinkle_flex'].data.foreach_set('color', out.ravel())
    me_.update()
    chk = np.empty(len(out) * 4, np.float32); me_.color_attributes['wrinkle_flex'].data.foreach_get('color', chk)
    print('FLEXATTR', me_.color_attributes['wrinkle_flex'].domain, round(float(chk.reshape(-1,4)[:,0].max()), 3), [c.name for c in me_.color_attributes])
    flex_img.update()
    print('SETPIX', [round(v, 3) for v in px[0::4]][15:31], len(flex_img.pixels))
update_flex()

# ---------- material ----------
mat = None
for i, m in enumerate(body.data.materials):
    if m and 'Skin' in m.name and 'Face' not in m.name:
        skin_idx = i; mat = m
mat = mat.copy(); body.data.materials[skin_idx] = mat
nt = mat.node_tree; N_ = nt.nodes; L_ = nt.links
bsdf = next(n for n in N_ if n.type == 'BSDF_PRINCIPLED')
def attr(name):
    n = N_.new('ShaderNodeVertexColor'); n.layer_name = {'wrinkle_b': 'Color.001'}.get(name, name); return n
def math_(op, a_=None, b_=None, c_=None):
    n = N_.new('ShaderNodeMath'); n.operation = op
    for k, v in enumerate((a_, b_, c_)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[k].default_value = v
        else: L_.new(v, n.inputs[k])
    return n.outputs[0]
def sep(sock):
    n = N_.new('ShaderNodeSeparateColor'); L_.new(sock, n.inputs[0]); return n.outputs
def uvn_(name):
    n = N_.new('ShaderNodeUVMap'); n.uv_map = name; return n
def sepuv(sock):
    n = N_.new('ShaderNodeSeparateXYZ'); L_.new(sock, n.inputs[0]); return n.outputs
uva = sepuv(uvn_('UVMap.001').outputs['UV'])
uvb = sepuv(uvn_('UVMap.002').outputs['UV'])
cb = attr('wrinkle_b'); B_ = sep(cb.outputs['Color'])
t = uva[0]
depth = uva[1]
palm = uvb[0]
slot = math_('FLOOR', math_('MULTIPLY', uvb[1], 32.0))
own = B_[0]; half = B_[1]
flex = attr('wrinkle_flex').outputs['Color']
flex = math_('MAXIMUM', flex, 0.0)
# strain = theta * depth_palm / (2*half)
dp = math_('MAXIMUM', depth, 0.0)
zone = math_('MAXIMUM', math_('MULTIPLY', half, 2.0), 0.004)
strain = math_('DIVIDE', math_('MULTIPLY', flex, dp), zone)
strain = math_('MULTIPLY', strain, own)
# amplitude A = h*sqrt(strain/eps_c - 1) if strain > eps_c
ratio = math_('SUBTRACT', math_('DIVIDE', strain, EPS_C), 1.0)
amp = math_('MULTIPLY', h * P['depth_gain'], math_('SQRT', math_('MAXIMUM', ratio, 0.0)))
# envelope around joint: gaussian in t, width half
env = math_('EXPONENT', math_('MULTIPLY', math_('DIVIDE', t, math_('MAXIMUM', half, 0.003)), math_('DIVIDE', t, math_('MAXIMUM', half, 0.003))))
env = math_('POWER', env, -1.0)  # placeholder replaced below
# use exp(-x^2): compute via EXPONENT of negative
neg = math_('MULTIPLY', math_('POWER', math_('DIVIDE', t, math_('MAXIMUM', half, 0.003)), 2.0), -1.0)
env = math_('EXPONENT', neg)
# crease profile: narrow grooves every lambda
phase = math_('DIVIDE', t, LAM)
fr = math_('FRACT', math_('ADD', phase, 0.5))
d = math_('SUBTRACT', fr, 0.5)          # -0.5..0.5 of wavelength
sig = P['crease_sigma_frac']
g = math_('EXPONENT', math_('MULTIPLY', math_('POWER', math_('DIVIDE', d, sig), 2.0), -1.0))  # 1 at crease centre
# slope dg/dt = g * (-2 d /(sig^2 lam))
dgdt = math_('MULTIPLY', g, math_('DIVIDE', math_('MULTIPLY', d, -2.0), sig * sig * LAM))
mask = math_('MULTIPLY', math_('MULTIPLY', env, palm), math_('GREATER_THAN', slot, 0.5))
height = math_('MULTIPLY', math_('MULTIPLY', amp, math_('SUBTRACT', g, 0.0)), mask)  # groove depth
# normal perturbation: use bump node with height = -amp*g
hgt = math_('MULTIPLY', height, -1.0)
bump = N_.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 1.0; bump.inputs['Distance'].default_value = 1.0
L_.new(hgt, bump.inputs['Height'])
if bsdf.inputs['Normal'].links:
    L_.new(bsdf.inputs['Normal'].links[0].from_socket, bump.inputs['Normal'])
L_.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
# slight darkening inside creases
if bsdf.inputs['Base Color'].links:
    src = bsdf.inputs['Base Color'].links[0].from_socket
    mix = N_.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    L_.new(src, mix.inputs[6])
    dark = math_('SUBTRACT', 1.0, math_('MULTIPLY', math_('MULTIPLY', g, mask), math_('MULTIPLY', P['darken'], math_('MINIMUM', math_('DIVIDE', amp, h), 1.0))))
    comb = N_.new('ShaderNodeCombineColor'); 
    for k in range(3): L_.new(dark, comb.inputs[k])
    L_.new(comb.outputs[0], mix.inputs[7]); mix.inputs[0].default_value = 1.0
    L_.new(mix.outputs[2], bsdf.inputs['Base Color'])
# debug outputs
OUT = {'g': g, 'flex': flex, 'strain': strain, 'amp': amp, 'slot': slot, 'palm': palm, 't': t, 'depth': depth}

# ---------- poses ----------
def set_pose(kind, side='r'):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.matrix_basis.identity()
    curls = {
        'straight': {f: [0, 0, 0] for f in ('index', 'middle', 'ring', 'pinky')},
        'half': {f: [25, 35, 15] for f in ('index', 'middle', 'ring', 'pinky')},
        'bent': {f: [45, 70, 35] for f in ('index', 'middle', 'ring', 'pinky')},
        'fist': {f: [75, 95, 60] for f in ('index', 'middle', 'ring', 'pinky')},
        'extend': {f: [-15, -5, 0] for f in ('index', 'middle', 'ring', 'pinky')},
    }[kind]
    th = {'straight': (0, 0, 0, 0), 'half': (10, 15, 8, 0), 'bent': (15, 30, 20, 0), 'fist': (20, 40, 30, 0), 'extend': (0, 0, 0, 0)}[kind]
    for s in 'lr':
        set_fingers(arm, s, curls, 0, th)
    bpy.context.view_layer.update()
    update_flex()

# ---------- scene / camera ----------
for o in bpy.data.objects:
    if o.type == 'MESH' and o is not body and not o.name.lower().startswith(('jules_nail', 'mara_nail')):
        o.hide_render = True
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900; sc.render.resolution_y = 700
sc.view_settings.view_transform = 'AgX'

def hand_frame(side='r'):
    dg = bpy.context.evaluated_depsgraph_get()
    names = [f'{f}_0{j}_{side}' for f in ('index', 'middle', 'ring', 'pinky') for j in (1, 2, 3)]
    pts = [bone_pos(arm, n) for n in names] + [bone_pos(arm, f'{f}_03_{side}', True) for f in ('index', 'middle', 'ring', 'pinky')]
    c = np.mean(pts, axis=0)
    fwd, palm, across = axes[side].posed(arm)
    return c, unit(fwd), unit(palm), unit(across)

def light(loc, energy, size, target):
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = energy; ld.size = size
    lo = bpy.data.objects.new('L', ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.3, 0.3, 0.32, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.5
sc.world = w
lights = []

def render_view(path, view, side='r'):
    c, fwd, palm, across = hand_frame(side)
    if view == 'palm':
        pos = c + palm * 0.32 + fwd * 0.02
    elif view == 'palm34':
        pos = c + palm * 0.24 + across * 0.18 * (1 if side == 'r' else -1) - fwd * 0.05
    elif view == 'back':
        pos = c - palm * 0.32
    elif view == 'inner':
        pos = c + palm * 0.22 - fwd * 0.22 + across * 0.10 * (1 if side == 'r' else -1)
    elif view == 'inner2':
        pos = c + palm * 0.10 - fwd * 0.30
    elif view == 'side':
        pos = c + across * 0.32 * (1 if side == 'r' else -1) + palm * 0.05
    cd = bpy.data.cameras.new('cam'); cd.lens = 85
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
    co.location = pos
    co.rotation_euler = (Vector(c) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    # lights: key from upper side to show relief, fill
    for lo in lights: bpy.data.objects.remove(lo, do_unlink=True)
    lights.clear()
    view_dir = unit(np.array(pos) - c)
    lights.append(light(c + view_dir * 0.3 + np.array([0, 0, 0.35]) + across * 0.25, 6.0, 0.08, c))
    lights.append(light(c + view_dir * 0.4 - across * 0.3, 2.0, 0.6, c))
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('RENDERED', path)
    bpy.data.objects.remove(co, do_unlink=True)

print('FLEXPIX', [round(x, 3) for x in list(flex_img.pixels)[0::4]])
report = {'lambda_mm': LAM * 1e3, 'eps_c': EPS_C, 'poses': {}}
views = (a[5] if len(a) > 5 else 'palm,palm34,back').split(',')
DEBUG = a[6] if len(a) > 6 else ''
if DEBUG:
    em = N_.new('ShaderNodeEmission')
    src = OUT[DEBUG]
    if DEBUG in ('amp', 'depth', 't'): src = math_('MULTIPLY', src, 200.0 if DEBUG == 'amp' else 50.0)
    if DEBUG == 'slot': src = math_('DIVIDE', slot, 30.0)
    L_.new(src, em.inputs['Color'])
    outn = next(n for n in N_ if n.type == 'OUTPUT_MATERIAL')
    L_.new(em.outputs[0], outn.inputs['Surface'])
    print('DEBUGMODE', DEBUG, len(outn.inputs['Surface'].links))
    sc.view_settings.view_transform = 'Standard'
for kind in poses:
    set_pose(kind)
    fl = {jd['bone']: round(math.degrees(flexion(jd) - rest_flex[jd['slot']]), 1) for jd in J if jd['side'] == 'r'}
    report['poses'][kind] = fl
    print('FLEX', kind, json.dumps(fl))
    for v in views:
        render_view(f'{OUTP}_{kind}_{v}.png', v)
json.dump(report, open(OUTP + '_report.json', 'w'), indent=1)
