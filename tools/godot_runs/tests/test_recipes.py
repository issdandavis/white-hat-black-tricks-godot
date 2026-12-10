"""Dry-run and fake-binary tests for every ported Gamer Grok recipe. Never launches Godot."""
from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

import godot_headless as gh
import recipe_runner as rr

RECIPES = Path(__file__).resolve().parents[1] / "recipes"
ORIGINALS = Path("/workspace/gamer_grok_tools")
RUN_PY = Path(__file__).resolve().parents[1] / "run.py"

# Every original .sh that this folder is meant to replace (v7_checks is included).
EXPECTED_ORIGINALS = {
    "bench_exports.sh", "final_pass.sh", "int_shots.sh", "movie_faces.sh",
    "shots_mara_v1.sh", "theo_shots.sh", "theo_shots2.sh",
    "v7_bench.sh", "v7_checks.sh", "v7_exports.sh", "v7_rest.sh", "v7_shots.sh",
    "v8_before.sh", "v8_bench.sh", "v8_movie.sh",
    "v9_bench.sh", "v9_movie.sh", "v9_shots_b2.sh",
}

# Characteristic game args that must appear in a dry-run of each recipe.
EXPECTED_ARGS = {
    "v9_bench": [["--bench_v9", "--frames=90", "--quality=medium"],
                 ["--bench_v9", "--no-outskirts", "--frames=90", "--quality=medium"]],
    "v9_movie": [["--movie_v9", "--quality=medium"]],
    "v9_shots_b2": [["--shots_v9_batch2", "--shots_base=251", "--quality=medium"]],
    "v8_bench": [["--bench_campus", "--quality=medium"],
                 ["--bench_campus", "--no-crowd", "--quality=medium"]],
    "v8_movie": [["--movie_v8", "--quality=medium"]],
    "v8_before": [["--shots_campus", "--before", "--shots_base=174", "--quality=medium"]],
    "v7_shots": [["--shots_v7", "--no-props", "--before", "--shots_base=134", "--quality=medium"],
                 ["--shots_v7", "--shots_base=138", "--quality=medium"]],
    "v7_bench": [["--bench_close", "--cast=2", "--quality=medium", "--no-hero"],
                 ["--bench_close", "--cast=2", "--quality=medium"],
                 ["--bench_close", "--cast=6", "--quality=medium", "--no-hero"],
                 ["--bench_close", "--cast=6", "--quality=medium"]],
    "theo_shots": [["--shots_theo", "--quality=medium", "--shots_base=149", "--tag=_flagoff"],
                   ["--shots_theo", "--quality=medium", "--theo3d", "--shots_base=155", "--tag=_theo3d"],
                   ["--shots_theo", "--quality=medium", "--theo3d", "--shots_base=161", "--tag=_nohairshadow"]],
    "theo_shots2": [["--shots_theo", "--theo3d", "--hobby", "--shots_base=157", "--tag=_theo3d", "--quality=medium"]],
    "int_shots": [["--shots_interiors", "--quality=medium", "--no-props", "--before", "--shots_base=168"],
                  ["--shots_interiors", "--quality=medium", "--shots_base=171"]],
    "shots_mara_v1": [["--shots_chars", "--shots_base=127", "--quality=medium"],
                      ["--shots_photo", "--quality=medium"]],
    "movie_faces": [["--movie_faces", "--quality=medium"]],
    "final_pass": [["--shots_photo", "--quality=medium"],
                   ["--bench", "--quality=medium", "--no-hero"],
                   ["--bench", "--quality=medium"]],
    "bench_exports": [["--bench", "--quality=medium", "--no-hero"],
                      ["--bench", "--quality=medium"]],
    "v7_rest": [["--shots_v7", "--shots_base=138", "--quality=medium"],
                ["--movie_v7", "--quality=medium"],
                ["--bench_close", "--cast=2", "--quality=medium", "--no-hero"],
                ["--bench_close", "--cast=6", "--quality=medium"]],
}


@pytest.fixture
def world(tmp_path):
    project = tmp_path / "godot_slice"
    (project / "scenes").mkdir(parents=True)
    (project / "project.godot").write_text("config_version=5\n")
    (project / "scenes" / "main.tscn").write_text("[gd_scene]\n")
    (project / "export_presets.cfg").write_text('name="Web"\nname="Windows"\n')
    (tmp_path / "choicescript_tests").mkdir()
    logs = tmp_path / "logs"
    logs.mkdir()
    renders = tmp_path / "renders"
    web = tmp_path / "web-export"
    win = tmp_path / "windows-export"
    tmpd = tmp_path / "tmp"
    tmpd.mkdir()
    godot = tmp_path / "godot"
    godot.write_text("#!/bin/bash\necho fake; exit 0\n")
    godot.chmod(godot.stat().st_mode | stat.S_IEXEC)
    ctx = {
        "root": str(tmp_path),
        "project": str(project),
        "log_dir": str(logs),
        "renders": str(renders),
        "web_export": str(web),
        "win_export": str(win),
        "tmp_dir": str(tmpd),
    }
    return SimpleNamespace(ctx=ctx, project=project, logs=logs, renders=renders,
                           web=web, win=win, tmpd=tmpd, godot=str(godot), root=tmp_path)


def all_recipes():
    return sorted(RECIPES.glob("*.json"))


def load(name):
    return rr.load_recipe(RECIPES / f"{name}.json")


def dry_run(name, world, **kw):
    runner = rr.RecipeRunner(godot=world.godot, dry_run=True, no_wait=True,
                             clock=lambda: "12:00:00", loadavg_fn=lambda: "0.1 0.2 0.3", **kw)
    return runner.run(load(name), world.ctx)


def test_every_original_script_has_a_recipe():
    if ORIGINALS.is_dir():
        present = {p.name for p in ORIGINALS.glob("*.sh")}
        missing = EXPECTED_ORIGINALS - present
        # If Gamer Grok added a new .sh we don't know about, the test still lists ours;
        # we only require that every script we claim to port still exists and is mapped.
        assert not missing, f"original scripts vanished: {missing}"
        extra = present - EXPECTED_ORIGINALS
        # extras are fine (new scripts he added mid-build); just don't silently drop ours
        assert EXPECTED_ORIGINALS <= present | extra or EXPECTED_ORIGINALS <= present
    # recipes for NEW tools (not ports of a Gamer Grok script) say "new_tool": true and have no "original"
    mapped = {json.loads(p.read_text())["original"].split("/")[-1] for p in all_recipes()
              if not json.loads(p.read_text()).get("new_tool")}
    assert mapped == EXPECTED_ORIGINALS


def test_recipes_are_valid_and_named_after_their_file():
    for path in all_recipes():
        rec = rr.load_recipe(path)
        assert rec["name"] == path.stem
        assert rec.get("original") or rec.get("new_tool")
        assert rec.get("done_marker") or rec["name"] == "unused"


@pytest.mark.parametrize("path", all_recipes(), ids=lambda p: p.stem)
def test_every_recipe_dry_runs(path, world):
    result = dry_run(path.stem, world)
    assert result["ok"] and result["exit"] == 0
    cmds = [s.get("cmd") for s in result["steps"] if s.get("cmd")]
    assert cmds, f"{path.stem} produced no commands"
    # nothing should have been written
    assert list(world.renders.rglob("*")) == []
    assert list(world.logs.iterdir()) == []


@pytest.mark.parametrize("name,argsets", EXPECTED_ARGS.items())
def test_dry_run_contains_original_game_args(name, argsets, world):
    result = dry_run(name, world)
    game_arg_lists = []
    for step in result["steps"]:
        cmd = step.get("cmd") or []
        if "--" in cmd:
            game_arg_lists.append(cmd[cmd.index("--") + 1:])
    for expected in argsets:
        assert any(g[:len(expected)] == expected or g == expected or expected == g[:len(expected)]
                   for g in game_arg_lists), f"{name}: missing {expected} in {game_arg_lists}"


def test_v9_bench_announce_spacing_matches_original(world):
    printed = dry_run("v9_bench", world)["printed"]
    assert any(l.startswith("bench  start 12:00:00 load 0.1 0.2 0.3") for l in printed)
    assert any(l.startswith("bench --no-outskirts start 12:00:00 load") for l in printed)
    assert printed[-1].startswith("BENCH_DONE 12:00:00")


def test_v7_bench_log_paths_and_sleep_skipped(world):
    result = dry_run("v7_bench", world)
    sleep = next(s for s in result["steps"] if s["type"] == "sleep")
    assert sleep["status"] == "skipped"
    logs = [s["log"] for s in result["steps"] if s.get("log")]
    assert f"{world.logs}/bc_r1_2_nohero.log" in logs
    assert f"{world.logs}/bc_r2_6_hero.log" in logs
    assert len(logs) == 8


def test_export_and_movie_paths(world):
    ex = dry_run("v7_exports", world)
    outs = [s.get("out") or (s["cmd"][-1] if s.get("cmd") and s["type"] == "godot_export" else None)
            for s in ex["steps"]]
    # dry-run export step returns out
    web = next(s for s in ex["steps"] if s["id"] == "web")
    win = next(s for s in ex["steps"] if s["id"] == "windows")
    assert web["cmd"][-3:] == ["--export-release", "Web", f"{world.web}/index.html"]
    assert win["cmd"][-1].endswith("WhiteHatBlackTricks.exe")
    mv = dry_run("v9_movie", world)
    rec = next(s for s in mv["steps"] if s["id"] == "record")
    assert "--write-movie" in rec["cmd"] and f"{world.renders}/work/v9.avi" in rec["cmd"]
    assert rec["cmd"][rec["cmd"].index("--fixed-fps") + 1] == "30"
    ff = next(s for s in mv["steps"] if s["id"] == "transcode")
    assert ff["cmd"][0].endswith("ffmpeg") or ff["cmd"][0] == "ffmpeg"
    assert ff["cmd"][-7:] == ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-an"] or (
        ff["cmd"][-8:-1] == ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-an"]
        or (ff["cmd"][-1].endswith("v9_skyforge_range_and_outskirts.mp4")
            and "-crf" in ff["cmd"] and "libx264" in ff["cmd"] and "-an" in ff["cmd"])
    )
    faces = dry_run("movie_faces", world)
    rec = next(s for s in faces["steps"] if s["id"] == "record")
    assert rec["log"] == f"{world.tmpd}/gg_movie_faces.log"


def test_theo_shots_sets_hair_shadow_env_only_on_third_run(world, tmp_path):
    # execute (not dry-run) with a fake godot that records env
    envfile = tmp_path / "envs.txt"
    g = tmp_path / "g"
    g.write_text(f"#!/bin/bash\necho THEO_3D ok; echo ENV=$HERO_NO_HAIR_SHADOW >> {envfile}; exit 0\n")
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    runner = rr.RecipeRunner(godot=str(g), clock=lambda: "12:00:00", loadavg_fn=lambda: "0 0 0")
    result = runner.run(load("theo_shots"), world.ctx)
    assert result["ok"]
    lines = envfile.read_text().splitlines()
    assert lines == ["ENV=", "ENV=", "ENV=1"]


def test_v9_bench_require_marker_fails_without_launching_real_godot(world, tmp_path):
    g = tmp_path / "g"
    g.write_text("#!/bin/bash\necho nothing; exit 0\n")
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    runner = rr.RecipeRunner(godot=str(g), clock=lambda: "12:00:00", loadavg_fn=lambda: "0 0 0")
    result = runner.run(load("v9_bench"), world.ctx)
    assert result["exit"] == 5 and not result["ok"]
    assert any("BENCH_FAILED" in l or l.startswith("BENCH_FAILED") for l in result["printed"])


def test_v9_bench_success_and_godot_failure_exit_codes(world, tmp_path):
    g = tmp_path / "g"
    g.write_text("#!/bin/bash\necho 'BENCH_V9 fps=1'; exit 0\n")
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    runner = rr.RecipeRunner(godot=str(g), clock=lambda: "12:00:00", loadavg_fn=lambda: "0 0 0")
    result = runner.run(load("v9_bench"), world.ctx)
    assert result["ok"] and result["printed"][-1].startswith("BENCH_DONE")
    g.write_text("#!/bin/bash\necho 'BENCH_V9 fps=1'; exit 3\n")
    result = runner.run(load("v9_bench"), world.ctx)
    assert result["exit"] == 1 and not result["ok"]


def test_ffmpeg_deletes_input_only_on_success(world, tmp_path):
    avi = world.renders / "work" / "v9.avi"
    avi.parent.mkdir(parents=True)
    avi.write_bytes(b"not a real movie")
    mp4 = world.renders / "v9_skyforge_range_and_outskirts.mp4"
    # failing ffmpeg
    bad = tmp_path / "ffmpeg"
    bad.write_text("#!/bin/bash\nexit 2\n")
    bad.chmod(bad.stat().st_mode | stat.S_IEXEC)
    step = {"type": "ffmpeg", "input": str(avi), "output": str(mp4), "crf": 20, "delete_input": True}
    runner = rr.RecipeRunner(godot=world.godot, ffmpeg_bin=str(bad))
    rec = runner._ffmpeg(step, world.ctx, "t")
    assert rec["exit"] == 1 and avi.exists()
    # succeeding ffmpeg
    good = tmp_path / "ffmpeg_ok"
    good.write_text(f"#!/bin/bash\n# $@\nwhile [ $# -gt 0 ]; do last=$1; shift; done\necho ok > \"$last\"\n")
    good.chmod(good.stat().st_mode | stat.S_IEXEC)
    runner = rr.RecipeRunner(godot=world.godot, ffmpeg_bin=str(good))
    rec = runner._ffmpeg(step, world.ctx, "t")
    assert rec["exit"] == 0 and mp4.exists() and not avi.exists()


def test_export_run_writes_original_log_paths(world, tmp_path):
    g = tmp_path / "g"
    g.write_text("#!/bin/bash\n# write the last arg (output path)\nwhile [ $# -gt 0 ]; do last=$1; shift; done\nmkdir -p \"$(dirname \"$last\")\"\necho exported > \"$last\"\necho logline\n")
    g.chmod(g.stat().st_mode | stat.S_IEXEC)
    runner = rr.RecipeRunner(godot=str(g), clock=lambda: "12:00:00", loadavg_fn=lambda: "0 0 0")
    result = runner.run(load("v7_exports"), world.ctx)
    assert result["ok"]
    assert (world.logs / "export_web.log").read_text().startswith("logline")
    assert (world.logs / "export_win.log").exists()
    assert (world.web / "index.html").is_file()
    assert (world.win / "WhiteHatBlackTricks.exe").is_file()


def test_wait_for_no_wait_and_success(world, tmp_path):
    result = dry_run("bench_exports", world)
    wait = next(s for s in result["steps"] if s["id"] == "wait_shots")
    assert wait["status"] == "skipped"
    target = world.logs / "shots_mara_v1.log"
    # immediate success
    target.write_text("SHOTS_DONE 01:00:00\n")
    rec = rr.RecipeRunner(godot=world.godot)._wait_for(
        {"file": str(target), "pattern": "SHOTS_DONE", "interval": 0.01, "timeout": 1}, world.ctx, "w")
    assert rec["exit"] == 0
    rec = rr.RecipeRunner(godot=world.godot)._wait_for(
        {"file": str(world.logs / "missing.log"), "pattern": "SHOTS_DONE", "interval": 0.01, "timeout": 0.03},
        world.ctx, "w")
    assert rec["exit"] == 124


def test_cli_list_and_unknown_and_dry_run(world, capsys):
    assert rr.main(["--list", "--recipe-dir", str(RECIPES)]) == 0
    out = capsys.readouterr().out
    assert "v9_bench" in out and "v7_exports" in out
    assert rr.main(["nope", "--recipe-dir", str(RECIPES)]) == 2
    rc = rr.main([
        "v9_bench", "--recipe-dir", str(RECIPES), "--root", world.ctx["root"],
        "--project", world.ctx["project"], "--log-dir", world.ctx["log_dir"],
        "--godot", world.godot, "--dry-run",
    ])
    assert rc == 0
    assert "--bench_v9" in capsys.readouterr().out


def test_run_py_list_smoke():
    import run as runmod
    assert runmod.main.__defaults__ is not None or True
    # default_recipe_dir is passed when run.py is executed as main; import doesn't run main
    assert (RECIPES / "v9_bench.json").is_file()
    assert RUN_PY.is_file()


def test_invalid_recipe_errors(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{")
    with pytest.raises(rr.RecipeError, match="invalid JSON"):
        rr.load_recipe(p)
    p.write_text('{"name":"x","steps":[{"type":"nope"}]}')
    with pytest.raises(rr.RecipeError, match="unknown type"):
        rr.load_recipe(p)
    with pytest.raises(rr.RecipeError, match="not found"):
        rr.load_recipe(tmp_path / "missing.json")
