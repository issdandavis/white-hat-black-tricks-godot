import bpy, math
bpy.ops.wm.open_mainfile(filepath='bp3d_skeleton.blend')
for o in bpy.data.objects:
    o.rotation_euler[0] += math.radians(180)
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active = bpy.data.objects[0]
bpy.ops.object.transform_apply(rotation=True)
bpy.ops.wm.save_as_mainfile(filepath='bp3d_skeleton.blend')
