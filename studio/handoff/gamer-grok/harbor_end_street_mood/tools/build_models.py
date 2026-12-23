
# Harbor End street kit - original Blender 5.3 models (headless). Blender Z-up -> glTF/Godot Y-up:
# Godot (x, y, z) == Blender (x, -?): Blender (x, y, z) -> Godot (x, z, -y). Street runs downhill toward Godot -Z == Blender +Y.
import bpy, bmesh, math, random, json, os, sys
from mathutils import Vector, Matrix, noise
ROOT = '/workspace/street-mood-preview'; TEX = ROOT + '/textures/'; OUT = ROOT + '/models/'
os.makedirs(OUT, exist_ok=True)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WHICH = argv or ['tree', 'rockery', 'buildings', 'pole', 'backdrop']
_imgs = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _imgs.clear()

def img(name, noncolor=False):
    if name in _imgs: return _imgs[name]
    im = bpy.data.images.load(TEX + name)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    _imgs[name] = im; return im

def mat(name, tex=None, ntex=None, color=(1, 1, 1, 1), rough=0.8, metal=0.0, emit=None, emit_strength=1.0, alpha=False, nstr=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Base Color'].default_value = color
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(tex)
        if tuple(color) != (1, 1, 1, 1):
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0
            nt.links.new(t.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = color
            nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        else:
            nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha:
            nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if ntex:
        t2 = nt.nodes.new('ShaderNodeTexImage'); t2.image = img(ntex, True)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr
        nt.links.new(t2.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if emit:
        t3 = nt.nodes.new('ShaderNodeTexImage'); t3.image = img(emit)
        nt.links.new(t3.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit_strength
    return m

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x ** 2.2 for x in c] + [a])   # sRGB -> linear factor

def new_bm(): return bmesh.new()

def uvlayer(bm): return bm.loops.layers.uv.verify()

def box_uv(bm, faces, scale=1.0, off=(0, 0, 0)):
    uv = uvlayer(bm)
    for f in faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            c = l.vert.co + Vector(off)
            if ax == 0: l[uv].uv = (c.y / scale, c.z / scale)
            elif ax == 1: l[uv].uv = (c.x / scale, c.z / scale)
            else: l[uv].uv = (c.x / scale, c.y / scale)

def add_box(bm, center, size, mi=0, rot=None, uvs=1.0):
    r = bmesh.ops.create_cube(bm, size=1.0); vs = r['verts']
    M = rot if rot is not None else Matrix.Identity(3)
    for v in vs:
        p = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        v.co = M @ p + Vector(center)
    fs = list({f for v in vs for f in v.link_faces})
    for f in fs: f.material_index = mi
    bm.normal_update(); box_uv(bm, fs, uvs)
    return fs

def boxmm(bm, mn, mx, mi=0, uvs=1.0):
    c = [(a + b) / 2 for a, b in zip(mn, mx)]; s = [b - a for a, b in zip(mn, mx)]
    return add_box(bm, c, s, mi, None, uvs)

def face_rect_uv(bm, faces, normal, rect, axes):
    """Map faces whose normal ~ normal onto UV rect (u0,v0,u1,v1) using two world axes (ai, bi)."""
    uv = uvlayer(bm)
    for f in faces:
        if f.normal.dot(Vector(normal)) < 0.9: continue
        cs = [l.vert.co for l in f.loops]
        a = [c[axes[0]] for c in cs]; b = [c[axes[1]] for c in cs]
        for l in f.loops:
            ua = (l.vert.co[axes[0]] - min(a)) / max(1e-6, max(a) - min(a))
            vb = (l.vert.co[axes[1]] - min(b)) / max(1e-6, max(b) - min(b))
            if len(axes) > 2 and axes[2]: ua = 1 - ua
            l[uv].uv = (rect[0] + ua * (rect[2] - rect[0]), rect[1] + vb * (rect[3] - rect[1]))

def tube(bm, pts, radii, seg=8, mi=0, vscale=1.2):
    uv = uvlayer(bm); rings = []
    t_prev = None; nrm = None; acc = 0.0; vcoords = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if nrm is None:
            nrm = t.orthogonal().normalized()
        else:
            nrm = (nrm - t * nrm.dot(t)).normalized()
        bin_ = t.cross(nrm)
        if i > 0: acc += (p - pts[i - 1]).length
        vcoords.append(acc / vscale)
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            ring.append(bm.verts.new(p + (nrm * math.cos(a) + bin_ * math.sin(a)) * radii[i]))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            f = bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
            f.material_index = mi
            us = [j / seg, (j + 1) / seg, (j + 1) / seg, j / seg]; vs = [vcoords[i], vcoords[i], vcoords[i + 1], vcoords[i + 1]]
            for l, u, v in zip(f.loops, us, vs): l[uv].uv = (u, v)
    return rings

def quad(bm, c, ax_u, ax_v, w, h, mi, uvrect):
    uv = uvlayer(bm)
    c = Vector(c); u = Vector(ax_u).normalized() * w / 2; v = Vector(ax_v).normalized() * h / 2
    vs = [bm.verts.new(c - u - v), bm.verts.new(c + u - v), bm.verts.new(c + u + v), bm.verts.new(c - u + v)]
    f = bm.faces.new(vs); f.material_index = mi
    for l, (a, b) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uv].uv = (uvrect[0] + a * (uvrect[2] - uvrect[0]), uvrect[1] + b * (uvrect[3] - uvrect[1]))
    return f

ATLAS = [(0, 0.5, 0.5, 1), (0.5, 0.5, 1, 1), (0, 0, 0.5, 0.5), (0.5, 0, 1, 0.5)]   # tile i -> uv rect (Blender v up)

def finish(name, bm, mats, smooth=False):
    me = bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def tri_count():
    d = {}
    for ob in bpy.context.scene.objects:
        if ob.type == 'MESH':
            ob.data.calc_loop_triangles(); d[ob.name] = len(ob.data.loop_triangles)
    return d

def export(fname):
    tc = tri_count()
    bpy.ops.export_scene.gltf(filepath=OUT + fname, export_format='GLB', export_yup=True, export_apply=True)
    p = OUT + 'tri_counts.json'; allc = json.load(open(p)) if os.path.exists(p) else {}
    allc[fname] = {'objects': tc, 'total': sum(tc.values())}; json.dump(allc, open(p, 'w'), indent=1)
    print('EXPORTED', fname, sum(tc.values()), 'tris', os.path.getsize(OUT + fname) // 1024, 'KB')

# =====================================================================
def build_tree():
    reset(); R = random.Random(3)
    m_bark = mat('Bark_MossyCherry', 'bark_moss.png', 'bark_moss_n.png', rough=0.88, nstr=1.4)
    m_bl = mat('FOLIAGE_Blossom', 'blossom_atlas.png', rough=0.7, alpha=True)
    bm = new_bm(); anchors = []
    def path(p0, d, L, n, bend, droop, twist):
        pts = [Vector(p0)]; d = Vector(d).normalized(); p = Vector(p0)
        for i in range(1, n + 1):
            t = i / n
            nz = Vector((noise.noise(p * 0.7 + Vector((1, 2, 3))), noise.noise(p * 0.7 + Vector((5, 1, 7))), 0.3 * noise.noise(p * 0.7)))
            d = (d + nz * bend + Vector((0, 0, -droop * t)) + Vector((-d.y, d.x, 0)) * twist).normalized()
            p = p + d * (L / n); pts.append(p.copy())
        return pts
    def branch(p0, d, L, r0, depth):
        n = max(4, int(L * 3))
        pts = path(p0, d, L, n, 0.35, 0.18 if depth > 0 else 0.0, 0.06)
        radii = [r0 * (1 - 0.72 * i / n) for i in range(n + 1)]
        tube(bm, pts, radii, seg=10 if depth == 0 else (7 if depth == 1 else 5), mi=0, vscale=1.0 + r0)
        if depth >= 2:
            for i in range(n // 3, n + 1): anchors.append((pts[i], depth))
        if depth < 3:
            k = {0: 4, 1: 3, 2: 3}[depth]
            for j in range(k):
                ti = R.randint(int(n * 0.35), n - 1)
                base = pts[ti]; dd = (pts[ti + 1] - pts[ti]).normalized()
                side = dd.cross(Vector((0, 0, 1)))
                if side.length < 0.01: side = Vector((1, 0, 0))
                side = Matrix.Rotation(R.uniform(0, 2 * math.pi), 3, dd) @ side.normalized()
                nd = (dd * 0.6 + side * 0.8 + Vector((0, 0, 0.35))).normalized()
                branch(base, nd, L * R.uniform(0.45, 0.62), radii[ti] * 0.62, depth + 1)
    # twisted trunk leaning toward the street (Blender -X)
    trunk = []
    for i in range(9):
        t = i / 8
        trunk.append(Vector((-0.55 * t ** 1.4 + 0.12 * math.sin(t * 5), 0.15 * math.sin(t * 4 + 1), -0.35 + 2.65 * t)))
    tube(bm, trunk, [0.36 - 0.13 * (i / 8) + (0.08 if i == 0 else 0) for i in range(9)], seg=12, mi=0, vscale=1.4)
    top = trunk[-1]
    limbs = [(-1.0, 0.3, 0.5, 5.6), (-0.8, -0.8, 0.55, 5.0), (-0.3, 1.0, 0.6, 4.6), (0.8, 0.6, 0.7, 4.0), (0.7, -0.6, 0.75, 3.9), (-0.25, 0.0, 1.3, 3.6)]
    for (dx, dy, dz, L) in limbs:
        branch(top - Vector((0, 0, R.uniform(0, 0.5))), (dx, dy, dz), L, 0.19, 0)
    trunk_ob = finish('CherryTrunk', bm, [m_bark], smooth=True)
    # blossom canopy cards (crossed quads with multi-tone atlas tiles)
    bm2 = new_bm(); cards = 0
    R.shuffle(anchors)
    for (p, depth) in anchors[: 640]:
        for k in range(2):
            c = p + Vector((R.uniform(-0.35, 0.35), R.uniform(-0.35, 0.35), R.uniform(-0.15, 0.35)))
            s = R.uniform(0.9, 1.7) * (1.15 if depth == 2 else 1.0)
            nrm = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0.2, 1.4))).normalized()
            u = nrm.orthogonal().normalized(); v = nrm.cross(u)
            rot = R.uniform(0, 6.28); u, v = u * math.cos(rot) + v * math.sin(rot), -u * math.sin(rot) + v * math.cos(rot)
            tile = ATLAS[R.choices([0, 1, 2, 3], [3, 3, 2, 2])[0]]
            quad(bm2, c, u, v, s, s, 0, tile); quad(bm2, c, u, nrm, s, s * 0.8, 0, tile); cards += 2
    can = finish('BlossomCanopy', bm2, [m_bl])
    print('tree anchors', len(anchors), 'cards', cards)
    export('cherry_blossom_tree.glb')

# =====================================================================
def rock_height(x, y):
    """Rockery soil surface (Blender z) for 3.45 <= x <= 10; terraces rising away from the street."""
    t = min(1, max(0, (x - 3.45) / 4.6))
    terr = 0.78 + 0.55 * (min(1, t * 2.0) ** 0.8) + 0.65 * max(0, (t - 0.5) * 2) ** 0.7
    return terr + 0.12 * noise.noise(Vector((x * 0.35, y * 0.35, 0.5)))

def build_rockery():
    reset(); R = random.Random(11); L = 24.0
    m_sw = mat('WET_SIDEWALK_Slab', 'concrete.png', rough=0.5)
    m_br = mat('Curb_TerracottaBrick', 'brick_curb.png', 'brick_curb_n.png', rough=0.85)
    m_cap = mat('Curb_ConcreteCap', 'concrete.png', color=hexc('#B9AFA2'), rough=0.75)
    m_gr = mat('Ground_MossSoil', 'moss.png', 'moss_n.png', color=hexc('#7E8A68'), rough=0.95)
    m_rk = mat('Rock_Basalt', 'rock_basalt.png', 'rock_basalt_n.png', color=hexc('#D8D6D0'), rough=0.7, nstr=1.3)
    m_ms = mat('Rock_Moss', 'moss.png', 'moss_n.png', color=hexc('#9AA27E'), rough=0.9)
    m_sh = mat('FOLIAGE_Shrub', 'shrub_atlas.png', rough=0.75, alpha=True)
    m_lc = mat('Shrub_LeafCore', 'moss.png', color=hexc('#5E7A55'), rough=0.85)
    m_pt = mat('FOLIAGE_Petals', 'blossom_atlas.png', rough=0.4, alpha=True)
    # sidewalk slabs (expansion joints are real 12 mm gaps)
    bm = new_bm(); n = int(L / 1.5)
    for i in range(n):
        boxmm(bm, (0.0, i * 1.5 + 0.006, -0.05), (3.0, (i + 1) * 1.5 - 0.006, 0.15), 0, 2.0)
    boxmm(bm, (0.0, 0, -0.12), (3.0, L, -0.04), 0, 2.0)          # joint bed (dark under gaps)
    finish('SidewalkSlabs', bm, [m_sw])
    # brick retaining curb + concrete cap
    bm = new_bm()
    boxmm(bm, (3.0, 0, -0.05), (3.42, L, 0.74), 0, 0.8)
    boxmm(bm, (2.97, 0, 0.74), (3.46, L, 0.82), 1, 1.0)
    finish('RetainingCurb', bm, [m_br, m_cap])
    # terraced soil
    bm = new_bm(); uv = uvlayer(bm)
    xs = [3.42 + i * 0.35 for i in range(20)]; ys = [j * 0.5 for j in range(int(L / 0.5) + 1)]
    grid = [[bm.verts.new((x, y, rock_height(x, y) if x > 3.45 else 0.8)) for x in xs] for y in ys]
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            f = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
            for l in f.loops: l[uv].uv = (l.vert.co.x / 2.5, l.vert.co.y / 2.5)
    finish('RockerySoil', bm, [m_gr], smooth=True)
    # basalt boulders with moss on their up-facing sides
    bm = new_bm(); nrocks = 0
    for k in range(46):
        x = R.uniform(3.7, 8.6); y = R.uniform(0.3, L - 0.3)
        if k < 16: x = R.uniform(3.6, 4.6)          # big front row holding the bank
        s = R.uniform(0.45, 1.15) * (1.2 if k < 16 else 1.0)
        r = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        vs = r['verts']; seed = Vector((R.uniform(0, 99), R.uniform(0, 99), R.uniform(0, 99)))
        sc = Vector((s * R.uniform(0.95, 1.35), s * R.uniform(0.8, 1.15), s * R.uniform(0.5, 0.75)))
        rz = R.uniform(0, 6.28)
        planes = []
        for _ in range(11):
            pn = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.6, 1))).normalized()
            planes.append((pn, R.uniform(0.72, 0.97)))
        for v in vs:
            d = v.co.normalized(); rr = 1.0
            for pn, o in planes:
                c_ = d.dot(pn)
                if c_ > 0.05: rr = min(rr, o / c_)
            rr *= 1 + 0.05 * noise.noise(d * 3.0 + seed) + 0.02 * noise.noise(d * 9.0 + seed)
            d = d * rr
            d.z = max(d.z, -0.55)
            p = Vector((d.x * sc.x, d.y * sc.y, d.z * sc.z))
            p = Matrix.Rotation(rz, 3, 'Z') @ p
            v.co = p + Vector((x, y, rock_height(x, y) - 0.12 * s))
        fs = list({f for v in vs for f in v.link_faces}); bm.normal_update()
        for f in fs:
            c = f.calc_center_median()
            m = f.normal.z + 0.3 * noise.noise(c * 1.7 + seed) > 0.74
            f.material_index = 1 if m else 0
        box_uv(bm, fs, 1.6)
        nrocks += 1
    finish('BasaltBoulders', bm, [m_rk, m_ms], smooth=True)
    # rhododendron / azalea shrubs: leafy core + flowering cards
    bm = new_bm()
    for k in range(7):
        x = R.uniform(5.2, 8.3); y = 1.5 + k * (L - 3) / 6 + R.uniform(-0.8, 0.8)
        z0 = rock_height(x, y); rad = R.uniform(0.7, 1.15)
        r = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in r['verts']:
            d = v.co.copy(); d *= 1 + 0.15 * noise.noise(d * 2 + Vector((k, 0, 0)))
            v.co = Vector((d.x * rad * 0.8, d.y * rad * 0.8, max(d.z, -0.3) * rad * 0.6)) + Vector((x, y, z0 + rad * 0.3))
        fs = list({f for v in r['verts'] for f in v.link_faces})
        for f in fs: f.material_index = 1
        bm.normal_update(); box_uv(bm, fs, 1.5)
        flower_tile = [0, 1, 2][k % 3]
        for c in range(72):
            th = R.uniform(0, 6.28); ph = R.uniform(0.05, 1.35)
            dn = Vector((math.cos(th) * math.sin(ph), math.sin(th) * math.sin(ph), math.cos(ph)))
            ctr = Vector((x, y, z0 + rad * 0.35)) + Vector((dn.x * rad * 1.0, dn.y * rad * 1.0, dn.z * rad * 0.8))
            u = dn.orthogonal().normalized(); v = dn.cross(u); s = R.uniform(0.55, 0.95)
            tile = ATLAS[flower_tile if R.random() < 0.7 else 3]
            quad(bm, ctr, u, v, s, s, 0, tile)
    finish('FloweringShrubs', bm, [m_sh, m_lc], smooth=False)
    # a scatter of fallen cherry petals on the wet slabs
    bm = new_bm()
    for k in range(90):
        x = R.uniform(0.3, 2.9); y = R.uniform(0, L) if k > 30 else R.uniform(3, 12)
        a = R.uniform(0, 6.28); s = R.uniform(0.16, 0.3)
        tr = ATLAS[R.choice([0, 1, 3])]
        quad(bm, (x, y, 0.153), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0), s, s, 0, tr)
    finish('FallenPetals', bm, [m_pt])
    # bank top lawn strip (behind rockery)
    bm = new_bm(); boxmm(bm, (8.3, 0, 1.0), (10.5, L, rock_height(8.3, 0) - 0.02), 0, 2.5)
    finish('BankTop', bm, [m_gr])
    export('mossy_rockery_curb.glb')

# =====================================================================
def build_buildings():
    reset(); R = random.Random(21)
    mats = {
      'sid': mat('Siding_Lap', 'siding_lap.png', 'siding_lap_n.png', rough=0.78),
      'trim': mat('Trim_PaintedWhite', None, color=hexc('#E6E0D2'), rough=0.6),
      'wood': mat('Wood_DarkStain', 'wood_planks.png', 'wood_planks_n.png', color=hexc('#7A6658'), rough=0.7),
      'glow': mat('GLOW_Window', 'window_glow.png', rough=0.08, emit='window_glow.png', emit_strength=1.6),
      'sign': mat('Shop_Signs', 'shop_signs.png', rough=0.55),
      'roof': mat('Roof_Shingles', 'roof_shingles.png', rough=0.85),
      'conc': mat('Foundation_Concrete', 'concrete.png', rough=0.85),
      'deck': mat('Porch_DeckPlanks', 'wood_planks.png', 'wood_planks_n.png', rough=0.62),
      'brick': mat('Chimney_Brick', 'brick_curb.png', 'brick_curb_n.png', rough=0.85),
    }
    sid_cols = ['#CFC4AE', '#8FA197', '#7E8EA0', '#B4795E', '#D8CFB8']
    awn_cols = ['#2F5A4E', '#8E2F26', '#3A4A66', '#6B5B2E', '#4A3A30']
    awn = [mat('Awning_Corrugated_%d' % i, 'corrugated.png', 'corrugated_n.png', color=hexc(c), rough=0.42, metal=0.35) for i, c in enumerate(awn_cols)]
    sidm = [mat('Siding_%d' % i, 'siding_lap.png', 'siding_lap_n.png', color=hexc(c), rough=0.78) for i, c in enumerate(sid_cols)]
    order = ['trim', 'wood', 'glow', 'sign', 'roof', 'conc', 'deck', 'brick']
    MI = {k: i for i, k in enumerate(order)}
    base_mats = [mats[k] for k in order]
    # ---------------- storefront row (left side, facing +X toward the road) ----------------
    bm = new_bm(); allm = base_mats + sidm + awn
    SID0 = len(base_mats); AWN0 = SID0 + len(sidm)
    X = -14.2; y0 = 0.0; G = 0.15
    widths = [8.0, 9.0, 7.5, 10.0, 9.0]; heights = [4.7, 6.3, 4.3, 5.4, 7.2]
    for i, (w, H) in enumerate(zip(widths, heights)):
        y1 = y0 + w
        boxmm(bm, (X - 10, y0, G - 0.3), (X, y1, H), SID0 + i, 2.4)                       # body
        boxmm(bm, (X - 10, y0 - 0.02, H - 0.05), (X + 0.12, y1 + 0.02, H + 0.22), MI['trim'], 1)   # cornice
        boxmm(bm, (X - 9.8, y0 + 0.2, H - 0.3), (X - 0.2, y1 - 0.2, H - 0.05), MI['roof'], 3)
        for yy in (y0 + 0.05, y1 - 0.25):                                                  # corner pilasters
            boxmm(bm, (X, yy, G), (X + 0.12, yy + 0.2, H - 0.05), MI['trim'], 1)
        boxmm(bm, (X, y0 + 0.3, G), (X + 0.1, y1 - 0.3, G + 0.6), MI['wood'], 1)             # bulkhead
        door_y = y0 + (w * 0.5 if i % 2 else w * 0.78)
        # display windows either side of the door
        for (a, b) in ((y0 + 0.45, door_y - 0.75), (door_y + 0.75, y1 - 0.45)):
            if b - a < 0.6: continue
            boxmm(bm, (X + 0.02, a, G + 0.6), (X + 0.06, b, G + 2.75), MI['glow'], 1)
            face_rect_uv(bm, bm.faces[-6:], (1, 0, 0), (0, 0, 1, 1), (1, 2))
            boxmm(bm, (X + 0.02, a - 0.08, G + 2.75), (X + 0.12, b + 0.08, G + 2.87), MI['trim'], 1)
            boxmm(bm, (X + 0.02, a - 0.08, G + 0.55), (X + 0.14, b + 0.08, G + 0.65), MI['trim'], 1)
            for yy in (a - 0.06, b - 0.02):
                boxmm(bm, (X + 0.02, yy, G + 0.6), (X + 0.11, yy + 0.08, G + 2.8), MI['trim'], 1)
        boxmm(bm, (X - 0.05, door_y - 0.5, G), (X + 0.06, door_y + 0.5, G + 2.35), MI['wood'], 1)    # door
        boxmm(bm, (X + 0.06, door_y - 0.32, G + 1.2), (X + 0.08, door_y + 0.32, G + 2.1), MI['glow'], 1)
        face_rect_uv(bm, bm.faces[-6:], (1, 0, 0), (0.3, 0.2, 0.7, 0.8), (1, 2))
        # corrugated awning sloping toward the street + brackets
        aw = Matrix.Rotation(math.radians(-14), 3, 'Y')
        add_box(bm, (X + 0.85, (y0 + y1) / 2, G + 3.0), (1.75, w - 0.5, 0.05), AWN0 + i, aw, 1.2)
        for yy in (y0 + 0.5, y1 - 0.5):
            add_box(bm, (X + 0.6, yy, G + 3.35), (0.05, 0.05, 1.3), MI['wood'], Matrix.Rotation(math.radians(-50), 3, 'Y'), 1)
        # sign board above the awning
        if i != 4:
            boxmm(bm, (X + 0.0, y0 + w * 0.12, G + 3.45), (X + 0.1, y1 - w * 0.12, G + 4.1), MI['sign'], 1)
            row = i % 4; face_rect_uv(bm, bm.faces[-6:], (1, 0, 0), (0, 1 - (row + 1) / 4, 1, 1 - row / 4), (1, 2))
        # upper floor windows
        if H > 5.6:
            for k in range(3):
                yc = y0 + w * (k + 1) / 4
                boxmm(bm, (X + 0.0, yc - 0.55, G + 4.5), (X + 0.06, yc + 0.55, G + 5.9), MI['glow'], 1)
                face_rect_uv(bm, bm.faces[-6:], (1, 0, 0), (0.05, 0.1, 0.5, 0.9), (1, 2))
                boxmm(bm, (X + 0.0, yc - 0.65, G + 4.4), (X + 0.12, yc + 0.65, G + 4.5), MI['trim'], 1)
                boxmm(bm, (X + 0.0, yc - 0.65, G + 5.9), (X + 0.12, yc + 0.65, G + 6.02), MI['trim'], 1)
        y0 = y1 + 0.05
    finish('StorefrontRow', bm, allm)
    # ---------------- hillside porch cottage (right side, up on the bank, facing -X) ----------------
    bm = new_bm()
    cream = mat('Siding_Cream', 'siding_lap.png', 'siding_lap_n.png', color=hexc('#EAE2CF'), rough=0.75)
    red = mat('Porch_RoofRedMetal', 'corrugated.png', 'corrugated_n.png', color=hexc('#8E3428'), rough=0.4, metal=0.3)
    door = mat('Door_Teal', 'wood_planks.png', color=hexc('#2F5C5A'), rough=0.5)
    allm2 = base_mats + [cream, red, door]; CR, RD, DR = len(base_mats), len(base_mats) + 1, len(base_mats) + 2
    GZ = 2.0; FZ = 2.62; hx0, hx1, hy0, hy1 = 12.2, 19.6, 2.2, 11.8
    boxmm(bm, (hx0 - 0.1, hy0 - 0.1, GZ - 0.6), (hx1 + 0.1, hy1 + 0.1, FZ), MI['conc'], 2)
    boxmm(bm, (hx0, hy0, FZ), (hx1, hy1, FZ + 3.0), CR, 2.4)
    # gable ends (triangles) + roof planes, ridge along Y
    rz = FZ + 3.0; ridge = rz + 2.2; xm = (hx0 + hx1) / 2
    uv = uvlayer(bm)
    for yy in (hy0, hy1):
        vs = [bm.verts.new((hx0, yy, rz)), bm.verts.new((hx1, yy, rz)), bm.verts.new((xm, yy, ridge))]
        f = bm.faces.new(vs if yy == hy1 else vs[::-1]); f.material_index = CR
        bm.normal_update(); box_uv(bm, [f], 2.4)
    half = (hx1 - hx0) / 2 + 0.5; sl = math.atan2(2.2, (hx1 - hx0) / 2); Lr = half / math.cos(sl)
    for sgn in (-1, 1):
        rot = Matrix.Rotation(-sgn * sl, 3, 'Y')
        cx = xm + sgn * (Lr / 2) * math.cos(sl); cz = ridge - (Lr / 2) * math.sin(sl) + 0.08
        add_box(bm, (cx, (hy0 + hy1) / 2, cz), (Lr + 0.05, hy1 - hy0 + 0.9, 0.14), MI['roof'], rot, 2.5)
    # chimney
    boxmm(bm, (16.8, 4.0, rz), (17.5, 4.7, ridge + 0.9), MI['brick'], 0.8)
    # porch deck, posts, railing, shed roof, steps
    px0 = 10.0
    boxmm(bm, (px0, hy0 + 0.3, FZ - 0.25), (hx0, hy1 - 0.3, FZ), MI['deck'], 1.2)
    boxmm(bm, (px0 + 0.05, hy0 + 0.35, GZ - 0.3), (px0 + 0.15, hy1 - 0.35, FZ - 0.25), MI['trim'], 1)  # skirt
    posts = [hy0 + 0.4, 5.4, 8.6, hy1 - 0.4]
    for yy in posts:
        boxmm(bm, (px0 + 0.1, yy - 0.08, FZ), (px0 + 0.26, yy + 0.08, FZ + 2.65), MI['trim'], 1)
    step_y0, step_y1 = 6.2, 7.8
    for seg in ((hy0 + 0.4, step_y0), (step_y1, hy1 - 0.4)):
        boxmm(bm, (px0 + 0.12, seg[0], FZ + 0.88), (px0 + 0.24, seg[1], FZ + 0.95), MI['trim'], 1)
        boxmm(bm, (px0 + 0.12, seg[0], FZ + 0.08), (px0 + 0.24, seg[1], FZ + 0.14), MI['trim'], 1)
        yy = seg[0] + 0.12
        while yy < seg[1] - 0.06:
            boxmm(bm, (px0 + 0.15, yy, FZ + 0.14), (px0 + 0.21, yy + 0.04, FZ + 0.88), MI['trim'], 1); yy += 0.14
    for s in range(3):
        boxmm(bm, (px0 - 0.32 * (s + 1), step_y0, GZ - 0.2), (px0 - 0.32 * s, step_y1, FZ - 0.2 * (s + 1) + 0.02), MI['deck'], 1)
    boxmm(bm, (px0 + 0.05, hy0 + 0.2, FZ + 2.6), (px0 + 0.3, hy1 - 0.2, FZ + 2.82), MI['trim'], 1)    # beam
    add_box(bm, ((px0 + hx0) / 2 - 0.15, (hy0 + hy1) / 2, FZ + 2.98), (hx0 - px0 + 0.75, hy1 - hy0 + 0.2, 0.05), RD, Matrix.Rotation(math.radians(-9), 3, 'Y'), 1.2)
    # facade windows + door
    for (a, b) in ((3.2, 4.8), (8.8, 10.4)):
        boxmm(bm, (hx0 - 0.04, a, FZ + 0.85), (hx0, b, FZ + 2.35), MI['glow'], 1)
        face_rect_uv(bm, bm.faces[-6:], (-1, 0, 0), (0.05, 0.05, 0.95, 0.95), (1, 2, True))
        boxmm(bm, (hx0 - 0.1, a - 0.1, FZ + 0.75), (hx0, b + 0.1, FZ + 0.85), MI['trim'], 1)
        boxmm(bm, (hx0 - 0.1, a - 0.1, FZ + 2.35), (hx0, b + 0.1, FZ + 2.47), MI['trim'], 1)
        boxmm(bm, (hx0 - 0.08, (a + b) / 2 - 0.03, FZ + 0.85), (hx0 - 0.02, (a + b) / 2 + 0.03, FZ + 2.35), MI['trim'], 1)
    boxmm(bm, (hx0 - 0.06, 6.5, FZ), (hx0, 7.5, FZ + 2.1), DR, 1)
    boxmm(bm, (hx0 - 0.08, 6.75, FZ + 1.3), (hx0 - 0.05, 7.25, FZ + 1.85), MI['glow'], 1)
    face_rect_uv(bm, bm.faces[-6:], (-1, 0, 0), (0.3, 0.3, 0.7, 0.7), (1, 2))
    boxmm(bm, (hx0 - 0.1, 6.4, FZ + 2.1), (hx0, 7.6, FZ + 2.22), MI['trim'], 1)
    # side windows (visible on the uphill gable end)
    for xx in (14.0, 17.4):
        boxmm(bm, (xx - 0.6, hy0 - 0.04, FZ + 0.9), (xx + 0.6, hy0, FZ + 2.3), MI['glow'], 1)
        face_rect_uv(bm, bm.faces[-6:], (0, -1, 0), (0.1, 0.1, 0.6, 0.9), (0, 2))
    finish('PorchCottage', bm, allm2)
    export('pnw_porch_storefront.glb')

# =====================================================================
def build_pole():
    reset()
    m_w = mat('Wood_Pole', 'wood_pole.png', rough=0.82)
    m_ins = mat('Insulator_Glass', None, color=hexc('#6F8F84'), rough=0.15)
    m_met = mat('Metal_Galvanized', None, color=hexc('#8B8D8E'), rough=0.38, metal=0.9)
    m_head = mat('Lamp_HeadPainted', None, color=hexc('#6C6F70'), rough=0.45, metal=0.5)
    m_lens = mat('GLOW_LampLens', None, color=hexc('#FFE2B0'), rough=0.2, emit=None)
    m_lens.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = hexc('#FFC27A')
    m_lens.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 4.0
    m_tx = mat('Transformer_Grey', None, color=hexc('#7D8285'), rough=0.5, metal=0.6)
    bm = new_bm()
    pts = [Vector((0, 0, -0.6 + 12.2 * i / 8)) for i in range(9)]
    tube(bm, pts, [0.17 - 0.06 * i / 8 for i in range(9)], seg=12, mi=0, vscale=2.0)
    boxmm(bm, (-1.25, -0.06, 10.3), (1.25, 0.06, 10.42), 0, 1)                       # crossarm
    for s in (-1, 1):
        add_box(bm, (s * 0.42, 0.09, 9.95), (0.04, 0.03, 0.95), 2, Matrix.Rotation(s * math.radians(50), 3, 'Y'), 1)
    ins = [(-1.05, 10.42), (-0.45, 10.42), (0.45, 10.42), (1.05, 10.42)]
    for (x, z) in ins:
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.07, radius2=0.04, depth=0.16)
        for v in r['verts']: v.co += Vector((x, 0, z + 0.08))
        for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = 1
        t = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.012, radius2=0.012, depth=0.08)
        for v in t['verts']: v.co += Vector((x, 0, z + 0.2))
        for f in {f for v in t['verts'] for f in v.link_faces}: f.material_index = 2
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.07, radius2=0.04, depth=0.18)
    for v in r['verts']: v.co += Vector((0, 0, 11.68))
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = 1
    # secondary rack with spool insulators (wire hooks)
    boxmm(bm, (0.12, -0.03, 8.3), (0.18, 0.03, 9.0), 2, 1)
    for z in (8.4, 8.65, 8.9):
        r = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.045, radius2=0.045, depth=0.08)
        for v in r['verts']: v.co = Vector((v.co.x, v.co.z, v.co.y)) + Vector((0.24, 0, z))
        for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = 1
    # pole-top transformer can
    r = bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.26, radius2=0.26, depth=0.95)
    for v in r['verts']: v.co += Vector((0.0, 0.45, 9.1))
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = 5
    # streetlamp arm toward the road (Blender -X) + cobra-head fixture with warm lens
    arm = [Vector((-0.12, 0, 7.6)), Vector((-0.8, 0, 7.95)), Vector((-1.6, 0, 8.08)), Vector((-2.35, 0, 8.05))]
    tube(bm, arm, [0.045, 0.04, 0.035, 0.035], seg=8, mi=2, vscale=1)
    r = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    for v in r['verts']:
        c = v.co; v.co = Vector((c.x * 0.42, c.y * 0.2, max(c.z, -0.15) * 0.14)) + Vector((-2.55, 0, 8.04))
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = 3
    boxmm(bm, (-2.85, -0.12, 7.88), (-2.3, 0.12, 7.9), 4, 1)                        # lens
    o = finish('UtilityPoleStreetlamp', bm, [m_w, m_ins, m_met, m_head, m_lens, m_tx], smooth=False)
    export('harbor_streetlamp.glb')

# =====================================================================
def build_backdrop():
    reset()
    prof = json.load(open(TEX + 'ridge_profiles.json'))
    layers = [('Foothills', 'ridge_foothills.png', prof['foothills'], 950, -60, 120, 1.3),
              ('MidRidge', 'ridge_mid.png', prof['midridge'], 1700, -60, 230, 1.4),
              ('OlympicRange', 'ridge_olympics.png', prof['olympics'], 2900, -120, 1150, 0.9)]
    for (name, tex, p, Rr, base, amp, back) in layers:
        m = mat('BACKDROP_' + name + '_Painted', tex, rough=0.95)
        bm = new_bm(); uv = uvlayer(bm); N = len(p); rows = 6
        A0, A1 = math.radians(-80), math.radians(80)
        grid = []
        for j in range(rows + 1):
            f = j / rows; row = []
            for i in range(N):
                a = A0 + (A1 - A0) * i / (N - 1)
                h = amp * p[i] * f
                rr = Rr + (amp * p[i]) * back * f * (1 - 0.3 * f)       # slopes lean back -> lit, not a flat wall
                row.append(bm.verts.new((rr * math.sin(a), rr * math.cos(a), base + h)))
            grid.append(row)
        for j in range(rows):
            for i in range(N - 1):
                fc = bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                for l, (ii, jj) in zip(fc.loops, [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                    l[uv].uv = (ii / (N - 1), p[ii] * jj / rows)
        bm.normal_update()
        for fc in bm.faces:            # make sure fronts face the town (origin)
            c = fc.calc_center_median()
            if fc.normal.dot(Vector((-c.x, -c.y, 0))) < 0: fc.normal_flip()
        finish(name, bm, [m], smooth=True)
    # low mist cards hugging the mountain bases
    mm = mat('MIST_LowCloud', 'mist_card.png', rough=1.0, alpha=True)
    bm = new_bm(); R = random.Random(5)
    for k in range(26):
        a = math.radians(R.uniform(-70, 70)); far = k < 16
        rr = R.uniform(2300, 2550) if far else R.uniform(1250, 1500)
        w = R.uniform(500, 900) if far else R.uniform(300, 520)
        z = R.uniform(60, 260) if far else R.uniform(-10, 60)
        c = Vector((rr * math.sin(a), rr * math.cos(a), z))
        u = Vector((math.cos(a), -math.sin(a), 0))
        quad(bm, c, u, (0, 0, 1), w, w * 0.3, 0, (0, 0, 1, 1))
    finish('LowMistCards', bm, [mm])
    export('olympic_ridge_backdrop.glb')

for w in WHICH:
    {'tree': build_tree, 'rockery': build_rockery, 'buildings': build_buildings, 'pole': build_pole, 'backdrop': build_backdrop}[w]()
