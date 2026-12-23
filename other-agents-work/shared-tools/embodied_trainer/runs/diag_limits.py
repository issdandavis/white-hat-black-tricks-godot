import sys, json, numpy as np
sys.path.insert(0, "/workspace/shared-tools/embodied_trainer")
import protocol
pols = sys.argv[1:]
with protocol.GodotArena(n=16) as env:
    lo, hi = np.array(env.info["lo"]), np.array(env.info["hi"]); names = env.info["dof_names"]
    for p in pols:
        pj = json.load(open(p))
        obs, ex = env.reset(pj["pose"], list(range(1000, 1016)), 0.03)
        env.set_policy(pj, True)
        cnt = np.zeros(18); worst = np.zeros(18); n = 0
        for k in range(16):
            obs, ex = env.run(30)
            q = obs[:, :18]
            v = np.maximum(lo - q, q - hi)
            cnt += (v > 0.2).sum(0); worst = np.maximum(worst, v.max(0)); n += 16
        env.set_policy(None, False)
        print(p, "joint-sample rate >0.2rad: %.4f" % (cnt.sum() / (n * 18)))
        for i in np.argsort(-cnt)[:5]:
            print("   ", names[i], "rate %.3f worst %.2f range [%.2f, %.2f]" % (cnt[i] / n, worst[i], lo[i], hi[i]))
