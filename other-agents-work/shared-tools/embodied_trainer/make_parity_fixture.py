#!/usr/bin/env python3
"""Write the GDScript-vs-Python policy parity fixture used by tools/embodied_body_godot/tests (MIT, original).
A random (seeded) full-size policy, random observations and times, and the numpy outputs to 1e-9."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from policy import CpgMlpPolicy  # noqa: E402

OUT = "/workspace/college-hacker-game/tools/embodied_body_godot/tests/fixtures/policy_parity.json"


def main(path=OUT, obs_dim=58, act_dim=18, hidden=32, seed=1234):
    rng = np.random.default_rng(seed)
    p = CpgMlpPolicy(obs_dim, act_dim, (hidden,))
    th = p.init_theta(rng, offset=rng.uniform(-0.5, 0.5, act_dim))
    th += rng.normal(0, 0.2, th.size)
    mean, std = rng.normal(0, 1, obs_dim), rng.uniform(0.2, 3.0, obs_dim)
    pj = p.to_json(th, mean, std, name="parity_fixture", stage="test", pose="quadruped")
    cases = []
    for i in range(6):
        obs = rng.normal(0, 4, obs_dim).astype(np.float32).astype(np.float64)   # GDScript obs arrays are float32
        t = float(rng.uniform(0, 8))
        a = p.act(th, obs[None], t, mean, std)[0]
        cases.append({"obs": obs.tolist(), "t": t, "expected": a.tolist()})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump({"policy": pj, "cases": cases}, f)
    return path


if __name__ == "__main__":
    print(main(*sys.argv[1:2]))
