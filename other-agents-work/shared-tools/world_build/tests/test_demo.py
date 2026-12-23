import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = "/workspace/college-hacker-game/art-work"


@pytest.mark.skipif(not os.path.isdir(os.path.join(ART, "props")), reason="art-work props not on this box")
def test_demo_three_agents_in_parallel(tmp_path):
    out = tmp_path / "demo"
    exp = tmp_path / "gd"
    p = subprocess.run([sys.executable, os.path.join(HERE, "demo", "run_demo.py"), "--out", str(out),
                        "--export-to", str(exp)], capture_output=True, text=True, timeout=240)
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-3000:]
    rep = json.loads((out / "DEMO_REPORT.json").read_text())
    assert rep["ok"] and all(rep["checks"].values())
    assert rep["ops_in_logs"] == rep["planned_ops"] == 101
    assert (out / "test_town_preview.png").stat().st_size > 1000
    assert (exp / "world_build" / "chunks" / "r0_0.tscn").exists()
    man = json.loads((exp / "world_build" / "chunks" / "r0_0.manifest.json").read_text())
    assert man["ops_hash"] and man["assets"] and man["region"] == "r0_0"
