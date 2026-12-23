"""End-to-end CLI tests. 'godot' is a fake script that writes a canned trace, so no engine is needed."""
import json
import os
import stat
import textwrap

import pytest

import controls_regression as cr
import input_script as isc
from helpers import HZ, samples, spec, trace, walk_scenario


def write(path, obj):
    path.write_text(json.dumps(obj))
    return str(path)


@pytest.fixture
def project(tmp_path):
    p = tmp_path / "proj"
    (p / "scenes").mkdir(parents=True)
    (p / "project.godot").write_text("config_version=5\n")
    (p / "scenes" / "main.tscn").write_text("[gd_scene]\n")
    return p


def fake_godot(tmp_path, trace_obj, extra="", name="fakegodot", exit_code=0, write_trace=True):
    """A bash script that finds --ctrl-out=PATH in its args and writes trace_obj there."""
    canned = tmp_path / (name + "_trace.json")
    canned.write_text(json.dumps(trace_obj))
    f = tmp_path / name
    body = textwrap.dedent(f"""\
        #!/bin/bash
        echo "args: $@" >> {tmp_path}/{name}.args
        for a in "$@"; do case "$a" in --ctrl-out=*) out="${{a#--ctrl-out=}}";; esac; done
        {extra}
        {"cp " + str(canned) + ' "$out"' if write_trace else ""}
        echo "CTRL_DONE fake"
        exit {exit_code}
    """)
    f.write_text(body)
    f.chmod(f.stat().st_mode | stat.S_IEXEC)
    return str(f)


def run_cli(*argv):
    return cr.main(list(map(str, argv)))


def test_evaluate_pass_and_report_files(tmp_path, capsys):
    s = write(tmp_path / "s.json", spec())
    t = write(tmp_path / "t.json", trace())
    assert run_cli("evaluate", s, t, "--out-dir", tmp_path / "o") == 0
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["verdict"] == "pass" and rep["controls"]["walk"]["status"] == "pass"
    md = (tmp_path / "o" / "report.md").read_text()
    assert "# Controls regression: demo" in md and "PASS" in md and "plateau" in md


def test_evaluate_regression_exit_1(tmp_path):
    s = write(tmp_path / "s.json", spec([walk_scenario(speed_target=2.5)]))
    t = write(tmp_path / "t.json", trace())
    assert run_cli("evaluate", s, t, "--out-dir", tmp_path / "o") == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["verdict"] == "regression" and rep["controls"]["walk"]["status"] == "fail"
    assert "**FAIL**" in (tmp_path / "o" / "report.md").read_text()


def test_evaluate_bad_input_exit_2(tmp_path):
    t = write(tmp_path / "t.json", trace())
    assert run_cli("evaluate", tmp_path / "missing.json", t) == 2
    s = write(tmp_path / "s.json", spec())
    assert run_cli("evaluate", s, tmp_path / "missing_trace.json") == 2
    bad = spec([walk_scenario(asserts=[{"metric": "ghost", "op": "true"}])])
    assert run_cli("evaluate", write(tmp_path / "b.json", bad), t, "--out-dir", tmp_path / "o") == 2


def test_harness_errors_and_incomplete_trace_fail(tmp_path):
    s = write(tmp_path / "s.json", spec())
    t = write(tmp_path / "t.json", trace(errors=["node not found: $terminal"]))
    assert run_cli("evaluate", s, t, "--out-dir", tmp_path / "o") == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert "node not found" in rep["harness_errors"][0]
    t2 = write(tmp_path / "t2.json", trace(completed=False))
    assert run_cli("evaluate", s, t2, "--out-dir", tmp_path / "o2") == 1


def test_missing_scenario_in_trace_fails(tmp_path):
    s = write(tmp_path / "s.json", spec([walk_scenario("a"), walk_scenario("b")]))
    t = write(tmp_path / "t.json", trace({"a": {"ticks": 1, "samples": samples(), "signals": []}}))
    assert run_cli("evaluate", s, t, "--out-dir", tmp_path / "o") == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert [x["status"] for x in rep["scenarios"]] == ["pass", "fail"]


def test_bindings_failure_marks_control_bindings(tmp_path):
    sp = spec(bindings={"jump": ["Space"]})
    t = write(tmp_path / "t.json", trace(bindings={"jump": {"exists": True, "events": ["X"]}}))
    assert run_cli("evaluate", write(tmp_path / "s.json", sp), t, "--out-dir", tmp_path / "o") == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["controls"]["bindings"]["status"] == "fail"


def test_baseline_drift_and_strict(tmp_path):
    s = write(tmp_path / "s.json", spec())
    t = write(tmp_path / "t.json", trace())
    good = {"format": cr.BASELINE_FORMAT, "metrics": {"walk.plateau": 1.5}}
    drift = {"format": cr.BASELINE_FORMAT, "metrics": {"walk.plateau": 1.2}}
    assert run_cli("evaluate", s, t, "--baseline", write(tmp_path / "g.json", good), "--out-dir", tmp_path / "o1") == 0
    assert run_cli("evaluate", s, t, "--baseline", write(tmp_path / "d.json", drift), "--out-dir", tmp_path / "o2") == 1
    rep = json.loads((tmp_path / "o2" / "report.json").read_text())
    assert rep["scenarios"][0]["baseline"][0]["status"] == "drift"
    assert "DRIFT" in (tmp_path / "o2" / "report.md").read_text()
    empty = {"format": cr.BASELINE_FORMAT, "metrics": {}}
    p = write(tmp_path / "e.json", empty)
    assert run_cli("evaluate", s, t, "--baseline", p, "--out-dir", tmp_path / "o3") == 0
    assert run_cli("evaluate", s, t, "--baseline", p, "--strict-baseline", "--out-dir", tmp_path / "o4") == 1


def test_bad_baseline_file_is_bad_input(tmp_path):
    s = write(tmp_path / "s.json", spec())
    t = write(tmp_path / "t.json", trace())
    assert run_cli("evaluate", s, t, "--baseline", write(tmp_path / "b.json", {"x": 1})) == 2
    (tmp_path / "junk.json").write_text("{nope")
    assert run_cli("evaluate", s, t, "--baseline", tmp_path / "junk.json") == 2


def test_validate_and_compile_commands(tmp_path, capsys):
    s = write(tmp_path / "s.json", spec())
    assert run_cli("validate", s) == 0
    assert "1 scenario" in capsys.readouterr().out
    out = tmp_path / "c.json"
    assert run_cli("compile", s, "-o", out) == 0
    assert json.loads(out.read_text())["scenarios"][0]["duration_ticks"] == 120
    assert run_cli("validate", write(tmp_path / "bad.json", {"format": "x"})) == 2


def test_run_with_fake_godot_pass_writes_reports(tmp_path, project):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec())
    rc = run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o")
    assert rc == 0
    args = (tmp_path / "fakegodot.args").read_text()
    assert "--headless" in args and "--fixed-fps 60" in args and "--script" in args and "controls_driver.gd" in args
    assert "--ctrl-script=" in args and "--ctrl-out=" in args and "--path" in args
    compiled = json.loads((tmp_path / "o" / "compiled_script.json").read_text())
    assert compiled["scenarios"][0]["timeline"][0]["tick"] == 0
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["verdict"] == "pass" and rep["run"]["runs"][0]["returncode"] == 0
    assert (tmp_path / "o" / "report.md").read_text().startswith("# Controls regression")


def test_run_passes_game_args_through(tmp_path, project):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec(game_args=["--day1", "--no-cutscene"]))
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o") == 0
    args = (tmp_path / "fakegodot.args").read_text()
    assert "-- --day1 --no-cutscene --ctrl-script=" in args


def test_run_dry_run_prints_command_and_runs_nothing(tmp_path, project, capsys):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec())
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o", "--dry-run") == 0
    assert "--script" in capsys.readouterr().out
    assert not (tmp_path / "fakegodot.args").exists()


def test_run_windowed_drops_headless(tmp_path, project, capsys):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec())
    run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o", "--dry-run", "--windowed")
    assert "--headless" not in capsys.readouterr().out


def test_run_regression_exit_1(tmp_path, project):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec([walk_scenario(speed_target=3.0)]))
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o") == 1


def test_run_godot_writes_no_trace_is_failure_with_log_tail(tmp_path, project):
    g = fake_godot(tmp_path, trace(), write_trace=False, exit_code=3)
    s = write(tmp_path / "s.json", spec())
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o") == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["verdict"] == "regression" and "without writing a trace" in rep["harness_errors"][0]


def test_run_timeout_exit_124_and_kills_group(tmp_path, project):
    g = fake_godot(tmp_path, trace(), extra="sleep 30", name="slowgodot")
    s = write(tmp_path / "s.json", spec())
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o", "--timeout", "1") == 124
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert "timed out" in rep["harness_errors"][0]


def test_run_environment_and_input_errors(tmp_path, project):
    s = write(tmp_path / "s.json", spec())
    assert run_cli("run", s, "--project", project, "--godot", tmp_path / "nope-godot", "--out-dir", tmp_path / "o") == 3
    assert run_cli("run", s, "--project", tmp_path / "no-such-dir", "--godot", "/bin/true", "--out-dir", tmp_path / "o") == 2
    assert run_cli("run", s, "--project", project, "--godot", "/bin/true", "--runs", "0") == 2
    sp = write(tmp_path / "s2.json", spec(main_scene="res://scenes/ghost.tscn"))
    assert run_cli("run", sp, "--project", project, "--godot", "/bin/true", "--out-dir", tmp_path / "o") == 2


def test_run_determinism_check(tmp_path, project):
    # two runs, each run bumps a counter file so the second trace differs
    counter = tmp_path / "count"
    t1, t2 = trace(), trace()
    t2["scenarios"]["walk"]["samples"][5]["pos"][0] += 0.01
    f = tmp_path / "flaky"
    (tmp_path / "t1.json").write_text(json.dumps(t1))
    (tmp_path / "t2.json").write_text(json.dumps(t2))
    f.write_text(textwrap.dedent(f"""\
        #!/bin/bash
        for a in "$@"; do case "$a" in --ctrl-out=*) out="${{a#--ctrl-out=}}";; esac; done
        n=$(cat {counter} 2>/dev/null || echo 0); n=$((n+1)); echo $n > {counter}
        cp {tmp_path}/t$n.json "$out"
        """))
    f.chmod(f.stat().st_mode | stat.S_IEXEC)
    s = write(tmp_path / "s.json", spec())
    assert run_cli("run", s, "--project", project, "--godot", f, "--out-dir", tmp_path / "o", "--runs", "2") == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rep["determinism"]["identical"] is False
    # identical traces -> pass
    counter.unlink()
    (tmp_path / "t2.json").write_text(json.dumps(t1))
    assert run_cli("run", s, "--project", project, "--godot", f, "--out-dir", tmp_path / "o2", "--runs", "2") == 0
    assert json.loads((tmp_path / "o2" / "report.json").read_text())["determinism"]["identical"] is True


def test_update_baseline_writes_file_with_backup_and_then_passes(tmp_path, project):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec())
    bp = tmp_path / "baseline.json"
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o",
                   "--baseline", bp, "--update-baseline") == 0
    data = json.loads(bp.read_text())
    assert data["format"] == cr.BASELINE_FORMAT and data["metrics"]["walk.plateau"] == pytest.approx(1.5, abs=0.01)
    # second update backs the old file up, never overwrites silently
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o",
                   "--baseline", bp, "--update-baseline") == 0
    assert list(tmp_path.glob("baseline.json.bak-*"))
    # now a slower game is flagged as drift against the recorded baseline
    slow = trace({"walk": {"ticks": 120, "samples": samples(speed=1.4), "signals": []}})
    g2 = fake_godot(tmp_path, slow, name="slowfake")
    s2 = write(tmp_path / "s2.json", spec([walk_scenario(speed_target=1.4, tol=0.2)]))
    assert run_cli("run", s2, "--project", project, "--godot", g2, "--out-dir", tmp_path / "o3", "--baseline", bp) == 1


def test_update_baseline_refuses_when_checks_fail_unless_forced(tmp_path, project):
    g = fake_godot(tmp_path, trace())
    s = write(tmp_path / "s.json", spec([walk_scenario(speed_target=3.0)]))
    bp = tmp_path / "baseline.json"
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o", "--baseline", bp, "--update-baseline") == 1
    assert not bp.exists()
    assert run_cli("run", s, "--project", project, "--godot", g, "--out-dir", tmp_path / "o", "--baseline", bp, "--update-baseline", "--force") == 1
    assert bp.exists()


def test_markdown_formats_numbers():
    assert cr._fmt(1.5) == "1.5" and cr._fmt(2.0) == "2" and cr._fmt([1.25, 2]) == "[1.25, 2]"


def test_volatile_probe_is_ignored_by_the_determinism_check(tmp_path, project):
    t1, t2 = trace(), trace()
    for t, v in ((t1, "a"), (t2, "b")):
        for smp in t["scenarios"]["walk"]["samples"]:
            smp["hint"] = v          # wall-clock UI text differs between runs
    f = tmp_path / "flaky2"
    (tmp_path / "t1.json").write_text(json.dumps(t1))
    (tmp_path / "t2.json").write_text(json.dumps(t2))
    f.write_text(textwrap.dedent(f"""\
        #!/bin/bash
        for a in "$@"; do case "$a" in --ctrl-out=*) out="${{a#--ctrl-out=}}";; esac; done
        n=$(cat {tmp_path}/c2 2>/dev/null || echo 0); n=$((n+1)); echo $n > {tmp_path}/c2
        cp {tmp_path}/t$n.json "$out"
        """))
    f.chmod(f.stat().st_mode | stat.S_IEXEC)
    sp = spec()
    sp["probes"]["hint"] = {"node": ".", "expr": "hud_hint.text"}
    assert run_cli("run", write(tmp_path / "s.json", sp), "--project", project, "--godot", f, "--out-dir", tmp_path / "o", "--runs", "2") == 1
    (tmp_path / "c2").unlink()
    sp["probes"]["hint"]["volatile"] = True
    assert run_cli("run", write(tmp_path / "s.json", sp), "--project", project, "--godot", f, "--out-dir", tmp_path / "o2", "--runs", "2") == 0
