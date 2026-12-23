import json

import numpy as np
import pytest

from es import Adam, OpenAIES, centered_ranks


def test_centered_ranks():
    r = centered_ranks(np.array([10.0, -5.0, 3.0]))
    assert np.allclose(r, [0.5, -0.5, 0.0])
    assert np.allclose(centered_ranks(np.array([1.0, 1.0])), [-0.5, 0.5])


def test_adam_moves_uphill():
    a = Adam(3, lr=0.1)
    step = a.step(np.array([1.0, -2.0, 0.0]))
    assert step[0] > 0 and step[1] < 0 and step[2] == 0


def test_es_maximises_a_quadratic():
    target = np.array([1.0, -2.0, 0.5, 3.0])
    es = OpenAIES(np.zeros(4), pairs=16, sigma=0.1, lr=0.1, weight_decay=0.0, seed=0)
    for _ in range(300):
        c = es.ask()
        es.tell(-((c - target) ** 2).sum(1))
    assert np.abs(es.theta - target).max() < 0.15


def test_es_is_seeded_and_resumable():
    def run(n, es=None):
        es = es or OpenAIES(np.ones(5), pairs=4, sigma=0.05, lr=0.05, seed=42)
        for _ in range(n):
            c = es.ask()
            es.tell(-(c ** 2).sum(1))
        return es
    a = run(20)
    b = run(10)
    state = json.loads(json.dumps({k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in b.state().items()}))
    c = OpenAIES(np.zeros(5), pairs=4, seed=0)
    c.load_state(state)
    run(10, c)
    assert np.allclose(a.theta, c.theta) and c.gen == 20


def test_tell_checks_sizes():
    es = OpenAIES(np.zeros(3), pairs=2)
    with pytest.raises(ValueError):
        es.tell(np.zeros(4))
    es.ask()
    with pytest.raises(ValueError):
        es.tell(np.zeros(3))
