import bpy, math, random, sys
import numpy as np
from mathutils import Vector
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from surf import Surf, trace_on_surface, tangent

def hair_mat(name, color, rough=0.3, radial=0.4, coat=0.2, rnd=0.12):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    # Blender 5.3: COLOR parametrization rendered strands white; use MELANIN + Tint
    h.parametrization = 'MELANIN'
    h.inputs['Melanin'].default_value = 0.85
    h.inputs['Melanin Redness'].default_value = 0.35
    lum = sum(color) / 3
    tint = tuple(min(1.0, c / max(lum, 1e-6)) for c in color)
    h.inputs['Tint'].default_value = (*tint, 1)
    h.inputs['Roughness'].default_value = rough
    h.inputs['Radial Roughness'].default_value = radial
    h.inputs['Coat'].default_value = coat
    if 'Random Color' in h.inputs: h.inputs['Random Color'].default_value = rnd
    h.inputs['Random Roughness'].default_value = 0.1
    h.inputs['IOR'].default_value = 1.55
    nt.links.new(h.outputs[0], out.inputs['Surface'])
    return m

def add_curves(name, strands, radii, material):
    strands2, radii2 = [], []
    for s, r in zip(strands, radii):
        if len(s) >= 2:
            strands2.append(np.asarray(s, dtype=np.float32)); radii2.append(np.asarray(r, dtype=np.float32))
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([len(s) for s in strands2])
    cu.position_data.foreach_set('vector', np.concatenate(strands2).ravel())
    rad = cu.attributes.new('radius', 'FLOAT', 'POINT')
    rad.data.foreach_set('value', np.concatenate(radii2))
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(material)
    return ob

def taper(n, r0, r1, power=1.0):
    s = np.linspace(0, 1, n)
    return r0 + (r1 - r0) * s ** power

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

class Frame:
    def __init__(self, who):
        cL, cR = eye_centers(who)
        self.c = (cL + cR) / 2
        right = cL - cR; right /= np.linalg.norm(right)
        self.up = np.array([0, 0, 1.0])
        fwd = np.cross(self.up, right); fwd /= np.linalg.norm(fwd)
        # nose protrudes toward -Y in rest pose
        if fwd[1] > 0: fwd = -fwd
        self.fwd = fwd
        self.right = np.cross(fwd, self.up); self.right /= np.linalg.norm(self.right)
    def L(self, P):
        P = np.atleast_2d(P) - self.c
        return np.stack([P @ self.right, P @ self.fwd, P @ self.up], 1)
    def W(self, Lc):
        Lc = np.atleast_2d(Lc)
        return self.c + Lc[:, 0:1] * self.right + Lc[:, 1:2] * self.fwd + Lc[:, 2:3] * self.up
    def Lv(self, v):
        return np.array([np.dot(v, self.right), np.dot(v, self.fwd), np.dot(v, self.up)])
    def Wv(self, v):
        return v[0] * self.right + v[1] * self.fwd + v[2] * self.up

def boundary_loops(T, nv):
    from collections import Counter, defaultdict
    cnt = Counter()
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            cnt[(min(a, b), max(a, b))] += 1
    adj = defaultdict(list)
    for (a, b), n in cnt.items():
        if n == 1:
            adj[a].append(b); adj[b].append(a)
    seen = set(); loops = []
    for s in adj:
        if s in seen: continue
        loop = [s]; seen.add(s); prev = None; cur = s
        while True:
            nxt = [x for x in adj[cur] if x != prev and x not in seen]
            if not nxt: break
            prev, cur = cur, nxt[0]
            loop.append(cur); seen.add(cur)
        loops.append(loop)
    return loops
