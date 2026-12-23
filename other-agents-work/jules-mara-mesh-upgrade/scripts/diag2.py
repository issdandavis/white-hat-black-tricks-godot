
import bpy, bmesh
from mathutils import Vector

def check_char(glb_path, prefix):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb_path)
    print(f"\n====== TARGETED CHECK: {prefix} ======")
    
    # 1. Check Body islands 5 & 6 vs Eye_L/R
    body = bpy.data.objects[f"{prefix}_Body"]
    bm = bmesh.new()
    bm.from_mesh(body.data)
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
    
    for idx in [5, 6]:
        if idx < len(islands):
            comp = islands[idx]
            ys = [v.co.y for v in comp]
            xs = [v.co.x for v in comp]
            zs = [v.co.z for v in comp]
            # Check normals: pointing outward or inward?
            center = Vector((sum(xs)/len(xs), sum(ys)/len(ys), sum(zs)/len(zs)))
            dot_sum = sum((v.co - center).normalized().dot(v.normal) for v in comp if (v.co - center).length > 1e-6)
            print(f"  Body isl[{idx}]: v={len(comp)}, center={tuple(round(c,4) for c in center)}, minY={min(ys):.4f}, maxY={max(ys):.4f}, outward_dot={dot_sum/len(comp):.2f}")
    
    # Compare with Eye_L/R
    for en in [f"{prefix}_Eye_L", f"{prefix}_Eye_R"]:
        eo = bpy.data.objects.get(en)
        if not eo: continue
        me = eo.data
        uv = me.uv_layers.active.data
        # Check UV distribution across Y
        front_verts = sorted(me.vertices, key=lambda v: v.co.y)[:5]
        # Build vert->uv map
        v2uv = {}
        for l in me.loops:
            v2uv.setdefault(l.vertex_index, []).append((round(uv[l.index].uv.x, 3), round(uv[l.index].uv.y, 3)))
        print(f"  {en}: front5 verts Y={[round(v.co.y,4) for v in front_verts]}, their UVs={[v2uv[v.index][0] for v in front_verts]}")
        # Also check which verts have V > 0.85 (iris/pupil region!)
        iris_verts = [v for v in me.vertices if any(u[1] > 0.85 for u in v2uv.get(v.index, []))]
        if iris_verts:
            iy = [v.co.y for v in iris_verts]
            ix = [v.co.x for v in iris_verts]
            iz = [v.co.z for v in iris_verts]
            print(f"    iris_verts (V>0.85): count={len(iris_verts)}, x=({min(ix):.4f}..{max(ix):.4f}), y=({min(iy):.4f}..{max(iy):.4f}), z=({min(iz):.4f}..{max(iz):.4f})")
        else:
            print(f"    NO iris_verts with V>0.85! V range: {min(u[1] for us in v2uv.values() for u in us):.3f}..{max(u[1] for us in v2uv.values() for u in us):.3f}")

    # 2. Check hand (isl 1,2) vs forearm (isl 7,8) gap & weights
    vgroups = {vg.index: vg.name for vg in body.vertex_groups}
    for idx in [1, 2]:
        comp = islands[idx]
        # Check which bones influence this hand island
        bcounts = {}
        for v in comp:
            mv = body.data.vertices[v.index]
            for g in mv.groups:
                if g.weight > 0.01:
                    bn = vgroups[g.group]
                    bcounts[bn] = bcounts.get(bn, 0) + 1
        print(f"  Body hand isl[{idx}] ({len(comp)}v) bones: {dict(sorted(bcounts.items(), key=lambda x:-x[1])[:12])} (total bones={len(bcounts)})")
        # Check if any hand vertex has weight on non-arm/hand bone!
        bad_bones = [b for b in bcounts if not any(k in b.lower() for k in ["hand", "thumb", "index", "middle", "ring", "pinky", "lowerarm", "upperarm"])]
        if bad_bones:
            print(f"    *** BAD BONES ON HAND: {bad_bones}")
    bm.free()

    # 3. Check Jules_Strap_L / R bboxes vs Hoodie
    if prefix == "Jules":
        for sn in ["Jules_Strap_L", "Jules_Strap_R", "Jules_Backpack", "Jules_Drawstring_L", "Jules_Drawstring_R", "Jules_Hoodie"]:
            o = bpy.data.objects[sn]
            xs = [v.co.x for v in o.data.vertices]
            ys = [v.co.y for v in o.data.vertices]
            zs = [v.co.z for v in o.data.vertices]
            print(f"  {sn}: x=({min(xs):.3f}..{max(xs):.3f}), y=({min(ys):.3f}..{max(ys):.3f}), z=({min(zs):.3f}..{max(zs):.3f})")

check_char("/workspace/college-hacker-game/art-work/characters/3d/jules.glb", "Jules")
check_char("/workspace/college-hacker-game/art-work/characters/3d/mara.glb", "Mara")
