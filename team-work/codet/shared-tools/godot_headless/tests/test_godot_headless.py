import json
import os
import stat
import time
from pathlib import Path

import pytest

import godot_headless as gh


@pytest.fixture
def project(tmp_path):
    p = tmp_path / "proj"
    (p / "scenes").mkdir(parents=True)
    (p / "project.godot").write_text("config_version=5\n")
    (p / "scenes" / "main.tscn").write_text("[gd_scene]\n")
    return p


def fake_godot(tmp_path, body):
    f = tmp_path / "fakegodot"
    f.write_text("#!/bin/bash\n" + body)
    f.chmod(f.stat().st_mode | stat.S_IEXEC)
    return str(f)


def test_validate_project_errors(tmp_path, project):
    with pytest.raises(gh.GodotToolError, match="not found"):
        gh.validate_project(str(tmp_path / "nope"))
    with pytest.raises(gh.GodotToolError, match="project.godot"):
        gh.validate_project(str(tmp_path))
    assert gh.validate_project(str(project)) == project.resolve()


@pytest.mark.parametrize("scene,msg", [
    ("scenes/main.tscn", "res://"),
    ("res://scenes/main.gd", ".tscn"),
    ("res://../x.tscn", r"\.\."),
    ("res://scenes/missing.tscn", "not found"),
])
def test_validate_scene_rejects(project, scene, msg):
    with pytest.raises(gh.GodotToolError, match=msg):
        gh.validate_scene(project, scene)


def test_validate_scene_ok(project):
    assert gh.validate_scene(project, "res://scenes/main.tscn") == "res://scenes/main.tscn"


def test_build_run_command_matches_legacy_shape(project, monkeypatch):
    monkeypatch.setattr(gh.shutil, "which", lambda n: "/usr/bin/" + n)
    cmd = gh.build_run_command("/g", project, "res://scenes/main.tscn", xvfb=True, rendering_driver="vulkan",
                               game_args=["--bench", "--quality=medium"])
    assert cmd == ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", "/g", "--rendering-driver", "vulkan",
                   "--path", str(project), "res://scenes/main.tscn", "--", "--bench", "--quality=medium"]


def test_build_run_command_validation(project):
    with pytest.raises(gh.GodotToolError, match="resolution"):
        gh.build_run_command("/g", project, None, resolution="big")
    with pytest.raises(gh.GodotToolError, match="quit-after"):
        gh.build_run_command("/g", project, None, quit_after=0)


def test_xvfb_missing_is_environment_problem(project, monkeypatch):
    monkeypatch.setattr(gh.shutil, "which", lambda n: None)
    with pytest.raises(gh.EnvironmentProblem):
        gh.build_run_command("/g", project, None, xvfb=True)


def test_resolve_godot(tmp_path):
    g = fake_godot(tmp_path, "echo hi")
    assert gh.resolve_godot(g) == g
    assert gh.resolve_godot(None, env={"GODOT": g}) == g
    with pytest.raises(gh.EnvironmentProblem, match="not found"):
        gh.resolve_godot(str(tmp_path / "missing"))
    with pytest.raises(gh.EnvironmentProblem):
        gh.resolve_godot("definitely-not-a-binary-xyz")


def test_parse_markers_json_and_kv():
    text = "\n".join([
        "noise",
        'BENCH {"quality":"medium","result":{"day":{"fps":5.45}}}',
        "BENCH_CAMPUS crowd_on quad_0822 mean=126.4ms p95=141.8ms draws=343 walkers=17",
        "SMOKE OK npcs=4 spots=13",
        "BENCHMARKING not a marker",
        "BENCH {bad json",
    ])
    r = gh.parse_markers(text, ["BENCH", "SMOKE"])
    assert [x["marker"] for x in r] == ["BENCH", "BENCH_CAMPUS", "SMOKE", "BENCH"]
    assert r[0]["json"]["result"]["day"]["fps"] == 5.45
    assert r[1]["fields"] == {"mean": "126.4ms", "p95": "141.8ms", "draws": "343", "walkers": "17"}
    assert r[2]["fields"]["npcs"] == "4"
    assert "json_error" in r[3]


def test_parse_markers_rejects_regex_chars():
    with pytest.raises(gh.GodotToolError):
        gh.parse_markers("x", ["A.*"])


def test_export_command_validates_preset(project):
    with pytest.raises(gh.GodotToolError, match="export_presets"):
        gh.build_export_command("/g", project, "Web", "/tmp/o/index.html")
    (project / "export_presets.cfg").write_text('[preset.0]\nname="Web"\n[preset.1]\nname="Windows"\n')
    with pytest.raises(gh.GodotToolError, match="Web, Windows"):
        gh.build_export_command("/g", project, "Linux", "/tmp/o")
    assert gh.build_export_command("/g", project, "Web", "/tmp/o/index.html")[-3:] == ["--export-release", "Web", "/tmp/o/index.html"]


def test_cli_run_end_to_end_with_fake_godot(tmp_path, project, capsys):
    g = fake_godot(tmp_path, 'echo "ERROR: noise"; echo \'BENCH {"fps": 60}\'; echo "args: $@"; exit 0')
    log = tmp_path / "out" / "run.log"
    rc = gh.main(["run", "--project", str(project), "--scene", "res://scenes/main.tscn", "--godot", g,
                  "--marker", "BENCH", "--log", str(log), "--json", "--", "--bench", "--quality=medium"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["markers"][0]["json"] == {"fps": 60}
    text = log.read_text()
    assert "--path" in text and "-- --bench --quality=medium" in text


def test_cli_nonzero_exit_and_require_marker(tmp_path, project):
    g = fake_godot(tmp_path, "echo boom; exit 3")
    assert gh.main(["run", "--project", str(project), "--godot", g]) == 1
    g2 = fake_godot(tmp_path, "echo nothing; exit 0")
    assert gh.main(["run", "--project", str(project), "--godot", g2, "--marker", "BENCH", "--require-marker"]) == 5
    assert gh.main(["run", "--project", str(project), "--godot", g2, "--marker", "BENCH"]) == 0


def test_timeout_kills_process_group(tmp_path, project):
    pidfile = tmp_path / "child.pid"
    g = fake_godot(tmp_path, f"sleep 60 & echo $! > {pidfile}; wait")
    t0 = time.time()
    rc = gh.main(["run", "--project", str(project), "--godot", g, "--timeout", "1"])
    assert rc == 124 and time.time() - t0 < 15
    pid = int(pidfile.read_text())
    time.sleep(0.3)
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)


def test_cli_bad_inputs_exit_2(tmp_path, project, capsys):
    assert gh.main(["run", "--project", str(tmp_path / "x")]) == 2
    g = fake_godot(tmp_path, "exit 0")
    assert gh.main(["run", "--project", str(project), "--godot", g, "--scene", "res://nope.tscn"]) == 2
    assert gh.main(["run", "--project", str(project), "--godot", g, "--timeout", "0"]) == 2
    assert gh.main(["run", "--project", str(project), "--godot", str(tmp_path / "nogodot")]) == 3
    assert "godot_headless: error:" in capsys.readouterr().err


def test_dry_run_prints_without_executing(tmp_path, project, capsys):
    g = fake_godot(tmp_path, f"touch {tmp_path}/ran")
    assert gh.main(["run", "--project", str(project), "--godot", g, "--scene", "res://scenes/main.tscn",
                    "--dry-run", "--", "--bench"]) == 0
    assert "res://scenes/main.tscn -- --bench" in capsys.readouterr().out
    assert not (tmp_path / "ran").exists()


def test_export_cli_checks_output_created(tmp_path, project):
    (project / "export_presets.cfg").write_text('name="Web"\n')
    out = tmp_path / "web" / "index.html"
    g = fake_godot(tmp_path, 'exit 0')
    assert gh.main(["export", "--project", str(project), "--preset", "Web", "--out", str(out), "--godot", g]) == 1
    g2 = fake_godot(tmp_path, f'echo x > {out}')
    assert gh.main(["export", "--project", str(project), "--preset", "Web", "--out", str(out), "--godot", g2]) == 0


def test_parse_subcommand(tmp_path, capsys):
    f = tmp_path / "l.log"
    f.write_text('SMOKE OK a=1\n')
    assert gh.main(["parse", str(f), "--marker", "SMOKE"]) == 0
    assert json.loads(capsys.readouterr().out)[0]["fields"] == {"a": "1"}
    assert gh.main(["parse", str(tmp_path / "none"), "--marker", "X"]) == 2


def test_doctor_reports_missing_godot(tmp_path, capsys):
    assert gh.main(["doctor", "--godot", str(tmp_path / "nope")]) == 3
    assert json.loads(capsys.readouterr().out)["godot"]["ok"] is False


def test_doctor_with_fake_godot(tmp_path, capsys):
    g = fake_godot(tmp_path, 'echo "4.7.2.stable.official"')
    assert gh.main(["doctor", "--godot", g]) == 0
    assert "4.7.2" in json.loads(capsys.readouterr().out)["godot"]["version"]


def test_filter_lines_include_exclude_head_tail():
    text = "saved a\nERROR: 5 leaked\nSCRIPT ERROR x\nsaved b\nnoise"
    assert gh.filter_lines(text, include=r"saved|SCRIPT|ERROR: [^5]") == [
        "saved a", "SCRIPT ERROR x", "saved b"
    ]
    assert gh.filter_lines(text, exclude=r"leak|in use|Paged", tail=2) == ["saved b", "noise"]
    assert gh.filter_lines("a\nb\nc", head=1, tail=None) == ["a"]
    with pytest.raises(gh.GodotToolError, match="include filter"):
        gh.filter_lines("a", include="(")


def test_build_run_command_write_movie(project):
    cmd = gh.build_run_command(
        "/g", project, "res://scenes/main.tscn",
        write_movie="../renders/work/v9.avi", fixed_fps=30, window_resolution="1280x720",
        rendering_driver="vulkan", game_args=["--movie_v9", "--quality=medium"],
    )
    assert cmd == [
        "/g", "--rendering-driver", "vulkan", "--path", str(project),
        "--write-movie", "../renders/work/v9.avi", "--fixed-fps", "30", "--resolution", "1280x720",
        "res://scenes/main.tscn", "--", "--movie_v9", "--quality=medium",
    ]
    with pytest.raises(gh.GodotToolError, match="write-movie"):
        gh.build_run_command("/g", project, None, write_movie="dir/")
    with pytest.raises(gh.GodotToolError, match="fixed-fps"):
        gh.build_run_command("/g", project, None, fixed_fps=0)
    with pytest.raises(gh.GodotToolError, match="window-resolution"):
        gh.build_run_command("/g", project, None, window_resolution="hd")


def test_cli_filter_and_env_and_movie_dry_run(tmp_path, project, capsys):
    g = fake_godot(tmp_path, 'echo "saved 1"; echo "ERROR: 5 leaked"; echo "HERO_JULES ok"; echo env=$HERO_NO_HAIR_SHADOW; exit 0')
    rc = gh.main(["run", "--project", str(project), "--godot", g,
                  "--filter", r"saved|HERO_JULES|ERROR: [^5]", "--env", "HERO_NO_HAIR_SHADOW=1",
                  "--json"])
    assert rc == 0
    data = json.loads(capsys.readouterr().out)
    assert data["filtered"] == ["saved 1", "HERO_JULES ok"]
    log = tmp_path / "m.log"
    avi = tmp_path / "work" / "faces.avi"
    assert gh.main(["run", "--project", str(project), "--godot", g, "--scene", "res://scenes/main.tscn",
                    "--write-movie", str(avi), "--fixed-fps", "30", "--window-resolution", "1280x720",
                    "--dry-run", "--", "--movie_faces", "--quality=medium"]) == 0
    out = capsys.readouterr().out
    assert "--write-movie" in out and str(avi) in out and "--fixed-fps 30" in out and "--movie_faces" in out
    assert not avi.exists()


def test_parse_env_pairs():
    assert gh.parse_env_pairs(["A=1", "B=x=y"]) == {"A": "1", "B": "x=y"}
    with pytest.raises(gh.GodotToolError):
        gh.parse_env_pairs(["NOVALUE"])
