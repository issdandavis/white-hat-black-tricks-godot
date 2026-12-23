
import bpy, bmesh, os, json
from mathutils import Vector

def audit_glb(glb_path, label):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    lines = []
    lines.append(f"\n================ AUDIT: {label} ({os.path.getsize(glb_path)/1024/1024:.2f} MB) ================")
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    lines.append(f"Armatures: {[a.name for a in arms]} | Bones: {[len(a.data.bones) for a in arms]}")
    
    # Collect meshes info
    lines.append(f"\nMeshes ({len(meshes)}):")
    for o in sorted(meshes, key=lambda x: x.name):
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        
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
        
        island_info = []
        for comp in islands:
            xs = [v.co.x for v in comp]
            ys = [v.co.y for v in comp]
            zs = [v.co.z for v in comp]
            size = (round(max(xs)-min(xs),3), round(max(ys)-min(ys),3), round(max(zs)-min(zs),3))
            center = (round((max(xs)+min(xs))/2,3), round((max(ys)+min(ys))/2,3), round((max(zs)+min(zs))/2,3))
            island_info.append((len(comp), center, size))
        island_info.sort(key=lambda x: -x[0])
        
        vgroups = {vg.index: vg.name for vg in o.vertex_groups}
        unweighted = 0
        over4 = 0
        vg_counts = {}
        for v in me.vertices:
            nz = [g for g in v.groups if g.weight > 1e-5]
            if not nz:
                unweighted += 1
            if len(nz) > 4:
                over4 += 1
            for g in nz:
                gn = vgroups.get(g.group, "?")
                vg_counts[gn] = vg_counts.get(gn, 0) + 1
        
        flat_faces = sum(1 for p in me.polygons if not p.use_smooth)
        zero_area = sum(1 for f in bm.faces if f.calc_area() < 1e-8)
        mats = [m.name if m else None for m in me.materials]
        hand_vgs = {k: v for k, v in vg_counts.items() if any(t in k.lower() for t in ["hand", "thumb", "index", "middle", "ring", "pinky"])}
        
        lines.append(f"  - {o.name}: verts={len(me.vertices)}, faces={len(me.polygons)}, islands={len(islands)}, flat={flat_faces}, zeroA={zero_area}, custN={me.has_custom_normals}, unw={unweighted}, >4={over4}, mats={mats}")
        if hand_vgs and "body" not in o.name.lower():
            lines.append(f"      *** NON-BODY MESH HAS HAND/FINGER WEIGHTS: {hand_vgs}")
        if len(islands) > 1 and len(islands) <= 15:
            for idx, ii in enumerate(island_info):
                lines.append(f"      isl[{idx}]: v={ii[0]}, c={ii[1]}, sz={ii[2]}")
        elif len(islands) > 15:
            lines.append(f"      islands(top3): {island_info[:3]} ... smallest3: {island_info[-3:]}")
        
        # Check tiny islands (<30 verts) on non-hair/brow meshes
        if not any(k in o.name.lower() for k in ["hair", "brow", "lash", "button"]):
            tiny = [ii for ii in island_info if ii[0] < 40]
            if tiny:
                lines.append(f"      TINY ISLANDS (<40v): {tiny[:10]}")
        bm.free()

    lines.append(f"\nMaterials ({len(bpy.data.materials)}):")
    for m in sorted(bpy.data.materials, key=lambda x: x.name):
        info = {"name": m.name}
        if m.node_tree:
            bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if bsdf:
                bc = bsdf.inputs['Base Color']
                if bc.is_linked:
                    src = bc.links[0].from_node
                    if src.type == 'TEX_IMAGE' and src.image:
                        info["bc"] = f"IMG:{src.image.name}({src.image.size[0]}x{src.image.size[1]})"
                    else:
                        info["bc"] = f"NODE:{src.type}"
                else:
                    info["bc"] = tuple(round(x,3) for x in bc.default_value)
                r = bsdf.inputs['Roughness']
                if r.is_linked:
                    info["rough"] = f"NODE:{r.links[0].from_node.type}"
                else:
                    info["rough"] = round(r.default_value, 3)
                nrm = bsdf.inputs['Normal']
                if nrm.is_linked:
                    nn = nrm.links[0].from_node
                    str_val = round(nn.inputs['Strength'].default_value, 3) if nn.type == 'NORMAL_MAP' else '?'
                    info["nrm"] = f"{nn.type}(str={str_val})"
                else:
                    info["nrm"] = "none"
                if 'Specular IOR Level' in bsdf.inputs:
                    info["spec"] = round(bsdf.inputs['Specular IOR Level'].default_value, 3)
                if 'Metallic' in bsdf.inputs:
                    met = bsdf.inputs['Metallic']
                    info["met"] = round(met.default_value, 3) if not met.is_linked else "LINKED"
                if 'Alpha' in bsdf.inputs:
                    alp = bsdf.inputs['Alpha']
                    info["alpha"] = round(alp.default_value, 3) if not alp.is_linked else "LINKED"
        lines.append("  " + str(info))
    return "\n".join(lines)

out = audit_glb("/workspace/college-hacker-game/art-work/characters/3d/jules.glb", "JULES")
out += "\n" + audit_glb("/workspace/college-hacker-game/art-work/characters/3d/mara.glb", "MARA")
with open("/workspace/jules-mara-mesh-upgrade/audit_report.txt", "w") as f:
    f.write(out)
print("WROTE audit_report.txt, length=", len(out))
