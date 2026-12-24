import bpy, sys
import numpy as np
char, anim, clip, tn = sys.argv[-4], sys.argv[-3], sys.argv[-2], float(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=char)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
bpy.ops.import_scene.gltf(filepath=anim)
act = bpy.data.actions[clip]
arm.animation_data.action = act
if hasattr(arm.animation_data, 'action_slot') and len(act.slots):
    arm.animation_data.action_slot = act.slots[0]
f0, f1 = act.frame_range
fr = f0 + (f1 - f0) * tn
bpy.context.scene.frame_set(int(fr), subframe=fr - int(fr))
dg = bpy.context.evaluated_depsgraph_get()
ae = arm.evaluated_get(dg)
def bp(n, tail=False):
    pb = ae.pose.bones[n]
    return np.array(ae.matrix_world @ (pb.tail if tail else pb.head))
for n in ['pelvis','spine_03','head','upperarm_l','lowerarm_l','hand_l','hand_r','middle_03_l','middle_03_r','index_03_l','thumb_03_l','thumb_03_r']:
    print("BONE", n, np.round(bp(n), 3))
# evaluated mesh hand vertices
be = body.evaluated_get(dg)
mev = be.to_mesh()
vg = {g.index: g.name for g in body.vertex_groups}
for side in 'lr':
    pts = []
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if any(k in vg.get(g.group,'') for k in ['hand_','index','middle','ring','pinky','thumb']) and vg.get(g.group,'').endswith('_'+side))
        if w > 0.5:
            pts.append(np.array(be.matrix_world @ mev.vertices[v.index].co))
    P = np.array(pts)
    print("HANDMESH", side, "n", len(P), "min", np.round(P.min(0),3), "max", np.round(P.max(0),3))
    # palm normal estimate: use bone orientation
    pb = ae.pose.bones['hand_'+side]
    M = np.array((ae.matrix_world @ pb.matrix).to_3x3())
    print("  hand bone axes x,y,z:", np.round(M[:,0],2), np.round(M[:,1],2), np.round(M[:,2],2))
    # fingertip positions
    for f in ['index','middle','ring','pinky','thumb']:
        print("  tip", f, np.round(bp(f"{f}_03_{side}", True), 3))
