import bpy, math
import numpy as np
from mathutils import Vector, Matrix

def import_char(path, who):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):
        if o.name.startswith('Icosphere'):
            bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
    rig = [o for o in new if o.type == 'ARMATURE'][0]
    if rig.animation_data:
        rig.animation_data.action = None
        for t in rig.animation_data.nla_tracks:
            t.mute = True
    for b in rig.pose.bones:
        b.rotation_mode = 'QUATERNION'
        b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
    for o in new:
        if o.type == 'MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks:
                if kb.name != 'Basis':
                    kb.value = 0.0
    bpy.context.view_layer.update()
    return rig, new

def eval_mesh(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    eo = obj.evaluated_get(dg); me = eo.to_mesh()
    M = eo.matrix_world
    V = np.array([tuple(M @ v.co) for v in me.vertices])
    me.calc_loop_triangles()
    T = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int64)
    N = np.array([tuple((M.to_3x3() @ v.normal).normalized()) for v in me.vertices])
    UV = None
    if me.uv_layers.active:
        uvl = me.uv_layers.active.data
        UV = np.zeros((len(me.vertices), 2))
        for l in me.loops:
            UV[l.vertex_index] = uvl[l.index].uv
    return V, T, N, UV

def eye_centers(who):
    out = []
    for s in ('L', 'R'):
        V, T, N, UV = eval_mesh(bpy.data.objects[f'{who}_Eye_{s}'])
        out.append(V.mean(0))
    return out

def head_frame(who):
    cL, cR = eye_centers(who)
    c = (cL + cR) / 2
    right = cL - cR; right /= np.linalg.norm(right)
    up = np.array([0, 0, 1.0])
    fwd = np.cross(up, right); fwd /= np.linalg.norm(fwd)
    # face direction: nose is further from eye center than back of skull
    V, T, N, UV = eval_mesh(bpy.data.objects[f'{who}_Body'])
    head = V[np.linalg.norm(V - c, axis=1) < 0.13]
    # use mouth to decide front
    M, _, _, _ = eval_mesh(bpy.data.objects[f'{who}_Mouth'])
    m = M.mean(0)
    if np.dot(m - c, fwd) < 0:
        fwd = -fwd
    right = np.cross(fwd, up); right /= np.linalg.norm(right)
    return c, right, fwd, up

def to_local(P, c, right, fwd, up):
    P = np.atleast_2d(P) - c
    return np.stack([P @ right, P @ fwd, P @ up], 1)

def to_world(L, c, right, fwd, up):
    L = np.atleast_2d(L)
    return c + L[:, 0:1] * right + L[:, 1:2] * fwd + L[:, 2:3] * up
