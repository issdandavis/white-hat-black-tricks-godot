import bpy, numpy as np, sys
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--')+1:]
frames = int(args[0]); out = args[1]
stiff = float(args[2]) if len(args) > 2 else 1.0
D = np.load('/workspace/gra51_skin_layer/data/jules_anim.npz')
V = D['Jules_Body|idle'][54].astype(float); T = D['Jules_Body|tris']
C = D['Jules_Hoodie|idle'][54].astype(float); TC = D['Jules_Hoodie|tris']
small = np.zeros(len(C), bool)
small[np.load('/workspace/gra51_skin_layer/data/hoodie_smallcomp_verts.npy')] = True
bpy.ops.wm.read_factory_settings(use_empty=True)
def mk(name, Vv, Tt):
    me = bpy.data.meshes.new(name); me.from_pydata(Vv.tolist(), [], Tt.tolist()); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob
body = mk('body', V, T)
cloth = mk('hoodie', C, TC)
body.modifiers.new('col', 'COLLISION')
cs = body.collision
cs.thickness_outer = 0.001; cs.thickness_inner = 0.001
m = cloth.modifiers.new('cloth', 'CLOTH')
st = m.settings
st.quality = 12
st.mass = 0.3
st.tension_stiffness = 40 * stiff; st.compression_stiffness = 40 * stiff; st.shear_stiffness = 20 * stiff; st.bending_stiffness = 0.5
st.effector_weights.gravity = 0.0
bvh = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True)
vg = cloth.vertex_groups.new(name='pin')
pins = []
for i, p in enumerate(C):
    loc, nrm, idx, dist = bvh.find_nearest(p)
    if dist is None or dist > 0.06 or small[i]:
        pins.append(i)
vg.add(pins, 1.0, 'REPLACE')
st.vertex_group_mass = 'pin'
st.pin_stiffness = 1.0
cc = m.collision_settings
cc.use_collision = True
cc.distance_min = 0.001
cc.collision_quality = 8
cc.use_self_collision = True
cc.self_distance_min = 0.001
sc = bpy.context.scene
sc.frame_start = 1; sc.frame_end = frames
print('pins', len(pins), 'of', len(C), 'small', int(small.sum()), 'stiff', stiff, flush=True)
res = []
for f in range(1, frames+1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = cloth.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices)*3); me.vertices.foreach_get('co', co)
    res.append(co.reshape(-1, 3).copy())
    ev.to_mesh_clear()
    print('frame', f, flush=True)
np.savez(out, frames=np.array(res), C0=C, TC=TC, V=V, T=T, pins=np.array(pins))
print('saved', out, flush=True)
