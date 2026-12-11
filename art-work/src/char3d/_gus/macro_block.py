macro.update({"gender": 1.0, "age": 0.80, "muscle": 0.42, "weight": 0.88, "proportions": 0.45, "height": 0.45})
macro["race"] = {"african": 0.07, "caucasian": 0.88, "asian": 0.05}
h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
TD = LocationService.get_mpfb_data("targets")
for t, w in (("stomach/stomach-pregnant-incr", 1.00), ("torso/measure-waist-circ-incr", 0.25), ("neck/neck-double-incr", 0.35),
             ("head/head-square", 0.15), ("head/head-oval", 0.15), ("chin/chin-width-incr", 0.30), ("chin/chin-bones-incr", 0.20),
             ("nose/nose-scale-vert-incr", 0.10), ("nose/nose-hump-incr", 0.45), ("nose/nose-volume-incr", 0.30), ("mouth/mouth-trans-down", 0.25),
             ("nose/nose-flaring-incr", 0.20), ("eyes/l-eye-bag-incr", 0.55), ("eyes/r-eye-bag-incr", 0.55),
             ("eyes/l-eye-eyefold-angle-down", 0.30), ("eyes/r-eye-eyefold-angle-down", 0.30), ("eyebrows/eyebrows-trans-down", 0.20),
             ("eyebrows/eyebrows-trans-forward", 0.25), ("mouth/mouth-laugh-lines-in", 0.60), ("mouth/mouth-angles-down", 0.15),
             ("mouth/mouth-upperlip-volume-decr", 0.30), ("ears/l-ear-scale-incr", 0.25), ("ears/r-ear-scale-incr", 0.25),
             ("ears/l-ear-lobe-incr", 0.40), ("ears/r-ear-lobe-incr", 0.40), ("cheek/l-cheek-volume-incr", 0.25), ("cheek/r-cheek-volume-incr", 0.25),
             ("torso/torso-muscle-pectoral-decr", 0.20)):
    p = os.path.join(TD, t + ".target.gz")
    if os.path.exists(p):
        TargetService.load_target(h, p, weight=w)
    else:
        print("MISSING TARGET", t)
