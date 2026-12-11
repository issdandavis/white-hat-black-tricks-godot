"""Jules event outfits (#19): Zeus on a budget, foam knight, sci-fi suit. Costume-only, PG, same 55-bone rig.
Run: copy jules_build_v3.blend to characters/3d/outfits_tmp.blend, then
  blender -b outfits_tmp.blend --python src/char3d/s17_outfits.py   (needs textures from s17_textures.py). Do not save that blend."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from s17_lib import *
import json
TX = lambda n: os.path.join(TXO, n + ".png")
H = src("Jules_Hoodie"); J = src("Jules_Jeans"); B = src("Jules_Body")
# make the hoodie / jeans normals point outward (axis through the torso)
c0 = np.array([0, -0.04])
for S in (H, J):
    m = S["V"][:, 2] > 0.5; out = np.einsum("ij,ij->i", S["N"][m][:, :2], S["V"][m][:, :2] - c0)
    if out.mean() < 0: S["N"] = -S["N"]
armW = wsum(H, ARM_L + ARM_R)
torso_m = (armW < 0.35)
def envelope(V, z, dz=0.012, xlim=0.3):
    s = V[(abs(V[:, 2] - z) < dz) & (abs(V[:, 0]) < xlim)]
    return s[:, 0].min(), s[:, 0].max(), s[:, 1].min(), s[:, 1].max()
print("ENV hoodie torso", [tuple(np.round(envelope(H["V"][torso_m], z), 3)) for z in (1.0, 1.1, 1.2)], "jeans", [tuple(np.round(envelope(J["V"], z, xlim=0.3), 3)) for z in (0.7, 1.0, 1.04)])
HIDE_COMMON = ["Jules_Hoodie", "Jules_HoodRoll", "Jules_Drawstring_L", "Jules_Drawstring_R", "Jules_ZipPull_Coral", "Jules_TeeCollar",
               "Jules_Backpack", "Jules_BackpackPocket", "Jules_Strap_L", "Jules_Strap_R", "Jules_Cap", "Jules_CapBrim", "Jules_CapButton"]
HIDE = {"zeus": HIDE_COMMON, "knight": HIDE_COMMON + ["Jules_Hair", "Jules_HairCards"], "scifi": HIDE_COMMON + ["Jules_Hair", "Jules_HairCards", "Jules_Jeans"]}
def weights_from(piece_src, V):
    PV, PW = piece_src["V"], piece_src["W"]; out = np.zeros((len(V), len(BL)))
    for i in range(0, len(V), 400):
        d = ((V[i:i + 400, None, :] - PV[None, :, :]) ** 2).sum(-1); out[i:i + 400] = PW[d.argmin(1)]
    return out
def palm_of(side):
    names = [b for b in BL if b.endswith("_" + side) and b.split("_")[0] in ("hand", "index", "middle", "ring", "pinky", "thumb")]
    w = sum(B["W"][:, BI[n]] for n in names); P = B["V"][w > 0.5]; print("PALM", side, len(P), np.round(P.mean(0), 3)); return P.mean(0)
def tee_piece(off=0.0, tcut=0.5):
    """hoodie surface minus hood-less sleeves beyond tcut of the forearm (t measured from the elbow along the forearm). The Body mesh has no upper arm; its forearm starts ~0.1 past the elbow, so sleeves must reach past that."""
    V = H["V"]; m = V[:, 2] > 0.99
    for side, sx in (("l", 1), ("r", -1)):
        la, lb = bh("lowerarm_" + side), bt("lowerarm_" + side); t = ((V - la) @ norm(lb - la)) / np.linalg.norm(lb - la)
        m &= ~((V[:, 0] * sx > 0.2) & (t > tcut))
    m &= ~((abs(V[:, 0]) > 0.3) & (V[:, 2] < 1.2))
    return sub(H, m, off)
head_c = np.array([0.0, -0.063])
TZ = np.array([1.00, 1.12, 1.16, 1.20, 1.24, 1.28, 1.32, 1.36, 1.40, 1.44, 1.48, 1.52, 1.56, 1.62, 1.70])
TRX = np.array([0.178, 0.160, 0.156, 0.158, 0.166, 0.176, 0.184, 0.182, 0.178, 0.172, 0.160, 0.130, 0.095, 0.070, 0.06])
TRY = np.array([0.1285, 0.1105, 0.1115, 0.115, 0.1205, 0.1265, 0.130, 0.1315, 0.1265, 0.114, 0.096, 0.083, 0.0705, 0.05, 0.045])
TCY = np.array([-0.02, -0.0445, -0.0425, -0.041, -0.0365, -0.0365, -0.036, -0.0315, -0.0255, -0.015, -0.010, -0.012, -0.0325, -0.03, -0.03])
Htorso = {"V": H["V"][torso_m], "W": H["W"][torso_m]}
def torso_loft(z0, ztop_fn, off_fn, n=56, rows=30):
    """smooth ring loft around Jules's torso (radii measured from the hoodie). ztop_fn(theta)->top z. off_fn(theta, z)->outward offset."""
    P = np.zeros((rows, n, 3))
    for i in range(n):
        th = 2 * math.pi * i / n; zt = ztop_fn(th)
        for j in range(rows):
            z = z0 + (zt - z0) * j / (rows - 1)
            rx, ry, cy = np.interp(z, TZ, TRX), np.interp(z, TZ, TRY), np.interp(z, TZ, TCY); o = off_fn(th, z)
            P[j, i] = ((rx + o) * math.sin(th), cy - (ry + o) * math.cos(th), z)
    V, F = grid(P); F += [(j * n + n - 1, j * n, (j + 1) * n, (j + 1) * n + n - 1) for j in range(rows - 1)]
    return {"V": V, "F": F, "W": weights_from(Htorso, V)}

# =============================== ZEUS ON A BUDGET ===============================
def zeus():
    C = "Zeus"; sheet = mat("Zeus_Bedsheet", "#F3EFE6", 0.9, img=TX("bedsheet")); tee = mat("Zeus_Tee", "#7F8AA0", 0.9, img=TX("tee_slate"))
    gold = mat("Zeus_CurtainTie", "#C9A227", 0.45, 0.35); leaf1 = mat("Zeus_Leaf_A", "#4C9A3C", 0.6); leaf2 = mat("Zeus_Leaf_B", "#6BB04A", 0.6)
    cotton = mat("Zeus_CottonBall", "#FCFCFA", 0.95); card = mat("Zeus_Cardboard", "#B98A55", 0.9); foil = mat("Zeus_GoldFoil", "#E6C240", 0.3, 0.85)
    stripes = lambda P: np.column_stack([P[:, 0] * 6 + P[:, 1] * 6, P[:, 2] * 12.5 + P[:, 0] * 3.0])
    make(C, "Zeus_Tee", tee_piece(0.0), tee, lambda P: np.column_stack([P[:, 0] * 6 + P[:, 1] * 6, P[:, 2] * 6]), solid=0.006)
    # toga torso: a smooth ring loft with a diagonal neckline over the wearer's left shoulder (+x) and a soft draped ridge
    a0, a1 = np.array([0.13, 1.50]), np.array([-0.17, 1.06]); dv = a1 - a0; L2 = dv / np.linalg.norm(dv)
    def top(th): x = 0.17 * math.sin(th); return min(1.50 + 0.9 * x + 0.03 * math.cos(th), 1.60)
    def offs(th, z):
        x = 0.17 * math.sin(th); d = abs((x - a0[0]) * L2[1] - (z - a0[1]) * L2[0]); front = max(-math.cos(th), 0.0) ** 0.5
        ridge = max(1 - (d / 0.06) ** 2, 0) * 0.02 * front
        return 0.020 + ridge + 0.0035 * math.sin(16 * (x * 0.6 + z * 1.2) + 2.5 * math.sin(9 * th)) + 0.0025 * math.sin(31 * z + 6 * x)
    toga = torso_loft(1.0, top, offs, n=64, rows=34); make(C, "Zeus_TogaTorso", toga, sheet, stripes, solid=0.005)
    # skirt to the knee
    n, R = 52, 16; Z0 = 1.10; P = np.zeros((R, n, 3)); Wt = np.zeros((R * n, len(BL))); fr = np.linspace(0, 1, R)
    for j in range(R):
        for i in range(n):
            th = 2 * math.pi * i / n; hem = 0.62 + 0.05 * math.sin(th + 0.8) + 0.012 * math.sin(5 * th)
            z = Z0 - (Z0 - hem) * fr[j]; u = fr[j]
            f = 1 + 0.05 * u * math.sin(9 * th + 1.3) + 0.022 * u * math.sin(17 * th)
            rx = (0.185 + 0.075 * u ** 0.9) * f; ry = (0.135 + 0.055 * u ** 0.9) * f
            P[j, i] = (rx * math.sin(th), -0.035 - ry * math.cos(th), z)
            wT = 0.5 * smooth(0.15, 1.0, u); wl = smooth(-0.06, 0.06, P[j, i, 0])
            Wt[j * n + i, BI["pelvis"]] = 1 - wT; Wt[j * n + i, BI["thigh_l"]] = wT * wl; Wt[j * n + i, BI["thigh_r"]] = wT * (1 - wl)
    V, F = grid(P); F += [(j * n + n - 1, j * n, (j + 1) * n, (j + 1) * n + n - 1) for j in range(R - 1)]
    make(C, "Zeus_Skirt", {"V": V, "F": F, "W": Wt}, sheet, stripes, solid=0.005)
    # belt (curtain tie) + hanging tails + knot at the shoulder
    brx = float(np.interp(1.09, TZ, TRX)) + 0.032; bry = float(np.interp(1.09, TZ, TRY)) + 0.032; cy = float(np.interp(1.09, TZ, TCY))
    Pb = np.array([[(brx * math.sin(2 * math.pi * i / 48), cy - bry * math.cos(2 * math.pi * i / 48), z) for i in range(48)] for z in (1.070, 1.090, 1.110)])
    Vb, Fb = grid(Pb); Fb += [(j * 48 + 47, j * 48, (j + 1) * 48, (j + 1) * 48 + 47) for j in range(2)]
    make(C, "Zeus_Belt", rigid(Vb, Fb, "pelvis", "spine_01", 0.5), gold, solid=0.008, solid_off=1.0)
    zs = np.linspace(1.09, 0.88, 8); path = np.array([(-0.115 + 0.018 * math.sin(k), -0.035 - (0.135 + 0.055 * (((1.10 - z) / 0.48) ** 0.9)) - 0.020, z) for k, z in enumerate(zs)])
    Vtl, Ftl = tube(path, 0.0085, 8); make(C, "Zeus_BeltTail", rigid(Vtl, Ftl, "pelvis"), gold)
    Vtas, Ftas = sphere(path[-1] + [0, 0, -0.014], (0.017, 0.017, 0.022)); make(C, "Zeus_BeltTassel", rigid(Vtas, Ftas, "pelvis"), gold)
    kn = [merge([rigid(*sphere(c, r, nu=10, nv=6), "clavicle_l", "upperarm_l", 0.5)]) for c, r in (((0.195, -0.03, 1.512), (0.044, 0.038, 0.030)), ((0.235, -0.01, 1.468), (0.032, 0.03, 0.026)), ((0.16, -0.055, 1.49), (0.034, 0.03, 0.026)))]
    make(C, "Zeus_ShoulderKnot", merge(kn), sheet, stripes)
    # laurel wreath of plastic leaves
    ring = lambda t, z0: np.array([0.0 + 0.098 * math.sin(t), head_c[1] - 0.124 * math.cos(t), z0 + 0.012 * math.cos(t)])
    pr = np.array([ring(2 * math.pi * k / 40, 1.722) for k in range(41)]); Vr, Fr = tube(pr, 0.0035, 6, cap=False)
    make(C, "Zeus_WreathBranch", rigid(Vr, Fr, "head"), mat("Zeus_Branch", "#3F5B2C", 0.7))
    for nm, mt_, par in (("A", leaf1, 0), ("B", leaf2, 1)):
        parts = []
        for k in range(par, 30, 2):
            t = 2 * math.pi * k / 30; p = ring(t, 1.722); tang = norm(ring(t + 0.05, 1.722) - ring(t - 0.05, 1.722)); outv = norm(np.array([math.sin(t), -math.cos(t), 0]))
            for sgn in (1, -1):
                d = norm(tang * 0.9 + np.array([0, 0, 0.45 * sgn]) + outv * 0.25); s = norm(np.cross(d, outv)); nrm = np.cross(d, s)
                Rm = np.column_stack([d, s, nrm]); c = p + d * 0.019 + outv * 0.004
                parts.append(rigid(*sphere(c, (0.021, 0.0085, 0.0028), Rm, nu=8, nv=5), "head"))
        make(C, "Zeus_Leaves_" + nm, merge(parts), mt_)
    # cotton-ball beard (chin and jaw, mouth left clear)
    hm = (B["W"][:, BI["head"]] > 0.5) & (B["V"][:, 2] > 1.55); Vb2 = B["V"]
    chin = hm & (Vb2[:, 2] < 1.606) & (Vb2[:, 1] < -0.05); side = hm & (Vb2[:, 2] >= 1.606) & (Vb2[:, 2] < 1.62) & (abs(Vb2[:, 0]) > 0.05) & (abs(Vb2[:, 0]) < 0.075) & (Vb2[:, 1] < -0.10)
    ids = np.where(chin | side)[0]; ids = ids[rng.choice(len(ids), min(70, len(ids)), replace=False)]; parts = []
    for i in ids:
        r = rng.uniform(0.011, 0.019); parts.append(rigid(*sphere(B["V"][i] + B["N"][i] * (r * 0.55), r, nu=8, nv=5), "head"))
    for c in ((0.0, -0.172, 1.597), (0.022, -0.168, 1.588), (-0.022, -0.168, 1.588), (0.0, -0.165, 1.575)): parts.append(rigid(*sphere(c, 0.022, nu=8, nv=5), "head"))
    make(C, "Zeus_CottonBeard", merge(parts), cotton)
    # cardboard lightning bolt with gold foil, held in the right hand
    s = 0.0026; poly = [(-30, -20), (30, -60), (6, -8), (46, -14), (-22, 60), (-4, 8), (-40, 12)]; poly = [(x * s, -y * s) for x, y in poly]
    palm = palm_of("r"); tip = np.array(poly[4]); origin = palm + np.array([-tip[0], 0.0, -tip[1] + 0.02])
    exv, eyv, ezv = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])
    Vb_, Fb_ = prism(poly, 0.014, origin, exv, eyv, ezv); make(C, "Zeus_BoltCardboard", rigid(Vb_, Fb_, "hand_r"), card)
    poly2 = [(x * 0.9 + 0.002, y * 0.9) for x, y in poly]; Vf, Ff = prism(poly2, 0.003, origin + ezv * 0.0078, exv, eyv, ezv); make(C, "Zeus_BoltFoil", rigid(Vf, Ff, "hand_r"), foil)

# =============================== FOAM KNIGHT ===============================
def knight():
    C = "Knight"; tee = mat("Knight_Tee", "#8E939B", 0.9, img=TX("tee_slate")); foam = mat("Knight_Foam", "#B9BEC6", 0.85, img=TX("foam")); cuir = mat("Knight_Cuirass", "#B9BEC6", 0.8, img=TX("cuirass"))
    coral = mat("Knight_Cape", "#D8456A", 0.85); dark = mat("Knight_FoamDark", "#A9AFB8", 0.85, img=TX("foam")); riv = mat("Knight_Rivet", "#E3D7B0", 0.5, 0.3)
    pink = mat("Knight_PlumeA", "#FF3D6B", 0.8); pink2 = mat("Knight_PlumeB", "#FF6F8E", 0.8); brown = mat("Knight_Wood", "#6B3E26", 0.8); blade = mat("Knight_Blade", "#D7DBE1", 0.8, img=TX("foam"))
    yellow = mat("Knight_Guard", "#FFC933", 0.6); shield = mat("Knight_ShieldFace", "#B98A55", 0.9, img=TX("shield_face")); card = mat("Knight_Cardboard", "#9A6E3E", 0.95)
    make(C, "Knight_Tee", tee_piece(0.0), tee, lambda P: np.column_stack([P[:, 0] * 6 + P[:, 1] * 6, P[:, 2] * 6]), solid=0.006)
    cu = torso_loft(1.13, lambda th: 1.43, lambda th, z: 0.027 + 0.007 * max(1 - ((z - 1.28) / 0.16) ** 2, 0), n=64, rows=14)
    make(C, "Knight_Cuirass", cu, cuir, lambda P: np.column_stack([np.arctan2(P[:, 0], -(P[:, 1] + 0.04)) / (2 * math.pi) + 0.5, P[:, 2] - 1.0]), solid=0.009)
    for sx, par in ((1, "l"), (-1, "r")):
        a = 0.5 * sx; Rm = Ry(a); c = np.array([sx * 0.222, -0.025, 1.492])
        V1, F1 = sphere(c, (0.092, 0.078, 0.040), Rm, nu=14, nv=8); p1 = rigid(V1, F1, "upperarm_" + par, "clavicle_" + par, 0.25)
        V2, F2 = sphere(c + Rm @ np.array([0, 0, 0.012]), (0.095, 0.014, 0.036), Rm @ Rz(math.pi / 2), nu=14, nv=6); p2 = rigid(V2, F2, "upperarm_" + par, "clavicle_" + par, 0.25)
        make(C, "Knight_Pauldron_" + par.upper(), p1, foam); make(C, "Knight_PauldronBand_" + par.upper(), p2, mat("Knight_Tape", "#6D737C", 0.7))
    # cape
    n, R = 13, 12; P = np.zeros((R, n, 3)); Wt = np.zeros((R * n, len(BL)))
    for j in range(R):
        u = j / (R - 1)
        for i in range(n):
            q = i / (n - 1) - 0.5; w = 0.30 + 0.22 * u; x = q * w * 2 * 0.62 / 0.62
            wob = 0.014 * math.sin(7 * q * 2 + u * 3) * u
            P[j, i] = (q * w * 2 * 0.5 + 0, 0.118 + 0.11 * u ** 1.6 + wob + 0.02 * abs(q) * u, 1.47 - 0.85 * u)
            wS = 1 - smooth(0.0, 0.35, u); wP = smooth(0.0, 0.35, u) * (1 - smooth(0.6, 1.0, u) * 0.4)
            Wt[j * n + i, BI["spine_03"]] = wS; Wt[j * n + i, BI["pelvis"]] = wP; side = smooth(-0.06, 0.06, P[j, i, 0]); Wt[j * n + i, BI["thigh_l"]] = smooth(0.6, 1, u) * 0.4 * side; Wt[j * n + i, BI["thigh_r"]] = smooth(0.6, 1, u) * 0.4 * (1 - side)
    V, F = grid(P); make(C, "Knight_Cape", {"V": V, "F": F, "W": Wt}, coral, lambda Pp: np.column_stack([Pp[:, 0], Pp[:, 2]]), solid=0.004)
    # helmet (bucket helm with an eye slit; the face plate is its own mesh so the engine can flip the visor up by hiding it)
    cx = (0.0, -0.063); zbh = lambda th: 1.705 - 0.105 * float(smooth(1.15, 1.95, abs(th)))
    prof = [(0, 1.0), (0.35, 1.0), (0.7, 0.995), (0.9, 0.985), (0.97, 0.955), (1.0, 0.90), (1.0, 0.55), (1.0, 0.03)]
    V, F = dome_grid(cx, 0.100, 0.122, zbh, 1.85, prof, n=44); make(C, "Knight_Helmet", rigid(V, F, "head"), foam, lambda P: np.column_stack([P[:, 0] * 4 + P[:, 1] * 4, P[:, 2] * 4]), solid=0.007, solid_off=-1.0)
    V, F = dome_grid(cx, 0.104, 0.126, lambda th: 1.572, 1.668, [(0, 1.0), (1, 1.0)], n=30, arc=(-1.75, 1.75)); make(C, "Knight_Visor", rigid(V, F, "head"), dark, lambda P: np.column_stack([P[:, 0] * 4 + P[:, 1] * 4, P[:, 2] * 4]), solid=0.007)
    rv = []
    for k in range(-3, 4):
        th = k * 0.30; rv.append(rigid(*sphere((0.1 * 1.0 * math.sin(th), cx[1] - 0.122 * math.cos(th) - 0.003, 1.795), 0.0055, nu=8, nv=5), "head"))
        th2 = th * 1.0
    # rivets only on the front arc (placed on the helm surface)
    rv = [rigid(*sphere((0.1005 * math.sin(th), cx[1] - 0.1225 * math.cos(th), 1.79), 0.0055, nu=8, nv=5), "head") for th in np.linspace(-0.75, 0.75, 7)]
    make(C, "Knight_Rivets", merge(rv), riv)
    base = np.array([0.0, cx[1], 1.848]); Vq, Fq = tube([base, base + [0, 0, 0.032]], 0.011, 10); make(C, "Knight_PlumeHolder", rigid(Vq, Fq, "head"), brown)
    for nm, mm, ks in (("A", pink, range(0, 11, 2)), ("B", pink2, range(1, 11, 2))):
        parts = []
        for k in ks:
            phi = math.radians(-72 + 144 * k / 10); d = np.array([math.sin(phi), 0, math.cos(phi)]); L = 0.10 + 0.045 * math.cos(phi)
            Vc, Fc = quad_card(base + [0, 0, 0.03], base + [0, 0, 0.03] + d * L, 0.018, 0.0045, np.array([0, 1.0, 0]), 0.010, 6); parts.append(rigid(Vc, Fc, "head"))
        make(C, "Knight_Plume_" + nm, merge(parts), mm)
    # foam sword in the right hand
    palm = palm_of("r"); ex_, ey_, ez_ = np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])
    Vg, Fg = tube([palm + [0, 0, -0.07], palm + [0, 0, 0.07]], 0.014, 10); make(C, "Knight_SwordGrip", rigid(Vg, Fg, "hand_r"), brown)
    Vg, Fg = prism([(-0.095, -0.015), (0.095, -0.015), (0.095, 0.015), (-0.095, 0.015)], 0.028, palm + [0, 0, 0.082], ex_, ey_, ez_); make(C, "Knight_SwordGuard", rigid(Vg, Fg, "hand_r"), yellow)
    Vg, Fg = prism([(-0.027, 0), (0.027, 0), (0.027, 0.50), (0, 0.575), (-0.027, 0.50)], 0.011, palm + [0, 0, 0.097], ex_, ey_, ez_); make(C, "Knight_SwordBlade", rigid(Vg, Fg, "hand_r"), blade)
    Vg, Fg = sphere(palm + [0, 0, -0.088], 0.021, nu=10, nv=6); make(C, "Knight_SwordPommel", rigid(Vg, Fg, "hand_r"), yellow)
    # cardboard shield on the left forearm
    a, b = bh("lowerarm_l"), bt("lowerarm_l"); mid = a + (b - a) * 0.45; dd = norm(b - a); v_ = np.array([0.55, -0.70, 0.35]); nS = norm(v_ - np.dot(v_, dd) * dd); aS = norm(np.cross([0, 0, 1.0], nS)); bS = np.cross(nS, aS)
    cS = mid + nS * 0.072; Rr = 0.15; nr, nc = 7, 40; Pg = np.zeros((nr, nc, 3))
    for r in range(nr):
        rr = Rr * r / (nr - 1)
        for i in range(nc): t = 2 * math.pi * i / nc; Pg[r, i] = cS + aS * rr * math.cos(t) + bS * rr * math.sin(t) + nS * 0.016 * (1 - (rr / Rr) ** 2)
    Vd, Fd = grid(Pg); Fd += [(r * nc + nc - 1, r * nc, (r + 1) * nc, (r + 1) * nc + nc - 1) for r in range(nr - 1)]
    make(C, "Knight_ShieldFace", rigid(Vd, Fd, "lowerarm_l"), shield, lambda P: np.column_stack([0.5 + ((P - cS) @ aS) / (2 * Rr), 0.5 + ((P - cS) @ bS) / (2 * Rr)]), solid=0.02, solid_off=-1.0, shade_smooth=True)
    pr_ = np.array([cS + aS * (Rr + 0.004) * math.cos(t) + bS * (Rr + 0.004) * math.sin(t) - nS * 0.006 for t in np.linspace(0, 2 * math.pi, 41)]); Vr, Fr = tube(pr_, 0.013, 8, cap=False)
    make(C, "Knight_ShieldRim", rigid(Vr, Fr, "lowerarm_l"), card)
    ax = norm(b - a); u1 = norm(np.cross(ax, [0, 0, 1.0])); u2 = np.cross(ax, u1); pc = np.array([a + (b - a) * 0.4 + (u1 * math.cos(t) + u2 * math.sin(t)) * 0.052 for t in np.linspace(0, 2 * math.pi, 25)])
    Vs, Fs = tube(pc, 0.008, 6, cap=False); make(C, "Knight_ShieldStrap", rigid(Vs, Fs, "lowerarm_l"), brown)

# =============================== SCI-FI SUIT ===============================
def scifi():
    C = "SciFi"; suit = mat("SciFi_Suit", "#1F2A44", 0.7, img=TX("suit_navy")); white = mat("SciFi_Armor", "#CFD5E0", 0.35, 0.25); grey = mat("SciFi_Trim", "#9AA3B3", 0.4, 0.3)
    boot = mat("SciFi_Boot", "#242B3A", 0.55); gold = mat("SciFi_GoldGlow", "#FFC933", 0.4, 0.2, emit="#FFC933", estr=2.5); coral = mat("SciFi_CoralGlow", "#FF3D6B", 0.4, 0.0, emit="#FF3D6B", estr=3.5)
    glass = mat("SciFi_Visor", "#78D7FF", 0.1, 0.0, alpha=0.55, emit="#78D7FF", estr=0.3)
    uvw = lambda P: np.column_stack([(P[:, 0] + P[:, 1]) * 6, P[:, 2] * 6])
    top = sub(H, (H["V"][:, 2] > 0.985), -0.004); make(C, "SciFi_SuitTop", top, suit, uvw, solid=0.005)
    pants = sub(J, np.ones(len(J["V"]), bool), -0.003); make(C, "SciFi_SuitPants", pants, suit, uvw, solid=0.005)
    both = np.vstack([top["V"], pants["V"]]); x0, x1, y0, y1 = envelope(both, 1.05, 0.03); cy = (y0 + y1) / 2; brx = max(abs(x0), x1) + 0.014; bry = (y1 - y0) / 2 + 0.014
    Pb = np.array([[(brx * math.sin(2 * math.pi * i / 48), cy - bry * math.cos(2 * math.pi * i / 48), z) for i in range(48)] for z in (1.025, 1.050, 1.085)])
    Vb, Fb = grid(Pb); Fb += [(j * 48 + 47, j * 48, (j + 1) * 48, (j + 1) * 48 + 47) for j in range(2)]
    make(C, "SciFi_Belt", rigid(Vb, Fb, "pelvis", "spine_01", 0.5), white, solid=0.01, solid_off=1.0)
    yb = cy - bry - 0.012; Vk, Fk = prism([(-0.040, -0.034), (0.040, -0.034), (0.040, 0.034), (-0.040, 0.034)], 0.016, (0, yb, 1.055), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])); make(C, "SciFi_Buckle", rigid(Vk, Fk, "pelvis"), boot)
    Vk, Fk = prism([(-0.026, -0.022), (0.026, -0.022), (0.026, 0.022), (-0.026, 0.022)], 0.012, (0, yb - 0.009, 1.055), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])); make(C, "SciFi_BuckleGlow", rigid(Vk, Fk, "pelvis"), gold)
    for sx, par in ((1, "l"), (-1, "r")):
        Rm = Ry(0.5 * sx); c = np.array([sx * 0.222, -0.025, 1.495])
        V1, F1 = sphere(c, (0.082, 0.070, 0.034), Rm, nu=14, nv=8); make(C, "SciFi_Pad_" + par.upper(), rigid(V1, F1, "upperarm_" + par, "clavicle_" + par, 0.25), white)
        V2, F2 = sphere(c + Rm @ np.array([0, 0, 0.015]), (0.050, 0.042, 0.026), Rm, nu=12, nv=6); make(C, "SciFi_PadInset_" + par.upper(), rigid(V2, F2, "upperarm_" + par, "clavicle_" + par, 0.25), grey)
    pc = np.array([(0.075 * math.sin(t), -0.037 - 0.068 * math.cos(t), 1.512) for t in np.linspace(0, 2 * math.pi, 33)]); Vc, Fc = tube(pc, 0.013, 8, cap=False); make(C, "SciFi_CollarRing", rigid(Vc, Fc, "neck_01", "spine_03", 0.5), white)
    # glowing seams, laid on the suit surface by ray casting
    def bvh_of(p): return BVHTree.FromPolygons([Vector(v) for v in p["V"]], [tuple(f[:3]) for f in p["F"]] + [(f[0], f[2], f[3]) for f in p["F"] if len(f) > 3])
    bt_, bp_ = bvh_of(top), bvh_of(pants)
    def lay(bvh, origins, d, lift=0.005):
        pts = []
        for o in origins:
            hit = bvh.ray_cast(Vector(o), Vector(d), 3.0)
            if hit[0] is not None: pts.append(np.array(hit[0]) + np.array(hit[1]) * lift)
        return np.array(pts)
    def glow(name, pts, srcp, m, r=0.0048):
        if len(pts) < 3: print("SEAM FAIL", name, len(pts)); return
        V, F = tube(pts, r, 6); Wt = weights_from(srcp, V); make(C, name, {"V": V, "F": F, "W": Wt}, m, solid=0)
    for sx in (1, -1):
        o = [(sx * (0.16 - 0.12 * t), -1.0, 1.455 - 0.36 * t) for t in np.linspace(0, 1, 16)]; glow("SciFi_ChestSeam_%s" % ("L" if sx > 0 else "R"), lay(bt_, o, (0, 1, 0)), top, coral)
        o = [(sx * 1.0, -0.035, z) for z in np.linspace(0.97, 0.20, 24)]; glow("SciFi_LegSeam_%s" % ("L" if sx > 0 else "R"), lay(bp_, o, (-sx, 0, 0)), pants, coral)
        ua, la = bh("upperarm_" + ("l" if sx > 0 else "r")), bt("lowerarm_" + ("l" if sx > 0 else "r")); mid = bt("upperarm_" + ("l" if sx > 0 else "r"))
        pa = np.vstack([np.linspace(ua, mid, 8, endpoint=False), np.linspace(mid, la, 8)]); outd = norm(np.array([sx * 1.0, 0.25, 0.35]))
        o = [p + outd * 0.6 for p in pa[1:]]; glow("SciFi_ArmSeam_%s" % ("L" if sx > 0 else "R"), lay(bt_, o, tuple(-outd)), top, gold, 0.0042)
    # chest badge
    pent = [(0.034 * math.sin(2 * math.pi * k / 5), 0.034 * math.cos(2 * math.pi * k / 5)) for k in range(5)]
    hit = bt_.ray_cast(Vector((0, -1, 1.30)), Vector((0, 1, 0)), 3.0); yb2 = hit[0].y - 0.006 if hit[0] is not None else -0.17
    Vp, Fp = prism(pent, 0.012, (0, yb2, 1.30), np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), np.array([0, -1.0, 0])); make(C, "SciFi_Badge", rigid(Vp, Fp, "spine_03"), gold)
    # boots (shaft up to the shin) with cuff + gold band
    for sx, par in ((1, "l"), (-1, "r")):
        a0, a1 = bh("calf_" + par), bt("calf_" + par); cuts = []
        for z, rad_add in ((0.125, 0.026), (0.20, 0.020), (0.285, 0.018), (0.30, 0.030), (0.325, 0.030)):
            t = (a0[2] - z) / (a0[2] - a1[2]); cen = a0 + (a1 - a0) * t; s = pants["V"][(abs(pants["V"][:, 2] - z) < 0.02) & (pants["V"][:, 0] * sx > 0.0)]
            rx = max(abs(s[:, 0] - cen[0]).max(), 0.06) + rad_add; ry = max(abs(s[:, 1] - cen[1]).max(), 0.06) + rad_add; cuts.append((cen, rx, ry, z))
        Pb = np.array([[(c[0] + rx * math.sin(2 * math.pi * i / 28), c[1] - ry * math.cos(2 * math.pi * i / 28), z) for i in range(28)] for c, rx, ry, z in cuts])
        for rows, nm, mm in ((slice(0, 3), "Shaft", boot), (slice(2, 5), "Cuff", white)):
            Vb, Fb = grid(Pb[rows]); Fb += [(j * 28 + 27, j * 28, (j + 1) * 28, (j + 1) * 28 + 27) for j in range(Pb[rows].shape[0] - 1)]
            make(C, "SciFi_Boot%s_%s" % (nm, par.upper()), rigid(Vb, Fb, "calf_" + par), mm, solid=0.008, solid_off=1.0)
        cen, rx, ry, z = cuts[2]; Pg = np.array([[(cen[0] + (rx + 0.012) * math.sin(2 * math.pi * i / 28), cen[1] - (ry + 0.012) * math.cos(2 * math.pi * i / 28), zz) for i in range(28)] for zz in (0.215, 0.245)])
        Vb, Fb = grid(Pg); Fb += [(27, 0, 28, 55)]; make(C, "SciFi_BootBand_%s" % par.upper(), rigid(Vb, Fb, "calf_" + par), gold, solid=0.004, solid_off=1.0)
    # glove cuffs at the sleeve ends
    for par in ("l", "r"):
        la, lb = bh("lowerarm_" + par), bt("lowerarm_" + par); axv = norm(lb - la); m = top["W"][:, BI["lowerarm_" + par]] > 0.5
        pts = top["V"][m]; tproj = (pts - la) @ axv; end = pts[tproj > np.percentile(tproj, 85)]; cen = end.mean(0); rad = np.linalg.norm(end - cen - np.outer((end - cen) @ axv, axv), axis=1).max() + 0.01
        u1 = norm(np.cross(axv, [0, 0, 1.0])); u2 = np.cross(axv, u1); rows = []
        for dt in (-0.05, 0.0, 0.012):
            c = cen + axv * dt; rows.append([c + (u1 * math.cos(2 * math.pi * i / 24) + u2 * math.sin(2 * math.pi * i / 24)) * rad for i in range(24)])
        Vb, Fb = grid(np.array(rows)); Fb += [(j * 24 + 23, j * 24, (j + 1) * 24, (j + 1) * 24 + 23) for j in range(2)]
        make(C, "SciFi_GloveCuff_" + par.upper(), rigid(Vb, Fb, "lowerarm_" + par), white, solid=0.008, solid_off=1.0)
    # helmet: white shell, trim band, ear caps, flipped-up visor dome
    cx = (0.0, -0.063); zbh = lambda th: 1.738 - 0.095 * float(smooth(1.0, 1.9, abs(th)))
    prof = [(math.sin(p * math.pi / 2), max(math.cos(p * math.pi / 2), 0.035) ** 0.9) for p in np.linspace(0, 1, 9)]
    V, F = dome_grid(cx, 0.100, 0.122, zbh, 1.86, prof, n=44); make(C, "SciFi_Helmet", rigid(V, F, "head"), white, solid=0.008)
    V, F = dome_grid(cx, 0.1035, 0.1255, zbh, 1.738 + 0.0, [(0, 1.0), (0.14, 1.0)], n=44); make(C, "SciFi_HelmetBand", rigid(V, F, "head"), grey, solid=0.008, solid_off=1.0)
    for sx in (1, -1):
        Vc, Fc = tube([np.array([sx * 0.099, -0.025, 1.668]), np.array([sx * 0.122, -0.025, 1.668])], 0.032, 14); make(C, "SciFi_EarCap_%s" % ("L" if sx > 0 else "R"), rigid(Vc, Fc, "head"), grey)
    V, F = dome_grid((0.0, -0.085), 0.088, 0.100, lambda th: 1.80, 1.89, [(math.sin(p * math.pi / 2), max(math.cos(p * math.pi / 2), 0.035)) for p in np.linspace(0, 1, 7)], n=24, arc=(-1.57, 1.57)); make(C, "SciFi_VisorUp", rigid(V, F, "head"), glass, solid=0.004)

BUILD = {"zeus": zeus, "knight": knight, "scifi": scifi}
which = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else list(BUILD)
for k in which: BUILD[k]()
# ---------- export one glb per costume (armature + costume meshes only; the rig animations stay in jules.glb) ----------
OUTD = os.path.join(D, "costumes"); os.makedirs(OUTD, exist_ok=True)
NAMES = {"zeus": "Zeus", "knight": "Knight", "scifi": "SciFi"}
for k in which:
    bpy.ops.object.select_all(action="DESELECT"); rig.select_set(True)
    for o in COLL[NAMES[k]].objects: o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    p = os.path.join(OUTD, "jules_%s.glb" % k)
    bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_apply=True, export_skins=True, export_animations=False, export_morph=False, export_image_format="AUTO", export_yup=True)
    tris = 0; dg = bpy.context.evaluated_depsgraph_get()
    for o in COLL[NAMES[k]].objects:
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
    json.dump({"costume": k, "hide_on_jules": HIDE[k], "meshes": [o.name for o in COLL[NAMES[k]].objects], "triangles": tris, "toggle": {"knight": ["Knight_Visor"]}.get(k, [])}, open(os.path.join(OUTD, "jules_%s.json" % k), "w"), indent=1)
    print("EXPORTED", p, os.path.getsize(p), "tris", tris)
