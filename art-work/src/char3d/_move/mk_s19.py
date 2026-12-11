s=open('s10_anim.py').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
i0=s.index('"""'); i1=s.index('"""',3)+3
s=s[:i0]+'''"""Dec 5 movement + animation pass: extra clips on the shared 55-bone rig (Jules, Mara, Theo), built with the s10_anim.py
retarget (CMU mocap, cgspeed BVH conversion, "no restrictions"; credit: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu)
plus a few keyframed poses (s19_pose_clips.py: Zeus raise, hand grips). Does NOT touch idle/idle_relaxed/walk/run/skate_push.
New modes:
  travel  one-shot with ROOT MOTION: the horizontal travel and the heading change go on the Root bone (pelvis stays relative),
          so Godot can use AnimationTree.root_motion_track = "<Skeleton3D>:Root" (or ignore it and let code move the body).
  window  as s10 (in place), opts: loop crossfade on/off, foot lock on/off.
Prints SPEED <clip> m/s, stride m, cycle s for loops (the speed the game must move the body at for zero foot sliding).
usage: blender -b <char>_build.blend --python s19_anim_extra.py [-- clip names]   (saves the blend; back it up first)
       MEASURE=1 ... -- walk_ref run_ref    bakes the reference clips, prints SPEED, deletes them, does not save."""'''+s[i1:]
rep('''CLIPS = [  # name, file, mode, extra
    ("idle", "137_28.bvh", "window", (19.0, 23.0, True)),  # a calm 4 s of standing and waiting (hands on hips)
    ("idle_relaxed", "40_10.bvh", "window", (1.0, 6.0, True)),  # "wait for bus": hands at the sides, small weight shifts
    ("walk", "82_11.bvh", "cycle", 1),
    ("run", "09_01.bvh", "cycle", 1),
    ("skate_push", "134_10.bvh", "window", (0.75, 2.15, True)),  # one push: foot down, shove, back on the board; in place
]''','''L_ = {"loop": True, "lock": True}; ONE = {"loop": False, "lock": True}
CLIPS = [  # name, file, mode, extra, opts
    # loops, in place (the game moves the body at the printed SPEED)
    ("walk_brisk", "82_12.bvh", "cycle", 1, {}),           # same actor as walk (82_11): "happy or fast walk"
    ("jog", "35_17.bvh", "cycle", 1, {}),
    ("sprint", "141_02.bvh", "cycle", 1, {"lo": 0}),
    # starts / stops / turns, root motion on the Root bone
    ("walk_start", "82_08.bvh", "travel", (8.3, 10.6), {}),  # stand still -> casual walk
    ("walk_stop", "16_33.bvh", "travel", (1.0, 2.37), {}),   # slow walk -> stop
    ("run_stop", "127_05.bvh", "travel", (0.25, 3.0), {}),   # run -> quick stop (skid)
    ("turn_l90", "69_16.bvh", "travel", (1.55, 3.45), {}),   # turn in place, left
    ("turn_r90", "69_18.bvh", "travel", (1.0, 2.75), {}),    # turn in place, right
    ("pivot_180", "69_18.bvh", "travel", (1.0, 4.2), {}),    # turn in place, half turn (right)
    ("vault", "127_25.bvh", "travel", (0.15, 1.9), {}),      # run, jump over an obstacle, land running
    # in place one-shots / gestures
    ("jump", "16_05.bvh", "window", (0.7, 2.4), ONE),        # crouch, take off, land (the game owns the height)
    ("fidget_yawn", "56_07.bvh", "window", (2.4, 7.0), L_),  # big yawn and two-arm stretch (comedy beat)
    ("laugh", "13_14.bvh", "window", (9.0, 13.0), L_),       # big laugh, arms up
    ("talk_explain", "18_08.bvh", "window", (10.0, 14.0), L_),  # explaining with both hands
    ("talk_angry", "18_10.bvh", "window", (9.3, 12.4), L_),  # quarrel: angry hand gestures
    # measurement only (the shipped walk/run), see MEASURE
    ("walk_ref", "82_11.bvh", "cycle", 1, {}),
    ("run_ref", "09_01.bvh", "cycle", 1, {}),
]
MEASURE = bool(os.environ.get("MEASURE"))
RUNNY = ("run", "jog", "sprint", "run_ref")''')
rep('def bake_clip(name, fname, mode, extra):','def bake_clip(name, fname, mode, extra, opts=None):\n    opts = opts or {}')
rep('''        lo = len(S) // 5''','''        lo = opts.get("lo", len(S) // 5)''')
rep('''    yaw = float(np.mean(yaws[win])); Y = Matrix.Rotation(-yaw, 3, "Z")''','''    yaw = float(np.mean(yaws[win])) if mode != "travel" else float(np.mean(yaws[win[0]:win[0] + 4])); Y = Matrix.Rotation(-yaw, 3, "Z")''')
rep('''        if mode != "cycle":
            dp = Vector(P[i] - P[win[0]]); dp.z = 0; dp = Vector((0, 0, 0)) * 0 + Vector((dp.x * 0, dp.y * 0, 0))''','''        if mode == "travel":
            dp = Vector(P[i] - P[win[0]]); dp.z = 0
        elif mode != "cycle":
            dp = Vector(P[i] - P[win[0]]); dp.z = 0; dp = Vector((0, 0, 0)) * 0 + Vector((dp.x * 0, dp.y * 0, 0))''')
rep('''    # ---- convert to local bone basis ----
    out = []
    for rots, ppos in keys:''','''    # ---- root motion (travel): smoothed pelvis ground track + heading on the Root bone ----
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
        print("TRAVEL", CH, name, "net m", round(float(np.linalg.norm(xy_s[-1])), 3), "turn deg", round(math.degrees(float(hs_s[-1])), 1),
              "secs", round((nK0 - 1) / FPS, 2), "start speed", round(float(np.linalg.norm(xy[8] - xy[0])) * FPS / 8, 2),
              "end speed m/s", round(float(np.linalg.norm(xy[-1] - xy[-9])) * FPS / 8, 2))
    # ---- convert to local bone basis ----
    out = []
    for ki, (rots, ppos) in enumerate(keys):''')
rep('''            else:
                bm = Matrix.Identity(4)
            basis[n_] = bm; pose[n_] = base @ bm''','''            elif rootT is not None and n_ == "Root":
                bm = rest["Root"].inverted() @ RWi @ rootT[ki] @ RW @ rest["Root"]
            else:
                bm = Matrix.Identity(4)
            basis[n_] = bm; pose[n_] = base @ bm''')
rep('''    if mode in ("cycle", "window"):
        nK = len(out); fade''','''    if opts.get("loop", mode in ("cycle", "window")):
        nK = len(out); fade''')
rep('''    if mode == "cycle" or name == "skate_push" or name.startswith("idle"):''','''    if mode == "cycle" or name == "skate_push" or name.startswith("idle") or opts.get("lock"):''')
rep('''if name == "run" else (0.015''','''if name in RUNNY else (0.015''')
rep('''(1 if name == "run" else 2)''','''(1 if name in RUNNY else 2)''')
rep('''            dW = Y @ (Vector(drift) * scale); vel_w = dW / max(1, len(win) - 1)''','''            dW = Y @ (Vector(drift) * scale); vel_w = dW / max(1, len(win) - 1)
            cyc = (len(win) - 1) / FPS
            print("SPEED", CH, name, "m/s", round(dW.length / cyc, 3), "stride(2 steps) m", round(dW.length, 3), "cycle s", round(cyc, 3),
                  "cadence steps/min", round(120 / cyc, 1))''')
rep('''            if n_ not in MAP: continue''','''            if n_ not in MAP and not (rootT is not None and n_ == "Root"): continue''')
rep('''            if n_ == "pelvis":
                pb.location''','''            if n_ in ("pelvis", "Root"):
                pb.location''')
rep('''for c in CLIPS:
    if ONLY and c[0] not in ONLY: continue''','''for c in CLIPS:
    if ONLY and c[0] not in ONLY: continue
    if not ONLY and c[0].endswith("_ref"): continue''')
rep('''    bake_clip(*c)
bpy.ops.wm.save_mainfile()''','''    bake_clip(*c)
    if MEASURE:
        a = bpy.data.actions.get(CH + "_" + c[0])
        for t in list(rig.animation_data.nla_tracks):
            if t.name == a.name: rig.animation_data.nla_tracks.remove(t)
        bpy.data.actions.remove(a)
if not MEASURE:
    if not ONLY or "poses" in ONLY:
        exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "s19_pose_clips.py")).read())
    bpy.ops.wm.save_mainfile()''')
open('s19_anim_extra.py','w').write(s)
print("ok")
