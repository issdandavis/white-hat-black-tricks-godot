import json
import sys
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from llmplay.fakebridge import FakeBridgeServer, FakeTown  # noqa: E402
from llmplay.client import ChatResult  # noqa: E402
from llmplay.client import Totals  # noqa: E402


class ScriptedLLM:
    """Replays a list of raw reply strings (or callables(messages) -> str / Exception). Records every messages list."""

    def __init__(self, replies, loop_last=True):
        self.replies = list(replies)
        self.calls = []
        self.totals = Totals()
        self.loop_last = loop_last
        self.model = "scripted"

    def chat(self, messages):
        self.calls.append(messages)
        i = len(self.calls) - 1
        if i >= len(self.replies):
            if not self.loop_last:
                raise AssertionError("scripted LLM ran out of replies")
            i = len(self.replies) - 1
        r = self.replies[i]
        if callable(r):
            r = r(messages)
        if isinstance(r, Exception):
            raise r
        if isinstance(r, dict):
            r = json.dumps(r)
        self.totals.calls += 1
        self.totals.total_tokens += 10
        self.totals.prompt_tokens += 8
        self.totals.completion_tokens += 2
        return ChatResult(r, {"prompt": 8, "completion": 2, "total": 10}, 0.01, 1, "scripted", "stop")


def act(action, **args):
    return {"action": action, "args": args, "thought": "t", "observation_note": "", "bug_flag": None, "done": False}


@pytest.fixture
def town_server():
    made = []

    def make(**kw):
        port = kw.pop("port", 0)
        hang_s = kw.pop("hang_s", 5.0)
        town = kw.pop("town", None) or FakeTown(**kw)
        s = FakeBridgeServer(town, port, hang_s=hang_s).start()
        made.append(s)
        return s

    yield make
    for s in made:
        try:
            s.stop()
        except Exception:
            pass


@pytest.fixture
def scripted():
    return ScriptedLLM
