import bpy, bmesh, sys
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
dg = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.parent and o.parent.type == "ARMATURE"]
for o in meshes:
    bm = bmesh.new(); bm.from_mesh(o.data)
    bnd = sum(1 for e in bm.edges if e.is_boundary)
    # coincident-but-unwelded verts (seam splits)
    from mathutils import kdtree
    kd = kdtree.KDTree(len(bm.verts))
    for v in bm.verts: kd.insert(v.co, v.index)
    kd.balance()
    dup = sum(1 for v in bm.verts if len(kd.find_range(v.co, 0.0005)) > 1)
    print("MESH %-28s v=%6d f=%6d boundary_edges=%5d split_verts=%5d" % (o.name, len(bm.verts), len(bm.faces), bnd, dup))
    bm.free()
