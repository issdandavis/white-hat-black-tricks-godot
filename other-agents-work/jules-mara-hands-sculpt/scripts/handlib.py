import bpy, bmesh, math
import numpy as np
from mathutils import Vector
from collections import defaultdict

FINGERS = ['index', 'middle', 'ring', 'pinky', 'thumb']

def import_char(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
    return arm, body

def islands(me):
    adj = defaultdict(set)
    for e in me.edges:
        a, b = e.vertices
        adj[a].add(b); adj[b].add(a)
    seen = set(); out = []
    for v in me.vertices:
        if v.index in seen: continue
        st = [v.index]; comp = []; seen.add(v.index)
        while st:
            i = st.pop(); comp.append(i)
            for j in adj[i]:
                if j not in seen: seen.add(j); st.append(j)
        out.append(comp)
    return out

def hand_vert_indices(me, min_size=1500):
    hv = set()
    for comp in islands(me):
        if len(comp) >= min_size:
            c = sum((me.vertices[i].co for i in comp), Vector()) / len(comp)
            if abs(c.x) > 0.3 and c.z < 1.2:
                hv.update(comp)
    return hv

def subdivide_hands(body):
    me = body.data
    hv = hand_vert_indices(me)
    assert len(hv) == 3634, len(hv)
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in me.vertices: v.select = v.index in hv
    for e in me.edges: e.select = e.vertices[0] in hv and e.vertices[1] in hv
    for p in me.polygons: p.select = p.vertices[0] in hv
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.subdivide(number_cuts=1, smoothness=0.0)
    bpy.ops.object.mode_set(mode='OBJECT')
    return hand_vert_indices(me)

def weld_groups(me, idxs):
    pos = {}; groups = defaultdict(list)
    for i in idxs:
        k = tuple(round(c, 5) for c in me.vertices[i].co)
        groups[pos.setdefault(k, len(pos))].append(i)
    return list(groups.values())

def bone_weights(body):
    vg = {g.index: g.name for g in body.vertex_groups}
    out = []
    for v in body.data.vertices:
        out.append({vg[g.group]: g.weight for g in v.groups if g.weight > 1e-6 and g.group in vg})
    return out

class HandFrame:
    def __init__(self, arm, side):
        A = arm.matrix_world
        self.side = side
        B = arm.data.bones
        def h(n): return np.array(A @ B[n].head_local)
        def t(n): return np.array(A @ B[n].tail_local)
        self.h = h; self.t = t
        fwd = h(f'middle_01_{side}') - h(f'hand_{side}'); fwd /= np.linalg.norm(fwd)
        across = h(f'index_01_{side}') - h(f'pinky_01_{side}'); across /= np.linalg.norm(across)
        n = np.cross(fwd, across); n /= np.linalg.norm(n)
        pc = (h(f'hand_{side}') + h(f'middle_01_{side}')) * 0.5
        s = np.sign((t(f'thumb_03_{side}') - pc).dot(n))
        self.palm_n = n * s          # points out of the palm
        self.dorsal_n = -self.palm_n
        self.fwd = fwd
        self.across = across
        self.pc = pc
        self.chains = {}
        for f in FINGERS:
            self.chains[f] = [h(f'{f}_0{j}_{side}') for j in (1, 2, 3)] + [t(f'{f}_03_{side}')]

def closest_on_polyline(p, pts):
    """return arc length s, closest point c, tangent d, total length"""
    best = None
    acc = 0.0
    lens = [np.linalg.norm(pts[i+1] - pts[i]) for i in range(len(pts)-1)]
    total = sum(lens)
    for i in range(len(pts)-1):
        a = pts[i]; b = pts[i+1]
        d = b - a; L = lens[i]
        u = np.clip((p - a).dot(d) / (L*L), 0.0, 1.0)
        # allow extension beyond ends for first/last segment
        if i == 0:
            u = min(u, 1.0)
            u = (p - a).dot(d) / (L*L)
            u = min(u, 1.0)
        if i == len(pts)-2:
            u = max((p - a).dot(d) / (L*L), 0.0)
        c = a + d * u
        dist = np.linalg.norm(p - c)
        if best is None or dist < best[0]:
            best = (dist, acc + u * L, c, d / L)
        acc += L
    return best[1], best[2], best[3], total

def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)

def gauss(x, c, w):
    return np.exp(-0.5 * ((x - c) / w) ** 2)
