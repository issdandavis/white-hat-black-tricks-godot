import bpy, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

FINGERS = ['index', 'middle', 'ring', 'pinky', 'thumb']

def npv(v): return np.array([v[0], v[1], v[2]], dtype=float)
def unit(v):
    v = np.asarray(v, dtype=float); return v / np.linalg.norm(v)

def load_char_with_anims(char_path, anim_path):
    if char_path.endswith('.blend'):
        bpy.ops.wm.open_mainfile(filepath=char_path)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=char_path)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
    before = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=anim_path)
    anim_arms = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o != arm]
    clips = {}
    for a in anim_arms:
        if a.animation_data:
            for t in a.animation_data.nla_tracks:
                for s in t.strips:
                    if s.action: clips[t.name] = s.action
    for o in anim_arms:
        bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith('Icosphere'):
            o.hide_render = True
    return arm, body, clips

def set_action(arm, act):
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and len(act.slots):
        # find slot for this armature
        slot = None
        for s in act.slots:
            slot = s; break
        arm.animation_data.action_slot = slot

def set_frame(f):
    bpy.context.scene.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    bpy.context.view_layer.update()

def pb_world_matrix(arm, name):
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    return (ae.matrix_world @ ae.pose.bones[name].matrix).copy()

def bone_pos(arm, name, tail=False):
    dg = bpy.context.evaluated_depsgraph_get()
    ae = arm.evaluated_get(dg)
    pb = ae.pose.bones[name]
    return npv(ae.matrix_world @ (pb.tail if tail else pb.head))

def set_pose_bone_world_matrix(arm, name, Mw):
    """Set pose bone so its world matrix becomes Mw (armature space world)."""
    pb = arm.pose.bones[name]
    arm_inv = arm.matrix_world.inverted()
    pb.matrix = arm_inv @ Mw
    bpy.context.view_layer.update()

def rot_between(a, b):
    return Vector(a).rotation_difference(Vector(b)).to_matrix()

def frame_from(primary, normal):
    """orthonormal frame: y = primary, z = normal orthogonalized"""
    y = unit(primary)
    z = np.asarray(normal, float) - y * np.dot(normal, y); z = unit(z)
    x = np.cross(y, z)
    return np.column_stack([x, y, z])

class HandAxes:
    """Rest-pose semantic axes of a hand, expressed in the hand bone's local space."""
    def __init__(self, arm, side):
        A = arm.matrix_world
        B = arm.data.bones
        h = lambda n: npv(A @ B[n].head_local)
        t = lambda n: npv(A @ B[n].tail_local)
        fwd = unit(h(f'middle_01_{side}') - h(f'hand_{side}'))
        across = unit(h(f'index_01_{side}') - h(f'pinky_01_{side}'))
        n = unit(np.cross(fwd, across))
        pc = (h(f'hand_{side}') + h(f'middle_01_{side}')) * 0.5
        s = np.sign((t(f'thumb_03_{side}') - pc).dot(n))
        palm = n * s
        Rb = np.array((A @ B[f'hand_{side}'].matrix_local).to_3x3())
        self.fwd_local = Rb.T @ fwd
        self.palm_local = Rb.T @ palm
        self.across_local = Rb.T @ across
        self.side = side

    def posed(self, arm):
        M = np.array(pb_world_matrix(arm, f'hand_{self.side}').to_3x3())
        return M @ self.fwd_local, M @ self.palm_local, M @ self.across_local

def orient_hand(arm, side, axes: HandAxes, fwd_target, palm_target):
    """Rotate hand bone (world) so finger direction -> fwd_target and palm normal -> palm_target."""
    fwd, palm, _ = axes.posed(arm)
    Fc = frame_from(fwd, palm)
    Ft = frame_from(fwd_target, palm_target)
    R = Ft @ Fc.T
    Mw = pb_world_matrix(arm, f'hand_{side}')
    Rm = Matrix(R.tolist()).to_4x4()
    T = Matrix.Translation(Mw.translation)
    new = T @ Rm @ T.inverted() @ Mw
    set_pose_bone_world_matrix(arm, f'hand_{side}', new)

def solve_two_bone(S, E, W, T, pole):
    """Return new elbow E' and wrist = T for chain S-E-W reaching target T, elbow toward pole."""
    S = np.asarray(S, float); E = np.asarray(E, float); W = np.asarray(W, float); T = np.asarray(T, float)
    l1 = np.linalg.norm(E - S); l2 = np.linalg.norm(W - E)
    d = T - S; L = np.linalg.norm(d)
    L = min(L, (l1 + l2) * 0.9995); L = max(L, abs(l1 - l2) + 1e-4)
    dn = d / np.linalg.norm(d)
    a = (l1*l1 - l2*l2 + L*L) / (2 * L)
    h = math.sqrt(max(l1*l1 - a*a, 0.0))
    p = np.asarray(pole, float) - S
    pp = p - dn * p.dot(dn)
    if np.linalg.norm(pp) < 1e-6:
        pp = np.array([0, 0, -1.0]) - dn * dn.dot([0, 0, -1.0])
    pp = unit(pp)
    E2 = S + dn * a + pp * h
    return E2

def rotate_bone_toward(arm, name, cur_dir, tgt_dir):
    """Rotate bone so that direction cur_dir (world) maps to tgt_dir (world)."""
    R = rot_between(unit(cur_dir), unit(tgt_dir))
    Mw = pb_world_matrix(arm, name)
    T = Matrix.Translation(Mw.translation)
    set_pose_bone_world_matrix(arm, name, T @ R.to_4x4() @ T.inverted() @ Mw)

def solve_arm_ik(arm, side, wrist_target, pole, keep_lowerarm_twist=True):
    S = bone_pos(arm, f'upperarm_{side}')
    E = bone_pos(arm, f'lowerarm_{side}')
    W = bone_pos(arm, f'hand_{side}')
    E2 = solve_two_bone(S, E, W, wrist_target, pole)
    rotate_bone_toward(arm, f'upperarm_{side}', E - S, E2 - S)
    E_now = bone_pos(arm, f'lowerarm_{side}')
    W_now = bone_pos(arm, f'hand_{side}')
    rotate_bone_toward(arm, f'lowerarm_{side}', W_now - E_now, np.asarray(wrist_target) - E_now)
    return bone_pos(arm, f'hand_{side}')

def adduct_sign(finger, side):
    if finger == 'middle': return 0.0
    if side == 'l': return -1.0 if finger == 'index' else 1.0
    return 1.0 if finger == 'index' else -1.0

def set_fingers(arm, side, curls, adduct=0.0, thumb=(5, 4, 3, 10), thumb_spread_axes=None):
    """curls: dict finger -> (c1, c2, c3) degrees; thumb: (x1, x2, x3, z1) with z1>0 tucked toward index."""
    for f in ('index', 'middle', 'ring', 'pinky'):
        for j in (1, 2, 3):
            pb = arm.pose.bones[f"{f}_0{j}_{side}"]
            q = Quaternion((1, 0, 0), math.radians(curls[f][j - 1]))
            if j == 1 and adduct:
                q = q @ Quaternion((0, 0, 1), math.radians(adduct_sign(f, side) * adduct))
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = q
    tx1, tx2, tx3, tz1 = thumb
    for j, ang in ((1, tx1), (2, tx2), (3, tx3)):
        pb = arm.pose.bones[f"thumb_0{j}_{side}"]
        q = Quaternion((1, 0, 0), math.radians(ang))
        if j == 1 and tz1:
            q = q @ Quaternion((0, 0, 1), math.radians((-1.0 if side == 'l' else 1.0) * tz1))
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = q
    bpy.context.view_layer.update()
