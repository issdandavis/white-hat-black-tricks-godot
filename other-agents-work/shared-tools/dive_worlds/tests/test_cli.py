import json
import os

from conftest import run_cli

SECRET = "xai-CLISECRET-abcdef0123456789"


def test_generate_writes_everything(tmp_path):
    out = tmp_path / "w"
    p = run_cli(["generate", "--seed", "7", "--rank", "B", "--theme", "cyber_ruin", "--out", str(out), "--wb-build"])
    assert p.returncode == 0, p.stderr
    assert p.stdout.startswith("DIVE-GEN PASS")
    for f in ("world.json", "report.md", "report.json", "wb_layout.json", "wb_preview.png", "maps/floor_1.png",
              "maps/world_card.png", ".dive_gen_out"):
        assert (out / f).exists(), f
    rep = json.load(open(out / "report.json"))
    assert rep["ok"] and rep["schema"] == "dive_worlds/report/1" and rep["world_build"]["errors"] == []


def test_generate_json_and_determinism(tmp_path):
    a = run_cli(["--json", "generate", "--keywords", "lanternlit,golden,echo", "--out", str(tmp_path / "a"), "--no-png"])
    b = run_cli(["--json", "generate", "--keywords", "lanternlit golden echo", "--out", str(tmp_path / "b"), "--no-png"])
    assert a.returncode == 0 and b.returncode == 0
    assert json.loads(a.stdout)["id"] == json.loads(b.stdout)["id"]
    assert open(tmp_path / "a" / "world.json").read() == open(tmp_path / "b" / "world.json").read()


def test_out_exists_refusal_and_force(tmp_path):
    out = tmp_path / "w"
    assert run_cli(["generate", "--seed", "1", "--out", str(out), "--no-png"]).returncode == 0
    assert run_cli(["generate", "--seed", "1", "--out", str(out), "--no-png"]).returncode == 2
    assert run_cli(["generate", "--seed", "2", "--out", str(out), "--no-png", "--force"]).returncode == 0
    other = tmp_path / "foreign"
    other.mkdir()
    (other / "world.json").write_text("{}")
    p = run_cli(["generate", "--seed", "1", "--out", str(other), "--force", "--no-png"])
    assert p.returncode == 2 and "not written by dive-gen" in p.stderr


def test_bad_input_exit_2(tmp_path):
    for args in (["generate", "--rank", "Z", "--out", str(tmp_path / "x")],
                 ["generate", "--theme", "moon", "--out", str(tmp_path / "x")],
                 ["generate", "--keywords", "only,two", "--out", str(tmp_path / "x")],
                 ["validate", str(tmp_path / "missing.json")],
                 ["keywords", "a", "b"], ["frobnicate"]):
        p = run_cli(args)
        assert p.returncode == 2, (args, p.stdout, p.stderr)


def test_validate_pass_and_fail(tmp_path):
    out = tmp_path / "w"
    run_cli(["generate", "--seed", "3", "--out", str(out), "--no-png"])
    assert run_cli(["validate", str(out / "world.json")]).returncode == 0
    w = json.load(open(out / "world.json"))
    w["floors"][0]["rooms"][0]["title"] = "Welcome to Aincrad"
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(w))
    p = run_cli(["--json", "validate", str(bad)])
    assert p.returncode == 1 and not json.loads(p.stdout)["ok"]
    (tmp_path / "junk.json").write_text("{not json")
    assert run_cli(["validate", str(tmp_path / "junk.json")]).returncode == 2


def test_map_wb_flavor_subcommands(tmp_path):
    out = tmp_path / "w"
    run_cli(["generate", "--seed", "8", "--rank", "C", "--theme", "data_forest", "--out", str(out), "--no-png"])
    wj = str(out / "world.json")
    p = run_cli(["--json", "map", wj, "--out", str(tmp_path / "maps")])
    assert p.returncode == 0 and len(json.loads(p.stdout)["pngs"]) == 3
    p = run_cli(["wb", wj, "--layout", str(tmp_path / "l.json"), "--world", str(tmp_path / "wbw"), "--preview", str(tmp_path / "pv.png")])
    assert p.returncode == 0 and p.stdout.startswith("WB PASS"), p.stdout + p.stderr
    assert run_cli(["wb", wj, "--world", str(tmp_path / "wbw")]).returncode == 2       # existing world
    assert run_cli(["wb", wj]).returncode == 2
    p = run_cli(["--json", "flavor", wj, "--provider", "mock", "--out", str(tmp_path / "fl.json")])
    assert p.returncode == 0 and json.loads(p.stdout)["accepted"] > 0
    assert (tmp_path / "fl.flavor_report.json").exists()
    p = run_cli(["flavor", wj, "--provider", "mock", "--mock-scenario", "malformed", "--out", str(tmp_path / "f2.json")])
    assert p.returncode == 1


def test_keywords_and_list():
    p = run_cli(["keywords", "rusted", "boiling", "giant"])
    assert p.returncode == 0 and "rank=A" in p.stdout
    for what in ("themes", "ranks", "archetypes", "keywords"):
        assert run_cli(["list", what]).returncode == 0
    p = run_cli(["--json", "list", "themes"])
    assert "campus_mirror" in json.loads(p.stdout)


def test_env_errors_exit_3(tmp_path):
    out = tmp_path / "w"
    run_cli(["generate", "--seed", "8", "--out", str(out), "--no-png"])
    p = run_cli(["wb", str(out / "world.json"), "--world", str(tmp_path / "x")], env_extra={"DIVE_WB_PATH": "/nonexistent"})
    assert p.returncode == 3, p.stderr
    p = run_cli(["flavor", str(out / "world.json"), "--provider", "grok", "--out", str(tmp_path / "f.json")],
                env_extra={"DIVE_LLM_PATH": "/nonexistent", "XAI_API_KEY": SECRET})
    assert p.returncode == 3 and SECRET not in p.stdout + p.stderr


def test_missing_key_exit_2_and_never_printed(tmp_path, fake_llm):
    out = tmp_path / "w"
    run_cli(["generate", "--seed", "8", "--out", str(out), "--no-png"])
    p = run_cli(["flavor", str(out / "world.json"), "--provider", "grok", "--out", str(tmp_path / "f.json")])
    assert p.returncode == 2 and "XAI_API_KEY" in p.stderr
    s = fake_llm("echo_auth_500")
    p = run_cli(["flavor", str(out / "world.json"), "--provider", "grok", "--base-url", s.base_url, "--timeout", "5",
                 "--out", str(tmp_path / "f.json")], env_extra={"XAI_API_KEY": SECRET})
    assert p.returncode == 3
    assert SECRET not in p.stdout and SECRET not in p.stderr


def test_generate_with_flavor_against_fake_grok(tmp_path, fake_llm):
    s = fake_llm("ok")
    out = tmp_path / "w"
    p = run_cli(["generate", "--seed", "5", "--out", str(out), "--no-png", "--flavor", "grok", "--base-url", s.base_url],
                env_extra={"XAI_API_KEY": SECRET})
    assert p.returncode == 0, p.stderr
    for f in ("world.json", "report.md", "report.json"):
        assert SECRET not in open(out / f).read()
    assert SECRET not in p.stdout + p.stderr


def test_demo(tmp_path):
    p = run_cli(["--json", "demo", "--out", str(tmp_path / "demo")])
    assert p.returncode == 0, p.stderr
    rows = json.loads(p.stdout)["worlds"]
    assert len(rows) == 6 and all(r["errors"] == 0 for r in rows)
    assert (tmp_path / "demo" / "DEMO_INDEX.md").exists()
    assert all((tmp_path / "demo" / r["id"] / "report.md").exists() for r in rows)
    assert any(os.path.isdir(tmp_path / "demo" / r["id"] / "godot_export") for r in rows)
