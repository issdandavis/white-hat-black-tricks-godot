"""Real-world check: the Hollis* handoff package (if present) passes the harness. One seed / 3 days to keep run_all_tests quick."""
import pytest
from conftest import HOLLIS

from charharness.suite import run_suite

pytestmark = pytest.mark.skipif(not (HOLLIS / "character.json").is_file(), reason="hollis package not present")


def test_hollis_passes_harness():
    rep = run_suite(HOLLIS, game_root=HOLLIS.parents[3], seeds=[7], days=3, godot=False)
    assert rep.ok, [c.name + ": " + c.detail for c in rep.failed]
    assert rep.counts()["checks"] >= 60
