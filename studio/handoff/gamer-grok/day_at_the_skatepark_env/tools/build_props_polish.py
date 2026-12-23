#!/usr/bin/env python3
import os, math, random
import bpy, bmesh

TEX = "/workspace/day-at-the-skatepark/assets/textures"
OUT_PROPS = "/workspace/day-at-the-skatepark/assets/props"
OUT_FOL   = "/workspace/day-at-the-skatepark/assets/foliage"

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export_glb(filepath):
    bpy.ops.export_scene.gltf(
        filepath=filepath, export_format='GLB', use_selection=False,
        export_apply=True, export_texcoords=True, export_normals=True,
        export_materials='EXPORT', export_image_format='AUTO',
    )
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')
    print(f"Exported {os.path.basename(filepath)} ({tris} tris)")

def make_pbr_mat(name, base_color=(0.5,0.5,0.5,1), metallic=0.0, roughness=0.7,
                 albedo_path=None, normal_path=None, rough_path=None, uv_scale=1.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    if albedo_path and os.path.exists(albedo_path):
        img = bpy.data.images.load(albedo_path, check_existing=True)
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if rough_path and os.path.exists(rough_path):
        img = bpy.data.images.load(rough_path, check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Roughness"])
    if normal_path and os.path.exists(normal_path):
        img = bpy.data.images.load(normal_path, check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.85
        nt.links.new(tex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def add_box(name, size, loc, rot=(0,0,0), mat=None, bevel=0.0):
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal; ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay: loop[uv_layer].uv = (co.x*0.5+0.5, co.y*0.5+0.5)
            elif ax >= ay: loop[uv_layer].uv = (co.y*0.5+0.5, co.z*0.5+0.5)
            else: loop[uv_layer].uv = (co.x*0.5+0.5, co.z*0.5+0.5)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc; obj.rotation_euler = rot
    if mat: obj.data.materials.append(mat)
    return obj

def add_cyl(name, r1, r2, depth, segs, loc, rot=(0,0,0), mat=None):
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer].uv = (math.atan2(co.y, co.x)/(2*math.pi)+0.5, co.z/max(depth,0.01)+0.5)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc; obj.rotation_euler = rot
    if mat: obj.data.materials.append(mat)
    return obj

def add_uv_quad(name, width, height, loc, facing_minus_y=True, mat=None):
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    hw, hh = width*0.5, height*0.5
    if facing_minus_y:
        v = [bm.verts.new((-hw,0,-hh)), bm.verts.new((hw,0,-hh)), bm.verts.new((hw,0,hh)), bm.verts.new((-hw,0,hh))]
    else:
        v = [bm.verts.new((hw,0,-hh)), bm.verts.new((-hw,0,-hh)), bm.verts.new((-hw,0,hh)), bm.verts.new((hw,0,hh))]
    f = bm.faces.new(v); uv = bm.loops.layers.uv.verify()
    for loop, coord in zip(f.loops, [(0,0),(1,0),(1,1),(0,1)]): loop[uv].uv = coord
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    if mat: obj.data.materials.append(mat)
    return obj

# 1. RE-EXPORT HARBOR END SIGN KIOSK (zero brace clipping on sign face, crisp margins)
reset()
m_cedar = make_pbr_mat("KioskCedar", (0.48,0.31,0.19,1), roughness=0.76,
                       albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", rough_path=f"{TEX}/cedar_roughness.png", uv_scale=1.2)
m_roof  = make_pbr_mat("ShingleRoof", (0.19,0.22,0.24,1), roughness=0.84,
                       albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", uv_scale=2.5)
m_conc  = make_pbr_mat("FootingConc", (0.50,0.50,0.48,1), roughness=0.88,
                       albedo_path=f"{TEX}/concrete_albedo.png", normal_path=f"{TEX}/concrete_normal.png")
m_iron  = make_pbr_mat("KioskIron", (0.14,0.15,0.16,1), metallic=0.82, roughness=0.45)
m_sign  = make_pbr_mat("HarborSignFace", (1,1,1,1), roughness=0.48, albedo_path=f"{TEX}/harbor_sign_face.png")
m_flyer = make_pbr_mat("FlyerBoardFace", (1,1,1,1), roughness=0.78, albedo_path=f"{TEX}/flyer_board_face.png")
m_bulb  = make_pbr_mat("KioskLanternBulbMat", (1.0, 0.90, 0.72, 1.0), roughness=0.2)

for px in [-1.36, 1.36]:
    add_box(f"Footing_{px}", (0.34, 0.34, 0.24), (px, 0, 0.12), mat=m_conc, bevel=0.015)
    add_box(f"Post_{px}", (0.18, 0.18, 3.10), (px, 0, 1.65), mat=m_cedar, bevel=0.01)
    # Outer eaves knee braces (outside the posts, so ZERO overlap with the sign!)
    add_box(f"OuterBrace_{px}", (0.09, 0.09, 0.44), (px + math.copysign(0.20, px), 0, 2.94),
            rot=(0, -math.copysign(math.radians(40), px), 0), mat=m_cedar)

add_box("TopBeam", (3.32, 0.20, 0.18), (0, 0, 3.12), mat=m_cedar, bevel=0.01)
add_box("MidBeam", (2.74, 0.14, 0.12), (0, 0, 1.98), mat=m_cedar, bevel=0.008)
add_box("LowBeam", (2.74, 0.14, 0.12), (0, 0, 0.68), mat=m_cedar, bevel=0.008)
add_box("RoofFront", (3.65, 0.88, 0.10), (0, -0.35, 3.38), rot=(math.radians(28), 0, 0), mat=m_roof, bevel=0.008)
add_box("RoofBack",  (3.65, 0.88, 0.10), (0,  0.35, 3.38), rot=(math.radians(-28), 0, 0), mat=m_roof, bevel=0.008)
add_box("RidgeCap",  (3.68, 0.16, 0.10), (0,  0.0,  3.60), mat=m_cedar, bevel=0.008)

add_box("SignBacking", (2.48, 0.08, 0.96), (0, 0, 2.52), mat=m_cedar, bevel=0.008)
add_uv_quad("SignFront", 2.40, 0.90, (0, -0.044, 2.52), facing_minus_y=True,  mat=m_sign)
add_uv_quad("SignBack",  2.40, 0.90, (0,  0.044, 2.52), facing_minus_y=False, mat=m_sign)

add_box("FlyerBacking", (2.38, 0.10, 1.24), (0, 0, 1.33), mat=m_cedar, bevel=0.01)
add_uv_quad("FlyerFront", 2.24, 1.14, (0, -0.054, 1.33), facing_minus_y=True,  mat=m_flyer)
add_uv_quad("FlyerBack",  2.24, 1.14, (0,  0.054, 1.33), facing_minus_y=False, mat=m_flyer)

add_cyl("LanternBracket", 0.02, 0.02, 0.44, 8, (0, -0.32, 3.12), rot=(math.pi/2, 0, 0), mat=m_iron)
add_cyl("LanternHood", 0.16, 0.05, 0.10, 8, (0, -0.52, 3.06), mat=m_iron)
add_cyl("KioskLanternBulb", 0.072, 0.058, 0.13, 10, (0, -0.52, 2.97), mat=m_bulb)
export_glb(f"{OUT_PROPS}/harbor_end_sign_kiosk.glb")

# 2. RE-EXPORT DOUGLAS FIR (deep rich PNW evergreen forest green, 8 organic drooping tiers)
reset()
m_bark = make_pbr_mat("FirBark", (0.20,0.13,0.09,1), roughness=0.92,
                      albedo_path=f"{TEX}/cedar_albedo.png", normal_path=f"{TEX}/cedar_normal.png", uv_scale=2.2)
m_n1 = make_pbr_mat("FirDeep", (0.042, 0.118, 0.055, 1), roughness=0.82)
m_n2 = make_pbr_mat("FirMid",  (0.064, 0.158, 0.072, 1), roughness=0.78)
m_n3 = make_pbr_mat("FirTip",  (0.088, 0.195, 0.085, 1), roughness=0.75)

add_cyl("Trunk", 0.34, 0.06, 11.2, 8, (0, 0, 5.6), mat=m_bark)
def add_fir_tier(name, z_base, r_bottom, height, segs, mat, seed):
    rng = random.Random(seed)
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=True, segments=segs, radius1=r_bottom, radius2=0.05, depth=height)
    for v in bm.verts:
        if v.co.z < 0:
            ang = math.atan2(v.co.y, v.co.x)
            jagged = 0.72 + 0.42 * (0.5 + 0.5 * math.sin(ang * 7.0 + seed * 1.3)) + rng.uniform(-0.12, 0.12)
            v.co.x *= jagged; v.co.y *= jagged
            v.co.z -= rng.uniform(0.10, 0.50)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = (0, 0, z_base + height * 0.5)
    obj.data.materials.append(mat)

tiers = [
    (1.8, 2.95, 2.5, 14, m_n1, 11),
    (3.1, 2.65, 2.4, 14, m_n2, 22),
    (4.4, 2.30, 2.3, 13, m_n1, 33),
    (5.7, 1.95, 2.2, 12, m_n2, 44),
    (6.9, 1.60, 2.1, 11, m_n1, 55),
    (8.1, 1.25, 1.9, 10, m_n3, 66),
    (9.2, 0.88, 1.7,  9, m_n2, 77),
    (10.2,0.52, 1.5,  8, m_n3, 88),
]
for i, t in enumerate(tiers):
    add_fir_tier(f"Tier_{i}", *t)
export_glb(f"{OUT_FOL}/douglas_fir.glb")

# 3. RE-EXPORT BLOSSOM ALDER (rich Port Angeles sakura pink + layered organic puffs)
reset()
m_bark = make_pbr_mat("CherryBark", (0.18,0.13,0.11,1), roughness=0.88)
m_p1 = make_pbr_mat("BlossomDeep",  (0.86, 0.48, 0.62, 1), roughness=0.72)
m_p2 = make_pbr_mat("BlossomSoft",  (0.94, 0.68, 0.78, 1), roughness=0.68)
m_p3 = make_pbr_mat("BlossomPale",  (0.98, 0.84, 0.89, 1), roughness=0.65)
m_lf = make_pbr_mat("AlderLeaf",    (0.14, 0.28, 0.13, 1), roughness=0.76)

add_cyl("MainTrunk", 0.22, 0.13, 2.7, 8, (0, 0, 1.35), rot=(0.07, -0.05, 0), mat=m_bark)
for i, (loc, rot, ln, r1, r2) in enumerate([
    ((0.15, 0.10, 2.8),  (0.50, 0.35, 0.2),  1.9, 0.09, 0.03),
    ((-0.16, 0.12, 2.9), (-0.46,-0.32, 0.8), 2.0, 0.09, 0.03),
    ((0.06, -0.18, 2.7), (0.42, -0.48, 1.6), 1.8, 0.08, 0.03),
    ((-0.04, 0.02, 3.3), (0.12, 0.14, 0.0),  1.9, 0.08, 0.025),
]):
    add_cyl(f"Branch_{i}", r1, r2, ln, 7, loc, rot=rot, mat=m_bark)

rng = random.Random(2026)
def add_puff(name, loc, scale, mat, seed):
    r = random.Random(seed)
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts:
        n = 0.76 + 0.44 * r.random()
        v.co.x *= scale[0]*n; v.co.y *= scale[1]*n; v.co.z *= scale[2]*n
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj); obj.location = loc
    obj.data.materials.append(mat)

puffs = [
    (( 0.0,  0.0,  5.3), (1.35, 1.25, 0.85), m_p2, 1),
    (( 1.25, 0.65, 4.6), (1.10, 1.00, 0.72), m_p1, 2),
    ((-1.35, 0.55, 4.7), (1.15, 1.05, 0.74), m_p2, 3),
    (( 0.55,-1.25, 4.3), (1.05, 0.95, 0.68), m_p3, 4),
    ((-0.95,-1.05, 4.6), (1.00, 0.95, 0.68), m_p1, 5),
    (( 1.55,-0.55, 3.9), (0.95, 0.85, 0.60), m_p2, 6),
    ((-1.45,-0.40, 4.0), (0.92, 0.88, 0.62), m_p3, 7),
    (( 0.15, 1.30, 4.4), (1.05, 0.95, 0.66), m_p1, 8),
    (( 0.0,  0.10, 3.65),(1.35, 1.25, 0.55), m_lf, 9),
]
for i, p in enumerate(puffs):
    add_puff(f"Canopy_{i}", *p)
export_glb(f"{OUT_FOL}/blossom_alder.glb")

# 4. RE-EXPORT COASTAL FERN CLUSTER (deep PNW sword-fern forest green)
reset()
m_f1 = make_pbr_mat("SwordFernDeep", (0.09, 0.24, 0.08, 1), roughness=0.72)
m_f2 = make_pbr_mat("SalalDeep",     (0.06, 0.18, 0.07, 1), roughness=0.66)
rng = random.Random(77)
for i in range(16):
    ang = (i / 16.0) * math.pi * 2.0 + rng.uniform(-0.18, 0.18)
    ln = rng.uniform(0.55, 0.90)
    tilt = rng.uniform(0.45, 0.95)
    mesh = bpy.data.meshes.new(f"Frond_{i}"); bm = bmesh.new()
    pts = []
    for s in range(5):
        t = s / 4.0
        r = t * ln
        z = math.sin(t * math.pi * 0.78) * 0.34 * (1.2 - tilt * 0.4) + 0.03
        w = (0.085 * math.sin(t * math.pi) + 0.012) * (1.0 - t * 0.38)
        pts.append((bm.verts.new((r, -w, z)), bm.verts.new((r, w, z))))
    for s in range(4):
        bm.faces.new((pts[s][0], pts[s+1][0], pts[s+1][1], pts[s][1]))
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(f"Frond_{i}", mesh)
    bpy.context.collection.objects.link(obj); obj.rotation_euler = (0, 0, ang)
    obj.data.materials.append(m_f1 if i % 3 != 0 else m_f2)
export_glb(f"{OUT_FOL}/coastal_fern_cluster.glb")
print("POLISH ASSETS COMPLETE")
