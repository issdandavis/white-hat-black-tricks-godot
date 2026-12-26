import bpy, math, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def evaluated_mesh(obj, dg):
    eo = obj.evaluated_get(dg)
    me = eo.to_mesh()
    V = np.array([tuple(eo.matrix_world @ v.co) for v in me.vertices])
    me.calc_loop_triangles()
    T = [tuple(t.vertices) for t in me.loop_triangles]
    return V, T

class Surf:
    def __init__(self, V, T):
        self.V = V; self.T = T
        self.bvh = BVHTree.FromPolygons([Vector(v) for v in V], T, all_triangles=True)
        # vertex normals
        N = np.zeros_like(V)
        for a,b,c in T:
            n = np.cross(V[b]-V[a], V[c]-V[a])
            N[a]+=n; N[b]+=n; N[c]+=n
        ln = np.linalg.norm(N,axis=1,keepdims=True); ln[ln==0]=1
        self.N = N/ln
        # triangle areas + cdf
        A = []
        for a,b,c in T:
            A.append(0.5*np.linalg.norm(np.cross(V[b]-V[a], V[c]-V[a])))
        A = np.array(A); self.A = A
        self.cdf = np.cumsum(A)/A.sum()
    def sample(self, rng, mask_fn=None, tries=200):
        for _ in range(tries):
            r = rng.random()
            ti = int(np.searchsorted(self.cdf, r))
            a,b,c = self.T[ti]
            u,v = rng.random(), rng.random()
            if u+v>1: u,v = 1-u,1-v
            p = self.V[a] + u*(self.V[b]-self.V[a]) + v*(self.V[c]-self.V[a])
            n = self.N[a] + u*(self.N[b]-self.N[a]) + v*(self.N[c]-self.N[a])
            n = n/ (np.linalg.norm(n)+1e-12)
            if mask_fn is None or mask_fn(p, n):
                return p, n
        return None
    def closest(self, p):
        loc, nor, idx, dist = self.bvh.find_nearest(Vector(p))
        return np.array(loc), np.array(nor), dist

def make_curves(name, strands, radii, material, parent_rig=None, bone=None):
    """strands: list of (N,3) arrays. radii: list of (N,) arrays"""
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([len(s) for s in strands])
    pos = np.concatenate(strands, axis=0).astype(np.float32).ravel()
    cu.position_data.foreach_set('vector', pos)
    rad = cu.attributes.new('radius', 'FLOAT', 'POINT')
    rad.data.foreach_set('value', np.concatenate(radii).astype(np.float32))
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(material)
    if parent_rig is not None:
        ob.parent = parent_rig
        if bone:
            ob.parent_type = 'BONE'
            ob.parent_bone = bone
            # bone parenting uses bone tail; compensate so world positions stay
            bpy.context.view_layer.update()
            ob.matrix_world = np_to_mat(np.eye(4))
    return ob

def np_to_mat(a):
    from mathutils import Matrix
    return Matrix(a.tolist())

def hair_material(name, melanin=0.7, redness=0.3, roughness=0.28, radial_roughness=0.4, tint=(1,1,1,1), random_color=0.15):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'MELANIN'
    def setin(sock, val):
        if sock in h.inputs:
            h.inputs[sock].default_value = val
    setin('Melanin', melanin)
    setin('Melanin Redness', redness)
    setin('Roughness', roughness)
    setin('Radial Roughness', radial_roughness)
    setin('Random Roughness', 0.1)
    setin('Random Color', random_color)
    setin('IOR', 1.55)
    nt.links.new(h.outputs[0], out.inputs['Surface'])
    return m
