
import bpy, bmesh, math, os
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
import numpy as np

OUT_DIR = "/workspace/jules-mara-mesh-upgrade/exports"
TEX_DIR = "/workspace/jules-mara-mesh-upgrade/textures"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)

def generate_stylized_eye_texture(filepath, iris_outer_rgb, iris_mid_rgb, iris_inner_rgb):
    """Generate crisp 1024x512 eye texture matching Blender UV (V=1.0 front pole, V=0.0 back pole).
    In PNG row 0 is top = V=1.0 (front pole -Y), row H-1 is bottom = V=0.0 (back pole +Y)."""
    W, H = 1024, 512
    img = np.zeros((H, W, 4), dtype=np.float32)
    img[:, :, 3] = 1.0

    # V in Blender space: row 0 -> V=1.0, row H-1 -> V=0.0
    v = np.linspace(1.0, 0.0, H, dtype=np.float32)[:, None]  # (H, 1)
    u = np.linspace(0.0, 1.0, W, dtype=np.float32)[None, :]  # (1, W)

    # Radial fiber pattern along U
    theta = u * 2.0 * math.pi
    fibers = (
        0.5
        + 0.22 * np.sin(theta * 36.0 + 0.4)
        + 0.16 * np.sin(theta * 73.0 + 1.7)
        + 0.12 * np.sin(theta * 119.0 + 2.9)
    )
    fibers = np.clip(fibers, 0.0, 1.0)

    # Regions in V:
    # 0.935 .. 1.000 : crisp dark pupil
    # 0.795 .. 0.935 : rich stylized iris (slightly larger for clear readability at cutscene distance)
    # 0.775 .. 0.795 : soft limbal transition into warm off-white sclera
    # 0.000 .. 0.775 : warm natural off-white sclera with very soft shading toward back
    sclera = np.array([0.89, 0.87, 0.84], dtype=np.float32)
    sclera_back = np.array([0.82, 0.76, 0.73], dtype=np.float32)
    pupil_col = np.array([0.025, 0.02, 0.025], dtype=np.float32)
    limbal_col = np.array(iris_outer_rgb, dtype=np.float32) * 0.45
    outer_col = np.array(iris_outer_rgb, dtype=np.float32)
    mid_col = np.array(iris_mid_rgb, dtype=np.float32)
    inner_col = np.array(iris_inner_rgb, dtype=np.float32)

    # Base sclera
    t_back = np.clip((0.775 - v) / 0.775, 0.0, 1.0)
    rgb = sclera * (1.0 - 0.5 * t_back)[:, :, None] + sclera_back * (0.5 * t_back)[:, :, None]
    # Broadcast to (H, W, 3)
    rgb = np.broadcast_to(rgb, (H, W, 3)).copy()

    # Subtle sclera shadow just outside limbal ring (0.75..0.795)
    t_shad = np.clip((v - 0.74) / 0.055, 0.0, 1.0)
    rgb = rgb * (1.0 - 0.14 * t_shad[:, :, None])

    # Iris gradient (0.795..0.935)
    # t_iris = 0 at outer edge (0.795), 1 at pupil edge (0.935)
    t_iris = np.clip((v - 0.795) / (0.935 - 0.795), 0.0, 1.0)
    # Mix outer -> mid -> inner
    iris_base = np.where(
        t_iris[:, :, None] < 0.55,
        outer_col * (1.0 - t_iris[:, :, None] / 0.55) + mid_col * (t_iris[:, :, None] / 0.55),
        mid_col * (1.0 - (t_iris[:, :, None] - 0.55) / 0.45) + inner_col * ((t_iris[:, :, None] - 0.55) / 0.45),
    )
    # Apply radial fiber modulation
    iris_rgb = iris_base * (0.78 + 0.42 * fibers[:, :, None])
    # Dark limbal ring at outer edge (t_iris < 0.22)
    t_limb = np.clip(1.0 - t_iris / 0.22, 0.0, 1.0)
    iris_rgb = iris_rgb * (1.0 - 0.65 * t_limb[:, :, None]) + limbal_col * (0.65 * t_limb[:, :, None])

    # Smooth blend iris over sclera (0.785..0.805)
    m_iris = np.clip((v - 0.785) / 0.020, 0.0, 1.0)[:, :, None]
    rgb = rgb * (1.0 - m_iris) + iris_rgb * m_iris

    # Smooth blend pupil over iris (0.927..0.940)
    m_pupil = np.clip((v - 0.927) / 0.013, 0.0, 1.0)[:, :, None]
    rgb = rgb * (1.0 - m_pupil) + pupil_col * m_pupil

    # Slight dark upper-rim accent not needed in polar UV since U wraps around; keep clean & crisp!
    img[:, :, :3] = np.clip(rgb, 0.0, 1.0)

    # Write PNG via Blender image API
    bimg = bpy.data.images.new(name=os.path.basename(filepath), width=W, height=H, alpha=True)
    # Blender image pixels are bottom-to-top, so flip vertically when assigning!
    flipped = np.flipud(img).ravel()
    bimg.pixels.foreach_set(flipped)
    bimg.filepath_raw = filepath
    bimg.file_format = 'PNG'
    bimg.save()
    bimg.pack()
    return bimg


def remove_zero_area_faces(obj, eps=1e-8):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    dead = [f for f in bm.faces if f.calc_area() < eps]
    if dead:
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bm.to_mesh(me)
        me.update()
    bm.free()
    return len(dead)


def delete_small_islands(obj, min_verts=100):
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    visited = set()
    to_delete = []
    removed_islands = 0
    for v in bm.verts:
        if v.index in visited:
            continue
        comp = []
        st = [v]
        visited.add(v.index)
        while st:
            cur = st.pop()
            comp.append(cur)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    visited.add(ov.index)
                    st.append(ov)
        if len(comp) < min_verts:
            to_delete.extend(comp)
            removed_islands += 1
    if to_delete:
        bmesh.ops.delete(bm, geom=to_delete, context='VERTS')
        bm.to_mesh(me)
        me.update()
    bm.free()
    return removed_islands, len(to_delete)


def transfer_weights_from_sources(dst_obj, src_objs, k=8):
    """Transfer clean normalized vertex weights (max 4 bones) from one or more source meshes via KDTree."""
    # Build combined vertex list & weight dicts
    pts = []
    weights_list = []
    for src in src_objs:
        src_vgs = {vg.index: vg.name for vg in src.vertex_groups}
        mat_s = src.matrix_world
        for v in src.data.vertices:
            w = {}
            for g in v.groups:
                if g.weight > 1e-5:
                    w[src_vgs[g.group]] = g.weight
            if w:
                pts.append(mat_s @ v.co)
                weights_list.append(w)

    kd = KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()

    # Clear existing vertex groups on dst
    dst_obj.vertex_groups.clear()
    vg_cache = {}
    def get_vg(name):
        if name not in vg_cache:
            vg_cache[name] = dst_obj.vertex_groups.new(name=name)
        return vg_cache[name]

    mat_d = dst_obj.matrix_world
    for v in dst_obj.data.vertices:
        wp = mat_d @ v.co
        nearest = kd.find_n(wp, k)
        accum = {}
        for _, idx, dist in nearest:
            inv_d = 1.0 / (dist + 0.002)
            for bname, bw in weights_list[idx].items():
                accum[bname] = accum.get(bname, 0.0) + bw * inv_d
        # Keep top 4 bones & normalize
        top4 = sorted(accum.items(), key=lambda x: -x[1])[:4]
        s = sum(w for _, w in top4)
        if s > 1e-8:
            for bname, w in top4:
                get_vg(bname).add([v.index], w / s, 'REPLACE')


def enforce_clearance_and_snug(outer_obj, inner_objs, min_clear=0.007, max_dist=None, z_min=-999, z_max=999, smooth_iters=2):
    """Push vertices of outer_obj that penetrate or are closer than min_clear to inner_objs outward along inner normal.
    If max_dist is set, also pull overly protruding vertices closer to inner surface + min_clear."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    bvhs = []
    for io in inner_objs:
        bm = bmesh.new()
        bm.from_mesh(io.data)
        bm.transform(io.matrix_world)
        bm.normal_update()
        bvhs.append(BVHTree.FromBMesh(bm))
        bm.free()

    mat_o = outer_obj.matrix_world
    mat_o_inv = mat_o.inverted()
    pushed = 0
    pulled = 0

    for v in outer_obj.data.vertices:
        wp = mat_o @ v.co
        if wp.z < z_min or wp.z > z_max:
            continue
        best_loc = None
        best_nrm = None
        best_d = 1e9
        for bvh in bvhs:
            loc, nrm, idx, dist = bvh.find_nearest(wp)
            if loc is not None and dist < best_d:
                best_d = dist
                best_loc = loc
                best_nrm = nrm
        if best_loc is None:
            continue
        diff = wp - best_loc
        signed = diff.dot(best_nrm)
        if signed < min_clear and best_d < 0.06:
            # Push cleanly outside inner surface
            new_wp = best_loc + best_nrm * min_clear
            v.co = mat_o_inv @ new_wp
            pushed += 1
        elif max_dist is not None and signed > max_dist and best_d < 0.12:
            # Pull protruding strap snugly onto hoodie
            new_wp = best_loc + best_nrm * min_clear
            v.co = mat_o_inv @ new_wp
            pulled += 1

    outer_obj.data.update()

    # Smooth slightly to keep cloth silky
    if smooth_iters > 0 and (pushed > 0 or pulled > 0):
        bm = bmesh.new()
        bm.from_mesh(outer_obj.data)
        bm.verts.ensure_lookup_table()
        for _ in range(smooth_iters):
            new_cos = {}
            for v in bm.verts:
                if v.is_boundary or not v.link_edges:
                    continue
                avg = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
                new_cos[v.index] = v.co.lerp(avg, 0.25)
            for idx, co in new_cos.items():
                bm.verts[idx].co = co
        bm.to_mesh(outer_obj.data)
        bm.free()
        outer_obj.data.update()

    return pushed, pulled


def clean_hand_weights_and_normals(body_obj, prefix):
    """Smooth finger/hand weights, enforce side purity, limit to 4 bones, normalize, and clean normals."""
    me = body_obj.data
    vgs = {vg.index: vg.name for vg in body_obj.vertex_groups}

    # Build adjacency from bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()

    # Identify connected islands so we can clean hands specifically & preserve inward eye-socket normals
    visited = set()
    islands = []
    for v in bm.verts:
        if v.index in visited: continue
        comp = []; st = [v]; visited.add(v.index)
        while st:
            c = st.pop(); comp.append(c)
            for e in c.link_edges:
                ov = e.other_vert(c)
                if ov.index not in visited:
                    visited.add(ov.index); st.append(ov)
        islands.append(comp)
    islands.sort(key=lambda c: -len(c))

    # Hand islands are islands[1] (right, x<0) and islands[2] (left, x>0)
    hand_verts_r = set(v.index for v in islands[1])
    hand_verts_l = set(v.index for v in islands[2])
    hand_verts = hand_verts_r | hand_verts_l

    # Build weight dict per vertex
    v_weights = []
    for v in me.vertices:
        w = {}
        for g in v.groups:
            if g.weight > 1e-5:
                w[vgs[g.group]] = g.weight
        v_weights.append(w)

    # Remove any cross-side or non-arm/hand contamination on hand islands
    fixed_contam = 0
    for idx in hand_verts:
        is_r = idx in hand_verts_r
        bad_suffix = "_l" if is_r else "_r"
        w = v_weights[idx]
        clean_w = {}
        for bn, val in w.items():
            if bn.endswith(bad_suffix):
                fixed_contam += 1
                continue
            if not any(k in bn.lower() for k in ["hand", "thumb", "index", "middle", "ring", "pinky", "lowerarm", "upperarm"]):
                fixed_contam += 1
                continue
            clean_w[bn] = val
        if clean_w:
            s = sum(clean_w.values())
            v_weights[idx] = {k: val / s for k, val in clean_w.items()}

    # 2 passes of gentle weight smoothing on hand vertices (preserves fingertip rigidity on _03)
    adj = {v.index: [e.other_vert(v).index for e in v.link_edges] for v in bm.verts}
    for _ in range(2):
        next_w = {}
        for idx in hand_verts:
            cur = v_weights[idx]
            # Keep fingertip tips mostly crisp
            if any(bn.endswith("_03_l") or bn.endswith("_03_r") for bn, val in cur.items() if val > 0.85):
                continue
            nbrs = [n for n in adj[idx] if n in hand_verts]
            if not nbrs:
                continue
            avg = {}
            for n in nbrs:
                for bn, val in v_weights[n].items():
                    avg[bn] = avg.get(bn, 0.0) + val / len(nbrs)
            blended = {}
            all_keys = set(cur.keys()) | set(avg.keys())
            for bn in all_keys:
                blended[bn] = 0.72 * cur.get(bn, 0.0) + 0.28 * avg.get(bn, 0.0)
            top4 = sorted(blended.items(), key=lambda x: -x[1])[:4]
            s = sum(val for _, val in top4)
            if s > 1e-8:
                next_w[idx] = {bn: val / s for bn, val in top4}
        for idx, w in next_w.items():
            v_weights[idx] = w

    # Write cleaned weights back to hand vertices
    vg_by_name = {vg.name: vg for vg in body_obj.vertex_groups}
    for idx in hand_verts:
        # Remove from all groups first
        for vg in body_obj.vertex_groups:
            vg.remove([idx])
        for bn, val in v_weights[idx].items():
            if bn in vg_by_name and val > 1e-5:
                vg_by_name[bn].add([idx], val, 'REPLACE')

    # Subtle geometry smoothing ONLY on hand & forearm islands (factor 0.14, 1 pass) to eliminate harsh facets
    forearm_verts = set(v.index for v in islands[7]) | set(v.index for v in islands[8])
    smooth_target = hand_verts | forearm_verts
    new_cos = {}
    for v in bm.verts:
        if v.index in smooth_target and not v.is_boundary and v.link_edges:
            avg = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
            new_cos[v.index] = v.co.lerp(avg, 0.14)
    for idx, co in new_cos.items():
        bm.verts[idx].co = co
    bm.to_mesh(me)
    bm.free()

    # Clear faceted custom normals & set clean smooth shading
    bpy.context.view_layer.objects.active = body_obj
    try:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    except Exception:
        pass
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return fixed_contam


def smooth_mesh_normals(obj, clear_custom=True, recalc_outward=True):
    me = obj.data
    bpy.context.view_layer.objects.active = obj
    if clear_custom and me.has_custom_normals:
        try:
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception:
            pass
    if recalc_outward:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()


def upgrade_materials(prefix, eye_img):
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf:
            continue
        name_l = m.name.lower()

        # 1. SKIN & FACE: Kill broken metallic/roughness ORM map & tame harsh normal maps!
        if "skin" in name_l or "face" in name_l:
            # Disconnect Roughness and Metallic (they were wired to broken ORM with rough=0, met=1!)
            for inp_name in ['Roughness', 'Metallic']:
                inp = bsdf.inputs.get(inp_name)
                if inp and inp.is_linked:
                    for l in list(inp.links):
                        nt.links.remove(l)
            bsdf.inputs['Metallic'].default_value = 0.0
            bsdf.inputs['Roughness'].default_value = 0.56 if "face" in name_l else 0.60
            if 'Specular IOR Level' in bsdf.inputs:
                bsdf.inputs['Specular IOR Level'].default_value = 0.32
            # Tame Normal Map strength from 1.5–2.0 down to 0.25–0.30!
            nrm_inp = bsdf.inputs.get('Normal')
            if nrm_inp and nrm_inp.is_linked:
                nn = nrm_inp.links[0].from_node
                if nn.type == 'NORMAL_MAP':
                    nn.inputs['Strength'].default_value = 0.28 if "face" in name_l else 0.20

        # 2. EYES: Assign crisp new stylized iris/pupil texture & glossy cornea roughness
        elif "eye" in name_l:
            for l in list(bsdf.inputs['Base Color'].links):
                nt.links.remove(l)
            tex_node = nt.nodes.new('ShaderNodeTexImage')
            tex_node.image = eye_img
            nt.links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
            bsdf.inputs['Metallic'].default_value = 0.0
            bsdf.inputs['Roughness'].default_value = 0.12
            if 'Specular IOR Level' in bsdf.inputs:
                bsdf.inputs['Specular IOR Level'].default_value = 0.45

        # 3. CLOTHING: Clean matte fabric roughness, zero metallic, gentle normal strength
        elif any(k in name_l for k in ["hoodie", "jeans", "top", "apron", "pants", "cap", "tee", "drawstring", "backpack"]):
            bsdf.inputs['Metallic'].default_value = 0.0
            if not bsdf.inputs['Roughness'].is_linked:
                bsdf.inputs['Roughness'].default_value = max(bsdf.inputs['Roughness'].default_value, 0.84)
            if 'Specular IOR Level' in bsdf.inputs:
                bsdf.inputs['Specular IOR Level'].default_value = 0.22
            nrm_inp = bsdf.inputs.get('Normal')
            if nrm_inp and nrm_inp.is_linked:
                nn = nrm_inp.links[0].from_node
                if nn.type == 'NORMAL_MAP':
                    nn.inputs['Strength'].default_value = 0.35

        # 4. BROWS & HAIR: Clean matte hair/brow shading
        elif any(k in name_l for k in ["brow", "hair"]):
            bsdf.inputs['Metallic'].default_value = 0.0
            if not bsdf.inputs['Roughness'].is_linked:
                bsdf.inputs['Roughness'].default_value = 0.72
            if 'Specular IOR Level' in bsdf.inputs:
                bsdf.inputs['Specular IOR Level'].default_value = 0.12


def process_jules():
    print("\n================ REPAIRING JULES ================")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath="/workspace/college-hacker-game/art-work/characters/3d/jules.glb")

    # 1. Delete stray Icosphere
    ico = bpy.data.objects.get("Icosphere")
    if ico:
        bpy.data.objects.remove(ico, do_unlink=True)
        print("  [FIX] Deleted stray unweighted Icosphere at origin")

    # 2. Delete 4 floating thumb islands from Jules_Hoodie & remove stray hand/thumb vertex groups
    hoodie = bpy.data.objects["Jules_Hoodie"]
    rem_isl, rem_v = delete_small_islands(hoodie, min_verts=100)
    removed_vgs = []
    for vg in list(hoodie.vertex_groups):
        if any(k in vg.name.lower() for k in ["hand", "thumb", "index", "middle", "ring", "pinky"]):
            removed_vgs.append(vg.name)
            hoodie.vertex_groups.remove(vg)
    print(f"  [FIX] Jules_Hoodie: deleted {rem_isl} stray thumb islands ({rem_v} verts), removed bad vgs={removed_vgs}")

    # 3. Delete stray 9-vert island on Jules_Backpack & zero-area faces
    bp = bpy.data.objects["Jules_Backpack"]
    bp_isl, bp_v = delete_small_islands(bp, min_verts=50)
    za_pocket = remove_zero_area_faces(bpy.data.objects["Jules_BackpackPocket"])
    za_zip = remove_zero_area_faces(bpy.data.objects["Jules_ZipPull_Coral"])
    za_sl = remove_zero_area_faces(bpy.data.objects["Jules_Sole_L"])
    za_sr = remove_zero_area_faces(bpy.data.objects["Jules_Sole_R"])
    print(f"  [FIX] Backpack stray isl={bp_isl}({bp_v}v); removed zero-area faces: pocket={za_pocket}, zip={za_zip}, soles={za_sl+za_sr}")

    # 4. Fix Jules_Strap_L & Jules_Strap_R (chest spike!) + Drawstrings: snug onto Hoodie & transfer Hoodie weights
    for sname in ["Jules_Strap_L", "Jules_Strap_R"]:
        strap = bpy.data.objects[sname]
        pushed, pulled = enforce_clearance_and_snug(strap, [hoodie], min_clear=0.005, max_dist=0.018, smooth_iters=3)
        transfer_weights_from_sources(strap, [hoodie], k=8)
        smooth_mesh_normals(strap)
        print(f"  [FIX] {sname}: pushed={pushed}, pulled={pulled}, transferred weights from Jules_Hoodie")

    for dname in ["Jules_Drawstring_L", "Jules_Drawstring_R"]:
        ds = bpy.data.objects[dname]
        transfer_weights_from_sources(ds, [hoodie], k=6)
        smooth_mesh_normals(ds)

    # Nudge Jules_CapButton down 4mm so it sits flush on cap crown
    cb = bpy.data.objects.get("Jules_CapButton")
    if cb:
        for v in cb.data.vertices: v.co.z -= 0.004
        cb.data.update()

    # 5. Clean Jules_Body hand weights & normals
process_jules()
process_mara()
