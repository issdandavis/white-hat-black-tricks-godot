# Still-stand survival test (Dec 17): 16 seeds hold the stand pose; optional push; prints survival times.
# usage: python3 runs/diag_stand2.py '[{cfg}, ...]' SECONDS [PUSH_NS] [PUSH_AT_S]
import sys, json, numpy as np
sys.path.insert(0, "/workspace/shared-tools/embodied_trainer")
import protocol
configs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [{}]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 30
push = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
push_at = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
N = 16
with protocol.GodotArena(n=N) as env:
    info = env.info; names = info["extra_names"]
    lo, hi = np.array(info["lo"]), np.array(info["hi"])
    for cfg in configs:
        if cfg:
            env.call({"cmd": "configure", "props": cfg})
        q = np.array(info["poses"]["stand"]); m = np.minimum(0.05, 0.25 * (hi - lo))
        a = np.clip(2 * (q - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)
        obs, ex = env.reset("stand", list(range(100, 100 + N)), 0.02)
        hz = 30.0
        alive_t = np.full(N, secs)
        up = np.ones(N, bool)
        rng = np.random.default_rng(5)
        for k in range(int(secs * hz)):
            if push > 0 and abs(k / hz - push_at) < 0.5 / hz:
                ang = rng.uniform(0, 2 * np.pi)
                env.call({"cmd": "push", "impulse": [push * np.cos(ang), 0.0, push * np.sin(ang)], "part": 1})
            obs, ex = env.step(np.tile(a, (N, 1)))
            head = ex[:, names.index("head_y")]
            newly = up & (head < 1.0)
            alive_t[newly] = k / hz
            up &= ~newly
        print(json.dumps({"cfg": cfg, "push_Ns": push, "secs": secs, "standing": int(up.sum()), "of": N,
                          "median_s": float(np.median(alive_t)), "min_s": float(alive_t.min())}), flush=True)
