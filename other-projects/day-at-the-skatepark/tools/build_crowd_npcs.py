#!/usr/bin/env python3
"""
Build 4 lightweight, expressive Harbor End skatepark crowd NPCs in Blender 5.3
using the EXACT 23-bone Unreal-named rig from harbor_skater_hero.glb
(100% compatible with Codet's 146-clip mocap bank):
  - assets/npcs/npc_skater_flannel.glb
  - assets/npcs/npc_skater_hoodie.glb
  - assets/npcs/npc_spectator_rainjacket.glb
  - assets/npcs/npc_spectator_beanie.glb
"""
import os, math
import bpy, bmesh
from mathutils import Vector, Euler

TEX = "/workspace/day-at-the-skatepark/assets/textures"
OUT_NPCS = "/workspace/day-at-the-skatepark/assets/npcs"
os.makedirs(OUT_NPCS, exist_ok=True)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_mat(name, color, roughness=0.72, metallic=0.0, albedo_path=None, uv_scale=2.0, coat=0.0):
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
    if albedo_path and os.path.exists(albedo_path):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
        img = bpy.data.images.load(albedo_path, check_existing=True)
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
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

def ellipse_ring(c, rx, ry, n=14):
    return [Vector((c.x + rx * math.cos(2*math.pi*j/n), c.y + ry * math.sin(2*math.pi*j/n), c.z)) for j in range(n)]

def make_sphere(name, center, scale, mat, segs=14, rings=10):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    uv = bm.loops.layers.uv.new("UVMap")
    for v in bm.verts:
        v.co = Vector((v.co.x*scale[0], v.co.y*scale[1], v.co.z*scale[2])) + Vector(center)
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 2.0, lp.vert.co.z * 2.0)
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
        v.co = Vector((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    rm = Euler(rot, "XYZ").to_matrix().to_4x4()
    for v in bm.verts:
        v.co = (rm @ v.co) + Vector(center)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops: lp[uv].uv = (lp.vert.co.x*2.0, lp.vert.co.z*2.0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    for p in obj.data.polygons: p.use_smooth = True
    return obj

def build_npc(cfg):
    clear_scene()
    parts = []

    mat_skin   = make_mat("Skin",   cfg["skin"], roughness=0.48)
    mat_hair   = make_mat("Hair",   cfg["hair"], roughness=0.58)
    mat_eye    = make_mat("Eye",    (0.10, 0.08, 0.07, 1.0), roughness=0.10, coat=0.7)
    mat_top    = make_mat("Top",    cfg["top"],  roughness=cfg.get("top_rough", 0.78),
                          albedo_path=cfg.get("top_tex"), uv_scale=cfg.get("top_uv", 2.0))
    mat_under  = make_mat("Under",  cfg["under"], roughness=0.80)
    mat_pants  = make_mat("Pants",  cfg["pants"], roughness=0.84)
    mat_shoe   = make_mat("Shoe",   cfg["shoe"],  roughness=0.68)
    mat_sole   = make_mat("Sole",   cfg["sole"],  roughness=0.78)
    mat_hat    = make_mat("Hat",    cfg["hat"],   roughness=0.82)

    # 1. Head, neck, expressive Fable-stylized nose/brows/eyes
    parts.append(create_loft("Neck", [
        ellipse_ring(Vector((0, 0.0, 1.42)), 0.062, 0.060, 12),
        ellipse_ring(Vector((0, 0.005, 1.53)), 0.056, 0.054, 12),
    ], mat_skin))
    parts.append(make_sphere("Head", (0, 0.008, 1.625), (0.098, 0.108, 0.122), mat_skin, 16, 12))
    parts.append(make_sphere("Nose", (0, 0.114, 1.615), (0.016, 0.022, 0.018), mat_skin, 8, 6))
    for s in (-1, 1):
        parts.append(make_sphere(f"Ear_{s}",  (s*0.096, 0.002, 1.622), (0.016, 0.022, 0.028), mat_skin, 8, 6))
        parts.append(make_sphere(f"Eye_{s}",  (s*0.036, 0.098, 1.640), (0.012, 0.010, 0.012), mat_eye, 8, 6))
        parts.append(make_box(f"Brow_{s}",    (s*0.036, 0.104, 1.662), (0.030, 0.008, 0.008), mat_hair, bevel=0.002))

    # Hair back/sides
    parts.append(make_sphere("HairBack", (0, -0.018, 1.650), (0.104, 0.108, 0.110), mat_hair, 14, 10))

    # Headgear: beanie, cap, or rain-hood collar
    headgear = cfg["headgear"]
    if headgear == "beanie":
        parts.append(make_sphere("BeanieCrown", (0, -0.005, 1.688), (0.108, 0.116, 0.092), mat_hat, 14, 10))
        parts.append(create_loft("BeanieCuff", [
            ellipse_ring(Vector((0, 0.004, 1.655)), 0.110, 0.118, 14),
            ellipse_ring(Vector((0, 0.002, 1.690)), 0.112, 0.120, 14),
        ], mat_hat))
    elif headgear == "cap":
        parts.append(make_sphere("CapCrown", (0, 0.002, 1.678), (0.106, 0.114, 0.082), mat_hat, 14, 10))
        parts.append(make_box("CapBrim", (0, 0.112, 1.672), (0.145, 0.095, 0.012), mat_hat, rot=(0.14, 0, 0), bevel=0.005))
    elif headgear == "hood_down":
        parts.append(make_sphere("HoodCollar", (0, -0.085, 1.460), (0.145, 0.095, 0.080), mat_top, 12, 8))

    # 2. Torso (cleanly overlaps pelvis down to z=0.88 so ZERO seam gap ever appears!)
    w_scale = cfg.get("width_scale", 1.0)
    torso_rings = [
        ellipse_ring(Vector((0, 0.004, 0.875)), 0.184*w_scale, 0.134*w_scale, 16),
        ellipse_ring(Vector((0, 0.006, 0.990)), 0.186*w_scale, 0.138*w_scale, 16),
        ellipse_ring(Vector((0, 0.005, 1.140)), 0.188*w_scale, 0.140*w_scale, 16),
        ellipse_ring(Vector((0, 0.002, 1.290)), 0.204*w_scale, 0.146*w_scale, 16),
        ellipse_ring(Vector((0, 0.000, 1.410)), 0.194*w_scale, 0.130*w_scale, 16),
        ellipse_ring(Vector((0, 0.000, 1.455)), 0.092*w_scale, 0.086*w_scale, 16),
    ]
    parts.append(create_loft("Torso", torso_rings, mat_top))
    # Front undershirt panel / collar accent for layered jacket/flannel look
    if cfg.get("front_panel", True):
        parts.append(make_box("FrontTee", (0, 0.132*w_scale, 1.18), (0.095, 0.025, 0.48), mat_under, bevel=0.008))
    if cfg.get("hoodie_pocket", False):
        parts.append(make_box("HoodiePocket", (0, 0.136*w_scale, 1.03), (0.20, 0.026, 0.13), mat_top, bevel=0.010))
        parts.append(make_sphere("HoodieHood", (0, -0.090, 1.455), (0.140, 0.090, 0.075), mat_top, 12, 8))

    # 3. Arms (matching hero shoulder/elbow/wrist landmarks)
    for s, tag in [(-1, "l"), (1, "r")]:
        sh = Vector((s * 0.198, -0.005, 1.385))
        el = Vector((s * 0.305, -0.018, 1.135))
        wr = Vector((s * 0.375,  0.018, 0.905))
        def arm_ring(pt, tang, rx, ry):
            t = tang.normalized()
            up = Vector((0, 1, 0)) if abs(t.dot(Vector((0,1,0)))) < 0.95 else Vector((1, 0, 0))
            u = t.cross(up).normalized(); v = t.cross(u).normalized()
            return [pt + u*(rx*math.cos(2*math.pi*j/12)) + v*(ry*math.sin(2*math.pi*j/12)) for j in range(12)]
        pts = [
            (sh.lerp(el, -0.05), el - sh, 0.072, 0.075),
            (sh.lerp(el,  0.45), el - sh, 0.062, 0.064),
            (el,                 (el - sh).lerp(wr - el, 0.5), 0.056, 0.058),
            (el.lerp(wr,  0.55), wr - el, 0.052, 0.054),
            (el.lerp(wr,  0.96), wr - el, 0.044, 0.045),
        ]
        parts.append(create_loft(f"Arm_{tag}", [arm_ring(*x) for x in pts], mat_top))
        parts.append(make_sphere(f"Shoulder_{tag}", (s*0.184, -0.002, 1.376), (0.065, 0.072, 0.064), mat_top, 10, 8))
        hd = (wr - el).normalized()
        parts.append(make_sphere(f"Hand_{tag}", wr + hd*0.068, (0.025, 0.036, 0.056), mat_skin, 10, 8))

    # 4. Pelvis & Legs (watertight waist blend up to z=0.95)
    parts.append(create_loft("Pelvis", [
        ellipse_ring(Vector((0, 0.000, 0.815)), 0.172, 0.126, 16),
        ellipse_ring(Vector((0, 0.002, 0.885)), 0.180, 0.132, 16),
        ellipse_ring(Vector((0, 0.002, 0.945)), 0.172, 0.122, 16),
    ], mat_pants))

    for s, tag in [(-1, "l"), (1, "r")]:
        hx = s * 0.106
        parts.append(create_loft(f"Leg_{tag}", [
            ellipse_ring(Vector((hx*0.92,  0.000, 0.890)), 0.100, 0.108, 14),
            ellipse_ring(Vector((hx*1.00,  0.004, 0.720)), 0.096, 0.102, 14),
            ellipse_ring(Vector((hx*1.02,  0.010, 0.495)), 0.088, 0.094, 14),
            ellipse_ring(Vector((hx*1.02,  0.002, 0.280)), 0.080, 0.084, 14),
            ellipse_ring(Vector((hx*1.02, -0.002, 0.110)), 0.066, 0.070, 14),
        ], mat_pants))
        # Skate shoe / coastal boot
        parts.append(make_box(f"ShoeSole_{tag}",  (hx, 0.048, 0.018), (0.094, 0.235, 0.032), mat_sole, bevel=0.008))
        parts.append(make_box(f"ShoeUpper_{tag}", (hx, 0.042, 0.064), (0.088, 0.215, 0.068), mat_shoe, bevel=0.014))

    # Join all parts into one skinned mesh
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    char_obj = bpy.context.active_object
    char_obj.name = cfg["mesh_name"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")

    # 5. EXACT 23-BONE UNREAL-NAMED ARMATURE (identical to harbor_skater_hero.glb)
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
    ebones = {}
    bone_segs = {}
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
        elif abs(x) > 0.205 and 0.72 < z < 1.46:
            side = "r" if x > 0 else "l"
            for bn in (f"clavicle_{side}", f"upperarm_{side}", f"lowerarm_{side}", f"hand_{side}"):
                d = pt_seg(p, *bone_segs[bn])
                w[bn] = math.exp(-(d * d) / (0.078 * 0.078))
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
            # Smooth torso & hip blend (watertight waist — zero hip seam sliver!)
            for bn in ("pelvis", "spine_01", "spine_02", "spine_03"):
                d = pt_seg(p, *bone_segs[bn])
                w[bn] = math.exp(-(d * d) / (0.115 * 0.115))
        tot = sum(w.values())
        if tot > 1e-8:
            for bn, val in w.items():
                if val / tot > 0.005:
                    vgroups[bn].add([v.index], val / tot, "REPLACE")

    # 6. Bake natural relaxed Idle_Hangout loop (120 frames @ 60 fps = 2.0 s)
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

    pose_cfg = cfg["pose"]
    for f in range(1, 121, 6):
        ph = 2.0 * math.pi * (f - 1) / 120.0
        breath = math.sin(ph)
        sway = math.sin(ph * 0.5)
        pb = arm_obj.pose.bones
        pb["spine_01"].rotation_euler = Euler((pose_cfg["lean"] + 0.015 * breath, 0.0, 0.02 * sway), "XYZ")
        pb["spine_02"].rotation_euler = Euler((0.015 * breath, 0.0, 0.0), "XYZ")
        pb["head"].rotation_euler     = Euler((pose_cfg["head_pitch"] + 0.02 * breath, pose_cfg["head_yaw"] + 0.08 * math.sin(ph), 0.0), "XYZ")
        pb["upperarm_l"].rotation_euler = Euler((pose_cfg["arm_l_x"], 0.0, pose_cfg["arm_l_z"] + 0.02 * breath), "XYZ")
        pb["lowerarm_l"].rotation_euler = Euler((pose_cfg["elb_l_x"], 0.0, 0.0), "XYZ")
        pb["upperarm_r"].rotation_euler = Euler((pose_cfg["arm_r_x"], 0.0, pose_cfg["arm_r_z"] - 0.02 * breath), "XYZ")
        pb["lowerarm_r"].rotation_euler = Euler((pose_cfg["elb_r_x"], 0.0, 0.0), "XYZ")
        for bn in ("spine_01", "spine_02", "head", "upperarm_l", "lowerarm_l", "upperarm_r", "lowerarm_r"):
            pb[bn].keyframe_insert(data_path="rotation_euler", frame=f)

    bpy.ops.object.mode_set(mode="OBJECT")

    out_path = os.path.join(OUT_NPCS, cfg["filename"])
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=False,
        export_apply=False, export_texcoords=True, export_normals=True,
        export_materials="EXPORT", export_skins=True, export_animations=True,
        export_frame_range=True, export_force_sampling=True,
    )
    tris = sum(len(p.vertices) - 2 for p in char_obj.data.polygons)
    print(f"Exported {cfg['filename']} ({tris} tris, {len(bone_defs)} bones)")

NPCS = [
    {
        "filename": "npc_skater_flannel.glb",
        "mesh_name": "NpcSkaterFlannelMesh",
        "skin": (0.84, 0.62, 0.48, 1.0),
        "hair": (0.14, 0.10, 0.07, 1.0),
        "top":  (0.68, 0.14, 0.16, 1.0),
        "top_tex": os.path.join(TEX, "flannel_plaid_albedo.png"),
        "top_uv": 2.2,
        "under": (0.90, 0.87, 0.80, 1.0),
        "pants": (0.26, 0.30, 0.22, 1.0),
        "shoe":  (0.12, 0.13, 0.15, 1.0),
        "sole":  (0.88, 0.86, 0.82, 1.0),
        "hat":   (0.14, 0.15, 0.17, 1.0),
        "headgear": "beanie",
        "front_panel": True,
        "pose": {"lean": 0.04, "head_pitch": -0.04, "head_yaw": 0.18, "arm_l_x": 0.14, "arm_l_z": -0.34, "elb_l_x": 0.36, "arm_r_x": 0.10, "arm_r_z": 0.34, "elb_r_x": 0.28},
    },
    {
        "filename": "npc_skater_hoodie.glb",
        "mesh_name": "NpcSkaterHoodieMesh",
        "skin": (0.64, 0.44, 0.32, 1.0),
        "hair": (0.08, 0.07, 0.06, 1.0),
        "top":  (0.12, 0.32, 0.22, 1.0),
        "under": (0.12, 0.32, 0.22, 1.0),
        "pants": (0.20, 0.24, 0.30, 1.0),
        "shoe":  (0.76, 0.24, 0.18, 1.0),
        "sole":  (0.92, 0.90, 0.86, 1.0),
        "hat":   (0.16, 0.26, 0.36, 1.0),
        "headgear": "cap",
        "front_panel": False,
        "hoodie_pocket": True,
        "pose": {"lean": 0.05, "head_pitch": 0.02, "head_yaw": -0.20, "arm_l_x": 0.22, "arm_l_z": -0.32, "elb_l_x": 0.58, "arm_r_x": 0.22, "arm_r_z": 0.32, "elb_r_x": 0.58},
    },
    {
        "filename": "npc_spectator_rainjacket.glb",
        "mesh_name": "NpcSpectatorRainjacketMesh",
        "skin": (0.86, 0.68, 0.56, 1.0),
        "hair": (0.36, 0.22, 0.12, 1.0),
        "top":  (0.84, 0.60, 0.14, 1.0),
        "top_rough": 0.42,
        "under": (0.16, 0.22, 0.32, 1.0),
        "pants": (0.14, 0.18, 0.26, 1.0),
        "shoe":  (0.32, 0.20, 0.12, 1.0),
        "sole":  (0.16, 0.14, 0.12, 1.0),
        "hat":   (0.84, 0.60, 0.14, 1.0),
        "headgear": "hood_down",
        "front_panel": False,
        "pose": {"lean": 0.02, "head_pitch": -0.02, "head_yaw": 0.12, "arm_l_x": 0.08, "arm_l_z": -0.36, "elb_l_x": 0.24, "arm_r_x": 0.18, "arm_r_z": 0.34, "elb_r_x": 0.42},
    },
    {
        "filename": "npc_spectator_beanie.glb",
        "mesh_name": "NpcSpectatorBeanieMesh",
        "skin": (0.76, 0.55, 0.42, 1.0),
        "hair": (0.12, 0.09, 0.07, 1.0),
        "top":  (0.20, 0.32, 0.48, 1.0),
        "under": (0.88, 0.84, 0.76, 1.0),
        "pants": (0.18, 0.19, 0.21, 1.0),
        "shoe":  (0.46, 0.32, 0.20, 1.0),
        "sole":  (0.22, 0.18, 0.15, 1.0),
        "hat":   (0.72, 0.30, 0.16, 1.0),
        "headgear": "beanie",
        "front_panel": True,
        "pose": {"lean": 0.03, "head_pitch": 0.00, "head_yaw": -0.14, "arm_l_x": 0.12, "arm_l_z": -0.35, "elb_l_x": 0.28, "arm_r_x": 0.12, "arm_r_z": 0.35, "elb_r_x": 0.28},
    },
]

if __name__ == "__main__":
    for cfg in NPCS:
        build_npc(cfg)
    print("ALL_NPCS_OK")
