import json
import subprocess
import sys

import pytest

from arcadeh.cli import main

from conftest import TOOL

FAKE_KEY = "xai-CLI-TEST-not-a-real-key-9876543210"


def test_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "parry_pulse_ref" in out and "HUMAN-ISH" in out


def test_lint_builtin_and_folder(tmp_path, capsys):
    assert main(["lint", "parry_pulse_ref"]) == 0
    cab = tmp_path / "flip_rhythm"
    cab.mkdir()
    man = {"id": "flip_rhythm", "title": "Flip Rhythm", "version": "0.1.0", "seed_default": 1, "tick_hz": 60, "tunables": {},
           "inputs": {"flick": "axis"}, "obs_schema": {}, "score": {}, "targets": {}}
    (cab / "cabinet.json").write_text(json.dumps(man))
    (cab / "sim.gd").write_text("extends ArcadeSim\n# OS. in a comment is fine\nvar rng := RandomNumberGenerator.new()\n")
    (cab / "view.tscn").write_text("[gd_scene]")
    (cab / "README.md").write_text("x")
    assert main(["lint", str(cab)]) == 0
    (cab / "sim.gd").write_text('extends Node\nfunc _r():\n    var f = FileAccess.open("x", 1)\n    print(OS.get_name(), randi())\n    load("res://other/thing.gd")\n')
    assert main(["lint", str(cab)]) == 1
    out = capsys.readouterr().out
    for s in ("extends ArcadeSim", "FileAccess", "'OS.'", "global RNG", "outside its cabinet"):
        assert s in out, s
    assert main(["lint", str(tmp_path / "nope")]) == 2


def test_hash_is_stable(capsys):
    assert main(["hash", "--seed", "4", "--ticks", "120"]) == 0
    a = capsys.readouterr().out
    assert main(["hash", "--seed", "4", "--ticks", "120"]) == 0
    assert a == capsys.readouterr().out


def test_ladder_cmd(capsys):
    assert main(["ladder", "--episodes", "5", "--bots", "oracle,spammer", "--json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert set(d["bots"]) == {"ORACLE", "SPAMMER"}


def test_ladder_via_stdio_sim(capsys):
    cmd = f"{sys.executable} {TOOL / 'arcade_harness.py'} serve"
    assert main(["ladder", "--episodes", "2", "--bots", "PRO", "--sim-cmd", cmd]) == 0
    assert "PRO" in capsys.readouterr().out


def test_capture_and_rubric_cmds(tmp_path, capsys):
    assert main(["capture", "--out", str(tmp_path / "c"), "--strips", "10"]) == 0
    assert main(["rubric", str(tmp_path / "c"), "--out", str(tmp_path / "r.json")]) == 0
    assert json.loads((tmp_path / "r.json").read_text())["passed"] == 5
    assert main(["rubric", str(tmp_path / "c"), "--vision", "mock", "--mock-scenario", "blind"]) == 0
    assert "P3 gate FAIL" in capsys.readouterr().out


def test_run_pass_exit0(tmp_path, capsys):
    out = tmp_path / "run"
    code = main(["run", "--out", str(out), "--episodes", "120", "--sweep-episodes", "10", "--fresh-processes", "3", "--jobs", "4"])
    assert code == 0, (out / "report.md").read_text()
    assert (out / "report.json").is_file()
    assert "P0 pass" in capsys.readouterr().out


def test_run_p1_failure_exit1(tmp_path):
    code = main(["run", "--out", str(tmp_path / "hard"), "--episodes", "60", "--no-sweeps", "--no-capture",
                 "--fresh-processes", "0", "--tuning", "parry_window_s=0.07"])
    assert code == 1
    d = json.loads((tmp_path / "hard" / "report.json").read_text())
    assert any(f["id"] == "P1-HUMAN-ISH" for f in d["findings"])


def test_run_baseline_regression_exit1(tmp_path):
    base = tmp_path / "base"
    assert main(["run", "--out", str(base), "--episodes", "80", "--no-sweeps", "--no-capture", "--fresh-processes", "0",
                 "--tuning", "parry_window_s=0.30"]) in (0, 1)
    code = main(["run", "--out", str(tmp_path / "new"), "--episodes", "80", "--no-sweeps", "--no-capture", "--fresh-processes", "0",
                 "--tuning", "parry_window_s=0.16", "--baseline", str(base / "report.json")])
    assert code == 1
    d = json.loads((tmp_path / "new" / "report.json").read_text())
    assert any(f["id"].startswith("P1-regression") for f in d["findings"])


def test_run_strict_p3(tmp_path):
    args = ["run", "--episodes", "120", "--no-sweeps", "--fresh-processes", "0", "--jobs", "4", "--view", "tell_color=#3A2030",
            "--view", "ring_color=#2A2A20"]
    assert main(args + ["--out", str(tmp_path / "a")]) == 0
    assert main(args + ["--out", str(tmp_path / "b"), "--strict"]) == 1


@pytest.mark.parametrize("args", [
    ["run", "--out", "X", "--cabinet", "nope"],
    ["run", "--out", "X", "--tuning", "bogus=1"],
    ["run", "--out", "X", "--tuning", "novalue"],
    ["run", "--out", "X", "--tuning", "parry_window_s=abc"],
    ["run", "--out", "X", "--frames", "/nonexistent"],
    ["run", "--out", "X", "--baseline", "/nonexistent.json"],
    ["run", "--out", "X", "--episodes", "0"],
    ["run", "--out", "X", "--sim-cmd", "a", "--bridge-port", "1"],
    ["run", "--out", "X", "--vision", "nope"],
    ["ladder", "--bots", "GOD"],
    ["capture", "--out", "X", "--cabinet", "nope"],
    ["rubric", "/nonexistent"],
    ["frobnicate"],
    ["ladder", "--sim-cmd", "/nonexistent/godot --headless"],
])
def test_bad_input_exit2(tmp_path, args):
    args = [a.replace("X", str(tmp_path / "o")) for a in args]
    assert main(args) == 2


def test_missing_vision_key_exit2(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    assert main(["run", "--out", str(tmp_path / "o"), "--vision", "grok"]) == 2
    assert "XAI_API_KEY is not set" in capsys.readouterr().err


def test_refuses_overwrite(tmp_path):
    out = tmp_path / "o"
    args = ["run", "--out", str(out), "--episodes", "5", "--no-sweeps", "--no-capture", "--fresh-processes", "0"]
    assert main(args) in (0, 1)
    assert main(args) == 2
    assert main(args + ["--force"]) in (0, 1)


def test_providers_never_prints_key_value(monkeypatch, capsys):
    monkeypatch.setenv("XAI_API_KEY", FAKE_KEY)
    assert main(["providers"]) == 0
    out = capsys.readouterr().out
    assert "XAI_API_KEY:set" in out and FAKE_KEY not in out


def test_report_never_contains_key(tmp_path, monkeypatch):
    monkeypatch.setenv("XAI_API_KEY", FAKE_KEY)
    out = tmp_path / "o"
    main(["run", "--out", str(out), "--episodes", "5", "--no-sweeps", "--fresh-processes", "0", "--vision", "mock"])
    for f in out.rglob("*"):
        if f.is_file() and f.suffix in (".json", ".md"):
            assert FAKE_KEY not in f.read_text()


def test_entry_scripts():
    p = subprocess.run([str(TOOL / "arcade-test"), "list"], capture_output=True, text=True, timeout=60)
    assert p.returncode == 0 and "parry_pulse_ref" in p.stdout
    p = subprocess.run([sys.executable, str(TOOL / "arcade_harness.py"), "ladder", "--bots", "nope"], capture_output=True, text=True, timeout=60)
    assert p.returncode == 2
