"""Dec 16 pass 3 (Graphy 2): painted face-detail bake from the rest-pose position map (fix_p3.py).
Writes per character, 1024^2, into the character folder of the scratch slice:
  <c>_face_detail.png  R lips   G blush (cheeks, nose tip, chin)   B eye-socket / under-eye shade   A stubble dots
  <c>_face_paint.png   RG wrinkle + lip-line detail normal (tangent space, OpenGL +Y)   B spots (freckles, moles, age spots)   A crease cavity
All features are placed in 3D from face landmarks (eyes, nose tip, mouth, chin), so they land on the right spot for each head.
Original procedural work; no external assets. usage: python3 bake_face_p3.py <bakedir> <outroot> [chars]"""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage
BK, OUTROOT = sys.argv[1], sys.argv[2]
CHARS = sys.argv[3].split(",") if len(sys.argv) > 3 else ["jules", "mara", "theo", "gus"]
PROF = {   # per-character character: age lines, stubble, spot kinds
    "jules": dict(wrinkle=0.22, naso=0.25, forehead=0.10, crows=0.10, stubble=0.55, freckles=0, moles=2, blem=1, age_spots=0, seed=11),
    "mara":  dict(wrinkle=0.18, naso=0.18, forehead=0.05, crows=0.08, stubble=0.0, freckles=260, moles=1, blem=0, age_spots=0, seed=23),
    "theo":  dict(wrinkle=0.30, naso=0.30, forehead=0.18, crows=0.12, stubble=0.85, freckles=70, moles=3, blem=2, age_spots=0, seed=37),
    "gus":   dict(wrinkle=1.00, naso=1.00, forehead=1.00, crows=1.00, stubble=0.75, freckles=0, moles=2, blem=0, age_spots=16, seed=41),
}
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def gauss(d2, s): return np.exp(-d2 / (2 * s * s))
for ch in CHARS:
    pr = PROF[ch]; rng = np.random.default_rng(pr["seed"])
    P = np.load(f"{BK}/{ch}_pos.npy"); N = np.load(f"{BK}/{ch}_nrm.npy"); MK = np.load(f"{BK}/{ch}_msk.npy").astype(bool)
    L = {k: np.array(v) if isinstance(v, list) else v for k, v in json.load(open(f"{BK}/{ch}_landmarks.json")).items()}
    # fill the gutter around the island with the nearest valid texel (no seams in mips)
    idx = ndimage.distance_transform_edt(~MK, return_distances=False, return_indices=True)
    P = P[idx[0], idx[1]]; N = N[idx[0], idx[1]]
    near = ndimage.distance_transform_edt(~MK) < 6
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x)
    nn = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    front = ss(0.05, 0.45, -nn[..., 1])          # faces forward (-Y in Blender)
    eL, eR, nose, mo, mf, chin = L["eye_l"], L["eye_r"], L["nose_tip"], L["mouth"], L["mouth_front"], L["chin"]
    ez = (eL[2] + eR[2]) / 2; ex = (abs(eL[0]) + abs(eR[0])) / 2; s = abs(eL[0] - eR[0])
    texel = float(np.median(np.linalg.norm(P[1:, :] - P[:-1, :], axis=-1)[MK[1:, :] & MK[:-1, :]]))
    # ---------------- lips (R): cupid's-bow upper lip + fuller lower lip, front of the mouth only
    w = L["mouth_halfwidth"] * 0.74
    z0 = mo[2] + 0.0015                      # lip seam
    u = np.clip(ax / w, 0, 1.5)
    up_h = 0.0082 * np.clip(1 - u ** 2, 0, 1) ** 0.55 * (1 - 0.18 * np.exp(-(ax / 0.004) ** 2))   # bow dip at the centre
    lo_h = 0.0100 * np.clip(1 - u ** 2, 0, 1) ** 0.5
    dz = z - z0
    lipu = ss(0.0, 0.0012, up_h - dz) * ss(-0.001, 0.0, dz)
    lipl = ss(0.0, 0.0014, lo_h + dz) * ss(0.001, 0.0, dz) 
    lips = np.clip(lipu + lipl, 0, 1) * ss(mf[1] + 0.016, mf[1] + 0.006, y) * (u < 1.05)
    lips = ndimage.gaussian_filter(lips, 1.2)
    # ---------------- blush (G)
    cz = ez - 0.030; cx = ex + 0.006
    blush = 0.9 * gauss((ax - cx) ** 2 + ((z - cz) * 1.25) ** 2, 0.015) * ss(0.0, 0.3, -nn[..., 1] + 0.3)
    blush += 0.65 * gauss((x - nose[0]) ** 2 + (z - nose[2]) ** 2 + (y - nose[1]) ** 2, 0.008)
    blush += 0.30 * gauss(x ** 2 + ((z - chin[2]) * 1.2) ** 2, 0.011) * front
    blush += 0.18 * gauss(x ** 2 + ((z - (ez + 0.05)) * 0.8) ** 2, 0.02) * front
    blush = np.clip(blush, 0, 1)
    # ---------------- eye socket / under-eye (B)
    sock = np.zeros_like(x)
    for e in (eL, eR):
        dx = x - e[0]; dzz = z - e[2]
        sock += 0.85 * gauss((dx / 1.0) ** 2 + ((dzz + 0.012) / 0.5) ** 2, 0.0085)      # under-eye
        sock += 0.55 * gauss((dx / 1.1) ** 2 + ((dzz - 0.0105) / 0.45) ** 2, 0.0065)    # lid crease
        sock += 0.50 * gauss((x - e[0] * 0.55) ** 2 + (dzz + 0.002) ** 2, 0.0045)       # inner corner
    sock = np.clip(sock * ss(e[1] + 0.03, e[1] + 0.005, y), 0, 1)
    # ---------------- stubble zone + dots (A)
    zone = ss(nose[2] - 0.006, nose[2] - 0.014, z) * ss(chin[2] - 0.045, chin[2] - 0.02, z) * ss(0.075, 0.055, ax)
    zone *= np.clip(1 - 1.3 * ndimage.gaussian_filter(lips, 2.5), 0, 1)
    zone *= ss(0.0, 0.25, -nn[..., 1] + 0.35) + ss(0.7, 0.9, nn[..., 2] * -1)   # front/side of jaw + under the chin
    zone = np.clip(zone, 0, 1) * (z < nose[2] - 0.004)
    # moustache band is a touch denser, cheek line fades
    zone *= 0.75 + 0.25 * gauss(x ** 2 + (z - (nose[2] + z0) / 2) ** 2, 0.012) / 1.0
    hair = rng.random(x.shape); dots = ss(0.80, 0.93, hair)
    dots = np.maximum(dots, 0.5 * ndimage.gaussian_filter(dots, 0.7))
    stub = np.clip(zone * pr["stubble"], 0, 1) * (0.25 + 0.75 * dots)
    # ---------------- height field (mm) for the detail normal
    H = np.zeros_like(x)
    # lip vertical lines
    H -= 0.06 * lips * (0.5 + 0.5 * np.sin(x / 0.0011 * 2 * np.pi + 2 * np.sin(z * 900))) ** 4 * pr["wrinkle"] / max(pr["wrinkle"], 0.2)
    # forehead lines
    fz = ez + 0.028
    fh = ss(fz, fz + 0.008, z) * ss(fz + 0.06, fz + 0.045, z) * ss(0.06, 0.045, ax)
    ph = ((z - fz) + 0.0018 * np.sin(x * 70) + 0.0008 * np.sin(x * 190)) / 0.0105
    groove = np.exp(-((ph - np.round(ph)) ** 2) / (2 * 0.09 ** 2))
    H -= 0.42 * pr["forehead"] * fh * groove * (0.6 + 0.4 * np.sin(x * 40 + 1.3) ** 2)
    # crow's feet (outer corners only)
    for sgn, e in ((1, eL), (-1, eR)):
        ox = e[0] + sgn * 0.0175; dx = (x - ox) * sgn; dzz = z - e[2]
        r = np.sqrt(dx ** 2 + dzz ** 2); ang = np.arctan2(dzz, np.maximum(dx, 1e-5))
        cf = ss(0.002, 0.005, r) * ss(0.017, 0.009, r) * (dx > -0.002) * ss(1.3, 0.8, np.abs(ang))
        H -= 0.30 * pr["crows"] * cf * np.clip(np.sin(ang * 9 + r * 300) , 0, 1) ** 3
    # nasolabial folds: nose wing -> past the mouth corner
    for sgn in (1, -1):
        A_ = np.array([sgn * 0.017, nose[2] + 0.002]); B_ = np.array([sgn * (L["mouth_halfwidth"] * 0.95 + 0.006), z0 - 0.014])
        q = np.stack([x, z], -1); t = np.clip(((q - A_) @ (B_ - A_)) / np.dot(B_ - A_, B_ - A_), 0, 1)
        d = np.linalg.norm(q - (A_ + t[..., None] * (B_ - A_)), axis=-1) - 0.0025 * np.sin(np.pi * t)
        H -= 0.55 * pr["naso"] * np.exp(-(d / 0.0024) ** 2) * np.sin(np.pi * np.clip(t * 1.1, 0, 1)) * front
    # under-eye fold (older faces)
    for e in (eL, eR):
        d = np.abs((z - (e[2] - 0.0115 - 0.06 * (x - e[0]) ** 2 / 0.0004 * 0.01)))
        H -= 0.22 * max(pr["wrinkle"] - 0.3, 0) * np.exp(-(d / 0.0011) ** 2) * gauss((x - e[0] - 0.002) ** 2, 0.008)
    # fine skin creases everywhere (very light), stronger with age
    fine = ndimage.gaussian_filter(rng.standard_normal(x.shape), 1.6)
    H += 0.035 * (0.4 + pr["wrinkle"]) * fine / fine.std()
    Hs = ndimage.gaussian_filter(H, 0.8) * 1e-3   # metres
    gy, gx = np.gradient(Hs, texel)
    nx, ny = -gx, gy   # image rows run down (= -V); OpenGL +Y = +V
    nz = np.ones_like(nx); ln = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    cav = np.clip(-ndimage.gaussian_filter(H - ndimage.gaussian_filter(H, 4), 1.0) * 3.0, 0, 1)
    # ---------------- spots (B of paint)
    spots = np.zeros_like(x)
    valid = np.where(MK.ravel())[0]; Pf = P.reshape(-1, 3)
    def splat(n, region_fn, rad, amp, jitter=0.4):
        nonlocal_spots = np.zeros(Pf.shape[0], np.float32)
        cand = valid[region_fn(Pf[valid])]
        if len(cand) == 0 or n == 0: return nonlocal_spots
        pick = rng.choice(cand, size=min(n, len(cand)), replace=False)
        sub = valid
        for c in Pf[pick]:
            rr = rad * (1 + jitter * (rng.random() - 0.5) * 2)
            d2 = ((Pf[sub] - c) ** 2).sum(1)
            m = d2 < (3 * rr) ** 2
            v = amp * (0.6 + 0.4 * rng.random()) * np.exp(-d2[m] / (2 * rr * rr))
            nonlocal_spots[sub[m]] = np.maximum(nonlocal_spots[sub[m]], v)
        return nonlocal_spots
    def frk(Q):   # nose bridge + upper cheeks
        return (np.abs(Q[:, 2] - (ez - 0.018)) < 0.022) & (np.abs(Q[:, 0]) < 0.058) & (Q[:, 1] < eL[1] + 0.012)
    def face_any(Q):
        return (Q[:, 2] > chin[2] - 0.01) & (Q[:, 2] < ez + 0.07) & (np.abs(Q[:, 0]) < 0.065) & (Q[:, 1] < eL[1] + 0.03)
    def age(Q):   # temples, forehead sides, cheekbones
        return ((np.abs(Q[:, 0]) > 0.035) & (Q[:, 2] > ez - 0.03) & (Q[:, 2] < ez + 0.07)) | ((Q[:, 2] > ez + 0.03) & (np.abs(Q[:, 0]) < 0.06))
    def not_lips_eyes(Q):
        far_e = (np.minimum(((Q - eL) ** 2).sum(1), ((Q - eR) ** 2).sum(1)) > 0.016 ** 2)
        return face_any(Q) & far_e & (np.abs(Q[:, 2] - z0) > 0.012)
    sp = np.zeros(Pf.shape[0], np.float32)
    sp = np.maximum(sp, splat(pr["freckles"], frk, 0.00055, 0.75))
    sp = np.maximum(sp, splat(pr["moles"], not_lips_eyes, 0.0006, 1.0, 0.2))
    sp = np.maximum(sp, splat(pr["age_spots"], age, 0.0028, 0.45, 0.5))
    sp = np.maximum(sp, splat(pr["blem"], not_lips_eyes, 0.0014, 0.35, 0.3))
    spots = sp.reshape(x.shape)
    # ---------------- write
    to8 = lambda a: np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    det = np.stack([lips, blush, sock, stub], -1)
    paint = np.stack([nx / ln * 0.5 + 0.5, ny / ln * 0.5 + 0.5, spots, cav], -1)
    out = f"{OUTROOT}/{ch}"
    Image.fromarray(to8(det), "RGBA").save(f"{out}/{ch}_face_detail.png", optimize=True)
    Image.fromarray(to8(paint), "RGBA").save(f"{out}/{ch}_face_paint.png", optimize=True)
    # quick-look strip (RGB of each channel) for eye-checks
    ql = np.concatenate([np.repeat(c[..., None], 3, -1) for c in (lips, blush, sock, stub, spots, np.clip(0.5 + Hs * 2500, 0, 1))], 1)
    Image.fromarray(to8(ql)).resize((6 * 256, 256)).save(f"{BK}/{ch}_quicklook.png")
    print(ch, "texel_mm %.3f" % (texel * 1000), "lips px", int((lips > 0.5).sum()), "spots px", int((spots > 0.3).sum()), "normal tilt p99 %.3f" % np.percentile(np.sqrt(nx ** 2 + ny ** 2)[MK], 99))
