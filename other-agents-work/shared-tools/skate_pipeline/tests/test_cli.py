import json
import os
import subprocess
import sys

import pytest

from conftest import MINI, ROOT

CLI = [sys.executable, os.path.join(ROOT, "skate_pipeline.py")]


def run(*args):
    return subprocess.run(CLI + list(args), capture_output=True, text=True, timeout=600)


def test_version_and_help():
    assert run("--version").returncode == 0
    assert run().returncode == 2


def test_bad_paths_exit_2(tmp_path):
    assert run("scan", "--slice", "/definitely/missing", "--no-valley", "--out", str(tmp_path / "s.json")).returncode == 2
    assert run("graph", "--scan", str(tmp_path / "nope.json"), "--out", str(tmp_path / "g.json")).returncode == 2
    assert run("scan", "--no-harbor", "--no-valley", "--out", str(tmp_path / "s.json")).returncode == 2


def test_bad_args_exit_2(tmp_path):
    r = run("pipeline", "--slice", MINI, "--no-valley", "--out-dir", str(tmp_path), "--bands", "warp")
    assert r.returncode == 2
    assert run("pipeline", "--slice", MINI, "--no-valley", "--out-dir", str(tmp_path), "--k", "0").returncode == 2
    assert run("scan", "--bogus").returncode == 2


def test_stage_by_stage_on_mini(tmp_path):
    s, g, d = tmp_path / "scan.json", tmp_path / "graph.json", tmp_path / "run"
    assert run("scan", "--slice", MINI, "--no-valley", "--out", str(s)).returncode == 0
    assert json.load(open(s))["schema"] == "skate_scan/1"
    r = run("graph", "--scan", str(s), "--out", str(g), "--slice", MINI, "--preview-dir", str(tmp_path))
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "skate_graph_harbor_end.png").exists()
    r = run("run", "--scan", str(s), "--graph", str(g), "--out-dir", str(d), "--slice", MINI, "--k", "1", "--bands", "med")
    assert r.returncode == 0, r.stderr
    rep = json.load(open(d / "skate_report.json"))
    assert rep["runs"] > 0
    assert (d / "telemetry" / "index.json").exists()
    r = run("export-anim", "--scan", str(s), "--telemetry", str(d / "telemetry"), "--out-dir", str(d / "anim"), "--slice", MINI)
    assert r.returncode == 0, r.stderr
    assert json.load(open(d / "anim" / "skate_clips.json"))["clips"]
    # gate: impossible pass-rate bar -> exit 1
    r = run("run", "--scan", str(s), "--graph", str(g), "--out-dir", str(d), "--slice", MINI, "--k", "1", "--bands", "med",
            "--kinds", "grind", "--fail-under", "1.01")
    assert r.returncode == 1


def test_pipeline_on_mini(tmp_path):
    r = run("pipeline", "--slice", MINI, "--no-valley", "--out-dir", str(tmp_path), "--k", "1", "--bands", "med")
    assert r.returncode == 0, r.stderr
    for f in ("scan.json", "skate_graph.json", "skate_report.json", "snags.json", "runs.jsonl", "summary.md",
              "anim/skate_gen.tres", "anim/skate_gen_bone.tres", "anim/skate_clips.json"):
        assert (tmp_path / f).exists(), f
