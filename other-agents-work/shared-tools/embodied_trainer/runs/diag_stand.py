# quick diagnostic: how long does a zero/hold-pose body stay up from "stand"?
import sys, numpy as np
sys.path.insert(0, "/workspace/shared-tools/embodied_trainer")
import protocol
with protocol.GodotArena(n=4) as env:
    info = env.info
    names = info["extra_names"]
    lo, hi = np.array(info["lo"]), np.array(info["hi"])
    q = np.array(info["poses"]["stand"])
    m = np.minimum(0.05, 0.25 * (hi - lo)); a_pose = np.clip(2 * (q - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)
    print("stand pose q", np.round(q, 2).tolist())
    for label, cfg in [("hold", {}), ("hold_ankle_strong", None)]:
        if cfg is None:
            break
        obs, ex = env.reset("stand", [1, 2, 3, 4], 0.0)
        t = []
        for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 90):
            obs, ex = env.step(np.tile(a_pose, (4, 1)))
            if k % 30 == 0:
                t.append((round(k / 30, 2), round(float(ex[0, names.index("head_y")]), 2), round(float(ex[0, names.index("com_z")]), 3),
                          round(float(ex[0, names.index("pelvis_y")]), 2), round(float(ex[0, names.index("max_limit_violation")]), 2)))
        print(label, t)
        print("knees q", np.round(obs[0, 14:16], 2), "ankles", np.round(obs[0, 16:18], 2), "hips", np.round(obs[0, 10:14], 2))
