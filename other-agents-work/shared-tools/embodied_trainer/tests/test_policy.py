import json
import math

import numpy as np
import pytest

from policy import FORMAT, CpgMlpPolicy, RunningNorm, load_policy


def make(seed=0, hidden=(8,)):
    p = CpgMlpPolicy(6, 3, hidden)
    rng = np.random.default_rng(seed)
    th = p.init_theta(rng, offset=np.array([0.1, -0.2, 0.3]))
    th += rng.normal(0, 0.3, th.size)        # non-trivial weights everywhere
    return p, th


def reference_act(d, obs, t):
    """Independent scalar re-implementation of the JSON format (what body_policy.gd does)."""
    w = 2 * math.pi * d["cpg"]["freq_hz"] * t
    x = [max(-d["obs_clip"], min(d["obs_clip"], (o - m) / s)) for o, m, s in zip(obs, d["obs_mean"], d["obs_std"])]
    if d["phase_inputs"]:
        x += [math.sin(w), math.cos(w)]
    for L in d["layers"]:
        y = [b + sum(wi * xi for wi, xi in zip(row, x)) for row, b in zip(L["W"], L["b"])]
        x = [math.tanh(v) for v in y] if L["act"] == "tanh" else y
    c = d["cpg"]
    return [math.tanh(o + a * math.sin(w + ph) + m) for o, a, ph, m in zip(c["offset"], c["amp"], c["phase"], x)]


def test_param_count_and_shapes():
    p, th = make()
    assert th.size == p.n_params == (8 * 8 + 8) + (3 * 8 + 3) + 3 * 3 + 1
    a = p.act(th, np.zeros((5, 6)), 0.3, np.zeros(6), np.ones(6))
    assert a.shape == (5, 3) and np.all(np.abs(a) <= 1)


def test_batched_thetas_match_single():
    p, th = make()
    rng = np.random.default_rng(3)
    thetas = th + rng.normal(0, 0.1, (4, th.size))
    obs = rng.normal(0, 1, (4, 6))
    batch = p.act(thetas, obs, np.array([0.0, 0.1, 0.2, 0.3]), np.zeros(6), np.ones(6))
    for i in range(4):
        single = p.act(thetas[i], obs[i:i + 1], 0.1 * i, np.zeros(6), np.ones(6))
        assert np.allclose(batch[i], single[0], atol=1e-12)


def test_json_round_trip_and_reference(tmp_path):
    p, th = make()
    mean, std = np.arange(6) * 0.1, np.linspace(0.5, 2.0, 6)
    d = p.to_json(th, mean, std, name="x", stage="crawl", pose="quadruped")
    assert d["format"] == FORMAT and d["pose"] == "quadruped"
    path = tmp_path / "p.json"
    path.write_text(json.dumps(d))
    p2, th2, m2, s2 = load_policy(str(path))
    assert np.array_equal(th2, th)
    rng = np.random.default_rng(1)
    for _ in range(5):
        obs = rng.normal(0, 3, 6)
        t = rng.uniform(0, 5)
        ours = p2.act(th2, obs[None], t, m2, s2)[0]
        ref = reference_act(json.loads(path.read_text()), obs.tolist(), t)
        assert np.allclose(ours, ref, atol=1e-12)


def test_obs_clip_applies():
    p, th = make()
    a1 = p.act(th, np.full((1, 6), 1e6), 0.0, np.zeros(6), np.ones(6))
    a2 = p.act(th, np.full((1, 6), 5.0), 0.0, np.zeros(6), np.ones(6))
    assert np.allclose(a1, a2)


def test_initial_policy_holds_pose_offsets():
    p = CpgMlpPolicy(6, 3, (8,))
    th = p.init_theta(np.random.default_rng(0), offset=np.array([0.5, -0.5, 0.0]), amp=0.0)
    a = p.act(th, np.random.default_rng(0).normal(size=(2, 6)), 1.7, np.zeros(6), np.ones(6))
    assert np.allclose(a, [[0.5, -0.5, 0.0]] * 2, atol=1e-9)    # zero last layer + zero amp = the pose


def test_from_json_rejects_bad_input():
    p, th = make()
    d = p.to_json(th, np.zeros(6), np.ones(6))
    with pytest.raises(ValueError):
        CpgMlpPolicy.from_json(dict(d, format="other"))
    with pytest.raises(ValueError):
        CpgMlpPolicy.from_json(dict(d, theta=d["theta"][:-1]))


def test_running_norm_matches_numpy():
    rng = np.random.default_rng(0)
    data = rng.normal(3.0, 2.0, (1000, 4))
    rn = RunningNorm(4, std_floor=1e-9)
    for chunk in np.array_split(data, 7):
        rn.update(chunk)
    assert np.allclose(rn.mean, data.mean(0)) and np.allclose(rn.std, data.std(0))
    rn2 = RunningNorm.from_state(json.loads(json.dumps(rn.state())))
    assert np.allclose(rn2.std, rn.std)
    assert np.all(RunningNorm(3).std == 1.0)
