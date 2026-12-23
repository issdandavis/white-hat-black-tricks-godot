import json
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))

EXAMPLES = TOOL / "examples" / "whbt"


@pytest.fixture
def world():
    from agentic_npc import World
    return World.load()


@pytest.fixture
def mara_raw():
    return json.loads((EXAMPLES / "mara.json").read_text())


@pytest.fixture
def defs(world):
    from agentic_npc import load_definitions
    return load_definitions([EXAMPLES], world)


def minimal_def(**over):
    d = {
        "schema_version": "1.0", "id": "tester",
        "identity": {"display_name": "Tester*", "role": "test npc", "home": "home_a", "speed": 2.0},
        "personality": {"traits": {"openness": 0.5, "conscientiousness": 0.5, "extraversion": 0.5, "agreeableness": 0.5, "neuroticism": 0.5}},
        "needs": {"hunger": {"start": 0.5, "decay_per_hour": 0.1, "weight": 1.0}},
        "schedule": [], "relationships": [], "knowledge": [],
        "dialogue": {"style": {"voice": "plain"}, "lines": {"idle": ["Hm."]}},
        "actions": {"allowed": ["idle", "buy_food", "eat"]},
    }
    d.update(over)
    return d
