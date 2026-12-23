
import bpy, bmesh, math, os, json
from mathutils import Vector

def audit_glb(glb_path, label):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    print(f"\n================ AUDIT: {label} ({os.path.getsize(glb_path)/1024/1024:.2f} MB) ================")
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    print(f"Armatures: {[a.name for a in arms]} | Bones: {[len(a.data.bones) for a in arms]}")
    if arms:
        arm = arms[0]
        print(f"Armature scale={tuple(round(x,4) for x in arm.scale)}, loc={tuple(round(x,4) for x in arm.location)}")
        print(f"Bone names ({len(arm.data.bones)}): {[b.name for b in arm.data.bones]}")
    
    print(f"\nMeshes ({len(meshes)}):")
    for o in meshes:
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        
        # Connected components (islands)
        visited = set()
        islands = []
        for v in bm.verts:
            if v.index in visited:
                continue
            comp = []
            stack = [v]
            visited.add(v.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        stack.append(ov)
            islands.append(comp)
        
        # Island sizes and bboxes
        island_info = []
        for comp in islands:
            xs = [v.co.x for v in comp]
            ys = [v.co.y for v in comp]
            zs = [v.co.z for v in comp]
            size = (max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs))
            center = ((max(xs)+min(xs))/2, (max(ys)+min(ys))/2, (max(zs)+min(zs))/2)
            island_info.append((len(comp), tuple(round(c,3) for c in center), tuple(round(s,3) for s in size)))
        island_info.sort(key=lambda x: -x[0])
        
        # Check unweighted vertices & max influences
        unweighted = 0
        over4 = 0
        vgroups = {vg.index: vg.name for vg in o.vertex_groups}
        hand_vg_counts = {}
        for v in me.vertices:
            nz = [g for g in v.groups if g.weight > 1e-5]
            if not nz:
                unweighted += 1
            if len(nz) > 4:
                over4 += 1
            for g in nz:
                gname = vgroups.get(g.group, "?")
                if any(k in gname.lower() for k in ["hand", "thumb", "index", "middle", "ring", "pinky", "finger"]):
                    hand_vg_counts[gname] = hand_vg_counts.get(gname, 0) + 1
        
        # Check smooth vs flat faces
        flat_faces = sum(1 for p in me.polygons if not p.use_smooth)
        zero_area = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        has_custom_normals = me.has_custom_normals
        mats = [m.name if m else None for m in me.materials]
        
        print(f"  - {o.name}: verts={len(me.vertices)}, faces={len(me.polygons)}, islands={len(islands)}, flat_faces={flat_faces}, zero_area={zero_area}, custom_normals={has_custom_normals}, unweighted={unweighted}, >4_infl={over4}, mats={mats}")
        if len(islands) <= 12:
            for idx, ii in enumerate(island_info):
                print(f"      island[{idx}]: verts={ii[0]}, center={ii[1]}, size={ii[2]}")
        else:
            print(f"      top 6 islands: {island_info[:6]}")
            print(f"      smallest 6 islands: {island_info[-6:]}")
        if hand_vg_counts:
            print(f"      hand vgroups ({len(hand_vg_counts)}): {sorted(hand_vg_counts.items())[:10]} ...")
        bm.free()

    print(f"\nMaterials ({len(bpy.data.materials)}):")
    for m in bpy.data.materials:
        info = {"name": m.name, "blend": getattr(m, "blend_method", "?")}
        if m.use_nodes:
            bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if bsdf:
                bc = bsdf.inputs['Base Color']
                info["base_color"] = tuple(round(x,3) for x in bc.default_value) if not bc.is_linked else f"LINKED:{bc.links[0].from_node.type}"
                if bc.is_linked and bc.links[0].from_node.type == 'TEX_IMAGE' and bc.links[0].from_node.image:
                    img = bc.links[0].from_node.image
                    info["bc_img"] = f"{img.name} ({img.size[0]}x{img.size[1]})"
                r = bsdf.inputs['Roughness']
                info["roughness"] = round(r.default_value,3) if not r.is_linked else f"LINKED:{r.links[0].from_node.type}"
                nrm = bsdf.inputs['Normal']
                info["normal"] = "LINKED" if nrm.is_linked else "none"
                if 'Specular IOR Level' in bsdf.inputs:
                    info["spec"] = round(bsdf.inputs['Specular IOR Level'].default_value, 3)
                if 'Subsurface Weight' in bsdf.inputs:
                    info["sss"] = round(bsdf.inputs['Subsurface Weight'].default_value, 3)
        print(" ", info)

audit_glb("/workspace/college-hacker-game/art-work/characters/3d/jules.glb", "JULES")
audit_glb("/workspace/college-hacker-game/art-work/characters/3d/mara.glb", "MARA")
