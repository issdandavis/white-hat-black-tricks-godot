# Harbor End vehicle pack - original procedural models built in Blender 5.3 (headless).
# Run: /workspace/gamedev/tools/blender/blender-5.3.0-linux-x64/blender -b --factory-startup -P build_vehicles.py
# Output: ../glb/*.glb, ../textures/*.png, ../src/build_stats.json
# Authoring frame = game frame: +Z forward, +Y up, origin = footprint centre on the ground.
# (The Harbor State loop bus is authored +X forward to match the placeholder bus node - see note.md.)
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, ".."))
GLB = os.path.join(OUT, "glb"); TEX = os.path.join(OUT, "textures")
os.makedirs(GLB, exist_ok=True); os.makedirs(TEX, exist_ok=True)
FONT = "/usr/share/fonts/truetype/sand-box/google/Noto Sans/NotoSans-VariableFont_wdth,wght.ttf"

def srgb(c):
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)

# ------------------------------------------------------------------ materials
MATS = {}
def mat(name, color=(0.8, 0.8, 0.8), rough=0.5, metal=0.0, coat=0.0, emis=None, emis_str=0.0,
        tex=None, alpha=False):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(color), 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        try:
            b.inputs["Coat Weight"].default_value = coat
        except KeyError:
            pass
    if emis is not None:
        b.inputs["Emission Color"].default_value = (*srgb(emis), 1.0)
        b.inputs["Emission Strength"].default_value = emis_str
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(tex)
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha:
            m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        if emis is not None:
            m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    m.use_backface_culling = True
    MATS[name] = m
    return m

def make_materials():
    MATS.clear()
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        bpy.data.images.remove(im)
    mat("paint", (0.80, 0.81, 0.82), 0.32, 0.35, coat=0.8)
    mat("paint_accent", (0.10, 0.40, 0.45), 0.36, 0.3, coat=0.6)
    mat("paint_cream", (0.91, 0.87, 0.76), 0.38, 0.2, coat=0.5)
    mat("glass", (0.035, 0.055, 0.07), 0.04, 0.25)
    mat("glass_side", (0.05, 0.07, 0.085), 0.06, 0.25)
    mat("trim", (0.045, 0.046, 0.05), 0.62)
    mat("trim_grey", (0.25, 0.26, 0.27), 0.55)
    mat("chrome", (0.80, 0.81, 0.82), 0.14, 1.0)
    mat("rubber", (0.035, 0.035, 0.038), 0.9)
    mat("rim", (0.66, 0.67, 0.69), 0.28, 0.9)
    mat("rim_dark", (0.16, 0.16, 0.17), 0.45, 0.6)
    # night lighting rule: headlights warm-white / LED, taillights red
    mat("headlight", (0.92, 0.93, 0.90), 0.08, 0.0, emis=(1.0, 0.95, 0.86), emis_str=0.6)
    mat("indicator", (0.95, 0.62, 0.2), 0.2, emis=(1.0, 0.55, 0.12), emis_str=0.15)
    mat("taillight", (0.42, 0.03, 0.035), 0.15, emis=(1.0, 0.06, 0.04), emis_str=0.5)
    mat("reverse", (0.9, 0.9, 0.88), 0.15, emis=(1.0, 0.97, 0.9), emis_str=0.0)
    mat("interior", (0.07, 0.07, 0.075), 0.85)
    mat("seat", (0.16, 0.22, 0.30), 0.8)
    mat("dest_sign", (1, 1, 1), 0.3, emis=(1.0, 0.72, 0.25), emis_str=1.6, tex=os.path.join(TEX, "bus_dest_front.png"))
    mat("dest_sign_side", (1, 1, 1), 0.3, emis=(1.0, 0.72, 0.25), emis_str=1.4, tex=os.path.join(TEX, "bus_dest_side.png"))
    mat("plate_bus", (1, 1, 1), 0.4, tex=os.path.join(TEX, "plate_bus.png"))
    mat("plate_car", (1, 1, 1), 0.4, tex=os.path.join(TEX, "plate_car.png"))
    mat("side_logo", (1, 1, 1), 0.45, tex=os.path.join(TEX, "bus_side_logo.png"), alpha=True)
    mat("van_logo", (1, 1, 1), 0.45, tex=os.path.join(TEX, "van_side_logo.png"), alpha=True)
    mat("bed_liner", (0.12, 0.12, 0.125), 0.8)
    mat("rack", (0.08, 0.08, 0.085), 0.5, 0.3)
    mat("wood", (0.55, 0.40, 0.25), 0.7)

# ------------------------------------------------------------------ mesh builder (game frame -> Blender Z-up)
class MB:
    def __init__(self):
        self.bm = bmesh.new()
        self.lay = self.bm.faces.layers.int.new("mat")
        self.names = []
        self.uvl = self.bm.loops.layers.uv.new("UVMap")
    def mi(self, name):
        if name not in self.names:
            self.names.append(name)
        return self.names.index(name)
    def V(self, p):
        return self.bm.verts.new((p[0], -p[2], p[1]))
    def face(self, vs, m, smooth=True, uvs=None):
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self.mi(m); f.smooth = smooth
        if uvs:
            for lp, uv in zip(f.loops, uvs):
                lp[self.uvl].uv = uv
        return f
    def loft(self, rings, mats, close_start=True, close_end=True, smooth=True, cap_m=None, closed=True, seg_mats=None):
        """rings: list of rings; each ring list of game-frame points. mats: material or list per ring gap."""
        R = [[self.V(p) for p in ring] for ring in rings]
        n = len(rings[0])
        last = n if closed else n - 1
        for i, (a, b) in enumerate(zip(R, R[1:])):
            m = mats[i] if isinstance(mats, list) else mats
            for j in range(last):
                k = (j + 1) % n
                mm = seg_mats(i, j) if seg_mats else m
                self.face([a[j], a[k], b[k], b[j]], mm, smooth)
        if closed and close_start:
            self.face(list(reversed(R[0])), cap_m or (mats[0] if isinstance(mats, list) else mats), smooth)
        if closed and close_end:
            self.face(R[-1], cap_m or (mats[-1] if isinstance(mats, list) else mats), smooth)
        return R
    def box(self, c, s, m, rot=None, smooth=False):
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        pts = [(-hx,-hy,-hz),(hx,-hy,-hz),(hx,hy,-hz),(-hx,hy,-hz),(-hx,-hy,hz),(hx,-hy,hz),(hx,hy,hz),(-hx,hy,hz)]
        vs = []
        for p in pts:
            q = Vector(p)
            if rot is not None:
                q = rot @ q
            vs.append(self.V((q.x + c[0], q.y + c[1], q.z + c[2])))
        for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(0,4,7,3)]:
            self.face([vs[i] for i in f], m, smooth)
    def rbox(self, c, s, r, m, n=3, axis="y"):
        # box rounded in the plane perpendicular to axis
        if axis == "y":
            ha, hb = s[0] / 2, s[2] / 2
        elif axis == "z":
            ha, hb = s[0] / 2, s[1] / 2
        else:
            ha, hb = s[2] / 2, s[1] / 2
        r = max(0.005, min(r, ha * 0.98, hb * 0.98))
        ring = []
        for cx, cz, a0 in [(ha - r, hb - r, 0), (-(ha - r), hb - r, 90), (-(ha - r), -(hb - r), 180), (ha - r, -(hb - r), 270)]:
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n)
                ring.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        rings = []
        if axis == "y":
            for y in (c[1] - s[1] / 2, c[1] + s[1] / 2):
                rings.append([(c[0] + a, y, c[2] + b) for a, b in ring])
        elif axis == "z":
            for z in (c[2] - s[2] / 2, c[2] + s[2] / 2):
                rings.append([(c[0] + a, c[1] + b, z) for a, b in ring])
        else:
            for x in (c[0] - s[0] / 2, c[0] + s[0] / 2):
                rings.append([(x, c[1] + b, c[2] + a) for a, b in ring])
        self.loft(rings, m)
    def cyl(self, c, r, length, axis, m, seg=20, r2=None, smooth=True):
        r2 = r if r2 is None else r2
        rings = []
        for t, rr in ((-length / 2, r), (length / 2, r2)):
            ring = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                u, v = rr * math.cos(a), rr * math.sin(a)
                if axis == "x": p = (c[0] + t, c[1] + u, c[2] + v)
                elif axis == "y": p = (c[0] + u, c[1] + t, c[2] + v)
                else: p = (c[0] + u, c[1] + v, c[2] + t)
                ring.append(p)
            rings.append(ring)
        self.loft(rings, m, smooth=smooth)
    def prism_x(self, poly_zy, x0, x1, m, smooth=False):
        self.loft([[(x0, y, z) for z, y in poly_zy], [(x1, y, z) for z, y in poly_zy]], m, smooth=smooth)
    def prism_z(self, poly_xy, z0, z1, m, smooth=False):
        self.loft([[(x, y, z0) for x, y in poly_xy], [(x, y, z1) for x, y in poly_xy]], m, smooth=smooth)
    def panel(self, pts, m, uvs=None, smooth=False):
        self.face([self.V(p) for p in pts], m, smooth, uvs)
    def tube(self, pts, r, m, seg=8):
        # polyline tube
        rings = []
        P = [Vector(p) for p in pts]
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            a = t.cross(up).normalized(); b = t.cross(a).normalized()
            rings.append([tuple(p + a * (r * math.cos(2 * math.pi * k / seg)) + b * (r * math.sin(2 * math.pi * k / seg))) for k in range(seg)])
        self.loft(rings, m)
    def finish(self, name):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        # open decal panels / disconnected bits can end up inconsistently wound after recalc;
        # orient every face away from the vehicle's central axis (built +Z forward, before any bus rotation)
        from mathutils.bvhtree import BVHTree
        self.bm.faces.ensure_lookup_table()
        self.bm.normal_update()
        bvh = BVHTree.FromBMesh(self.bm)
        flip = []
        for f in self.bm.faces:
            c = f.calc_center_median()
            n = f.normal
            if n.length < 0.5:
                continue
            # majority vote of 3 rays: straight out along normal must escape sooner than inward
            eps = 0.002
            hit_out = bvh.ray_cast(c + n * eps, n, 20.0)[0] is not None
            hit_in = bvh.ray_cast(c - n * eps, -n, 20.0)[0] is not None
            if hit_out and not hit_in:
                flip.append(f)
            elif hit_out == hit_in:
                ref = Vector((c.x, 0.0, c.z - 1.0))
                if ref.length > 1e-4 and n.dot(ref.normalized()) < -0.2:
                    flip.append(f)
        if flip:
            bmesh.ops.reverse_faces(self.bm, faces=flip)
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me); self.bm.free()
        for n in self.names:
            me.materials.append(MATS[n])
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob

def interp(keys, x):
    if x <= keys[0][0]: return keys[0][1]
    if x >= keys[-1][0]: return keys[-1][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= x <= b:
            t = (x - a) / (b - a) if b > a else 0
            t = t * t * (3 - 2 * t)
            return va + (vb - va) * t
    return keys[-1][1]

def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append(tuple(u**3 * p0[k] + 3 * u * u * t * p1[k] + 3 * u * t * t * p2[k] + t**3 * p3[k] for k in range(2)))
    return out

def dedupe(pts, eps=1e-4):
    out = []
    for p in pts:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > eps:
            out.append(p)
    return out
