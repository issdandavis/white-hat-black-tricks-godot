"""Baby-to-adult growth prototype driven by mechanical loading (Frost mechanostat + joint mechanobiology).

Pure numpy. No game files touched.

Model
-----
Skeleton: 2D sagittal stick figure, 23 bones (head, neck, 3 spine, pelvis, and L/R clavicle? no: upper arm, forearm,
hand, 3 finger segments x 2 (a finger chain and a thumb chain), thigh, shank, foot).
Each bone is a hollow circular tube (outer radius R, cortical thickness c) -> cortical area A, second moment I.

Loading: per day, an age-dependent activity mix (fetal kicks -> newborn wriggling -> rolling/sitting -> crawling ->
cruising -> walking/running/playing). Each activity applies a peak ground/hand reaction force (in body weights BW(age))
and a characteristic joint posture. Bone internal loads (axial force N, bending moment M) come from statics of the
chain. Peak strain = |N| / (E A) + |M| R / (E I).

Frost mechanostat (strain in microstrain):
  eps < 100    disuse window   -> net resorption, remodelling removes bone
  100..1000    adapted window  -> maintenance
  1000..1500   mild overload   -> modelling adds bone on the periosteal surface
  > 1500       modelling, faster; > 3000 woven bone / damage
Growth in length is mostly genetic/hormonal (growth plate), modulated by loading (Hueter-Volkmann: compression
slows growth); cross-section is strongly load driven.

Joints: each joint has a cartilage template (epiphysis). Intermittent hydrostatic compression + shear from
motion drives cartilage growth and ossification; the loaded arc of motion shapes the joint surface:
articular surface radius grows with load, joint congruence rises with cyclic loading, and the range of motion
settles around the range actually used (unused range stiffens). Finger joints get their shape from grasping/handling.
"""
import json, math, os, sys
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)

E_BONE = 17e9  # Pa cortical bone modulus
G = 9.81

# ---------------------------------------------------------------- skeleton
# name, parent, adult length (m), adult outer radius (m), region, mass fraction carried distally (for statics)
BONES = [
    ('pelvis', None, 0.16, 0.050, 'trunk'),
    ('spine_low', 'pelvis', 0.12, 0.022, 'trunk'),
    ('spine_mid', 'spine_low', 0.14, 0.020, 'trunk'),
    ('spine_up', 'spine_mid', 0.12, 0.018, 'trunk'),
    ('neck', 'spine_up', 0.08, 0.014, 'trunk'),
    ('head', 'neck', 0.20, 0.070, 'trunk'),
]
for s in 'LR':
    BONES += [
        (f'upperarm_{s}', 'spine_up', 0.30, 0.0125, 'arm'),
        (f'forearm_{s}', f'upperarm_{s}', 0.25, 0.0105, 'arm'),
        (f'hand_{s}', f'forearm_{s}', 0.09, 0.0140, 'hand'),
        (f'finger1_{s}', f'hand_{s}', 0.045, 0.0080, 'hand'),
        (f'finger2_{s}', f'finger1_{s}', 0.027, 0.0072, 'hand'),
        (f'finger3_{s}', f'finger2_{s}', 0.020, 0.0062, 'hand'),
        (f'thumb1_{s}', f'hand_{s}', 0.040, 0.0085, 'hand'),
        (f'thumb2_{s}', f'thumb1_{s}', 0.030, 0.0075, 'hand'),
        (f'thigh_{s}', 'pelvis', 0.42, 0.0170, 'leg'),
        (f'shank_{s}', f'thigh_{s}', 0.37, 0.0150, 'leg'),
        (f'foot_{s}', f'shank_{s}', 0.24, 0.0160, 'leg'),
    ]
NAMES = [b[0] for b in BONES]
IDX = {n: i for i, n in enumerate(NAMES)}
NB = len(BONES)
PARENT = [IDX[b[1]] if b[1] else -1 for b in BONES]
ADULT_LEN = np.array([b[2] for b in BONES])
ADULT_R = np.array([b[3] for b in BONES])
REGION = [b[4] for b in BONES]
CHILDREN = {i: [k for k in range(NB) if PARENT[k] == i] for i in range(NB)}

# joints: (name, proximal bone, distal bone, type)
JOINTS = []
for i, n in enumerate(NAMES):
    if PARENT[i] >= 0:
        JOINTS.append((f'{NAMES[PARENT[i]]}->{n}', PARENT[i], i))
NJ = len(JOINTS)

# ---------------------------------------------------------------- growth curves (genetic targets)
def bw_kg(age):
    """body mass kg, age in years (approx. WHO/CDC medians, both sexes averaged)."""
    pts = [(-0.7, 1.0), (0, 3.4), (0.5, 7.5), (1, 9.6), (2, 12.2), (5, 18.4), (8, 25.6), (10, 32), (12, 40),
           (14, 51), (16, 60), (18, 65), (20, 68), (25, 70)]
    x, y = zip(*pts)
    return float(np.interp(age, x, y))

def stature_frac(age):
    """fraction of adult length reached (genetic/hormonal growth curve), age years."""
    pts = [(-0.7, 0.22), (0, 0.29), (1, 0.43), (2, 0.50), (5, 0.63), (8, 0.73), (10, 0.79), (12, 0.86),
           (14, 0.94), (16, 0.98), (18, 1.0), (25, 1.0)]
    x, y = zip(*pts)
    return float(np.interp(age, x, y))

def maturity(age):
    """0..1 skeletal maturity (growth plate closure ~ 1 at 18)."""
    return float(np.clip((age + 0.7) / 18.7, 0, 1))

# ---------------------------------------------------------------- activities
# Each activity: cycles per day (per limb use), and per region/bone load spec.
# load spec: ground reaction multiplier (x BW), moment arm factor, and joint motion amplitudes (deg) per joint class.
# joint classes: spine, shoulder, elbow, wrist, fingerMCP, fingerPIP, fingerDIP, thumb, hip, knee, ankle
def act(name, grf, arms=1.0, legs=1.0, trunk=1.0, hands=1.0, motion=None, impact=1.0):
    return dict(name=name, grf=grf, arms=arms, legs=legs, trunk=trunk, hands=hands, motion=motion or {}, impact=impact)

ACTIVITIES = {
    'fetal_kicks':   act('fetal_kicks', 0.02, legs=1.0, arms=1.0, motion=dict(knee=30, hip=25, elbow=25, fingerMCP=20, fingerPIP=20)),
    'newborn_wriggle': act('newborn_wriggle', 0.03, motion=dict(knee=25, hip=20, elbow=25, fingerMCP=25, fingerPIP=25, fingerDIP=10)),
    'lying_play':    act('lying_play', 0.05, arms=1.2, hands=1.5, motion=dict(shoulder=60, elbow=50, wrist=20, fingerMCP=45, fingerPIP=50, fingerDIP=25, thumb=30, hip=30, knee=30)),
    'rolling_sit':   act('rolling_sit', 0.15, trunk=1.5, arms=1.3, motion=dict(spine=20, shoulder=50, elbow=40, fingerMCP=40, fingerPIP=45, hip=40, knee=40)),
    'crawl':         act('crawl', 0.45, arms=1.0, legs=0.8, hands=1.2, motion=dict(shoulder=50, elbow=30, wrist=30, fingerMCP=30, fingerPIP=30, hip=50, knee=60)),
    'cruise':        act('cruise', 0.9, legs=1.0, arms=0.6, hands=1.0, motion=dict(hip=35, knee=40, ankle=20, shoulder=40, elbow=30, fingerMCP=35, fingerPIP=40)),
    'walk':          act('walk', 1.15, legs=1.0, arms=0.3, hands=0.6, motion=dict(hip=40, knee=60, ankle=25, shoulder=20, elbow=20, fingerMCP=20, fingerPIP=20)),
    'run_play':      act('run_play', 2.4, legs=1.0, arms=0.6, hands=1.4, impact=1.6, motion=dict(hip=50, knee=80, ankle=30, shoulder=40, elbow=40, fingerMCP=50, fingerPIP=60, fingerDIP=30, thumb=35)),
    'grasp_play':    act('grasp_play', 0.05, hands=3.0, arms=0.8, motion=dict(fingerMCP=55, fingerPIP=65, fingerDIP=35, thumb=40, wrist=25, elbow=40)),
    'fine_hands':    act('fine_hands', 0.03, hands=2.0, motion=dict(fingerMCP=40, fingerPIP=50, fingerDIP=30, thumb=35, wrist=20)),
    'carry_lift':    act('carry_lift', 1.3, arms=2.0, hands=2.5, legs=1.0, trunk=1.4, motion=dict(shoulder=60, elbow=70, fingerMCP=60, fingerPIP=70, fingerDIP=40, thumb=40)),
}

def activity_mix(age):
    """cycles/day for each activity at a given age (years). Smooth hand-tuned schedule."""
    a = age
    m = {k: 0.0 for k in ACTIVITIES}
    def ramp(x, x0, x1):
        return float(np.clip((x - x0) / (x1 - x0), 0, 1))
    if a < 0:
        m['fetal_kicks'] = 1500 * (1 - 0.3 * ramp(a, -0.25, 0))
        return m
    m['newborn_wriggle'] = 1200 * (1 - ramp(a, 0.1, 0.5))
    m['lying_play'] = 800 * ramp(a, 0.05, 0.3) * (1 - 0.5 * ramp(a, 1.0, 2.0))
    m['rolling_sit'] = 400 * ramp(a, 0.3, 0.6) * (1 - 0.6 * ramp(a, 1.2, 2.0))
    m['crawl'] = 2500 * ramp(a, 0.5, 0.75) * (1 - ramp(a, 1.1, 1.6))
    m['cruise'] = 1500 * ramp(a, 0.7, 0.95) * (1 - ramp(a, 1.2, 1.6))
    m['walk'] = 7000 * ramp(a, 0.9, 1.5)
    m['run_play'] = 3000 * ramp(a, 1.5, 4.0)
    m['grasp_play'] = 1500 * ramp(a, 0.2, 0.5)
    m['fine_hands'] = 2500 * ramp(a, 1.0, 3.0)
    m['carry_lift'] = 300 * ramp(a, 2.0, 6.0)
    return m

# ---------------------------------------------------------------- bone load model
def joint_class(bone):
    b = bone
    if b.startswith(('spine', 'neck')): return 'spine'
    if b.startswith('upperarm'): return 'shoulder'
    if b.startswith('forearm'): return 'elbow'
    if b.startswith('hand'): return 'wrist'
    if b.startswith('finger1'): return 'fingerMCP'
    if b.startswith('finger2'): return 'fingerPIP'
    if b.startswith('finger3'): return 'fingerDIP'
    if b.startswith('thumb'): return 'thumb'
    if b.startswith('thigh'): return 'hip'
    if b.startswith('shank'): return 'knee'
    if b.startswith('foot'): return 'ankle'
    return 'spine'

# fraction of body weight distal to / supported by each bone (rough statics)
SUPPORT = {}
for n in NAMES:
    if n in ('pelvis',): SUPPORT[n] = 0.35
    elif n.startswith('spine_low'): SUPPORT[n] = 0.55
    elif n.startswith('spine_mid'): SUPPORT[n] = 0.45
    elif n.startswith('spine_up'): SUPPORT[n] = 0.35
    elif n in ('neck', 'head'): SUPPORT[n] = 0.07
    elif n.startswith('thigh'): SUPPORT[n] = 0.20
    elif n.startswith('shank'): SUPPORT[n] = 0.18
    elif n.startswith('foot'): SUPPORT[n] = 0.18
    elif n.startswith('upperarm'): SUPPORT[n] = 0.06
    elif n.startswith('forearm'): SUPPORT[n] = 0.045
    elif n.startswith('hand'): SUPPORT[n] = 0.03
    elif n.startswith(('finger', 'thumb')): SUPPORT[n] = 0.006

def region_factor(bone, A):
    if bone.startswith(('finger', 'thumb', 'hand')): return A['hands']
    if bone.startswith(('upperarm', 'forearm')): return A['arms']
    if bone.startswith(('thigh', 'shank', 'foot')) or bone == 'pelvis': return A['legs']
    return A['trunk']

def peak_loads(age, A, lengths):
    """peak axial force (N) and bending moment (N m) per bone for one cycle of activity A."""
    W = bw_kg(age) * G
    F = np.zeros(NB); M = np.zeros(NB)
    for i, n in enumerate(NAMES):
        rf = region_factor(n, A)
        load = A['grf'] * rf * A['impact'] * W * SUPPORT[n]
        # muscle forces dominate bone loading: muscle force ~ 2-4x external load
        F[i] = load * 2.5
        # bending moment ~ load * lever (fraction of bone length) * posture factor
        jc = joint_class(n)
        motion = A['motion'].get(jc, 10)
        lever = 0.12 * lengths[i] * (1 + motion / 60.0)
        M[i] = load * 1.8 * lever
        if n.startswith(('finger', 'thumb')):
            # grip force ~ muscle, scales with body size; finger bones loaded mainly in bending by flexor tendons
            grip = 0.04 * rf * W * (0.5 + motion / 60.0)
            F[i] = grip * 1.5
            M[i] = grip * 0.35 * lengths[i]
    return F, M

def section(R, c):
    Ri = np.maximum(R - c, 0.0)
    Area = math.pi * (R ** 2 - Ri ** 2)
    I = math.pi / 4 * (R ** 4 - Ri ** 4)
    return Area, I

def strain_micro(F, M, R, c):
    Area, I = section(R, c)
    eps = np.abs(F) / (E_BONE * Area) + np.abs(M) * R / (E_BONE * I)
    return eps * 1e6

# ---------------------------------------------------------------- simulation
DT_DAYS = 5.0
age0, age1 = -0.6, 20.0
ages = np.arange(age0, age1 + 1e-9, DT_DAYS / 365.25)

# state
L = ADULT_LEN * stature_frac(age0)
R = ADULT_R * (0.30 + 0.10 * 0)  # outer radius
R = ADULT_R * 0.28
c = R * 0.35                      # cortical thickness
# joints
j_radius = np.array([ADULT_R[d] for _, _, d in JOINTS]) * 0.35   # articular surface radius
j_congr = np.full(NJ, 0.3)                                        # congruence 0..1
j_rom = np.full(NJ, 40.0)                                         # range of motion deg
j_cart = np.full(NJ, 1.0)                                         # cartilage fraction remaining (ossifies with age/load)
j_load_hist = np.zeros(NJ)

HIST = {k: [] for k in ['age', 'mass', 'stature_frac', 'len', 'R', 'c', 'area', 'strain_peak', 'strain_daily', 'jr', 'congr', 'rom', 'cart', 'activity']}

# daily stimulus: sum over activities of cycles * f(strain)
def stimulus(eps, cycles):
    return cycles * (eps / 1000.0) ** 2

SEDENTARY = float(os.environ.get('SEDENTARY', '0'))  # 0 normal, 1 = no weight bearing / no movement (disuse)

for age in ages:
    mix = activity_mix(age)
    if SEDENTARY > 0 and age > 0:
        mix = {k: v * (1 - SEDENTARY) for k, v in mix.items()}
        mix['lying_play'] += 50 * SEDENTARY
    W = bw_kg(age)
    # peak and daily-effective strain per bone
    eps_peak = np.zeros(NB)
    daily = np.zeros(NB)
    jmotion_used = np.zeros(NJ); jcycles = np.zeros(NJ); jload = np.zeros(NJ)
    total_cycles = sum(mix.values())
    for name, cyc in mix.items():
        if cyc <= 0: continue
        A = ACTIVITIES[name]
        F, M = peak_loads(age, A, L)
        eps = strain_micro(F, M, R, c)
        eps_peak = np.maximum(eps_peak, eps)
        daily += stimulus(eps, cyc)
        for ji, (jn, p, d) in enumerate(JOINTS):
            jc = joint_class(NAMES[d])
            amp = A['motion'].get(jc, 5)
            if amp > 0:
                jmotion_used[ji] = max(jmotion_used[ji], amp)
                jcycles[ji] += cyc
                jload[ji] += cyc * (np.abs(F[d]) + 1e-9)
    # ---- mechanostat response on cross-section
    # reference stimulus for maintenance: strain ~ 500 microstrain, ~5000 cycles -> 
    ref = stimulus(500.0, 5000.0)
    ratio = daily / ref
    dt_years = DT_DAYS / 365.25
    # formation rate (per year) driven by overload; resorption driven by disuse
    # modelling threshold ~1000-1500 microstrain: use daily-stimulus thresholds equivalent
    grow_surface = np.clip(ratio - 1.0, 0, None) ** 0.5 * 0.07     # periosteal apposition
    resorb = np.clip(0.25 - ratio, 0, None) / 0.25 * 0.06          # disuse resorption (endosteal + periosteal)
    # genetic baseline apposition (growth also adds bone independent of load, esp. early)
    genetic = 0.12 * (1 - maturity(age)) ** 1.5 + 0.002
    dR = (genetic * 0.35 + grow_surface - resorb * 0.5) * dt_years * ADULT_R
    R = np.clip(R + dR, ADULT_R * 0.15, ADULT_R * 1.6)
    # cortical thickness: endocortical resorption when disuse; thickening when loaded
    dc = (genetic * 0.12 + grow_surface * 0.5 - resorb * 0.8) * dt_years * ADULT_R
    c = np.clip(c + dc, R * 0.08, R * 0.75)
    # ---- length growth: genetic curve + Hueter-Volkmann modulation
    target_L = ADULT_LEN * stature_frac(age + dt_years)
    dL_genetic = np.maximum(target_L - ADULT_LEN * stature_frac(age), 0)
    # compressive overload slows growth slightly, moderate loading supports it
    hv = np.clip(1.0 - 0.10 * np.clip(eps_peak / 3000.0 - 1, 0, None), 0.85, 1.0)
    load_support = np.clip(0.92 + 0.08 * np.clip(ratio, 0, 1), 0.92, 1.0)
    L = L + dL_genetic * hv * load_support
    L = np.minimum(L, ADULT_LEN)
    # ---- joints
    for ji, (jn, p, d) in enumerate(JOINTS):
        cyc = jcycles[ji]
        load = jload[ji] / max(cyc, 1)
        # load normalised by adult capacity
        ln = load / (bw_kg(18) * G * SUPPORT[NAMES[d]] * 2.5 + 1e-9)
        act_j = (cyc / 3000.0) * np.clip(ln, 0, 3)
        # articular radius grows with genetic growth plus loading
        jr_target = ADULT_R[d] * stature_frac(age) * 1.15
        j_radius[ji] += (jr_target - j_radius[ji]) * 0.08 + ADULT_R[d] * 0.02 * np.clip(act_j - 0.3, 0, None) * dt_years * 10
        # congruence increases with cyclic loading, decreases slowly without
        j_congr[ji] += dt_years * (0.35 * np.clip(act_j, 0, 2) * (1 - j_congr[ji]) - 0.05 * (1 - np.clip(cyc / 500, 0, 1)))
        j_congr[ji] = np.clip(j_congr[ji], 0.1, 1.0)
        # ROM: develops toward used range + margin; unused joints lose range slowly
        rom_target = jmotion_used[ji] * 1.6 + 15
        j_rom[ji] += dt_years * 1.2 * (rom_target - j_rom[ji])
        # cartilage ossifies with maturity, faster with load
        j_cart[ji] = np.clip(1.0 - maturity(age) ** 2 * (0.75 + 0.15 * np.clip(act_j, 0, 1)), 0.05, 1.0)
        j_load_hist[ji] += cyc * dt_years * 365.25
    Area, I = section(R, c)
    HIST['age'].append(age); HIST['mass'].append(W); HIST['stature_frac'].append(stature_frac(age))
    HIST['len'].append(L.copy()); HIST['R'].append(R.copy()); HIST['c'].append(c.copy()); HIST['area'].append(Area.copy())
    HIST['strain_peak'].append(eps_peak.copy()); HIST['strain_daily'].append(daily.copy())
    HIST['jr'].append(j_radius.copy()); HIST['congr'].append(j_congr.copy()); HIST['rom'].append(j_rom.copy()); HIST['cart'].append(j_cart.copy())
    HIST['activity'].append(mix)

np.savez(os.path.join(OUT, 'growth_history.npz'),
         age=np.array(HIST['age']), mass=np.array(HIST['mass']), stature_frac=np.array(HIST['stature_frac']),
         length=np.array(HIST['len']), radius=np.array(HIST['R']), cortical=np.array(HIST['c']), area=np.array(HIST['area']),
         strain_peak=np.array(HIST['strain_peak']), strain_daily=np.array(HIST['strain_daily']),
         joint_radius=np.array(HIST['jr']), congruence=np.array(HIST['congr']), rom=np.array(HIST['rom']), cartilage=np.array(HIST['cart']),
         names=np.array(NAMES), joints=np.array([j[0] for j in JOINTS]))
json.dump({'activities': {str(round(a, 2)): HIST['activity'][i] for i, a in enumerate(HIST['age']) if i % 12 == 0}},
          open(os.path.join(OUT, 'activity_schedule.json'), 'w'), indent=1)
print('SIM done steps', len(ages), 'bones', NB, 'joints', NJ)
