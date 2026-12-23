import io
import json
import sys

import pytest

from arcadeh import SIM_PROTOCOL
from arcadeh.external import BridgeSim, StdioSim
from arcadeh.ladder import SimSpec, determinism_trace, manifest_for, run_bot, summarize
from arcadeh.server import serve
from arcadeh.sim import SimError


def test_stdio_parity_with_builtin(spec, stdio_spec):
    a = run_bot(spec, "HUMAN-ISH", 4, 6)
    b = run_bot(stdio_spec, "HUMAN-ISH", 4, 6)
    assert a == b


def test_stdio_determinism_hash_matches_builtin(spec, stdio_spec):
    assert determinism_trace(spec, 3, 240) == determinism_trace(stdio_spec, 3, 240)


def test_stdio_manifest_and_frame(stdio_spec):
    sim = StdioSim(list(stdio_spec.cmd), "parry_pulse_ref")
    try:
        assert sim.manifest()["id"] == "parry_pulse_ref"
        sim.reset(1, {})
        sim.step({"parry": False}, frames=30)
        assert sim.observe()["clock_s"] == pytest.approx(0.5)
        img = sim.frame()
        assert img.size == (480, 270)
        assert sim.snapshot()["tick"] == 30
    finally:
        sim.close()


def test_stdio_bad_tuning_is_valueerror(stdio_spec):
    sim = StdioSim(list(stdio_spec.cmd), "parry_pulse_ref")
    try:
        with pytest.raises(ValueError, match="unknown tunable"):
            sim.reset(1, {"bogus": 2})
    finally:
        sim.close()


def test_stdio_unknown_cabinet(stdio_spec):
    with pytest.raises(SimError, match="no cabinet"):
        StdioSim(list(stdio_spec.cmd), "nope")


def test_stdio_wrong_protocol(tmp_path):
    peer = tmp_path / "peer.py"
    peer.write_text("import sys\nprint('Godot Engine v4.7 banner')\nfor l in sys.stdin:\n    print('{\"ok\": true, \"protocol\": \"other/9\"}', flush=True)\n")
    with pytest.raises(SimError, match="other/9"):
        StdioSim([sys.executable, str(peer)], "parry_pulse_ref")


def test_stdio_peer_crash_is_simerror(tmp_path):
    peer = tmp_path / "peer.py"
    peer.write_text("import sys,json\nfor l in sys.stdin:\n    r=json.loads(l)\n    if r['op']=='hello':\n"
                    "        print(json.dumps({'ok':True,'protocol':'%s','cabinets':['parry_pulse_ref']}),flush=True)\n    else:\n        sys.exit(3)\n" % SIM_PROTOCOL)
    sim = StdioSim([sys.executable, str(peer)], "parry_pulse_ref", timeout_s=5)
    with pytest.raises(SimError, match="exited"):
        sim.reset(1, {})
    sim.close()


def test_stdio_missing_binary():
    with pytest.raises(SimError, match="could not start"):
        StdioSim(["/nonexistent/godot"], "parry_pulse_ref")


def test_stdio_errors_counted_in_ladder(tmp_path):
    peer = tmp_path / "peer.py"
    peer.write_text("import sys,json\nfor l in sys.stdin:\n    r=json.loads(l)\n    if r['op']=='hello':\n"
                    "        print(json.dumps({'ok':True,'protocol':'%s','cabinets':['parry_pulse_ref']}),flush=True)\n"
                    "    elif r['op']=='bye':\n        break\n"
                    "    else:\n        print(json.dumps({'ok':False,'error':{'code':'sim_error','message':'kaput'}}),flush=True)\n" % SIM_PROTOCOL)
    spec = SimSpec("parry_pulse_ref", "stdio", (sys.executable, str(peer)))
    s = summarize(run_bot(spec, "RANDOM", 1, 3))
    assert s["errors"] == 3 and "kaput" in s["error_samples"][0]


def test_server_in_process_ops():
    reqs = [{"op": "hello"}, {"op": "step", "inputs": {}}, {"op": "reset", "cabinet": "parry_pulse_ref", "seed": 1},
            {"op": "step", "inputs": {"parry": True}, "frames": 3}, {"op": "nope"}, "not json", {"op": "bye"}]
    inp = io.StringIO("\n".join(r if isinstance(r, str) else json.dumps(r) for r in reqs) + "\n")
    out = io.StringIO()
    serve(inp, out, banner=False)
    reps = [json.loads(l) for l in out.getvalue().splitlines()]
    assert reps[0]["protocol"] == SIM_PROTOCOL
    assert reps[1]["error"]["code"] == "no_episode"
    assert reps[2]["ok"] and "state_hash" in reps[2]
    assert reps[3]["obs"]["clock_s"] == pytest.approx(3 / 60)
    assert reps[4]["error"]["code"] == "unknown_op"
    assert reps[5]["error"]["code"] == "bad_json"
    assert reps[6]["bye"]


def test_bridge_parity_with_builtin(spec, fake_bridge):
    bspec = SimSpec("parry_pulse_ref", "bridge", port=fake_bridge.port)
    assert run_bot(spec, "PRO", 2, 3) == run_bot(bspec, "PRO", 2, 3)
    assert {"arcade_list", "arcade_start", "arcade_step", "arcade_stop"} <= set(fake_bridge.actions)


def test_bridge_manifest(fake_bridge):
    sim = BridgeSim("parry_pulse_ref", port=fake_bridge.port)
    try:
        assert sim.manifest()["id"] == "parry_pulse_ref"
        with pytest.raises(SimError, match="no_cabinet"):
            sim.step({})
    finally:
        sim.close()


def test_bridge_refuses_non_loopback():
    with pytest.raises(SimError, match="loopback"):
        BridgeSim("parry_pulse_ref", host="10.0.0.1")


def test_bridge_connect_failure():
    with pytest.raises(SimError, match="could not connect"):
        BridgeSim("parry_pulse_ref", port=1, timeout_s=1)
