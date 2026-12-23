"""Pass 5 face/scalp painter (Graphy 2, Dec 16 2026). Original code.
Rasterises the face-material UV triangles of the Pass 5 head to get a 3D position per texel, then paints:
 - clean skin: Pass 3 albedo with the mid-frequency mottling removed fully (lips kept), a calmer, less orange grade,
   soft anatomical warmth (cheeks, nose tip, ears) and a lifted under-eye (no dark circles)
 - a soft feathered brow underlay (so the brow cards sit on a natural shadow of hair, not on bare skin)
 - scalp hair: density field with a feathered, irregular hairline + strand streaks that follow the hair flow
   (Mara: swept back into the bun; Jules: short, falling down/back under the cap)
Also writes per-vertex hair density, thickness and flow for the Blender shell builder.
usage: python3 paint_p5.py <char> <bake_dump.npz> <p3_albedo.png> <out_albedo.png> <out_vertex.npz>"""
import sys, math, numpy as np
from PIL import Image
from scipy import ndimage
CH, BD, ALB, OUT, OUTV = sys.argv[1:6]
BROWTEX = sys.argv[6]
D = np.load(BD); co = D["co"]; nr = D["nr"]; T = D["T"]; TU = D["TU"]
src = np.asarray(Image.open(ALB).convert("RGB"), dtype=np.float64) / 255.0
H, W = src.shape[:2]
# ---------------------------------------------------------------- rasterise: position + normal per texel
pos = np.zeros((H, W, 3)); nrm = np.zeros((H, W, 3)); valid = np.zeros((H, W), bool)
for t, uv in zip(T, TU):
    px = uv[:, 0] * W - 0.5; py = (1.0 - uv[:, 1]) * H - 0.5
    x0 = max(int(math.floor(px.min())) - 1, 0); x1 = min(int(math.ceil(px.max())) + 1, W - 1)
    y0 = max(int(math.floor(py.min())) - 1, 0); y1 = min(int(math.ceil(py.max())) + 1, H - 1)
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    d = (py[1] - py[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (py[0] - py[2])
    if abs(d) < 1e-12: continue
    l0 = ((py[1] - py[2]) * (gx - px[2]) + (px[2] - px[1]) * (gy - py[2])) / d
    l1 = ((py[2] - py[0]) * (gx - px[2]) + (px[0] - px[2]) * (gy - py[2])) / d
    l2 = 1 - l0 - l1; e = -0.02
    m = (l0 >= e) & (l1 >= e) & (l2 >= e)
    if not m.any(): continue
    L = np.stack([l0[m], l1[m], l2[m]], -1)
    pos[gy[m], gx[m]] = L @ co[t]; nrm[gy[m], gx[m]] = L @ nr[t]; valid[gy[m], gx[m]] = True
# dilate into the gutters so mip levels never pull black
idx = ndimage.distance_transform_edt(~valid, return_distances=False, return_indices=True)
pos_f = pos[idx[0], idx[1]]; nrm_f = nrm[idx[0], idx[1]]
nrm_f /= np.maximum(np.linalg.norm(nrm_f, axis=-1, keepdims=True), 1e-9)
print("texels", valid.sum())
EL, ER_ = D["eye_L"], D["eye_R"]; ez = float(EL[2]); ey = float(EL[1])
topz = co[:, 2].max()
headsel = co[:, 2] > topz - 0.2
hcy = float((co[headsel][:, 1].min() + co[headsel][:, 1].max()) / 2)
hc = np.array([0.0, hcy, ez + 0.02])
MO = D["Mouth"]; mc = np.array([0.0, MO[:, 1].min(), (MO[:, 2].min() + MO[:, 2].max()) / 2])
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def g3(P, c, r): return np.exp(-np.sum((P - c) ** 2, -1) / (2 * r * r))
rng = np.random.default_rng(5 if CH == "mara" else 9)
def noise3(P, freq, n=6, seed=0):
    r_ = np.random.default_rng(seed); out = np.zeros(P.shape[:-1])
    for k in range(n):
        d = r_.normal(size=3); d /= np.linalg.norm(d); f = freq * (1.0 + 0.35 * k)
        out += np.sin((P @ d) * f * 2 * math.pi + r_.uniform(0, 6.28)) / math.sqrt(n)
    return out * 0.7
def noise1(x, period_n=4096, smooth=1.5, seed=0):
    r_ = np.random.default_rng(seed); a = ndimage.gaussian_filter1d(r_.normal(size=period_n), smooth, mode="wrap")
    a = (a - a.mean()) / (a.std() + 1e-9); xi = np.mod(x, 1.0) * period_n; i0 = np.floor(xi).astype(int); f = xi - i0
    return a[i0 % period_n] * (1 - f) + a[(i0 + 1) % period_n] * f
# ---------------------------------------------------------------- 1. clean skin
def gblur_masked(A, sg, msk):
    num = np.stack([ndimage.gaussian_filter(A[..., c] * msk, sg) for c in range(3)], -1)
    den = ndimage.gaussian_filter(msk.astype(float), sg)[..., None]; return num / np.maximum(den, 1e-4)
lum = src.mean(-1); smask = (lum > 0.03) & valid
fine = gblur_masked(src, 1.2, smask); broad = gblur_masked(src, 48.0, smask)
lips = g3(pos_f * np.array([1.0, 1.0, 1.6]), mc * np.array([1.0, 1.0, 1.6]), 0.012)    # keep the painted lip colour
lips = ss(0.35, 0.8, lips)
ratio = np.clip(fine / np.maximum(broad, 1e-4), 0.5, 2.0)
clean = broad * ratio ** 0.10              # keep only a whisper of the mottling (pores come from the shader)
skin = clean * (1 - lips[..., None]) + fine * lips[..., None]
# grade: calmer and less orange (each lead keeps their own tone)
GR = {"jules": dict(sat=0.86, warm=np.array([0.99, 0.985, 1.0]), val=1.03), "mara": dict(sat=0.84, warm=np.array([1.0, 0.985, 1.0]), val=1.05)}[CH]
gy_ = skin.mean(-1, keepdims=True); skin = (gy_ + (skin - gy_) * GR["sat"]) * GR["warm"] * GR["val"]
P_ = pos_f
# anatomical warmth: cheeks, nose tip, ears; lifted under-eye (no dark circles)
red = np.array([1.0, 0.86, 0.84])
ch_ = sum(g3(P_, np.array([sx * 0.042, ey + 0.012, ez - 0.03]), 0.014) for sx in (1, -1))
nt = g3(P_, np.array([0.0, ey - 0.035, ez - 0.045]), 0.010)
ear = ss(0.075, 0.085, np.abs(P_[..., 0])) * ss(ez + 0.02, ez - 0.01, P_[..., 2]) * ss(ez - 0.08, ez - 0.05, P_[..., 2])
warm = np.clip(ch_ * (0.10 if CH == "mara" else 0.06) + nt * 0.07 + ear * 0.06, 0, 0.2)[..., None]
skin = skin * (1 - warm) + skin * red * warm
under = sum(g3(P_ * np.array([1, 1, 1.8]), np.array([sx * 0.030, ey + 0.004, (ez - 0.016) * 1.8]), 0.009) for sx in (1, -1))
skin = skin * (1 + 0.08 * under[..., None])
# ---------------------------------------------------------------- 2. brow underlay (soft, feathered)
def brow_density(Pq, X, U):
    out = np.zeros(Pq.shape[:-1])
    nb = 24; cen = []; hw = []
    for k in range(nb):
        s_ = (U[:, 0] >= k / nb) & (U[:, 0] <= (k + 1) / nb)
        if s_.sum() < 2: continue
        u = (k + 0.5) / nb; mid = X[s_].mean(0)
        cen.append((u, mid))
    for u, c in cen:
        w = 0.0042 * (1.0 - 0.55 * ss(0.35, 1.0, u)) * (0.85 + 0.15 * ss(0.0, 0.12, u))
        out = np.maximum(out, np.exp(-np.sum(((Pq - c) * np.array([0.55, 1.0, 1.0])) ** 2, -1) / (2 * w * w)))
    return out
brow = np.maximum(brow_density(P_, D["Brow_L"], D["Brow_L_uv"]), brow_density(P_, D["Brow_R"], D["Brow_R_uv"]))
bgrain = 0.75 + 0.25 * noise3(P_, 900.0, seed=3)
BC = {"jules": np.array([0.20, 0.135, 0.09]), "mara": np.array([0.13, 0.085, 0.06])}[CH]
ba = np.clip(brow * bgrain * 0.18, 0, 0.25)[..., None]      # faint shadow of hair under the painted brow
skin = skin * (1 - ba) + BC * ba
# the brow itself: the hair-by-hair brow card texture projected onto the skin (local least-squares UV fit
# from the 8 nearest card vertices), so the brow is part of the skin: no floating card edge, no hard line
BT = np.asarray(Image.open(BROWTEX).convert("RGBA"), dtype=np.float64) / 255.0
def project_brow(X, U):
    from scipy.spatial import cKDTree
    c = X.mean(0); r = np.linalg.norm(X - c, axis=1).max() + 0.004
    sel = valid & (np.linalg.norm(P_ - c, axis=-1) < r)
    Q = P_[sel]; tr = cKDTree(X); d, nn = tr.query(Q, k=10)
    Xn = X[nn] - Q[:, None, :]; Un = U[nn]
    Am = np.concatenate([Xn, np.ones(Xn.shape[:2] + (1,))], -1)          # u = a.x + b (local linear)
    w = 1.0 / (d + 0.002) ** 2; Aw = Am * w[..., None]
    sol = np.linalg.solve(np.einsum("nki,nkj->nij", Aw, Am) + np.eye(4) * 1e-9, np.einsum("nki,nkc->nic", Aw, Un))
    uv = sol[:, 3, :]                                                     # value at the texel itself
    dist = d[:, 0]
    ok = (uv[:, 0] > -0.02) & (uv[:, 0] < 1.02) & (uv[:, 1] > 0) & (uv[:, 1] < 1) & (dist < 0.006)
    hh, ww = BT.shape[:2]
    xs = np.clip(uv[:, 0], 0, 1) * (ww - 1); ys = (1 - np.clip(uv[:, 1], 0, 1)) * (hh - 1)
    smp = np.stack([ndimage.map_coordinates(BT[..., ch], [ys, xs], order=1) for ch in range(4)], -1)
    smp[~ok, 3] = 0
    return sel, smp
for side in ("L", "R"):
    sel_, smp = project_brow(D["Brow_" + side], D["Brow_" + side + "_uv"])
    a_ = np.clip(smp[:, 3] * 1.15, 0, 0.92)[:, None]
    cur = skin[sel_]
    skin[sel_] = cur * (1 - a_) + smp[:, :3] * a_
# ---------------------------------------------------------------- 3. scalp hair
th = np.degrees(np.arctan2(P_[..., 0], -(P_[..., 1] - hc[1])))
ath = np.abs(th)
if CH == "mara":
    HL = [(0, .072), (18, .070), (34, .060), (48, .042), (60, .022), (70, .004), (78, -.010), (84, -.008), (89, .012), (100, .022), (112, .012), (125, -.012), (145, -.050), (165, -.072), (180, -.078)]
    HCOL = np.array([0.085, 0.052, 0.036]); HCOL2 = np.array([0.20, 0.13, 0.085])
else:
    HL = [(0, .050), (40, .044), (50, .040), (62, .026), (72, .004), (80, -.020), (86, -.022), (90, .016), (104, .024), (118, .0), (140, -.045), (160, -.07), (180, -.078)]
    HCOL = np.array([0.13, 0.085, 0.055]); HCOL2 = np.array([0.30, 0.20, 0.125])
def zh(a): return ez + np.interp(a, [h[0] for h in HL], [h[1] for h in HL])
def hair_fields(Pq, Nq):
    thq = np.degrees(np.arctan2(Pq[..., 0], -(Pq[..., 1] - hc[1]))); aq = np.abs(thq)
    dz = Pq[..., 2] - zh(aq)
    edge_n = noise3(Pq, 55.0, seed=11) * (0.0022 if CH == "mara" else 0.0040)
    dens = ss(-0.0035, 0.0085 if CH == "mara" else 0.0110, dz + edge_n)
    # flow direction (unit, tangent to the scalp)
    if CH == "mara":
        Pb = np.array([0.0, 0.040, ez + 0.090]) if "HairBun" not in D else np.array([0.0, D["HairBun"][:, 1].min() + 0.012, D["HairBun"][:, 2].mean()])
        f = Pb - Pq
        ax = Pb - hc; ax /= np.linalg.norm(ax)
        q = Pq - Pb; q = q - (q @ ax)[..., None] * ax
        e1 = np.cross(ax, [1.0, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        across = (np.arctan2(q @ e2, q @ e1) / (2 * math.pi)) % 1.0
        along = np.linalg.norm(Pq - Pb, axis=-1)
    else:
        f = np.stack([np.zeros_like(Pq[..., 0]), 0.35 * np.ones_like(Pq[..., 0]), -np.ones_like(Pq[..., 0])], -1)
        across = ((thq + 180.0) / 360.0 + 0.004 * noise3(Pq, 30.0, seed=4)) % 1.0
        along = Pq[..., 2]
    f = f - (np.sum(f * Nq, -1))[..., None] * Nq; f /= np.maximum(np.linalg.norm(f, axis=-1, keepdims=True), 1e-9)
    return dens, f, across, along, dz
dens, flow, across, along, dz = hair_fields(P_, nrm_f)
nstr = 900 if CH == "mara" else 700
s1 = noise1(across * (nstr / 4096.0) * 4096 / 4096 * 1.0 + 0.0, seed=21)   # placeholder (overwritten below)
s1 = noise1(across * nstr / 4096.0 * 4.0, period_n=4096, smooth=1.2, seed=21)
s2 = noise1(across * nstr / 4096.0 * 1.3 + along * 0.4, period_n=4096, smooth=2.5, seed=22)
clump = noise1(across * 0.09 + along * 0.02, period_n=1024, smooth=3.0, seed=23)
streak = np.clip(0.55 + 0.22 * s1 + 0.15 * s2 + 0.10 * clump, 0, 1.2)
hcol = HCOL[None, None, :] * (0.65 + 0.7 * streak[..., None])
hcol = hcol * (1 - 0.25 * ss(0.4, 1.0, streak))[..., None] + HCOL2 * 0.25 * ss(0.4, 1.0, streak)[..., None]
# edge: individual fine hairs thin out the density toward the skin (feathered, not a cut line)
edge = 1.0 - dens
hairmask = dens * np.clip(1.0 - edge * (0.55 - 0.45 * s1), 0, 1)
hairmask = np.clip(hairmask, 0, 1)
# skin under thin hair at the hairline darkens slightly (scalp shadow)
out = skin * (1 - hairmask[..., None]) + hcol * hairmask[..., None]
out = out * (1 - 0.10 * (ss(0.0, 0.5, dens) * (1 - hairmask))[..., None])
out = np.clip(out, 0, 1)
out[~valid & ~(ndimage.binary_dilation(valid, iterations=6))] = 0
Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(OUT)
# ---------------------------------------------------------------- 4. per-vertex hair data for the shell
vd, vf, va, val, vdz = hair_fields(co, nr / np.maximum(np.linalg.norm(nr, axis=-1, keepdims=True), 1e-9))
np.savez(OUTV, dens=vd, flow=vf, dz=vdz, hc=hc, ez=ez)
print("PAINT_OK", OUT, "hair texels", int((hairmask > 0.5).sum()), "verts dens>0.05", int((vd > 0.05).sum()))
