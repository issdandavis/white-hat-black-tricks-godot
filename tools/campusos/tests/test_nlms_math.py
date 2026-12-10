"""Exact-arithmetic property tests for the CampusOS NLMS learner.

Theorem (one NLMS step). Let e = y - w.x before the step and
e+ = y - w+.x after it, with w+ = w + mu*e*x/(eps + |x|^2).
Then w+.x = w.x + mu*e*r with r = |x|^2/(eps + |x|^2), so
    e+ = (1 - mu*r) * e.
For 0 < mu < 2, eps > 0 and x != 0 we have 0 < mu*r < 2, hence |1 - mu*r| < 1
and the error on the example just learned strictly shrinks.

Rounding. update() rounds every weight with limit_denominator(N). The closest
fraction with denominator <= N is never farther than the nearest k/N, so each
weight moves by at most 1/(2N), and w+.x moves by at most sum|x_i|/(2N). So
    |e+| <= |1 - mu*r| * |e| + sum|x_i|/(2N)   (checked exactly, no floats).
"""
import json
import random
from fractions import Fraction

from campusos import defender
from campusos.defender import NLMS, MAX_DENOMINATOR


def _random_case(rng):
    dim = rng.randint(1, 8)
    mu = Fraction(rng.randint(1, 199), 100)          # 0 < mu < 2
    eps = Fraction(rng.randint(1, 100), 10)          # eps > 0
    m = NLMS(dim, mu=mu, eps=eps)
    for _ in range(rng.randint(0, 20)):              # random reachable state
        m.update(tuple(rng.randint(-5, 5) for _ in range(dim)), rng.randint(0, 1))
    x = tuple(rng.randint(-5, 5) for _ in range(dim))
    return m, x, rng.randint(0, 1)


def test_limit_denominator_moves_a_value_at_most_half_over_n():
    rng = random.Random(1)
    n = MAX_DENOMINATOR
    for _ in range(2000):
        a = Fraction(rng.randint(-10**30, 10**30), rng.randint(1, 10**30))
        assert abs(a - a.limit_denominator(n)) <= Fraction(1, 2 * n)


def test_posterior_error_is_exactly_one_minus_mu_r_times_prior(monkeypatch):
    # Turn rounding off (a bound no denominator here can reach) to test the identity exactly.
    monkeypatch.setattr(defender, "MAX_DENOMINATOR", 10 ** 400)
    rng = random.Random(2)
    for _ in range(300):
        dim = rng.randint(1, 6)
        mu, eps = Fraction(rng.randint(1, 199), 100), Fraction(rng.randint(1, 100), 10)
        m = NLMS(dim, mu=mu, eps=eps)
        for _ in range(rng.randint(0, 5)):
            m.update(tuple(rng.randint(-5, 5) for _ in range(dim)), rng.randint(0, 1))
        x, y = tuple(rng.randint(-5, 5) for _ in range(dim)), rng.randint(0, 1)
        e = y - m.predict(x)
        norm2 = sum(Fraction(v * v) for v in x)
        r = norm2 / (eps + norm2)
        m.update(x, y)
        assert y - m.predict(x) == (1 - mu * r) * e


def test_posterior_error_contracts_with_rounding_bound():
    rng = random.Random(3)
    n = MAX_DENOMINATOR
    strict = 0
    for _ in range(2000):
        m, x, y = _random_case(rng)
        e = y - m.predict(x)
        norm2 = sum(Fraction(v * v) for v in x)
        r = norm2 / (m.eps + norm2)
        m.update(x, y)
        e_post = y - m.predict(x)
        bound = abs(1 - m.mu * r) * abs(e) + Fraction(sum(abs(v) for v in x), 2 * n)
        assert abs(e_post) <= bound
        if norm2 and e and abs(e_post) < abs(e):
            strict += 1
    assert strict > 1500   # the strict shrink is the common case, not a fluke


def test_snapshot_round_trip_then_update_matches_never_saving():
    rng = random.Random(4)
    for _ in range(200):
        m, x, y = _random_case(rng)
        clone = NLMS.from_dict(json.loads(json.dumps(m.to_dict())))
        assert clone.w == m.w and clone.mu == m.mu and clone.eps == m.eps
        m.update(x, y)
        clone.update(x, y)
        assert clone.w == m.w


def test_weights_stay_bounded_over_a_long_save():
    rng = random.Random(5)
    m = NLMS(8)
    for _ in range(5000):
        m.update(tuple(rng.randint(0, 5) for _ in range(8)), rng.randint(0, 1))
    assert all(w.denominator <= MAX_DENOMINATOR for w in m.w)
