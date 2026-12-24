import bpy, sys, bmesh
from mathutils import Vector
from collections import defaultdict, Counter
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
bm=bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
mw=o.matrix_world
# islands
seen=set(); islands=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; comp=[]; seen.add(v.index)
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            w=e.other_vert(x)
            if w.index not in seen: seen.add(w.index); st.append(w)
    islands.append(comp)
for comp in islands:
    if len(comp)!=1817: continue
    cs=set(v.index for v in comp)
    bnd_edges=[e for v in comp for e in v.link_edges if e.is_boundary]
    bnd_edges=list(set(bnd_edges))
    badj=defaultdict(set)
    for e in bnd_edges:
        a,b=e.verts; badj[a.index].add(b.index); badj[b.index].add(a.index)
    s2=set(); loops=[]
    for s in badj:
        if s in s2: continue
        st=[s]; c=[]; s2.add(s)
        while st:
            i=st.pop(); c.append(i)
            for j in badj[i]:
                if j not in s2: s2.add(j); st.append(j)
        loops.append(c)
    print("island", len(comp), "boundary edges", len(bnd_edges), "loops", [ (len(l), tuple(round(x,3) for x in (sum((mw@bm.verts[i].co for i in l),Vector())/len(l)))) for l in loops])
    print("  boundary vert degrees", Counter(len(badj[i]) for i in badj))
    # check duplicate positions
    pos=Counter(tuple(round(c,5) for c in v.co) for v in comp)
    print("  duplicate positions", sum(c-1 for c in pos.values() if c>1))
    # euler
    nf=len(set(f for v in comp for f in v.link_faces)); ne=len(set(e for v in comp for e in v.link_edges))
    print("  V,E,F", len(comp), ne, nf, "chi", len(comp)-ne+nf)
