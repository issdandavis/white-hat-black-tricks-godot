import re
"""lan-bots lifecycle (library + CLI): up/status/join/export-world/down, process groups, safety rails, exit codes."""
import json
import os
import subprocess
import sys
import time

import pytest

from lan_multiplayer import launcher as L
from lan_multiplayer.registry import pid_alive
from conftest import TOOL

LAN_BOTS = str(TOOL / "lan-bots")


def cli(args, reg, tmp_path, timeout=60):
    return subprocess.run([LAN_BOTS, "--registry", reg.path, "--state-dir", str(tmp_path / "state")] + args,
                          capture_output=True, text=True, timeout=timeout)


def test_up_status_join_down_library(sessions):
    s = sessions("life")
    started = s.up(["codet", "peyton", "graphy-2"], "mock", zones={"codet": "r0_0"})
    assert [e["bot"] for e in started] == ["host", "codet", "peyton", "graphy-2"]
    assert started[1]["zone"] == "r0_0"
    pids = [e["pid"] for e in started]
    assert all(pid_alive(p) for p in pids) and len(set(pids)) == 4
    for e in started:  # each in its own process group, log file per bot
        assert os.getpgid(e["pid"]) == e["pid"]
        assert os.path.isfile(e["log"]) and re.search(r"LAN_(HOST_READY|CONNECTED)", open(e["log"]).read())
    st = s.status()
    assert st["healthy"] and {r["bot"]: r["peers_seen"] for r in st["bots"]} == \
        {"host": 3, "codet": 3, "peyton": 3, "graphy-2": 3}
    j = s.join("melon-diablo", zone="r1_0")
    assert j["role"] == "headless-peer" and pid_alive(j["pid"])
    with pytest.raises(L.LanBotsError):
        s.up(["x"], "mock")                       # already up
    with pytest.raises(Exception):
        s.join("codet")                           # name taken -> never ready
    d = s.down()
    assert sorted(d["stopped"]) == sorted(["host", "codet", "peyton", "graphy-2", "melon-diablo"])
    time.sleep(0.2)
    assert not any(pid_alive(p) for p in pids + [j["pid"]])
    assert s.reg.entries("life") == [] and s.info() == {}


def test_up_input_validation(sessions):
    s = sessions("val")
    for kw in ({"bots": ["codet", "codet"]}, {"bots": ["host"]}, {"bots": ["a", "b", "c", "d", "e", "f", "g", "h"]},
               {"bots": ["codet"], "rendered": 3}, {"bots": ["codet"], "zones": {"codet": "bad"}},
               {"bots": ["codet"], "server_bots": ["v"], "rendered_host": True}):
        with pytest.raises((L.LanBotsError, ValueError)):
            s.up(backend="mock", **kw)
    assert s.reg.entries("val") == []


def test_godot_backend_refuses_when_flags_not_wired(sessions, tmp_path):
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "project.godot").write_text("[application]\n")
    (proj / "main.gd").write_text("extends Node\n")
    s = sessions("gd")
    if not L.find_godot():
        pytest.skip("no godot binary on this box")
    with pytest.raises(L.LanBotsError) as e:
        s.up(["codet"], "godot", str(proj))
    assert e.value.code == 3 and "not wired" in str(e.value)
    (proj / "lan.gd").write_text('const F := "--lan-host"\n')
    assert L.lan_flags_wired(str(proj))


def test_godot_command_line_matches_whbt_lan_contract(tmp_path, monkeypatch):
    monkeypatch.setattr(L, "find_godot", lambda: "/x/godot")
    ua = L.user_args("codet", "headless-peer", 8766, "smoke", join_port=7777, zone="r1_0", color="#5ce1e6")
    cmd = L.command("godot", "/snap", False, ua, str(tmp_path))
    assert cmd[:6] == ["/x/godot", "--path", "/snap", "--headless", "--fixed-fps", "60"]
    tail = cmd[cmd.index("--") + 1:]
    assert tail == ["--agent-bridge", "--agent-port=8766", "--bot-name=codet", "--lan-join=127.0.0.1:7777",
                    "--bot-color=#5ce1e6", "--agent-fast"]
    hua = L.user_args("host", "server-bot", 8765, "smoke", host_lan_port=7777)
    assert hua == ["--agent-bridge", "--agent-port=8765", "--bot-name=host", "--lan-host=7777"]
    mock = L.command("mock", None, False, ua, str(tmp_path))
    assert mock[1:4] == ["-m", "lan_multiplayer.mock_lan", "--"] and f"--session-dir={tmp_path}" in mock


def test_godot_backend_has_no_server_bots(sessions, tmp_path):
    s = sessions("gsb")
    with pytest.raises(L.LanBotsError) as e:
        s.up(["codet"], "godot", str(tmp_path), server_bots=["v"])
    assert e.value.code == 2


def test_cli_exit_codes_and_live_guard(reg, tmp_path):
    assert cli(["up"], reg, tmp_path).returncode == 2                                   # missing --bots
    assert cli(["--session", "Bad!", "status"], reg, tmp_path).returncode == 2
    p = cli(["up", "--bots", "codet", "--project", L.LIVE_PROJECT], reg, tmp_path)
    assert p.returncode == 2 and "--live" in p.stderr                                   # live needs --live
    p = cli(["up", "--bots", "codet", "--snapshot", L.LIVE_PROJECT], reg, tmp_path)
    assert p.returncode == 2
    proj = tmp_path / "proj"
    proj.mkdir()
    (proj / "project.godot").write_text("")
    p = cli(["up", "--bots", "codet", "--project", str(proj), "--allow-busy"], reg, tmp_path)
    assert p.returncode == 3                                                            # flags not wired / no godot
    p = cli(["--session", "none", "status"], reg, tmp_path)
    assert p.returncode == 1                                                            # nothing running
    p = cli(["--session", "none", "export-world", "--out", str(tmp_path / "x")], reg, tmp_path)
    assert p.returncode == 1


def test_cli_full_lifecycle(reg, tmp_path):
    p = cli(["--session", "cli", "--json", "up", "--bots", "codet,peyton", "--server-bots", "chief"], reg, tmp_path)
    assert p.returncode == 0, p.stderr
    up = json.loads(p.stdout)
    assert up["backend"] == "mock" and [b["role"] for b in up["bots"]] == \
        ["host", "headless-peer", "headless-peer", "server-bot"]
    try:
        p = cli(["--session", "cli", "--json", "status"], reg, tmp_path)
        assert p.returncode == 0 and json.loads(p.stdout)["healthy"]
        p = cli(["--session", "cli", "join", "--bot", "new-bot-1", "--zone", "r1_0"], reg, tmp_path)
        assert p.returncode == 0 and "new-bot-1 joined cli" in p.stdout
        p = cli(["--session", "cli", "join", "--bot", "gamer-grok", "--mode", "server-bot"], reg, tmp_path)
        assert p.returncode == 0
        # build something through two bots, then export through wb import-live
        from lan_multiplayer.client import BridgeClient
        es = {e["bot"]: e for e in reg.entries("cli")}
        with BridgeClient(es["codet"]["agent_port"]).connect() as c:
            c.ok("build_place", piece="wall", pos=[6, 0, 4.1], rot=90)
        with BridgeClient(es["host"]["agent_port"]).connect() as h:
            h.ok("peer_cmd", bot_name="chief", req={"action": "build_place", "piece": "floor", "pos": [46, 0, 14]})
        out = tmp_path / "exp"
        p = cli(["--session", "cli", "--json", "export-world", "--out", str(out)], reg, tmp_path, timeout=120)
        assert p.returncode == 0, p.stdout + p.stderr
        rep = json.loads(p.stdout)
        assert rep["ok"] and rep["pieces"] == 2 and rep["authors"] == ["chief", "codet"] and rep["source"] == "live"
        assert rep["steps"]["init"]["regions"] == ["r0_0", "r1_0"]
        assert len(rep["steps"]["export"]["chunks"]) == 2
    finally:
        p = cli(["--session", "cli", "--json", "down"], reg, tmp_path)
    assert p.returncode == 0
    d = json.loads(p.stdout)
    assert sorted(d["stopped"]) == ["codet", "host", "new-bot-1", "peyton"]
    assert reg.entries("cli") == []
    p = cli(["status", "--all"], reg, tmp_path)
    assert p.returncode == 0


def test_down_only_kills_processes_carrying_the_marker(sessions):
    s = sessions("mk")
    s.reg.allocate("codet", "headless-peer", "mk")
    victim = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"], start_new_session=True)
    try:
        # simulate a PID that was reused by an unrelated program: registry says codet, cmdline disagrees
        s.reg.set_pid("mk", "codet", victim.pid, pgid=victim.pid, marker="--bot-name=codet")
        s.down()
        assert victim.poll() is None
    finally:
        victim.kill()
        victim.wait()


def test_snapshot_never_targets_live(tmp_path):
    with pytest.raises(L.LanBotsError):
        L.make_snapshot(L.LIVE_PROJECT)
    src = tmp_path / "src"
    src.mkdir()
    (src / "project.godot").write_text("x")
    (src / "a.gd").write_text("y")
    dst = tmp_path / "snap" / "godot_slice"
    assert L.make_snapshot(str(dst), str(src)) == str(dst)
    assert (dst / "a.gd").read_text() == "y" and (src / "a.gd").read_text() == "y"
    (src / "a.gd").write_text("z")
    L.make_snapshot(str(dst), str(src))                       # reused, not refreshed
    assert (dst / "a.gd").read_text() == "y"
    L.make_snapshot(str(dst), str(src), refresh=True)
    assert (dst / "a.gd").read_text() == "z"
