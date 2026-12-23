# Blender 5.3 headless: builds the Dec 16 dorm workbench kit as glb files.
# Everything is authored in GODOT coordinates (Y up, front = +Z, metres) and converted to Blender (Z up, front = -Y)
# so the exported glb lands in Godot with exactly the numbers written here.
# 100% original geometry; textures come from make_textures.py (procedural, original).
import bpy, bmesh, math, sys, os, json, random
from mathutils import Matrix, Vector, Euler, Quaternion
argv = sys.argv[sys.argv.index('--') + 1:]
TEX, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])
os.makedirs(OUT, exist_ok=True)
random.seed(1216)
bpy.ops.wm.read_factory_settings(use_empty=True)
R = math.radians

def G2B(v):
    return Vector((v[0], -v[2], v[1]))

def T(loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    m = Matrix.Translation(Vector(loc)) @ Euler((R(rot[0]), R(rot[1]), R(rot[2])), 'ZXY').to_matrix().to_4x4()
    if scale is not None:
        m = m @ Matrix.Diagonal(Vector((scale[0], scale[1], scale[2], 1)))
    return m

# ---------------- materials ----------------
_img = {}
def img(name, noncolor=False):
    if name in _img:
        return _img[name]
    p = os.path.join(TEX, name)
    i = bpy.data.images.load(p)
    if noncolor:
        i.colorspace_settings.name = 'Non-Color'
    _img[name] = i
    return i

MATS = {}
def mat(name, color=(1, 1, 1), tex=None, rough=0.5, metal=0.0, emit=None, estr=1.0, nstr=1.0, albedo_ext='jpg'):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if tex:
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img(f'{tex}_albedo.{albedo_ext}')
        if tuple(color) != (1, 1, 1):
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0
            nt.links.new(ti.outputs['Color'], mx.inputs[6])
            mx.inputs[7].default_value = (*color, 1)
            nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        else:
            nt.links.new(ti.outputs['Color'], b.inputs['Base Color'])
        op = os.path.join(TEX, f'{tex}_orm.png')
        if os.path.exists(op):
            to = nt.nodes.new('ShaderNodeTexImage'); to.image = img(f'{tex}_orm.png', True)
            sp = nt.nodes.new('ShaderNodeSeparateColor')
            nt.links.new(to.outputs['Color'], sp.inputs['Color'])
            nt.links.new(sp.outputs['Green'], b.inputs['Roughness'])
            nt.links.new(sp.outputs['Blue'], b.inputs['Metallic'])
        npth = os.path.join(TEX, f'{tex}_normal.png')
        if os.path.exists(npth):
            tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img(f'{tex}_normal.png', True)
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr
            nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    MATS[name] = m
    return m

# ---------------- mesh accumulator ----------------
class Mesh:
    def __init__(s, name):
        s.name = name; s.V = []; s.F = []; s.UV = []; s.M = []; s.mats = []
    def mi(s, m):
        if m not in s.mats:
            s.mats.append(m)
        return s.mats.index(m)
    def raw(s, verts, faces, uvs, m, xf=None):
        base = len(s.V); k = s.mi(m)
        for v in verts:
            v = Vector(v)
            s.V.append((xf @ v) if xf is not None else v)
        for f, uv in zip(faces, uvs):
            s.F.append([base + i for i in f]); s.UV.append(uv); s.M.append(k)
    def bm(s, bm, m, xf=None, uvs=1.0, grain=None, uvfn=None, off=(0, 0)):
        bm.verts.ensure_lookup_table(); bm.normal_update()
        verts = [v.co.copy() for v in bm.verts]
        faces = []; uvl = []
        for f in bm.faces:
            faces.append([v.index for v in f.verts])
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            pl = [i for i in range(3) if i != ax]
            if grain is not None and grain in pl and pl[0] != grain:
                pl = [pl[1], pl[0]]
            uv = []
            for l in f.loops:
                c = l.vert.co
                uv.append(uvfn(c, n) if uvfn else (c[pl[0]] * uvs + off[0], c[pl[1]] * uvs + off[1]))
            uvl.append(uv)
        bm.free()
        s.raw(verts, faces, uvl, m, xf)
    def tris(s):
        return sum(len(f) - 2 for f in s.F)
    def build(s, loc=(0, 0, 0), parent=None, smooth_angle=35):
        me = bpy.data.meshes.new(s.name)
        me.from_pydata([G2B(v) for v in s.V], [], s.F)
        uvl = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li, uv in zip(p.loop_indices, s.UV[p.index]):
                uvl.data[li].uv = uv
        for m in s.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', s.M)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        try:
            me.set_sharp_from_angle(angle=R(smooth_angle))
        except Exception as e:
            print('sharp fail', e)
        me.validate(); me.update()
        ob = bpy.data.objects.new(s.name, me)
        bpy.context.scene.collection.objects.link(ob)
        if parent is not None:
            ob.parent = parent
        ob.location = G2B(loc)
        STATS[s.name] = s.tris()
        return ob

STATS = {}
def empty(name, loc=(0, 0, 0), parent=None):
    ob = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.location = G2B(loc)
    return ob

# ---------------- primitives (local, godot coords) ----------------
def bm_box(size, ch=0.0, seg=1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if ch > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(ch, min(size) * 0.45), segments=seg, affect='EDGES', profile=0.5, clamp_overlap=True)
    return bm

def bm_cyl(r, h, segs=16, r2=None, axis='y', ch=0.0, caps=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=segs, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    if ch > 0 and caps:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > R(60)]
        bmesh.ops.bevel(bm, geom=ed, offset=ch, segments=1, affect='EDGES', profile=0.5, clamp_overlap=True)
    rot = {'y': Matrix.Rotation(R(-90), 3, 'X'), 'x': Matrix.Rotation(R(-90), 3, 'X'), 'z': Matrix.Identity(3)}[axis]
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=rot)
    if axis == 'x':
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(R(-90), 3, 'Z'))
    return bm

def bm_sphere(r, us=12, vs=8):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=us, v_segments=vs, radius=r)
    return bm

def tube(M, pts, r, m, sides=6, closed=False, caps=True, uvs=1.0):
    pts = [Vector(p) for p in pts]
    n = len(pts); verts = []; faces = []; uvl = []
    prev = None
    for i, p in enumerate(pts):
        if closed:
            t = (pts[(i + 1) % n] - pts[(i - 1) % n])
        else:
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        t.normalize()
        if prev is None:
            a = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            nrm = t.cross(a).normalized()
        else:
            nrm = (prev - t * prev.dot(t)).normalized()
        prev = nrm
        bi = t.cross(nrm)
        rr = r(i / max(1, n - 1)) if callable(r) else r
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(p + (nrm * math.cos(a) + bi * math.sin(a)) * rr)
    segs = n if closed else n - 1
    for i in range(segs):
        for k in range(sides):
            a = i * sides + k; b = i * sides + (k + 1) % sides
            c = ((i + 1) % n) * sides + (k + 1) % sides; d = ((i + 1) % n) * sides + k
            faces.append([a, b, c, d]); uvl.append([(k / sides, i * uvs), ((k + 1) / sides, i * uvs), ((k + 1) / sides, (i + 1) * uvs), (k / sides, (i + 1) * uvs)])
    if caps and not closed:
        faces.append(list(range(sides))[::-1]); uvl.append([(0.5, 0.5)] * sides)
        faces.append([(n - 1) * sides + k for k in range(sides)]); uvl.append([(0.5, 0.5)] * sides)
    M.raw(verts, faces, uvl, m)

def rod(M, p0, p1, t, m, sq=True, sides=6):
    p0 = Vector(p0); p1 = Vector(p1); d = p1 - p0
    q = d.normalized().to_track_quat('X', 'Y')
    xf = Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    if sq:
        M.bm(bm_box((d.length, t, t), t * 0.18), m, xf, uvs=4.0, grain=0)
    else:
        M.bm(bm_cyl(t / 2, d.length, sides, axis='x'), m, xf, uvs=4.0)

def grid(M, nu, nv, fn, m, uvfn, double=False, back_uv=None):
    verts = []; faces = []; uvl = []
    for j in range(nv + 1):
        for i in range(nu + 1):
            verts.append(fn(i / nu, j / nv))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; b = a + 1; c = a + nu + 2; d = a + nu + 1
            us = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
            faces.append([a, b, c, d]); uvl.append([uvfn(*u) for u in us])
            if double:
                faces.append([d, c, b, a]); uvl.append([(back_uv or uvfn)(*u) for u in us[::-1]])
    M.raw(verts, faces, uvl, m)

# ---------------- shared materials ----------------
M_OAK = lambda: mat('oak_weathered', tex='oak_weathered', nstr=0.8)
M_OAKW = lambda: mat('oak_warm', tex='oak_warm', nstr=0.7)
M_OAKD = lambda: mat('oak_dark_stain', color=(0.45, 0.36, 0.3), tex='oak_warm', nstr=0.7)
BLK = lambda: mat('black_matte', (0.028, 0.028, 0.03), rough=0.62, metal=0.1)
BMET = lambda: mat('black_metal', (0.035, 0.035, 0.038), rough=0.32, metal=0.85)
STEEL = lambda: mat('steel_brushed', (0.62, 0.62, 0.64), rough=0.32, metal=1.0)
GUN = lambda: mat('gunmetal', (0.2, 0.2, 0.22), rough=0.38, metal=0.9)

def fabric(name, col, rough=0.9):
    return mat(name, col, tex='fabric_weave', nstr=0.6)

# ======================================================================================
# 1) WORKBENCH + BOOK SCANNER  (GadgetBench local: long side = X, open side = +Z, floor = 0)
# ======================================================================================
def build_workbench():
    objs = []
    root = empty('GadgetBenchModel'); objs.append(root)
    B = Mesh('Bench')
    oak = M_OAK()
    for k, z in enumerate((-0.2235, -0.0745, 0.0745, 0.2235)):
        xf = T((random.uniform(-0.006, 0.006), 0.8675 + random.uniform(-0.0015, 0.0015), z), (0, random.uniform(-0.3, 0.3), random.uniform(-0.15, 0.15)))
        B.bm(bm_box((1.14, 0.045, 0.145), 0.006), oak, xf, uvs=1.7, grain=0, off=(random.random(), k * 0.25))
    for z in (-0.265, 0.265):
        B.bm(bm_box((0.94, 0.09, 0.025), 0.004), oak, T((0, 0.8, z)), uvs=1.7, grain=0, off=(0.3, 0.1))
    for x in (-0.48, 0.48):
        B.bm(bm_box((0.025, 0.09, 0.48), 0.004), oak, T((x, 0.8, 0)), uvs=1.7, grain=2)
    for x in (-0.5, 0.5):
        for z in (-0.255, 0.255):
            B.bm(bm_box((0.065, 0.845, 0.065), 0.008), oak, T((x, 0.4225, z), (0, random.uniform(-2, 2), 0)), uvs=1.5, grain=1, off=(random.random(), random.random()))
    for k, z in enumerate((-0.17, 0.0, 0.17)):
        B.bm(bm_box((0.94, 0.025, 0.158), 0.004), oak, T((0, 0.245, z)), uvs=1.7, grain=0, off=(0.1 * k, 0.5))
    for z in (-0.25, 0.25):
        B.bm(bm_box((0.94, 0.05, 0.03), 0.004), oak, T((0, 0.205, z)), uvs=1.7, grain=0)
    for x in (-0.5, 0.5):
        B.bm(bm_box((0.03, 0.05, 0.45), 0.004), oak, T((x, 0.205, 0)), uvs=1.7, grain=2)
    ob = B.build(parent=root); objs.append(ob)

    # ---- BookScanner (script: scanner at bench (0, 0.89, 0); visible toggled on build) ----
    sc = empty('BookScanner', (0, 0.89, 0), root); objs.append(sc)
    S = Mesh('Scanner_Base')
    S.bm(bm_box((0.8, 0.03, 0.5), 0.005, 2), BLK(), T((0, 0.015, 0)), uvs=2)
    for x in (-0.37, 0.37):
        for z in (-0.22, 0.22):
            S.bm(bm_cyl(0.015, 0.006, 10), mat('rubber', (0.05, 0.05, 0.05), rough=0.9), T((x, -0.003, z)))
    # cutting mat (UV 0..1 over the top)
    S.bm(bm_box((0.42, 0.003, 0.28), 0.0012), mat('cutting_mat', tex='cutting_mat', nstr=0.6), T((-0.03, 0.0315, 0.06)),
         uvfn=lambda c, n: ((c.x + 0.21) / 0.42, 1 - (c.z + 0.14) / 0.28))
    S.bm(bm_box((0.008, 0.003, 0.05), 0.001), mat('yellow_plastic', (0.95, 0.75, 0.15), rough=0.4), T((0.12, 0.035, 0.12), (0, 35, 0)))
    # pivot: collar on the base, two uprights, axle at y 0.2 (cradle pivot)
    S.bm(bm_cyl(0.06, 0.014, 20, ch=0.003), GUN(), T((0, 0.037, 0)))
    for z in (-0.225,):
        S.bm(bm_box((0.035, 0.19, 0.014), 0.003), BMET(), T((0, 0.125, z)))
        S.bm(bm_cyl(0.018, 0.018, 12, axis='z', ch=0.002), GUN(), T((0, 0.2, z)))
    S.bm(bm_cyl(0.007, 0.25, 8, axis='z'), STEEL(), T((0, 0.2, -0.11)))
    # under-cradle slide rod + block (target detail)
    S.bm(bm_cyl(0.007, 0.36, 8, axis='x'), STEEL(), T((0.03, 0.07, -0.13)))
    S.bm(bm_box((0.04, 0.03, 0.03), 0.004), GUN(), T((0.12, 0.07, -0.13)))
    for x in (-0.15, 0.21):
        S.bm(bm_box((0.02, 0.04, 0.03), 0.003), BMET(), T((x, 0.05, -0.13)))
    # roller arm post + blue servo knob (static); the swinging Arm is its own node
    S.bm(bm_box((0.024, 0.27, 0.024), 0.004), BMET(), T((0.3, 0.165, -0.235)))
    S.bm(bm_box((0.06, 0.008, 0.05), 0.002), BMET(), T((0.3, 0.034, -0.23)))
    S.bm(bm_cyl(0.03, 0.045, 18, axis='z', ch=0.004), mat('blue_plastic', (0.08, 0.3, 0.78), rough=0.35), T((0.3, 0.3, -0.225)))
    # control box / blower (script: blower at (0.33,0.1,0.12)) with knobs, toggle and a gooseneck nozzle
    S.bm(bm_box((0.1, 0.08, 0.1), 0.006, 2), BLK(), T((0.33, 0.07, 0.12)))
    for k, x in enumerate((0.3, 0.33, 0.36)):
        S.bm(bm_cyl(0.009, 0.012, 12, axis='z', ch=0.002), GUN(), T((x, 0.085, 0.176)))
        S.bm(bm_box((0.002, 0.007, 0.002)), STEEL(), T((x, 0.088, 0.183)))
    S.bm(bm_cyl(0.012, 0.008, 14, axis='z'), STEEL(), T((0.31, 0.05, 0.174)))
    S.bm(bm_cyl(0.006, 0.006, 8), STEEL(), T((0.36, 0.113, 0.1)))
    S.bm(bm_cyl(0.0025, 0.03, 6), STEEL(), T((0.36, 0.125, 0.1), (0, 0, -12)))
    S.bm(bm_box((0.02, 0.004, 0.012), 0.001), mat('red_led', (0.9, 0.1, 0.05), emit=(1, 0.15, 0.05), estr=2.0), T((0.3, 0.112, 0.1)))
    tube(S, [(0.31, 0.11, 0.1), (0.31, 0.16, 0.095), (0.295, 0.195, 0.08), (0.265, 0.205, 0.065), (0.24, 0.205, 0.06)], 0.007, BMET(), sides=8)
    # keypad / microcontroller (script: mcu at (0.3,0.037,0.19)) 4 x 3 tactile keys
    S.bm(bm_box((0.12, 0.012, 0.08), 0.004, 2), mat('keypad_green', (0.08, 0.5, 0.25), rough=0.45), T((0.3, 0.036, 0.19)))
    for i in range(4):
        for j in range(3):
            S.bm(bm_box((0.019, 0.006, 0.015), 0.0025, 2), mat('key_green', (0.2, 0.72, 0.38), rough=0.35), T((0.3 - 0.0375 + i * 0.025, 0.044, 0.19 - 0.022 + j * 0.022)))
    # foot puck + button (front left)
    S.bm(bm_cyl(0.035, 0.018, 20, ch=0.005), BLK(), T((-0.24, 0.039, 0.17)))
    S.bm(bm_cyl(0.016, 0.01, 16, ch=0.002), STEEL(), T((-0.33, 0.035, 0.2)))
    # ---- pantograph camera arm (left) ----
    S.bm(bm_box((0.06, 0.05, 0.07), 0.006), BMET(), T((-0.33, 0.055, -0.16)))
    S.bm(bm_box((0.022, 0.5, 0.022), 0.003), STEEL(), T((-0.375, 0.28, -0.225)))
    S.bm(bm_box((0.09, 0.022, 0.022), 0.003), STEEL(), T((-0.34, 0.52, -0.225)))
    Sh = Vector((-0.33, 0.1, -0.14)); El = Vector((-0.40, 0.40, -0.1)); Wr = Vector((-0.10, 0.62, -0.02))
    for dz in (-0.02, 0.02):
        o = Vector((0, 0, dz))
        rod(S, Sh + o + Vector((0.012, 0, 0)), El + o + Vector((0.012, 0, 0)), 0.018, BMET())
        rod(S, El + o, Wr + o, 0.017, BMET())
    rod(S, Sh + Vector((0.05, 0.0, 0)), El + Vector((0.05, -0.02, 0)), 0.014, BMET())
    rod(S, El + Vector((0.03, 0.03, 0)), Wr + Vector((0.0, -0.03, 0)), 0.012, BMET())   # parallel link
    for p in (Sh, El, Wr):
        S.bm(bm_cyl(0.017, 0.065, 14, axis='z', ch=0.003), GUN(), T(tuple(p)))
    for dz in (-0.034, 0.034):   # springs
        a = Sh + Vector((0.03, 0.05, dz)); b = El + Vector((0.035, -0.07, dz)); d = (b - a)
        q = d.normalized().to_track_quat('X', 'Y').to_matrix()
        pts = []
        for k in range(97):
            t = k / 96; ang = t * 14 * 2 * math.pi
            pts.append(a + d * t + q @ Vector((0, math.cos(ang) * 0.007, math.sin(ang) * 0.007)))
        tube(S, pts, 0.0016, STEEL(), sides=4, caps=False)
    # wrist -> camera crossbar + LED bar holder
    rod(S, Wr, (0.0, 0.66, 0.0), 0.014, BMET())
    S.bm(bm_box((0.04, 0.03, 0.03), 0.004), GUN(), T((0.0, 0.672, 0.0)))
    S.bm(bm_cyl(0.006, 0.3, 8, axis='x'), STEEL(), T((0.0, 0.672, 0.035)))
    for x in (-0.11, 0.11):
        S.bm(bm_box((0.085, 0.014, 0.028), 0.003), BLK(), T((x, 0.656, 0.035)))
    # ---- DSLR camera (lens down) ----
    C = Vector((0.0, 0.0, 0.0))
    lt = mat('leatherette', tex='leatherette', nstr=0.8)
    S.bm(bm_box((0.13, 0.07, 0.09), 0.008, 2), lt, T((0, 0.6 + 0.03, 0)), uvs=6)
    S.bm(bm_box((0.035, 0.075, 0.088), 0.012, 2), lt, T((0.06, 0.6 + 0.032, 0.006)), uvs=6)
    S.bm(bm_box((0.06, 0.05, 0.035), 0.008), BLK(), T((0, 0.6 + 0.035, -0.055)))
    S.bm(bm_box((0.02, 0.008, 0.012), 0.002), BMET(), T((0, 0.6 + 0.064, -0.065)))
    S.bm(bm_box((0.08, 0.003, 0.055), 0.002), mat('lcd_glass', (0.01, 0.012, 0.02), rough=0.08, metal=0.3), T((-0.01, 0.6 + 0.0665, 0.005)))
    S.bm(bm_cyl(0.007, 0.006, 10), STEEL(), T((0.065, 0.6 + 0.068, -0.03)))
    S.bm(bm_cyl(0.031, 0.012, 20), STEEL(), T((0, 0.6 - 0.01, 0.005)))
    S.bm(bm_cyl(0.034, 0.05, 24, ch=0.002), BMET(), T((0, 0.6 - 0.04, 0.005)))
    S.bm(bm_cyl(0.0355, 0.018, 24), mat('rubber', (0.05, 0.05, 0.05), rough=0.9), T((0, 0.6 - 0.038, 0.005)))
    S.bm(bm_cyl(0.035, 0.008, 24), BMET(), T((0, 0.6 - 0.068, 0.005)))
    S.bm(bm_cyl(0.027, 0.003, 24), mat('lens_glass', (0.02, 0.035, 0.06), rough=0.04, metal=0.6), T((0, 0.6 - 0.0715, 0.005)))
    # cables (camera -> arm -> base, blower -> keypad)
    tube(S, [(0.06, 0.62, -0.04), (0.02, 0.69, -0.06), (-0.12, 0.66, -0.06), (-0.3, 0.55, -0.07), (-0.43, 0.38, -0.06), (-0.44, 0.15, -0.05), (-0.41, 0.03, -0.02), (-0.3, 0.032, 0.12), (-0.24, 0.035, 0.15)], 0.003, mat('cable', (0.02, 0.02, 0.022), rough=0.45), sides=5)
    tube(S, [(0.29, 0.05, 0.07), (0.2, 0.033, 0.0), (0.05, 0.032, -0.05), (-0.03, 0.033, -0.12), (-0.15, 0.033, -0.2)], 0.0025, mat('cable', (0.02, 0.02, 0.022)), sides=5)
    objs.append(S.build(parent=sc))
    # LED panels (script animates led_mat emission)
    for nm, x in (('LED_L', -0.11), ('LED_R', 0.11)):
        L = Mesh(nm)
        L.bm(bm_box((0.075, 0.003, 0.02), 0.001), mat('led_strip', (1, 0.97, 0.88), rough=0.3, emit=(1, 0.96, 0.85), estr=3.0), T((0, 0, 0)))
        objs.append(L.build((x, 0.648, 0.035), sc))
    # ---- Cradle (script: Node3D at (0,0.2,0), rotation.z wobble) ----
    Cr = Mesh('Cradle')
    paper_edge = mat('paper_edge', (0.86, 0.82, 0.72), rough=0.92)
    cover = mat('book_cloth_red', (0.42, 0.11, 0.1), tex='fabric_weave', nstr=0.5)
    spread = mat('book_spread', (0.84, 0.82, 0.78), tex='book_spread', rough=0.85)
    for s_ in (-1, 1):
        ang = -s_ * 28
        pl = T((s_ * 0.12, 0.04, 0), (0, 0, ang))
        Cr.bm(bm_box((0.30, 0.012, 0.40), 0.003), BMET(), pl)
        Cr.bm(bm_box((0.012, 0.03, 0.40), 0.002), BMET(), pl @ T((s_ * 0.144, 0.012, 0)))
        st = T((s_ * 0.11, 0.075, 0), (0, 0, ang))
        Cr.bm(bm_box((0.235, 0.038, 0.33), 0.002), paper_edge, st @ T((0, -0.007, 0)), uvs=8)
        Cr.bm(bm_box((0.25, 0.004, 0.345), 0.0015), cover, st @ T((0.0, -0.0275, 0)), uvs=6)
        # page surface: rises gently from the outer edge and dips into the gutter
        def fn(u, v, s_=s_, st=st):
            x = -0.1175 + 0.235 * u
            tsp = (x + 0.1175) / 0.235 if s_ < 0 else (0.1175 - x) / 0.235   # 0 outer -> 1 spine
            y = 0.0125 + 0.007 * math.sin(math.pi * min(1, tsp * 1.1)) - 0.006 * max(0, tsp - 0.88) / 0.12
            return st @ Vector((x, y, -0.165 + 0.33 * v))
        if s_ < 0:
            uvf = lambda u, v: (0.5 * u, 1 - v)
        else:
            uvf = lambda u, v: (0.5 + 0.5 * u, 1 - v)
        grid(Cr, 10, 2, fn, spread, uvf)
    Cr.bm(bm_cyl(0.011, 0.41, 10, axis='z'), BMET(), T((0, 0.105, 0)))
    Cr.bm(bm_box((0.04, 0.11, 0.04), 0.005), GUN(), T((0, -0.06, 0)))
    Cr.bm(bm_cyl(0.045, 0.04, 20, ch=0.004), GUN(), T((0, -0.14, 0)))
    cr_ob = Cr.build((0, 0.2, 0), sc); objs.append(cr_ob)
    # ---- Page: hinged at the spine top; rest pose lies on the right-hand page ----
    stR = T((0.11, 0.075, 0), (0, 0, -28))
    spine = stR @ Vector((-0.1175, 0.0125 - 0.006 + 0.0025, 0))
    pivot = Vector((0.0, spine.y, 0))
    P = Mesh('Page')
    page_m = mat('book_page', (0.86, 0.84, 0.8), tex='book_page', rough=0.85)
    def pfn(u, v):
        x = -0.1175 + 0.232 * u
        tsp = (0.1175 - x) / 0.235
        y = 0.0125 + 0.007 * math.sin(math.pi * min(1, tsp * 1.1)) + 0.0028 + 0.004 * u * u
        return stR @ Vector((x, y, -0.163 + 0.326 * v)) - pivot
    grid(P, 10, 2, pfn, page_m, lambda u, v: (u, 1 - v), double=True, back_uv=lambda u, v: (1 - u, 1 - v))
    objs.append(P.build(tuple(pivot), cr_ob))
    # ---- Arm (script: Node3D at (0.3,0.3,-0.2), rotation.z) + Wheel (rotate_x spin) ----
    A = Mesh('Arm')
    A.bm(bm_cyl(0.02, 0.03, 16, axis='z', ch=0.003), BMET(), T((0, 0, 0.03)))
    A.bm(bm_cyl(0.0075, 0.24, 10, axis='z'), STEEL(), T((0, 0, 0.15)))
    A.bm(bm_box((0.07, 0.02, 0.02), 0.003), BMET(), T((-0.02, 0, 0.255)))
    for x in (-0.05, 0.01):
        A.bm(bm_box((0.006, 0.06, 0.03), 0.002), BMET(), T((x, -0.02, 0.27)))
    arm_ob = A.build((0.3, 0.3, -0.2), sc); objs.append(arm_ob)
    W = Mesh('Wheel')
    W.bm(bm_cyl(0.035, 0.05, 20, axis='x', ch=0.006), mat('silicone_pink', (0.85, 0.28, 0.45), rough=0.7), T((0, 0, 0)))
    W.bm(bm_cyl(0.012, 0.062, 12, axis='x', ch=0.002), STEEL(), T((0, 0, 0)))
    objs.append(W.build((-0.02, -0.03, 0.28), arm_ob))
    # ---- loose parts (script: parts_on_bench row, hidden after the build) ----
    pb = empty('PartsOnBench', (0, 0, 0), root); objs.append(pb)
    pm = Mesh('PartsOnBench_Meshes')
    y = 0.92 - 0.03
    pm.bm(bm_box((0.1, 0.06, 0.1), 0.006), BLK(), T((-0.42, y + 0.03, 0.05)))
    pm.bm(bm_cyl(0.035, 0.004, 16, axis='z'), GUN(), T((-0.42, y + 0.03, 0.101)))
    for dx in (-0.025, 0.025):
        pm.bm(bm_box((0.04, 0.035, 0.02), 0.003), mat('blue_plastic', (0.08, 0.3, 0.78)), T((-0.25 + dx, y + 0.0175, 0.05)))
    pm.bm(bm_cyl(0.035, 0.05, 18, axis='x', ch=0.006), mat('silicone_pink', (0.85, 0.28, 0.45)), T((-0.08, y + 0.035, 0.05)))
    pm.bm(bm_box((0.05, 0.035, 0.04), 0.004), BLK(), T((0.09, y + 0.0175, 0.05)))
    pm.bm(bm_cyl(0.012, 0.015, 12, axis='z'), mat('lens_glass', (0.02, 0.035, 0.06), rough=0.04, metal=0.6), T((0.09, y + 0.0175, 0.075)))
    pm.bm(bm_cyl(0.045, 0.02, 20, ch=0.003), mat('reel_white', (0.9, 0.9, 0.88), rough=0.4), T((0.26, y + 0.01, 0.05)))
    pm.bm(bm_box((0.1, 0.006, 0.06), 0.002), mat('pcb_green', (0.05, 0.35, 0.15), rough=0.4), T((0.43, y + 0.003, 0.05)))
    objs.append(pm.build(parent=pb))
    return root

# ======================================================================================
# 2) FRAMED PEGBOARD  (origin = centre of the back face; +Z faces the room; 1.3 x 1.0 m)
# ======================================================================================
def build_pegboard():
    root = empty('PegboardFramed')
    F = Mesh('Pegboard_Frame')
    oak = M_OAKW()
    for y in (-0.475, 0.475):
        F.bm(bm_box((1.3, 0.05, 0.036), 0.008, 2), oak, T((0, y, 0.018)), uvs=1.2, grain=0)
    for x in (-0.625, 0.625):
        F.bm(bm_box((0.05, 0.9, 0.036), 0.008, 2), oak, T((x, 0, 0.018)), uvs=1.2, grain=1)
    F.build(parent=root)
    P = Mesh('Pegboard_Panel')
    P.bm(bm_box((1.2, 0.9, 0.006)), mat('pegboard', tex='pegboard', nstr=1.0), T((0, 0, 0.012)),
         uvfn=lambda c, n: ((c.x + 0.6) / 1.2, (c.y + 0.45) / 0.9))
    P.build(parent=root)
    H = Mesh('Pegboard_Hooks')
    st = STEEL()
    hx = lambda i: -0.6 + (i + 0.5) * 0.05
    hy = lambda j: -0.45 + (j + 0.5) * 0.05625
    for (i, j, L) in ((3, 12, 0.07), (8, 12, 0.06), (13, 5, 0.08), (19, 11, 0.06), (21, 4, 0.07)):
        x, y = hx(i), hy(j)
        pts = [(x, y, 0.005), (x, y, 0.02), (x, y - 0.006, 0.03)] + [(x, y - 0.012 + 0.0, 0.03 + L * t) for t in (0.3, 0.7, 1.0)]
        pts += [(x, y - 0.006, 0.035 + L), (x, y + 0.008, 0.038 + L)]
        tube(H, pts, 0.004, st, sides=6)
    # carabiner ring with three keys (left), hanging from a hook
    x, y = hx(1), hy(13)
    tube(H, [(x, y, 0.005), (x, y, 0.035)], 0.003, st, sides=6)
    ring = [(x + 0.012 * math.sin(a), y - 0.032 + 0.03 * math.cos(a), 0.038) for a in [k * 2 * math.pi / 16 for k in range(16)]]
    tube(H, ring, 0.0035, st, sides=6, closed=True)
    brass = mat('brass', (0.75, 0.58, 0.25), rough=0.3, metal=1.0)
    for k, ang in enumerate((-18, 4, 22)):
        xf = T((x, y - 0.06, 0.04), (0, 0, ang))
        H.bm(bm_box((0.016, 0.05, 0.002), 0.002), brass if k != 1 else st, xf @ T((0, -0.025, 0)))
        H.bm(bm_cyl(0.011, 0.003, 14, axis='z'), brass if k != 1 else st, xf @ T((0, 0.0, 0)))
    # a coil of black cable on the lower hook
    x, y = hx(13), hy(5)
    loop = [(x + 0.035 * math.sin(a), y - 0.05 + 0.05 * math.cos(a), 0.06 + 0.002 * math.sin(3 * a)) for a in [k * 2 * math.pi / 18 for k in range(18)]]
    tube(H, loop, 0.004, mat('cable', (0.02, 0.02, 0.022), rough=0.45), sides=6, closed=True)
    H.build(parent=root)
    return root

# ======================================================================================
# 3) WALL SHELF + FIGURINES  (origin = shelf plank centre; long side X 1.5 m; wall at z = -0.14)
# ======================================================================================
def build_shelf():
    root = empty('WallShelf')
    S = Mesh('WallShelf_Plank')
    S.bm(bm_box((1.5, 0.045, 0.28), 0.006, 2), M_OAK(), T((0, 0.0025, 0), (0, 0, 0.2)), uvs=1.6, grain=0, off=(0.2, 0.37))
    st = STEEL()
    for x in (-0.6, 0.6):
        S.bm(bm_box((0.03, 0.17, 0.004), 0.001), st, T((x, -0.105, -0.138)))
        S.bm(bm_box((0.03, 0.004, 0.2), 0.001), st, T((x, -0.0225, -0.04)))
        rod(S, (x, -0.17, -0.136), (x, -0.025, 0.04), 0.006, st)
        for y in (-0.06, -0.15):
            S.bm(bm_cyl(0.004, 0.003, 8, axis='z'), GUN(), T((x, y, -0.135)))
    S.build(parent=root)
    top = 0.025
    # knight miniature (Hobby_knight_figurine already exists in the slice; this one can replace it)
    K = Mesh('Knight_Mini')
    arm_m = mat('pewter_armor', (0.6, 0.62, 0.66), rough=0.35, metal=0.9)
    red = mat('paint_red', (0.65, 0.08, 0.06), rough=0.5)
    K.bm(bm_cyl(0.02, 0.006, 16, ch=0.0015), mat('base_dark', (0.06, 0.05, 0.045), rough=0.6), T((0, 0.003, 0)))
    for dx in (-0.006, 0.006):
        K.bm(bm_cyl(0.0042, 0.024, 8), arm_m, T((dx, 0.018, 0)))
    K.bm(bm_cyl(0.011, 0.026, 10, r2=0.0095), arm_m, T((0, 0.042, 0)))
    K.bm(bm_cyl(0.012, 0.012, 10, r2=0.006), mat('tabard_blue', (0.12, 0.2, 0.55), rough=0.6), T((0, 0.035, 0.002)))
    K.bm(bm_sphere(0.0085, 10, 7), arm_m, T((0, 0.063, 0)))
    K.bm(bm_box((0.012, 0.003, 0.003)), mat('visor_dark', (0.02, 0.02, 0.02)), T((0, 0.063, 0.008)))
    tube(K, [(0, 0.07, -0.004), (0, 0.078, -0.002), (0, 0.083, 0.004), (0, 0.08, 0.012)], lambda t: 0.003 + 0.002 * math.sin(math.pi * t), red, sides=6)
    K.bm(bm_cyl(0.013, 0.003, 14, axis='x'), red, T((-0.014, 0.043, 0.004)))
    K.bm(bm_box((0.003, 0.016, 0.004)), mat('paint_gold', (0.85, 0.65, 0.2), rough=0.35, metal=0.8), T((-0.016, 0.043, 0.004)))
    K.bm(bm_box((0.002, 0.04, 0.004)), arm_m, T((0.014, 0.055, 0.006), (0, 0, -8)))
    K.bm(bm_box((0.012, 0.002, 0.004)), mat('paint_gold', (0.85, 0.65, 0.2)), T((0.0137, 0.037, 0.006)))
    K.build((-0.58, top, 0.02), root)
    # blue shorebird figurine on a stand
    Bd = Mesh('Shorebird_Figurine')
    blue = mat('ceramic_blue', (0.18, 0.38, 0.7), rough=0.25)
    Bd.bm(bm_cyl(0.022, 0.005, 16, ch=0.0015), mat('base_dark', (0.06, 0.05, 0.045)), T((0, 0.0025, 0)))
    Bd.bm(bm_cyl(0.0018, 0.032, 6), BMET(), T((0, 0.021, 0)))
    Bd.bm(bm_sphere(1.0, 14, 9), blue, T((0, 0.046, 0), (0, 0, 8), (0.032, 0.013, 0.014)))
    Bd.bm(bm_sphere(0.0095, 10, 7), blue, T((0.026, 0.056, 0)))
    tube(Bd, [(0.034, 0.057, 0), (0.06, 0.054, 0)], lambda t: 0.0022 * (1 - t) + 0.0004, mat('beak_dark', (0.05, 0.04, 0.03), rough=0.5), sides=5)
    tube(Bd, [(-0.026, 0.044, 0), (-0.048, 0.042, 0)], lambda t: 0.007 * (1 - t) + 0.001, blue, sides=5)
    Bd.build((0.68, top, 0.01), root)
    return root

# ======================================================================================
# 4) DESK + LAMP + MUG + SPARROW + NOTEBOOK  (origin = floor centre; 2.0 x 0.9; top at 0.84)
# ======================================================================================
def build_desk():
    root = empty('DormDesk')
    Dk = Mesh('Desk')
    oak = M_OAKW()
    Dk.bm(bm_box((2.0, 0.04, 0.9), 0.007, 2), oak, T((0, 0.82, 0)), uvs=0.55, grain=0)
    for x in (-0.96, 0.96):
        for z in (-0.41, 0.41):
            Dk.bm(bm_box((0.055, 0.8, 0.055), 0.007), oak, T((x, 0.4, z)), uvs=1.2, grain=1, off=(random.random(), 0))
    Dk.bm(bm_box((1.86, 0.08, 0.02), 0.003), oak, T((0, 0.76, -0.41)), uvs=1.2, grain=0)
    for x in (-0.96, 0.96):
        Dk.bm(bm_box((0.02, 0.08, 0.76), 0.003), oak, T((x, 0.76, 0)), uvs=1.2, grain=2)
    # drawer unit hanging under the west end, drawer front with a brushed pull
    Dk.bm(bm_box((0.46, 0.17, 0.8), 0.004), oak, T((-0.68, 0.715, 0.0)), uvs=1.2, grain=0)
    Dk.bm(bm_box((0.44, 0.15, 0.022), 0.006, 2), oak, T((-0.68, 0.715, 0.408)), uvs=1.4, grain=0, off=(0.31, 0.6))
    Dk.bm(bm_cyl(0.006, 0.16, 10, axis='x'), STEEL(), T((-0.68, 0.72, 0.438)))
    for dx in (-0.07, 0.07):
        Dk.bm(bm_cyl(0.005, 0.02, 8, axis='z'), STEEL(), T((-0.68 + dx, 0.72, 0.427)))
    Dk.build(parent=root)
    # lamp (fabric shade glows; the .tscn adds a warm OmniLight in it)
    L = Mesh('DeskLamp')
    bronze = mat('lamp_bronze', (0.12, 0.09, 0.07), rough=0.35, metal=0.9)
    L.bm(bm_cyl(0.07, 0.022, 24, ch=0.006), bronze, T((0, 0.011, 0)))
    L.bm(bm_cyl(0.008, 0.36, 10), bronze, T((0, 0.2, 0)))
    L.bm(bm_cyl(0.016, 0.02, 12), bronze, T((0, 0.38, 0)))
    shade = mat('lamp_shade_glow', (0.96, 0.86, 0.68), tex='fabric_weave', rough=0.9, emit=(1.0, 0.78, 0.5), estr=2.2)
    L.bm(bm_cyl(0.125, 0.17, 28, r2=0.095, caps=False), shade, T((0, 0.43, 0)), uvs=6)
    bm_in = bm_cyl(0.123, 0.168, 28, r2=0.093, caps=False)
    bmesh.ops.reverse_faces(bm_in, faces=bm_in.faces)
    L.bm(bm_in, mat('lamp_shade_inner', (1, 0.9, 0.7), emit=(1.0, 0.82, 0.55), estr=4.0), T((0, 0.43, 0)), uvs=6)
    L.bm(bm_sphere(0.03, 10, 7), mat('bulb', (1, 0.95, 0.85), emit=(1, 0.9, 0.7), estr=8.0), T((0, 0.43, 0)))
    L.build((-0.75, 0.84, -0.15), root)
    # mug + saucer (blue ceramic, coffee)
    Mg = Mesh('Mug')
    cer = mat('ceramic_blue', (0.18, 0.38, 0.7), rough=0.25)
    Mg.bm(bm_cyl(0.07, 0.008, 28, r2=0.075, ch=0.002), mat('ceramic_white', (0.9, 0.9, 0.88), rough=0.25), T((0, 0.004, 0)))
    Mg.bm(bm_cyl(0.038, 0.075, 24, r2=0.042, caps=False), cer, T((0, 0.0455, 0)))
    bi = bm_cyl(0.034, 0.07, 24, r2=0.038, caps=False); bmesh.ops.reverse_faces(bi, faces=bi.faces)
    Mg.bm(bi, cer, T((0, 0.048, 0)))
    Mg.bm(bm_cyl(0.038, 0.004, 24), cer, T((0, 0.01, 0)))
    Mg.bm(bm_cyl(0.0355, 0.002, 24), mat('coffee', (0.07, 0.035, 0.015), rough=0.12), T((0, 0.068, 0)))
    tube(Mg, [(0.04, 0.07, 0), (0.06, 0.068, 0), (0.066, 0.046, 0), (0.058, 0.026, 0), (0.039, 0.024, 0)], 0.005, cer, sides=6)
    rim = [(0.04 * math.cos(a), 0.083, 0.04 * math.sin(a)) for a in [k * 2 * math.pi / 24 for k in range(24)]]
    tube(Mg, rim, 0.002, cer, sides=5, closed=True)
    Mg.build((-0.45, 0.84, 0.25), root)
    # ceramic sparrow
    Sp = Mesh('Sparrow_Figurine')
    sp_m = mat('ceramic_sparrow', (0.42, 0.33, 0.25), rough=0.3)
    Sp.bm(bm_sphere(1.0, 14, 9), sp_m, T((0, 0.028, 0), (0, 0, 12), (0.03, 0.019, 0.019)))
    Sp.bm(bm_sphere(0.0135, 10, 7), sp_m, T((0.024, 0.045, 0)))
    Sp.bm(bm_sphere(1.0, 8, 6), mat('ceramic_cream', (0.85, 0.8, 0.7), rough=0.3), T((0.012, 0.022, 0), (0, 0, 0), (0.018, 0.012, 0.014)))
    tube(Sp, [(0.036, 0.045, 0), (0.046, 0.043, 0)], lambda t: 0.004 * (1 - t) + 0.0005, mat('beak_dark', (0.05, 0.04, 0.03)), sides=5)
    tube(Sp, [(-0.026, 0.032, 0), (-0.05, 0.042, 0)], lambda t: 0.008 * (1 - t) + 0.002, sp_m, sides=5)
    for dz in (-0.006, 0.006):
        Sp.bm(bm_cyl(0.0015, 0.012, 5), mat('beak_dark', (0.05, 0.04, 0.03)), T((0.004, 0.006, dz)))
    Sp.build((-0.6, 0.84, 0.19), root)
    # notebook with elastic band
    N = Mesh('Notebook')
    N.bm(bm_box((0.152, 0.016, 0.212), 0.003, 2), mat('leatherette', tex='leatherette', nstr=0.8), T((0, 0.008, 0)), uvs=5)
    N.bm(bm_box((0.144, 0.012, 0.206)), mat('paper_edge', (0.86, 0.82, 0.72), rough=0.92), T((0.005, 0.008, 0)))
    N.bm(bm_box((0.006, 0.0175, 0.214)), mat('elastic', (0.01, 0.01, 0.01), rough=0.6), T((0.06, 0.008, 0)))
    N.build((0.25, 0.84, 0.3), root).rotation_euler[2] = R(-14)
    return root

# ======================================================================================
# 5) CHAIR  (origin = floor centre; front = +Z; seat 0.47)
# ======================================================================================
def build_chair():
    root = empty('DormChair')
    Ch = Mesh('Chair')
    wd = M_OAKD()
    up = fabric('upholstery_charcoal', (0.16, 0.17, 0.19))
    for x in (-0.2, 0.2):
        Ch.bm(bm_box((0.038, 0.44, 0.038), 0.006), wd, T((x, 0.22, 0.19)), uvs=2, grain=1)
        Ch.bm(bm_box((0.038, 0.9, 0.038), 0.006), wd, T((x, 0.45, -0.19), (-4, 0, 0)), uvs=2, grain=1)
    for z in (-0.19, 0.19):
        Ch.bm(bm_box((0.37, 0.05, 0.025), 0.004), wd, T((0, 0.41, z)), uvs=2, grain=0)
        Ch.bm(bm_box((0.37, 0.02, 0.02), 0.003), wd, T((0, 0.14, z)), uvs=2, grain=0)
    for x in (-0.2, 0.2):
        Ch.bm(bm_box((0.025, 0.05, 0.36), 0.004), wd, T((x, 0.41, 0)), uvs=2, grain=2)
    Ch.bm(bm_box((0.46, 0.075, 0.44), 0.028, 3), up, T((0, 0.47, 0.01)), uvs=4)
    Ch.bm(bm_box((0.42, 0.3, 0.06), 0.024, 3), up, T((0, 0.72, -0.215), (-6, 0, 0)), uvs=4)
    Ch.build(parent=root)
    return root

# ======================================================================================
# 6) BED with draped purple bedspread  (origin = floor centre; 2.0 x 3.0; head at -Z)
# ======================================================================================
def build_bed():
    root = empty('DormBed')
    Bf = Mesh('Bed_Frame')
    wd = M_OAKD()
    for x in (-0.97, 0.97):
        Bf.bm(bm_box((0.05, 0.18, 2.98), 0.006), wd, T((x, 0.2, 0)), uvs=1.2, grain=2)
    for z in (-1.47, 1.47):
        Bf.bm(bm_box((1.98, 0.18, 0.05), 0.006), wd, T((0, 0.2, z)), uvs=1.2, grain=0)
    for x in (-0.95, 0.95):
        for z in (-1.45, 1.45):
            Bf.bm(bm_box((0.07, 0.29 if z > 0 else 0.95, 0.07), 0.008), wd, T((x, (0.29 if z > 0 else 0.95) / 2, z)), uvs=1.2, grain=1)
    Bf.bm(bm_box((1.9, 0.5, 0.04), 0.008, 2), wd, T((0, 0.65, -1.47)), uvs=0.8, grain=0)
    Bf.bm(bm_box((1.9, 0.22, 2.9), 0.05, 2), fabric('mattress_white', (0.86, 0.85, 0.82)), T((0, 0.4, 0)), uvs=3)
    Bf.build(parent=root)
    # bedspread: a rumpled sheet over the mattress top that drapes over both sides and the foot
    Sd = Mesh('Bedspread')
    W, Lh, top, z0 = 0.95, 1.45, 0.515, -0.95
    hang = 0.3
    def sfn(u, v):
        gx = -W - hang + (2 * W + 2 * hang) * u
        gz = z0 + (Lh + hang - z0) * v
        dx = abs(gx) - W; dz = gz - Lh
        px = max(-W, min(W, gx)); pz = min(Lh, gz)
        drop = math.hypot(max(dx, 0), max(dz, 0))
        fold = 0.012 * math.sin(gz * 9 + 1.3 * math.sin(gx * 4)) + 0.008 * math.sin(gx * 13 + gz * 3) + 0.006 * math.sin(gx * 31 + gz * 17)
        y = top + 0.02 + fold * (0.6 if drop <= 0 else 0.3) - drop
        round_ = min(drop, 0.06) / 0.06
        y += 0.035 * (1 - round_) * (1 if drop > 0 else 0) * 0
        x = px; z = pz
        if dx > 0:
            x = math.copysign(W + 0.03 + 0.03 * min(1, dx / 0.08) + 0.012 * math.sin(gz * 14 + gx), gx)
        if dz > 0:
            z = Lh + 0.03 + 0.03 * min(1, dz / 0.08) + 0.012 * math.sin(gx * 14)
        if drop > 0:
            soft = max(0, 0.05 - drop) / 0.05
            y += 0.03 * soft
        return Vector((x, y, z))
    bs = mat('bedspread_purple', (0.34, 0.2, 0.46), tex='fabric_weave', nstr=0.8)
    grid(Sd, 34, 34, sfn, bs, lambda u, v: (u * 5, v * 6))
    # turned-down top edge
    def tfn(u, v):
        gx = -W - 0.05 + (2 * W + 0.1) * u
        return Vector((gx, top + 0.045 + 0.01 * math.sin(gx * 8) - 0.01 * v, z0 - 0.02 + 0.16 * v))
    grid(Sd, 16, 2, tfn, bs, lambda u, v: (u * 5, v))
    Sd.build(parent=root)
    Pl = Mesh('Pillows')
    pw = fabric('pillow_cream', (0.9, 0.88, 0.84))
    for x, r_ in ((-0.45, 4), (0.45, -5)):
        Pl.bm(bm_box((0.7, 0.14, 0.42), 0.06, 3), pw, T((x, 0.58, -1.18), (6, r_, 0)), uvs=3)
    Pl.build(parent=root)
    return root

# ======================================================================================
# 7) RUG, BOXES, OTTOMAN
# ======================================================================================
def build_rug():
    root = empty('DormRug')
    Rg = Mesh('Rug')
    rug = mat('rug_blue', (0.13, 0.22, 0.5), tex='rug_weave', nstr=1.0)
    Rg.bm(bm_box((2.4, 0.012, 1.7), 0.005), rug, T((0, 0.006, 0)), uvs=1.6)
    bd = mat('rug_border', (0.08, 0.12, 0.3), tex='rug_weave', nstr=1.0)
    for z in (-0.78, 0.78):
        Rg.bm(bm_box((2.32, 0.002, 0.06)), bd, T((0, 0.0125, z)), uvs=1.6)
    for x in (-1.13, 1.13):
        Rg.bm(bm_box((0.06, 0.002, 1.5)), bd, T((x, 0.0125, 0)), uvs=1.6)
    Rg.build(parent=root)
    return root

def build_boxes():
    root = empty('DormBoxes')
    kraft = mat('cardboard_kraft', tex='cardboard', nstr=0.6)
    tape = mat('packing_tape', (0.78, 0.66, 0.45), rough=0.3)
    inner = mat('cardboard_inner', (0.55, 0.42, 0.28), tex='cardboard', nstr=0.6)
    # open moving box body (drop-in for Unpacking's 0.55 x 0.38 x 0.42 BoxMesh; origin = bottom centre)
    Bx = Mesh('MoveBox_Body')
    t = 0.006
    for z in (-0.21 + t / 2, 0.21 - t / 2):
        Bx.bm(bm_box((0.55, 0.38, t), 0.0015), kraft, T((0, 0.19, z)), uvs=2)
    for x in (-0.275 + t / 2, 0.275 - t / 2):
        Bx.bm(bm_box((t, 0.38, 0.42 - 2 * t), 0.0015), kraft, T((x, 0.19, 0)), uvs=2)
    Bx.bm(bm_box((0.54, t, 0.41)), inner, T((0, 0.004, 0)), uvs=2)
    Bx.bm(bm_box((0.09, 0.12, 0.002)), tape, T((0, 0.32, 0.2115)))
    Bx.bm(bm_box((0.09, 0.12, 0.002)), tape, T((0, 0.32, -0.2115)))
    Bx.build((0, 0, 0), root)
    Fl = Mesh('MoveBox_Flap')   # centred like Unpacking's 0.27 x 0.01 x 0.42 flap
    Fl.bm(bm_box((0.27, 0.005, 0.42), 0.0015), kraft, T((0, 0, 0)), uvs=2)
    Fl.build((0.9, 0.4, 0), root)
    # decorative taped stack
    St = Mesh('BoxStack')
    for (sz, p, ry) in (((0.5, 0.34, 0.4), (0, 0.17, 0), 0), ((0.42, 0.28, 0.36), (0.02, 0.34 + 0.14, 0.01), 9)):
        xf = T(p, (0, ry, 0))
        St.bm(bm_box(sz, 0.006, 2), kraft, xf, uvs=2)
        St.bm(bm_box((0.07, 0.003, sz[2] + 0.004)), tape, xf @ T((0, sz[1] / 2 + 0.001, 0)))
        St.bm(bm_box((0.07, 0.1, 0.003)), tape, xf @ T((0, sz[1] / 2 - 0.05, sz[2] / 2 + 0.001)))
        for s_ in (-1, 1):   # top flap seam
            St.bm(bm_box((0.003, 0.002, sz[2] - 0.02)), mat('seam_dark', (0.25, 0.17, 0.1)), xf @ T((0.04 * s_, sz[1] / 2 + 0.0015, 0)))
    St.build((0, 0, -0.9), root)
    return root

def build_ottoman():
    root = empty('DormOttoman')
    O = Mesh('Ottoman')
    nv = fabric('ottoman_navy', (0.16, 0.22, 0.38))
    O.bm(bm_box((0.42, 0.36, 0.42), 0.02, 2), nv, T((0, 0.18, 0)), uvs=3)
    O.bm(bm_box((0.44, 0.06, 0.44), 0.024, 3), nv, T((0, 0.39, 0)), uvs=3)
    pip = fabric('ottoman_piping', (0.11, 0.15, 0.27))
    for y in (0.36, 0.42):
        ring = [(-0.205, y, -0.205), (0.205, y, -0.205), (0.205, y, 0.205), (-0.205, y, 0.205)]
        pts = []
        for i in range(4):
            a = Vector(ring[i]); b = Vector(ring[(i + 1) % 4])
            for k in range(3):
                pts.append(a + (b - a) * (k / 3))
        tube(O, pts, 0.005, pip, sides=5, closed=True)
    O.build(parent=root)
    return root

# ---------------- export ----------------
def descend(o):
    out = [o]
    for c in o.children:
        out += descend(c)
    return out

def export(root, name):
    bpy.ops.object.select_all(action='DESELECT')
    objs = descend(root)
    # flatten: the glb's top-level nodes are the root's children (root empties sit at the origin)
    kids = list(root.children)
    for c in kids:
        mw = c.matrix_world.copy(); c.parent = None; c.matrix_world = mw
    objs = [o for o in objs if o is not root]
    bpy.data.objects.remove(root)
    for o in objs:
        o.select_set(True)
    before = dict(STATS)
    tris = sum(STATS.get(o.name, 0) for o in objs if o.type == 'MESH')
    names = [o.name for o in objs]
    p = os.path.join(OUT, name + '.glb')
    kw = dict(filepath=p, use_selection=True, export_format='GLB', export_yup=True, export_apply=False, export_image_format='AUTO')
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        print('export kw fallback', e)
        kw.pop('export_image_format'); bpy.ops.export_scene.gltf(**kw)
    REPORT[name] = {'tris': tris, 'objects': names, 'bytes': os.path.getsize(p)}
    print('EXPORTED', name, tris, os.path.getsize(p))

REPORT = {}
for fn, nm in ((build_workbench, 'workbench_book_scanner'), (build_pegboard, 'pegboard_framed'), (build_shelf, 'wall_shelf_figurines'),
               (build_desk, 'dorm_props_desk'), (build_chair, 'dorm_props_chair'), (build_bed, 'dorm_props_bed'),
               (build_rug, 'dorm_props_rug'), (build_boxes, 'dorm_props_boxes'), (build_ottoman, 'dorm_props_ottoman')):
    export(fn(), nm)
REPORT['_per_mesh'] = STATS
REPORT['_total_tris'] = sum(v['tris'] for k, v in REPORT.items() if not k.startswith('_'))
json.dump(REPORT, open(os.path.join(OUT, 'kit_report.json'), 'w'), indent=1)
print('TOTAL_TRIS', REPORT['_total_tris'])
