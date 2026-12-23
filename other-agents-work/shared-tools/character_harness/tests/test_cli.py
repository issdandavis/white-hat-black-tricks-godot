import json
import subprocess
import sys
from pathlib import Path

import pytest
from conftest import SAMPLE, TOOL, edit

CHARTEST = [sys.executable, str(TOOL / "chartest")]


def run(*args, timeout=180):
    return subprocess.run(CHARTEST + list(args), capture_output=True, text=True, timeout=timeout)


def test_validate_ok_exit_0():
    r = run("validate", str(SAMPLE), "--no-game")
    assert r.returncode == 0 and "OK" in r.stdout


def test_validate_bad_exit_1(pkg):
    edit(pkg / "character.json", lambda d: d.update(license="GPL-3.0"))
    r = run("validate", str(pkg), "--no-game")
    assert r.returncode == 1 and "INVALID" in r.stdout


def test_run_pass_and_reports(tmp_path):
    md, js = tmp_path / "r.md", tmp_path / "r.json"
    r = run("run", str(SAMPLE), "--no-game", "--seeds", "3", "--days", "2", "--md", str(md), "--json", str(js))
    assert r.returncode == 0 and r.stdout.startswith("PASS")
    j = json.loads(js.read_text())
    assert j["ok"] and j["counts"]["failed"] == 0 and j["meta"]["seeds"] == [3]
    assert md.read_text().startswith("# Character harness")


def test_run_fail_exit_1(pkg):
    edit(pkg / "tests" / "spec.json", lambda d: d["smart_objects"].update(min_uses_per_day={"landing_lamp": 50}))
    r = run("run", str(pkg), "--no-game", "--seeds", "3", "--days", "2", "--no-bridge")
    assert r.returncode == 1 and "FAIL" in r.stdout


@pytest.mark.parametrize("args", [["run", "/nonexistent"], ["run", str(SAMPLE), "--days", "99"], ["run", str(SAMPLE), "--seeds", "a,b"], ["world", "/nonexistent"]])
def test_bad_input_exit_2(args):
    assert run(*args).returncode == 2


def test_no_command_is_usage_error():
    assert run().returncode == 2


def test_world_prints_merged_world():
    r = run("world", str(SAMPLE))
    w = json.loads(r.stdout)
    assert r.returncode == 0 and w["id"] == "cafe_row_wick" and any(o["id"] == "landing_lamp" for o in w["objects"])


def test_export_writes_and_is_idempotent(tmp_path):
    r1 = run("export", str(SAMPLE), "--out", str(tmp_path), "--with-catalog")
    assert r1.returncode == 0
    assert (tmp_path / "data" / "npcs" / "wick.json").is_file()
    assert (tmp_path / "data" / "npc_worlds" / "cafe_row_wick.json").is_file()
    assert (tmp_path / "data" / "npc_catalog.json").is_file()
    r2 = run("export", str(SAMPLE), "--out", str(tmp_path), "--with-catalog")
    assert "wrote" not in r2.stdout and "unchanged" in r2.stdout
    assert not list(tmp_path.rglob("*.bak*"))


def test_export_dry_run_writes_nothing(tmp_path):
    r = run("export", str(SAMPLE), "--out", str(tmp_path), "--dry-run")
    assert "would write" in r.stdout and not list(tmp_path.rglob("*.json"))


def test_scaffold_then_validate_and_run(tmp_path):
    out = tmp_path / "pip"
    r = run("scaffold", "--id", "pip", "--name", "Pip*", "--archetype", "student", "--param", "home=home_a", "--out", str(out))
    assert r.returncode == 0, r.stderr
    assert run("validate", str(out), "--no-game").returncode == 0
    rr = run("run", str(out), "--no-game", "--no-bridge", "--days", "2")
    assert rr.returncode in (0, 1) and ("PASS" in rr.stdout or "FAIL" in rr.stdout)
    assert "Pip*" in (out / "character.json").read_text() and (out / "LICENSES.md").is_file()


def test_scaffold_refuses_nonempty_dir_without_force(tmp_path):
    (tmp_path / "x").mkdir()
    (tmp_path / "x" / "f").write_text("1")
    assert run("scaffold", "--id", "pip", "--name", "Pip*", "--archetype", "student", "--out", str(tmp_path / "x")).returncode == 2
