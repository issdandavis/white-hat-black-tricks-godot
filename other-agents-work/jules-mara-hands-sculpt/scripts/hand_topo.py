import bpy, sys, bmesh
from mathutils import Vector
from collections import Counter
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]
me = o.data
# islands
adj = {v.index:set() for v in me.vertices}
for e in me.edges:
    a,b=e.vertices; adj[a].add(b); adj[b].add(a)
seen=set(); islands=[]
for v in me.vertices:
    if v.index in seen: continue
    st=[v.index]; comp=[]
    seen.add(v.index)
    while st:
        i=st.pop(); comp.append(i)
        for j in adj[i]:
            if j not in seen: seen.add(j); st.append(j)
    islands.append(comp)
mw = o.matrix_world
for comp in sorted(islands, key=len, reverse=True):
    cs=[mw @ me.vertices[i].co for i in comp]
    c=sum(cs, Vector())/len(cs)
    print("ISL", len(comp), tuple(round(x,3) for x in c))
# pick hand islands: |x|>0.3 and z around 1
for comp in islands:
    cs=[mw @ me.vertices[i].co for i in comp]
    c=sum(cs, Vector())/len(cs)
    if abs(c.x) > 0.3 and c.z < 1.2 and c.z > 0.85:
        s=set(comp)
        faces=[p for p in me.polygons if p.vertices[0] in s]
        sides=Counter(len(p.vertices) for p in faces)
        val=Counter(len(adj[i]) for i in comp)
        edges=[e for e in me.edges if e.vertices[0] in s]
        boundary=sum(1 for e in edges if e.is_loose or False)
        print("HAND ISLAND", len(comp), "faces", len(faces), dict(sides), "valence", dict(val), "uv", [u.name for u in me.uv_layers], "mats", Counter(p.material_index for p in faces))
        # bone weights distribution
        vg={g.index:g.name for g in o.vertex_groups}
        cnt=Counter()
        for i in comp:
            for g in me.vertices[i].groups:
                if g.weight>0.01: cnt[vg[g.group]]+=1
        print("   weights", dict(cnt))
        xs=[p.x for p in cs]; ys=[p.y for p in cs]; zs=[p.z for p in cs]
        print("   bbox", tuple(round(v,3) for v in (min(xs),min(ys),min(zs))), tuple(round(v,3) for v in (max(xs),max(ys),max(zs))))
