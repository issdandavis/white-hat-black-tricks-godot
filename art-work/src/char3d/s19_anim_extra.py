"""Dec 5 movement + animation pass: extra clips on the shared 55-bone rig (Jules, Mara, Theo), built with the s10_anim.py
retarget (CMU mocap, cgspeed BVH conversion, "no restrictions"; credit: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu)
plus a few keyframed poses (s19_pose_clips.py: Zeus raise, hand grips). Does NOT touch idle/idle_relaxed/walk/run/skate_push.
New modes:
  travel  one-shot with ROOT MOTION: the horizontal travel and the heading change go on the Root bone (pelvis stays relative),
          so Godot can use AnimationTree.root_motion_track = "<Skeleton3D>:Root" (or ignore it and let code move the body).
  window  as s10 (in place), opts: loop crossfade on/off, foot lock on/off.
Prints SPEED <clip> m/s, stride m, cycle s for loops (the speed the game must move the body at for zero foot sliding).
usage: blender -b <char>_build.blend --python s19_anim_extra.py [-- clip names]   (saves the blend; back it up first)
       MEASURE=1 ... -- walk_ref run_ref    bakes the reference clips, prints SPEED, deletes them, does not save."""
import bpy, numpy as np, math, os, sys
from mathutils import Matrix, Quaternion, Vector
BVH = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), "../../vendor/cmu_bvh"))
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; CH = rig.name[:-4].lower(); RW = rig.matrix_world.copy(); RWi = RW.inverted()
MAP = {"pelvis": "Hips", "spine_01": "LowerBack", "spine_02": "Spine", "spine_03": "Spine1", "neck_01": "Neck", "head": "Head",
       "clavicle_l": "LeftShoulder", "upperarm_l": "LeftArm", "lowerarm_l": "LeftForeArm", "hand_l": "LeftHand",
       "clavicle_r": "RightShoulder", "upperarm_r": "RightArm", "lowerarm_r": "RightForeArm", "hand_r": "RightHand",
       "thigh_l": "LeftUpLeg", "calf_l": "LeftLeg", "foot_l": "LeftFoot", "ball_l": "LeftToeBase",
       "thigh_r": "RightUpLeg", "calf_r": "RightLeg", "foot_r": "RightFoot", "ball_r": "RightToeBase"}
L_ = {"loop": True, "lock": True}; ONE = {"loop": False, "lock": True}
CLIPS = [  # name, file, mode, extra, opts
    # loops, in place (the game moves the body at the printed SPEED)
    ("walk_brisk", "82_12.bvh", "cycle", 1, {}),           # same actor as walk (82_11): "happy or fast walk"
    ("jog", "35_17.bvh", "cycle", 1, {}),
    ("sprint", "127_06.bvh", "cycle", 1, {}),
    # starts / stops / turns, root motion on the Root bone
    ("walk_start", "82_08.bvh", "travel", (8.3, 10.6), {"head": "travel"}),  # stand still -> casual walk
    ("walk_stop", "16_33.bvh", "travel", (1.0, 2.37), {"head": "travel"}),   # slow walk -> stop
    ("run_stop", "127_05.bvh", "travel", (0.25, 3.0), {"head": "travel", "hj": 15}),   # run -> quick stop (skid)
    ("turn_l90", "69_16.bvh", "travel", (1.55, 3.45), {}),   # turn in place, left
    ("turn_r90", "69_18.bvh", "travel", (1.0, 2.75), {}),    # turn in place, right
    ("pivot_180", "69_18.bvh", "travel", (1.0, 4.2), {}),    # turn in place, half turn (right)
    ("vault", "127_25.bvh", "travel", (0.15, 1.9), {"head": "travel"}),      # run, jump over an obstacle, land running
    # in place one-shots / gestures
    ("jump", "16_05.bvh", "window", (0.7, 2.4), dict(ONE, nolift=True)),  # crouch, take off, tuck, land; no pelvis rise (the game owns the height)
    ("fidget_yawn", "56_07.bvh", "window", (2.4, 7.0), L_),  # big yawn and two-arm stretch (comedy beat)
    ("laugh", "13_14.bvh", "window", (9.0, 13.0), L_),       # big laugh, arms up
    ("talk_explain", "18_08.bvh", "window", (10.0, 14.0), L_),  # explaining with both hands
    ("talk_angry", "18_10.bvh", "window", (9.3, 12.4), L_),  # quarrel: angry hand gestures
    # measurement only (the shipped walk/run), see MEASURE
    ("walk_ref", "82_11.bvh", "cycle", 1, {}),
    ("run_ref", "09_01.bvh", "cycle", 1, {}),
]
MEASURE = bool(os.environ.get("MEASURE"))
RUNNY = ("run", "jog", "sprint", "run_ref")
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = 30
bones = rig.data.bones
order = sorted(bones, key=lambda b: len(b.parent_recursive))
rest = {b.name: b.matrix_local.copy() for b in bones}
def Wrest(n): return RW @ rest[n]
# ---- Jules in a T-pose (world rotations per bone) ----
def tpose_rots():
    R = {b.name: Wrest(b.name).to_3x3().normalized() for b in bones}
    H = {b.name: (RW @ bones[b.name].head_local) for b in bones}
    def rotate_chain(root, R_):
        for b in bones[root].children_recursive + [bones[root]]:
            R[b.name] = (R_ @ R[b.name]).normalized()
            H[b.name] = H[root] + R_ @ (H[b.name] - H[root])
    for s, sx in (("l", 1), ("r", -1)):
        for b, nxt, target in (("upperarm_" + s, "lowerarm_" + s, Vector((sx, 0, 0))), ("lowerarm_" + s, "hand_" + s, Vector((sx, 0, 0))),
                               ("thigh_" + s, "calf_" + s, Vector((0, 0, -1))), ("calf_" + s, "foot_" + s, Vector((0, 0, -1)))):
            d = (H[nxt] - H[b]).normalized(); rotate_chain(b, d.rotation_difference(target).to_matrix())
    return R
QT0 = tpose_rots()
def leg_len_t():
    h = lambda n: RW @ bones[n].head_local
    return (h("thigh_l") - h("calf_l")).length + (h("calf_l") - h("foot_l")).length
def import_bvh(path):
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=path, global_scale=1.0, frame_start=1, use_fps_scale=False, update_scene_fps=False,
                            update_scene_duration=False, rotate_mode="NATIVE", axis_forward="-Z", axis_up="Y")
    return [o for o in bpy.data.objects if o not in before][0]
def sample_src(src, frames):
    sc = bpy.context.scene; out = []
    for f in frames:
        sc.frame_set(int(f))
        out.append({b: (src.matrix_world @ src.pose.bones[b].matrix) for b in set(MAP.values())})
    return out
def yaw_of(R3):
    f = R3 @ Vector((0, 1, 0)); return math.atan2(f.x, f.y) if False else math.atan2(f.y, f.x)
def fk(basis):
    pose = {}
    for b in order:
        rr = (rest[b.parent.name].inverted() @ rest[b.name]) if b.parent else rest[b.name]
        pose[b.name] = ((pose[b.parent.name] @ rr) if b.parent else rr) @ basis[b.name]
    return pose
def _set_rot(basis, pose, n_, new_rot):
    b = bones[n_]; rr = rest[b.parent.name].inverted() @ rest[n_]; base = pose[b.parent.name] @ rr
    m4 = (base.to_3x3().normalized().inverted() @ new_rot).to_4x4(); m4.translation = basis[n_].translation
    basis[n_] = m4; pose[n_] = base @ m4
def solve_leg(basis, pose, s_, T):
    """Analytic two-bone IK in armature space: thigh and calf bend in their current plane so the ankle reaches T; the foot keeps its rotation."""
    th, ca, ft = "thigh_" + s_, "calf_" + s_, "foot_" + s_
    H = pose[th].translation.copy(); K = pose[ca].translation.copy(); A = pose[ft].translation.copy()
    l1 = (K - H).length; l2 = (A - K).length
    dv = T - H; d = min(max(dv.length, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4); dirv = dv.normalized()
    bend = (K - H) - dirv * (K - H).dot(dirv)
    if bend.length < 1e-6: bend = RWi.to_3x3() @ Vector((0, -1, 0))
    bend.normalize()
    ca_ = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))); ang = math.acos(ca_)
    K2 = H + dirv * (math.cos(ang) * l1) + bend * (math.sin(ang) * l1); T2 = H + dirv * d
    foot_rot = pose[ft].to_3x3().normalized()
    R1 = (K - H).rotation_difference(K2 - H).to_matrix()
    _set_rot(basis, pose, th, R1 @ pose[th].to_3x3().normalized())
    # child poses follow the new thigh
    rr = rest[th].inverted() @ rest[ca]; pose[ca] = pose[th] @ rr @ basis[ca]
    rr2 = rest[ca].inverted() @ rest[ft]; pose[ft] = pose[ca] @ rr2 @ basis[ft]
    A1 = pose[ft].translation; K1 = pose[ca].translation
    R2 = (A1 - K1).rotation_difference(T2 - K1).to_matrix()
    _set_rot(basis, pose, ca, R2 @ pose[ca].to_3x3().normalized())
    pose[ft] = pose[ca] @ rr2 @ basis[ft]
    _set_rot(basis, pose, ft, foot_rot)
def bake_clip(name, fname, mode, extra, opts=None):
    opts = opts or {}
    src = import_bvh(os.path.join(BVH, fname))
    act0 = src.animation_data.action; fr = act0.frame_range; n_src = int(fr[1])
    step = 4  # 120 fps -> 30 fps
    T0 = sample_src(src, [1])[0]
    # source leg length in the T-pose
    hp = lambda m: m.to_translation()
    sl = (hp(T0["LeftUpLeg"]) - hp(T0["LeftLeg"])).length + (hp(T0["LeftLeg"]) - hp(T0["LeftFoot"])).length
    scale = leg_len_t() / sl
    frames = list(range(2, n_src + 1, step))
    S = sample_src(src, frames)
    # heading: hips delta yaw relative to the T-pose
    def hips_yaw(m):
        D = m.to_3x3() @ T0["Hips"].to_3x3().inverted()
        v = D @ Vector((0, -1, 0)); return math.atan2(v.x, -v.y)
    yaws = np.unwrap(np.array([hips_yaw(m["Hips"]) for m in S]))
    # forward step signal for cycle detection: (left foot - right foot) along the travel direction
    P = np.array([list(hp(m["Hips"])) for m in S])
    if mode == "cycle":
        lo = opts.get("lo", len(S) // 5)
        vel = P[-1] - P[lo]; vel[2] = 0; vel /= np.linalg.norm(vel) + 1e-9
        sig = np.array([np.dot(np.array(hp(m["LeftFoot"]) - hp(m["RightFoot"])), vel) for m in S])
        sig -= sig[lo:].mean()
        ups = [i for i in range(lo, len(sig) - 1) if sig[i] < 0 <= sig[i + 1]]
        if len(ups) < 2:  # short clips: search from the start, and accept the other foot's crossing as the cycle start
            ups = [i for i in range(1, len(sig) - 1) if sig[i] < 0 <= sig[i + 1]]
        if len(ups) < 2:
            ups = [i for i in range(1, len(sig) - 1) if sig[i] > 0 >= sig[i + 1]]
        print("UPS", name, ups, "of", len(sig), [round(float(x), 1) for x in sig])
        a, b = ups[0], ups[1]
        win = list(range(a, b + 1))
    else:
        t0, t1 = extra[:2] if extra else (0.5, len(S) / FPS - 0.5)
        inplace = bool(extra and len(extra) > 2 and extra[2])
        win = list(range(int(t0 * FPS), min(len(S) - 1, int(t1 * FPS))))
    yaw = float(np.mean(yaws[win])) if mode != "travel" else float(np.mean(yaws[win[0]:win[0] + 4])); Y = Matrix.Rotation(-yaw, 3, "Z")
    if mode == "travel" and opts.get("head") == "travel":  # face the travel direction (walking hips swing +-10 deg)
        j = opts.get("hj", -1); v = Y @ Vector(P[win[j]] - P[win[0]]); v.z = 0
        Y = Matrix.Rotation(-math.pi / 2 - math.atan2(v.y, v.x), 3, "Z") @ Y
    Pw = P[win]; drift = (Pw[-1] - Pw[0]) if (mode == "cycle" or (mode == "window" and extra and len(extra) > 2 and extra[2])) else np.zeros(3); drift[2] = 0
    pel_rest = (RW @ bones["pelvis"].head_local)
    # torso calibration: the clip's average spine/neck/head posture (relative to the hips) maps to Jules's upright rest,
    # so a T-pose that isn't quite the actor's natural posture doesn't leave him hunched or looking at his shoes
    TORSO = ("spine_01", "spine_02", "spine_03", "neck_01", "head")
    Mq = {}
    for tb in TORSO:
        sb = MAP[tb]; acc = None
        for i in win:
            q = (S[i]["Hips"].to_3x3().normalized().inverted() @ S[i][sb].to_3x3().normalized()).to_quaternion()
            if acc is None: acc = np.zeros(4); ref = q
            if q.dot(ref) < 0: q.negate()
            acc += np.array(q)
        Mq[tb] = Quaternion(acc / len(win)).normalized().to_matrix()
    H0i = T0["Hips"].to_3x3().normalized().inverted()
    keys = []
    for k, i in enumerate(win):
        m = S[i]; rots = {}
        for tb, sb in MAP.items():
            if tb in TORSO:
                Hf = m["Hips"].to_3x3().normalized(); Lb = Hf.inverted() @ m[sb].to_3x3().normalized()
                rots[tb] = (Y @ Hf @ (Lb @ Mq[tb].inverted()) @ H0i @ QT0[tb]).normalized()
                continue
            D = m[sb].to_3x3().normalized() @ T0[sb].to_3x3().normalized().inverted()
            rots[tb] = (Y @ D @ QT0[tb]).normalized()
        dp = Vector(P[i] - P[win[0]] - drift * (k / max(1, len(win) - 1)))
        dp0 = Vector(P[win[0]] - np.array(hp(T0["Hips"])))
        if mode == "travel":
            dp = Vector(P[i] - P[win[0]]); dp.z = 0
        elif mode != "cycle":
            dp = Vector(P[i] - P[win[0]]); dp.z = 0; dp = Vector((0, 0, 0)) * 0 + Vector((dp.x * 0, dp.y * 0, 0))
        off = Y @ ((dp + Vector((0, 0, dp0.z)) + Vector((0, 0, 0))) * scale)
        zl = (P[i][2] - hp(T0["Hips"]).z) * scale
        if opts.get("nolift"):  # the game's physics owns the height: keep crouch/landing dips, drop the rise above standing
            zl = min(zl, (P[win[0]][2] - hp(T0["Hips"]).z) * scale)
        keys.append((rots, pel_rest + Vector((0, 0, zl)) + Vector((off.x, off.y, 0))))
    # ---- root motion (travel): smoothed pelvis ground track + heading on the Root bone ----
    rootT = None
    if mode == "travel":
        hs = []; xy = []
        for rots, ppos in keys:
            Dp = rots["pelvis"] @ QT0["pelvis"].inverted(); fv = Dp @ Vector((0, -1, 0))
            hs.append(math.atan2(fv.y, fv.x)); xy.append((ppos.x - pel_rest.x, ppos.y - pel_rest.y))
        hs = np.unwrap(np.array(hs)); xy = np.array(xy); nK0 = len(hs); W = 7
        sm = lambda a: np.array([a[max(0, k - W):min(nK0, k + W + 1)].mean(axis=0) for k in range(nK0)])
        hs_s = sm(hs); xy_s = sm(xy); hs_s -= hs_s[0]; xy_s -= xy_s[0]
        rootT = [Matrix.Translation((float(xy_s[k][0]), float(xy_s[k][1]), 0.0)) @ Matrix.Rotation(float(hs_s[k]), 4, "Z") for k in range(nK0)]
        print("ROOTEND", name, [round(float(x), 3) for x in xy_s[-1]])
        print("TRAVEL", CH, name, "net m", round(float(np.linalg.norm(xy_s[-1])), 3), "turn deg", round(math.degrees(float(hs_s[-1])), 1),
              "secs", round((nK0 - 1) / FPS, 2), "start speed", round(float(np.linalg.norm(xy[8] - xy[0])) * FPS / 8, 2),
              "end speed m/s", round(float(np.linalg.norm(xy[-1] - xy[-9])) * FPS / 8, 2))
    # ---- convert to local bone basis ----
    out = []
    for ki, (rots, ppos) in enumerate(keys):
        pose = {}; basis = {}
        for b in order:
            n_ = b.name
            rr = (rest[b.parent.name].inverted() @ rest[n_]) if b.parent else rest[n_]
            base = (pose[b.parent.name] @ rr) if b.parent else rr.copy()
            if n_ in rots:
                want = RWi.to_3x3() @ rots[n_]
                br = base.to_3x3().normalized().inverted() @ want
                bm = br.to_4x4()
                if n_ == "pelvis":
                    want_t = RWi @ ppos
                    bm.translation = base.to_3x3().normalized().inverted() @ (want_t - base.translation)
            elif rootT is not None and n_ == "Root":
                bm = rest["Root"].inverted() @ RWi @ rootT[ki] @ RW @ rest["Root"]
            else:
                bm = Matrix.Identity(4)
            basis[n_] = bm; pose[n_] = base @ bm
        out.append(basis)
    # grounding: one constant height offset so the lowest foot over the clip sits where it sits at rest
    rest_min = min((RW @ bones[n_].head_local).z for n_ in ("ball_l", "ball_r"))
    lows = []
    for basis in out:
        pose = {}
        for b in order:
            rr = (rest[b.parent.name].inverted() @ rest[b.name]) if b.parent else rest[b.name]
            pose[b.name] = ((pose[b.parent.name] @ rr) if b.parent else rr) @ basis[b.name]
        lows.append(min((RW @ pose[n_]).translation.z for n_ in ("ball_l", "ball_r", "foot_l", "foot_r")))
    rest_low = min(rest_min, min((RW @ bones[n_].head_local).z for n_ in ("foot_l", "foot_r")))
    dz = rest_low - (min(lows) if (mode in ("cycle", "travel") or name == "skate_push") else float(np.median(lows)))
    pb_rest = rest["pelvis"]
    for basis in out:
        pr = ((rest["Root"].inverted() @ rest["pelvis"]) if bones["pelvis"].parent else rest["pelvis"])
        # shift in armature space along world Z
        base_rot = (out[0]["pelvis"]).to_3x3()
        wz = RWi.to_3x3() @ Vector((0, 0, dz))
        # translation of the basis is in the bone's parent-relative frame: convert
        par = (rest[bones["pelvis"].parent.name] if bones["pelvis"].parent else Matrix.Identity(4))
        frame_rot = (par @ (par.inverted() @ rest["pelvis"])).to_3x3().normalized()
        basis["pelvis"].translation += frame_rot.inverted() @ wz
    if opts.get("nolift"): dz = rest_low - lows[0]   # stands on the floor on frame 1 (median would be skewed by the held-down air frames)
    print("GROUND dz", round(dz, 4))
    # loop cross-fade (last 20 % eases into the first frame)
    if opts.get("loop", mode in ("cycle", "window")):
        nK = len(out); fade = max(3, nK // 5)
        for j in range(nK - fade, nK):
            w = (j - (nK - fade) + 1) / fade
            for n_ in out[j]:
                q0 = out[0][n_].to_quaternion(); q1 = out[j][n_].to_quaternion()
                if q0.dot(q1) < 0: q0.negate()
                q = q1.slerp(q0, w); t = out[j][n_].translation.lerp(out[0][n_].translation, w)
                m4 = q.to_matrix().to_4x4(); m4.translation = t; out[j][n_] = m4
    # ---- foot locking (v3) ----
    nK = len(out)
    if mode == "cycle" or name == "skate_push" or name.startswith("idle") or opts.get("lock"):
        vel_w = Vector((0, 0, 0))
        if mode == "cycle":
            dW = Y @ (Vector(drift) * scale); vel_w = dW / max(1, len(win) - 1)
            cyc = (len(win) - 1) / FPS
            print("SPEED", CH, name, "m/s", round(dW.length / cyc, 3), "stride(2 steps) m", round(dW.length, 3), "cycle s", round(cyc, 3),
                  "cadence steps/min", round(120 / cyc, 1))
        vel = RWi.to_3x3() @ vel_w            # the game moves the character forward by this much per frame
        poses = [fk(b_) for b_ in out]
        A = {s_: [p_["foot_" + s_].translation.copy() for p_ in poses] for s_ in ("l", "r")}
        Wz = lambda a: (RW @ a).z
        locks = {}
        ZTOL, VTOL = (0.025, 0.06) if name in RUNNY else (0.015, 0.03) if mode == "cycle" else (0.03, 0.0065)  # contact = sole near the ground and not still swinging
        if name == "skate_push":
            spread = {s_: float(np.std([Wz(a) for a in A[s_]])) + float(np.std([a.length for a in A[s_]])) for s_ in A}
            bf = min(spread, key=spread.get); anchor = sum(A[bf], Vector()) / nK
            locks[bf] = [(1.0, anchor.copy()) for _ in range(nK)]
            sole = []
            for p_ in poses:
                fa = RW @ p_["foot_" + bf].translation; ba = RW @ p_["ball_" + bf].translation
                sole.append(min(fa.z - (RW @ bones["foot_" + bf].head_local).z, ba.z - (RW @ bones["ball_" + bf].head_local).z))
            ball_m = sum((RW @ p_["ball_" + bf].translation for p_ in poses), Vector()) / nK
            trav = Y @ Vector((float(drift[0]), float(drift[1]), 0.0))
            trav = trav.normalized() if trav.length > 1e-6 else Vector((1, 0, 0))
            import json
            json.dump({"char": CH, "board_foot": bf, "ankle_world": list(RW @ anchor), "ball_world": list(ball_m),
                       "deck_top_z": float(np.mean(sole)), "travel_dir_world": list(trav)},
                      open(os.path.join(os.path.dirname(bpy.data.filepath), CH + "_skateboard.json"), "w"), indent=1)
            print("SKATE board foot", bf, "deck_top", round(float(np.mean(sole)), 3), "travel", [round(x, 2) for x in trav])
        else:
            for s_ in ("l", "r"):
                z = np.array([Wz(a) for a in A[s_]]); zmin = z.min()
                sp = []
                for f in range(nK):
                    d = (A[s_][(f + 1) % nK] - A[s_][f - 1]) / 2 + vel
                    sp.append(d.length)
                if os.environ.get("LOCKDEBUG"): print("DBG", name, s_, [round(float(v), 3) for v in z - zmin], [round(v, 4) for v in sp])
                con = [(z[f] < zmin + ZTOL) and (sp[f] < VTOL) for f in range(nK)]
                segs = []; f = 0
                while f < nK:
                    if con[f]:
                        g = f
                        while g + 1 < nK and con[g + 1]: g += 1
                        segs.append([f, g]); f = g + 1
                    else: f += 1
                # loops: a contact running off the end continues at frame 0
                if mode == "cycle" and len(segs) > 1 and segs[0][0] == 0 and segs[-1][1] == nK - 1:
                    first = segs.pop(0); segs[-1][1] = nK - 1 + first[1] + 1
                segs = [sg for sg in segs if sg[1] - sg[0] >= (1 if name in RUNNY else 2)]
                L = [(0.0, None)] * nK
                for (a_, b_) in segs:
                    ts = list(range(a_, b_ + 1))
                    anchor = sum((A[s_][t % nK] + vel * t for t in ts), Vector()) / len(ts)
                    rz = RWi @ (RW @ bones["foot_" + s_].head_local)   # planted ankle at its rest height (flat foot on the floor)
                    za = [A[s_][t % nK].z for t in ts]
                    anchor.z = min(anchor.z, max(min(za), rz.z)) if mode == "cycle" else anchor.z
                    for t in range(a_ - 3, b_ + 4):
                        f = t % nK
                        if mode != "cycle" and (t < 0 or t >= nK): continue
                        w = 1.0 if a_ <= t <= b_ else max(0.0, 1 - (a_ - t if t < a_ else t - b_) / 4)
                        if w > L[f][0]: L[f] = (w, anchor - vel * t)
                locks[s_] = L
                print("LOCK", name, s_, "segments", segs)
        for f in range(nK):
            for s_, L in locks.items():
                w, T = L[f]
                if T is None or w <= 0: continue
                p_ = fk(out[f]); a = p_["foot_" + s_].translation
                solve_leg(out[f], p_, s_, a.lerp(T, w))
    # ---- write the action ----
    rig.animation_data_create()
    act = bpy.data.actions.new(CH + "_" + name); act.use_fake_user = True
    rig.animation_data.action = act
    for pb in rig.pose.bones: pb.rotation_mode = "QUATERNION"
    for fi, basis in enumerate(out):
        for n_, m4 in basis.items():
            if n_ not in MAP and not (rootT is not None and n_ == "Root"): continue
            pb = rig.pose.bones[n_]; pb.rotation_quaternion = m4.to_quaternion()
            pb.keyframe_insert("rotation_quaternion", frame=fi + 1, group=n_)
            if n_ in ("pelvis", "Root"):
                pb.location = m4.translation; pb.keyframe_insert("location", frame=fi + 1, group=n_)
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    tr = rig.animation_data.nla_tracks.new(); tr.name = act.name
    st = tr.strips.new(act.name, 1, act); tr.mute = True
    rig.animation_data.action = None
    bpy.data.objects.remove(src); bpy.data.actions.remove(act0)
    print("ANIM", name, "frames", len(out), "scale", round(scale, 4), "yaw", round(math.degrees(yaw), 1), "src window", win[0], win[-1])
for c in CLIPS:
    if ONLY and c[0] not in ONLY: continue
    if not ONLY and c[0].endswith("_ref"): continue
    old = bpy.data.actions.get(CH + "_" + c[0])
    if old:
        for t in list(rig.animation_data.nla_tracks):
            if t.name == old.name: rig.animation_data.nla_tracks.remove(t)
        bpy.data.actions.remove(old)
    bake_clip(*c)
    if MEASURE:
        a = bpy.data.actions.get(CH + "_" + c[0])
        for t in list(rig.animation_data.nla_tracks):
            if t.name == a.name: rig.animation_data.nla_tracks.remove(t)
        bpy.data.actions.remove(a)
if not MEASURE:
    if not ONLY or "poses" in ONLY:
        exec(open(os.path.join(os.path.dirname(bpy.data.filepath), "../../src/char3d/s19_pose_clips.py")).read())
    bpy.ops.wm.save_mainfile()
