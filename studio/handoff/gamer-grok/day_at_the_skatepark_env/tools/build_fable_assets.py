#!/usr/bin/env python3
"""
Build Fable-II / PNW Harbor End upgraded foliage & living-town props in Blender 5.3:
  - assets/foliage/douglas_fir.glb        (sculpted multi-tier drooping PNW conifer)
  - assets/foliage/blossom_alder.glb      (gnarled branching alder + organic blossom canopy)
  - assets/props/harbor_skate_shack.glb   (timber-frame skate-shack & coffee window)
  - assets/props/bike_rack_coastal.glb    (wave steel bike rack)
  - assets/props/cedar_trash_bin.glb      (cedar-slat & steel park bin)
"""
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
        filepath=filepath, export_format='GLB', use_selection=False,
        export_apply=True, export_texcoords=True, export_normals=True,
        export_materials='EXPORT', export_image_format='AUTO',
    )
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons)
               for o in bpy.context.scene.objects if o.type == 'MESH')
    print(f"Exported {os.path.basename(filepath)} ({tris} tris)")

def make_pbr_mat(name, base_color=(0.5,0.5,0.5,1), metallic=0.0, roughness=0.72,
                 albedo_path=None, normal_path=None, rough_path=None, uv_scale=1.0,
                 emission_color=None, emission_strength=0.0):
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
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if rough_path and os.path.exists(rough_path):
        img = bpy.data.images.load(rough_path, check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Roughness"])
    if normal_path and os.path.exists(normal_path):
        img = bpy.data.images.load(normal_path, check_existing=True)
        img.colorspace_settings.name = 'Non-Color'
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.9
        nt.links.new(tex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def add_box(name, size, loc, rot=(0,0,0), mat=None, bevel=0.0, smooth=False, uv_fit=False):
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
            if uv_fit:
                if ax >= ay and ax >= az:
                    u = (co.y / max(1e-4, size[1])) + 0.5
                    v = (co.z / max(1e-4, size[2])) + 0.5
                elif ay >= az:
                    u = (co.x / max(1e-4, size[0])) + 0.5
                    v = (co.z / max(1e-4, size[2])) + 0.5
                else:
                    u = (co.x / max(1e-4, size[0])) + 0.5
                    v = (co.y / max(1e-4, size[1])) + 0.5
                loop[uv_layer].uv = (u, v)
            else:
                if az >= ax and az >= ay: loop[uv_layer].uv = (co.x*0.5+0.5, co.y*0.5+0.5)
                elif ax >= ay: loop[uv_layer].uv = (co.y*0.5+0.5, co.z*0.5+0.5)
                else: loop[uv_layer].uv = (co.x*0.5+0.5, co.z*0.5+0.5)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc; obj.rotation_euler = rot
    if mat: obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def add_cyl(name, r1, r2, depth, segs, loc, rot=(0,0,0), mat=None, smooth=True):
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            u = 0.5 + math.atan2(co.y, co.x) / (2.0 * math.pi)
            v = (co.z + depth * 0.5) / max(1e-4, depth)
            loop[uv_layer].uv = (u, v)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc; obj.rotation_euler = rot
    if mat: obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def add_tube_path(name, pts, radii, segs, mat, smooth=True):
    mesh = bpy.data.meshes.new(name); bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.verify()
    rings = []
    for i, (pt, rad) in enumerate(zip(pts, radii)):
        p = Vector(pt)
        if i == 0: tang = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1: tang = (p - Vector(pts[i-1])).normalized()
        else: tang = (Vector(pts[i+1]) - Vector(pts[i-1])).normalized()
        up = Vector((0, 0, 1)) if abs(tang.z) < 0.92 else Vector((1, 0, 0))
        u = tang.cross(up).normalized()
        v = tang.cross(u).normalized()
        ring = []
        for s in range(segs):
            a = 2.0 * math.pi * s / segs
            ring.append(bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * rad))
        rings.append(ring)
    for i in range(len(rings) - 1):
        v0, v1 = i / max(1, len(rings) - 1), (i + 1) / max(1, len(rings) - 1)
        for s in range(segs):
            sn = (s + 1) % segs
            f = bm.faces.new((rings[i][s], rings[i][sn], rings[i+1][sn], rings[i+1][s]))
            for lp, uv in zip(f.loops, [(s/segs, v0), ((s+1)/segs, v0), ((s+1)/segs, v1), (s/segs, v1)]):
                lp[uv_layer].uv = uv
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    return obj

# ==============================================================================
# 1. UPGRADED PNW DOUGLAS FIR (layered sculpted drooping bough fronds, NOT cones!)
# ==============================================================================
def build_douglas_fir():
    reset()
    rng = random.Random(101)
    mat_bark = make_pbr_mat("FirBark", (0.28, 0.20, 0.14, 1), roughness=0.92,
                            albedo_path=os.path.join(TEX, "foliage_bark_albedo.png"),
                            normal_path=os.path.join(TEX, "foliage_bark_normal.png"), uv_scale=2.0)
    mat_pine_dark  = make_pbr_mat("FirNeedleDark",  (0.08, 0.18, 0.10, 1), roughness=0.78)
    mat_pine_mid   = make_pbr_mat("FirNeedleMid",   (0.11, 0.24, 0.12, 1), roughness=0.72)
    mat_pine_light = make_pbr_mat("FirNeedleLight", (0.16, 0.30, 0.14, 1), roughness=0.68)

    # Tapered trunk with slight natural bend & root flare
    trunk_pts = [
        (0.0, 0.0, -0.15), (0.0, 0.0, 0.45), (0.04, 0.02, 1.8),
        (0.06, -0.02, 3.6), (0.02, 0.01, 5.5), (-0.02, 0.02, 7.2), (0.0, 0.0, 8.7)
    ]
    trunk_r = [0.36, 0.26, 0.21, 0.16, 0.11, 0.06, 0.02]
    add_tube_path("FirTrunk", trunk_pts, trunk_r, 10, mat_bark)

    # Helper: build a sculpted, organic drooping pine bough frond (curved leaf-fan cluster)
    def add_bough_cluster(bm, base_pt, yaw, length, width, droop, thickness, jitter_seed):
        r = random.Random(jitter_seed)
        # 5-section tapered drooping pillowed frond
        sec_t = [0.0, 0.22, 0.52, 0.80, 1.0]
        sec_w = [0.22, 0.92, 1.0, 0.68, 0.16]
        sec_h = [0.16, 0.34, 0.30, 0.20, 0.06]
        dir_xy = Vector((math.cos(yaw), math.sin(yaw), 0.0))
        side_xy = Vector((-math.sin(yaw), math.cos(yaw), 0.0))
        rings = []
        for idx, (t, sw, sh) in enumerate(zip(sec_t, sec_w, sec_h)):
            # Natural PNW Douglas fir bough sag then subtle upturned tip
            z_off = -droop * (t ** 1.4) + 0.16 * length * (t ** 3.0)
            c = base_pt + dir_xy * (t * length) + Vector((0, 0, z_off))
            w_cur = width * sw * r.uniform(0.9, 1.1)
            h_cur = thickness * sh
            # 6-vertex diamond-oval cross-section for organic ruffled bough silhouette
            ring = [
                bm.verts.new(c + side_xy * (-w_cur) + Vector((0, 0, -h_cur * 0.25))),
                bm.verts.new(c + side_xy * (-w_cur * 0.45) + Vector((0, 0,  h_cur * 0.85))),
                bm.verts.new(c + side_xy * ( w_cur * 0.45) + Vector((0, 0,  h_cur * 0.85))),
                bm.verts.new(c + side_xy * ( w_cur) + Vector((0, 0, -h_cur * 0.25))),
                bm.verts.new(c + side_xy * ( w_cur * 0.42) + Vector((0, 0, -h_cur * 0.65))),
                bm.verts.new(c + side_xy * (-w_cur * 0.42) + Vector((0, 0, -h_cur * 0.65))),
            ]
            rings.append(ring)
        for i in range(len(rings) - 1):
            for s in range(6):
                sn = (s + 1) % 6
                bm.faces.new((rings[i][s], rings[i][sn], rings[i+1][sn], rings[i+1][s]))
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])

    # Build 3 foliage meshes by shade tier so light plays across boughs richly
    bms = [bmesh.new(), bmesh.new(), bmesh.new()]
    tiers = [
        # (z, count, bough_len, bough_w, droop, thick, mat_idx)
        (1.9,  7, 2.25, 0.92, 0.72, 0.62, 0),
        (2.8,  7, 2.05, 0.85, 0.64, 0.58, 0),
        (3.75, 7, 1.82, 0.78, 0.55, 0.52, 1),
        (4.65, 6, 1.56, 0.70, 0.46, 0.46, 1),
        (5.55, 6, 1.28, 0.60, 0.36, 0.40, 1),
        (6.40, 5, 1.00, 0.50, 0.26, 0.34, 2),
        (7.20, 5, 0.72, 0.38, 0.16, 0.28, 2),
        (7.95, 4, 0.45, 0.26, 0.08, 0.22, 2),
    ]
    seed_i = 10
    for ti, (z, cnt, blen, bw, droop, thick, mi) in enumerate(tiers):
        ang_off = ti * 0.58
        for k in range(cnt):
            yaw = ang_off + (2.0 * math.pi * k / cnt) + rng.uniform(-0.22, 0.22)
            rz = z + rng.uniform(-0.18, 0.18)
            add_bough_cluster(
                bms[mi], Vector((0.0, 0.0, rz)), yaw,
                blen * rng.uniform(0.86, 1.14),
                bw * rng.uniform(0.88, 1.12),
                droop * rng.uniform(0.85, 1.15),
                thick, seed_i
            )
            seed_i += 1
            # Secondary smaller sub-frond tucked slightly above for lush PNW density
            if ti < 5 and k % 2 == 0:
                add_bough_cluster(
                    bms[min(2, mi + 1)], Vector((0.0, 0.0, rz + 0.22)), yaw + 0.28,
                    blen * 0.68, bw * 0.64, droop * 0.55, thick * 0.75, seed_i
                )
                seed_i += 1

    # Spire crown tip
    add_bough_cluster(bms[2], Vector((0.0, 0.0, 8.45)), 0.0, 0.32, 0.22, -0.35, 0.22, 999)

    mats = [mat_pine_dark, mat_pine_mid, mat_pine_light]
    for idx, (bm, mat) in enumerate(zip(bms, mats)):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for lp in f.loops:
                lp[uv_layer].uv = (lp.vert.co.x * 0.3, lp.vert.co.z * 0.3)
        mesh = bpy.data.meshes.new(f"FirFoliage_{idx}")
        bm.to_mesh(mesh); bm.free()
        obj = bpy.data.objects.new(f"FirFoliage_{idx}", mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)
        for p in obj.data.polygons: p.use_smooth = True

    export_glb(os.path.join(OUT_FOL, "douglas_fir.glb"))

# ==============================================================================
# 2. UPGRADED PNW BLOSSOM ALDER (gnarled branching trunk + airy organic blossoms)
# ==============================================================================
def build_blossom_alder():
    reset()
    rng = random.Random(202)
    mat_bark = make_pbr_mat("AlderBark", (0.34, 0.28, 0.24, 1), roughness=0.88,
                            albedo_path=os.path.join(TEX, "foliage_bark_albedo.png"),
                            normal_path=os.path.join(TEX, "foliage_bark_normal.png"), uv_scale=2.2)
    mat_blossom_pink  = make_pbr_mat("AlderBlossomPink",  (0.94, 0.72, 0.78, 1), roughness=0.62)
    mat_blossom_cream = make_pbr_mat("AlderBlossomCream", (0.98, 0.87, 0.88, 1), roughness=0.58)
    mat_leaf_fresh    = make_pbr_mat("AlderLeafFresh",    (0.24, 0.44, 0.20, 1), roughness=0.66)

    # Main gnarled trunk splitting into 4 graceful spreading boughs
    add_tube_path("AlderTrunk", [
        (0.0, 0.0, -0.10), (0.04, 0.02, 0.55), (-0.03, 0.06, 1.35), (0.02, 0.04, 2.05)
    ], [0.24, 0.17, 0.14, 0.11], 9, mat_bark)

    branches = [
        [(0.02, 0.04, 1.95), ( 0.55,  0.35, 2.65), ( 1.25,  0.72, 3.35)],
        [(0.02, 0.04, 1.95), (-0.60,  0.30, 2.75), (-1.28,  0.65, 3.45)],
        [(0.02, 0.04, 1.95), ( 0.25, -0.62, 2.70), ( 0.68, -1.25, 3.40)],
        [(0.02, 0.04, 2.00), (-0.32, -0.50, 2.85), (-0.75, -1.05, 3.65)],
        [(0.02, 0.04, 2.05), ( 0.05,  0.10, 3.10), ( 0.15,  0.18, 4.05)],
    ]
    for bi, pts in enumerate(branches):
        add_tube_path(f"AlderBranch_{bi}", pts, [0.095, 0.062, 0.030], 7, mat_bark)

    # Sculpted organic blossom & leaf puffs (deformed multi-lobe smooth clouds, not raw icospheres)
    def add_organic_puff(bm, center, rx, ry, rz, seed):
        r = random.Random(seed)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        verts = ret["verts"]
        # Apply smooth organic 3-lobe puff deformation
        p1, p2, p3 = r.uniform(0, 6.28), r.uniform(0, 6.28), r.uniform(0, 6.28)
        for v in verts:
            nx, ny, nz = v.co.x, v.co.y, v.co.z
            lobe = 1.0 + 0.16 * math.sin(nx * 3.1 + p1) * math.cos(ny * 3.1 + p2) + 0.11 * math.sin(nz * 3.5 + p3)
            # Slightly flatter underside like real sunlit tree crown
            z_scale = rz * (0.72 if nz < 0 else 1.05)
            v.co = Vector((center[0] + nx * rx * lobe, center[1] + ny * ry * lobe, center[2] + nz * z_scale * lobe))

    bm_pink, bm_cream, bm_leaf = bmesh.new(), bmesh.new(), bmesh.new()
    canopy_centers = [
        # (x, y, z, rx, ry, rz, kind)  kind: 0=pink, 1=cream, 2=leaf
        ( 1.25,  0.72, 3.55, 0.85, 0.80, 0.62, 0),
        ( 0.82,  0.42, 3.15, 0.68, 0.62, 0.48, 2),
        ( 1.55,  0.95, 3.25, 0.58, 0.56, 0.44, 1),
        (-1.28,  0.65, 3.65, 0.88, 0.82, 0.64, 0),
        (-0.85,  0.38, 3.20, 0.65, 0.62, 0.46, 2),
        (-1.60,  0.82, 3.35, 0.55, 0.52, 0.42, 1),
        ( 0.68, -1.25, 3.55, 0.82, 0.78, 0.60, 0),
        ( 0.40, -0.82, 3.15, 0.64, 0.60, 0.45, 2),
        ( 0.95, -1.48, 3.28, 0.54, 0.50, 0.40, 1),
        (-0.75, -1.05, 3.78, 0.84, 0.78, 0.60, 1),
        (-0.48, -0.68, 3.32, 0.62, 0.58, 0.46, 2),
        ( 0.15,  0.18, 4.35, 0.95, 0.90, 0.68, 1),
        (-0.35,  0.22, 4.10, 0.76, 0.72, 0.56, 0),
        ( 0.52, -0.25, 4.05, 0.74, 0.70, 0.55, 0),
        (-0.15, -0.45, 3.92, 0.70, 0.68, 0.52, 1),
        ( 0.12,  0.68, 3.85, 0.74, 0.70, 0.54, 0),
        ( 0.05,  0.08, 3.55, 0.82, 0.78, 0.55, 2),
    ]
    for i, (cx, cy, cz, rx, ry, rz, kind) in enumerate(canopy_centers):
        bm = [bm_pink, bm_cream, bm_leaf][kind]
        add_organic_puff(bm, (cx, cy, cz), rx, ry, rz, 300 + i)

    for name, bm, mat in [
        ("AlderBlossomsPink",  bm_pink,  mat_blossom_pink),
        ("AlderBlossomsCream", bm_cream, mat_blossom_cream),
        ("AlderLeaves",        bm_leaf,  mat_leaf_fresh),
    ]:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mesh = bpy.data.meshes.new(name); bm.to_mesh(mesh); bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat)
        for p in obj.data.polygons: p.use_smooth = True

    export_glb(os.path.join(OUT_FOL, "blossom_alder.glb"))

# ==============================================================================
# 3. FABLE-STYLE PNW TIMBER-FRAME SKATE SHACK & COFFEE WINDOW
# ==============================================================================
def build_harbor_skate_shack():
    reset()
    mat_cedar = make_pbr_mat("ShackCedar", (0.52, 0.34, 0.20, 1), roughness=0.78,
                             albedo_path=os.path.join(TEX, "cedar_albedo.png"),
                             normal_path=os.path.join(TEX, "cedar_normal.png"),
                             rough_path=os.path.join(TEX, "cedar_roughness.png"), uv_scale=1.6)
    mat_timber = make_pbr_mat("ShackTimberDark", (0.28, 0.18, 0.11, 1), roughness=0.84,
                              albedo_path=os.path.join(TEX, "cedar_albedo.png"),
                              normal_path=os.path.join(TEX, "cedar_normal.png"), uv_scale=1.2)
    mat_shingle = make_pbr_mat("ShackShingles", (0.38, 0.28, 0.20, 1), roughness=0.85,
                               albedo_path=os.path.join(TEX, "shack_shingles_albedo.png"),
                               normal_path=os.path.join(TEX, "shack_shingles_normal.png"),
                               rough_path=os.path.join(TEX, "shack_shingles_roughness.png"), uv_scale=2.2)
    mat_concrete = make_pbr_mat("ShackPlinth", (0.55, 0.54, 0.52, 1), roughness=0.85,
                                albedo_path=os.path.join(TEX, "concrete_albedo.png"),
                                normal_path=os.path.join(TEX, "concrete_normal.png"), uv_scale=1.0)
    mat_teal = make_pbr_mat("AwningTeal", (0.11, 0.42, 0.45, 1), roughness=0.72)
    mat_cream = make_pbr_mat("AwningCream", (0.90, 0.86, 0.76, 1), roughness=0.75)
    mat_iron = make_pbr_mat("WroughtIron", (0.12, 0.13, 0.15, 1), metallic=0.85, roughness=0.45)
    mat_chalk = make_pbr_mat("ChalkboardMenu", (1, 1, 1, 1), roughness=0.85,
                             albedo_path=os.path.join(TEX, "chalkboard_menu_albedo.png"), uv_scale=1.0)
    mat_window = make_pbr_mat("ShackWindowGlow", (0.98, 0.76, 0.42, 1), roughness=0.18,
                              emission_color=(1.0, 0.70, 0.30, 1), emission_strength=0.4)
    mat_bulb = make_pbr_mat("ShackLanternGlass", (1.0, 0.90, 0.70, 1), roughness=0.15)
    mat_cup = make_pbr_mat("CoffeeCup", (0.94, 0.91, 0.85, 1), roughness=0.45)
    mat_sleeve = make_pbr_mat("CupSleeve", (0.58, 0.38, 0.22, 1), roughness=0.78)

    # Coordinate convention: Front service counter faces +Y (which maps to -Z or rotated in Godot)
    # Concrete foundation plinth
    add_box("ShackPlinth", (4.30, 2.90, 0.18), (0.0, 0.0, 0.09), mat=mat_concrete, bevel=0.02)

    # Main cedar cabin body
    add_box("ShackBody", (3.95, 2.55, 2.55), (0.0, 0.0, 1.45), mat=mat_cedar, bevel=0.015)

    # Chunky Fable-style timber corner posts & mid-frame beams
    for sx in (-1.96, 1.96):
        for sy in (-1.26, 1.26):
            add_box(f"CornerPost_{sx}_{sy}", (0.16, 0.16, 2.75), (sx, sy, 1.50), mat=mat_timber, bevel=0.012)
    # Horizontal sill & eave beams
    add_box("FrontSillBeam", (4.15, 0.14, 0.14), (0.0, 1.28, 1.12), mat=mat_timber, bevel=0.01)
    add_box("FrontEaveBeam", (4.25, 0.16, 0.16), (0.0, 1.28, 2.68), mat=mat_timber, bevel=0.01)
    # Diagonal knee braces on front eaves (iconic Fable timber craft)
    for sx in (-1.75, 1.75):
        add_box(f"KneeBrace_{sx}", (0.10, 0.10, 0.62), (sx, 1.32, 2.38),
                rot=(0.0, 0.72 if sx < 0 else -0.72, 0.0), mat=mat_timber, bevel=0.008)

    # Warm glowing service window & side window panes (named with prefix ShackWindowGlass)
    add_box("ShackWindowGlass_Front", (2.10, 0.06, 1.05), (-0.35, 1.27, 1.75), mat=mat_window)
    # Window muntin mullions over the glass
    add_box("WindowMullionV1", (0.05, 0.09, 1.08), (-0.35, 1.29, 1.75), mat=mat_timber)
    add_box("WindowMullionV2", (0.05, 0.09, 1.08), (-1.05, 1.29, 1.75), mat=mat_timber)
    add_box("WindowMullionV3", (0.05, 0.09, 1.08), ( 0.35, 1.29, 1.75), mat=mat_timber)
    add_box("WindowMullionH1", (2.16, 0.09, 0.05), (-0.35, 1.29, 1.78), mat=mat_timber)
    add_box("WindowFrameTop",  (2.24, 0.12, 0.08), (-0.35, 1.30, 2.28), mat=mat_timber)
    # Side cozy glowing window (+X side facing entrance plaza)
    add_box("ShackWindowGlass_Side", (0.06, 1.05, 0.92), (1.97, 0.10, 1.78), mat=mat_window)
    add_box("SideWindowFrame", (0.10, 1.15, 0.07), (1.99, 0.10, 2.25), mat=mat_timber)
    add_box("SideWindowSill",  (0.14, 1.18, 0.07), (2.00, 0.10, 1.30), mat=mat_timber)
    add_box("SideWindowMullV", (0.08, 0.05, 0.94), (1.99, 0.10, 1.78), mat=mat_timber)
    add_box("SideWindowMullH", (0.08, 1.08, 0.05), (1.99, 0.10, 1.78), mat=mat_timber)

    # Wooden coffee service counter shelf + 2 to-go cups & skate wax puck
    add_box("ServiceCounter", (2.45, 0.42, 0.08), (-0.35, 1.44, 1.15), mat=mat_timber, bevel=0.012)
    for sx in (-1.30, 0.60):
        add_box(f"CounterBracket_{sx}", (0.08, 0.34, 0.28), (sx, 1.36, 0.98), rot=(0.45, 0, 0), mat=mat_timber)
    # Coffee cups on counter
    for cx, cy in [(-0.85, 1.48), (-0.65, 1.44)]:
        add_cyl(f"Cup_{cx}", 0.032, 0.044, 0.12, 12, (cx, cy, 1.25), mat=mat_cup)
        add_cyl(f"Sleeve_{cx}", 0.039, 0.043, 0.048, 12, (cx, cy, 1.25), mat=mat_sleeve)
        add_cyl(f"Lid_{cx}", 0.046, 0.044, 0.018, 12, (cx, cy, 1.318), mat=mat_iron)
    # Chalkboard menu mounted on right front wall beside service window
    add_box("ChalkboardBack", (1.06, 0.05, 0.80), (1.28, 1.30, 1.78), mat=mat_timber, bevel=0.01)
    add_box("ChalkboardFace", (0.98, 0.02, 0.72), (1.28, 1.33, 1.78), mat=mat_chalk, uv_fit=True)

    # Coastal teal & cream striped canvas awning over the service window
    n_stripes = 9
    aw_w = 2.60 / n_stripes
    for i in range(n_stripes):
        sx = -0.35 - 1.30 + (i + 0.5) * aw_w
        m = mat_teal if i % 2 == 0 else mat_cream
        add_box(f"AwningStripe_{i}", (aw_w + 0.002, 0.85, 0.035), (sx, 1.62, 2.38), rot=(-0.44, 0, 0), mat=m)
        add_box(f"AwningValance_{i}", (aw_w + 0.002, 0.03, 0.16), (sx, 2.00, 2.13), mat=m)

    # Pitched cedar-shake gable roof with deep overhanging eaves
    roof_pitch = 0.42
    add_box("RoofSlopeFront", (4.85, 2.08, 0.12), (0.0,  0.88, 3.12), rot=(-roof_pitch, 0, 0), mat=mat_shingle, bevel=0.015)
    add_box("RoofSlopeBack",  (4.85, 2.08, 0.12), (0.0, -0.88, 3.12), rot=( roof_pitch, 0, 0), mat=mat_shingle, bevel=0.015)
    add_box("RoofRidgeCap",   (4.92, 0.24, 0.14), (0.0,  0.00, 3.55), mat=mat_timber, bevel=0.02)

    # Gable triangle end walls (+X and -X)
    for sx in (-1.95, 1.95):
        mesh = bpy.data.meshes.new(f"Gable_{sx}"); bm = bmesh.new()
        v0 = bm.verts.new((sx, -1.28, 2.65))
        v1 = bm.verts.new((sx,  1.28, 2.65))
        v2 = bm.verts.new((sx,  0.00, 3.48))
        bm.faces.new((v0, v1, v2) if sx > 0 else (v1, v0, v2))
        bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.08)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for lp in f.loops: lp[uv_layer].uv = (lp.vert.co.y * 0.4, lp.vert.co.z * 0.4)
        bm.to_mesh(mesh); bm.free()
        obj = bpy.data.objects.new(f"Gable_{sx}", mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(mat_cedar)

    # Exposed rafter tails along front eave (craftsman charm)
    for rx in [-2.1, -1.4, -0.7, 0.0, 0.7, 1.4, 2.1]:
        add_box(f"Rafter_{rx}", (0.08, 0.42, 0.10), (rx, 1.65, 2.66), rot=(-roof_pitch, 0, 0), mat=mat_timber)

    # Brass coastal porch sconce lantern beside chalkboard (named ShackLanternBulb for time controller)
    add_box("LanternArm", (0.05, 0.24, 0.05), (1.28, 1.40, 2.38), mat=mat_iron)
    add_cyl("LanternCap", 0.11, 0.03, 0.09, 8, (1.28, 1.50, 2.35), mat=mat_iron)
    add_cyl("ShackLanternBulb", 0.065, 0.055, 0.14, 10, (1.28, 1.50, 2.25), mat=mat_bulb)

    export_glb(os.path.join(OUT_PROPS, "harbor_skate_shack.glb"))

# ==============================================================================
# 4. COASTAL WAVE BIKE RACK
# ==============================================================================
def build_bike_rack():
    reset()
    mat_steel = make_pbr_mat("RackSteel", (0.14, 0.17, 0.19, 1), metallic=0.82, roughness=0.38)
    mat_conc = make_pbr_mat("RackFoot", (0.56, 0.56, 0.54, 1), roughness=0.86,
                            albedo_path=os.path.join(TEX, "concrete_albedo.png"))
    add_box("RackPad", (2.15, 0.48, 0.06), (0.0, 0.0, 0.03), mat=mat_conc, bevel=0.01)
    # 5-wave continuous sinusoidal steel tube
    pts = []
    n = 48
    for i in range(n + 1):
        t = i / n
        x = -0.92 + t * 1.84
        z = 0.06 + 0.72 * (0.5 - 0.5 * math.cos(t * 6.0 * math.pi))
        pts.append((x, 0.0, z))
    add_tube_path("BikeRackWave", pts, [0.026] * len(pts), 10, mat_steel)
    export_glb(os.path.join(OUT_PROPS, "bike_rack_coastal.glb"))

# ==============================================================================
# 5. PNW CEDAR-SLAT & GALVANIZED STEEL PARK TRASH BIN
# ==============================================================================
def build_cedar_trash_bin():
    reset()
    mat_cedar = make_pbr_mat("BinCedar", (0.50, 0.32, 0.18, 1), roughness=0.78,
                             albedo_path=os.path.join(TEX, "cedar_albedo.png"),
                             normal_path=os.path.join(TEX, "cedar_normal.png"))
    mat_steel = make_pbr_mat("BinSteel", (0.20, 0.22, 0.24, 1), metallic=0.82, roughness=0.42)

    add_cyl("BinBase", 0.28, 0.28, 0.06, 16, (0.0, 0.0, 0.03), mat=mat_steel)
    add_cyl("BinInnerCan", 0.23, 0.23, 0.72, 16, (0.0, 0.0, 0.42), mat=mat_steel)
    # 14 vertical cedar slats around perimeter
    for i in range(14):
        a = 2.0 * math.pi * i / 14
        x, y = math.cos(a) * 0.265, math.sin(a) * 0.265
        add_box(f"BinSlat_{i}", (0.024, 0.078, 0.70), (x, y, 0.41), rot=(0, 0, a), mat=mat_cedar, bevel=0.004)
    # Top steel collar & arched rain hood
    add_cyl("BinTopRing", 0.285, 0.285, 0.05, 16, (0.0, 0.0, 0.78), mat=mat_steel)
    for sx in (-0.23, 0.23):
        add_box(f"HoodPost_{sx}", (0.035, 0.05, 0.24), (sx, 0.0, 0.90), mat=mat_steel)
    add_box("HoodRoofL", (0.34, 0.56, 0.03), (-0.15, 0.0, 1.04), rot=(0, -0.35, 0), mat=mat_steel, bevel=0.005)
    add_box("HoodRoofR", (0.34, 0.56, 0.03), ( 0.15, 0.0, 1.04), rot=(0,  0.35, 0), mat=mat_steel, bevel=0.005)
    export_glb(os.path.join(OUT_PROPS, "cedar_trash_bin.glb"))

if __name__ == "__main__":
    build_douglas_fir()
    build_blossom_alder()
    build_harbor_skate_shack()
    build_bike_rack()
    build_cedar_trash_bin()
    print("ALL_FABLE_ASSETS_OK")
