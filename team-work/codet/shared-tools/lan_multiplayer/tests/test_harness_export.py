"""Harness: 3-peer mock run passes 5/5 with reports; CLI exit codes 0/1/2/3. Export: wb import-live round trip."""
import json
import os
import subprocess
import sys

import pytest

from lan_multiplayer import export as X
from lan_multiplayer import harness as H
from lan_multiplayer import proto as P
from conftest import TOOL

HARNESS = str(TOOL / "lan-harness")


def test_harness_mock_run_passes_all_five(reg, tmp_path):
    rep = H.run("mock", None, ("codet", "peyton"), "host", "hz", reg, str(tmp_path / "out"),
                state_dir=str(tmp_path / "state"))
    assert rep["passed"] == 5 and rep["exit"] == 0, json.dumps(rep["checks"], indent=1)
    names = [c["name"] for c in rep["checks"]]
    assert names == ["ports", "peers", "movement", "build", "export"]
    ex = rep["export"]
    assert ex["steps"]["import_live"]["placed"] == 2 and ex["steps"]["validate"]["errors"] == 0
    assert ex["steps"]["reimport_dry_run"]["to_place"] == 0 and ex["readback"]["authors"] == ["agent-codet", "agent-peyton"]
    assert os.path.isfile(tmp_path / "out" / "report.md") and os.path.isfile(tmp_path / "out" / "report.json")
    assert "passed **5/5**" in open(tmp_path / "out" / "report.md").read()
    assert reg.entries("hz") == []          # everything torn down


def run_cli(args, reg, tmp_path, env=None, timeout=120):
    e = dict(os.environ, HBT_LAN_STATE=str(tmp_path / "state"))
    e.update(env or {})
    return subprocess.run([HARNESS, "--registry", reg.path, "--out", str(tmp_path / "o")] + args,
                          capture_output=True, text=True, timeout=timeout, env=e)


def test_harness_cli_exit_0_and_marker(reg, tmp_path):
    p = run_cli(["--mock-lan", "--session", "hc0"], reg, tmp_path)
    assert p.returncode == 0, p.stdout + p.stderr
    assert p.stdout.strip().splitlines()[-1] == "LAN_HARNESS_DONE pass=5/5"


def test_harness_cli_exit_1_when_export_breaks(reg, tmp_path):
    p = run_cli(["--mock-lan", "--session", "hc1"], reg, tmp_path, env={"WB": "/nonexistent/wb"})
    assert p.returncode == 1
    assert "LAN_HARNESS_DONE pass=4/5" in p.stdout
    assert reg.entries("hc1") == []


@pytest.mark.parametrize("args", [["--bots", "codet"], ["--bots", "codet,codet"], ["--bots", "host,codet"],
                                  ["--bots", "Codet,x"], ["--session", "BAD!"], ["--nope"],
                                  ["--godot-snapshot", "--project", "/workspace/college-hacker-game/godot_slice"]])
def test_harness_cli_exit_2(args, reg, tmp_path):
    assert run_cli(args, reg, tmp_path).returncode == 2


def test_harness_cli_exit_3_when_godot_side_not_ready(reg, tmp_path):
    proj = tmp_path / "snap"
    proj.mkdir()
    (proj / "project.godot").write_text("")
    p = run_cli(["--godot-snapshot", "--project", str(proj), "--allow-busy"], reg, tmp_path)
    assert p.returncode == 3 and "environment" in p.stdout


# ------------------------------------------------------------------------------------------------ export
def make_session(sid="ex"):
    st = P.BuildState(sid)
    seq = {}

    def put(bot, **kw):
        seq[bot] = seq.get(bot, 0) + 1
        return st.accept(dict(kw, op_id=f"{bot}:{seq[bot]}", seq=seq[bot]), bot)
    put("codet", action="place", piece="wall", pos=[6, 0, 4.1], rot_y=90)
    put("peyton", action="place", piece="floor", pos=[14, 0, 14])
    put("graphy-2", action="place", piece="bench", pos=[40, 0, 6])
    put("codet", action="place", piece="ramp", pos=[22, 0, 22])
    put("codet", action="undo")
    return st, put


def test_export_round_trip_multi_region_and_resync(tmp_path):
    st, put = make_session()
    sess = st.to_session("host", ["codet", "peyton", "graphy-2", "host"])
    rep = X.export_world(sess, str(tmp_path / "o"))
    assert rep["ok"] and rep["pieces"] == 3 and rep["steps"]["init"]["regions"] == ["r0_0", "r1_0"]
    assert rep["steps"]["import_live"]["placed"] == 3 and rep["steps"]["validate"]["errors"] == 0
    assert sorted(rep["readback"]["op_ids"]) == ["codet:1", "graphy-2:1", "peyton:1"]
    assert all(os.path.isfile(os.path.join(rep["steps"]["export"]["out"], c)) for c in rep["steps"]["export"]["chunks"])
    # the session goes on: peyton removes her floor; re-export into the same world = a sync, not a duplicate
    put("peyton", action="remove", piece_id="peyton-0001")
    rep2 = X.export_world(st.to_session("host"), str(tmp_path / "o2"), world_dir=rep["world"])
    assert rep2["ok"] and rep2["steps"]["import_live"]["removed"] == 1 and rep2["steps"]["import_live"]["placed"] == 0
    assert sorted(rep2["readback"]["op_ids"]) == ["codet:1", "graphy-2:1"]


def test_export_negative_coordinates_get_an_aligned_origin(tmp_path):
    st = P.BuildState("neg")
    st.accept({"op_id": "codet:1", "seq": 1, "action": "place", "piece": "floor", "pos": [-10, 0, -10]}, "codet")
    rep = X.export_world(st.to_session(), str(tmp_path / "o"))
    assert rep["ok"] and rep["steps"]["init"]["origin"] == [-32.0, -32.0]


def test_export_straddling_piece_shifts_a_fresh_world_but_is_refused_by_a_fixed_one(tmp_path):
    st = P.BuildState("str")
    st.accept({"op_id": "codet:1", "seq": 1, "action": "place", "piece": "floor", "pos": [32, 0, 14]}, "codet")
    rep = X.export_world(st.to_session(), str(tmp_path / "o"))          # fresh world: origin shifted off the border
    assert rep["ok"] and rep["steps"]["init"]["origin"][0] % 32 != 0
    fixed = tmp_path / "fixed"
    rc, d, e = X.run_wb(["init", "--world", str(fixed), "--cols", "2", "--rows", "1", "--region-size", "32"])
    assert rc == 0
    with pytest.raises(X.ExportError) as e:
        X.export_world(st.to_session(), str(tmp_path / "o2"), world_dir=str(fixed))
    assert "import-live" in str(e.value) and e.value.report["steps"]["import_live"]["rc"] != 0


def test_export_accepts_a_game_build_save_file(tmp_path):
    """Gamer Grok's build_save in a LAN run writes player_build/live/1 with by = agent:<bot> and host ids p0001."""
    live = {"schema": "player_build/live/1", "build_id": "lan_check-20261210", "slot": "lan_check", "author": "player",
            "grid": {"cell": 4.0, "level": 4.0, "thickness": 0.2, "origin": [0, 0, 0]}, "count": 2,
            "pieces": [
                {"id": "p0001", "category": "structures", "piece": "wall", "pos": [-7.0, 1.2, 3.9], "rot_y": 0.0,
                 "footprint": [3.6, 0.2], "height": 3.8, "solid": True, "by": "agent:client_a",
                 "wb_asset": "builtin:build_wall"},
                {"id": "p0002", "category": "structures", "piece": "floor", "pos": [-22.0, 1.0, 14.0], "rot_y": 90.0,
                 "footprint": [4.0, 4.0], "height": 0.2, "solid": True, "by": "player:client_b",
                 "wb_asset": "builtin:build_floor"}]}
    p = tmp_path / "live.json"
    p.write_text(json.dumps(live))
    rep = X.export_world(str(p), str(tmp_path / "o"))
    assert rep["ok"] and rep["source"] == "live" and rep["authors"] == ["client_a", "client_b"]
    assert rep["readback"]["authors"] == ["agent-client_a", "player-client_b"]
    with pytest.raises(X.ExportError) as e:
        X.export_world({"schema": "nope"}, str(tmp_path / "o3"))
    assert e.value.code == 2


def test_export_missing_wb_is_env_error(tmp_path, monkeypatch):
    monkeypatch.setenv("WB", "/nonexistent/wb")
    st, _ = make_session()
    with pytest.raises(X.ExportError) as e:
        X.export_world(st.to_session(), str(tmp_path / "o"))
    assert e.value.code == 3


def test_grid_for():
    assert X.grid_for([]) == ((0.0, 0.0), 1, 1)
    o, c, r = X.grid_for([{"pos": [6, 0, 4], "footprint": [4, 4]}, {"pos": [70, 0, 4], "footprint": [1, 1]}])
    assert o == (0.0, 0.0) and c == 3 and r == 1
    # a wall on x=32 (rot 90: 0.2 wide in x) straddles -> origin moves; rotated footprints are respected
    o, c, r = X.grid_for([{"pos": [32, 0, 10], "footprint": [3.6, 0.2], "rot_y": 90}])
    assert o[0] % 32 != 0
    assert X.piece_box({"pos": [0, 0, 0], "footprint": [4, 2], "rot_y": 90}) == pytest.approx((-1, -2, 1, 2))
