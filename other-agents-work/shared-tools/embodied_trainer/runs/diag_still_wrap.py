# Wrap-up still-stand measurement (MIT): 16 seeds hold the stand pose 30 s; prints standing counts at 10 s and 30 s.
# usage: EMBodied_ENGINE="Jolt Physics" python3 runs/diag_still_wrap.py PUSH_NS
import sys, json, numpy as np
sys.path.insert(0, "/workspace/shared-tools/embodied_trainer")
import protocol
push = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
N, secs = 16, 30.0
configs = [
    {"name": "old Jolt defaults (servo 12, no web)", "servo_gain": 12.0, "tendons_enabled": False},
    {"name": "new defaults: web on (servo 3, tone 2)", "servo_gain": 3.0, "tendons_enabled": True, "tendon_tone": 2.0},
    {"name": "new defaults: web off (servo 3)", "servo_gain": 3.0, "tendons_enabled": False},
]
out = []
with protocol.GodotArena(n=N) as env:
    info = env.info; names = info["extra_names"]
    lo, hi = np.array(info["lo"]), np.array(info["hi"])
    for cfg in configs:
        env.call({"cmd": "configure", "props": {k: v for k, v in cfg.items() if k != "name"}})
        q = np.array(info["poses"]["stand"]); m = np.minimum(0.05, 0.25 * (hi - lo))
        a = np.clip(2 * (q - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)
        obs, ex = env.reset("stand", list(range(100, 100 + N)), 0.02)
        hz = 30.0
        alive_t = np.full(N, secs); up = np.ones(N, bool)
        rng = np.random.default_rng(5)
        for k in range(int(secs * hz)):
            if push > 0 and abs(k / hz - 3.0) < 0.5 / hz:
                ang = rng.uniform(0, 2 * np.pi)
                env.call({"cmd": "push", "impulse": [push * np.cos(ang), 0.0, push * np.sin(ang)], "part": 1})
            obs, ex = env.step(np.tile(a, (N, 1)))
            head = ex[:, names.index("head_y")]
            newly = up & (head < 1.0)
            alive_t[newly] = k / hz; up &= ~newly
        r = {"cfg": cfg["name"], "push_Ns": push, "standing_at_10s": int((alive_t >= 10.0).sum()),
             "standing_at_30s": int(up.sum()), "of": N, "median_s": float(np.median(alive_t)), "min_s": float(alive_t.min())}
        out.append(r); print(json.dumps(r), flush=True)
json.dump(out, open("runs/still_wrap_push%g.json" % push, "w"), indent=1)
