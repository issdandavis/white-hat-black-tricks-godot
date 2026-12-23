"""Protocol parity: run the playtester against character_harness's SimAgentBridge over real TCP (skipped if the tool is missing)."""
import sys
from pathlib import Path

import pytest

HARNESS = Path(__file__).resolve().parents[2] / "character_harness"
SAMPLE = HARNESS / "examples" / "sample_char"
if not SAMPLE.is_dir():
    pytest.skip("character_harness sample package not present", allow_module_level=True)
sys.path.insert(0, str(HARNESS))
try:
    from charharness import build_context, load_package
    from charharness.bridge import SimAgentBridge, serve_tcp
except Exception as e:      # noqa: BLE001
    pytest.skip(f"charharness not importable: {e}", allow_module_level=True)

from llmplay.bridge import BridgeClient
from llmplay.loop import Config, PlaytestRun
from llmplay.mock import MockClient
from llmplay.prompts import load_goal


def test_playtest_against_sim_agent_bridge():
    ctx = build_context(load_package(SAMPLE))
    srv, port = serve_tcp(SimAgentBridge(ctx, seed=3), 0)
    try:
        b = BridgeClient("127.0.0.1", port, connect_timeout=3, call_timeout=10).connect()
        rep = PlaytestRun(b, MockClient("explore", seed=3), load_goal("explore_room"), Config(max_steps=12), None, {"target": "SimAgentBridge"}).run()
        b.close()
    finally:
        srv.shutdown()
    assert rep["verdict"] == "pass", rep["failures"]
    assert rep["bridge"]["hello"]["protocol"] == "wbt-agent/1" and rep["run"]["steps_taken"] >= 3
    assert rep["coverage"]["n_places"] >= 1
