import bpy, sys, numpy as np
args = sys.argv[sys.argv.index('--')+1:]
who, pose = args[0], args[1]
W = who.capitalize()
D = np.load(f'/workspace/gra51_skin_layer/data/{who}.npz')
Bv = np.load(f'/workspace/gra51_skin_layer/data/{who}_bvh.npz')
cloths = [k.split('|')[0] for k in Bv.files if k.endswith(f'|{pose}|s')]
def mk(name, V, T, color):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(t) for t in T]); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    cols = np.tile(np.array(color, dtype=np.float32), (len(V), 1))
    return o, at, cols
bpy.ops.wm.read_factory_settings(use_empty=True)
mk(W+'_Body', D[f'{W}_Body|{pose}'], D[f'{W}_Body|tris'], (0.8, 0.6, 0.5, 1))[0].data.color_attributes['Col'].data.foreach_set('color', np.tile([0.85,0.62,0.5,1], len(D[f'{W}_Body|{pose}'])).astype(np.float32))
for c in cloths:
    o, at, cols = mk(c, D[f'{c}|{pose}'], D[f'{c}|tris'], (0.3, 0.4, 0.8, 1))
    s = Bv[f'{c}|{pose}|s']
    cols[(s < 0) & (np.abs(s) < 0.05)] = (1, 0, 0, 1)
    cols[(s < 0) & (np.abs(s) >= 0.05)] = (0.6, 0, 0.6, 1)
    at.data.foreach_set('color', cols.ravel())
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'VERTEX'
sc.render.resolution_x = 700; sc.render.resolution_y = 900
cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.type = 'ORTHO'; cam_d.ortho_scale = 1.9
body = D[f'{W}_Body|{pose}']; ctr = (body.min(0) + body.max(0)) / 2
for i, (off, rot) in enumerate([((0, -4, 0), (1.5708, 0, 0)), ((4, 0, 0), (1.5708, 0, 1.5708)), ((0, 4, 0), (1.5708, 0, 3.1416))]):
    cam.location = ctr + np.array(off); cam.rotation_euler = rot
    sc.render.filepath = f'/workspace/gra51_skin_layer/renders/diag_{who}_{pose.replace(":", "_")}_{i}.png'
    bpy.ops.render.render(write_still=True)
