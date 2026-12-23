import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(HERE, "wb")


def wb(world, *args, agent="alice", check=None):
    env = dict(os.environ, WB_WORLD=world, WB_AGENT=agent)
    p = subprocess.run([WB, *args], capture_output=True, text=True, env=env, timeout=60)
    if check is not None:
        assert p.returncode == check, (p.returncode, p.stdout, p.stderr)
    return p


@pytest.fixture
def w(tmp_path, assets_dir):
    d = str(tmp_path / "cw")
    wb(d, "init", "--name", "cli", "--cols", "2", "--rows", "1", "--region-size", "20", "--asset-root", assets_dir,
       check=0)
    return d


def test_full_cli_flow(w, tmp_path):
    wb(w, "claim", "r0_0", check=0)
    r = wb(w, "op", "place", "--asset", "builtin:bench", "--pos", "5,5", "--tags", "bench", "--json", check=0)
    assert json.loads(r.stdout)["results"][0]["id"] == "e-r0_0-1"
    wb(w, "op", "add_path", "--points", "2,10 20,10", "--kind", "road", "--width", "4", check=0)
    wb(w, "op", "paint_zone", "--zone", "grass", "--rect", "0,0,16,20", check=0)
    wb(w, "op", "spawn_npc", "--archetype", "student.skater", "--pos", "8,8", check=0)
    wb(w, "op", "--op-json", '{"type":"move","id":"e-r0_0-1","rot_y":90}', check=0)
    batch = tmp_path / "b.json"
    batch.write_text(json.dumps([{"type": "place", "asset": "builtin:lamp", "pos": [3, 0, 3]},
                                 {"type": "place", "asset": "builtin:lamp", "pos": [12, 0, 3]}]))
    wb(w, "op", "--batch", str(batch), check=0)
    st = json.loads(wb(w, "status", "--json", check=0).stdout)
    assert st["regions"]["r0_0"]["holder"] == "alice" and st["regions"]["r0_0"]["entities"] == 3
    assert "r0_0|r1_0" in wb(w, "status", check=0).stdout
    # bob is refused on the region and on the seam
    assert wb(w, "claim", "r0_0", agent="bob").returncode == 3
    wb(w, "claim", "r1_0", agent="bob", check=0)
    p = wb(w, "op", "add_path", "--points", "20,10 30,10", "--kind", "road", "--width", "4", agent="bob")
    assert p.returncode == 3 and "seam r0_0|r1_0 is held by alice" in p.stderr
    wb(w, "release", "--seams-only", check=0)
    wb(w, "op", "add_path", "--points", "20,10 30,10", "--kind", "road", "--width", "4", agent="bob", check=0)
    wb(w, "snapshot", "--name", "one", check=0)
    v = wb(w, "validate", "--json")
    assert v.returncode == 0, v.stdout
    wb(w, "op", "remove", "--id", "e-r0_0-1", check=0)
    d = wb(w, "diff", "one", "live", check=0)
    assert "removed: e-r0_0-1" in d.stdout
    log = json.loads(wb(w, "log", "--region", "r0_0", "--json", check=0).stdout)["records"]
    wb(w, "rollback", "--region", "r0_0", "--to-seq", str(log[-2]["seq"]), check=0)
    assert "No differences" in wb(w, "diff", "one", "live", check=0).stdout
    pv = wb(w, "preview", "--out", str(tmp_path / "p.png"), check=0)
    assert os.path.getsize(tmp_path / "p.png") > 100 and "wrote" in pv.stdout
    ex = wb(w, "export", "--out", str(tmp_path / "gd"), "--json", check=0)
    out = json.loads(ex.stdout)
    assert out["counts"]["paths"] == 2 and "chunks" in out["format"]
    assert (tmp_path / "gd" / "world_build" / "chunks" / "r0_0.manifest.json").exists()
    wb(w, "export", "--out", str(tmp_path / "gd2"), "--with-loader", check=0)
    assert (tmp_path / "gd2" / "world_build" / "cli.world.json").exists()
    wb(w, "verify", check=0)
    assert "released" in wb(w, "release", check=0).stdout


def test_cli_errors(w, tmp_path):
    p = wb(w, "op", "place", "--asset", "builtin:bench", "--pos", "5,5")
    assert p.returncode == 3 and "wb claim" in p.stderr
    wb(w, "claim", "r0_0", check=0)
    p = wb(w, "op", "place", "--asset", "builtin:bench", "--pos", "five,5")
    assert p.returncode == 2 and "comma-separated numbers" in p.stderr
    p = wb(w, "op", "place", "--asset", "builtin:bench", "--pos", "5,5", "--json", "--tags", "Bad")
    assert p.returncode == 2 and json.loads(p.stdout)["error"] == "bad_input"
    assert wb(w, "op").returncode == 2
    assert wb(w, "op", "--batch", str(tmp_path / "nope.json")).returncode == 2
    env = {k: v for k, v in os.environ.items() if k not in ("WB_WORLD", "WB_AGENT")}
    p = subprocess.run([WB, "status"], capture_output=True, text=True, env=env)
    assert p.returncode == 2 and "WB_WORLD" in p.stderr
    p = subprocess.run([WB, "--world", str(tmp_path / "none"), "status"], capture_output=True, text=True, env=env)
    assert p.returncode == 2 and "wb init" in p.stderr
    p = wb(w, "claim", "r0_0", agent="")
    assert p.returncode == 2


def test_validate_exit_code(w):
    wb(w, "claim", "r0_0", check=0)
    wb(w, "op", "add_path", "--points", "2,10 20,10", check=0)
    wb(w, "claim", "r1_0", agent="bob", check=0)
    wb(w, "release", "--seams-only", check=0)
    wb(w, "op", "place", "--asset", "builtin:bench", "--pos", "30,5", agent="bob", check=0)
    p = wb(w, "validate")
    assert p.returncode == 1 and "path_port" in p.stdout
    assert wb(w, "validate", "--strict").returncode == 1
