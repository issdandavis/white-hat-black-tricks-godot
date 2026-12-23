#!/usr/bin/env python3
"""
Build 3 genuinely realistic branching Pacific Northwest trees in Blender 5.3:
  - douglas_fir.glb   (~11.5 m tall, tapered trunk + root flare + woody limbs + curved alpha-cutout needle bough cards)
  - blossom_alder.glb (~6.0 m tall, gnarled spreading dark bark trunk/limbs + airy cherry-blossom branch cards)
  - coastal_maple.glb (~8.2 m tall, spreading deciduous PNW maple + layered green maple leaf cards)
"""
import os, math, random
import bpy, bmesh
from mathutils import Vector

TEX_DIR = "/workspace/real-trees-people-cars/textures"
BARK_DIR = "/workspace/real-trees-people-cars/textures"
OUT_DIR = "/workspace/real-trees-people-cars/assets/foliage"
os.makedirs(OUT_DIR, exist_ok=True)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def make_bark_material(name, tint=(0.85, 0.78, 0.72, 1.0), uv_scale=2.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (uv_scale, uv_scale, uv_scale)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    alb_p = os.path.join(BARK_DIR, "pine_bark_albedo.jpg")
    nrm_p = os.path.join(BARK_DIR, "pine_bark_normal_gl.jpg")
    rgh_p = os.path.join(BARK_DIR, "pine_bark_roughness.jpg")
    if os.path.exists(alb_p):
        img = bpy.data.images.load(alb_p, check_existing=True)
        img.pack()
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs["B"].default_value = tint
        nt.links.new(tex.outputs["Color"], mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.28 * tint[0], 0.20 * tint[1], 0.14 * tint[2], 1.0)
    if os.path.exists(nrm_p):
        img_n = bpy.data.images.load(nrm_p, check_existing=True)
        img_n.colorspace_settings.name = "Non-Color"
        img_n.pack()
        tex_n = nt.nodes.new("ShaderNodeTexImage")
        tex_n.image = img_n
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 1.15
        nt.links.new(mp.outputs["Vector"], tex_n.inputs["Vector"])
        nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if os.path.exists(rgh_p):
        img_r = bpy.data.images.load(rgh_p, check_existing=True)
        img_r.colorspace_settings.name = "Non-Color"
        img_r.pack()
        tex_r = nt.nodes.new("ShaderNodeTexImage")
        tex_r.image = img_r
        nt.links.new(mp.outputs["Vector"], tex_r.inputs["Vector"])
        nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    return mat

def make_foliage_card_material(name, rgba_file, normal_file=None, rough_file=None, roughness_val=0.68):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.use_backface_culling = False
    if hasattr(mat, "blend_method"):
        mat.blend_method = "CLIP"
    if hasattr(mat, "alpha_threshold"):
        mat.alpha_threshold = 0.45
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness_val
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    alb_p = os.path.join(TEX_DIR, rgba_file)
    img = bpy.data.images.load(alb_p, check_existing=True)
    img.pack()
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    if normal_file:
        nrm_p = os.path.join(TEX_DIR, normal_file)
        if os.path.exists(nrm_p):
            img_n = bpy.data.images.load(nrm_p, check_existing=True)
            img_n.colorspace_settings.name = "Non-Color"
            img_n.pack()
            tex_n = nt.nodes.new("ShaderNodeTexImage")
            tex_n.image = img_n
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = 0.75
            nt.links.new(tex_n.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    if rough_file:
        rgh_p = os.path.join(TEX_DIR, rough_file)
        if os.path.exists(rgh_p):
            img_r = bpy.data.images.load(rgh_p, check_existing=True)
            img_r.colorspace_settings.name = "Non-Color"
            img_r.pack()
            tex_r = nt.nodes.new("ShaderNodeTexImage")
            tex_r.image = img_r
            nt.links.new(tex_r.outputs["Color"], bsdf.inputs["Roughness"])
    return mat

def add_tube_to_bm(bm, uv_layer, pts, radii, segs=8, root_flare=False, v_scale=0.6):
    rings = []
    v_acc = 0.0
    for i, (p, r) in enumerate(zip(pts, radii)):
        if i > 0:
            v_acc += (p - pts[i - 1]).length * v_scale
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == len(pts) - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        ref = Vector((1.0, 0.0, 0.0)) if abs(tang.z) > 0.92 else Vector((0.0, 0.0, 1.0))
        side = tang.cross(ref).normalized()
        up = side.cross(tang).normalized()
        ring = []
        for j in range(segs):
            ang = 2.0 * math.pi * j / segs
            rf = 1.0
            if root_flare and i <= 2:
                flare_t = (2 - i) / 2.0
                rf = 1.0 + 0.34 * flare_t * (0.5 + 0.5 * math.cos(5.0 * ang + 0.4))
            offset = (side * math.cos(ang) + up * math.sin(ang)) * (r * rf)
            ring.append(bm.verts.new(p + offset))
        rings.append((ring, v_acc))
    for i in range(len(rings) - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for j in range(segs):
            jn = (j + 1) % segs
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            f.smooth = True
            u0, u1 = j / segs, (j + 1) / segs
            for lp, uv in zip(f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                lp[uv_layer].uv = uv
    tip_ring = rings[-1][0]
    tip_c = bm.verts.new(pts[-1])
    for j in range(segs):
        jn = (j + 1) % segs
        f = bm.faces.new((tip_ring[j], tip_ring[jn], tip_c))
        f.smooth = True

def add_curved_card_to_bm(bm, uv_layer, origin, direction, up_hint, width, length, droop=0.18, cup=0.12):
    fwd = direction.normalized()
    right = fwd.cross(up_hint)
    if right.length < 1e-4:
        right = fwd.cross(Vector((1.0, 0.0, 0.0)))
    right.normalize()
    up = right.cross(fwd).normalized()
    grid = []
    us = [0.0, 0.5, 1.0]
    vs = [0.0, 0.5, 1.0]
    for rv, v_frac in enumerate(vs):
        row = []
        z_curve = math.sin(v_frac * math.pi) * (droop * 0.45) - (v_frac * v_frac) * droop
        for cu, u_frac in enumerate(us):
            x_off = (u_frac - 0.5) * width
            cup_off = -abs(u_frac - 0.5) * 2.0 * cup * width * 0.35
            pos = origin + fwd * (v_frac * length) + right * x_off + up * (z_curve * length + cup_off)
            row.append(bm.verts.new(pos))
        grid.append(row)
    for rv in range(2):
        for cu in range(2):
            v00 = grid[rv][cu]
            v10 = grid[rv][cu + 1]
            v11 = grid[rv + 1][cu + 1]
            v01 = grid[rv + 1][cu]
            f = bm.faces.new((v00, v10, v11, v01))
            f.smooth = True
            uvs = [(us[cu], vs[rv]), (us[cu + 1], vs[rv]), (us[cu + 1], vs[rv + 1]), (us[cu], vs[rv + 1])]
            for lp, uv in zip(f.loops, uvs):
                lp[uv_layer].uv = uv

def finalize_and_export(wood_bm, card_bm, bark_mat, leaf_mat, name_prefix, out_glb):
    wood_mesh = bpy.data.meshes.new(f"{name_prefix}_Trunk")
    bmesh.ops.recalc_face_normals(wood_bm, faces=wood_bm.faces)
    wood_bm.to_mesh(wood_mesh)
    wood_bm.free()
    wood_obj = bpy.data.objects.new(f"{name_prefix}_Trunk", wood_mesh)
    wood_obj.data.materials.append(bark_mat)
    bpy.context.collection.objects.link(wood_obj)
    card_mesh = bpy.data.meshes.new(f"{name_prefix}_Foliage")
    bmesh.ops.recalc_face_normals(card_bm, faces=card_bm.faces)
    card_bm.to_mesh(card_mesh)
    card_bm.free()
    card_obj = bpy.data.objects.new(f"{name_prefix}_Foliage", card_mesh)
    card_obj.data.materials.append(leaf_mat)
    bpy.context.collection.objects.link(card_obj)
    bpy.ops.export_scene.gltf(
        filepath=out_glb, export_format="GLB", use_selection=False,
        export_apply=True, export_texcoords=True, export_normals=True, export_materials="EXPORT"
    )
    w_tris = sum(len(p.vertices) - 2 for p in wood_mesh.polygons)
    c_tris = sum(len(p.vertices) - 2 for p in card_mesh.polygons)
    print(f"Exported {os.path.basename(out_glb)} (wood={w_tris} tris, foliage_cards={c_tris} tris)")

def build_douglas_fir():
    clear_scene()
    rng = random.Random(701)
    bark_mat = make_bark_material("DouglasFirBark", tint=(0.76, 0.66, 0.58, 1.0), uv_scale=2.2)
    leaf_mat = make_foliage_card_material("DouglasFirNeedles", "douglas_fir_bough_rgba.png", "douglas_fir_bough_normal.png", "douglas_fir_bough_rough.png", 0.72)
    wood_bm = bmesh.new(); wood_uv = wood_bm.loops.layers.uv.new("UVMap")
    card_bm = bmesh.new(); card_uv = card_bm.loops.layers.uv.new("UVMap")
    H = 11.5; n_seg = 16
    trunk_pts = []; trunk_r = []
    for i in range(n_seg + 1):
        t = i / n_seg; z = t * H
        trunk_pts.append(Vector((0.14 * math.sin(t * math.pi * 1.3), 0.10 * math.cos(t * math.pi * 1.1) * t, z)))
        r = 0.44 if i == 0 else (0.34 * ((1.0 - t) ** 0.78) + 0.025)
        trunk_r.append(r)
    add_tube_to_bm(wood_bm, wood_uv, trunk_pts, trunk_r, segs=10, root_flare=True, v_scale=0.55)
    def trunk_at(z_val):
        t = max(0.0, min(1.0, z_val / H)); idx = t * n_seg; i0 = min(n_seg - 1, int(idx))
        return trunk_pts[i0].lerp(trunk_pts[i0 + 1], idx - i0)
    for k in range(5):
        z = rng.uniform(1.25, 2.35); ang = k * 1.35 + rng.uniform(-0.3, 0.3); p0 = trunk_at(z)
        d = Vector((math.cos(ang), math.sin(ang), rng.uniform(-0.35, -0.10))).normalized()
        stub_len = rng.uniform(0.35, 0.65)
        add_tube_to_bm(wood_bm, wood_uv, [p0, p0 + d * (stub_len * 0.5), p0 + d * stub_len], [0.045, 0.030, 0.012], segs=5)
    tiers = 15
    for ti in range(tiers):
        frac = ti / max(1, tiers - 1); z_base = 2.3 + frac * 8.3
        crown_env = (1.0 - frac) ** 0.85 * (0.78 + 0.35 * math.sin(frac * math.pi * 1.4))
        n_limbs = int(round(6 - 2.5 * frac)) + rng.randint(0, 1)
        base_az = ti * 0.87 + rng.uniform(-0.2, 0.2)
        for li in range(n_limbs):
            az = base_az + (li / n_limbs) * math.tau + rng.uniform(-0.24, 0.24)
            z = z_base + rng.uniform(-0.22, 0.22); p0 = trunk_at(z)
            limb_len = max(0.55, (2.65 * crown_env) * rng.uniform(0.75, 1.22))
            pitch_start = -0.22 * (1.0 - frac) + 0.26 * frac + rng.uniform(-0.08, 0.08)
            dir_xy = Vector((math.cos(az), math.sin(az), 0.0))
            p1 = p0 + dir_xy * (limb_len * 0.42) + Vector((0, 0, limb_len * pitch_start * 0.55))
            p2 = p0 + dir_xy * (limb_len * 0.78) + Vector((0, 0, limb_len * (pitch_start - 0.10 * (1.0 - frac))))
            p3 = p0 + dir_xy * limb_len + Vector((0, 0, limb_len * (pitch_start + 0.06)))
            r0 = max(0.022, 0.068 * (1.0 - 0.65 * frac))
            add_tube_to_bm(wood_bm, wood_uv, [p0, p1, p2, p3], [r0, r0 * 0.72, r0 * 0.45, 0.012], segs=6)
            n_cards = 4 if limb_len > 1.4 else 3
            for ci in range(n_cards):
                cf = (ci + 0.35) / n_cards
                cp = p0.lerp(p1, cf * 2.0) if cf < 0.5 else p1.lerp(p3, (cf - 0.5) * 2.0)
                card_len = max(0.65, limb_len * rng.uniform(0.46, 0.68))
                card_w = card_len * rng.uniform(0.78, 1.05)
                c_dir = (dir_xy + Vector((rng.uniform(-0.22, 0.22), rng.uniform(-0.22, 0.22), rng.uniform(-0.24, 0.12)))).normalized()
                add_curved_card_to_bm(card_bm, card_uv, cp, c_dir, Vector((0, 0, 1)), card_w, card_len, droop=0.22, cup=0.22)
                side_vec = Vector((-math.sin(az), math.cos(az), 0.0))
                tilt_up = (Vector((0, 0, 1)) + side_vec * rng.choice([-0.75, 0.75])).normalized()
                c_dir2 = (dir_xy * 0.85 + side_vec * rng.uniform(-0.45, 0.45) + Vector((0, 0, rng.uniform(-0.18, 0.18)))).normalized()
                add_curved_card_to_bm(card_bm, card_uv, cp, c_dir2, tilt_up, card_w * 0.88, card_len * 0.88, droop=0.18, cup=0.18)
    top_p = trunk_at(H - 0.85)
    for k in range(6):
        az = k * (math.tau / 6.0) + rng.uniform(-0.2, 0.2)
        d = Vector((math.cos(az) * 0.45, math.sin(az) * 0.45, 0.88)).normalized()
        add_curved_card_to_bm(card_bm, card_uv, top_p, d, Vector((math.cos(az), math.sin(az), 0.0)), 0.72, 1.05, droop=0.08, cup=0.15)
    finalize_and_export(wood_bm, card_bm, bark_mat, leaf_mat, "DouglasFir", os.path.join(OUT_DIR, "douglas_fir.glb"))

def build_deciduous_tree(filename, name_prefix, height, spread, bark_tint, rgba_tex, nrm_tex, rgh_tex, seed, n_primary=6, cards_per_tip=6):
    clear_scene()
    rng = random.Random(seed)
    bark_mat = make_bark_material(f"{name_prefix}Bark", tint=bark_tint, uv_scale=2.0)
    leaf_mat = make_foliage_card_material(f"{name_prefix}Leaves", rgba_tex, nrm_tex, rgh_tex, 0.66)
    wood_bm = bmesh.new(); wood_uv = wood_bm.loops.layers.uv.new("UVMap")
    card_bm = bmesh.new(); card_uv = card_bm.loops.layers.uv.new("UVMap")
    fork_z = height * 0.31; r_base = height * 0.042
    trunk_pts = [
        Vector((0.0, 0.0, 0.0)),
        Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), fork_z * 0.35)),
        Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), fork_z * 0.72)),
        Vector((rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), fork_z)),
    ]
    trunk_r = [r_base * 1.38, r_base * 1.02, r_base * 0.88, r_base * 0.78]
    add_tube_to_bm(wood_bm, wood_uv, trunk_pts, trunk_r, segs=10, root_flare=True, v_scale=0.6)
    fork_p = trunk_pts[-1]; twig_tips = []
    for i in range(n_primary):
        az = (i / n_primary) * math.tau + rng.uniform(-0.28, 0.28)
        elev = rng.uniform(0.48, 0.88) if i < n_primary - 1 else rng.uniform(1.05, 1.28)
        plen = height * rng.uniform(0.36, 0.48)
        d0 = Vector((math.cos(az) * math.cos(elev), math.sin(az) * math.cos(elev), math.sin(elev))).normalized()
        p0 = fork_p - Vector((0, 0, rng.uniform(0.0, 0.18)))
        p1 = p0 + d0 * (plen * 0.48) + Vector((rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0.12))
        d_out = (d0 + Vector((math.cos(az) * 0.35, math.sin(az) * 0.35, -0.08))).normalized()
        p2 = p1 + d_out * (plen * 0.55)
        r_p = r_base * rng.uniform(0.44, 0.56)
        add_tube_to_bm(wood_bm, wood_uv, [p0, p1, p2], [r_p, r_p * 0.68, r_p * 0.42], segs=7)
        for j in range(4):
            s_origin = p1.lerp(p2, 0.35 + 0.65 * (j / 3.0))
            s_az = az + rng.uniform(-0.95, 0.95); s_elev = rng.uniform(0.18, 0.78)
            slen = spread * rng.uniform(0.28, 0.44)
            sd = Vector((math.cos(s_az) * math.cos(s_elev), math.sin(s_az) * math.cos(s_elev), math.sin(s_elev))).normalized()
            sp1 = s_origin + sd * (slen * 0.52)
            sp2 = sp1 + (sd + Vector((0, 0, rng.uniform(-0.22, 0.16)))).normalized() * (slen * 0.52)
            r_s = r_p * 0.42
            add_tube_to_bm(wood_bm, wood_uv, [s_origin, sp1, sp2], [r_s, r_s * 0.62, 0.015], segs=5)
            twig_tips.append((sp1, sd, slen * 0.85))
            twig_tips.append((sp2, (sp2 - sp1).normalized(), slen))
    for tip_p, tip_d, scale_ref in twig_tips:
        for k in range(cards_per_tip):
            ang = rng.uniform(0, math.tau); elev = rng.uniform(-0.35, 0.65)
            c_dir = (tip_d * 0.45 + Vector((math.cos(ang) * math.cos(elev), math.sin(ang) * math.cos(elev), math.sin(elev))) * 0.75).normalized()
            c_orig = tip_p + Vector((rng.uniform(-0.35, 0.35), rng.uniform(-0.35, 0.35), rng.uniform(-0.25, 0.28)))
            card_len = max(0.85, scale_ref * rng.uniform(0.72, 1.15))
            card_w = card_len * rng.uniform(0.85, 1.12)
            up_v = Vector((rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55), 1.0)).normalized()
            add_curved_card_to_bm(card_bm, card_uv, c_orig, c_dir, up_v, card_w, card_len, droop=0.16, cup=0.20)
    finalize_and_export(wood_bm, card_bm, bark_mat, leaf_mat, name_prefix, os.path.join(OUT_DIR, filename))

if __name__ == "__main__":
    build_douglas_fir()
    build_deciduous_tree("blossom_alder.glb", "BlossomAlder", 6.0, 4.8, (0.48, 0.38, 0.36, 1.0), "blossom_branch_rgba.png", "blossom_branch_normal.png", "blossom_branch_rough.png", 802, n_primary=6, cards_per_tip=5)
    build_deciduous_tree("coastal_maple.glb", "CoastalMaple", 8.2, 6.2, (0.65, 0.60, 0.52, 1.0), "coastal_alder_maple_rgba.png", "coastal_alder_maple_normal.png", "coastal_alder_maple_rough.png", 903, n_primary=6, cards_per_tip=6)
    print("ALL_TREES_OK")