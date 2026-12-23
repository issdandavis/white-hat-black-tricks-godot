#!/usr/bin/env python3
"""
Build 3 realistic-proportioned Pacific Northwest coastal street vehicles in Blender 5.3:
  - car_compact_sedan_black.glb  (4.55 m x 1.80 m x 1.47 m, glossy charcoal-black 4-door commuter sedan)
  - truck_coastal_pickup_tan.glb (5.25 m x 1.95 m x 1.78 m, champagne-tan extended-cab coastal pickup)
  - car_sport_coupe_silver.glb   (4.68 m x 1.88 m x 1.35 m, sleek metallic silver 2-door sport coupe)

Separate wheel nodes Wheel_FL, Wheel_FR, Wheel_RL, Wheel_RR at axle pivots for driving/steering.
Authored in meters, +Y up in glTF, tires resting at y=0.
"""
import os, math
import bpy, bmesh
from mathutils import Vector, Euler

TEX_DIR = "/workspace/real-trees-people-cars/textures"
OUT_DIR = "/workspace/real-trees-people-cars/assets/vehicles"
os.makedirs(OUT_DIR, exist_ok=True)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_mat(name, color, roughness=0.35, metallic=0.0, coat=0.0, coat_rough=0.05, emission=None, em_strength=0.0, albedo_file=None, normal_file=None):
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
        bsdf.inputs["Coat Roughness"].default_value = coat_rough
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = em_strength
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    if albedo_file:
        p = os.path.join(TEX_DIR, albedo_file)
        if os.path.exists(p):
            img = bpy.data.images.load(p, check_existing=True)
            img.pack()
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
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
            nmap.inputs["Strength"].default_value = 0.85
            nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def loft_profile_body(name, stations, mat):
    """
    Loft a smooth curved automotive body along longitudinal stations (Blender +Y is front).
    Each station: (y, half_w_bot, half_w_belt, half_w_top, z_bot, z_belt, z_top, crown)
    """
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # 16-point closed symmetric cross-section around each station
    rings = []
    for (y, wb, wm, wt, zb, zm, zt, crown) in stations:
        z_mid_low = zb + (zm - zb) * 0.45
        w_mid_low = max(wb, wm) * 1.015
        z_sh = zm + (zt - zm) * 0.25
        w_sh = wm * 0.96 + wt * 0.04
        pts = [
            Vector((0.0, y, zb)),
            Vector((wb * 0.72, y, zb)),
            Vector((wb, y, zb + 0.06)),
            Vector((w_mid_low, y, z_mid_low)),
            Vector((wm, y, zm)),
            Vector((w_sh, y, z_sh)),
            Vector((wt, y, zt - 0.02)),
            Vector((wt * 0.55, y, zt + crown * 0.7)),
            Vector((0.0, y, zt + crown)),
            Vector((-wt * 0.55, y, zt + crown * 0.7)),
            Vector((-wt, y, zt - 0.02)),
            Vector((-w_sh, y, z_sh)),
            Vector((-wm, y, zm)),
            Vector((-w_mid_low, y, z_mid_low)),
            Vector((-wb, y, zb + 0.06)),
            Vector((-wb * 0.72, y, zb)),
        ]
        rings.append([bm.verts.new(p) for p in pts])

    n_seg = len(rings[0])
    for i in range(len(rings) - 1):
        v0, v1 = i / max(1, len(rings) - 1), (i + 1) / max(1, len(rings) - 1)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f = bm.faces.new((rings[i][j], rings[i][jn], rings[i+1][jn], rings[i+1][j]))
            f.smooth = True
            for lp, uvc in zip(f.loops, [(j/n_seg, v0), ((j+1)/n_seg, v0), ((j+1)/n_seg, v1), (j/n_seg, v1)]):
                lp[uv].uv = uvc

    # Cap front & rear ends smoothly
    for end_idx, flip in ((0, True), (-1, False)):
        ring = rings[end_idx]
        c = sum((v.co for v in ring), Vector()) / n_seg
        cv = bm.verts.new(c)
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f = bm.faces.new((ring[jn], ring[j], cv) if flip else (ring[j], ring[jn], cv))
            f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    return obj

def make_box(name, center, size, mat, rot=(0,0,0), bevel=0.015):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    if bevel > 0.0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size)*0.35), segments=2, affect="EDGES")
    rmat = Euler(rot, "XYZ").to_matrix()
    for v in bm.verts:
        v.co = (rmat @ v.co) + Vector(center)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        f.smooth = True
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x * 1.5 + 0.5, lp.vert.co.z * 1.5 + 0.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    return obj

def make_plate(name, center, size, mat, face_front=True):
    """UV-mapped front/rear license plate quad."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    hw, hh = size[0] * 0.5, size[1] * 0.5
    cx, cy, cz = center
    if face_front:
        v0 = bm.verts.new((cx + hw, cy, cz - hh))
        v1 = bm.verts.new((cx - hw, cy, cz - hh))
        v2 = bm.verts.new((cx - hw, cy, cz + hh))
        v3 = bm.verts.new((cx + hw, cy, cz + hh))
    else:
        v0 = bm.verts.new((cx - hw, cy, cz - hh))
        v1 = bm.verts.new((cx + hw, cy, cz - hh))
        v2 = bm.verts.new((cx + hw, cy, cz + hh))
        v3 = bm.verts.new((cx - hw, cy, cz + hh))
    f = bm.faces.new((v0, v1, v2, v3))
    for lp, uvc in zip(f.loops, [(0,0), (1,0), (1,1), (0,1)]):
        lp[uv].uv = uvc
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    obj.data.materials.append(mat)
    return obj

def make_wheel_node(name, center, radius, width, is_left, m_tire, m_rim, m_brake):
    """Build a detailed separate wheel node (tire + sidewall profile + 5-spoke alloy rim + brake rotor) centered at axle."""
    parts = []
    # 1. Rounded automotive tire (toroidal/beveled profile revolved around X axis)
    tire_mesh = bpy.data.meshes.new(f"{name}_TireMesh")
    tire_obj = bpy.data.objects.new(f"{name}_Tire", tire_mesh)
    bpy.context.collection.objects.link(tire_obj)
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    n_rad = 24
    r_in = radius * 0.60
    r_mid = radius * 0.94
    hw = width * 0.5
    # Cross section (x_local, r_local)
    prof = [
        (-hw * 0.85, r_in),
        (-hw,        r_in + (radius - r_in) * 0.35),
        (-hw * 0.96, r_mid),
        (-hw * 0.78, radius),
        ( hw * 0.78, radius),
        ( hw * 0.96, r_mid),
        ( hw,        r_in + (radius - r_in) * 0.35),
        ( hw * 0.85, r_in),
    ]
    rings = []
    for i in range(n_rad):
        a = 2.0 * math.pi * i / n_rad
        ca, sa = math.cos(a), math.sin(a)
        rings.append([bm.verts.new(Vector((px, pr * ca, pr * sa))) for (px, pr) in prof])
    for i in range(n_rad):
        inext = (i + 1) % n_rad
        for j in range(len(prof)):
            jn = (j + 1) % len(prof)
            f = bm.faces.new((rings[i][j], rings[inext][j], rings[inext][jn], rings[i][jn]))
            f.smooth = True
            for lp, uvc in zip(f.loops, [(j/len(prof), i/n_rad*3), (j/len(prof), (i+1)/n_rad*3), ((j+1)/len(prof), (i+1)/n_rad*3), ((j+1)/len(prof), i/n_rad*3)]):
                lp[uv].uv = uvc
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(tire_mesh); bm.free()
    tire_obj.data.materials.append(m_tire)
    parts.append(tire_obj)

    # 2. Recessed alloy wheel barrel + center hub + 5 sculpted spokes
    side_s = -1.0 if is_left else 1.0
    hub = make_box(f"{name}_Hub", (side_s * hw * 0.55, 0.0, 0.0), (width * 0.45, r_in * 0.45, r_in * 0.45), m_rim, bevel=0.02)
    parts.append(hub)
    # Outer rim lip ring
    rim_mesh = bpy.data.meshes.new(f"{name}_RimMesh")
    rim_obj = bpy.data.objects.new(f"{name}_Rim", rim_mesh)
    bpy.context.collection.objects.link(rim_obj)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=r_in * 1.02, radius2=r_in * 1.02, depth=width * 0.72)
    for v in bm.verts:
        v.co = Vector((v.co.z, v.co.x, v.co.y))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(rim_mesh); bm.free()
    rim_obj.data.materials.append(m_brake)
    for p in rim_obj.data.polygons: p.use_smooth = True
    parts.append(rim_obj)

    # 5 alloy spokes on outer face
    for k in range(5):
        ang = k * (math.tau / 5.0)
        sp_r = r_in * 0.52
        cy, cz = math.cos(ang) * sp_r, math.sin(ang) * sp_r
        sp = make_box(f"{name}_Spoke_{k}", (side_s * hw * 0.74, cy, cz), (0.032, r_in * 0.92, 0.044), m_rim, rot=(ang, 0.0, 0.0), bevel=0.008)
        parts.append(sp)

    # Join wheel parts into single object positioned at axle center
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    w_obj = bpy.context.active_object
    w_obj.name = name
    w_obj.location = Vector(center)
    return w_obj

def build_vehicle(cfg):
    clear_scene()
    m_paint   = make_mat("CarPaint",   cfg["paint"], roughness=0.18, metallic=cfg.get("metallic", 0.65), coat=1.0, coat_rough=0.04)
    m_glass   = make_mat("CarGlass",   (0.05, 0.07, 0.10, 1.0), roughness=0.06, metallic=0.12, coat=1.0, coat_rough=0.02)
    m_trim    = make_mat("DarkTrim",   (0.07, 0.07, 0.08, 1.0), roughness=0.55, metallic=0.10)
    m_chrome  = make_mat("Chrome",     (0.84, 0.86, 0.88, 1.0), roughness=0.14, metallic=0.95)
    m_tire    = make_mat("TireRubber", (0.06, 0.06, 0.065, 1.0), roughness=0.82, normal_file="tire_tread_normal.png")
    m_rim     = make_mat("AlloyRim",   (0.76, 0.78, 0.81, 1.0), roughness=0.22, metallic=0.90)
    m_brake   = make_mat("BrakeDark",  (0.14, 0.14, 0.15, 1.0), roughness=0.45, metallic=0.70)
    m_head    = make_mat("Headlight",  (0.95, 0.97, 1.00, 1.0), roughness=0.08, coat=1.0, emission=(0.95, 0.97, 1.0, 1.0), em_strength=1.2)
    m_amber   = make_mat("AmberMarker",(0.95, 0.52, 0.08, 1.0), roughness=0.16, emission=(0.95, 0.50, 0.08, 1.0), em_strength=0.6)
    m_tail    = make_mat("Taillight",  (0.78, 0.06, 0.06, 1.0), roughness=0.12, coat=1.0, emission=(0.85, 0.08, 0.06, 1.0), em_strength=0.9)
    m_plate   = make_mat("LicensePlate", (1,1,1,1), roughness=0.35, albedo_file="license_plate_wa.png")

    body_parts = []

    # 1. Main curved lower + upper body loft
    body_parts.append(loft_profile_body("LowerBody", cfg["lower_stations"], m_paint))
    if cfg.get("cabin_stations"):
        body_parts.append(loft_profile_body("CabinRoof", cfg["cabin_stations"], m_paint))

    # 2. Recessed dark-tinted greenhouse glass (windshield, rear glass, side windows)
    if cfg.get("glass_stations"):
        body_parts.append(loft_profile_body("GreenhouseGlass", cfg["glass_stations"], m_glass))

    # 3. Flush swept A / B / C Roof Pillars framing the recessed glass (exact endpoint-to-endpoint)
    for idx, (p0, p1, w_pil) in enumerate(cfg["pillars"]):
        for sx in (-1, 1):
            a = Vector((sx * p0[0], p0[1], p0[2]))
            b = Vector((sx * p1[0], p1[1], p1[2]))
            mesh = bpy.data.meshes.new(f"Pillar_{idx}_{sx}")
            obj = bpy.data.objects.new(f"Pillar_{idx}_{sx}", mesh)
            bpy.context.collection.objects.link(obj)
            bm = bmesh.new()
            hx, hy = w_pil * 0.5, 0.042
            v_bot = [
                bm.verts.new(a + Vector((-hx, -hy, 0))), bm.verts.new(a + Vector(( hx, -hy, 0))),
                bm.verts.new(a + Vector(( hx,  hy, 0))), bm.verts.new(a + Vector((-hx,  hy, 0))),
            ]
            v_top = [
                bm.verts.new(b + Vector((-hx, -hy, 0))), bm.verts.new(b + Vector(( hx, -hy, 0))),
                bm.verts.new(b + Vector(( hx,  hy, 0))), bm.verts.new(b + Vector((-hx,  hy, 0))),
            ]
            for j in range(4):
                jn = (j + 1) % 4
                bm.faces.new((v_bot[j], v_bot[jn], v_top[jn], v_top[j])).smooth = True
            bm.faces.new(tuple(reversed(v_bot))).smooth = True
            bm.faces.new(tuple(v_top)).smooth = True
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(mesh); bm.free()
            obj.data.materials.append(m_paint)
            body_parts.append(obj)

    # 4. Pickup truck dark ribbed bedliner & tailgate trim
    if cfg.get("pickup_bed"):
        bx, by, bz, bw, bl, bh = cfg["pickup_bed"]
        body_parts.append(make_box("BedlinerFloor", (0.0, by, bz), (bw, bl, 0.06), m_trim, bevel=0.01))
        for sx in (-1, 1):
            body_parts.append(make_box(f"BedWall_{sx}", (sx * (bw*0.5 + 0.06), by, bz + bh*0.5), (0.14, bl + 0.08, bh), m_paint, bevel=0.02))
        body_parts.append(make_box("Tailgate", (0.0, by - bl*0.5, bz + bh*0.48), (bw + 0.24, 0.12, bh * 0.96), m_paint, bevel=0.02))
        body_parts.append(make_box("TailgateHandle", (0.0, by - bl*0.5 - 0.06, bz + bh*0.76), (0.20, 0.03, 0.06), m_trim, bevel=0.005))

    # 5. Front & Rear Bumpers, Grille, Headlights, Taillights, Mirrors, Handles, Exhaust, Plates
    yf = cfg["y_front"]; yr = cfg["y_rear"]; hw = cfg["half_w"]
    zf = cfg["z_front_mid"]; zr = cfg["z_rear_mid"]

    # Front lower splitter / bumper trim & recessed dark grille with chrome surround
    body_parts.append(make_box("FrontLowerBumper", (0.0, yf - 0.04, cfg["z_bot"] + 0.09), (hw * 1.88, 0.24, 0.18), m_trim, bevel=0.03))
    body_parts.append(make_box("FrontGrille", (0.0, yf + 0.01, zf), (hw * 0.98, 0.08, cfg["grille_h"]), m_trim, bevel=0.015))
    body_parts.append(make_box("GrilleTrimTop", (0.0, yf + 0.03, zf + cfg["grille_h"]*0.5), (hw * 1.02, 0.04, 0.024), m_chrome, bevel=0.006))
    body_parts.append(make_box("GrilleTrimBot", (0.0, yf + 0.03, zf - cfg["grille_h"]*0.5), (hw * 0.96, 0.04, 0.022), m_chrome, bevel=0.006))
    # Rear bumper & dual exhaust tips
    body_parts.append(make_box("RearLowerBumper", (0.0, yr + 0.02, cfg["z_bot"] + 0.11), (hw * 1.90, 0.22, 0.20), m_trim, bevel=0.03))
    for sx in (-1, 1):
        body_parts.append(make_box(f"Exhaust_{sx}", (sx * hw * 0.56, yr - 0.08, cfg["z_bot"] + 0.05), (0.085, 0.14, 0.065), m_chrome, bevel=0.018))

    # Sculpted Headlights + Amber Side Markers + Red Taillights
    for sx in (-1, 1):
        body_parts.append(make_box(f"Headlight_{sx}", (sx * hw * 0.72, yf - 0.02, zf + cfg["grille_h"]*0.22), (hw * 0.42, 0.16, 0.11), m_head, rot=(0.0, 0.0, -sx * 0.18), bevel=0.025))
        body_parts.append(make_box(f"AmberMarker_{sx}", (sx * hw * 0.93, yf - 0.14, zf + cfg["grille_h"]*0.18), (0.05, 0.14, 0.07), m_amber, bevel=0.012))
        body_parts.append(make_box(f"Taillight_{sx}", (sx * hw * 0.72, yr + 0.02, zr), (hw * 0.46, 0.12, 0.12), m_tail, rot=(0.0, 0.0, sx * 0.14), bevel=0.02))

    # Side-view mirrors on stalks + Door handles
    ym = cfg["y_mirror"]; zm = cfg["z_mirror"]
    for sx in (-1, 1):
        body_parts.append(make_box(f"MirrorStalk_{sx}", (sx * (hw * 0.96), ym, zm), (0.14, 0.06, 0.04), m_trim, bevel=0.008))
        body_parts.append(make_box(f"MirrorHousing_{sx}", (sx * (hw * 1.07), ym - 0.02, zm + 0.03), (0.17, 0.11, 0.10), m_paint, bevel=0.025))
        for yh in cfg["door_handles_y"]:
            body_parts.append(make_box(f"Handle_{sx}_{yh:.1f}", (sx * (hw * 1.005), yh, cfg["z_handle"]), (0.03, 0.14, 0.032), m_chrome, bevel=0.006))

    # Optional rear lip spoiler (sport coupe)
    if cfg.get("spoiler"):
        body_parts.append(make_box("RearSpoiler", (0.0, yr + 0.14, zr + 0.16), (hw * 1.66, 0.16, 0.045), m_paint, rot=(0.14, 0.0, 0.0), bevel=0.012))

    # Wheel-well dark arches / fender liners + optional black offroad fender flares (pickup)
    wr = cfg["wheel_r"]; ww = cfg["wheel_w"]; wx = cfg["wheel_x"]
    for wy in (cfg["y_axle_f"], cfg["y_axle_r"]):
        for sx in (-1, 1):
            body_parts.append(make_box(f"WheelWell_{sx}_{wy:.1f}", (sx * (wx - 0.06), wy, wr + 0.05), (ww * 1.15, wr * 2.15, wr * 1.25), m_trim, bevel=0.08))

    # Front & Rear License Plates
    body_parts.append(make_plate("PlateFront", (0.0, yf + 0.075, cfg["z_bot"] + 0.16), (0.31, 0.155), m_plate, face_front=True))
    body_parts.append(make_plate("PlateRear",  (0.0, yr - 0.095, cfg["z_bot"] + 0.34), (0.31, 0.155), m_plate, face_front=False))

    # Join all chassis parts into single clean Body mesh
    bpy.ops.object.select_all(action="DESELECT")
    for p in body_parts: p.select_set(True)
    bpy.context.view_layer.objects.active = body_parts[0]
    bpy.ops.object.join()
    chassis = bpy.context.active_object
    chassis.name = cfg["chassis_name"]

    # 6. Separate Wheel Nodes (Wheel_FL, Wheel_FR, Wheel_RL, Wheel_RR) resting on z=0
    make_wheel_node("Wheel_FL", (-wx, cfg["y_axle_f"], wr), wr, ww, True,  m_tire, m_rim, m_brake)
    make_wheel_node("Wheel_FR", ( wx, cfg["y_axle_f"], wr), wr, ww, False, m_tire, m_rim, m_brake)
    make_wheel_node("Wheel_RL", (-wx, cfg["y_axle_r"], wr), wr, ww, True,  m_tire, m_rim, m_brake)
    make_wheel_node("Wheel_RR", ( wx, cfg["y_axle_r"], wr), wr, ww, False, m_tire, m_rim, m_brake)

    out_path = os.path.join(OUT_DIR, cfg["filename"])
    bpy.ops.export_scene.gltf(
        filepath=out_path, export_format="GLB", use_selection=False,
        export_apply=True, export_texcoords=True, export_normals=True, export_materials="EXPORT"
    )
    total_tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == "MESH")
    print(f"Exported {cfg['filename']} ({total_tris} tris, 4 wheel nodes)")

VEHICLES = [
    # 1. Glossy Metallic Charcoal-Black 4-Door Compact Sedan (4.55m x 1.80m x 1.47m)
    {
        "filename": "car_compact_sedan_black.glb",
        "chassis_name": "SedanBody",
        "paint": (0.045, 0.048, 0.056, 1.0), "metallic": 0.72,
        "y_front": 2.26, "y_rear": -2.26, "half_w": 0.89, "z_bot": 0.21,
        "z_front_mid": 0.54, "grille_h": 0.24, "z_rear_mid": 0.82,
        "y_mirror": 0.62, "z_mirror": 0.94, "z_handle": 0.84, "door_handles_y": [0.15, -0.78],
        "wheel_r": 0.33, "wheel_w": 0.23, "wheel_x": 0.83, "y_axle_f": 1.38, "y_axle_r": -1.34,
        "lower_stations": [
            (-2.26, 0.68, 0.80, 0.72, 0.26, 0.66, 0.88, 0.03),
            (-2.05, 0.80, 0.89, 0.80, 0.22, 0.72, 0.95, 0.04),
            (-1.35, 0.85, 0.90, 0.82, 0.21, 0.76, 0.96, 0.04),
            ( 0.00, 0.85, 0.90, 0.83, 0.21, 0.76, 0.95, 0.03),
            ( 0.88, 0.85, 0.90, 0.82, 0.21, 0.75, 0.93, 0.04),
            ( 1.55, 0.83, 0.88, 0.78, 0.21, 0.70, 0.84, 0.04),
            ( 2.08, 0.76, 0.83, 0.70, 0.22, 0.60, 0.72, 0.03),
            ( 2.26, 0.62, 0.72, 0.60, 0.25, 0.50, 0.62, 0.02),
        ],
        "cabin_stations": [
            (-1.06, 0.63, 0.64, 0.62, 1.38, 1.41, 1.43, 0.03),
            (-0.15, 0.64, 0.65, 0.63, 1.40, 1.43, 1.46, 0.04),
            ( 0.44, 0.63, 0.64, 0.62, 1.37, 1.40, 1.42, 0.03),
        ],
        "glass_stations": [
            (-1.58, 0.77, 0.74, 0.65, 0.95, 1.04, 1.08, 0.01),
            (-1.00, 0.79, 0.75, 0.65, 0.96, 1.22, 1.39, 0.03),
            (-0.15, 0.80, 0.76, 0.66, 0.96, 1.24, 1.41, 0.03),
            ( 0.40, 0.79, 0.75, 0.65, 0.95, 1.22, 1.38, 0.03),
            ( 1.04, 0.78, 0.74, 0.65, 0.93, 1.02, 1.04, 0.01),
        ],
        "pillars": [
            ((0.71, 0.96, 0.94), (0.61, 0.40, 1.41), 0.065),
            ((0.73, -0.15, 0.95), (0.62, -0.18, 1.44), 0.075),
            ((0.71, -1.48, 0.95), (0.61, -0.98, 1.41), 0.095),
        ],
    },
    # 2. Warm Champagne-Tan Coastal Pickup Truck (5.25m x 1.95m x 1.78m)
    {
        "filename": "truck_coastal_pickup_tan.glb",
        "chassis_name": "PickupBody",
        "paint": (0.68, 0.59, 0.46, 1.0), "metallic": 0.48,
        "y_front": 2.60, "y_rear": -2.60, "half_w": 0.96, "z_bot": 0.34,
        "z_front_mid": 0.78, "grille_h": 0.38, "z_rear_mid": 0.88,
        "y_mirror": 0.86, "z_mirror": 1.18, "z_handle": 1.04, "door_handles_y": [0.28, -0.35],
        "wheel_r": 0.42, "wheel_w": 0.28, "wheel_x": 0.89, "y_axle_f": 1.66, "y_axle_r": -1.56,
        "lower_stations": [
            (-2.60, 0.86, 0.95, 0.92, 0.38, 0.74, 1.02, 0.02),
            (-2.35, 0.90, 0.97, 0.94, 0.34, 0.82, 1.12, 0.02),
            (-0.62, 0.90, 0.97, 0.94, 0.34, 0.84, 1.16, 0.02),
            ( 1.08, 0.90, 0.97, 0.93, 0.34, 0.86, 1.16, 0.03),
            ( 1.85, 0.88, 0.96, 0.90, 0.34, 0.85, 1.13, 0.04),
            ( 2.46, 0.84, 0.93, 0.86, 0.36, 0.80, 1.06, 0.03),
            ( 2.60, 0.74, 0.84, 0.78, 0.38, 0.72, 0.96, 0.02),
        ],
        "cabin_stations": [
            (-0.64, 0.78, 0.79, 0.76, 1.69, 1.73, 1.76, 0.03),
            ( 0.05, 0.78, 0.79, 0.76, 1.70, 1.74, 1.78, 0.03),
            ( 0.74, 0.77, 0.78, 0.75, 1.68, 1.72, 1.74, 0.03),
        ],
        "glass_stations": [
            (-0.58, 0.92, 0.88, 0.78, 1.18, 1.48, 1.71, 0.02),
            ( 0.05, 0.92, 0.88, 0.78, 1.18, 1.50, 1.73, 0.02),
            ( 0.70, 0.91, 0.87, 0.77, 1.18, 1.48, 1.70, 0.02),
            ( 1.22, 0.90, 0.87, 0.79, 1.16, 1.23, 1.25, 0.01),
        ],
        "pillars": [
            ((0.83, 1.16, 1.16), (0.74, 0.70, 1.73), 0.075),
            ((0.85, 0.05, 1.16), (0.75, 0.02, 1.75), 0.085),
            ((0.85, -0.58, 1.16), (0.75, -0.58, 1.74), 0.105),
        ],
        "pickup_bed": (0.0, -1.62, 0.74, 1.62, 1.92, 0.44),
    },
    # 3. Sleek Metallic Silver 2-Door Sport Coupe (4.68m x 1.88m x 1.35m)
    {
        "filename": "car_sport_coupe_silver.glb",
        "chassis_name": "CoupeBody",
        "paint": (0.74, 0.77, 0.81, 1.0), "metallic": 0.86,
        "y_front": 2.34, "y_rear": -2.32, "half_w": 0.93, "z_bot": 0.17,
        "z_front_mid": 0.46, "grille_h": 0.22, "z_rear_mid": 0.78,
        "y_mirror": 0.56, "z_mirror": 0.88, "z_handle": 0.80, "door_handles_y": [-0.18],
        "wheel_r": 0.34, "wheel_w": 0.26, "wheel_x": 0.86, "y_axle_f": 1.42, "y_axle_r": -1.36,
        "spoiler": True,
        "lower_stations": [
            (-2.32, 0.72, 0.85, 0.78, 0.22, 0.62, 0.86, 0.03),
            (-2.02, 0.86, 0.94, 0.86, 0.18, 0.68, 0.92, 0.04),
            (-1.25, 0.89, 0.95, 0.88, 0.17, 0.72, 0.93, 0.04),
            ( 0.00, 0.88, 0.94, 0.86, 0.17, 0.71, 0.90, 0.03),
            ( 0.92, 0.88, 0.94, 0.85, 0.17, 0.69, 0.86, 0.04),
            ( 1.68, 0.86, 0.92, 0.80, 0.17, 0.62, 0.76, 0.04),
            ( 2.16, 0.78, 0.86, 0.72, 0.18, 0.50, 0.63, 0.03),
            ( 2.34, 0.64, 0.74, 0.62, 0.20, 0.42, 0.52, 0.02),
        ],
        "cabin_stations": [
            (-1.08, 0.63, 0.64, 0.62, 1.26, 1.29, 1.31, 0.03),
            (-0.22, 0.64, 0.65, 0.63, 1.29, 1.32, 1.35, 0.04),
            ( 0.38, 0.62, 0.63, 0.61, 1.25, 1.28, 1.30, 0.03),
        ],
        "glass_stations": [
            (-1.74, 0.81, 0.76, 0.65, 0.92, 0.98, 1.01, 0.01),
            (-1.02, 0.82, 0.76, 0.64, 0.92, 1.12, 1.27, 0.03),
            (-0.22, 0.83, 0.77, 0.65, 0.91, 1.16, 1.30, 0.03),
            ( 0.34, 0.81, 0.75, 0.64, 0.89, 1.12, 1.26, 0.03),
            ( 1.02, 0.80, 0.74, 0.65, 0.87, 0.94, 0.96, 0.01),
        ],
        "pillars": [
            ((0.73, 0.94, 0.88), (0.60, 0.34, 1.28), 0.062),
            ((0.75, -0.35, 0.90), (0.61, -0.38, 1.31), 0.068),
            ((0.73, -1.60, 0.91), (0.60, -1.00, 1.28), 0.095),
        ],
    },
]

if __name__ == "__main__":
    for cfg in VEHICLES:
        build_vehicle(cfg)
    print("ALL_VEHICLES_OK")