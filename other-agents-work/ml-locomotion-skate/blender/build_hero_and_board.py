#!/usr/bin/env python3
"""
Build upgraded rigged Hero Skater/Walker (harbor_skater_hero.glb) and
detailed Skateboard (harbor_skateboard.glb) in Blender 5.3.

Coordinate convention:
  Blender: +Y = character forward, +X = character right, +Z = up.
  glTF export (Y-up): -Z = character forward (Godot Vector3.FORWARD), +X = right, +Y = up.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector, Matrix, Euler

TEX_DIR = "/workspace/ml-locomotion-skate/blender/textures"
OUT_DIR = "/workspace/ml-locomotion-skate/assets"
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_mat(name, base_color=(0.5, 0.5, 0.5, 1.0), roughness=0.7, metallic=0.0,
                 albedo_img=None, normal_img=None, normal_strength=0.6, uv_scale=4.0,
                 specular=0.4, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    if albedo_img or normal_img:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

        if albedo_img:
            tex = nt.nodes.new("ShaderNodeTexImage")
            img = bpy.data.images.load(os.path.join(TEX_DIR, albedo_img), check_existing=True)
            img.pack()
            tex.image = img
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

        if normal_img:
            ntex = nt.nodes.new("ShaderNodeTexImage")
            nimg = bpy.data.images.load(os.path.join(TEX_DIR, normal_img), check_existing=True)
            nimg.colorspace_settings.name = "Non-Color"
            nimg.pack()
            ntex.image = nimg
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = normal_strength
            nt.links.new(mp.outputs["Vector"], ntex.inputs["Vector"])
            nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def create_loft_mesh(name, rings, mat, cap_bottom=True, cap_top=True, subdiv=1, smooth=True):
    """
    rings: list of (z_or_center, list_of_Vector_points_in_loop)
    Builds a clean quad lofted mesh with automatic cylindrical UVs.
    """
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    vert_rings = []
    n_seg = len(rings[0])
    for r in rings:
        vring = [bm.verts.new(p) for p in r]
        vert_rings.append(vring)
    bm.verts.ensure_lookup_table()

    n_rings = len(vert_rings)
    for i in range(n_rings - 1):
        r0 = vert_rings[i]
        r1 = vert_rings[i + 1]
        v0 = i / max(1, n_rings - 1)
        v1 = (i + 1) / max(1, n_rings - 1)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            u0 = j / n_seg
            u1 = (j + 1) / n_seg
            uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            for loop, uv in zip(f.loops, uvs):
                loop[uv_layer].uv = uv

    if cap_bottom:
        c_bot = sum(rings[0], Vector((0, 0, 0))) / n_seg
        vb = bm.verts.new(c_bot)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f = bm.faces.new((vert_rings[0][jn], vert_rings[0][j], vb))
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, 0.0)

    if cap_top:
        c_top = sum(rings[-1], Vector((0, 0, 0))) / n_seg
        vt = bm.verts.new(c_top)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f = bm.faces.new((vert_rings[-1][j], vert_rings[-1][jn], vt))
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, 1.0)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons:
            p.use_smooth = True
    if subdiv > 0:
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def make_ellipse_ring(center, rx, ry, n=24, rot_z=0.0, crease_fn=None):
    pts = []
    cz, sz = math.cos(rot_z), math.sin(rot_z)
    for j in range(n):
        a = (2.0 * math.pi * j) / n
        ca, sa = math.cos(a), math.sin(a)
        r_mult = crease_fn(a) if crease_fn else 1.0
        lx = rx * ca * r_mult
        ly = ry * sa * r_mult
        wx = center.x + lx * cz - ly * sz
        wy = center.y + lx * sz + ly * cz
        pts.append(Vector((wx, wy, center.z)))
    return pts


def make_uv_sphere(name, center, scale_xyz, mat, segs=24, rings=16, deform_fn=None):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts:
        p = Vector((v.co.x * scale_xyz[0], v.co.y * scale_xyz[1], v.co.z * scale_xyz[2]))
        if deform_fn:
            p = deform_fn(p, v.co)
        v.co = p + Vector(center)
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co - Vector(center)
            u = 0.5 + math.atan2(co.y, co.x) / (2.0 * math.pi)
            v = 0.5 + math.asin(max(-1.0, min(1.0, co.z / max(1e-4, co.length)))) / math.pi
            loop[uv_layer].uv = (u, v)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def make_box_smooth(name, center, size_xyz, mat, bevel=0.008, rot_euler=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    rot_m = Euler(rot_euler, "XYZ").to_matrix().to_4x4()
    for v in bm.verts:
        v.co = Vector((v.co.x * size_xyz[0], v.co.y * size_xyz[1], v.co.z * size_xyz[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
    for v in bm.verts:
        v.co = (rot_m @ v.co) + Vector(center)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer].uv = ((co.x + co.y) * 2.5, (co.z + co.y) * 2.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


# ==============================================================================
# PART 1: BUILD UPGRADED HERO SKATER / WALKER CHARACTER
# ==============================================================================
def build_hero_character():
    clear_scene()

    # Materials
    mat_skin = make_pbr_mat("Skin", (0.85, 0.63, 0.49, 1.0), roughness=0.48, specular=0.42)
    mat_lips = make_pbr_mat("Lips", (0.68, 0.38, 0.34, 1.0), roughness=0.38, specular=0.5)
    mat_hair = make_pbr_mat("Hair", (0.11, 0.08, 0.06, 1.0), roughness=0.58)
    mat_sclera = make_pbr_mat("EyeSclera", (0.94, 0.93, 0.91, 1.0), roughness=0.12, coat=0.5)
    mat_iris = make_pbr_mat("EyeIris", (0.14, 0.09, 0.05, 1.0), roughness=0.06, coat=0.8)
    mat_beanie = make_pbr_mat("Beanie", (0.09, 0.095, 0.11, 1.0), roughness=0.86,
                              albedo_img="beanie_albedo.png", normal_img="beanie_normal.png",
                              normal_strength=0.75, uv_scale=4.0)
    mat_jacket = make_pbr_mat("WorkJacket", (0.11, 0.13, 0.17, 1.0), roughness=0.76,
                              albedo_img="jacket_albedo.png", normal_img="jacket_normal.png",
                              normal_strength=0.55, uv_scale=5.0)
    mat_jacket_cuff = make_pbr_mat("JacketRib", (0.08, 0.095, 0.12, 1.0), roughness=0.84)
    mat_zipper = make_pbr_mat("ZipperMetal", (0.72, 0.74, 0.78, 1.0), roughness=0.28, metallic=0.85)
    mat_hoodie = make_pbr_mat("HoodieGrey", (0.48, 0.50, 0.52, 1.0), roughness=0.85,
                              albedo_img="hoodie_albedo.png", normal_img="hoodie_normal.png",
                              normal_strength=0.45, uv_scale=5.0)
    mat_cord = make_pbr_mat("HoodieCord", (0.86, 0.87, 0.89, 1.0), roughness=0.75)
    # GRA-38 warm silhouette accents (Fable-style, realistic PBR, no toon/outline):
    # burnt-ochre/amber hood lining visible from behind + warm amber beanie stripe.
    mat_hood_accent = make_pbr_mat("HoodieHoodOchre", (0.66, 0.31, 0.09, 1.0), roughness=0.84,
                                  albedo_img="hoodie_hood_ochre_albedo.png", normal_img="hoodie_normal.png",
                                  normal_strength=0.45, uv_scale=5.0)
    mat_beanie_stripe = make_pbr_mat("BeanieStripeAmber", (0.80, 0.46, 0.13, 1.0), roughness=0.86,
                                    albedo_img="beanie_stripe_amber_albedo.png", normal_img="beanie_normal.png",
                                    normal_strength=0.75, uv_scale=4.0)
    mat_pants = make_pbr_mat("BaggyPants", (0.34, 0.35, 0.37, 1.0), roughness=0.82,
                             albedo_img="pants_albedo.png", normal_img="pants_normal.png",
                             normal_strength=0.5, uv_scale=5.0)
    mat_shoe_upper = make_pbr_mat("ShoeSuede", (0.08, 0.085, 0.095, 1.0), roughness=0.82)
    mat_shoe_white = make_pbr_mat("ShoeRubberWhite", (0.91, 0.91, 0.89, 1.0), roughness=0.48)
    mat_shoe_sole = make_pbr_mat("ShoeGumSole", (0.16, 0.14, 0.12, 1.0), roughness=0.72)

    parts = []  # (obj, region_hint)

    # --- 1. SCULPTED HEAD & FACE (center z ~ 1.61) ---
    def head_deform(p, u):
        # u is unit sphere coord; +y is forward, +z is up, +x is right
        # Taper jaw/chin cleanly
        if u.z < 0.0:
            t = -u.z
            p.x *= (1.0 - 0.30 * t)
            if u.y > 0.0:
                p.y *= (1.0 + 0.08 * t * (1.0 - t))
            else:
                p.y *= (1.0 - 0.20 * t)
        # Cheekbones slight prominence
        if -0.25 < u.z < 0.15 and u.y > 0.35:
            cheek = math.exp(-((abs(u.x) - 0.45) ** 2) / 0.08) * math.exp(-((u.z + 0.04) ** 2) / 0.05)
            p.y += 0.008 * cheek
            p.x += math.copysign(0.005 * cheek, u.x)
        # Brow ridge
        if 0.12 < u.z < 0.34 and u.y > 0.5:
            brow = math.exp(-((u.z - 0.21) ** 2) / 0.012) * max(0.0, u.y - 0.5)
            p.y += 0.012 * brow
        # Eye socket subtle indentation
        if -0.02 < u.z < 0.18 and u.y > 0.65:
            sock = math.exp(-((abs(u.x) - 0.33) ** 2) / 0.022) * math.exp(-((u.z - 0.08) ** 2) / 0.014)
            p.y -= 0.011 * sock
        # Sculpted nose bridge & tip
        if -0.24 < u.z < 0.18 and u.y > 0.72:
            nose_x = math.exp(-(u.x ** 2) / 0.018)
            nose_z = math.exp(-((u.z + 0.07) ** 2) / 0.024)
            p.y += 0.026 * nose_x * nose_z
        # Lips subtle ridge
        if -0.52 < u.z < -0.26 and u.y > 0.65:
            lip_x = math.exp(-(u.x ** 2) / 0.055)
            upper = math.exp(-((u.z + 0.33) ** 2) / 0.004)
            lower = math.exp(-((u.z + 0.41) ** 2) / 0.005)
            p.y += 0.011 * lip_x * (upper + lower)
        # Chin
        if u.z < -0.55 and u.y > 0.35:
            chin = math.exp(-(u.x ** 2) / 0.07) * math.exp(-((u.z + 0.72) ** 2) / 0.04)
            p.y += 0.013 * chin
            p.z -= 0.008 * chin
        return p

    head = make_uv_sphere("Head", (0.0, 0.006, 1.615), (0.086, 0.104, 0.114), mat_skin, segs=36, rings=24, deform_fn=head_deform)
    parts.append((head, "head"))

    # Eyes (sclera + iris) & Eyebrows & Ears
    for s, tag in [(-1, "l"), (1, "r")]:
        ex = s * 0.032
        ey = 0.099
        ez = 1.624
        scl = make_uv_sphere(f"EyeSclera_{tag}", (ex, ey, ez), (0.0145, 0.010, 0.0105), mat_sclera, segs=18, rings=12)
        iri = make_uv_sphere(f"EyeIris_{tag}", (ex, ey + 0.0065, ez), (0.0078, 0.0055, 0.0078), mat_iris, segs=14, rings=10)
        brow = make_box_smooth(f"Eyebrow_{tag}", (ex, ey + 0.008, ez + 0.018), (0.030, 0.009, 0.0065), mat_hair, bevel=0.0025,
                               rot_euler=(0.0, s * -0.08, s * -0.16))
        ear = make_uv_sphere(f"Ear_{tag}", (s * 0.085, -0.004, 1.610), (0.014, 0.021, 0.029), mat_skin, segs=14, rings=10)
        parts.extend([(scl, "head"), (iri, "head"), (brow, "head"), (ear, "head")])
    # Sculpted nose accent for crisp profile lighting
    nose_tip = make_uv_sphere("NoseBridge", (0.0, 0.112, 1.598), (0.013, 0.016, 0.018), mat_skin, segs=14, rings=10)
    parts.append((nose_tip, "head"))

    # Lips accent strip
    lips = make_uv_sphere("Lips", (0.0, 0.094, 1.568), (0.021, 0.010, 0.009), mat_lips, segs=16, rings=10)
    parts.append((lips, "head"))

    # Hair fringe peeking from under beanie (forehead & temples & nape)
    hair_rings = [
        make_ellipse_ring(Vector((0.0, 0.002, 1.635)), 0.088, 0.106, 24,
                          crease_fn=lambda a: 1.04 if math.sin(a) > 0.3 else 0.99),
        make_ellipse_ring(Vector((0.0, 0.004, 1.665)), 0.092, 0.109, 24),
        make_ellipse_ring(Vector((0.0, -0.002, 1.695)), 0.089, 0.105, 24),
    ]
    hair = create_loft_mesh("HairFringe", hair_rings, mat_hair, cap_bottom=False, cap_top=True, subdiv=1)
    parts.append((hair, "head"))

    # --- 2. BLACK RIBBED KNIT BEANIE ---
    # Folded cuff band
    cuff_rings = [
        make_ellipse_ring(Vector((0.0, -0.004, 1.646)), 0.093, 0.111, 28, crease_fn=lambda a: 1.0 + 0.012*math.sin(a*14)),
        make_ellipse_ring(Vector((0.0, -0.005, 1.664)), 0.099, 0.117, 28, crease_fn=lambda a: 1.0 + 0.015*math.sin(a*14)),
        make_ellipse_ring(Vector((0.0, -0.006, 1.686)), 0.099, 0.116, 28, crease_fn=lambda a: 1.0 + 0.015*math.sin(a*14)),
        make_ellipse_ring(Vector((0.0, -0.006, 1.700)), 0.093, 0.110, 28),
    ]
    beanie_cuff = create_loft_mesh("BeanieCuff", cuff_rings, mat_beanie, cap_bottom=True, cap_top=False, subdiv=1)
    # Beanie crown dome (slightly slouched back like a skater beanie)
    dome_rings = [
        make_ellipse_ring(Vector((0.0, -0.006, 1.694)), 0.093, 0.110, 28),
        make_ellipse_ring(Vector((0.0, -0.012, 1.724)), 0.088, 0.104, 28),
        make_ellipse_ring(Vector((0.0, -0.018, 1.750)), 0.070, 0.083, 28),
        make_ellipse_ring(Vector((0.0, -0.022, 1.768)), 0.038, 0.045, 28),
        make_ellipse_ring(Vector((0.0, -0.024, 1.776)), 0.010, 0.012, 28),
    ]
    beanie_dome = create_loft_mesh("BeanieDome", dome_rings, mat_beanie, cap_bottom=False, cap_top=True, subdiv=1)
    parts.extend([(beanie_cuff, "head"), (beanie_dome, "head")])
    # Subtle warm amber stripe around the folded beanie cuff (sits just proud of the knit)
    stripe_rings = [
        make_ellipse_ring(Vector((0.0, -0.0052, 1.6685)), 0.1000, 0.1180, 28, crease_fn=lambda a: 1.0 + 0.015*math.sin(a*14)),
        make_ellipse_ring(Vector((0.0, -0.0055, 1.6790)), 0.1000, 0.1178, 28, crease_fn=lambda a: 1.0 + 0.015*math.sin(a*14)),
    ]
    beanie_stripe = create_loft_mesh("BeanieStripe", stripe_rings, mat_beanie_stripe, cap_bottom=False, cap_top=False, subdiv=1)
    parts.append((beanie_stripe, "head"))

    # --- 3. NECK ---
    neck_rings = [
        make_ellipse_ring(Vector((0.0, -0.004, 1.440)), 0.056, 0.056, 20),
        make_ellipse_ring(Vector((0.0, -0.002, 1.485)), 0.048, 0.050, 20),
        make_ellipse_ring(Vector((0.0, 0.000, 1.530)), 0.049, 0.052, 20),
    ]
    neck = create_loft_mesh("Neck", neck_rings, mat_skin, cap_bottom=True, cap_top=True, subdiv=1)
    parts.append((neck, "neck"))

    # --- 4. INNER HEATHER-GREY HOODIE (torso + draped hood + drawstrings) ---
    hoodie_rings = [
        make_ellipse_ring(Vector((0.0, 0.000, 0.905)), 0.168, 0.118, 28),  # ribbed hem peeking under jacket
        make_ellipse_ring(Vector((0.0, 0.004, 0.945)), 0.174, 0.124, 28),
        make_ellipse_ring(Vector((0.0, 0.008, 1.050)), 0.170, 0.124, 28),
        make_ellipse_ring(Vector((0.0, 0.010, 1.180)), 0.180, 0.132, 28),
        make_ellipse_ring(Vector((0.0, 0.008, 1.320)), 0.194, 0.136, 28),
        make_ellipse_ring(Vector((0.0, 0.002, 1.425)), 0.155, 0.112, 28),
        make_ellipse_ring(Vector((0.0, -0.002, 1.462)), 0.072, 0.070, 28),
    ]
    hoodie = create_loft_mesh("HoodieInner", hoodie_rings, mat_hoodie, cap_bottom=True, cap_top=True, subdiv=1)
    parts.append((hoodie, "torso"))

    # Sculpted resting hood draped behind neck & over upper back collar
    hood_rings = [
        make_ellipse_ring(Vector((0.0, -0.032, 1.448)), 0.108, 0.088, 24),
        make_ellipse_ring(Vector((0.0, -0.068, 1.425)), 0.126, 0.095, 24),
        make_ellipse_ring(Vector((0.0, -0.102, 1.385)), 0.124, 0.082, 24),
        make_ellipse_ring(Vector((0.0, -0.118, 1.335)), 0.095, 0.052, 24),
        make_ellipse_ring(Vector((0.0, -0.112, 1.300)), 0.045, 0.025, 24),
    ]
    hood_drape = create_loft_mesh("HoodieHood", hood_rings, mat_hood_accent, cap_bottom=True, cap_top=True, subdiv=1)
    parts.append((hood_drape, "upper_torso"))

    # Hoodie drawstrings hanging down the chest
    for s, tag in [(-1, "l"), (1, "r")]:
        cord_rings = []
        for k in range(6):
            t = k / 5.0
            cz = 1.430 - t * 0.165
            cx = s * (0.032 + 0.008 * math.sin(t * 2.2))
            cy = 0.126 + 0.015 * math.sin(t * math.pi)
            cord_rings.append(make_ellipse_ring(Vector((cx, cy, cz)), 0.0042, 0.0042, 8))
        cord = create_loft_mesh(f"HoodieCord_{tag}", cord_rings, mat_cord, cap_bottom=True, cap_top=True, subdiv=0)
        aglet = make_box_smooth(f"CordAglet_{tag}", (s * 0.038, 0.126, 1.258), (0.007, 0.007, 0.016), mat_zipper, bevel=0.002)
        parts.extend([(cord, "upper_torso"), (aglet, "upper_torso")])

    # --- 5. DARK UNZIPPED WORK JACKET / WINDBREAKER (Outer Layer) ---
    # Built with a genuine front V-gap so the grey hoodie shows cleanly down the chest!
    def build_jacket_shell():
        mesh = bpy.data.meshes.new("WorkJacket")
        obj = bpy.data.objects.new("WorkJacket", mesh)
        bpy.context.collection.objects.link(obj)
        bm = bmesh.new()
        uv_layer = bm.loops.layers.uv.new("UVMap")

        # Levels from jacket bottom (0.935) to shoulders (1.445)
        levels = [
            (0.935, 0.188, 0.136, 0.052),  # z, rx, ry, front_gap_half_angle_rad
            (1.010, 0.193, 0.142, 0.058),
            (1.120, 0.194, 0.144, 0.068),
            (1.240, 0.205, 0.149, 0.088),
            (1.355, 0.222, 0.150, 0.115),
            (1.430, 0.202, 0.132, 0.165),
            (1.462, 0.112, 0.098, 0.240),  # collar base
        ]
        n_arc = 28  # open arc from front-right edge around back to front-left edge
        outer_rings = []
        inner_rings = []
        thickness = 0.011
        for li, (z, rx, ry, gap) in enumerate(levels):
            # Front is +Y (angle = pi/2). Leave gap around pi/2: from pi/2 + gap to pi/2 + 2*pi - gap
            a_start = math.pi * 0.5 + gap
            a_end = math.pi * 2.5 - gap
            oring = []
            iring = []
            for j in range(n_arc):
                t = j / (n_arc - 1)
                a = a_start + t * (a_end - a_start)
                # Natural slight drape fold at lower back & sides
                fold = 1.0 + 0.018 * math.sin(a * 5.0 + li * 0.7) * (1.0 - li / len(levels))
                ox = rx * math.cos(a) * fold
                oy = ry * math.sin(a) * fold + 0.004
                ix = (rx - thickness) * math.cos(a) * fold
                iy = (ry - thickness) * math.sin(a) * fold + 0.004
                oring.append(bm.verts.new(Vector((ox, oy, z))))
                iring.append(bm.verts.new(Vector((ix, iy, z))))
            outer_rings.append(oring)
            inner_rings.append(iring)

        nL = len(levels)
        # Outer & inner faces
        for i in range(nL - 1):
            v0, v1 = i / (nL - 1), (i + 1) / (nL - 1)
            for j in range(n_arc - 1):
                u0, u1 = j / (n_arc - 1), (j + 1) / (n_arc - 1)
                fo = bm.faces.new((outer_rings[i][j], outer_rings[i][j+1], outer_rings[i+1][j+1], outer_rings[i+1][j]))
                for loop, uv in zip(fo.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                    loop[uv_layer].uv = uv
                fi = bm.faces.new((inner_rings[i][j+1], inner_rings[i][j], inner_rings[i+1][j], inner_rings[i+1][j+1]))
                for loop, uv in zip(fi.loops, [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]):
                    loop[uv_layer].uv = uv
            # Front zipper edge strips (j=0 and j=n_arc-1)
            fe1 = bm.faces.new((inner_rings[i][0], outer_rings[i][0], outer_rings[i+1][0], inner_rings[i+1][0]))
            fe2 = bm.faces.new((outer_rings[i][-1], inner_rings[i][-1], inner_rings[i+1][-1], outer_rings[i+1][-1]))
            for f in (fe1, fe2):
                for loop in f.loops:
                    loop[uv_layer].uv = (0.05, v0)
        # Bottom & top rim caps
        for j in range(n_arc - 1):
            fb = bm.faces.new((outer_rings[0][j+1], outer_rings[0][j], inner_rings[0][j], inner_rings[0][j+1]))
            ft = bm.faces.new((outer_rings[-1][j], outer_rings[-1][j+1], inner_rings[-1][j+1], inner_rings[-1][j]))
            for f in (fb, ft):
                for loop in f.loops:
                    loop[uv_layer].uv = (0.5, 0.5)

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj.data.materials.append(mat_jacket)
        for p in obj.data.polygons:
            p.use_smooth = True
        mod = obj.modifiers.new("Subsurf", "SUBSURF")
        mod.levels = 1
        mod.render_levels = 1
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
        return obj

    jacket = build_jacket_shell()
    parts.append((jacket, "torso"))

    # Metallic zipper tracks along both front jacket edges + pocket welts
    for s, tag in [(-1, "l"), (1, "r")]:
        z_track = make_box_smooth(f"ZipperTrack_{tag}", (s * 0.044, 0.144, 1.155), (0.008, 0.008, 0.43), mat_zipper,
                                  bevel=0.002, rot_euler=(0.03, s * -0.08, 0.0))
        pocket = make_box_smooth(f"JacketPocket_{tag}", (s * 0.135, 0.116, 1.035), (0.068, 0.014, 0.085), mat_jacket,
                                 bevel=0.005, rot_euler=(0.0, 0.0, s * -0.45))
        parts.extend([(z_track, "torso"), (pocket, "torso")])

    # --- 6. ARMS (Jacket sleeves + ribbed cuffs + sculpted hands) ---
    # Natural relaxed A-pose (arms angled ~22 deg down from horizontal? Better: ~62 deg down from horizontal, relaxed skate/walk rest pose)
    for s, tag in [(-1, "l"), (1, "r")]:
        # Shoulder center: (s*0.205, -0.005, 1.385)
        # Elbow center:    (s*0.315, -0.015, 1.135)
        # Wrist center:    (s*0.395,  0.015, 0.905)
        sh = Vector((s * 0.198, -0.005, 1.385))
        el = Vector((s * 0.305, -0.018, 1.135))
        wr = Vector((s * 0.375,  0.018, 0.905))

        def arm_ring(pt, tangent, rx, ry, crease=0.0, n=18):
            t = tangent.normalized()
            up = Vector((0, 1, 0))
            if abs(t.dot(up)) > 0.95:
                up = Vector((1, 0, 0))
            u = t.cross(up).normalized()
            v = t.cross(u).normalized()
            ring = []
            for j in range(n):
                a = 2.0 * math.pi * j / n
                m = 1.0 + crease * math.sin(a * 3.0)
                ring.append(pt + u * (rx * math.cos(a) * m) + v * (ry * math.sin(a) * m))
            return ring

        arm_pts = [
            (sh.lerp(el, -0.06), el - sh, 0.074, 0.078, 0.0),
            (sh.lerp(el,  0.18), el - sh, 0.070, 0.072, 0.02),
            (sh.lerp(el,  0.55), el - sh, 0.064, 0.066, 0.03),
            (sh.lerp(el,  0.88), (el - sh).lerp(wr - el, 0.35), 0.059, 0.061, 0.05),
            (el,                 (el - sh).lerp(wr - el, 0.50), 0.058, 0.060, 0.04),
            (el.lerp(wr,  0.22), wr - el, 0.057, 0.058, 0.03),
            (el.lerp(wr,  0.60), wr - el, 0.053, 0.054, 0.02),
            (el.lerp(wr,  0.90), wr - el, 0.046, 0.047, 0.01),
        ]
        sleeve = create_loft_mesh(f"Sleeve_{tag}", [arm_ring(*x) for x in arm_pts], mat_jacket, cap_bottom=True, cap_top=True, subdiv=1)
        cuff_pts = [
            (el.lerp(wr, 0.88), wr - el, 0.047, 0.048, 0.0),
            (el.lerp(wr, 0.99), wr - el, 0.040, 0.041, 0.0),
            (el.lerp(wr, 1.03), wr - el, 0.038, 0.039, 0.0),
        ]
        cuff = create_loft_mesh(f"SleeveCuff_{tag}", [arm_ring(*x) for x in cuff_pts], mat_jacket_cuff, cap_bottom=True, cap_top=True, subdiv=1)

        # Sculpted Hand (palm + fingers + thumb)
        hand_dir = (wr - el).normalized()
        palm_c = wr + hand_dir * 0.052
        palm = make_uv_sphere(f"HandPalm_{tag}", palm_c, (0.024, 0.038, 0.046), mat_skin, segs=16, rings=12)
        fingers_c = wr + hand_dir * 0.102 + Vector((0, 0.004, -0.005))
        fingers = make_uv_sphere(f"HandFingers_{tag}", fingers_c, (0.018, 0.032, 0.040), mat_skin, segs=14, rings=10)
        thumb_c = wr + hand_dir * 0.048 + Vector((-s * 0.012, 0.036, 0.002))
        thumb = make_uv_sphere(f"HandThumb_{tag}", thumb_c, (0.013, 0.018, 0.024), mat_skin, segs=12, rings=8)

        # Smooth rounded shoulder cap bridging jacket chest and sleeve
        sh_cap = make_uv_sphere(f"ShoulderCap_{tag}", (s * 0.186, -0.002, 1.376), (0.066, 0.076, 0.066), mat_jacket, segs=18, rings=12)
        parts.extend([
            (sh_cap, f"arm_{tag}"),
            (sleeve, f"arm_{tag}"),
            (cuff, f"forearm_{tag}"),
            (palm, f"hand_{tag}"),
            (fingers, f"hand_{tag}"),
            (thumb, f"hand_{tag}"),
        ])

    # --- 7. BAGGY GREY CARGO/SWEAT PANTS (Pelvis + Left/Right Legs + Cargo Pockets) ---
    pelvis_rings = [
        make_ellipse_ring(Vector((0.0, 0.000, 0.815)), 0.172, 0.126, 26),
        make_ellipse_ring(Vector((0.0, 0.002, 0.875)), 0.184, 0.134, 26),
        make_ellipse_ring(Vector((0.0, 0.002, 0.945)), 0.174, 0.124, 26),
    ]
    pelvis_mesh = create_loft_mesh("PantsPelvis", pelvis_rings, mat_pants, cap_bottom=True, cap_top=True, subdiv=1)
    parts.append((pelvis_mesh, "pelvis"))

    for s, tag in [(-1, "l"), (1, "r")]:
        hx = s * 0.105
        leg_rings = [
            make_ellipse_ring(Vector((hx * 0.92,  0.000, 0.890)), 0.105, 0.114, 22),
            make_ellipse_ring(Vector((hx * 1.00,  0.004, 0.770)), 0.106, 0.112, 22, crease_fn=lambda a: 1.0 + 0.025*math.sin(a*3)),
            make_ellipse_ring(Vector((hx * 1.02,  0.008, 0.630)), 0.100, 0.105, 22, crease_fn=lambda a: 1.0 + 0.03*math.cos(a*4)),
            make_ellipse_ring(Vector((hx * 1.02,  0.012, 0.495)), 0.095, 0.102, 22, crease_fn=lambda a: 1.0 + 0.04*math.sin(a*3)),  # knee drape
            make_ellipse_ring(Vector((hx * 1.02,  0.004, 0.350)), 0.092, 0.096, 22, crease_fn=lambda a: 1.0 + 0.03*math.sin(a*4)),
            make_ellipse_ring(Vector((hx * 1.02, -0.002, 0.210)), 0.088, 0.092, 22, crease_fn=lambda a: 1.0 + 0.035*math.cos(a*5)),
            make_ellipse_ring(Vector((hx * 1.02, -0.002, 0.125)), 0.076, 0.080, 22),  # stacked hem above skate shoe
            make_ellipse_ring(Vector((hx * 1.02, -0.002, 0.100)), 0.062, 0.066, 22),
        ]
        leg_mesh = create_loft_mesh(f"PantsLeg_{tag}", leg_rings, mat_pants, cap_bottom=True, cap_top=True, subdiv=1)
        # Side cargo pocket with flap
        cpock = make_box_smooth(f"CargoPocket_{tag}", (hx + s * 0.088, 0.005, 0.615), (0.026, 0.095, 0.115), mat_pants, bevel=0.006)
        cflap = make_box_smooth(f"CargoFlap_{tag}", (hx + s * 0.092, 0.005, 0.668), (0.022, 0.100, 0.026), mat_pants, bevel=0.004)
        parts.extend([(leg_mesh, f"leg_{tag}"), (cpock, f"thigh_{tag}"), (cflap, f"thigh_{tag}")])

    # --- 8. BLACK-AND-WHITE SKATE SNEAKERS (feet grounded at z = 0.0) ---
    for s, tag in [(-1, "l"), (1, "r")]:
        fx = s * 0.106
        # Dark gum outsole bottom (z = 0.000 .. 0.009)
        gum = make_box_smooth(f"ShoeGum_{tag}", (fx, 0.052, 0.0045), (0.098, 0.258, 0.009), mat_shoe_sole, bevel=0.003)
        # Classic white vulcanized rubber foxing sole (z = 0.008 .. 0.036)
        fox = make_box_smooth(f"ShoeFoxing_{tag}", (fx, 0.054, 0.022), (0.102, 0.264, 0.028), mat_shoe_white, bevel=0.009)
        # Black suede shoe upper (sculpted heel-to-toe)
        upper_rings = [
            make_ellipse_ring(Vector((fx, 0.052, 0.034)), 0.049, 0.128, 22),
            make_ellipse_ring(Vector((fx, 0.046, 0.060)), 0.047, 0.118, 22),
            make_ellipse_ring(Vector((fx, 0.022, 0.088)), 0.045, 0.084, 22),
            make_ellipse_ring(Vector((fx, 0.000, 0.112)), 0.046, 0.056, 22),
        ]
        upper = create_loft_mesh(f"ShoeUpper_{tag}", upper_rings, mat_shoe_upper, cap_bottom=True, cap_top=True, subdiv=1)
        # White side jazz-stripe & laces
        stripe_out = make_box_smooth(f"ShoeStripeOut_{tag}", (fx + s * 0.047, 0.055, 0.058), (0.006, 0.095, 0.015), mat_shoe_white,
                                     bevel=0.002, rot_euler=(-0.18, 0.0, 0.0))
        stripe_in = make_box_smooth(f"ShoeStripeIn_{tag}", (fx - s * 0.047, 0.055, 0.058), (0.006, 0.095, 0.015), mat_shoe_white,
                                    bevel=0.002, rot_euler=(-0.18, 0.0, 0.0))
        laces = make_box_smooth(f"ShoeLaces_{tag}", (fx, 0.082, 0.082), (0.038, 0.072, 0.014), mat_shoe_white,
                                bevel=0.004, rot_euler=(0.35, 0.0, 0.0))
        parts.extend([
            (gum, f"foot_{tag}"), (fox, f"foot_{tag}"), (upper, f"foot_{tag}"),
            (stripe_out, f"foot_{tag}"), (stripe_in, f"foot_{tag}"), (laces, f"foot_{tag}"),
        ])

    # Record which body part each vertex belongs to (GRA-38): the skinning below uses this
    # instead of guessing the body region from position alone. The old position rule
    # (abs(x) > 0.205 and 0.72 < z < 1.46 => "arm") also caught the outermost vertices of the
    # baggy pant legs (|x| ~ 0.208, z ~ 0.767), which then followed the hands and stretched
    # into the pale hip/seat sliver during the banked-wall carve.
    region_ids = {"head": 1, "neck": 2, "torso": 3, "upper_torso": 3,
                  "arm_l": 4, "forearm_l": 4, "hand_l": 4,
                  "arm_r": 5, "forearm_r": 5, "hand_r": 5,
                  "pelvis": 6, "leg_l": 7, "thigh_l": 7, "foot_l": 7,
                  "leg_r": 8, "thigh_r": 8, "foot_r": 8}
    for obj, hint in parts:
        attr = obj.data.attributes.new("part_region", "INT", "POINT")
        rid = region_ids[hint]
        for i in range(len(obj.data.vertices)):
            attr.data[i].value = rid

    # Join all body parts into one clean multi-material skinned mesh
    bpy.ops.object.select_all(action="DESELECT")
    for obj, _ in parts:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = parts[0][0]
    bpy.ops.object.join()
    char_obj = bpy.context.active_object
    char_obj.name = "HarborSkaterHeroMesh"

    # Recalc normals & clean up
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    # --- 9. BUILD HUMANOID ARMATURE (Unreal/Mannequin naming matching Gamer Grok) ---
    arm_data = bpy.data.armatures.new("Armature")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    # Bone definitions: (name, parent, head_pos, tail_pos)
    bone_defs = [
        ("Root",        None,          (0.0, 0.0, 0.0),      (0.0, 0.0, 0.15)),
        ("pelvis",      "Root",        (0.0, 0.0, 0.90),     (0.0, 0.0, 1.02)),
        ("spine_01",    "pelvis",      (0.0, 0.0, 1.02),     (0.0, 0.0, 1.15)),
        ("spine_02",    "spine_01",    (0.0, 0.0, 1.15),     (0.0, 0.0, 1.29)),
        ("spine_03",    "spine_02",    (0.0, 0.0, 1.29),     (0.0, 0.0, 1.43)),
        ("neck_01",     "spine_03",    (0.0, 0.0, 1.43),     (0.0, 0.0, 1.52)),
        ("head",        "neck_01",     (0.0, 0.0, 1.52),     (0.0, 0.0, 1.75)),

        # Left side (-X)
        ("clavicle_l",  "spine_03",    (-0.04, 0.0, 1.38),   (-0.198, -0.005, 1.385)),
        ("upperarm_l",  "clavicle_l",  (-0.198, -0.005, 1.385), (-0.305, -0.018, 1.135)),
        ("lowerarm_l",  "upperarm_l",  (-0.305, -0.018, 1.135), (-0.375,  0.018, 0.905)),
        ("hand_l",      "lowerarm_l",  (-0.375,  0.018, 0.905), (-0.415,  0.036, 0.790)),

        # Right side (+X)
        ("clavicle_r",  "spine_03",    (0.04, 0.0, 1.38),    (0.198, -0.005, 1.385)),
        ("upperarm_r",  "clavicle_r",  (0.198, -0.005, 1.385), (0.305, -0.018, 1.135)),
        ("lowerarm_r",  "upperarm_r",  (0.305, -0.018, 1.135), (0.375,  0.018, 0.905)),
        ("hand_r",      "lowerarm_r",  (0.375,  0.018, 0.905), (0.415,  0.036, 0.790)),

        # Left leg (-X)
        ("thigh_l",     "pelvis",      (-0.106, 0.0, 0.88),  (-0.106, 0.000, 0.49)),
        ("calf_l",      "thigh_l",     (-0.106, 0.000, 0.49),(-0.106, -0.002, 0.095)),
        ("foot_l",      "calf_l",      (-0.106, -0.002, 0.095), (-0.106, 0.115, 0.025)),
        ("ball_l",      "foot_l",      (-0.106, 0.115, 0.025),  (-0.106, 0.185, 0.020)),

        # Right leg (+X)
        ("thigh_r",     "pelvis",      (0.106, 0.0, 0.88),   (0.106, 0.000, 0.49)),
        ("calf_r",      "thigh_r",     (0.106, 0.000, 0.49), (0.106, -0.002, 0.095)),
        ("foot_r",      "calf_r",      (0.106, -0.002, 0.095), (0.106, 0.115, 0.025)),
        ("ball_r",      "foot_r",      (0.106, 0.115, 0.025),  (0.106, 0.185, 0.020)),
    ]

    ebones = {}
    for bname, parent, hpos, tpos in bone_defs:
        eb = arm_data.edit_bones.new(bname)
        eb.head = Vector(hpos)
        eb.tail = Vector(tpos)
        # Strictly align bone local +Z toward +Y (forward) so local +X is pure sagittal pitch (forward/back swing)!
        if any(bname.startswith(k) for k in ("thigh_", "calf_", "upperarm_", "lowerarm_", "hand_")):
            eb.align_roll(Vector((0.0, 1.0, 0.0)))
        elif any(bname.startswith(k) for k in ("pelvis", "spine_", "neck_", "head")):
            eb.align_roll(Vector((0.0, -1.0, 0.0)))
        else:
            eb.roll = 0.0
        if parent:
            eb.parent = ebones[parent]
        ebones[bname] = eb

    # Compute bone segment geometry for clean analytical skinning before leaving edit mode
    bone_segs = {}
    for bname, _, hpos, tpos in bone_defs:
        if bname == "Root":
            continue
        bone_segs[bname] = (Vector(hpos), Vector(tpos))

    bpy.ops.object.mode_set(mode="OBJECT")

    # Parent mesh to armature with Armature modifier
    char_obj.parent = arm_obj
    arm_mod = char_obj.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = arm_obj

    # Create vertex groups
    vgroups = {bname: char_obj.vertex_groups.new(name=bname) for bname, _, _, _ in bone_defs}

    def point_seg_dist(p, a, b):
        ab = b - a
        l2 = ab.length_squared
        if l2 < 1e-8:
            return (p - a).length, 0.0
        t = max(0.0, min(1.0, (p - a).dot(ab) / l2))
        proj = a + ab * t
        return (p - proj).length, t

    # Assign clean smooth anatomical weights so arms/legs/torso never cross-bleed!
    region_attr = char_obj.data.attributes.get("part_region")
    region_of = [d.value for d in region_attr.data] if region_attr else None
    for v in char_obj.data.vertices:
        p = v.co
        region = region_of[v.index] if region_of else 0
        x, y, z = p.x, p.y, p.z
        weights = {}

        # Determine anatomical domain cleanly
        if z > 1.505:
            # Head + beanie + face
            w_head = min(1.0, max(0.0, (z - 1.505) / 0.035))
            weights["head"] = w_head
            if w_head < 1.0:
                weights["neck_01"] = 1.0 - w_head
        elif z > 1.435 and abs(x) < 0.115:
            # Neck / upper collar transition
            t = (z - 1.435) / 0.070
            weights["neck_01"] = t
            weights["spine_03"] = 1.0 - t
        elif region not in (6, 7, 8) and abs(x) > 0.205 and z > 0.72 and z < 1.46:
            # Arms with smooth shoulder blend into spine_03
            side = "r" if x > 0 else "l"
            cand = [f"clavicle_{side}", f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}"]
            for bn in cand:
                d, _ = point_seg_dist(p, *bone_segs[bn])
                weights[bn] = math.exp(-(d * d) / (0.075 * 0.075))
            if abs(x) < 0.245 and z > 1.30:
                weights["spine_03"] = 0.35 * (0.245 - abs(x)) / 0.04
        elif z < 0.875:
            # Legs & feet (strictly isolated left vs right!)
            side = "r" if x >= 0 else "l"
            if z < 0.115:
                # Skate shoe & ankle
                w_ball = min(1.0, max(0.0, (y - 0.10) / 0.06))
                weights[f"ball_{side}"] = w_ball
                weights[f"foot_{side}"] = 1.0 - w_ball
            else:
                # Thigh & calf with smooth knee blend around z = 0.49
                cand = [f"thigh_{side}", f"calf_{side}", f"foot_{side}"]
                for bn in cand:
                    d, _ = point_seg_dist(p, *bone_segs[bn])
                    weights[bn] = math.exp(-(d * d) / (0.095 * 0.095))
                if z > 0.78:
                    w_pel = (z - 0.78) / 0.12
                    weights["pelvis"] = w_pel * 0.65
        else:
            # Torso + shoulders (0.875 <= z <= 1.46)
            cand = ["pelvis", "spine_01", "spine_02", "spine_03"]
            if abs(x) > 0.145 and z > 1.24:
                side = "r" if x > 0 else "l"
                cand.extend([f"clavicle_{side}", f"upperarm_{side}"])
            for bn in cand:
                d, _ = point_seg_dist(p, *bone_segs[bn])
                weights[bn] = math.exp(-(d * d) / (0.185 * 0.185))

        # Keep top 4 weights & normalize
        top = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)[:4]
        tot = sum(w for _, w in top)
        if tot < 1e-8:
            vgroups["pelvis"].add([v.index], 1.0, "REPLACE")
        else:
            for bn, w in top:
                if w / tot > 0.005:
                    vgroups[bn].add([v.index], w / tot, "REPLACE")

    if region_attr is not None:
        char_obj.data.attributes.remove(region_attr)

    # --- 10. BAKE 4 PRE-PROGRAMMED FULL-BODY ANIMATIONS (60 fps) ---
    bpy.context.scene.render.fps = 60
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"

    def reset_pose():
        for pb in arm_obj.pose.bones:
            pb.location = (0.0, 0.0, 0.0)
            pb.rotation_euler = (0.0, 0.0, 0.0)

    def set_rot(bname, rx=0.0, ry=0.0, rz=0.0):
        pb = arm_obj.pose.bones[bname]
        pb.rotation_euler = (rx, ry, rz)

    def key_all(frame):
        for pb in arm_obj.pose.bones:
            pb.keyframe_insert(data_path="rotation_euler", frame=frame)
            if pb.name == "pelvis":
                pb.keyframe_insert(data_path="location", frame=frame)

    def bake_action(action_name, n_frames, pose_fn):
        act = bpy.data.actions.new(name=action_name)
        arm_obj.animation_data_create()
        arm_obj.animation_data.action = act
        for f in range(n_frames + 1):
            phase = (f / n_frames) * 2.0 * math.pi
            reset_pose()
            pose_fn(phase)
            key_all(f)
        # Push to NLA track so glTF exports all animations cleanly
        track = arm_obj.animation_data.nla_tracks.new()
        track.name = action_name
        strip = track.strips.new(action_name, 0, act)
        strip.action_frame_start = 0
        strip.action_frame_end = n_frames
        arm_obj.animation_data.action = None

    # Note on bone local axes in Blender:
    # Vertical bones (thigh, calf, spine): local +Y along bone, local +X = right, local +Z = forward/back.
    # For downward bones (thigh/calf head->tail is -Z):
    #   Rotating +X swings leg FORWARD (+Y)! Let's verify: right-hand rule around +X rotates -Z toward +Y! YES!
    #   So for thigh: +rx swings leg FORWARD, -rx swings leg BACKWARD!
    #   For calf (knee): -rx bends knee BACKWARD (natural knee flexion)!
    #   For foot (pointing +Y, -Z): +rx points toes UP (dorsiflexion), -rx points toes DOWN (plantarflexion).
    #   For upperarm/lowerarm (pointing mostly -Z, outward +/-X): +rx swings arm FORWARD, -rx swings BACKWARD!
    #   For spine (pointing +Z): -rx leans torso FORWARD (+Y), +rx leans BACKWARD; +ry twists around vertical? No, local +Y is along bone so +ry twists!

    # Animation 1: walk_cycle (60 frames = 1.0 s)
    def anim_walk(ph):
        s = math.sin(ph)
        c = math.cos(ph)
        # Pelvis vertical bob (double frequency) & subtle sway
        arm_obj.pose.bones["pelvis"].location = (0.012 * s, 0.0, -0.014 + 0.016 * abs(c))
        set_rot("pelvis", 0.03, 0.09 * s, 0.04 * s)
        set_rot("spine_01", -0.04, -0.05 * s, -0.02 * s)
        set_rot("spine_02", -0.03, -0.07 * s, -0.02 * s)
        set_rot("spine_03", -0.02, -0.06 * s, 0.0)
        set_rot("head", 0.04, 0.08 * s, 0.0)

        # Left leg (phase = ph), Right leg (phase = ph + pi)
        for side, p in [("l", ph), ("r", ph + math.pi)]:
            sp = math.sin(p)
            cp = math.cos(p)
            thigh_x = 0.48 * sp
            # Knee bends strongly during swing phase (when cp < 0) and softly at heel strike
            knee_bend = max(0.05, 0.78 * max(0.0, -cp) + 0.14 * max(0.0, sp))
            foot_x = -0.22 * sp + 0.15 * max(0.0, cp)
            set_rot(f"thigh_{side}", thigh_x, 0.0, 0.0)
            set_rot(f"calf_{side}", -knee_bend, 0.0, 0.0)
            set_rot(f"foot_{side}", foot_x, 0.0, 0.0)

        # Contralateral arm swing
        for side, p in [("l", ph + math.pi), ("r", ph)]:
            sp = math.sin(p)
            sgn = -1.0 if side == "l" else 1.0
            set_rot(f"upperarm_{side}", 0.42 * sp, 0.0, sgn * 0.16)
            set_rot(f"lowerarm_{side}", 0.35 + 0.24 * max(0.0, sp), 0.0, 0.0)

    # Animation 2: skate_cruise_carve (84 frames = 1.4 s)
    # Regular stance: athletic wide stance along deck, knees bent, torso open sideways, relaxed surfy balance arms
    def anim_skate_cruise(ph):
        pump = math.sin(ph)
        carve = math.sin(ph * 0.5)
        arm_obj.pose.bones["pelvis"].location = (0.0, 0.0, -0.075 - 0.025 * pump)
        # Body opens sideways on the deck (~0.92 rad yaw = ~53 deg)
        set_rot("pelvis", -0.06, -0.92, 0.05 * carve)
        set_rot("spine_01", -0.06, 0.08, -0.03 * carve)
        set_rot("spine_02", -0.05, 0.10, 0.0)
        set_rot("spine_03", -0.04, 0.12, 0.0)
        # Head looks cleanly forward down the path!
        set_rot("neck_01", 0.05, 0.30, 0.0)
        set_rot("head", 0.05, 0.36, 0.0)

        # Wide athletic stance: front (left) leg forward onto nose bolts, rear (right) leg back onto tail bolts
        knee_l = 0.42 + 0.10 * pump
        knee_r = 0.46 + 0.10 * pump
        set_rot("thigh_l", 0.28 + 0.05 * pump, 0.10, -0.26)
        set_rot("calf_l", -knee_l, 0.0, 0.06)
        set_rot("foot_l", 0.14, 0.0, 0.0)

        set_rot("thigh_r", 0.24 + 0.05 * pump, -0.10, 0.28)
        set_rot("calf_r", -knee_r, 0.0, -0.06)
        set_rot("foot_r", 0.18, 0.0, 0.0)

        # Relaxed skater balance arms (slightly forward & bent elbows, NOT stiff T-pose)
        set_rot("upperarm_l", 0.38 + 0.08 * pump, 0.0, -0.18 + 0.05 * carve)
        set_rot("lowerarm_l", 0.58, 0.0, 0.0)
        set_rot("upperarm_r", -0.24 - 0.08 * pump, 0.0, 0.18 + 0.05 * carve)
        set_rot("lowerarm_r", 0.52, 0.0, 0.0)

    # Animation 3: skate_push (66 frames = 1.1 s)
    def anim_skate_push(ph):
        s = math.sin(ph)
        c = math.cos(ph)
        push_down = max(0.0, -c)
        arm_obj.pose.bones["pelvis"].location = (-0.03, 0.0, -0.115 - 0.045 * push_down)
        set_rot("pelvis", -0.16, -0.25, -0.05)
        set_rot("spine_01", -0.12, 0.08, 0.0)
        set_rot("spine_02", -0.10, 0.08, 0.0)
        set_rot("spine_03", -0.06, 0.08, 0.0)
        set_rot("head", 0.26, 0.05, 0.0)

        # Front (left) planted support leg on deck
        set_rot("thigh_l", 0.48 + 0.14 * push_down, 0.0, -0.05)
        set_rot("calf_l", -0.62 - 0.22 * push_down, 0.0, 0.0)
        set_rot("foot_l", 0.18, 0.0, 0.0)

        # Back (right) pushing leg swinging forward -> down -> kicking back
        set_rot("thigh_r", 0.55 * s, 0.0, 0.10)
        set_rot("calf_r", -0.25 - 0.55 * max(0.0, c), 0.0, 0.0)
        set_rot("foot_r", -0.15 * s, 0.0, 0.0)

        # Pumping arms
        set_rot("upperarm_l", -0.45 * s + 0.15, 0.0, 0.24)
        set_rot("lowerarm_l", 0.65, 0.0, 0.0)
        set_rot("upperarm_r", 0.45 * s + 0.10, 0.0, -0.24)
        set_rot("lowerarm_r", 0.60, 0.0, 0.0)

    # Animation 4: skate_ollie_grab (60 frames = 1.0 s)
    def anim_skate_ollie(ph):
        # 0..pi: crouch & pop; pi..2pi: mid-air tuck & land
        air = max(0.0, math.sin(ph - 0.6))
        crouch = max(0.0, -math.sin(ph - 0.6))
        arm_obj.pose.bones["pelvis"].location = (0.0, 0.0, -0.12 - 0.10 * crouch + 0.16 * air)
        set_rot("pelvis", -0.12 - 0.10 * air, -0.75, 0.0)
        set_rot("spine_01", -0.12 - 0.12 * air, 0.12, 0.0)
        set_rot("spine_02", -0.10 - 0.10 * air, 0.15, 0.0)
        set_rot("head", 0.18, 0.35, 0.0)

        tuck = 0.50 + 0.65 * air + 0.30 * crouch
        set_rot("thigh_l", 0.35 + 0.65 * air + 0.25 * crouch, 0.1, -0.12)
        set_rot("calf_l", -tuck, 0.0, 0.0)
        set_rot("thigh_r", 0.30 + 0.60 * air + 0.25 * crouch, -0.1, 0.14)
        set_rot("calf_r", -tuck, 0.0, 0.0)

        set_rot("upperarm_l", 0.45 + 0.55 * air, 0.0, 0.48)
        set_rot("lowerarm_l", 0.45, 0.0, 0.0)
        set_rot("upperarm_r", -0.20 - 0.35 * air, 0.0, -0.62)
        set_rot("lowerarm_r", 0.40, 0.0, 0.0)

    bake_action("walk_cycle", 60, anim_walk)
    bake_action("skate_cruise_carve", 84, anim_skate_cruise)
    bake_action("skate_push", 66, anim_skate_push)
    bake_action("skate_ollie_grab", 60, anim_skate_ollie)

    reset_pose()
    bpy.ops.object.mode_set(mode="OBJECT")

    tri_count = sum(len(p.vertices) - 2 for p in char_obj.data.polygons)
    print(f"HERO MESH: verts={len(char_obj.data.vertices)}, tris={tri_count}, bones={len(arm_data.bones)}")

    out_glb = os.path.join(OUT_DIR, "harbor_skater_hero.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format="GLB",
        export_yup=True,
        export_animations=True,
        export_nla_strips=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print("Exported:", out_glb)


# ==============================================================================
# PART 2: BUILD DETAILED SKATEBOARD (harbor_skateboard.glb)
# ==============================================================================
def build_skateboard():
    clear_scene()

    mat_grip = make_pbr_mat("GripTape", (0.06, 0.06, 0.07, 1.0), roughness=0.95,
                            albedo_img="grip_albedo.png", normal_img="grip_normal.png",
                            normal_strength=0.9, uv_scale=3.0)
    mat_graphic = make_pbr_mat("DeckGraphic", (1, 1, 1, 1), roughness=0.35, coat=0.35,
                               albedo_img="deck_graphic.png", uv_scale=1.0)
    mat_maple = make_pbr_mat("MaplePly", (0.76, 0.56, 0.34, 1.0), roughness=0.58)
    mat_truck = make_pbr_mat("AluminumTruck", (0.80, 0.82, 0.85, 1.0), roughness=0.25, metallic=0.92)
    mat_bushing = make_pbr_mat("CyanBushing", (0.12, 0.72, 0.92, 1.0), roughness=0.45)
    mat_wheel = make_pbr_mat("UrethaneWheel", (0.95, 0.93, 0.86, 1.0), roughness=0.36, coat=0.2)
    mat_bearing = make_pbr_mat("BearingRed", (0.72, 0.14, 0.12, 1.0), roughness=0.30, metallic=0.5)

    # Deck dimensions: length = 0.81 m (+Y = nose, -Y = tail), width = 0.215 m, deck bottom z = 0.088 m
    L = 0.81
    W = 0.214
    z_deck = 0.088
    thick = 0.012

    mesh = bpy.data.meshes.new("SkateDeck")
    deck_obj = bpy.data.objects.new("SkateDeck", mesh)
    bpy.context.collection.objects.link(deck_obj)
    deck_obj.data.materials.append(mat_grip)     # slot 0: top
    deck_obj.data.materials.append(mat_graphic)  # slot 1: bottom
    deck_obj.data.materials.append(mat_maple)    # slot 2: 7-ply edge

    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    ny = 28
    nx = 10
    top_grid = []
    bot_grid = []

    for iy in range(ny + 1):
        ty = (iy / ny) * 2.0 - 1.0  # -1..1
        y = ty * (L * 0.5)
        # Popsicle rounded nose/tail width profile
        ay = abs(ty)
        if ay > 0.72:
            u = (ay - 0.72) / 0.28
            half_w = (W * 0.5) * math.sqrt(max(0.02, 1.0 - u * u))
        else:
            half_w = W * 0.5
        # Nose & tail kick upward
        kick = 0.0
        if ay > 0.62:
            ku = (ay - 0.62) / 0.38
            kick = 0.044 * (ku ** 1.65)

        trow = []
        brow = []
        for ix in range(nx + 1):
            tx = (ix / nx) * 2.0 - 1.0  # -1..1
            x = tx * half_w
            # Concave dip across width (stronger in middle, flatter on kicks)
            conc = 0.011 * (tx * tx) * max(0.2, 1.0 - max(0.0, (ay - 0.6) / 0.4))
            zt = z_deck + thick + kick + conc
            zb = z_deck + kick + conc
            trow.append(bm.verts.new(Vector((x, y, zt))))
            brow.append(bm.verts.new(Vector((x, y, zb))))
        top_grid.append(trow)
        bot_grid.append(brow)

    # Top (grip) & Bottom (graphic) faces
    for iy in range(ny):
        v0, v1 = iy / ny, (iy + 1) / ny
        for ix in range(nx):
            u0, u1 = ix / nx, (ix + 1) / nx
            ft = bm.faces.new((top_grid[iy][ix], top_grid[iy][ix+1], top_grid[iy+1][ix+1], top_grid[iy+1][ix]))
            ft.material_index = 0
            for loop, uv in zip(ft.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv_layer].uv = uv
            fb = bm.faces.new((bot_grid[iy][ix+1], bot_grid[iy][ix], bot_grid[iy+1][ix], bot_grid[iy+1][ix+1]))
            fb.material_index = 1
            for loop, uv in zip(fb.loops, [(u1, v0), (u0, v0), (u0, v1), (u1, v1)]):
                loop[uv_layer].uv = uv

    # Side 7-ply edges
    for iy in range(ny):
        f1 = bm.faces.new((bot_grid[iy][0], top_grid[iy][0], top_grid[iy+1][0], bot_grid[iy+1][0]))
        f2 = bm.faces.new((top_grid[iy][-1], bot_grid[iy][-1], bot_grid[iy+1][-1], top_grid[iy+1][-1]))
        for f in (f1, f2):
            f.material_index = 2
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, 0.5)
    for ix in range(nx):
        f1 = bm.faces.new((top_grid[0][ix], bot_grid[0][ix], bot_grid[0][ix+1], top_grid[0][ix+1]))
        f2 = bm.faces.new((bot_grid[-1][ix], top_grid[-1][ix], top_grid[-1][ix+1], bot_grid[-1][ix+1]))
        for f in (f1, f2):
            f.material_index = 2
            for loop in f.loops:
                loop[uv_layer].uv = (0.5, 0.5)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    for p in deck_obj.data.polygons:
        p.use_smooth = True

    # Trucks, bushings, axles, wheels (wheels grounded at z = 0.0, radius = 0.028 m -> axle z = 0.028 m)
    wheel_r = 0.028
    for ty_pos, tag in [(0.215, "front"), (-0.215, "rear")]:
        # Baseplate
        make_box_smooth(f"Baseplate_{tag}", (0.0, ty_pos, z_deck - 0.006), (0.056, 0.072, 0.012), mat_truck, bevel=0.003)
        # Kingpin & cyan bushings
        make_uv_sphere(f"Bushing_{tag}", (0.0, ty_pos, z_deck - 0.032), (0.014, 0.014, 0.018), mat_bushing, segs=14, rings=10)
        # Hanger + axle bar
        make_box_smooth(f"Hanger_{tag}", (0.0, ty_pos, wheel_r + 0.008), (0.145, 0.022, 0.024), mat_truck, bevel=0.005)
        make_box_smooth(f"Axle_{tag}", (0.0, ty_pos, wheel_r), (0.205, 0.010, 0.010), mat_truck, bevel=0.003)
        # 4 deck mounting bolts on top
        for bx in (-0.018, 0.018):
            for by in (-0.022, 0.022):
                make_uv_sphere(f"Bolt_{tag}_{bx:.2f}_{by:.2f}", (bx, ty_pos + by, z_deck + thick + 0.002),
                               (0.004, 0.004, 0.0025), mat_truck, segs=8, rings=6)
        # Left & Right urethane wheels
        for sx, stag in [(-1, "l"), (1, "r")]:
            wx = sx * 0.088
            wmesh = bpy.data.meshes.new(f"Wheel_{tag}_{stag}")
            wobj = bpy.data.objects.new(f"Wheel_{tag}_{stag}", wmesh)
            bpy.context.collection.objects.link(wobj)
            wbm = bmesh.new()
            bmesh.ops.create_cone(wbm, cap_ends=True, cap_tris=False, segments=24,
                                  radius1=wheel_r, radius2=wheel_r, depth=0.034)
            bmesh.ops.bevel(wbm, geom=wbm.edges[:], offset=0.005, segments=2, affect="EDGES")
            rot = Euler((0.0, math.pi * 0.5, 0.0), "XYZ").to_matrix().to_4x4()
            for v in wbm.verts:
                v.co = (rot @ v.co) + Vector((wx, ty_pos, wheel_r))
            wbm.to_mesh(wmesh)
            wbm.free()
            wobj.data.materials.append(mat_wheel)
            for p in wobj.data.polygons:
                p.use_smooth = True
            # Bearing hub
            make_uv_sphere(f"Bearing_{tag}_{stag}", (wx + sx * 0.016, ty_pos, wheel_r), (0.004, 0.010, 0.010), mat_bearing, segs=12, rings=8)

    out_glb = os.path.join(OUT_DIR, "harbor_skateboard.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format="GLB",
        export_yup=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print("Exported:", out_glb)


if __name__ == "__main__":
    build_hero_character()
    build_skateboard()
