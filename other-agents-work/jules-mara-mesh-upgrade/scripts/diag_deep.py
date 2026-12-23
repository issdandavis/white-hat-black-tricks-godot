
import bpy, bmesh, math
from mathutils import Vector

def diag_char(glb_path, prefix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    print(f"\n========== DEEP DIAG: {prefix} ==========")
    
    # 1. Inspect Eye meshes & Body eye-area islands
    for eye_name in [f"{prefix}_Eye_L", f"{prefix}_Eye_R"]:
        o = bpy.data.objects.get(eye_name)
        if not o: continue
        me = o.data
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        uv = me.uv_layers.active.data if me.uv_layers.active else None
        # Find UV at front-most vertex (min Y, since -Y is forward in Blender for these chars!)
        front_v = min(me.vertices, key=lambda v: v.co.y)
        back_v = max(me.vertices, key=lambda v: v.co.y)
        # Find UV of loops belonging to front_v and back_v
        front_uvs = [uv[l.index].uv[:] for l in me.loops if l.vertex_index == front_v.index] if uv else []
        back_uvs = [uv[l.index].uv[:] for l in me.loops if l.vertex_index == back_v.index] if uv else []
        vgroups = {vg.index: vg.name for vg in o.vertex_groups}
        vg_set = set()
        for v in me.vertices:
            for g in v.groups:
                if g.weight > 0.01: vg_set.add(vgroups[g.group])
        print(f"  {eye_name}: y_range=({min(ys):.4f}..{max(ys):.4f}), front_v={tuple(round(c,4) for c in front_v.co)}, front_uv={front_uvs[:2]}, back_uv={back_uvs[:2]}, vgs={vg_set}")

    # Save eye texture to inspect
    for img in bpy.data.images:
        if "eye" in img.name.lower():
            out_p = f"/workspace/jules-mara-mesh-upgrade/{prefix.lower()}_eye_tex.png"
            img.filepath_raw = out_p
            img.file_format = 'PNG'
            img.save()
            print(f"  Saved eye texture: {img.name} -> {out_p} ({img.size[0]}x{img.size[1]})")

    # Check Body islands near eye position (y < -0.10, z > 1.45)
    body = bpy.data.objects.get(f"{prefix}_Body")
    if body:
        bm = bmesh.new()
        bm.from_mesh(body.data)
        visited = set()
        islands = []
        for v in bm.verts:
            if v.index in visited: continue
            comp = []
            st = [v]; visited.add(v.index)
            while st:
                c = st.pop(); comp.append(c)
                for e in c.link_edges:
                    ov = e.other_vert(c)
                    if ov.index not in visited:
                        visited.add(ov.index); st.append(ov)
            islands.append(comp)
        islands.sort(key=lambda c: -len(c))
        for i, comp in enumerate(islands):
            xs = [v.co.x for v in comp]; ys = [v.co.y for v in comp]; zs = [v.co.z for v in comp]
            mat_ids = set(f.material_index for v in comp for f in v.link_faces)
            mat_names = [body.data.materials[mid].name for mid in mat_ids if mid < len(body.data.materials)]
            print(f"  {prefix}_Body island[{i}]: v={len(comp)}, x=({min(xs):.3f}..{max(xs):.3f}), y=({min(ys):.3f}..{max(ys):.3f}), z=({min(zs):.3f}..{max(zs):.3f}), mats={mat_names}")
        bm.free()

    # 2. Check Skin/Face material ORM texture stats (roughness/metallic channels)
    for mname in [f"{prefix}_Skin_GLB", f"{prefix}_Face_GLB"]:
        m = bpy.data.materials.get(mname)
        if not m or not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image:
                # check if connected to separate color / roughness
                img = n.image
                if any(l.to_node.type == 'SEPARATE_COLOR' for out in n.outputs for l in out.links):
                    px = list(img.pixels[:40000]) # sample
                    r_vals = px[0::4]; g_vals = px[1::4]; b_vals = px[2::4]
                    print(f"  {mname} ORM img '{img.name}': R(avg)={sum(r_vals)/len(r_vals):.3f}, G_rough(min/avg/max)={min(g_vals):.3f}/{sum(g_vals)/len(g_vals):.3f}/{max(g_vals):.3f}, B_met(max)={max(b_vals):.3f}")

    # 3. Check Straps / Apron / Hoodie vertex groups
    for cname in [f"{prefix}_Strap_L", f"{prefix}_Strap_R", f"{prefix}_Backpack", f"{prefix}_Hoodie", f"{prefix}_Apron", f"{prefix}_ApronStrap_L", f"{prefix}_ApronStrap_R", f"{prefix}_Top", f"{prefix}_Pants"]:
        o = bpy.data.objects.get(cname)
        if not o: continue
        vgroups = {vg.index: vg.name for vg in o.vertex_groups}
        vg_counts = {}
        for v in o.data.vertices:
            for g in v.groups:
                if g.weight > 0.01:
                    gn = vgroups[g.group]
                    vg_counts[gn] = vg_counts.get(gn, 0) + 1
        print(f"  {cname} weights: {dict(sorted(vg_counts.items(), key=lambda x: -x[1]))}")

diag_char("/workspace/college-hacker-game/art-work/characters/3d/jules.glb", "Jules")
diag_char("/workspace/college-hacker-game/art-work/characters/3d/mara.glb", "Mara")
