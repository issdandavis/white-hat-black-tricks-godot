#!/usr/bin/env python3
import os, math, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler

TEX = "/workspace/day-at-the-skatepark/assets/textures"
OUT_PROPS = "/workspace/day-at-the-skatepark/assets/props"
OUT_FOL   = "/workspace/day-at-the-skatepark/assets/foliage"
os.makedirs(OUT_PROPS, exist_ok=True)
os.makedirs(OUT_FOL, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export_glb(filepath):
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        use_selection=False,
        export_apply=True,
        export_texcoords=True,
        export_normals=True,
        export_materials='EXPORT',
        export_image_format='AUTO',
    )
    tris = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"Exported {os.path.basename(filepath)} ({tris} tris)")

def make_pbr_mat(name, base_color=(0.5,0.5,0.5,1), metallic=0.0, roughness=0.7,
                 albedo_path=None, normal_path=None, rough_path=None,
                 emission_color=None, emission_strength=0.0, uv_scale=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission_color is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission_color
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    if albedo_path and os.path.exists(albedo_path):
        img = bpy.data.images.load(albedo_path, check_existing=True)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if rough_path and os.path.exists(rough_path):
        img = bpy.data.images.load(rough_path, check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Roughness"])
    if normal_path and os.path.exists(normal_path):
        img = bpy.data.images.load(normal_path, check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 0.85
        nt.links.new(tex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def add_box(name, size, loc, rot=(0,0,0), mat=None, bevel=0.0):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    # Box project UVs
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv_layer].uv = (co.x * 0.5 + 0.5, co.y * 0.5 + 0.5)
            elif ax >= ay:
                loop[uv_layer].uv = (co.y * 0.5 + 0.5, co.z * 0.5 + 0.5)
            else:
                loop[uv_layer].uv = (co.x * 0.5 + 0.5, co.z * 0.5 + 0.5)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    return obj

def add_cyl(name, r1, r2, depth, segs, loc, rot=(0,0,0), mat=None):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            ang = math.atan2(co.y, co.x) / (2.0 * math.pi) + 0.5
            loop[uv_layer].uv = (ang, co.z / max(depth, 0.01) + 0.5)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if mat:
        obj.data.materials.append(mat)
    return obj

def add_uv_quad(name, width, height, loc, facing_minus_y=True, mat=None):
    """Vertical quad with upright UVs (0..1 left-to-right, 0..1 bottom-to-top)."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    hw, hh = width * 0.5, height * 0.5
    if facing_minus_y:
        # Facing -Y in Blender => +Z in Godot
        v0 = bm.verts.new((-hw, 0, -hh))
        v1 = bm.verts.new(( hw, 0, -hh))
        v2 = bm.verts.new(( hw, 0,  hh))
        v3 = bm.verts.new((-hw, 0,  hh))
    else:
        # Facing +Y in Blender => -Z in Godot
        v0 = bm.verts.new(( hw, 0, -hh))
        v1 = bm.verts.new((-hw, 0, -hh))
        v2 = bm.verts.new((-hw, 0,  hh))
        v3 = bm.verts.new(( hw, 0,  hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.verify()
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    if mat:
        obj.data.materials.append(mat)
    return obj

# ==============================================================================
# 1. GRIND RAIL FLAT (along Blender Y, length 4.6m, height 0.48m)
# ==============================================================================
reset()
m_steel = make_pbr_mat("GalvSteel", (0.72,0.74,0.76,1), metallic=0.88, roughness=0.32,
                       albedo_path=f"{TEX}/steel_albedo.png", normal_path=f"{TEX}/steel_normal.png", rough_path=f"{TEX}/steel_roughness.png", uv_scale=2.0)
m_dark_steel = make_pbr_mat("DarkSteel", (0.20,0.22,0.24,1), metallic=0.82, roughness=0.48)
add_box("TopBar", (0.065, 4.6, 0.045), (0, 0, 0.46), mat=m_steel, bevel=0.008)
for py in [-1.95, 0.0, 1.95]:
    add_box(f"Post_{py}", (0.05, 0.05, 0.44), (0, py, 0.22), mat=m_dark_steel, bevel=0.004)
    add_box(f"Baseplate_{py}", (0.28, 0.16, 0.016), (0, py, 0.008), mat=m_dark_steel, bevel=0.002)
    for bx in [-0.10, 0.10]:
        for by in [-0.045, 0.045]:
            add_cyl(f"Bolt_{py}_{bx}_{by}", 0.009, 0.009, 0.018, 6, (bx, py+by, 0.02), mat=m_steel)
export_glb(f"{OUT_PROPS}/grind_rail_flat.glb")

# ==============================================================================
# 2. GRIND RAIL KINKED (down-rail along Blender -Y => Godot +Z)
# ==============================================================================
reset()
m_steel = make_pbr_mat("GalvSteel", (0.72,0.74,0.76,1), metallic=0.88, roughness=0.30,
                       albedo_path=f"{TEX}/steel_albedo.png", normal_path=f"{TEX}/steel_normal.png", rough_path=f"{TEX}/steel_roughness.png", uv_scale=2.0)
m_dark_steel = make_pbr_mat("DarkSteel", (0.20,0.22,0.24,1), metallic=0.82, roughness=0.48)
# Segment 1: top flat y in [1.4, 2.4] at z=1.30
add_cyl("RailTop", 0.030, 0.030, 1.05, 14, (0, 1.9, 1.30), rot=(math.pi/2, 0, 0), mat=m_steel)
# Segment 2: sloped from (0, 1.4, 1.30) to (0, -1.4, 0.46)
dy, dz = -2.8, -0.84
slope_len = math.hypot(dy, dz)
slope_ang = math.atan2(dz, -dy) # pitch
add_cyl("RailSlope", 0.030, 0.030, slope_len + 0.04, 14, (0, 0.0, 0.88), rot=(math.pi/2 + slope_ang, 0, 0), mat=m_steel)
# Segment 3: bottom flat y in [-2.3, -1.4] at z=0.46
add_cyl("RailBottom", 0.030, 0.030, 0.94, 14, (0, -1.85, 0.46), rot=(math.pi/2, 0, 0), mat=m_steel)
# Posts
for py, pz in [(2.25, 1.30), (1.35, 1.30), (0.0, 0.88), (-1.40, 0.46), (-2.20, 0.46)]:
    add_cyl(f"Post_{py}", 0.025, 0.025, pz, 12, (0, py, pz*0.5), mat=m_dark_steel)
    add_box(f"Plate_{py}", (0.22, 0.16, 0.016), (0, py, 0.008), mat=m_dark_steel)
export_glb(f"{OUT_PROPS}/grind_rail_kinked.glb")

# ==============================================================================
# 3. PNW CEDAR & CAST-IRON PARK BENCH (2.2m wide, seat height 0.46m)
# ==============================================================================
reset()
m_cedar = make_pbr_mat("CedarPlank", (0.55,0.36,0.22,1), roughness=0.72,
                       albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", rough_path=f"{TEX}/cedar_roughness.png", uv_scale=1.5)
m_iron  = make_pbr_mat("CastIron", (0.12,0.13,0.15,1), metallic=0.80, roughness=0.52)
m_coping = make_pbr_mat("BenchCoping", (0.76,0.78,0.80,1), metallic=0.92, roughness=0.22,
                        albedo_path=f"{TEX}/steel_albedo.png", rough_path=f"{TEX}/steel_roughness.png")
# Seat slats (4 planks)
for i, sy in enumerate([-0.19, -0.06, 0.07, 0.20]):
    add_box(f"SeatSlat_{i}", (2.2, 0.105, 0.042), (0, sy, 0.45), mat=m_cedar, bevel=0.005)
# Steel grind coping along front edge (-Y)
add_box("FrontCoping", (2.22, 0.036, 0.036), (0, -0.255, 0.462), mat=m_coping, bevel=0.006)
# Backrest slats (3 planks, slightly reclined)
for i, (sy, sz) in enumerate([(0.30, 0.66), (0.34, 0.78), (0.38, 0.90)]):
    add_box(f"BackSlat_{i}", (2.2, 0.04, 0.10), (0, sy, sz), rot=(math.radians(-18), 0, 0), mat=m_cedar, bevel=0.005)
# 3 cast-iron leg frames
for lx in [-0.88, 0.0, 0.88]:
    add_box(f"LegFront_{lx}", (0.06, 0.06, 0.44), (lx, -0.18, 0.22), mat=m_iron, bevel=0.005)
    add_box(f"LegBack_{lx}",  (0.06, 0.06, 0.44), (lx,  0.22, 0.22), mat=m_iron, bevel=0.005)
    add_box(f"LegCross_{lx}", (0.05, 0.48, 0.05), (lx,  0.02, 0.41), mat=m_iron, bevel=0.004)
    add_box(f"LegFoot_{lx}",  (0.10, 0.54, 0.024), (lx, 0.02, 0.012), mat=m_iron, bevel=0.003)
    add_box(f"BackPost_{lx}", (0.045, 0.045, 0.54), (lx, 0.30, 0.68), rot=(math.radians(-18), 0, 0), mat=m_iron, bevel=0.004)
export_glb(f"{OUT_PROPS}/park_bench_cedar.glb")

# ==============================================================================
# 4. HARBOR END WELCOME SIGN & COMMUNITY FLYER KIOSK
# ==============================================================================
reset()
m_cedar = make_pbr_mat("KioskCedar", (0.48,0.31,0.19,1), roughness=0.76,
                       albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", rough_path=f"{TEX}/cedar_roughness.png", uv_scale=1.2)
m_roof  = make_pbr_mat("ShingleRoof", (0.20,0.23,0.24,1), roughness=0.84,
                       albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", uv_scale=2.5)
m_conc  = make_pbr_mat("FootingConc", (0.50,0.50,0.48,1), roughness=0.88,
                       albedo_path=f"{TEX}/concrete_albedo.png", normal_path=f"{TEX}/concrete_normal.png")
m_iron  = make_pbr_mat("KioskIron", (0.14,0.15,0.16,1), metallic=0.82, roughness=0.45)
m_sign  = make_pbr_mat("HarborSignFace", (1,1,1,1), roughness=0.52, albedo_path=f"{TEX}/harbor_sign_face.png")
m_flyer = make_pbr_mat("FlyerBoardFace", (1,1,1,1), roughness=0.78, albedo_path=f"{TEX}/flyer_board_face.png")
m_bulb  = make_pbr_mat("KioskLanternBulbMat", (1.0, 0.90, 0.72, 1.0), roughness=0.2,
                       emission_color=(1.0, 0.80, 0.45, 1.0), emission_strength=0.0)

# Two heavy cedar posts + concrete footings
for px in [-1.32, 1.32]:
    add_box(f"Footing_{px}", (0.34, 0.34, 0.24), (px, 0, 0.12), mat=m_conc, bevel=0.015)
    add_box(f"Post_{px}", (0.18, 0.18, 3.05), (px, 0, 1.62), mat=m_cedar, bevel=0.01)
    # Knee braces
    add_box(f"Brace_{px}", (0.10, 0.10, 0.52), (px - math.copysign(0.22, px), 0, 2.75),
            rot=(0, math.copysign(math.radians(42), px), 0), mat=m_cedar)

# Header & footer beams
add_box("TopBeam", (3.20, 0.20, 0.18), (0, 0, 3.08), mat=m_cedar, bevel=0.01)
add_box("MidBeam", (2.68, 0.14, 0.12), (0, 0, 1.98), mat=m_cedar, bevel=0.008)
add_box("LowBeam", (2.68, 0.14, 0.12), (0, 0, 0.68), mat=m_cedar, bevel=0.008)

# Gable shingle roof
add_box("RoofFront", (3.55, 0.85, 0.10), (0, -0.34, 3.34), rot=(math.radians(28), 0, 0), mat=m_roof, bevel=0.008)
add_box("RoofBack",  (3.55, 0.85, 0.10), (0,  0.34, 3.34), rot=(math.radians(-28), 0, 0), mat=m_roof, bevel=0.008)
add_box("RidgeCap",  (3.58, 0.16, 0.10), (0,  0.0,  3.56), mat=m_cedar, bevel=0.008)

# Upper Welcome Sign backing + front/back UV quads
add_box("SignBacking", (2.46, 0.08, 0.96), (0, 0, 2.52), mat=m_cedar, bevel=0.008)
add_uv_quad("SignFront", 2.38, 0.90, (0, -0.044, 2.52), facing_minus_y=True,  mat=m_sign)
add_uv_quad("SignBack",  2.38, 0.90, (0,  0.044, 2.52), facing_minus_y=False, mat=m_sign)

# Lower Community Cork Flyer Board backing + front/back UV quads
add_box("FlyerBacking", (2.36, 0.10, 1.24), (0, 0, 1.33), mat=m_cedar, bevel=0.01)
add_uv_quad("FlyerFront", 2.22, 1.14, (0, -0.054, 1.33), facing_minus_y=True,  mat=m_flyer)
add_uv_quad("FlyerBack",  2.22, 1.14, (0,  0.054, 1.33), facing_minus_y=False, mat=m_flyer)

# Hanging canopy lantern under front eave
add_cyl("LanternBracket", 0.02, 0.02, 0.42, 8, (0, -0.32, 3.05), rot=(math.pi/2, 0, 0), mat=m_iron)
add_cyl("LanternHood", 0.16, 0.05, 0.10, 8, (0, -0.50, 2.98), mat=m_iron)
add_cyl("KioskLanternBulb", 0.075, 0.06, 0.14, 10, (0, -0.50, 2.88), mat=m_bulb)

export_glb(f"{OUT_PROPS}/harbor_end_sign_kiosk.glb")

# ==============================================================================
# 5. COASTAL HARBOR END STREETLAMP (5.2m tall, cast iron + emissive lantern)
# ==============================================================================
reset()
m_iron = make_pbr_mat("LampIron", (0.11,0.13,0.14,1), metallic=0.84, roughness=0.42)
m_bulb = make_pbr_mat("LampBulbMat", (1.0, 0.90, 0.75, 1.0), roughness=0.18,
                      emission_color=(1.0, 0.78, 0.42, 1.0), emission_strength=0.0)
# Stepped octagonal base
add_cyl("BasePlinth", 0.24, 0.20, 0.30, 8, (0, 0, 0.15), mat=m_iron)
add_cyl("BaseBell",   0.18, 0.11, 0.65, 8, (0, 0, 0.62), mat=m_iron)
# Tapered main column
add_cyl("Column", 0.085, 0.055, 4.10, 12, (0, 0, 2.95), mat=m_iron)
add_cyl("Collar", 0.095, 0.085, 0.12, 12, (0, 0, 4.95), mat=m_iron)
# Gooseneck arm reaching out along -Y (Godot +Z)
add_cyl("ArmRise", 0.036, 0.032, 0.55, 10, (0, -0.20, 5.15), rot=(math.radians(48), 0, 0), mat=m_iron)
add_cyl("ArmOut",  0.032, 0.028, 0.65, 10, (0, -0.68, 5.28), rot=(math.radians(96), 0, 0), mat=m_iron)
# Lantern housing + bulb
add_cyl("LanternCap", 0.24, 0.07, 0.16, 8, (0, -0.96, 5.16), mat=m_iron)
add_cyl("LampBulb",   0.11, 0.14, 0.26, 8, (0, -0.96, 4.96), mat=m_bulb)
add_cyl("LanternRim", 0.13, 0.12, 0.04, 8, (0, -0.96, 4.82), mat=m_iron)
export_glb(f"{OUT_PROPS}/coastal_streetlamp.glb")

# ==============================================================================
# 6. TIMBER SEAWALL & PILING SECTION (4.0m wide along X)
# ==============================================================================
reset()
m_cedar = make_pbr_mat("SeawallCedar", (0.38,0.28,0.20,1), roughness=0.84,
                       albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", rough_path=f"{TEX}/cedar_roughness.png", uv_scale=1.5)
m_iron  = make_pbr_mat("SeawallIron", (0.18,0.16,0.15,1), metallic=0.75, roughness=0.62)
# Heavy low timber seawall bulkhead
add_box("Bulkhead", (4.0, 0.32, 0.72), (0, 0, 0.36), mat=m_cedar, bevel=0.015)
add_box("CapBeam",  (4.02, 0.38, 0.12), (0, 0, 0.76), mat=m_cedar, bevel=0.01)
# Vertical weathered cedar pilings
for px in [-1.8, -0.6, 0.6, 1.8]:
    h = 1.25 if abs(px) > 1.0 else 1.08
    add_cyl(f"Piling_{px}", 0.14, 0.13, h, 10, (px, -0.06, h*0.5), mat=m_cedar)
    add_cyl(f"IronBand_{px}", 0.144, 0.144, 0.05, 10, (px, -0.06, h - 0.16), mat=m_iron)
# Guard rail between pilings
add_box("GuardRail", (3.8, 0.08, 0.10), (0, -0.06, 1.02), mat=m_cedar, bevel=0.008)
export_glb(f"{OUT_PROPS}/timber_seawall_section.glb")

# ==============================================================================
# 7. PNW DOUGLAS FIR / SITKA SPRUCE (~11m tall, multi-tier sculpted)
# ==============================================================================
reset()
m_bark = make_pbr_mat("FirBark", (0.28,0.19,0.13,1), roughness=0.90,
                      albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", uv_scale=2.0)
m_needle_dark = make_pbr_mat("FirNeedlesDark", (0.11,0.22,0.13,1), roughness=0.78)
m_needle_mid  = make_pbr_mat("FirNeedlesMid",  (0.15,0.29,0.16,1), roughness=0.74)

add_cyl("Trunk", 0.36, 0.08, 9.8, 8, (0, 0, 4.9), mat=m_bark)

def add_fir_tier(name, z_base, r_bottom, height, segs, mat, seed):
    rng = random.Random(seed)
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=r_bottom, radius2=0.06, depth=height)
    for v in bm.verts:
        if v.co.z < 0:
            ang = math.atan2(v.co.y, v.co.x)
            jagged = 0.78 + 0.34 * (0.5 + 0.5 * math.sin(ang * 5.0 + seed)) + rng.uniform(-0.08, 0.08)
            v.co.x *= jagged
            v.co.y *= jagged
            v.co.z -= rng.uniform(0.05, 0.35)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0, 0, z_base + height * 0.5)
    obj.data.materials.append(mat)

tiers = [
    (2.1, 2.85, 2.6, 12, m_needle_dark, 11),
    (3.7, 2.45, 2.5, 12, m_needle_mid,  22),
    (5.2, 2.05, 2.4, 11, m_needle_dark, 33),
    (6.7, 1.60, 2.2, 10, m_needle_mid,  44),
    (8.1, 1.15, 2.0,  9, m_needle_dark, 55),
    (9.4, 0.68, 1.8,  8, m_needle_mid,  66),
]
for i, t in enumerate(tiers):
    add_fir_tier(f"Tier_{i}", *t)
export_glb(f"{OUT_FOL}/douglas_fir.glb")

# ==============================================================================
# 8. PNW COASTAL BLOSSOM CHERRY / ALDER ACCENT TREE (~6.5m tall)
# ==============================================================================
reset()
m_bark = make_pbr_mat("CherryBark", (0.24,0.18,0.15,1), roughness=0.86)
m_blossom_a = make_pbr_mat("BlossomPink",  (0.92,0.68,0.75,1), roughness=0.68)
m_blossom_b = make_pbr_mat("BlossomCream", (0.96,0.84,0.88,1), roughness=0.65)
m_leaf      = make_pbr_mat("AlderLeaf",    (0.24,0.40,0.22,1), roughness=0.72)

add_cyl("MainTrunk", 0.24, 0.14, 2.8, 8, (0, 0, 1.4), rot=(0.06, -0.05, 0), mat=m_bark)
branches = [
    ((0.12, 0.08, 2.9),  (0.45, 0.35, 0.2),  1.8, 0.10, 0.04),
    ((-0.14, 0.10, 3.0), (-0.42, -0.30, 0.8), 1.9, 0.10, 0.04),
    ((0.05, -0.15, 2.8), (0.38, -0.45, 1.6),  1.7, 0.09, 0.04),
    ((-0.05, 0.02, 3.4), (0.10, 0.12, 0.0),   1.8, 0.09, 0.03),
]
for i, (loc, rot, ln, r1, r2) in enumerate(branches):
    add_cyl(f"Branch_{i}", r1, r2, ln, 7, loc, rot=rot, mat=m_bark)

def add_blossom_puff(name, loc, scale, mat, seed):
    rng = random.Random(seed)
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = 0.82 + 0.32 * rng.random()
        v.co.x *= scale[0] * n
        v.co.y *= scale[1] * n
        v.co.z *= scale[2] * n
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.data.materials.append(mat)

puffs = [
    (( 0.0,  0.0,  5.2), (1.75, 1.65, 1.15), m_blossom_a, 1),
    (( 1.35, 0.55, 4.4), (1.35, 1.25, 0.90), m_blossom_b, 2),
    ((-1.30, 0.65, 4.5), (1.40, 1.30, 0.92), m_blossom_a, 3),
    (( 0.45,-1.25, 4.2), (1.30, 1.20, 0.85), m_blossom_b, 4),
    ((-0.85,-1.05, 4.6), (1.25, 1.20, 0.85), m_blossom_a, 5),
    (( 0.0,  0.15, 3.85),(1.45, 1.35, 0.72), m_leaf,      6),
]
for i, p in enumerate(puffs):
    add_blossom_puff(f"Canopy_{i}", *p)
export_glb(f"{OUT_FOL}/blossom_alder.glb")

# ==============================================================================
# 9. COASTAL SWORD-FERN & SALAL CLUSTER (~1.2m wide)
# ==============================================================================
reset()
m_fern  = make_pbr_mat("SwordFern",  (0.18,0.38,0.16,1), roughness=0.68)
m_salal = make_pbr_mat("SalalShrub", (0.14,0.29,0.14,1), roughness=0.62)
rng = random.Random(77)
for i in range(14):
    ang = (i / 14.0) * math.pi * 2.0 + rng.uniform(-0.18, 0.18)
    ln = rng.uniform(0.55, 0.85)
    tilt = rng.uniform(0.45, 0.95)
    mesh = bpy.data.meshes.new(f"Frond_{i}")
    bm = bmesh.new()
    # Curved tapered frond strip (4 segments)
    pts = []
    for s in range(5):
        t = s / 4.0
        r = t * ln
        z = math.sin(t * math.pi * 0.78) * 0.36 * (1.2 - tilt * 0.4) + 0.04
        w = (0.095 * math.sin(t * math.pi) + 0.015) * (1.0 - t * 0.35)
        vL = bm.verts.new((r, -w, z))
        vR = bm.verts.new((r,  w, z))
        pts.append((vL, vR))
    for s in range(4):
        bm.faces.new((pts[s][0], pts[s+1][0], pts[s+1][1], pts[s][1]))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(f"Frond_{i}", mesh)
    bpy.context.collection.objects.link(obj)
    obj.rotation_euler = (0, 0, ang)
    obj.data.materials.append(m_fern if i % 3 != 0 else m_salal)
export_glb(f"{OUT_FOL}/coastal_fern_cluster.glb")
print("ALL PROPS AND FOLIAGE EXPORTED!")
