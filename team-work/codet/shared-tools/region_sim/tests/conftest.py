import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from region_sim.sim import Region  # noqa: E402

_cache = {}


def small_region(seed=3, size=64, days=4, satellites=4, policy=None):
    key = (seed, size, days, satellites)
    if policy is None and key in _cache:
        return _cache[key]
    R = Region(seed=seed, size=size, days=days, satellites=satellites, policy=policy).run()
    if policy is None:
        _cache[key] = R
    return R


@pytest.fixture(scope="session")
def region():
    return small_region()


@pytest.fixture
def launcher():
    return os.path.join(ROOT, "region-sim")
