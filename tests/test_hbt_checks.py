import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import hbt_checks as hc  # noqa: E402


def test_parse_pytest_summary_variants():
    assert hc.parse_pytest_summary("..\n45 passed in 2.12s") == {"passed": 45}
    assert hc.parse_pytest_summary("x\n1 failed, 44 passed, 2 skipped in 3s") == {"failed": 1, "passed": 44, "skipped": 2}
    assert hc.parse_pytest_summary("2 errors in 0.1s") == {"error": 2}
    assert hc.parse_pytest_summary("no tests ran in 0.01s") == {}
    assert hc.parse_pytest_summary("garbage") == {}


def make_root(tmp_path, body, name="s"):
    d = tmp_path / name
    d.mkdir()
    (d / "test_x.py").write_text(body)
    return tmp_path


def suite(cwd, timeout=60):
    return hc.Suite("t", cwd, (sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"), timeout=timeout)


def test_run_suite_pass_and_fail(tmp_path):
    root = make_root(tmp_path, "def test_a():\n    assert True\n", "ok")
    r = hc.run_suite(suite("ok"), root)
    assert r.status == "passed" and r.counts == {"passed": 1}
    root = make_root(tmp_path, "def test_a():\n    assert False\n", "bad")
    r = hc.run_suite(suite("bad"), root)
    assert r.status == "failed" and r.counts.get("failed") == 1 and "assert" in r.tail


def test_exit_zero_with_no_tests_is_not_green(tmp_path):
    (tmp_path / "empty").mkdir()
    r = hc.run_suite(hc.Suite("t", "empty", (sys.executable, "-c", "print('1 passed in 0s'.replace('1','0'))")), tmp_path)
    assert r.status == "failed"


def test_timeout_and_missing_dir(tmp_path):
    (tmp_path / "slow").mkdir()
    r = hc.run_suite(hc.Suite("t", "slow", (sys.executable, "-c", "import time; time.sleep(30)")), tmp_path, timeout=1)
    assert r.status == "timeout"
    r = hc.run_suite(suite("nope"), tmp_path)
    assert r.status == "error" and "missing" in r.tail


def test_select_logic():
    assert [s.name for s in hc.select([], [], False)] == ["game", "campusos", "drift", "choicescript", "godot_runs"]
    assert [s.name for s in hc.select([], ["campusos"], True)] == ["game", "drift", "choicescript", "godot_runs", "godot"]
    assert [s.name for s in hc.select(["godot"], [], False)] == ["godot"]
    with pytest.raises(ValueError, match="unknown suite"):
        hc.select(["bogus"], [], False)


def test_cli_list_and_bad_args(capsys):
    assert hc.main(["--list"]) == 0
    out = capsys.readouterr().out
    assert "choicescript" in out and "drift" in out
    assert hc.main(["--only", "nope"]) == 2
    assert hc.main(["--timeout", "0"]) == 2
    assert hc.main(["--root", "/definitely/not/here"]) == 2
    assert hc.main(["--only", "game", "--skip", "game"]) == 2


def test_cli_json_against_fake_root(tmp_path, capsys, monkeypatch):
    root = make_root(tmp_path, "def test_a():\n    assert True\n", "fake")
    monkeypatch.setitem(hc.SUITES, "game", hc.Suite("game", "fake", (sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider")))
    assert hc.main(["--only", "game", "--root", str(root), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["ok"] and data["suites"][0]["counts"] == {"passed": 1}
    root = make_root(tmp_path, "def test_a():\n    assert 0\n", "fake2")
    monkeypatch.setitem(hc.SUITES, "game", hc.Suite("game", "fake2", (sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider")))
    assert hc.main(["--only", "game", "--root", str(root)]) == 1



def _campus_pair(root, left_files, right_files):
    (root / "campus_os").mkdir()
    (root / "tools" / "campusos").mkdir(parents=True)
    for name, body in left_files.items():
        p = root / "campus_os" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    for name, body in right_files.items():
        p = root / "tools" / "campusos" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)


def test_drift_warning_by_default_strict_fails(tmp_path, capsys):
    _campus_pair(tmp_path, {"sandbox.py": "a\n"}, {"sandbox.py": "b\n", "extra.py": "x\n"})
    assert hc.main(["--only", "drift", "--root", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "WARNING" in out and "ALL GREEN (with warnings)" in out
    assert hc.main(["--only", "drift", "--root", str(tmp_path), "--strict"]) == 1
    out = capsys.readouterr().out
    assert "FAILED" in out and "FAILURES" in out


def test_drift_clean_is_passed(tmp_path, capsys):
    _campus_pair(tmp_path, {"vfs.py": "same\n"}, {"vfs.py": "same\n"})
    assert hc.main(["--only", "drift", "--root", str(tmp_path), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["ok"] and not data["warnings"]
    assert data["suites"][0]["status"] == "passed"
    assert data["suites"][0]["counts"]["identical"] == 1


def test_drift_missing_tree_is_error(tmp_path, capsys):
    (tmp_path / "campus_os").mkdir()
    assert hc.main(["--only", "drift", "--root", str(tmp_path)]) == 1
    captured = capsys.readouterr()
    assert "ERROR" in captured.out or "missing" in captured.out
