import bpy, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
a=sys.argv[sys.argv.index('--')+1]
bpy.ops.import_scene.gltf(filepath=a)
for nm in [o.name for o in bpy.data.objects if 'Eye' in o.name]:
    o=bpy.data.objects[nm]
    me=o.data; uv=me.uv_layers.active.data
    mw=o.matrix_world
    c=sum((mw@v.co for v in me.vertices), Vector())/len(me.vertices)
    print(nm, 'center', tuple(round(x,4) for x in c), 'mats', [m.name for m in me.materials])
    # find front direction: assume face looks toward -Y in rest? print extremes
    pts=[(mw@v.co) for v in me.vertices]
    for ax,i in (('x',0),('y',1),('z',2)):
        print(' ',ax, round(min(p[i] for p in pts),4), round(max(p[i] for p in pts),4))
    # uv stats
    us=[d.uv[0] for d in uv]; vs=[d.uv[1] for d in uv]
    print('  uv u', round(min(us),3), round(max(us),3), 'v', round(min(vs),3), round(max(vs),3))
    # sample loops near extreme -y
    loops=[]
    for p in me.polygons:
        for li in p.loop_indices:
            vi=me.loops[li].vertex_index
            w=mw@me.vertices[vi].co
            loops.append((w, tuple(uv[li].uv)))
    front=min(loops,key=lambda t:t[0].y)
    print('  minY vert', tuple(round(x,4) for x in front[0]), 'uv', tuple(round(x,3) for x in front[1]))
    back=max(loops,key=lambda t:t[0].y)
    print('  maxY vert', tuple(round(x,4) for x in back[0]), 'uv', tuple(round(x,3) for x in back[1]))
    # uv of vertices within 3mm of front
    fy=front[0].y
    near=[l for l in loops if l[0].y<fy+0.003]
    print('  near front uv range u', round(min(l[1][0] for l in near),3), round(max(l[1][0] for l in near),3), 'v', round(min(l[1][1] for l in near),3), round(max(l[1][1] for l in near),3), 'n', len(near))
# rig rotation
for o in bpy.data.objects:
    if o.type=='ARMATURE':
        print('rig', o.name, 'rot', tuple(round(x,3) for x in o.rotation_euler), 'scale', tuple(o.scale))
        for bn in ['head','eye.L']:
            b=o.pose.bones.get(bn)
            if b: print(' ', bn, 'head', tuple(round(x,3) for x in (o.matrix_world@b.head)), 'tail', tuple(round(x,3) for x in (o.matrix_world@b.tail)), 'rot', tuple(round(x,3) for x in b.rotation_euler), tuple(round(x,3) for x in b.rotation_quaternion))
