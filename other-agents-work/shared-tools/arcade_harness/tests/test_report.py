import json

from arcadeh.ladder import SimSpec
from arcadeh.run import run_all


def test_full_run_writes_report(tmp_path, spec):
    out = tmp_path / "rep"
    r = run_all(spec, seed=7, episodes=60, out_dir=out, sweep_episodes=10, fresh_processes=1, jobs=4)
    for f in ("report.json", "report.md", "separation.png", "sweeps.png", "frames.json", "contact_sheet.png"):
        assert (out / f).is_file(), f
    d = json.loads((out / "report.json").read_text())
    assert d["schema"] == "arcade-report/1" and d["run_id"] == r["run_id"]
    assert set(d["gates"]) == {"P0", "P1", "P2", "P3", "P4", "P5"}
    assert d["gates"]["P0"]["contract"]["determinism"]["fresh_processes"]["identical"]
    assert d["gates"]["P4"]["status"] == "pending"
    md = (out / "report.md").read_text()
    for s in ("Promotion gates", "Findings", "Bot ladder", "Separation curve", "Sensitivity sweeps", "Vision rubric", "P5 port pack"):
        assert s in md
    if d["gates"]["P5"]["status"] != "blocked":
        t = json.loads((out / "tuning" / "parry_timing.json").read_text())
        assert t["entries"] and t["entries"][0]["cabinet_id"] == "parry_pulse_ref"
    gates_order = [f["gate"] for f in d["findings"]]
    assert gates_order == sorted(gates_order)


def test_report_is_reproducible(tmp_path, spec):
    a = run_all(spec, seed=3, episodes=20, out_dir=tmp_path / "a", sweep_episodes=5, fresh_processes=0, do_capture=False)
    b = run_all(spec, seed=3, episodes=20, out_dir=tmp_path / "b", sweep_episodes=5, fresh_processes=0, do_capture=False)
    strip = lambda r: {k: v for k, v in r.items() if k not in ("artifacts",)}
    assert json.dumps(strip(a), sort_keys=True, default=str) == json.dumps(strip(b), sort_keys=True, default=str)


def test_human_yes_makes_port_pack_ready(tmp_path, spec):
    h = tmp_path / "human.md"
    h.write_text("Fun: yes\n")
    r = run_all(spec, seed=7, episodes=120, out_dir=tmp_path / "r", sweep_episodes=10, fresh_processes=0, human=h, jobs=4)
    assert r["gates"]["P4"]["status"] == "pass"
    if all(r["gates"][g]["status"] != "fail" for g in ("P0", "P1", "P2", "P3")):
        assert r["gates"]["P5"]["status"] == "ready"
