import bpy, sys
from mathutils import Vector
from collections import Counter
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]
me = o.data
uvl = me.uv_layers.active.data
vg={g.index:g.name for g in o.vertex_groups}
def dom(v):
    best=None;bw=0
    for g in v.groups:
        if g.weight>bw: bw=g.weight; best=vg.get(g.group)
    return best
handf=[]
for p in me.polygons:
    ds=[dom(me.vertices[i]) for i in p.vertices]
    if sum(1 for d in ds if d and any(k in d for k in ['hand','thumb','index','middle','ring','pinky']))>=2:
        handf.append(p)
print("hand faces", len(handf))
us=[uvl[li].uv for p in handf for li in p.loop_indices]
umin,umax=min(u.x for u in us),max(u.x for u in us); vmin,vmax=min(u.y for u in us),max(u.y for u in us)
print("uv bbox", umin, umax, vmin, vmax)
hs=set(p.index for p in handf)
ov=0
for p in me.polygons:
    if p.index in hs: continue
    c=sum((uvl[li].uv for li in p.loop_indices), Vector((0,0)))/len(p.loop_indices)
    if umin<=c.x<=umax and vmin<=c.y<=vmax: ov+=1
print("other faces in hand uv bbox", ov)
print("materials", [(i,m.name) for i,m in enumerate(me.materials)])
for m in me.materials:
    if m and m.use_nodes:
        bsdf=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
        tex=[(n.image.name if n.image else None, n.image.size[:] if n.image else None) for n in m.node_tree.nodes if n.type=='TEX_IMAGE']
        print("MAT", m.name, tex)
        if bsdf:
            b=bsdf[0]
            for k in ['Base Color','Roughness','Metallic','Specular IOR Level','Subsurface Weight']:
                inp=b.inputs[k]
                print("   ",k, tuple(round(x,3) for x in inp.default_value) if hasattr(inp.default_value,'__len__') else round(inp.default_value,3), "linked", inp.is_linked)
