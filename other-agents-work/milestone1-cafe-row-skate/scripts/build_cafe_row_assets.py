# Milestone 1 Cafe Row street-skate assets - original geometry, Blender 5.3 (Z-up) -> glTF (+Y up)
import bpy, bmesh, math, os, json
from mathutils import Vector, Matrix

ROOT = "/workspace/milestone1-cafe-row-skate"
TEX = os.path.join(ROOT, "textures")
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _imgs.clear()

_imgs = {}
def img(path, noncolor=False):
    key = path
    if key not in _imgs:
        im = bpy.data.images.load(path)
        if noncolor:
            im.colorspace_settings.name = 'Non-Color'
        _imgs[key] = im
    return _imgs[key]

def pbr_mat(name, base, tint=(1, 1, 1), rough_mul=1.0, metallic=0.0, normal_strength=0.8, uv_name="UVMap"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    alb = nt.nodes.new("ShaderNodeTexImage"); alb.image = img(os.path.join(TEX, base + "_albedo.jpg"))
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(alb.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*tint, 1.0)
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    rp = os.path.join(TEX, base + "_roughness.jpg")
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(rp, True)
    if abs(rough_mul - 1.0) > 1e-3:
        rm = nt.nodes.new("ShaderNodeMath"); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_mul
        nt.links.new(r.outputs["Color"], rm.inputs[0])
        nt.links.new(rm.outputs[0], bsdf.inputs["Roughness"])
    else:
        nt.links.new(r.outputs["Color"], bsdf.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(os.path.join(TEX, base + "_normal_gl.jpg"), True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = normal_strength
    nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = metallic
    return m

def galv_mat(name):
    """Galvanized steel: light zinc-gray, metal_steel normal/roughness for subtle spangle."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.62, 0.65, 0.68, 1.0)
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = img(os.path.join(TEX, "metal_steel_roughness.jpg"), True)
    rm = nt.nodes.new("ShaderNodeMath"); rm.operation = 'MULTIPLY_ADD'
    rm.inputs[1].default_value = 0.25; rm.inputs[2].default_value = 0.26
    nt.links.new(r.outputs["Color"], rm.inputs[0])
    nt.links.new(rm.outputs[0], bsdf.inputs["Roughness"])
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = img(os.path.join(TEX, "metal_steel_normal_gl.jpg"), True)
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.25
    nt.links.new(n.outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Metallic"].default_value = 0.85
    return m

def flat_mat(name, color, rough=0.6, metallic=0.0, emit=None, emit_strength=0.0, tex=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metallic
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(tex)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*emit, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m

def sign_mat(name, png):
    m = flat_mat(name, (1, 1, 1), rough=0.55, tex=os.path.join(TEX, png))
    return m

# ---------- mesh helpers (Blender Z-up) ----------
def finish(bm, name, mat, tile=1.0, smooth_angle=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    # box-project UVs in meters
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0: u, v = co.y, co.z
            elif ax == 1: u, v = co.x, co.z
            else: u, v = co.x, co.y
            uv.data[li].uv = (u / tile, v / tile)
    if smooth_angle is not None:
        for p in me.polygons: p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=smooth_angle)
        except Exception:
            pass
    return ob

def box(name, size, center, mat, tile=1.0, rot=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES', profile=0.7)
    if rot is not None:
        bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return finish(bm, name, mat, tile)

def prism(name, profile, a0, a1, mat, tile=1.0, axis='X'):
    """Extrude a closed 2D profile. axis 'X': profile in (y,z), extruded x a0..a1.
       axis 'Y': profile in (x,z), extruded y a0..a1."""
    bm = bmesh.new()
    rings = []
    for a in (a0, a1):
        ring = []
        for (p, q) in profile:
            co = (a, p, q) if axis == 'X' else (p, a, q)
            ring.append(bm.verts.new(co))
        rings.append(ring)
    n = len(profile)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[1])
    return finish(bm, name, mat, tile)

def obox(name, size, center, mat, tile=1.0, ch=0.012):
    """Box with 45-degree chamfered vertical edges and top edge (octagonal footprint)."""
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    fp = [(-sx + ch, -sy), (sx - ch, -sy), (sx, -sy + ch), (sx, sy - ch), (sx - ch, sy), (-sx + ch, sy), (-sx, sy - ch), (-sx, -sy + ch)]
    bm = bmesh.new()
    bot = [bm.verts.new((x, y, -sz)) for x, y in fp]
    top = [bm.verts.new((x, y, sz - ch)) for x, y in fp]
    cap = [bm.verts.new((x * (1 - ch / sx), y * (1 - ch / sy), sz)) for x, y in fp]
    n = len(fp)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
        bm.faces.new((top[i], top[j], cap[j], cap[i]))
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(cap)
    bmesh.ops.translate(bm, vec=Vector(center), verts=bm.verts)
    return finish(bm, name, mat, tile)

def cyl(name, radius, p0, p1, mat, segs=20, tile=0.5, radius2=None):
    p0 = Vector(p0); p1 = Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=radius, radius2=radius if radius2 is None else radius2, depth=d.length)
    rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
    bmesh.ops.translate(bm, vec=(p0 + p1) / 2, verts=bm.verts)
    ob = finish(bm, name, mat, tile, smooth_angle=math.radians(40))
    return ob

def sweep_arc(name, profile, center, r_ref, a0, a1, steps, mat, tile=1.0):
    """profile: list of (radial_offset_from_r_ref, z). Sweeps around vertical axis at center."""
    bm = bmesh.new()
    rings = []
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        ring = []
        for (ro, z) in profile:
            r = r_ref + ro
            ring.append(bm.verts.new((center[0] + r * math.cos(a), center[1] + r * math.sin(a), z)))
        rings.append(ring)
    n = len(profile)
    for s in range(steps):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rings[s][i], rings[s][j], rings[s + 1][j], rings[s + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return finish(bm, name, mat, tile, smooth_angle=math.radians(35))

def export(fname):
    path = os.path.join(OUT, fname)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True,
                              export_image_format='AUTO', export_normals=True, export_texcoords=True)
    print("EXPORTED", path, os.path.getsize(path))

def g2b(x, y, z):
    """glTF (x, y up, z) -> Blender (x, y, z up)"""
    return (x, -z, y)

SPECS = {}

# =====================================================================
# Materials (created per file after reset)
# =====================================================================
def mats():
    M = {}
    M['concrete'] = pbr_mat("M_Concrete_Weathered", "concrete", tint=(1.0, 0.99, 0.96), rough_mul=1.0)
    M['concrete_cheek'] = pbr_mat("M_Concrete_CheekWall", "concrete", tint=(0.92, 0.92, 0.90))
    M['wax'] = pbr_mat("M_SkateWax_Dark", "concrete", tint=(0.20, 0.19, 0.18), rough_mul=0.26, normal_strength=0.35)
    M['seam'] = flat_mat("M_ExpansionJoint_Dark", (0.16, 0.155, 0.15), rough=0.9)
    M['stone'] = pbr_mat("M_MossyStone", "mossy_stone", tint=(0.95, 1.0, 0.92))
    M['soil'] = pbr_mat("M_PlanterSoil", "forest_ground", tint=(0.55, 0.48, 0.42))
    M['steel'] = galv_mat("M_GalvanizedSteel")
    M['cedar'] = pbr_mat("M_WarmCedar", "cedar_planks", tint=(1.05, 0.92, 0.78))
    M['fern'] = flat_mat("M_CoastalFern", (0.16, 0.34, 0.12), rough=0.6)
    M['fern2'] = flat_mat("M_CoastalGrass", (0.30, 0.40, 0.16), rough=0.65)
    M['bulb'] = flat_mat("M_LanternBulb_2650K", (1.0, 0.78, 0.48), rough=0.3, emit=(1.0, 0.66, 0.32), emit_strength=12.0)
    M['glass'] = flat_mat("M_LanternGlass", (1.0, 0.86, 0.62), rough=0.15, emit=(1.0, 0.68, 0.34), emit_strength=3.0)
    M['iron'] = flat_mat("M_LanternIron", (0.06, 0.06, 0.065), rough=0.45, metallic=0.8)
    return M

# =====================================================================
# 1a. Straight curb: 4.0 L (X) x 0.30 D (Z) x 0.18 H.  Road side = +Z (glTF) = -Y blender
# =====================================================================
def build_curb_straight():
    reset(); M = mats()
    # profile (blender y, z); road side at blender y=-0.15
    prof = [(-0.150, 0.0), (-0.150, 0.030), (-0.136, 0.048), (-0.136, 0.155), (-0.111, 0.180),
            (0.150, 0.180), (0.150, 0.0)]
    prism("CurbStraight_Concrete", prof, -2.0, 2.0, M['concrete'], tile=1.0)
    # wax strip along outer top edge/chamfer (road side), slightly proud
    wax = [(-0.1375, 0.150), (-0.1115, 0.1812), (-0.060, 0.1812), (-0.060, 0.1790), (-0.1090, 0.1790), (-0.1345, 0.1485)]
    prism("CurbStraight_WaxedLip", wax, -2.0, 2.0, M['wax'], tile=1.0)
    # expansion joints every 1.0 m (dark thin seams across top & road face)
    for i, x in enumerate([-1.0, 0.0, 1.0]):
        box(f"CurbStraight_Joint{i}", (0.012, 0.286, 0.0025), (x, 0.007, 0.1798), M['seam'])
        box(f"CurbStraight_JointFace{i}", (0.012, 0.0025, 0.13), (x, -0.1372, 0.09), M['seam'])
    export("cafe_row_curb_straight.glb")

# =====================================================================
# 1b. Corner curb: 90 degrees, outer radius 1.2, depth 0.30, height 0.18.
# =====================================================================
def build_curb_corner():
    reset(); M = mats()
    R = 1.2
    # arc centre placed so AABB centre is at origin: arc spans x,y in [0,1.2] -> shift by -0.6
    c = (-0.6, -0.6)
    # profile as radial offset from outer radius R (negative = inward), z
    prof = [(0.0, 0.0), (0.0, 0.030), (-0.014, 0.048), (-0.014, 0.155), (-0.039, 0.180),
            (-0.300, 0.180), (-0.300, 0.0)]
    sweep_arc("CurbCorner_Concrete", prof, c, R, 0.0, math.pi / 2, 24, M['concrete'])
    wax = [(-0.0015, 0.150), (-0.0385, 0.1812), (-0.090, 0.1812), (-0.090, 0.1790), (-0.041, 0.1790), (-0.0045, 0.1485)]
    sweep_arc("CurbCorner_WaxedLip", wax, c, R, 0.0, math.pi / 2, 24, M['wax'])
    for i, a in enumerate([math.pi / 6, math.pi / 3]):
        # radial seam across top
        cx = c[0] + (R - 0.15) * math.cos(a); cy = c[1] + (R - 0.15) * math.sin(a)
        rot = Matrix.Rotation(a + math.pi / 2, 4, 'Z')
        box(f"CurbCorner_Joint{i}", (0.286, 0.012, 0.0025), (cx, cy, 0.1798), M['seam'], rot=rot)
    export("cafe_row_curb_corner.glb")



# =====================================================================
# 2. Stair set + handrail. glTF: width along X (2.4 walking), stairs ascend toward -Z
#    (bottom of stairs at +Z). Blender: ascend toward +Y.
#    Layout (Blender y): bottom front y=-1.30; 5 treads x 0.35 -> y=0.45; landing 0.85 -> y=1.30
# =====================================================================
def build_stairs():
    reset(); M = mats()
    y_front = -1.30
    W = 2.4
    for i in range(5):
        y0 = y_front + i * 0.35
        y1 = y0 + 0.35
        h = (i + 1) * 0.17
        # each step solid down to ground (stacked look) with slight nose chamfer
        prof = [(y0, 0.0), (y0, h - 0.012), (y0 + 0.012, h), (y1, h), (y1, 0.0)]
        prism(f"Stair_Step{i+1}", prof, -W / 2, W / 2, M['concrete'], tile=1.0, axis='X')
    # top landing
    box("Stair_TopLanding", (W, 0.85, 0.85), (0.0, 0.45 + 0.425, 0.425), M['concrete'])
    # cheek walls, flared at the bottom front
    for side, sx in (("L", -1.0), ("R", 1.0)):
        x_in = sx * W / 2
        x_out_top = sx * (W / 2 + 0.22)
        # profile in (x,z) won't capture flare along y; build cheek as prism along Y with sloped top, then flare via separate foot blocks
        # cheek side profile (blender y, z): from front y=-1.30 z 0 up to 0.30, follows slope to landing top + 0.30, back y=1.30
        top_front = 0.30
        prof = [(-1.30, 0.0), (-1.30, top_front), (0.45, 0.85 + 0.30), (1.30, 0.85 + 0.30), (1.30, 0.0)]
        ob = prism(f"Stair_Cheek{side}", prof, min(x_in, x_out_top), max(x_in, x_out_top), M['concrete_cheek'], tile=1.0, axis='X')
        # flared foot: wider block at the bottom front
        box(f"Stair_CheekFlare{side}", (0.34, 0.42, 0.26), (sx * (W / 2 + 0.17), -1.30 + 0.21, 0.13), M['concrete_cheek'], bevel=0.015)
    # ---- handrail (center mounted) ----
    # nosing line: first nosing (y_front, 0.17) -> last nosing (y_front+1.40, 0.85)
    n0 = Vector((0.0, y_front, 0.17))
    n1 = Vector((0.0, y_front + 1.40, 0.85))
    slope = (n1 - n0).normalized()
    r0 = n0 + Vector((0, 0, 0.86))  # rail centre at bottom of slope
    r1 = n1 + Vector((0, 0, 0.86))
    lead = 0.30
    b_end = r0 - Vector((0, lead, 0))  # bottom horizontal lead-in end
    t_end = r1 + Vector((0, lead, 0))  # top horizontal lead-in end
    R = 0.0275
    cyl("Rail_Slope", R, r0, r1, M['steel'], segs=20)
    cyl("Rail_BottomLeadIn", R, b_end, r0, M['steel'], segs=20)
    cyl("Rail_TopLeadIn", R, r1, t_end, M['steel'], segs=20)
    # rounded end caps
    for nm, p in (("Rail_CapBottom", b_end), ("Rail_CapTop", t_end)):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=R)
        bmesh.ops.translate(bm, vec=p, verts=bm.verts)
        finish(bm, nm, M['steel'], 0.5, smooth_angle=math.radians(60))
    # kink collars
    for nm, p in (("Rail_KinkBottom", r0), ("Rail_KinkTop", r1)):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=R * 1.12)
        bmesh.ops.translate(bm, vec=p, verts=bm.verts)
        finish(bm, nm, M['steel'], 0.5, smooth_angle=math.radians(60))
    # posts: vertical from rail underside down to the surface, flange baseplates
    def surface_h(y):
        if y <= y_front: return 0.0
        if y >= 0.45: return 0.85
        i = int((y - y_front) / 0.35)
        return (i + 1) * 0.17
    def rail_h(y):
        if y <= r0.y: return r0.z
        if y >= r1.y: return r1.z
        return r0.z + (y - r0.y) * (r1.z - r0.z) / (r1.y - r0.y)
    post_ys = [b_end.y + 0.06, -0.60, 0.10, t_end.y - 0.06]
    posts = []
    for k, y in enumerate(post_ys):
        base = surface_h(y + 0.0)
        # put posts on tread middle to avoid nosing edges
        top = rail_h(y) - R * 0.6
        cyl(f"Rail_Post{k}", 0.019, (0, y, base + 0.008), (0, y, top), M['steel'], segs=14)
        box(f"Rail_Flange{k}", (0.12, 0.12, 0.010), (0, y, base + 0.005), M['steel'], bevel=0.003)
        for bx in (-0.042, 0.042):
            cyl(f"Rail_Bolt{k}_{bx}", 0.008, (bx, y, base + 0.010), (bx, y, base + 0.018), M['steel'], segs=8)
        posts.append((y, base, top))
    export("cafe_row_stair_rail_set.glb")
    # specs in glTF coords: (x, z_b, y_b) -> (x, y, z) = (x, z_b, -y_b)
    def G(p): return [round(p.x, 4), round(p.z, 4), round(-p.y, 4)]
    return {
        "rail_bottom_leadin_end": G(b_end), "rail_slope_start": G(r0), "rail_slope_end": G(r1), "rail_top_leadin_end": G(t_end),
        "nosing_bottom": G(n0), "nosing_top": G(n1), "posts": posts,
    }

STAIR_INFO = build_stairs()
print("STAIR_INFO", json.dumps(STAIR_INFO))
json.dump(STAIR_INFO, open(os.path.join(ROOT, "stair_info.json"), "w"), indent=1)
build_curb_straight()
build_curb_corner()


# =====================================================================
# 3. Waxed street planter ledge: 3.6 (X) x 0.85 (depth) x 0.48 H
# =====================================================================
def build_ledge():
    reset(); M = mats()
    L, D, H = 3.6, 0.85, 0.48
    body_h = 0.40
    obox("Ledge_MossyStoneBody", (L - 0.02, D - 0.02, body_h), (0, 0, body_h / 2), M['stone'], tile=1.0)
    # concrete coping slab on top (rim), with chamfered outer edges
    obox("Ledge_ConcreteCoping", (L, D, 0.06), (0, 0, body_h + 0.03), M['concrete'], tile=1.0)
    # waxed lips along both long top edges (dark, low roughness)
    for s, sy in (("Front", -1), ("Back", 1)):
        y_out = sy * (D / 2 + 0.0008)
        y_in = sy * (D / 2 - 0.085)
        box(f"Ledge_WaxedLip{s}", (L - 0.01, abs(y_out - y_in), 0.004), (0, (y_out + y_in) / 2, H - 0.001), M['wax'], bevel=0.0015)
        # wax continues over the outer vertical lip face
        box(f"Ledge_WaxedLipFace{s}", (L - 0.01, 0.003, 0.05), (0, sy * (D / 2 + 0.0008), H - 0.028), M['wax'])
    for s, sx in (("L", -1), ("R", 1)):
        box(f"Ledge_WaxedEnd{s}", (0.085, D - 0.17, 0.004), (sx * (L / 2 - 0.043), 0, H - 0.001), M['wax'])
    # recessed planter bed: soil slab sitting in a recess between the coping rims
    # build coping as frame: 4 rim pieces above the soil, soil lower
    rim_h = 0.05
    soil_top = H - 0.075
    box("Ledge_PlanterSoil", (L - 0.36, D - 0.34, 0.03), (0, 0.0, soil_top - 0.015), M['soil'], tile=0.6)
    rim_z = H - rim_h / 2
    box("Ledge_PlanterRimFront", (L, 0.15, rim_h), (0, -(D / 2 - 0.075), rim_z), M['concrete'])
    box("Ledge_PlanterRimBack", (L, 0.15, rim_h), (0, (D / 2 - 0.075), rim_z), M['concrete'])
    box("Ledge_PlanterRimL", (0.16, D - 0.30, rim_h), (-(L / 2 - 0.08), 0, rim_z), M['concrete'])
    box("Ledge_PlanterRimR", (0.16, D - 0.30, rim_h), ((L / 2 - 0.08), 0, rim_z), M['concrete'])
    for s_, sy in (("F", -1), ("B", 1)):
        box(f"Ledge_RecessWall{s_}", (L - 0.32, 0.012, 0.05), (0, sy * (D / 2 - 0.15), H - 0.05), M['seam'])
    # low stylized fern/grass tufts, centred in the bed (set back from grind lips)
    import random
    random.seed(7)
    k = 0
    for tx in [-1.45, -0.95, -0.45, 0.05, 0.55, 1.05, 1.45]:
        ty = random.uniform(-0.05, 0.05)
        mat = M['fern'] if k % 2 == 0 else M['fern2']
        nb = 9
        for b in range(nb):
            ang = 2 * math.pi * b / nb + random.uniform(-0.2, 0.2)
            lean = random.uniform(0.45, 0.95)  # radians from vertical
            ln = random.uniform(0.17, 0.27)
            tip = Vector((tx + math.cos(ang) * math.sin(lean) * ln, ty + math.sin(ang) * math.sin(lean) * ln, soil_top + math.cos(lean) * ln))
            base = Vector((tx, ty, soil_top - 0.005))
            # blade: thin tapered cone flattened
            d = tip - base
            bm = bmesh.new()
            bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.022, radius2=0.002, depth=d.length)
            for v in bm.verts:
                v.co.y *= 0.35
            rot = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
            bmesh.ops.transform(bm, matrix=rot, verts=bm.verts)
            bmesh.ops.translate(bm, vec=(base + tip) / 2, verts=bm.verts)
            finish(bm, f"Ledge_Fern{k}_{b}", mat, 1.0, smooth_angle=math.radians(60))
        k += 1
    export("cafe_row_waxed_ledge.glb")

# =====================================================================
# 4. Wayfinding signpost: 2.65 tall, 0.28 base footprint
# =====================================================================
def build_signpost():
    reset(); M = mats()
    M['sg1'] = sign_mat("M_Sign_HarborEndSkatepark", "sign_way_skatepark.png")
    M['sg2'] = sign_mat("M_Sign_CafeRowFrontSt", "sign_way_caferow.png")
    M['sg3'] = sign_mat("M_Sign_HarborStateCampus", "sign_way_campus.png")
    # stone footing 0.28 x 0.28
    box("Sign_StoneFooting", (0.28, 0.28, 0.10), (0, 0, 0.05), M['stone'], bevel=0.012)
    box("Sign_SteelBaseShoe", (0.17, 0.17, 0.06), (0, 0, 0.13), M['steel'], bevel=0.004)
    # cedar post 0.12 square, chamfered, from 0.10 to 2.60
    box("Sign_CedarPost", (0.12, 0.12, 2.50), (0, 0, 0.10 + 1.25), M['cedar'], tile=0.6, bevel=0.008)
    # galvanized cap
    cyl("Sign_SteelCap", 0.095, (0, 0, 2.60), (0, 0, 2.625), M['steel'], segs=4, radius2=0.03)
    box("Sign_CapBlock", (0.14, 0.14, 0.025), (0, 0, 2.6125), M['steel'], bevel=0.005)
    # plaques: 1.10 wide x 0.24 tall x 0.035 thick, double sided (front and back faces textured)
    plaques = [
        ("Skatepark", M['sg1'], 1.62, 0.0, -1),   # pointing left
        ("CafeRow", M['sg2'], 2.00, 0.0, -1),     # pointing right
        ("Campus", M['sg3'], 2.38, 0.0, -1),      # pointing up
    ]
    PW, PH, PT = 1.10, 0.24, 0.036
    for nm, mat, zc, yaw_deg, face_side in plaques:
        yaw = math.radians(yaw_deg)
        Rz = Matrix.Rotation(yaw, 4, 'Z')
        off = Rz @ Vector((0, face_side * (0.06 + PT / 2 - 0.004), zc))
        Mnt = Rz @ Matrix.Translation((0, face_side * (0.06 + PT / 2 - 0.004), zc))
        # cedar backing board
        box(f"Sign_Plaque{nm}_Board", (PW, PT, PH), tuple(off), M['cedar'], rot=Rz, bevel=0.006)
        # textured faces front (-Y local) and back (+Y local)
        for face, sy in (("F", -1), ("B", 1)):
            bm = bmesh.new()
            w2, h2 = PW / 2 - 0.004, PH / 2 - 0.004
            y = sy * (PT / 2 + 0.0012)
            if sy < 0:
                vs = [(-w2, y, -h2), (w2, y, -h2), (w2, y, h2), (-w2, y, h2)]
                uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
            else:
                vs = [(w2, y, -h2), (-w2, y, -h2), (-w2, y, h2), (w2, y, h2)]
                uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
            bvs = [bm.verts.new(v) for v in vs]
            f = bm.faces.new(bvs)
            me_uv = list(zip(bvs, uvs))
            bmesh.ops.rotate  # noop
            for v in bm.verts:
                pass
            bmesh.ops.transform(bm, matrix=Mnt, verts=bm.verts)
            uvlay = bm.loops.layers.uv.new("UVMap")
            for lp in f.loops:
                for vv, uu in me_uv:
                    if lp.vert == vv:
                        lp[uvlay].uv = uu
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            # ensure normal points outward
            n = f.normal
            outward = Rz @ Vector((0, sy, 0))
            if n.dot(outward) < 0:
                bmesh.ops.reverse_faces(bm, faces=[f])
            me = bpy.data.meshes.new(f"Sign_Plaque{nm}_{face}")
            bm.to_mesh(me); bm.free()
            ob = bpy.data.objects.new(me.name, me)
            bpy.context.scene.collection.objects.link(ob)
            me.materials.append(mat)
        # steel brackets where plaque meets post
        for bz in (zc - 0.07, zc + 0.07):
            pass
        # galvanized mounting bolts on the board's back side + small steel standoff block to the post
        sb = Rz @ Vector((0, face_side * (0.06 - 0.004 + (0.06 + PT / 2 - 0.004 - 0.06)) * 0 + face_side * 0.028, zc))
        box(f"Sign_Standoff{nm}", (0.08, 0.05, 0.08), tuple(sb), M['steel'])
    export("harbor_wayfinding_signpost.glb")

# =====================================================================
# 5. Skatepark exit arch: clear span 4.4 between posts, 3.3 clear headroom, 0.45 deep
# =====================================================================
LANTERNS = []
def build_arch():
    reset(); M = mats()
    M['tr'] = sign_mat("M_Sign_ArchTransom", "sign_arch_transom.png")
    span = 4.4
    post = 0.30
    px = span / 2 + post / 2  # post centres at +/-2.35
    post_top = 3.30
    for s, sx in (("L", -1), ("R", 1)):
        x = sx * px
        box(f"Arch_StoneFooting{s}", (0.45, 0.45, 0.12), (x, 0, 0.06), M['stone'], bevel=0.015)
        box(f"Arch_SteelShoe{s}", (0.36, 0.36, 0.10), (x, 0, 0.17), M['steel'], bevel=0.006)
        box(f"Arch_CedarPost{s}", (post, post, post_top - 0.22 + 0.40), (x, 0, 0.22 + (post_top - 0.22 + 0.40) / 2), M['cedar'], tile=0.8, bevel=0.012)
        # knee braces to the beam
        for sy in (-1, 1):
            pass
        for side in (-sx,):
            a = Vector((x + side * post / 2, 0, 2.62))
            b = Vector((x + side * (post / 2 + 0.55), 0, 3.30))
            d = b - a
            rot = Vector((1, 0, 0)).rotation_difference(Vector((0, 0, 1)))  # placeholder
            ang = math.atan2(d.x, d.z)
            Rm = Matrix.Rotation(ang, 4, 'Y')
            box(f"Arch_KneeBrace{s}{side}", (0.09, 0.12, d.length), tuple((a + b) / 2), M['cedar'], rot=Rm, bevel=0.006)
    # header beam across, underside at 3.30
    total_w = span + 2 * post + 0.30
    box("Arch_HeaderBeam", (total_w, 0.34, 0.16), (0, 0, 3.38), M['cedar'], tile=0.8, bevel=0.01)
    # transom board above beam
    tb_h = 0.62
    tb_z = 3.46 + tb_h / 2
    box("Arch_TransomBoard", (total_w - 0.20, 0.10, tb_h), (0, 0, tb_z), M['cedar'], bevel=0.008)
    for face, sy in (("F", -1), ("B", 1)):
        bm = bmesh.new()
        w2, h2 = (total_w - 0.26) / 2, tb_h / 2 - 0.01
        y = sy * (0.05 + 0.0012)
        if sy < 0:
            vs = [(-w2, y, tb_z - h2), (w2, y, tb_z - h2), (w2, y, tb_z + h2), (-w2, y, tb_z + h2)]
        else:
            vs = [(w2, y, tb_z - h2), (-w2, y, tb_z - h2), (-w2, y, tb_z + h2), (w2, y, tb_z + h2)]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        bvs = [bm.verts.new(v) for v in vs]
        f = bm.faces.new(bvs)
        uvlay = bm.loops.layers.uv.new("UVMap")
        for lp in f.loops:
            for vv, uu in zip(bvs, uvs):
                if lp.vert == vv:
                    lp[uvlay].uv = uu
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if f.normal.y * sy < 0:
            bmesh.ops.reverse_faces(bm, faces=[f])
        me = bpy.data.meshes.new(f"Arch_TransomSign_{face}")
        bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(M['tr'])
    # cap roof: shallow cedar cap with steel flashing
    cap_z = 3.46 + tb_h
    box("Arch_CapBoard", (total_w + 0.10, 0.45, 0.07), (0, 0, cap_z + 0.035), M['cedar'], bevel=0.008)
    box("Arch_CapFlashing", (total_w + 0.12, 0.45, 0.012), (0, 0, cap_z + 0.076), M['steel'])
    # steel straps on posts
    for s, sx in (("L", -1), ("R", 1)):
        x = sx * px
        box(f"Arch_SteelStrap{s}", (post + 0.012, post + 0.012, 0.06), (x, 0, 3.22), M['steel'])
        box(f"Arch_SteelStrapLow{s}", (post + 0.012, post + 0.012, 0.05), (x, 0, 0.30), M['steel'])
    # lantern sconces on the inner faces? place on front face of posts (+/-Y front = -Y blender => +Z gltf)
    LANTERNS.clear()
    for s, sx in (("L", -1), ("R", 1)):
        x = sx * px
        yf = -(post / 2)
        lz = 2.55
        # bracket arm
        box(f"Arch_LanternArm{s}", (0.03, 0.16, 0.03), (x, yf - 0.08, lz + 0.20), M['iron'])
        box(f"Arch_LanternBackplate{s}", (0.10, 0.02, 0.22), (x, yf - 0.01, lz + 0.10), M['iron'])
        cyl(f"Arch_LanternHook{s}", 0.008, (x, yf - 0.15, lz + 0.20), (x, yf - 0.15, lz + 0.14), M['iron'], segs=8)
        # lantern cage
        cyl(f"Arch_LanternTop{s}", 0.075, (x, yf - 0.15, lz + 0.12), (x, yf - 0.15, lz + 0.15), M['iron'], segs=6, radius2=0.02)
        cyl(f"Arch_LanternBottom{s}", 0.06, (x, yf - 0.15, lz - 0.14), (x, yf - 0.15, lz - 0.11), M['iron'], segs=6)
        # glass (emissive) slightly inset
        cyl(f"Arch_LanternGlass{s}", 0.058, (x, yf - 0.15, lz - 0.11), (x, yf - 0.15, lz + 0.12), M['glass'], segs=6)
        cyl(f"Arch_LanternBulb{s}_2650K", 0.022, (x, yf - 0.15, lz - 0.05), (x, yf - 0.15, lz + 0.05), M['bulb'], segs=10)
        LANTERNS.append({"node": f"Arch_LanternBulb{s}_2650K", "position_local": [round(x, 4), round(lz, 4), round(-(yf - 0.15), 4)], "kelvin": 2650})
    export("skatepark_exit_arch_sign.glb")

build_ledge()
build_signpost()
build_arch()
print("LANTERNS", json.dumps(LANTERNS))
json.dump(LANTERNS, open(os.path.join(ROOT, "lanterns.json"), "w"), indent=1)
