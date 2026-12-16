import json
import os
import struct
import subprocess
import sys

import pytest

from conftest import small_region, ROOT
from region_sim.export import checks, growth_log, heightmap, region_doc, report
from region_sim.render import WB_DIR, write_maps


def _png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", head[16:24])


def test_heightmap_roundtrips_through_world_build(region, tmp_path):
    R = region
    r16, meta = heightmap(R, str(tmp_path))
    assert os.path.getsize(r16) == R.W * R.H * 2
    if WB_DIR not in sys.path:
        sys.path.insert(0, WB_DIR)
    from world_build.terrain import Heightmap
    hm = Heightmap.load(r16)
    span = max(R.h) - min(R.h)
    sample = getattr(hm, "sample", None) or getattr(hm, "height_at")
    for i in (0, R.W * 7 + 5, R.W * R.H - 1, R.settlements[0]["cell"]):
        x, z = R.xz(i)
        y = sample(x, z)
        y = y[0] if isinstance(y, tuple) else y
        assert abs(y - R.h[i]) <= span / 65535 * 1.5 + 1e-6


def test_region_doc_and_files(region, tmp_path):
    R = region
    doc = region_doc(R)
    assert doc["schema"] == "region-sim/1" and len(doc["digest"]) == 16
    assert {s["id"] for s in doc["settlements"]} == {s["id"] for s in R.settlements}
    for s in doc["settlements"]:
        assert s["economy"] and s["faction"] and s["mood"] and s["links"]
    assert doc["roads"] and all(r["kind"] in ("street", "arterial", "highway") for r in doc["roads"])
    assert doc["zones"]["columns"][:3] == ["x", "z", "kind"]
    json.dumps(doc)
    jp, mp = growth_log(R, str(tmp_path))
    assert len(open(jp).read().splitlines()) == R.days + 1
    assert "| day |" in open(mp).read()
    files = write_maps(R, str(tmp_path / "maps"), px=3)
    assert set(files) == {"height", "rivers", "zones", "roads", "overview"}
    for p in files.values():
        w, h = _png_size(p)
        assert w >= R.W * 3 and h >= R.H * 3
    chk = checks(R)
    assert all(c["ok"] for c in chk), [c for c in chk if not c["ok"]]
    rep = report(R, str(tmp_path), doc, chk, files, wb={"skipped": True})
    assert rep["verdict"] == "PASS"
    assert "PASS" in open(tmp_path / "report.md").read()


@pytest.mark.skipif(not os.path.isdir(WB_DIR), reason="world_build not present")
def test_world_build_export_validates(tmp_path):
    from region_sim.export_wb import export_world
    R = small_region(seed=3, size=64, days=4)
    r16, meta = heightmap(R, str(tmp_path / "hm"))
    os.makedirs(tmp_path / "maps", exist_ok=True)
    res = export_world(R, str(tmp_path), r16, meta, region_m=512.0, max_trees=200, run_export=True)
    assert res["ops_refused"] == 0, res["refused_examples"]
    assert res["validate"]["exit"] == 0 and res["validate"]["errors"] == 0, res["validate"]
    assert res["export_exit"] == 0 and res["ok"]
    man = json.load(open(tmp_path / "wb_export" / "world_build" / "EXPORT_MANIFEST.json"))
    assert man["heightmap"]["grid"] == [R.W, R.H]
    assert man["counts"]["paths"] > 0 and man["counts"]["entities"] > 0


def test_world_build_region_size_must_fit_cells(region, tmp_path):
    from region_sim.errors import BadInput
    from region_sim.export_wb import export_world
    with pytest.raises(BadInput):
        export_world(region, str(tmp_path), "x", "y", region_m=500.0)


def _cli(*args, env=None):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run([os.path.join(ROOT, "region-sim"), *args], capture_output=True, text=True, env=e, timeout=600)


def test_cli_run_quick(tmp_path):
    p = _cli("run", "--seed", "3", "--size", "64", "--days", "3", "--no-wb", "--out", str(tmp_path), "--quiet")
    assert p.returncode == 0, p.stderr
    assert p.stdout.startswith("REGION-SIM PASS")
    for f in ("region.json", "report.md", "report.json", "growth_log.md", "growth_log.jsonl", "decisions.jsonl",
              "maps/overview.png", "heightmap/region.r16", "heightmap/heightmap_meta.json"):
        assert (tmp_path / f).exists(), f
    p2 = _cli("run", "--seed", "3", "--size", "64", "--days", "3", "--no-wb", "--out", str(tmp_path / "b"), "--json")
    assert json.loads(p2.stdout)["digest"] == json.load(open(tmp_path / "report.json"))["digest"]


@pytest.mark.parametrize("args", [["run", "--size", "10", "--out", "x"], ["run", "--satellites", "7", "--out", "x"],
                                  ["run"], ["bogus"], ["run", "--policy", "llm", "--provider", "mock",
                                                       "--mock-scenario", "nope", "--out", "x"]])
def test_cli_bad_input_exit_2(args, tmp_path):
    p = subprocess.run([os.path.join(ROOT, "region-sim"), *args], capture_output=True, text=True, timeout=120,
                       cwd=str(tmp_path))
    assert p.returncode == 2


def test_cli_missing_key_exit_2_and_never_prints_keys(tmp_path):
    p = _cli("run", "--policy", "llm", "--provider", "grok", "--size", "48", "--out", str(tmp_path),
             env={"XAI_API_KEY": ""})
    assert p.returncode == 2 and "XAI_API_KEY" in p.stderr
    p = _cli("providers", env={"XAI_API_KEY": "xai-supersecretvalue"})
    assert p.returncode == 0 and "XAI_API_KEY=set" in p.stdout and "supersecret" not in p.stdout + p.stderr


def test_cli_mock_llm_run(tmp_path):
    p = _cli("run", "--seed", "5", "--size", "56", "--days", "2", "--no-wb", "--policy", "llm", "--provider", "mock",
             "--mock-scenario", "malformed", "--out", str(tmp_path), "--quiet")
    assert p.returncode == 0, p.stderr
    rep = json.load(open(tmp_path / "report.json"))
    assert rep["policy_stats"]["fallback"] > 0 and rep["llm_usage"]["calls"] > 0


def test_cli_roles():
    p = _cli("roles")
    assert p.returncode == 0 and "river_carver" in p.stdout and "mayor" in p.stdout


def test_cli_env_error_exit_3(tmp_path):
    p = _cli("run", "--size", "48", "--days", "1", "--out", str(tmp_path), "--quiet",
             env={"REGION_SIM_WORLD_BUILD": str(tmp_path / "nowhere")})
    assert p.returncode == 3 and "world_build" in p.stderr
