#!/usr/bin/env python3
"""
Build 4 detailed, expressive everyday Pacific Northwest NPCs in Blender 5.3:
  - npc_skater_flannel.glb
  - npc_skater_hoodie.glb
  - npc_spectator_rainjacket.glb
  - npc_spectator_beanie.glb
Preserves exact 23-bone Unreal-named rig + Idle_Hangout loop (Codet mocap-compatible).
"""
import os, math
import bpy, bmesh
from mathutils import Vector, Euler, Matrix

TEX_DIR = "/workspace/real-trees-people-cars/textures"
OUT_DIR = "/workspace/real-trees-people-cars/assets/npcs"
os.makedirs(OUT_DIR, exist_ok=True)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_mat(name, color, roughness=0.72, metallic=0.0, albedo_file=None, normal_file=None, uv_scale=2.0, coat=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    if albedo_file:
        p = os.path.join(TEX_DIR, albedo_file)
        if os.path.exists(p):
            img = bpy.data.images.load(p, check_existing=True)
            img.pack()
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
            nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if normal_file:
        p = os.path.join(TEX_DIR, normal_file)
        if os.path.exists(p):
            img_n = bpy.data.images.load(p, check_existing=True)
            img_n.colorspace_settings.name = "Non-Color"
            img_n.pack()
            tex_n = nt.nodes.new("ShaderNodeTexImage")
            tex_n.image = img_n
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = 0.65
            nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
            nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def create_loft(name, rings, mat, cap_bot=True, cap_top=True):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    vrings = [[bm.verts.new(p) for p in r] for r in rings]
    n_seg = len(rings[0]); n_r = len(vrings)
    for i in range(n_r - 1):
        v0, v1 = i / max(1, n_r - 1), (i + 1) / max(1, n_r - 1)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f = bm.faces.new((vrings[i][j], vrings[i][jn], vrings[i+1][jn], vrings[i+1][j]))
            for lp, uv in zip(f.loops, [(j/n_seg, v0), ((j+1)/n_seg, v0), ((j+1)/n_seg, v1), (j/n_seg, v1)]):
                lp[uv_layer].uv = uv
    if cap_bot:
        cb = bm.verts.new(sum(rings[0], Vector()) / n_seg)
        for j in range(n_seg):
            bm.faces.new((vrings[0][(j+1)%n_seg], vrings[0][j], cb))
    if cap_top:
        ct = bm.verts.new(sum(rings[-1], Vector()) / n_seg)
        for j in range(n_seg):
            bm.faces.new((vrings[-1][j], vrings[-1][(j+1)%n_seg], ct))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def ellipse_ring(c, rx, ry, n=16, y_bias=0.0):
    pts = []
    for j in range(n):
        a = 2.0 * math.pi * j / n
        # Optional front/back shaping
        sy = math.sin(a)
        ry_eff = ry * (1.0 + y_bias * sy)
        pts.append(Vector((c.x + rx * math.cos(a), c.y + ry_eff * sy, c.z)))
    return pts

def make_sphere(name, center, scale, mat, segs=16, rings=12, rot=(0,0,0)):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    uv = bm.loops.layers.uv.new("UVMap")
    rmat = Euler(rot, "XYZ").to_matrix()
    for v in bm.verts:
        p = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
        v.co = (rmat @ p) + Vector(center)
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 2.5, lp.vert.co.z * 2.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def make_box(name, center, size, mat, rot=(0,0,0), bevel=0.008):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect="EDGES")
    rmat = Euler(rot, "XYZ").to_matrix()
    for v in bm.verts:
        v.co = (rmat @ v.co) + Vector(center)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 2.5, lp.vert.co.z * 2.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def build_sculpted_head(parts, cfg, m_skin, m_hair, m_hat, m_sclera, m_iris, m_pupil, m_lip, m_brow):
    """Build an expressive, anatomically sculpted Fable-meets-indie head (+Y is forward in Blender)."""
    # Sculpted cranium + tapered jaw/chin loft (z = 1.535 .. 1.775)
    head_rings = [
        ellipse_ring(Vector((0.0,  0.028, 1.535)), 0.044, 0.052, 20, y_bias=0.18),  # chin
        ellipse_ring(Vector((0.0,  0.020, 1.562)), 0.064, 0.078, 20, y_bias=0.14),  # lower jaw
        ellipse_ring(Vector((0.0,  0.014, 1.595)), 0.078, 0.094, 20, y_bias=0.08),  # mouth/jaw angle
        ellipse_ring(Vector((0.0,  0.010, 1.632)), 0.086, 0.104, 20, y_bias=0.04),  # cheekbones
        ellipse_ring(Vector((0.0,  0.004, 1.668)), 0.085, 0.106, 20, y_bias=0.02),  # brow/temples
        ellipse_ring(Vector((0.0, -0.004, 1.712)), 0.087, 0.108, 20, y_bias=-0.02), # forehead/cranium
        ellipse_ring(Vector((0.0, -0.010, 1.752)), 0.070, 0.090, 20, y_bias=-0.04), # upper crown
        ellipse_ring(Vector((0.0, -0.012, 1.774)), 0.036, 0.048, 20, y_bias=-0.04), # top
    ]
    parts.append(create_loft("HeadSculpt", head_rings, m_skin, cap_bot=True, cap_top=True))

    # Defined brow ridge
    parts.append(make_box("BrowRidge", (0.0, 0.096, 1.672), (0.096, 0.024, 0.018), m_skin, rot=(0.12, 0.0, 0.0), bevel=0.007))

    # Sculpted nose bridge + tip + nostril wings
    nose_rings = [
        ellipse_ring(Vector((0.0, 0.104, 1.662)), 0.010, 0.012, 10),
        ellipse_ring(Vector((0.0, 0.116, 1.638)), 0.012, 0.014, 10),
        ellipse_ring(Vector((0.0, 0.124, 1.622)), 0.015, 0.014, 10),
        ellipse_ring(Vector((0.0, 0.108, 1.612)), 0.013, 0.010, 10),
    ]
    parts.append(create_loft("Nose", nose_rings, m_skin))
    for sx in (-1, 1):
        parts.append(make_sphere(f"Nostril_{sx}", (sx * 0.012, 0.112, 1.618), (0.008, 0.008, 0.007), m_skin, 8, 6))

    # Recessed eyes: sclera + colored iris + dark pupil + upper eyelid + expressive eyebrow
    for sx in (-1, 1):
        ex = sx * 0.033
        # Sclera
        parts.append(make_sphere(f"EyeSclera_{sx}", (ex, 0.103, 1.652), (0.017, 0.013, 0.013), m_sclera, 12, 10))
        # Iris
        parts.append(make_sphere(f"EyeIris_{sx}",   (ex, 0.114, 1.652), (0.010, 0.006, 0.010), m_iris, 10, 8))
        # Pupil
        parts.append(make_sphere(f"EyePupil_{sx}",  (ex, 0.119, 1.652), (0.0055, 0.0035, 0.0055), m_pupil, 8, 6))
        # Upper eyelid rim
        parts.append(make_box(f"Eyelid_{sx}", (ex, 0.108, 1.662), (0.032, 0.012, 0.006), m_skin, rot=(0.2, 0.0, -sx * 0.12), bevel=0.002))
        # Expressive arched eyebrow
        parts.append(make_box(f"Eyebrow_{sx}", (ex, 0.112, 1.676), (0.036, 0.010, 0.008), m_brow, rot=(0.0, 0.0, -sx * 0.10), bevel=0.0025))

    # Sculpted lips (subtle warm smile)
    parts.append(make_sphere("UpperLip", (0.0, 0.109, 1.593), (0.028, 0.012, 0.0075), m_lip, 12, 8))
    parts.append(make_sphere("LowerLip", (0.0, 0.107, 1.583), (0.025, 0.012, 0.0080), m_lip, 12, 8))

    # Sculpted ears
    for sx in (-1, 1):
        parts.append(make_sphere(f"Ear_{sx}", (sx * 0.088, -0.002, 1.644), (0.013, 0.020, 0.030), m_skin, 10, 8, rot=(0.0, sx * 0.18, 0.0)))

    # Sculpted hair base + sideburns + back volume
    hair_rings = [
        ellipse_ring(Vector((0.0, -0.024, 1.605)), 0.082, 0.088, 16),
        ellipse_ring(Vector((0.0, -0.016, 1.665)), 0.094, 0.108, 16),
        ellipse_ring(Vector((0.0, -0.010, 1.725)), 0.095, 0.114, 16),
        ellipse_ring(Vector((0.0, -0.012, 1.772)), 0.074, 0.094, 16),
        ellipse_ring(Vector((0.0, -0.012, 1.788)), 0.038, 0.050, 16),
    ]
    parts.append(create_loft("HairVolume", hair_rings, m_hair))
    # Textured hair bangs / fringe locks across forehead
    for bi, bx in enumerate((-0.055, -0.028, 0.0, 0.028, 0.055)):
        bz = 1.712 - 0.008 * abs(bx * 10.0)
        parts.append(make_box(f"HairLock_{bi}", (bx, 0.082, bz), (0.030, 0.028, 0.042), m_hair, rot=(0.25, 0.0, bx * 2.5), bevel=0.008))
    # Side hair locks framing ears
    for sx in (-1, 1):
        parts.append(make_box(f"SideHair_{sx}", (sx * 0.084, 0.022, 1.665), (0.020, 0.045, 0.072), m_hair, rot=(0.0, sx * 0.12, 0.0), bevel=0.006))

    # Optional headgear
    hg = cfg.get("headgear", "none")
    if hg == "beanie":
        # Ribbed folded cuff + slightly slouched knit crown
        cuff_rings = [
            ellipse_ring(Vector((0.0, -0.006, 1.700)), 0.099, 0.118, 20),
            ellipse_ring(Vector((0.0, -0.008, 1.738)), 0.101, 0.120, 20),
            ellipse_ring(Vector((0.0, -0.012, 1.750)), 0.096, 0.114, 20),
        ]
        parts.append(create_loft("BeanieCuff", cuff_rings, m_hat))
        crown_rings = [
            ellipse_ring(Vector((0.0, -0.012, 1.745)), 0.094, 0.112, 20),
            ellipse_ring(Vector((0.0, -0.022, 1.792)), 0.084, 0.100, 20),
            ellipse_ring(Vector((0.0, -0.036, 1.828)), 0.056, 0.068, 20),
            ellipse_ring(Vector((0.0, -0.044, 1.844)), 0.022, 0.028, 20),
        ]
        parts.append(create_loft("BeanieCrown", crown_rings, m_hat))
    elif hg == "cap":
        # Structured baseball cap dome + curved visor brim + top button
        cap_rings = [
            ellipse_ring(Vector((0.0, -0.002, 1.702)), 0.096, 0.114, 20),
            ellipse_ring(Vector((0.0, -0.006, 1.752)), 0.092, 0.110, 20),
            ellipse_ring(Vector((0.0, -0.008, 1.792)), 0.062, 0.076, 20),
            ellipse_ring(Vector((0.0, -0.008, 1.806)), 0.018, 0.022, 20),
        ]
        parts.append(create_loft("CapDome", cap_rings, m_hat))
        parts.append(make_box("CapBrim", (0.0, 0.132, 1.704), (0.148, 0.092, 0.010), m_hat, rot=(0.14, 0.0, 0.0), bevel=0.004))
        parts.append(make_sphere("CapBtn", (0.0, -0.008, 1.810), (0.010, 0.010, 0.006), m_hat, 8, 6))
    elif hg == "wavy_hair":
        # Extra shoulder-length layered coastal hair volume for spectator
        back_rings = [
            ellipse_ring(Vector((0.0, -0.052, 1.485)), 0.092, 0.056, 16),
            ellipse_ring(Vector((0.0, -0.044, 1.560)), 0.098, 0.068, 16),
            ellipse_ring(Vector((0.0, -0.030, 1.640)), 0.096, 0.085, 16),
        ]
        parts.append(create_loft("LongHairBack", back_rings, m_hair))

def build_npc(cfg):
    clear_scene()
    parts = []
    m_skin   = make_mat("Skin",   cfg["skin"],  roughness=0.52)
    m_hair   = make_mat("Hair",   cfg["hair"],  roughness=0.68)
    m_brow   = make_mat("Brow",   tuple(c * 0.72 if i < 3 else 1.0 for i, c in enumerate(cfg["hair"])), roughness=0.75)
    m_sclera = make_mat("Sclera", (0.94, 0.93, 0.91, 1.0), roughness=0.22)
    m_iris   = make_mat("Iris",   cfg["iris"],  roughness=0.18)
    m_pupil  = make_mat("Pupil",  (0.03, 0.03, 0.04, 1.0), roughness=0.10)
    m_lip    = make_mat("Lip",    (cfg["skin"][0]*0.76, cfg["skin"][1]*0.48, cfg["skin"][2]*0.46, 1.0), roughness=0.45)
    m_top    = make_mat("Top",    cfg["top"],   roughness=cfg.get("top_rough", 0.80), albedo_file=cfg.get("top_tex"), normal_file=cfg.get("top_nrm"), uv_scale=cfg.get("top_uv", 2.2))
    m_under  = make_mat("Under",  cfg["under"], roughness=0.84)
    m_pants  = make_mat("Pants",  cfg["pants"], roughness=0.82, albedo_file=cfg.get("pants_tex"), normal_file=cfg.get("pants_nrm"), uv_scale=2.4)
    m_belt   = make_mat("Belt",   (0.18, 0.11, 0.07, 1.0), roughness=0.48)
    m_metal  = make_mat("Metal",  (0.76, 0.74, 0.70, 1.0), roughness=0.28, metallic=0.85)
    m_shoe   = make_mat("Shoe",   cfg["shoe"],  roughness=0.70)
    m_sole   = make_mat("Sole",   cfg["sole"],  roughness=0.82)
    m_hat    = make_mat("Hat",    cfg["hat"],   roughness=0.84)

    # 1. Sculpted Head & Expressive Face
    build_sculpted_head(parts, cfg, m_skin, m_hair, m_hat, m_sclera, m_iris, m_pupil, m_lip, m_brow)

    # 2. Tapered anatomical neck
    neck_rings = [
        ellipse_ring(Vector((0.0,  0.002, 1.425)), 0.068, 0.064, 14),
        ellipse_ring(Vector((0.0,  0.004, 1.485)), 0.054, 0.054, 14),
        ellipse_ring(Vector((0.0,  0.006, 1.545)), 0.050, 0.052, 14),
    ]
    parts.append(create_loft("Neck", neck_rings, m_skin))

    # 3. Realistic contoured torso + layered jacket/flannel/hoodie
    torso_rings = [
        ellipse_ring(Vector((0.0, 0.000, 0.875)), 0.172, 0.118, 18),  # hips
        ellipse_ring(Vector((0.0, 0.004, 0.960)), 0.162, 0.112, 18),  # waist
        ellipse_ring(Vector((0.0, 0.008, 1.095)), 0.168, 0.118, 18),  # ribs
        ellipse_ring(Vector((0.0, 0.010, 1.255)), 0.190, 0.128, 18),  # chest
        ellipse_ring(Vector((0.0, 0.004, 1.385)), 0.214, 0.118, 18),  # broad shoulders
        ellipse_ring(Vector((0.0, 0.000, 1.445)), 0.118, 0.088, 18),  # trapezius/collar
    ]
    parts.append(create_loft("TorsoOuter", torso_rings, m_top))

    # Crew-neck undershirt collar / open flannel front panel
    parts.append(create_loft("CollarTee", [
        ellipse_ring(Vector((0.0, 0.008, 1.418)), 0.088, 0.078, 14),
        ellipse_ring(Vector((0.0, 0.008, 1.448)), 0.074, 0.070, 14),
    ], m_under))
    if cfg.get("open_front"):
        parts.append(make_box("InnerTeeFront", (0.0, 0.122, 1.155), (0.112, 0.042, 0.49), m_under, bevel=0.012))
        # Left & right open shirt lapels / plackets
        for sx in (-1, 1):
            parts.append(make_box(f"Lapel_{sx}", (sx * 0.076, 0.128, 1.155), (0.044, 0.032, 0.50), m_top, bevel=0.008))
        # Folded shirt collar
        parts.append(create_loft("ShirtCollar", [
            ellipse_ring(Vector((0.0, -0.006, 1.428)), 0.104, 0.092, 16),
            ellipse_ring(Vector((0.0, -0.008, 1.468)), 0.094, 0.086, 16),
        ], m_top))
    if cfg.get("hoodie_detail"):
        # Sculpted hood resting on upper back + kangaroo pocket + white drawstrings
        parts.append(make_sphere("HoodBack", (0.0, -0.098, 1.415), (0.128, 0.092, 0.088), m_top, 14, 10))
        parts.append(make_box("KangarooPocket", (0.0, 0.120, 1.005), (0.215, 0.034, 0.128), m_top, bevel=0.012))
        for sx in (-1, 1):
            parts.append(make_box(f"Drawstring_{sx}", (sx * 0.036, 0.132, 1.325), (0.007, 0.007, 0.155), m_sole, bevel=0.002))
    if cfg.get("rain_jacket"):
        # Storm collar + center zipper placket + side pocket flaps
        parts.append(create_loft("StormCollar", [
            ellipse_ring(Vector((0.0, -0.004, 1.425)), 0.105, 0.095, 16),
            ellipse_ring(Vector((0.0, -0.004, 1.488)), 0.096, 0.088, 16),
        ], m_top))
        parts.append(make_box("ZipPlacket", (0.0, 0.136, 1.150), (0.028, 0.018, 0.54), m_under, bevel=0.004))
        for sx in (-1, 1):
            parts.append(make_box(f"PocketFlap_{sx}", (sx * 0.118, 0.104, 0.995), (0.082, 0.024, 0.056), m_top, rot=(0.0, 0.0, -sx * 0.25), bevel=0.006))

    # Waistband & leather belt with metallic buckle
    parts.append(create_loft("BeltStrap", [
        ellipse_ring(Vector((0.0, 0.002, 0.870)), 0.175, 0.121, 18),
        ellipse_ring(Vector((0.0, 0.002, 0.904)), 0.173, 0.119, 18),
    ], m_belt))
    parts.append(make_box("BeltBuckle", (0.0, 0.123, 0.887), (0.044, 0.014, 0.036), m_metal, bevel=0.003))

    # 4. Arms + Articulated Hands (palm + thumb + fingers)
    for sx, side in ((-1, "L"), (1, "R")):
        # Sleeves (short rolled or full length)
        arm_rings = [
            ellipse_ring(Vector((sx * 0.200, -0.005, 1.380)), 0.068, 0.064, 14),
            ellipse_ring(Vector((sx * 0.258, -0.012, 1.250)), 0.058, 0.056, 14),
            ellipse_ring(Vector((sx * 0.305, -0.018, 1.135)), 0.052, 0.050, 14),
            ellipse_ring(Vector((sx * 0.344,  0.000, 1.015)), 0.048, 0.046, 14),
            ellipse_ring(Vector((sx * 0.372,  0.016, 0.915)), 0.042, 0.040, 14),
        ]
        parts.append(create_loft(f"Arm_{side}", arm_rings, m_top))
        # Smooth anatomical deltoid shoulder cap blending sleeve cleanly into torso
        parts.append(make_sphere(f"ShoulderCap_{side}", (sx * 0.188, -0.002, 1.368), (0.056, 0.064, 0.058), m_top, 14, 10))
        # Wrist cuff
        parts.append(create_loft(f"Wrist_{side}", [
            ellipse_ring(Vector((sx * 0.372, 0.016, 0.915)), 0.033, 0.030, 12),
            ellipse_ring(Vector((sx * 0.386, 0.024, 0.875)), 0.030, 0.026, 12),
        ], m_skin))
        # Sculpted palm + thumb + 4 curled fingers
        hx, hy, hz = sx * 0.398, 0.030, 0.835
        parts.append(make_box(f"Palm_{side}", (hx, hy, hz), (0.034, 0.068, 0.072), m_skin, rot=(0.0, sx * 0.22, 0.0), bevel=0.010))
        parts.append(make_box(f"Thumb_{side}", (hx - sx * 0.014, hy + 0.038, hz - 0.008), (0.018, 0.026, 0.044), m_skin, rot=(0.45, sx * 0.35, 0.0), bevel=0.006))
        for fi in range(4):
            fy = hy - 0.024 + fi * 0.016
            parts.append(make_box(f"Finger_{side}_{fi}", (hx + sx * 0.008, fy, hz - 0.052), (0.016, 0.014, 0.048), m_skin, rot=(0.0, -sx * 0.18, 0.0), bevel=0.005))

    # Optional coffee cup prop in right hand for spectator_beanie
    if cfg.get("coffee_cup"):
        m_cup = make_mat("CoffeeCup", (0.92, 0.89, 0.82, 1.0), roughness=0.65)
        m_sleeve = make_mat("CupSleeve", (0.58, 0.38, 0.22, 1.0), roughness=0.88)
        m_lid = make_mat("CupLid", (0.12, 0.12, 0.13, 1.0), roughness=0.45)
        cx, cy, cz = 0.392, 0.088, 0.835
        parts.append(create_loft("CupBody", [
            ellipse_ring(Vector((cx, cy, cz - 0.055)), 0.028, 0.028, 12),
            ellipse_ring(Vector((cx, cy, cz + 0.055)), 0.038, 0.038, 12),
        ], m_cup))
        parts.append(create_loft("CupSleeve", [
            ellipse_ring(Vector((cx, cy, cz - 0.022)), 0.034, 0.034, 12),
            ellipse_ring(Vector((cx, cy, cz + 0.024)), 0.038, 0.038, 12),
        ], m_sleeve))
        parts.append(create_loft("CupLid", [
            ellipse_ring(Vector((cx, cy, cz + 0.054)), 0.041, 0.041, 12),
            ellipse_ring(Vector((cx, cy, cz + 0.068)), 0.039, 0.039, 12),
        ], m_lid))

    # 5. Pelvis + Contoured Denim/Cargo Legs + Detailed Low-Top Skate Sneakers
    pelvis_rings = [
        ellipse_ring(Vector((0.0, 0.000, 0.770)), 0.168, 0.114, 18),
        ellipse_ring(Vector((0.0, 0.000, 0.882)), 0.172, 0.118, 18),
    ]
    parts.append(create_loft("PelvisPants", pelvis_rings, m_pants))
    for sx, side in ((-1, "L"), (1, "R")):
        lx = sx * 0.106
        leg_rings = [
            ellipse_ring(Vector((lx,  0.000, 0.865)), 0.094, 0.096, 16),
            ellipse_ring(Vector((lx,  0.002, 0.675)), 0.082, 0.084, 16),
            ellipse_ring(Vector((lx,  0.004, 0.490)), 0.070, 0.072, 16),  # knee
            ellipse_ring(Vector((lx, -0.006, 0.300)), 0.066, 0.068, 16),  # calf
            ellipse_ring(Vector((lx, -0.002, 0.115)), 0.060, 0.062, 16),  # cuffed hem
        ]
        parts.append(create_loft(f"Leg_{side}", leg_rings, m_pants))
        # Turned-up denim/pant cuff
        parts.append(create_loft(f"PantCuff_{side}", [
            ellipse_ring(Vector((lx, -0.002, 0.100)), 0.064, 0.066, 14),
            ellipse_ring(Vector((lx, -0.002, 0.132)), 0.063, 0.065, 14),
        ], m_pants))
        # Detailed skate sneaker: rubber foxing sole + upper + toe cap + laces
        parts.append(make_box(f"ShoeSole_{side}", (lx, 0.058, 0.015), (0.096, 0.242, 0.030), m_sole, bevel=0.008))
        parts.append(make_box(f"ShoeUpper_{side}", (lx, 0.048, 0.058), (0.090, 0.214, 0.068), m_shoe, bevel=0.018))
        parts.append(make_sphere(f"ShoeToe_{side}", (lx, 0.148, 0.042), (0.044, 0.036, 0.026), m_sole, 10, 8))
        for li in range(3):
            parts.append(make_box(f"Lace_{side}_{li}", (lx, 0.072 + li * 0.022, 0.092 - li * 0.006), (0.048, 0.008, 0.006), m_sole, bevel=0.002))

    # Join all body parts into single clean skinned mesh
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    char_obj = bpy.context.active_object
    char_obj.name = cfg["mesh_name"]

    # 6. Exact 23-bone Unreal-named rig (Codet mocap-compatible)
    arm_data = bpy.data.armatures.new("Armature")
    arm_obj = bpy.data.objects.new("Armature", arm_data)
    bpy.context.collection.objects.link(arm_obj)
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")

    bone_defs = [
        ("Root",        None,          (0.0, 0.0, 0.0),      (0.0, 0.0, 0.15)),
        ("pelvis",      "Root",        (0.0, 0.0, 0.90),     (0.0, 0.0, 1.02)),
        ("spine_01",    "pelvis",      (0.0, 0.0, 1.02),     (0.0, 0.0, 1.15)),
        ("spine_02",    "spine_01",    (0.0, 0.0, 1.15),     (0.0, 0.0, 1.29)),
        ("spine_03",    "spine_02",    (0.0, 0.0, 1.29),     (0.0, 0.0, 1.43)),
        ("neck_01",     "spine_03",    (0.0, 0.0, 1.43),     (0.0, 0.0, 1.52)),
        ("head",        "neck_01",     (0.0, 0.0, 1.52),     (0.0, 0.0, 1.75)),
        ("clavicle_l",  "spine_03",    (-0.04, 0.0, 1.38),   (-0.198, -0.005, 1.385)),
        ("upperarm_l",  "clavicle_l",  (-0.198, -0.005, 1.385), (-0.305, -0.018, 1.135)),
        ("lowerarm_l",  "upperarm_l",  (-0.305, -0.018, 1.135), (-0.375,  0.018, 0.905)),
        ("hand_l",      "lowerarm_l",  (-0.375,  0.018, 0.905), (-0.415,  0.036, 0.790)),
        ("clavicle_r",  "spine_03",    (0.04, 0.0, 1.38),    (0.198, -0.005, 1.385)),
        ("upperarm_r",  "clavicle_r",  (0.198, -0.005, 1.385), (0.305, -0.018, 1.135)),
        ("lowerarm_r",  "upperarm_r",  (0.305, -0.018, 1.135), (0.375,  0.018, 0.905)),
        ("hand_r",      "lowerarm_r",  (0.375,  0.018, 0.905), (0.415,  0.036, 0.790)),
        ("thigh_l",     "pelvis",      (-0.106, 0.0, 0.88),  (-0.106, 0.000, 0.49)),
        ("calf_l",      "thigh_l",     (-0.106, 0.000, 0.49),(-0.106, -0.002, 0.095)),
        ("foot_l",      "calf_l",      (-0.106, -0.002, 0.095), (-0.106, 0.115, 0.025)),
        ("ball_l",      "foot_l",      (-0.106, 0.115, 0.025),  (-0.106, 0.185, 0.020)),
        ("thigh_r",     "pelvis",      (0.106, 0.0, 0.88),   (0.106, 0.000, 0.49)),
        ("calf_r",      "thigh_r",     (0.106, 0.000, 0.49), (0.106, -0.002, 0.095)),
        ("foot_r",      "calf_r",      (0.106, -0.002, 0.095), (0.106, 0.115, 0.025)),
        ("ball_r",      "foot_r",      (0.106, 0.115, 0.025),  (0.106, 0.185, 0.020)),
    ]
    ebones = {}; bone_segs = {}
    for bname, parent, hpos, tpos in bone_defs:
        eb = arm_data.edit_bones.new(bname)
        eb.head = Vector(hpos); eb.tail = Vector(tpos)
        if any(bname.startswith(k) for k in ("thigh_", "calf_", "upperarm_", "lowerarm_", "hand_")):
            eb.align_roll(Vector((0.0, 1.0, 0.0)))
        elif any(bname.startswith(k) for k in ("pelvis", "spine_", "neck_", "head")):
            eb.align_roll(Vector((0.0, -1.0, 0.0)))
        else:
            eb.roll = 0.0
        if parent: eb.parent = ebones[parent]
        ebones[bname] = eb
        if bname != "Root": bone_segs[bname] = (Vector(hpos), Vector(tpos))
    bpy.ops.object.mode_set(mode="OBJECT")

    char_obj.parent = arm_obj
    arm_mod = char_obj.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = arm_obj
    vgroups = {bname: char_obj.vertex_groups.new(name=bname) for bname, _, _, _ in bone_defs}

    def pt_seg(p, a, b):
        ab = b - a; l2 = ab.length_squared
        if l2 < 1e-8: return (p - a).length
        t = max(0.0, min(1.0, (p - a).dot(ab) / l2))
        return (p - (a + ab * t)).length

    for v in char_obj.data.vertices:
        p = v.co; x, y, z = p.x, p.y, p.z
        w = {}
        if z > 1.505:
            wh = min(1.0, max(0.0, (z - 1.505) / 0.035))
            w["head"] = wh
            if wh < 1.0: w["neck_01"] = 1.0 - wh
        elif z > 1.435 and abs(x) < 0.115:
            t = (z - 1.435) / 0.070
            w["neck_01"] = t; w["spine_03"] = 1.0 - t
        elif abs(x) > 0.205 and 0.70 < z < 1.46:
            side = "r" if x > 0 else "l"
            for bn in (f"clavicle_{side}", f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}"):
                d = pt_seg(p, *bone_segs[bn])
                w[bn] = math.exp(-(d * d) / (0.082 * 0.082))
            if abs(x) < 0.245 and z > 1.30:
                w["spine_03"] = 0.35 * (0.245 - abs(x)) / 0.04
        elif z < 0.875:
            side = "r" if x >= 0 else "l"
            if z < 0.115:
                wb = min(1.0, max(0.0, (y - 0.10) / 0.06))
                w[f"ball_{side}"] = wb; w[f"foot_{side}"] = 1.0 - wb
            else:
                for bn in (f"thigh_{side}", f"calf_{side}", f"foot_{side}"):
                    d = pt_seg(p, *bone_segs[bn])
                    w[bn] = math.exp(-(d * d) / (0.095 * 0.095))
                if z > 0.78:
                    w["pelvis"] = 0.55 * (z - 0.78) / 0.095
        else:
            for bn in ("pelvis", "spine_01", "spine_02", "spine_03"):
                d = pt_seg(p, *bone_segs[bn])
                w[bn] = math.exp(-(d * d) / (0.115 * 0.115))
        tot = sum(w.values())
        if tot > 1e-8:
            for bn, val in w.items():
                if val / tot > 0.005:
                    vgroups[bn].add([v.index], val / tot, "REPLACE")

    # 7. Bake natural, relaxed hip-shifted Idle_Hangout loop (120 frames @ 60 fps)
    bpy.context.scene.render.fps = 60
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 120
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="POSE")
    for pb in arm_obj.pose.bones:
        pb.rotation_mode = "XYZ"
    act = bpy.data.actions.new("Idle_Hangout")
    arm_obj.animation_data_create()
    arm_obj.animation_data.action = act
    pc = cfg["pose"]
    for f in range(1, 121, 6):
        ph = 2.0 * math.pi * (f - 1) / 120.0
        breath = math.sin(ph)
        sway = math.sin(ph * 0.5)
        pb = arm_obj.pose.bones
        pb["pelvis"].rotation_euler     = Euler((0.0, 0.0, pc.get("hip_yaw", 0.0) + 0.015 * sway), "XYZ")
        pb["spine_01"].rotation_euler   = Euler((pc["lean"] + 0.015 * breath, 0.0, 0.02 * sway), "XYZ")
        pb["spine_02"].rotation_euler   = Euler((0.015 * breath, 0.0, 0.0), "XYZ")
        pb["head"].rotation_euler       = Euler((pc["head_pitch"] + 0.02 * breath, pc["head_yaw"] + 0.09 * math.sin(ph), 0.0), "XYZ")
        pb["upperarm_l"].rotation_euler = Euler((pc["arm_l_x"], 0.0, pc["arm_l_z"] + 0.02 * breath), "XYZ")
        pb["lowerarm_l"].rotation_euler = Euler((pc["elb_l_x"], 0.0, 0.0), "XYZ")
        pb["upperarm_r"].rotation_euler = Euler((pc["arm_r_x"], 0.0, pc["arm_r_z"] - 0.02 * breath), "XYZ")
        pb["lowerarm_r"].rotation_euler = Euler((pc["elb_r_x"], 0.0, 0.0), "XYZ")
        pb["thigh_l"].rotation_euler    = Euler((pc.get("knee_l", 0.0), 0.0, 0.03), "XYZ")
        pb["calf_l"].rotation_euler     = Euler((-pc.get("knee_l", 0.0) * 1.4, 0.0, 0.0), "XYZ")
        pb["thigh_r"].rotation_euler    = Euler((pc.get("knee_r", 0.0), 0.0, -0.03), "XYZ")
        pb["calf_r"].rotation_euler     = Euler((-pc.get("knee_r", 0.0) * 1.4, 0.0, 0.0), "XYZ")
        for bn in ("pelvis", "spine_01", "spine_02", "head", "upperarm_l", "lowerarm_l", "upperarm_r", "lowerarm_r", "thigh_l", "calf_l", "thigh_r", "calf_r"):
            pb[bn].keyframe_insert(data_path="rotation_euler", frame=f)
    bpy.ops.object.mode_set(mode="OBJECT")

    out_path = os.path.join(OUT_DIR, cfg["filename"])
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=False,
        export_apply=False, export_texcoords=True, export_normals=True,
        export_materials="EXPORT", export_skins=True, export_animations=True,
        export_frame_range=True, export_force_sampling=True,
    )
    tris = sum(len(p.vertices) - 2 for p in char_obj.data.polygons)
    print(f"Exported {cfg['filename']} ({tris} tris, 23 bones)")

NPCS = [
    {
        "filename": "npc_skater_flannel.glb",
        "mesh_name": "NpcSkaterFlannelMesh",
        "skin": (0.83, 0.61, 0.47, 1.0), "hair": (0.14, 0.09, 0.06, 1.0), "iris": (0.24, 0.38, 0.28, 1.0),
        "top":  (0.68, 0.14, 0.16, 1.0), "top_tex": "flannel_red_plaid_albedo.png", "top_nrm": "flannel_red_plaid_normal.png", "top_uv": 2.4,
        "under": (0.91, 0.88, 0.82, 1.0),
        "pants": (0.16, 0.22, 0.34, 1.0), "pants_tex": "denim_indigo_albedo.png", "pants_nrm": "denim_indigo_normal.png",
        "shoe": (0.10, 0.11, 0.13, 1.0), "sole": (0.90, 0.88, 0.84, 1.0),
        "hat":  (0.14, 0.15, 0.17, 1.0), "headgear": "beanie", "open_front": True,
        "pose": {"hip_yaw": 0.06, "lean": 0.04, "head_pitch": -0.04, "head_yaw": 0.16, "arm_l_x": 0.14, "arm_l_z": -0.30, "elb_l_x": 0.42, "arm_r_x": 0.10, "arm_r_z": 0.30, "elb_r_x": 0.34, "knee_l": 0.06, "knee_r": 0.02},
    },
    {
        "filename": "npc_skater_hoodie.glb",
        "mesh_name": "NpcSkaterHoodieMesh",
        "skin": (0.58, 0.39, 0.28, 1.0), "hair": (0.07, 0.06, 0.05, 1.0), "iris": (0.20, 0.14, 0.10, 1.0),
        "top":  (0.11, 0.30, 0.21, 1.0), "under": (0.11, 0.30, 0.21, 1.0),
        "pants": (0.17, 0.19, 0.22, 1.0),
        "shoe": (0.68, 0.18, 0.16, 1.0), "sole": (0.92, 0.90, 0.86, 1.0),
        "hat":  (0.14, 0.22, 0.34, 1.0), "headgear": "cap", "hoodie_detail": True,
        "pose": {"hip_yaw": -0.06, "lean": 0.05, "head_pitch": 0.02, "head_yaw": -0.18, "arm_l_x": 0.24, "arm_l_z": -0.28, "elb_l_x": 0.62, "arm_r_x": 0.24, "arm_r_z": 0.28, "elb_r_x": 0.62, "knee_l": 0.02, "knee_r": 0.07},
    },
    {
        "filename": "npc_spectator_rainjacket.glb",
        "mesh_name": "NpcSpectatorRainjacketMesh",
        "skin": (0.86, 0.68, 0.56, 1.0), "hair": (0.34, 0.20, 0.10, 1.0), "iris": (0.22, 0.34, 0.48, 1.0),
        "top":  (0.84, 0.58, 0.12, 1.0), "top_rough": 0.42, "under": (0.15, 0.21, 0.30, 1.0),
        "pants": (0.14, 0.18, 0.26, 1.0), "pants_tex": "denim_indigo_albedo.png", "pants_nrm": "denim_indigo_normal.png",
        "shoe": (0.34, 0.20, 0.12, 1.0), "sole": (0.16, 0.14, 0.12, 1.0),
        "hat":  (0.84, 0.58, 0.12, 1.0), "headgear": "wavy_hair", "rain_jacket": True,
        "pose": {"hip_yaw": 0.05, "lean": 0.02, "head_pitch": -0.02, "head_yaw": 0.12, "arm_l_x": 0.08, "arm_l_z": -0.32, "elb_l_x": 0.28, "arm_r_x": 0.18, "arm_r_z": 0.30, "elb_r_x": 0.48, "knee_l": 0.05, "knee_r": 0.01},
    },
    {
        "filename": "npc_spectator_beanie.glb",
        "mesh_name": "NpcSpectatorBeanieMesh",
        "skin": (0.76, 0.55, 0.42, 1.0), "hair": (0.12, 0.09, 0.07, 1.0), "iris": (0.28, 0.20, 0.14, 1.0),
        "top":  (0.18, 0.30, 0.46, 1.0), "under": (0.88, 0.84, 0.76, 1.0),
        "pants": (0.20, 0.21, 0.22, 1.0),
        "shoe": (0.48, 0.34, 0.20, 1.0), "sole": (0.86, 0.84, 0.78, 1.0),
        "hat":  (0.72, 0.28, 0.14, 1.0), "headgear": "beanie", "open_front": True, "coffee_cup": True,
        "pose": {"hip_yaw": -0.05, "lean": 0.03, "head_pitch": 0.00, "head_yaw": -0.14, "arm_l_x": 0.10, "arm_l_z": -0.32, "elb_l_x": 0.30, "arm_r_x": 0.36, "arm_r_z": 0.22, "elb_r_x": 0.82, "knee_l": 0.01, "knee_r": 0.05},
    },
]

if __name__ == "__main__":
    for cfg in NPCS:
        build_npc(cfg)
    print("ALL_NPCS_OK")