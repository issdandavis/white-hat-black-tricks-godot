import json
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import EXAMPLES, TOOL

NPC = str(TOOL / "npc")


def run(*args, cwd=None):
    return subprocess.run([sys.executable, NPC, *map(str, args)], capture_output=True, text=True, cwd=cwd, timeout=120)


def test_archetypes_and_schema():
    r = run("archetypes")
    assert r.returncode == 0 and "barista" in r.stdout and "librarian" in r.stdout
    r = run("schema")
    assert r.returncode == 0 and r.stdout.strip().endswith("npc_definition.schema.json")
    r = run("schema", "--world", "--print")
    assert json.loads(r.stdout)["title"].startswith("Agentic NPC toy world")


def test_new_then_validate(tmp_path):
    out = tmp_path / "gus.json"
    r = run("new", "--archetype", "bus_driver", "--id", "gus", "--name", "Gus*", "--param", "home=home_a",
            "--set", "personality.traits.extraversion=0.3", "--out", out)
    assert r.returncode == 0, r.stderr
    d = json.loads(out.read_text())
    assert d["id"] == "gus" and d["personality"]["traits"]["extraversion"] == 0.3
    assert run("validate", out).returncode == 0
    # bus_stop doesn't afford work:driver in the builtin world -> world check fails with a clear message
    r = run("validate", out, "--world", "builtin")
    assert r.returncode == 1 and "does not afford 'work:driver'" in r.stdout
    # refuse to overwrite without --force; --force keeps a backup
    assert run("new", "--archetype", "bus_driver", "--id", "gus", "--name", "Gus*", "--out", out).returncode == 2
    assert run("new", "--archetype", "bus_driver", "--id", "gus", "--name", "Gus*", "--out", out, "--force").returncode == 0
    assert list(tmp_path.glob("gus.json.bak-*"))


def test_validate_reports_and_json(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"schema_version": "1.0", "id": "x"}))
    r = run("validate", EXAMPLES, bad, "--json")
    assert r.returncode == 1
    rep = json.loads(r.stdout)
    assert not rep["ok"] and any("missing required field 'identity'" in e["message"] for f in rep["files"] for e in f["errors"])
    assert run("validate", EXAMPLES, "--world", "builtin", "--strict").returncode == 0
    assert run("validate", tmp_path / "missing.json").returncode == 1
    assert run("new", "--archetype", "nope", "--id", "a", "--name", "A").returncode == 2


def test_simulate_inspect_diff(tmp_path):
    a_log, a_md = tmp_path / "a.json", tmp_path / "a.md"
    r = run("simulate", EXAMPLES, "--seed", 7, "--log", a_log, "--md", a_md)
    assert r.returncode == 0, r.stderr
    assert "simulated 3 NPC(s)" in r.stdout and a_md.read_text().startswith("# A day in the life")
    assert run("simulate", EXAMPLES, "--seed", 7, "--log", a_log).returncode == 2         # exists, no --force
    r = run("inspect", a_log, "--npc", "mara", "--at", "D1 12:05")
    assert r.returncode == 0 and "mara chose" in r.stdout and "| rank | goal |" in r.stdout
    r = run("inspect", a_log, "--npc", "mara", "--list")
    assert r.returncode == 0 and "schedule_change" in r.stdout
    r = run("inspect", a_log, "--npc", "mara", "--tick", 0, "--json")
    assert json.loads(r.stdout)["reason"] == "start"
    assert run("inspect", a_log, "--npc", "zeus").returncode == 2
    # identical rerun -> no change
    b_log = tmp_path / "b.json"
    run("simulate", EXAMPLES, "--seed", 7, "--log", b_log)
    r = run("diff", a_log, b_log)
    assert r.returncode == 0 and "identical tick-by-tick behavior" in r.stdout
    # tuned Theo (never performs, hates crowds) -> diff flags the shift and exits 1
    tuned = tmp_path / "tuned"
    tuned.mkdir()
    for f in EXAMPLES.glob("*.json"):
        d = json.loads(f.read_text())
        if d["id"] == "theo":
            d["needs"]["social"]["weight"] = 0.1
            d["needs"]["fun"]["weight"] = 0.1
            d["schedule"] = [s for s in d["schedule"] if s["action"] == "sleep"]
        (tuned / f.name).write_text(json.dumps(d))
    c_log = tmp_path / "c.json"
    assert run("simulate", tuned, "--seed", 7, "--log", c_log).returncode == 0
    r = run("diff", a_log, c_log, "--threshold", 5)
    assert r.returncode == 1 and "theo:" in r.stdout and "definition changed" in r.stdout
    assert run("diff", a_log, c_log, "--no-fail").returncode == 0
    r = run("diff", a_log, c_log, "--json")
    assert json.loads(r.stdout)["changed"] is True
    bogus = tmp_path / "bogus.json"
    bogus.write_text("{}")
    assert run("diff", a_log, bogus).returncode == 2


def test_simulate_with_local_llm_command(tmp_path):
    fake = tmp_path / "fake_llm.sh"
    fake.write_text("#!/bin/sh\ncat >/dev/null\necho 'Behold, a muffin of destiny.'\n")
    fake.chmod(0o755)
    log = tmp_path / "l.json"
    r = run("simulate", EXAMPLES, "--hours", 6, "--log", log, "--llm-cmd", str(fake))
    assert r.returncode == 0, r.stderr
    data = json.loads(log.read_text())
    assert data["meta"]["dialogue_backend"] == "llm_cmd"
    assert any(e.get("text") == "Behold, a muffin of destiny." for e in data["events"])


def test_export_godot(tmp_path):
    r = run("export-godot", "--defs", EXAMPLES, "--out", tmp_path, "--ticks", 48)
    assert r.returncode == 0, r.stderr
    assert (tmp_path / "data/npc_catalog.json").is_file() and (tmp_path / "data/npc_worlds/harbor_end_slice.json").is_file()
    assert {p.name for p in (tmp_path / "data/npcs").glob("*.json")} == {"mara.json", "theo.json", "ines.json"}
    fx = json.loads((tmp_path / "tests/parity_fixture.json").read_text())
    assert fx["format"] == "agentic_npc.parity/1" and fx["decisions"] and fx["intents"]
    r = run("export-godot", "--defs", EXAMPLES, "--out", tmp_path, "--ticks", 48)
    assert "unchanged" in r.stdout and not list(tmp_path.rglob("*.bak-*"))
