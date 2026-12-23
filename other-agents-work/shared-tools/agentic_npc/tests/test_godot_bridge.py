"""Keeps the staged Godot bridge in sync with the Python brain (skipped for other games/boxes)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import EXAMPLES, TOOL

BRIDGE = Path(os.environ.get("AGENTIC_NPC_GODOT_DIR", "/workspace/college-hacker-game/tools/agentic_npc_godot"))
pytestmark = pytest.mark.skipif(not (BRIDGE / "addons/agentic_npc/npc_brain.gd").is_file(), reason="Godot bridge not staged on this box")


def test_staged_data_matches_python(tmp_path):
    r = subprocess.run([sys.executable, str(TOOL / "npc"), "export-godot", "--defs", str(EXAMPLES), "--out", str(tmp_path),
                        "--seed", "7", "--ticks", "288"], capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    for rel in ["data/npc_catalog.json", "data/npc_worlds/harbor_end_slice.json", "data/npcs/mara.json",
                "data/npcs/theo.json", "data/npcs/ines.json", "tests/parity_fixture.json"]:
        fresh = (tmp_path / rel).read_text()
        staged = (BRIDGE / rel).read_text()
        assert fresh == staged, f"{rel} is stale: rerun `npc export-godot --defs examples/whbt --out {BRIDGE}`"


def test_gdscript_mirrors_python_constants():
    gd = (BRIDGE / "addons/agentic_npc/npc_rng.gd").read_text()
    for const in ("0x811C9DC5", "0x01000193", "0x9E3779B9", "<< 13", ">> 17", "<< 5"):
        assert const in gd


@pytest.mark.skipif(os.environ.get("AGENTIC_NPC_RUN_GODOT") != "1", reason="set AGENTIC_NPC_RUN_GODOT=1 to run Godot (skipped when Godot may be busy)")
def test_godot_parity_live():
    r = subprocess.run([str(BRIDGE / "run_godot_tests.sh")], capture_output=True, text=True, timeout=900)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "AGENTIC_NPC_PARITY OK" in r.stdout and "AGENTIC_NPC_DRIVER OK" in r.stdout
