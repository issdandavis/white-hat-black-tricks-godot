"""The Godot verification runner (no real engine: a fake `godot` script prints what the real checks print)."""
import json
import os
import stat
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "godot_verify"))
import run_verify as RV  # noqa: E402

FAKE = """#!/bin/sh
# fake godot: prints a result line like verify_export.gd / shot.gd, exits 0
case "$*" in
  *--import*) echo imported; exit 0;;
esac
echo "Godot Engine v4.7.2.fake"
case "$*" in
  *shot.tscn*) echo 'WBV_SHOT {"chunks": 2, "chunk_load_errors": 0}'; echo fake-png > "$FAKE_PNG"; exit 0;;
esac
echo "WBV_RESULT {\\"checks\\": 10, \\"fail_count\\": ${FAKE_FAILS:-0}, \\"failures\\": []}"
[ -n "$FAKE_LOG_LINE" ] && echo "$FAKE_LOG_LINE"
exit ${FAKE_RC:-0}
"""


@pytest.fixture
def fake(tmp_path):
    g = tmp_path / "godot"
    g.write_text(FAKE)
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    pkg = tmp_path / "export" / "world_build"
    pkg.mkdir(parents=True)
    (pkg / "EXPORT_MANIFEST.json").write_text("{}")
    kit = tmp_path / "kit"
    kit.mkdir()
    (kit / "prop_catalog.json").write_text("{}")
    return {"godot": str(g), "pkg": str(pkg), "kit": str(kit), "project": str(tmp_path / "proj"), "tmp": tmp_path}


def test_prepare_project_links_and_scripts(fake):
    RV.prepare_project(fake["project"], fake["pkg"], fake["kit"])
    p = fake["project"]
    assert os.path.realpath(os.path.join(p, "world_build")) == os.path.realpath(fake["pkg"])
    assert os.path.realpath(os.path.join(p, "world_kit")) == os.path.realpath(fake["kit"])
    for f in ("verify_export.gd", "verify.tscn", "shot.gd", "shot.tscn"):
        assert os.path.isfile(os.path.join(p, "wbv", f))
    assert "wb-kit-check" in open(os.path.join(p, "project.godot")).read()
    RV.prepare_project(p, fake["pkg"], fake["kit"])            # idempotent


def test_prepare_project_refuses_bad_inputs(fake, tmp_path):
    with pytest.raises(RV.VerifyError, match="EXPORT_MANIFEST"):
        RV.prepare_project(fake["project"], str(tmp_path / "nothing"))
    with pytest.raises(RV.VerifyError, match="prop_catalog"):
        RV.prepare_project(fake["project"], fake["pkg"], str(tmp_path))
    game = tmp_path / "godot_slice"
    game.mkdir()
    with pytest.raises(RV.VerifyError, match="game project"):
        RV.prepare_project(str(game), fake["pkg"])
    real = tmp_path / "proj2"
    real.mkdir()
    (real / "world_build").mkdir()                              # a real folder: never replaced
    with pytest.raises(RV.VerifyError, match="not a symlink"):
        RV.prepare_project(str(real), fake["pkg"])


def test_scan_log():
    log = "ok\nERROR: Instance count must be 0\n   at: x\nWARNING: bad thing\nSCRIPT ERROR: Parse Error: y\nplain WARNING word\n"
    assert RV.scan_log(log) == ["ERROR: Instance count must be 0", "WARNING: bad thing", "SCRIPT ERROR: Parse Error: y"]
    assert RV.scan_log(log, allow=["bad thing"]) == ["ERROR: Instance count must be 0", "SCRIPT ERROR: Parse Error: y"]
    assert RV.scan_log("WBV_RESULT {} \nWBV_FAIL x") == []


def test_parse_marker():
    assert RV.parse_marker('a\nWBV_RESULT {"x": 1}\nWBV_RESULT {"x": 2}\n', "WBV_RESULT") == {"x": 2}
    assert RV.parse_marker("nothing", "WBV_RESULT") is None
    assert RV.parse_marker("WBV_RESULT {broken", "WBV_RESULT") is None


def test_verify_ok_and_report(fake, monkeypatch):
    monkeypatch.setenv("FAKE_PNG", str(fake["tmp"] / "s.png"))
    rep = RV.verify(fake["pkg"], fake["kit"], fake["project"], godot=fake["godot"], xvfb=False,
                    shots=[str(fake["tmp"] / "s.png") + ":1:0:2:0:0:1:5"], report=str(fake["tmp"] / "r.json"))
    assert rep["ok"] and rep["result"]["checks"] == 10 and rep["shots"][0]["info"]["chunks"] == 2
    assert json.load(open(fake["tmp"] / "r.json"))["ok"] is True


@pytest.mark.parametrize("env,why", [({"FAKE_FAILS": "2"}, "fail_count"), ({"FAKE_RC": "1"}, "rc"),
                                     ({"FAKE_LOG_LINE": "WARNING: something"}, "warning"),
                                     ({"FAKE_LOG_LINE": "ERROR: something"}, "error")])
def test_verify_fails_on_check_failures_exit_code_and_log_noise(fake, monkeypatch, env, why):
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    rep = RV.verify(fake["pkg"], fake["kit"], fake["project"], godot=fake["godot"], xvfb=False)
    assert rep["ok"] is False, why


def test_cli_exit_codes(fake, capsys, monkeypatch):
    monkeypatch.setenv("FAKE_PNG", str(fake["tmp"] / "s.png"))
    base = ["--export", fake["pkg"], "--kit", fake["kit"], "--project", fake["project"], "--godot", fake["godot"], "--no-xvfb"]
    assert RV.main(base) == 0
    assert "OK" in capsys.readouterr().out
    monkeypatch.setenv("FAKE_FAILS", "1")
    assert RV.main(base) == 1
    assert RV.main(["--export", str(fake["tmp"] / "nope"), "--project", fake["project"]]) == 2
