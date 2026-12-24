import bpy, sys, bmesh
import numpy as np
from mathutils import Vector
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
arm=o.parent; A=arm.matrix_world; mw=o.matrix_world
vg={g.index:g.name for g in o.vertex_groups}
bm=bmesh.new(); bm.from_mesh(me)
# weld map
pos={}
weld={}
for v in bm.verts:
    k=tuple(round(c,5) for c in v.co)
    weld[v.index]=pos.setdefault(k, v.index)
for side in 'r':
  for f in ['index','middle','ring','pinky','thumb']:
    names=[f"{f}_0{j}_{side}" for j in (1,2,3)]
    fv=set()
    for v in me.vertices:
        w=sum(g.weight for g in v.groups if vg.get(g.group) in names)
        if w>0.5: fv.add(weld[v.index])
    L=[]
    seen=set()
    for v in bm.verts:
        if weld[v.index] not in fv: continue
        for e in v.link_edges:
            a,b=weld[e.verts[0].index], weld[e.verts[1].index]
            if a in fv and b in fv and (min(a,b),max(a,b)) not in seen:
                seen.add((min(a,b),max(a,b)))
                L.append((v.co-e.other_vert(v).co).length*1000)
    L=np.array(L)
    print(f, "welded verts", len(fv), "edges", len(L), "edge mm pct", np.percentile(L,[5,25,50,75,95]).round(1))
