import bpy, sys
from mathutils import Vector
from collections import defaultdict
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
arm = o.parent
mw = o.matrix_world
vg={g.index:g.name for g in o.vertex_groups}
side='r'
for f in ['index','middle','ring','pinky','thumb']:
    names=[f"{f}_0{j}_{side}" for j in (1,2,3)]
    pts=[]
    for v in me.vertices:
        w=sum(g.weight for g in v.groups if vg.get(g.group) in names)
        if w>0.5: pts.append(mw@v.co)
    bones=[arm.data.bones[n] for n in names]
    H=[arm.matrix_world@b.head_local for b in bones]+[arm.matrix_world@bones[-1].tail_local]
    # chain param
    seglen=[(H[i+1]-H[i]).length for i in range(3)]
    print(f"FINGER {f} verts {len(pts)} seglen {[round(s*1000,1) for s in seglen]} mm")
    # for samples along chain, compute radius
    prof=[]
    for k in range(0,21):
        t=k/20*sum(seglen)
        # locate segment
        acc=0; si=0
        for i in range(3):
            if t<=acc+seglen[i] or i==2: si=i; break
            acc+=seglen[i]
        d=(H[si+1]-H[si]).normalized()
        c=H[si]+d*(t-acc)
        # verts near plane
        near=[p for p in pts if abs((p-c).dot(d))<0.002]
        if near:
            rs=[(p-c-(p-c).dot(d)*d).length for p in near]
            prof.append((round(t/sum(seglen),2), len(near), round(max(rs)*1000,1), round(sum(rs)/len(rs)*1000,1)))
    print("   profile (frac, n, maxr, meanr):", prof)
    # extent beyond tip
    d=(H[3]-H[2]).normalized()
    ext=max((p-H[3]).dot(d) for p in pts)
    print("   tip extent beyond bone tail mm", round(ext*1000,1), "min", round(min((p-H[3]).dot(d) for p in pts)*1000,1))
