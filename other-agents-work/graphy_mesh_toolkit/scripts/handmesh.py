"""Shared helpers: load exported hand npz, finger frames, cross-section profiles."""
import numpy as np

FINGERS = ['index', 'middle', 'ring', 'pinky', 'thumb']

def load(path):
    return dict(np.load(path, allow_pickle=False))

def unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v

def hand_frame(d, side):
    wrist = d[f'{side}_wrist']
    mcp = {f: d[f'{side}_{f}_chain'][0] for f in FINGERS}
    fwd = unit(mcp['middle'] - wrist)
    across = unit(mcp['index'] - mcp['pinky'])
    n = unit(np.cross(fwd, across))
    pc = (wrist + mcp['middle']) * 0.5
    thumb_tip = d[f'{side}_thumb_chain'][3]
    s = np.sign((thumb_tip - pc).dot(n)) or 1.0
    palm_n = n * s
    return dict(wrist=wrist, fwd=fwd, across=across, palm_n=palm_n, dorsal_n=-palm_n)

def closest_on_polyline(P, pts):
    """P: (n,3). returns s (arc length), c (closest point), d (tangent)."""
    lens = [np.linalg.norm(pts[i+1] - pts[i]) for i in range(len(pts)-1)]
    best_d = np.full(len(P), np.inf); S = np.zeros(len(P)); C = np.zeros_like(P); D = np.zeros_like(P)
    acc = 0.0
    for i in range(len(pts)-1):
        a = pts[i]; b = pts[i+1]; dd = b - a; L = lens[i]
        u = (P - a) @ dd / (L*L)
        if i == 0: u = np.minimum(u, 1.0)
        else: u = np.maximum(u, 0.0)
        if i < len(pts)-2: u = np.minimum(u, 1.0)
        c = a + np.outer(u, dd)
        dist = np.linalg.norm(P - c, axis=1)
        m = dist < best_d
        best_d[m] = dist[m]; S[m] = acc + u[m]*L; C[m] = c[m]; D[m] = dd / L
        acc += L
    return S, C, D

def ray_first_hit(origin, direction, T, max_dist=0.03):
    """Moller-Trumbore: distance to the nearest triangle hit along the ray, or None."""
    o = np.asarray(origin); dvec = np.asarray(direction)
    e1 = T[:, 1] - T[:, 0]; e2 = T[:, 2] - T[:, 0]
    p = np.cross(dvec, e2)
    det = np.einsum('ij,ij->i', e1, p)
    ok = np.abs(det) > 1e-12
    inv = np.zeros_like(det); inv[ok] = 1.0 / det[ok]
    tv = o - T[:, 0]
    u = np.einsum('ij,ij->i', tv, p) * inv
    q = np.cross(tv, e1)
    v = (q @ dvec) * inv
    tt = np.einsum('ij,ij->i', e2, q) * inv
    hit = ok & (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9) & (tt > 1e-6) & (tt < max_dist)
    if not hit.any(): return None
    return float(tt[hit].min())

class Hand:
    def __init__(self, d, side):
        self.d = d; self.side = side
        self.V = d[f'{side}_V']; self.F = d[f'{side}_F']
        self.W = d.get(f'{side}_W'); self.WH = d.get(f'{side}_WH')
        self.hf = hand_frame(d, side)
        self.tri = self.V[self.F]

    def nail(self, f):
        return self.d.get(f'{self.side}_{f}_nail')

    def finger_members(self, f):
        if self.W is None:
            return np.ones(len(self.V), bool)
        fi = FINGERS.index(f)
        return self.W[:, fi] > 0.5

    def finger_axis_point(self, ch, s):
        seg = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
        total = sum(seg)
        if s >= total:
            dl = unit(ch[3]-ch[2]); return ch[3] + dl*(s-total), dl
        acc = 0
        for k in range(3):
            if s <= acc + seg[k] or k == 2:
                dl = unit(ch[k+1]-ch[k]); return ch[k] + dl*(s-acc), dl
            acc += seg[k]

    def tip_length(self, f):
        ch = self.d[f'{self.side}_{f}_chain']
        m = self.finger_members(f)
        P = self.V[m]
        S, C, D = closest_on_polyline(P, ch)
        dl = unit(ch[3]-ch[2])
        total = sum(np.linalg.norm(ch[k+1]-ch[k]) for k in range(3))
        tip_s = max(total, np.max(total + (P - ch[3]) @ dl))
        # mesh extent along last segment direction beyond bone tail, using vertices near the tip
        return ch, total, float(tip_s)

    def sections(self, f, nb=60, weld=True):
        """Cross-sections perpendicular to the finger axis at nb stations from t=0..1 of tip length.
        Returns dict of arrays: t, width_pos, width_neg, dorsal, palm, centre(u,v)."""
        ch, total, tip_s = self.tip_length(f)
        base_dn = self.hf['dorsal_n']
        if f == 'thumb':
            P = self.V[self.finger_members(f)]
            X = P - P.mean(0)
            ev, evec = np.linalg.eigh(np.cov(X.T)); tn = evec[:, 0]
            if tn.dot(base_dn) < 0: tn = -tn
            base_dn = tn
        # triangles belonging to this finger: any vertex with weight
        if self.W is not None:
            fi = FINGERS.index(f)
            fw = self.W[:, fi]
            tmask = (fw[self.F] > 0.2).any(axis=1)
        else:
            # MPFB: triangles close to the finger chain
            cen = self.tri.mean(1)
            S, C, D = closest_on_polyline(cen, ch)
            tmask = np.linalg.norm(cen - C, axis=1) < 0.012
        T = self.tri[tmask]
        ts = (np.arange(nb) + 0.5) / nb
        out = {k: np.full(nb, np.nan) for k in ['wu', 'wd', 'dor', 'pal', 'cu', 'cv']}
        out['t'] = ts
        frames = []
        for b, t in enumerate(ts):
            s_ = t * tip_s
            c, dl = self.finger_axis_point(ch, s_)
            dn = unit(base_dn - dl*base_dn.dot(dl))
            lat = unit(np.cross(dl, dn))
            frames.append((c, dl, dn, lat))
            # first pass: centre from plane-section points near the axis
            dist = (T - c) @ dl
            pts = []
            for e0, e1 in ((0, 1), (1, 2), (2, 0)):
                d0 = dist[:, e0]; d1 = dist[:, e1]
                cross = (d0 * d1) < 0
                if not cross.any(): continue
                a = T[cross, e0]; bb = T[cross, e1]
                w = d0[cross] / (d0[cross] - d1[cross])
                pts.append(a + (bb - a) * w[:, None])
            cc = c
            if pts:
                P = np.concatenate(pts)
                u = (P - c) @ lat; v = (P - c) @ dn
                keep = np.hypot(u, v) < 0.016
                if keep.sum() >= 6:
                    u = u[keep]; v = v[keep]
                    cu = (np.percentile(u, 2) + np.percentile(u, 98)) / 2
                    cv = (np.percentile(v, 2) + np.percentile(v, 98)) / 2
                    cc = c + lat*cu + dn*cv
            # second pass: ray casts from the section centre outward
            hits = []
            for vec in (lat, -lat, dn, -dn):
                hits.append(ray_first_hit(cc, vec, T))
            if any(h is None for h in hits):
                continue
            out['wu'][b], out['wd'][b], out['dor'][b], out['pal'][b] = hits
            out['cu'][b] = (cc - c) @ lat; out['cv'][b] = (cc - c) @ dn
        for k in ['wu', 'wd', 'dor', 'pal', 'cu', 'cv']:
            a = out[k]; ok = ~np.isnan(a)
            if ok.sum() >= 2:
                out[k] = np.interp(ts, ts[ok], a[ok])
        out['tip_s'] = tip_s
        seg = [np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]
        out['joints'] = [0.0, seg[0]/tip_s, (seg[0]+seg[1])/tip_s, total/tip_s]
        out['frames'] = frames
        return out
