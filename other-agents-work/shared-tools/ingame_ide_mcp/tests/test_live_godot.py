"""Live end-to-end: start the ingame_ide demo headless with its API and drive it through the MCP server (stdio).
Opt-in (it launches Godot): INGAME_IDE_LIVE=1 plus INGAME_IDE_SCRATCH (the verify scratch project) and
INGAME_IDE_GODOT. tools/ingame_ide_godot/verify/run_verify.py --live-mcp sets these. Skipped otherwise."""
import json
import os
import re
import subprocess
import sys
import time

import pytest

LIVE = os.environ.get("INGAME_IDE_LIVE") == "1"
SCRATCH = os.environ.get("INGAME_IDE_SCRATCH", "/workspace/ingame-ide-check")
GODOT = os.environ.get("INGAME_IDE_GODOT", "/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64")
SERVER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py")

pytestmark = pytest.mark.skipif(not (LIVE and os.path.exists(os.path.join(SCRATCH, "project.godot")) and os.path.exists(GODOT)),
                                reason="live Godot test is opt-in (INGAME_IDE_LIVE=1, via run_verify.py --live-mcp)")


@pytest.fixture
def game():
    p = subprocess.Popen([GODOT, "--headless", "--path", SCRATCH, "res://ingame_ide_demo/demo.tscn", "--",
                          "--ide-api", "--ide-port=0", "--quit-after-s=120"],
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    session = None
    lines = []
    end = time.time() + 90
    while time.time() < end:
        line = p.stdout.readline()
        if not line:
            break
        lines.append(line)
        m = re.search(r"INGAME_IDE_API_READY port=(\d+) bind=(\S+) session=(\S+)", line)
        if m:
            assert m.group(2) == "127.0.0.1"
            session = m.group(3)
            break
    assert session, "demo never reported its API:\n" + "".join(lines[-30:])
    yield {"proc": p, "session": session, "lines": lines}
    p.terminate()
    try:
        p.wait(timeout=20)
    except subprocess.TimeoutExpired:
        p.kill()


HS_GRADES = """fn average(scores) {
    if len(scores) == 0 {
        return 0
    }
    let t = 0
    for s in scores {
        t += s
    }
    return t / len(scores)
}

fn letter_grade(avg) {
    if avg >= 90 {
        return "A"
    } else if avg >= 80 {
        return "B"
    } else if avg >= 70 {
        return "C"
    } else if avg >= 60 {
        return "D"
    }
    return "F"
}

fn count_passing(scores, cutoff) {
    let n = 0
    for s in scores {
        if s >= cutoff {
            n += 1
        }
    }
    return n
}
"""


def test_mcp_drives_the_running_game(game):
    token = json.load(open(game["session"]))["token"]
    env = dict(os.environ, INGAME_IDE_SESSION=game["session"], INGAME_IDE_CLIENT="live-mcp")
    s = subprocess.Popen([sys.executable, SERVER, "--builtin"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, env=env)
    n = [0]

    def rpc(method, params=None):
        n[0] += 1
        s.stdin.write(json.dumps({"jsonrpc": "2.0", "id": n[0], "method": method, "params": params or {}}) + "\n")
        s.stdin.flush()
        return json.loads(s.stdout.readline())

    def tool(tool_name, **args):
        r = rpc("tools/call", {"name": tool_name, "arguments": args})["result"]
        return r["structuredContent"], r["isError"]

    assert rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "live", "version": "1"}})["result"]
    # embodied agents: no character / not seated -> refused
    st, err = tool("ide_get_state")
    assert err and st["error"] == "no_session", st
    sp, err = tool("ide_spawn_character", **{"name": "Live Agent"})
    assert not err and sp["session"]
    st, err = tool("ide_get_state")
    assert err and st["error"] == "not_seated", st
    stations, err = tool("ide_list_stations")
    assert not err and stations["stations"], stations
    seat, err = tool("ide_sit", station=stations["stations"][0]["id"])
    assert not err and seat["seated"], seat
    st, err = tool("ide_get_state")
    assert not err and st["active"] == "/home/jules/hello.harbor"
    _, err = tool("ide_write_file", path="/home/agent/live.harbor", text="fn sq(n) { return n * n }\n")
    assert not err
    _, err = tool("ide_open_file", path="/home/agent/live.harbor")
    assert not err
    _, err = tool("ide_insert_text", text="print(sq(12), bus_riders(\"Pier\"))\n", line=1, col=0)
    assert not err
    buf, _ = tool("ide_get_buffer")
    assert buf["text"].endswith("print(sq(12), bus_riders(\"Pier\"))\n")
    res, err = tool("ide_run_and_wait", timeout_s=10)
    assert not err and res["run"]["state"] == "done", res
    assert "144 8" in res["output"], res["output"]
    _, err = tool("ide_set_buffer", text="while true { }")
    res, err = tool("ide_run_and_wait", timeout_s=20)
    assert res["run"]["state"] == "error" and "limit" in res["run"]["error"], res
    res, err = tool("ide_read_file", path="../../etc/passwd")
    assert err and res["error"] == "bad_path"
    tool("ide_set_cursor", line=0, col=0)
    st, _ = tool("ide_get_state")
    assert any("live-mcp" in a for a in st["agents"]), "the in-game agent indicator must show the MCP client"
    # lab mode through MCP while seated
    labs, err = tool("ide_lab_list")
    assert not err and len(labs["labs"]) == 3, labs
    r, err = tool("ide_lab_start", lab="intro_python_01", language="harbor")
    assert not err, r
    tool("ide_set_buffer", text=HS_GRADES)
    r, err = tool("ide_lab_submit")
    assert not err, r
    time.sleep(1.0)
    stt, err = tool("ide_lab_status")
    assert not err and stt["last_result"].get("passed") is True, stt
    _, err = tool("ide_stand")
    assert not err
    st, err = tool("ide_get_state")
    assert err and st["error"] == "not_seated"
    s.stdin.close()
    out, errtxt = s.stdout.read(), s.stderr.read()
    s.wait(timeout=10)
    assert token not in out and token not in errtxt
