"""Baby skull shape + curled fetal/newborn pose on the real-skeleton growth stages (see README in this folder)."""
import math
import numpy as np

# age-typical proportions, copied from grow_real_skeleton.prop (that module is exec'd into the
# Blender driver's globals, so importing baby_growth there could not see its prop()).
_PROP = {-0.6: (0.250, 0.300), -0.25: (0.250, 0.305), 0.0: (0.245, 0.310), 0.75: (0.225, 0.325),
         1.5: (0.210, 0.340), 4.0: (0.180, 0.380), 8.0: (0.155, 0.420), 13.0: (0.140, 0.460),
         18.0: (0.130, 0.480), 25.0: (0.130, 0.480)}
def prop(age):
    ks = sorted(_PROP)
    h = np.interp(age, ks, [_PROP[k][0] for k in ks]); l = np.interp(age, ks, [_PROP[k][1] for k in ks])
    return float(h), float(l)

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- classification
FACE = ['maxilla', 'mandible', 'zygomatic', 'nasal', 'lacrimal', 'palatine', 'vomer', 'concha', 'ethmoid']
CRAN = ['frontal', 'parietal', 'occipital', 'temporal', 'sphenoid']
def side_of(n):
    return 'L' if 'left' in n else ('R' if 'right' in n else 'C')

def part_of(name):
    """returns (part, side). parts: cranium, face, cervical, thoracic#/lumbar#, rib#, clavicle, scapula,
    humerus, forearm, hand, pelvis, femur, patella, shank, foot"""
    n = name.lower(); s = side_of(n)
    if any(k in n for k in CRAN): return 'cranium', 'C'
    if any(k in n for k in FACE) or 'hyoid' in n: return 'face', 'C'
    if any(k in n for k in ['finger', 'thumb', 'metacarpal', 'capitate', 'hamate', 'lunate', 'scaphoid', 'pisiform',
                            'trapez', 'triquetral']): return 'hand', s
    if any(k in n for k in ['toe', 'metatarsal', 'calcaneus', 'talus', 'cuboid', 'cuneiform', 'navicular', 'sesamoid']): return 'foot', s
    if 'humerus' in n: return 'humerus', s
    if 'radius' in n or 'ulna' in n: return 'forearm', s
    if 'clavicle' in n: return 'clavicle', s
    if 'scapula' in n: return 'scapula', s
    if 'femur' in n: return 'femur', s
    if 'patella' in n: return 'patella', s
    if 'tibia' in n or 'fibula' in n: return 'shank', s
    if 'hip bone' in n or 'sacrum' in n: return 'pelvis', 'C'
    if 'rib' in n:
        w = n.split()[1]
        num = {'first':1,'second':2,'third':3,'fourth':4,'fifth':5,'sixth':6,'seventh':7,'eighth':8,'ninth':9,'tenth':10,'eleventh':11,'twelfth':12}[w]
        return 'rib%d' % num, s
    if 'cervical' in n or n in ('atlas', 'axis'): return 'cervical', 'C'
    if 'atlas' in n or 'axis' == n: return 'cervical', 'C'
    if 'thoracic vertebra' in n or 'lumbar vertebra' in n: return 'vertebra', 'C'
    return 'other', 'C'

# ---------------------------------------------------------------- skull
# Baby skull: cranium enlarged and rounded, face shrunk; fades out between birth and ~6 y.
CRAN_GAIN = 0.30     # extra cranium scale at full baby amount
FACE_SHRINK = 0.18   # face scale reduction at full baby amount

def baby_amount(age):
    return float(1.0 - smoothstep(-0.05, 6.0, age))

def parts(stage):
    P = {}
    for n in stage:
        P.setdefault(part_of(n.split('|', 1)[1]), []).append(n)
    return P

def cat(stage, names):
    return np.vstack([stage[n] for n in names])

def head_fraction(stage):
    P = parts(stage)
    head = cat(stage, P[('cranium', 'C')] + P[('face', 'C')])
    mand = cat(stage, [n for n in P[('face', 'C')] if 'mandible' in n.lower()])
    allp = cat(stage, list(stage))
    sole = allp[:, 2].min()
    return (head[:, 2].max() - mand[:, 2].min()) / (head[:, 2].max() - sole), head[:, 2].max() - sole

def morph_skull(stage, age):
    b = baby_amount(age)
    info = {'baby_amount': b}
    info['head_frac_before'] = head_fraction(stage)[0]
    if b > 0:
        P = parts(stage)
        cran, face = P[('cranium', 'C')], P[('face', 'C')]
        cp = cat(stage, cran)
        zb = cp[:, 2].min(); hh = cp[:, 2].max() - zb
        piv = np.array([0.0, np.median(cp[:, 1]), zb + 0.05 * hh])
        s_cran = 1.0 + CRAN_GAIN * b
        s_face = 1.0 - FACE_SHRINK * b
        # Continuous spatial weight (same formula for every skull bone), so bones that touch get the
        # same scale and sutures stay closed. The old per-bone weights (sphenoid pinned at 0.45,
        # face bones on a different curve) opened 3-7 mm gaps at the sphenoid/parietal and
        # temporal/zygomatic sutures, which rendered as dark scribbled holes.
        ymid = np.median(cp[:, 1]); yfront = cp[:, 1].min()
        for n in cran + face:
            V = stage[n]
            zf = (V[:, 2] - zb) / hh
            w = 0.12 + 0.88 * smoothstep(0.02, 0.55, zf)          # lower face small, vault grows
            # the forehead / upper face is part of the braincase front: let it follow the cranium
            front = np.clip((ymid - V[:, 1]) / max(ymid - yfront, 1e-6), 0.0, 1.0)
            w = np.maximum(w, 0.75 * smoothstep(0.30, 0.62, zf) * front)
            sv = s_face + (s_cran - s_face) * w
            X = (V - piv) * sv[:, None]
            X[:, 0] *= 1.0 + 0.05 * b * w                  # slightly wider, rounder braincase
            stage[n] = piv + X
    # fit the head height to the age-typical head fraction by scaling the head vertically about the skull base
    tgt = prop(age)[0]
    for it in range(3):
        cur, _ = head_fraction(stage)
        if abs(cur - tgt) < 0.002: break
        P = parts(stage)
        head = P[('cranium', 'C')] + P[('face', 'C')]
        cp = cat(stage, P[('cranium', 'C')])
        zb = cp[:, 2].min()
        k = tgt / cur
        k = 1.0 + (k - 1.0) * 1.0
        for n in head:
            V = stage[n].copy(); V[:, 2] = zb + (V[:, 2] - zb) * k; stage[n] = V
    info['head_frac_after'] = head_fraction(stage)[0]
    return info

# ---------------------------------------------------------------- pose
def curl_amount(age):
    ks = [-0.6, -0.25, 0.0, 0.75, 1.5, 3.0, 4.0]
    vs = [1.0, 1.0, 0.9, 0.62, 0.42, 0.12, 0.0]
    # 21:0x PT Dec 20: keep the curl fuller through ~6 months so ~2 and ~5 month frames stay tucked
    ks = [-0.6, -0.25, 0.0, 0.2, 0.45, 0.75, 1.5, 3.0, 4.0]
    vs = [1.0, 1.0, 0.95, 0.93, 0.88, 0.62, 0.42, 0.12, 0.0]
    return float(np.interp(age, [-0.6, 0.45, 0.75, 1.5, 3.0, 4.0], [1.0, 1.0, 0.62, 0.42, 0.12, 0.0]))  # v13 full curl through ~5 mo

def Rx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

class T:
    """rigid transform V -> R V + t"""
    def __init__(self, R=None, t=None):
        self.R = np.eye(3) if R is None else np.array(R, float)
        self.t = np.zeros(3) if t is None else np.array(t, float)
    def __call__(self, V):
        return V @ self.R.T + self.t
    def pt(self, p):
        return self.R @ np.asarray(p, float) + self.t
    def rot_about(self, p, R):
        """apply rotation R about point p (p given in the *unposed* stage space? no: in current space)"""
        p = np.asarray(p, float)
        return T(R @ self.R, R @ (self.t - p) + p)

def rot_about_unposed(Tf, pivot_unposed, R):
    """rotate about a joint whose unposed position is known: the joint moves with Tf."""
    return Tf.rot_about(Tf.pt(pivot_unposed), R)

# fetal/newborn joint angles at full curl (degrees)
# signs: flexion moves the distal part toward the front (-Y); spine/neck/head flex forward.
# Curled infant lying on its back (whole body tipped back 90 deg by RECLINE). spine_total must stay
# small: with the old spine_total=90 the trunk was bent 90 deg forward before the recline, so the
# recline stood the trunk back up and the side view read as a baby sitting upright with the legs
# stuck out forward. spine ~30 gives a gentle C-curve; hips ~110 + knees ~140 draw the knees up
# toward the chest; shoulders ~90 + elbows ~120 bring the hands up near the face.
# 19:25 PT Dec 20: knee was -50, which bent the knee backwards (shin continued past the knee toward the
# head/up, feet sticking up toward the feet end). Positive knee ~150 folds the shin back toward the
# buttocks; ankle -100 turns the feet back so they tuck near the bottom instead of sticking up/out.
ANG = dict(spine_total=30.0, neck=10.0, head_nod=0.0,
           shoulder_flex=45.0, shoulder_abd=-20.0, elbow=140.0,
           hip_flex=110.0, hip_abd=25.0, knee=-155.0, ankle=-10.0, pelvis_tilt=5.0)  # 20:5x PT Dec 20: knee -120 folds the fetal shin back toward the head (at -150 the fetus shin dropped straight down); shoulders 90 bring hands toward the face
# standing toddler / child: mild bend, scaled down by curl
# standing toddler: upright, head level, arms at the sides (the old values left the 1.5 y toddler
# leaning forward with bent knees and the arms trailing back)
ANG_UPRIGHT = dict(spine_total=0.0, neck=-35.0, head_nod=-25.0,
           shoulder_flex=-15.0, shoulder_abd=4.0, elbow=10.0,
           hip_flex=0.0, hip_abd=3.0, knee=0.0, ankle=0.0, pelvis_tilt=0.0)
# crawling on hands and knees: body tipped face-down (recline +90), arms straight down, hips and
# knees at ~90-100 deg so thighs go down to the knees and shins lie back, head lifted to look ahead.
# neck/head negative = extension: lifts the head so the crawler looks forward, not down at the floor
ANG_CRAWL = dict(spine_total=10.0, neck=-100.0, head_nod=-55.0,
           shoulder_flex=95.0, shoulder_abd=4.0, elbow=8.0,
           hip_flex=95.0, hip_abd=10.0, knee=110.0, ankle=-30.0, pelvis_tilt=0.0)
RECLINE = -90.0        # curled infant: tip backward onto its back
RECLINE_CRAWL = 90.0   # crawler: tip forward onto hands and knees
def recline_amount(age):
    # full recline for the fetus/newborn, gone by the crawling stage
    return float(1.0 - smoothstep(0.5, 0.75, age))   # 20:10 PT Dec 20: stay on the back, curled, through ~6 months (was -0.02..0.7, which tipped 2-5 month frames up diagonally)
def crawl_amount(age):
    # 0 through the newborn stage, 1 around 8-10 months, 0 again by ~19 months (walking toddler)
    return float(smoothstep(0.2, 0.72, age) * (1.0 - smoothstep(1.0, 1.6, age)))

def joint_points(stage):
    P = parts(stage)
    J = {}
    for s in 'LR':
        fem = cat(stage, P[('femur', s)]); hum = cat(stage, P[('humerus', s)])
        tib = cat(stage, P[('shank', s)]); fore = cat(stage, P[('forearm', s)])
        foot = cat(stage, P[('foot', s)]); hand = cat(stage, P[('hand', s)])
        # hip: top of femoral head
        top = fem[fem[:, 2] > np.percentile(fem[:, 2], 97)]
        J[('hip', s)] = top.mean(0)
        # knee: midpoint between bottom of femur and top of tibia
        fb = fem[fem[:, 2] < np.percentile(fem[:, 2], 3)].mean(0)
        tt = tib[tib[:, 2] > np.percentile(tib[:, 2], 97)].mean(0)
        J[('knee', s)] = 0.5 * (fb + tt)
        tb = tib[tib[:, 2] < np.percentile(tib[:, 2], 3)].mean(0)
        J[('ankle', s)] = tb + np.array([0, 0, -0.0]) 
        # shoulder: top/lateral head of humerus
        ht = hum[hum[:, 2] > np.percentile(hum[:, 2], 96)].mean(0)
        J[('shoulder', s)] = ht
        hb = hum[hum[:, 2] < np.percentile(hum[:, 2], 3)].mean(0)
        ft = fore[fore[:, 2] > np.percentile(fore[:, 2], 97)].mean(0)
        J[('elbow', s)] = 0.5 * (hb + ft)
        fw = fore[fore[:, 2] < np.percentile(fore[:, 2], 3)].mean(0)
        J[('wrist', s)] = fw
    pel = cat(stage, P[('pelvis', 'C')])
    J['sacrum_top'] = None
    return J

def spine_chain(stage):
    """ordered list (bottom -> top) of (names, pivot) for sacrum/pelvis, lumbar+thoracic, cervical, head"""
    P = parts(stage)
    verts = []
    for n in P.get(('vertebra', 'C'), []):
        verts.append(([n], stage[n].mean(0)))
    verts.sort(key=lambda v: v[1][2])
    cerv = P.get(('cervical', 'C'), [])
    cerv_sorted = sorted(cerv, key=lambda n: stage[n][:, 2].mean())
    return verts, cerv_sorted

def pose_baby(stage, age):
    c = curl_amount(age)
    if c <= 0: return {'curl': 0.0}
    P = parts(stage)
    J = joint_points(stage)
    rad = math.radians
    # blend from the curled reclined infant angles to the milder upright infant angles as the
    # recline fades, so crawling/toddler stages are not left with a tucked chin and hunched back
    rr = recline_amount(age)
    rc = crawl_amount(age) * (1.0 - rr)
    ru = max(0.0, 1.0 - rr - rc)
    # curl scales the supine and standing angles (they relax to a straight stand by ~4 y); the crawl
    # pose is a deliberate posture, so it is not scaled by curl.
    A = {k: (ANG[k] * rr + ANG_UPRIGHT[k] * ru) * c + ANG_CRAWL[k] * rc for k in ANG}
    out = {n: stage[n].copy() for n in stage}
    tf = {n: T() for n in stage}

    # --- spine: pelvis tilts back a little, then each vertebra adds flexion; ribs follow their vertebra
    verts, cerv = spine_chain(stage)
    pel = P[('pelvis', 'C')]
    # hip joint midpoint as pelvis pivot
    hipmid = 0.5 * (J[('hip', 'L')] + J[('hip', 'R')])
    Tp = T().rot_about(hipmid, Rx(rad(-A['pelvis_tilt'])))   # posterior pelvic tilt (top of pelvis goes back)
    for n in pel: tf[n] = Tp
    nseg = len(verts)
    # distribute spine flexion: more in the thoracic region
    wts = np.array([0.6 + 0.8 * (i / max(nseg - 1, 1)) for i in range(nseg)])
    wts /= wts.sum()
    Tc = Tp
    vert_tf = []
    for i, (names, ctr) in enumerate(verts):
        pivot = ctr.copy(); pivot[2] = stage[names[0]][:, 2].min()
        Tc = rot_about_unposed(Tc, pivot, Rx(rad(A['spine_total'] * wts[i])))
        for n in names: tf[n] = Tc
        vert_tf.append((stage[names[0]][:, 2].mean(), Tc))
    # ribs: attach to the vertebra at similar height (rib 1 -> T1 ...). match by z order
    vz = np.array([v[0] for v in vert_tf])
    rib_tf = {}
    for k in range(1, 13):
        for s in 'LR':
            for n in P.get(('rib%d' % k, s), []):
                # rib k attaches to thoracic vertebra k: thoracic vertebrae are the upper 12 of verts
                thor = [j for j, (names, _) in enumerate(verts) if 'thoracic' in names[0].lower()]
                thor = sorted(thor, key=lambda j: -verts[j][1][2])  # T1 first
                j = thor[min(k - 1, len(thor) - 1)]
                tf[n] = vert_tf[j][1]; rib_tf[(k, s)] = vert_tf[j][1]
    # neck
    Tn = Tc
    for i, n in enumerate(cerv):
        pivot = stage[n].mean(0); pivot[2] = stage[n][:, 2].min()
        Tn = rot_about_unposed(Tn, pivot, Rx(rad(A['neck'] / max(len(cerv), 1))))
        tf[n] = Tn
    # head
    cran = P[('cranium', 'C')]
    cp = cat(stage, cran)
    head_piv = np.array([0.0, np.median(cp[:, 1]), cp[:, 2].min() + 0.01 * (cp[:, 2].max() - cp[:, 2].min())])
    Th = rot_about_unposed(Tn, head_piv, Rx(rad(A['head_nod'])))
    for n in cran + P[('face', 'C')]: tf[n] = Th
    # shoulder girdle follows top of thorax
    Tg = Tc
    for s in 'LR':
        for n in P[('clavicle', s)] + P[('scapula', s)]: tf[n] = Tg
        sgn = 1.0 if s == 'L' else -1.0   # left is +x
        sh = J[('shoulder', s)]
        Ta = rot_about_unposed(Tg, sh, Rx(rad(-A['shoulder_flex'])))
        Ta = rot_about_unposed(Ta, sh, Ry(rad(-sgn * A['shoulder_abd'])))
        for n in P[('humerus', s)]: tf[n] = Ta
        Te = rot_about_unposed(Ta, J[('elbow', s)], Rx(rad(-A['elbow'])))
        for n in P[('forearm', s)]: tf[n] = Te
        Tw = rot_about_unposed(Te, J[('wrist', s)], Rx(rad(12.0 * c)))
        for n in P[('hand', s)]: tf[n] = Tw
        # legs: pelvis carries hips
        hp = J[('hip', s)]
        Tl = rot_about_unposed(Tp, hp, Rx(rad(-A['hip_flex'])))
        Tl = rot_about_unposed(Tl, hp, Ry(rad(-sgn * A['hip_abd'])))
        for n in P[('femur', s)] + P[('patella', s)]: tf[n] = Tl
        Tk = rot_about_unposed(Tl, J[('knee', s)], Rx(rad(A['knee'])))
        for n in P[('shank', s)]: tf[n] = Tk
        Ta2 = rot_about_unposed(Tk, J[('ankle', s)], Rx(rad(A['ankle'])))
        for n in P[('foot', s)]: tf[n] = Ta2
    missing = [n for n in stage if n not in tf]
    for n in stage:
        out[n] = tf[n](stage[n])
    if RECLINE:
        a = math.radians(RECLINE * recline_amount(age) + RECLINE_CRAWL * crawl_amount(age) * (1.0 - recline_amount(age)))
        allp = np.vstack(list(out.values())); ctr = allp.mean(0)
        R = Rx(a)
        for n in out: out[n] = (out[n] - ctr) @ R.T + ctr
    # sit the pose on the floor: lowest point at z = 0
    zmin = min(out[n][:, 2].min() for n in out)
    for n in out: out[n][:, 2] -= zmin
    stage.clear(); stage.update(out)
    return {'curl': c}

def measure(stage):
    P = parts(stage)
    allp = cat(stage, list(stage))
    head = cat(stage, P[('cranium', 'C')] + P[('face', 'C')])
    cran = cat(stage, P[('cranium', 'C')])
    face = cat(stage, [n for n in P[('face', 'C')] if 'mandible' in n.lower() or 'maxilla' in n.lower()])
    hf, H = head_fraction(stage)
    return dict(height_m=float(allp[:, 2].max() - allp[:, 2].min()),
                length_m=float(allp[:, 2].max() - allp[:, 2].min()),
                head_frac=float(hf),
                cranium_width_m=float(cran[:, 0].max() - cran[:, 0].min()),
                cranium_len_m=float(cran[:, 1].max() - cran[:, 1].min()),
                cranium_h_m=float(cran[:, 2].max() - cran[:, 2].min()),
                face_h_m=float(face[:, 2].max() - face[:, 2].min()),
                head_w_over_body_w=float((head[:, 0].max() - head[:, 0].min()) / (allp[:, 0].max() - allp[:, 0].min())))
