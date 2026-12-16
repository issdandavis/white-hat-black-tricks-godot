import os
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))

from lan_multiplayer.launcher import Session  # noqa: E402
from lan_multiplayer.registry import Registry  # noqa: E402

# Test port ranges stay clear of the real 7777/8765 ranges, so tests never collide with a live LAN session.
TEST_LAN = (27777, 27876)
TEST_AGENT = (28765, 28964)


@pytest.fixture
def reg(tmp_path):
    return Registry(str(tmp_path / "reg" / "registry.json"), lan_range=TEST_LAN, agent_range=TEST_AGENT)


@pytest.fixture
def sessions(reg, tmp_path):
    made = []

    def make(sid="t"):
        s = Session(sid, reg, str(tmp_path / "state"), out=lambda *a: None)
        made.append(s)
        return s
    yield make
    for s in made:
        s.down()


@pytest.fixture
def tool_env(tmp_path):
    env = dict(os.environ, PYTHONPATH=str(TOOL))
    return env
