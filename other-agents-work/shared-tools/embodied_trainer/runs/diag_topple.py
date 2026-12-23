import sys, numpy as np
sys.path.insert(0, "/workspace/shared-tools/embodied_trainer")
import protocol
with protocol.GodotArena(n=1) as env:
    info = env.info; names = info["extra_names"]; on = info.get("obs_names") or []
    env.call({"cmd": "configure", "props": {"drive": "motor"}})
    lo, hi = np.array(info["lo"]), np.array(info["hi"]); m = np.minimum(0.05, 0.25 * (hi - lo))
    a = np.clip(2 * (0 - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)
    obs, ex = env.reset("stand", [1], 0.0)
    dn = info["dof_names"]
    for k in range(45):
        obs, ex = env.step(a[None])
        if k % 5 == 0:
            q = obs[0, :18]
            big = sorted(range(18), key=lambda i: -abs(q[i]))[:3]
            print("t %.2f com_z %.3f com_y %.3f up_z %.3f cfoot %.0f %.0f" % ((k + 1) / 30, ex[0, names.index("com_z")], ex[0, names.index("com_y")], obs[0, 38], obs[0, 49], obs[0, 50]),
                  [(dn[i], round(float(q[i]), 3)) for i in big])
