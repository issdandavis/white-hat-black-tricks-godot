import bpy, sys
from mathutils import Vector
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
arm=o.parent; A=arm.matrix_world; mw=o.matrix_world
nm=mw.to_3x3().inverted().transposed()
vg={g.index:g.name for g in o.vertex_groups}
def bh(n): return A @ arm.data.bones[n].head_local
for side in 'lr':
    fwd=(bh(f'middle_01_{side}')-bh(f'hand_{side}')).normalized()
    across=(bh(f'index_01_{side}')-bh(f'pinky_01_{side}')).normalized()
    n=fwd.cross(across).normalized()
    pc=(bh(f'hand_{side}')+bh(f'middle_01_{side}'))*0.5
    # palm vertices: dominant hand_side, within 4cm of pc projected
    plus=[];minus=[]
    for v in me.vertices:
        best=max(v.groups, key=lambda g:g.weight, default=None)
        if best is None or vg.get(best.group)!=f'hand_{side}': continue
        p=mw@v.co; h=p-pc
        if h.length>0.04: continue
        s=h.dot(n)
        (plus if s>0 else minus).append((s,(nm@v.normal).normalized().dot(n)))
    print(side, "n", tuple(round(c,3) for c in n), "plus n", len(plus), "avg normal.n", round(sum(x[1] for x in plus)/max(1,len(plus)),3), "max s", round(max([x[0] for x in plus] or [0]),4),
          "| minus n", len(minus), "avg normal.n", round(sum(x[1] for x in minus)/max(1,len(minus)),3), "min s", round(min([x[0] for x in minus] or [0]),4))
    # thumb tip vs n
    tt=A@arm.data.bones[f'thumb_03_{side}'].tail_local
    print("   thumb tip side", round((tt-pc).dot(n),4))
