"""GRA-51 fast second skin layer + signed distance (numpy/scipy only).

SkinLayer: body duplicated and pushed out by delta along outward welded vertex normals.
Signed distance to the shell (+ outside, - inside):
  * exact closest point on the shell triangles (vectorized, verified against brute force);
  * sign from pseudonormals (face / angle-weighted vertex / edge normals);
  * rim handling: the body skin is open where it goes under clothes (wrist / neck rims). A cloth point
    whose closest shell feature lies on such a rim can sit past the opening and read as 'inside'.
    Those few points get the reliable generalized winding number of the hit body piece instead.
"""
import numpy as np, sys
sys.path.insert(0, '/workspace/gra51_skin_layer')
from skinclip import weld, vertex_normals, components_of
from fastgeom import TriMesh, overlap_pairs
from scipy.spatial import cKDTree

def boundary_info(n, TW):
    cnt = {}
    for t in TW:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            k = (min(a, b), max(a, b)); cnt[k] = cnt.get(k, 0) + 1
    bv = np.zeros(n, bool); be = set()
    for (a, b), c in cnt.items():
        if c == 1:
            bv[a] = True; bv[b] = True; be.add((a, b))
    return bv, be

def pseudonormals(VW, TW):
    A, B, C = VW[TW[:, 0]], VW[TW[:, 1]], VW[TW[:, 2]]
    fn = np.cross(B - A, C - A)
    fn = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-20)
    vn = np.zeros_like(VW)
    for k in range(3):
        p0 = VW[TW[:, k]]; p1 = VW[TW[:, (k + 1) % 3]]; p2 = VW[TW[:, (k + 2) % 3]]
        u = p1 - p0; v = p2 - p0
        u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-20)
        v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-20)
        ang = np.arccos(np.clip(np.einsum('ij,ij->i', u, v), -1, 1))
        np.add.at(vn, TW[:, k], ang[:, None] * fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-20)
    en = {}
    for fi, t in enumerate(TW):
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            key = (min(a, b), max(a, b))
            en[key] = en.get(key, 0) + fn[fi]
    return fn, vn, en

def winding_batch(Q, V, T, chunk_bytes=2.0e8):
    A = V[T[:, 0]]; B = V[T[:, 1]]; C = V[T[:, 2]]
    out = np.empty(len(Q))
    chunk = max(1, int(chunk_bytes / (max(len(T), 1) * 8 * 12)))
    for s0 in range(0, len(Q), chunk):
        q = Q[s0:s0 + chunk][:, None, :]
        a = A[None] - q; b = B[None] - q; c = C[None] - q
        la = np.sqrt(np.einsum('ijk,ijk->ij', a, a)); lb = np.sqrt(np.einsum('ijk,ijk->ij', b, b)); lc = np.sqrt(np.einsum('ijk,ijk->ij', c, c))
        num = np.einsum('ijk,ijk->ij', a, np.cross(b, c))
        den = la * lb * lc + np.einsum('ijk,ijk->ij', a, b) * lc + np.einsum('ijk,ijk->ij', b, c) * la + np.einsum('ijk,ijk->ij', c, a) * lb
        out[s0:s0 + chunk] = (2.0 * np.arctan2(num, den)).sum(1) / (4 * np.pi)
    return out

class SkinLayer:
    def __init__(self, V, T, delta=0.0002):
        self.V0 = np.asarray(V, np.float64); self.T = np.asarray(T, np.int64)
        self.inv, self.VW0, self.TW = weld(self.V0, self.T)
        self.NW = vertex_normals(self.VW0, self.TW)
        ncomp, self.lab = components_of(len(self.VW0), self.TW)
        self.comps = [self.TW[self.lab[self.TW[:, 0]] == c] for c in range(ncomp)]
        self.comps = [t for t in self.comps if len(t) >= 20]
        self.bv, self.be = boundary_info(len(self.VW0), self.TW)
        # face -> welded vertex ids, component id
        self.TW_of_T = self.inv[self.T]
        self.edge_b = np.zeros((len(self.TW), 3), bool)  # edge (k,k+1) of welded tri is open rim
        for k in range(3):
            a = self.TW[:, k]; b = self.TW[:, (k + 1) % 3]
            self.edge_b[:, k] = [((min(x, y), max(x, y)) in self.be) for x, y in zip(a, b)]
        self.face_comp = self.lab[self.TW_of_T[:, 0]]
        self.face_touches_rim = self.bv[self.TW_of_T].any(1)
        self.set_delta(delta)

    def set_delta(self, delta):
        self.delta = delta
        self.S = self.V0 + delta * self.NW[self.inv]
        # welded shell = welded body + delta * normals (do NOT re-weld: np.unique reorders vertices)
        self.SW = self.VW0 + delta * self.NW
        self.mesh = TriMesh(self.S, self.T)
        self.FN, self.VN, self.EN = pseudonormals(self.SW, self.TW)
        self.btree = cKDTree(self.SW[self.bv]) if self.bv.any() else None

    rim_check_dist = 0.008
    def rim_dist(self, CP):
        if self.btree is None: return np.full(len(CP), np.inf)
        return self.btree.query(CP)[0]

    def _pseudo_sign(self, Q, CP, fi, reg):
        tw = self.TW_of_T[fi]
        N = self.FN[fi].copy()
        for code, (a, b) in ((4, (0, 1)), (5, (1, 2)), (6, (2, 0))):
            m = reg == code
            if m.any():
                ka = np.minimum(tw[m, a], tw[m, b]); kb = np.maximum(tw[m, a], tw[m, b])
                N[m] = np.array([self.EN[(x, y)] for x, y in zip(ka, kb)])
        for code, a in ((1, 0), (2, 1), (3, 2)):
            m = reg == code
            N[m] = self.VN[tw[m, a]]
        s = np.einsum('ij,ij->i', Q - CP, N)
        return np.where(s >= 0, 1.0, -1.0), N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)

    def _feature_on_rim(self, fi, reg):
        tw = self.TW_of_T[fi]
        on = np.zeros(len(fi), bool)
        for code, a in ((1, 0), (2, 1), (3, 2)):
            m = reg == code
            on[m] = self.bv[tw[m, a]]
        for code, k in ((4, 0), (5, 1), (6, 2)):
            m = reg == code
            on[m] = self.edge_b[fi[m], k]
        # face interior: only suspicious if the face borders a rim and the point is near it
        m = reg == 0
        on[m] = self.face_touches_rim[fi[m]]
        return on

    def winding_local(self, Q, fi):
        out = np.zeros(len(Q))
        fc = self.face_comp[fi]
        for c in np.unique(fc):
            m = fc == c
            Tc = self.TW[self.lab[self.TW[:, 0]] == c]
            out[m] = winding_batch(Q[m], self.SW, Tc)
        return out

    def signed(self, Q, method='rim', near=0.06, rim_face_band=0.006, far=0.05):
        """returns s, CP, fi, N (unit pseudonormal), d"""
        Q = np.asarray(Q, np.float64)
        d, CP, fi, reg = self.mesh.closest(Q, far=far if method != 'wind' else None)
        sg, N = self._pseudo_sign(Q, CP, fi, reg)
        faraway = fi < 0
        if faraway.any():
            # far points: outside, direction = from nearest vertex
            sg[faraway] = 1.0
            NN = Q[faraway] - CP[faraway]
            N[faraway] = NN / np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-20)
        if method != 'pseudo' and self.bv.any():
            # (v2) no distance cap here: rim-feature hits farther than 'near' (60 mm) that the pseudonormal
            # reads as INSIDE were never checked and were almost all false 'inside' (e.g. hoodie points
            # 60-113 mm past the neck rim). Only rim candidates read as inside get the winding check.
            on = self._feature_on_rim(fi, reg) & (fi >= 0)
            # face interior hits only count as rim candidates if CP is close to the rim
            fm = on & (reg == 0)
            if fm.any():
                on[np.where(fm)[0]] = self.rim_dist(CP[fm]) < rim_face_band
            # winding only where the pseudonormal answer can be wrong at a rim:
            #  - rim candidate read as INSIDE (often a point past the opening), or
            #  - rim candidate read as OUTSIDE but close (< rim_check_dist): rare inside points near rim faces
            pin = sg < 0
            chk = on & (pin | (d < self.rim_check_dist))
            sg[on & ~pin & ~(d < self.rim_check_dist)] = 1.0
            cand = np.where(chk)[0]
            if len(cand):
                w = self.winding_local(Q[cand], fi[cand])
                sg[cand] = np.where(np.abs(w) > 0.5, -1.0, 1.0)
        if method == 'wind':
            sg = np.ones(len(Q))
            cand = np.where(d < near)[0]
            w = self.winding_local(Q[cand], fi[cand])
            sg[cand] = np.where(np.abs(w) > 0.5, -1.0, 1.0)
        return sg * d, CP, fi, N, d

    def intersections(self, C, TC, mesh=None):
        MC = mesh if mesh is not None else TriMesh(C, TC)
        a, b = overlap_pairs(self.mesh, MC)
        return len(a), np.unique(b), np.unique(a)
