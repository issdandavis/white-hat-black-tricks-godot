# Still-body test: hold the stand / quadruped pose for N seconds under several drive configs (Dec 17, Jolt retune)
import sys, json, numpy as np
sys.path.insert(0, "/workspace/shared-tools/embodied_trainer")
import protocol
configs = json.loads(sys.argv[1]) if len(sys.argv) > 1 else [{}]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 12
with protocol.GodotArena(n=4) as env:
    info = env.info; names = info["extra_names"]
    lo, hi = np.array(info["lo"]), np.array(info["hi"])
    print("engine", info["engine"])
    for cfg in configs:
        if cfg:
            print("configure", env.call({"cmd": "configure", "props": cfg}).get("ok"))
        for pose in ("stand", "quadruped"):
            q = np.array(info["poses"][pose]); m = np.minimum(0.05, 0.25 * (hi - lo))
            a = np.clip(2 * (q - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)
            obs, ex = env.reset(pose, [1, 2, 3, 4], 0.02)
            heads = []
            for k in range(int(secs * 30)):
                obs, ex = env.step(np.tile(a, (4, 1)))
                if k % 60 == 59:
                    heads.append(round(float(ex[:, names.index("head_y")].min()), 2))
            err = np.abs(obs[:, :18] - q).max()
            print(cfg, pose, "min head every 2 s:", heads, "max |q-target| %.2f" % err,
                  "chest_up %.2f" % float(ex[:, names.index("chest_up")].max()))
