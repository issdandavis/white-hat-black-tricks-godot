"""Lab cabinet (arcade_lab parry_pulse) policy, lint and bridge-launch tests; the Godot test is skipped without the engine."""
import json
import os
import random
import shutil
import socket
from pathlib import Path

import pytest

from arcadeh import policies
from arcadeh.bots import PROFILES
from arcadeh.cabinets import lab_parry_pulse as lab
from arcadeh.ladder import SimSpec, make_sim, manifest_for, run_episode
from arcadeh.lint import lint_cabinet_dir, lint_manifest

GODOT = Path("/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64")
SNAP = Path("/workspace/arcade-harness-work/arcade_lab_snapshot")


def tell_obs(t, onset, tell_len, kind="pulse", idx=0, window=0.22):
    el = t - onset
    return {"phase": "tell", "kind": kind, "index": idx, "t": t, "time_to_strike": tell_len - el,
            "tell_progress": el / tell_len, "window_s": window, "stun_left": 0.0}


def test_registry_has_both_cabinets():
    assert policies.get("parry_pulse") is lab
    assert policies.get("parry_pulse_ref") is not None
    assert policies.get("nope") is None


def test_onset_reconstruction_is_exact_regardless_of_when_seen():
    plans = []
    for seen in (0.0, 1 / 60, 4 / 60):
        pol = lab.LabParryPulsePolicy(dict(PROFILES["ORACLE"]), random.Random(1))
        pol.decide(tell_obs(10.0 + seen, 10.0, 0.5))
        plans.append(pol.plan)
    assert all(p[0] == "parry" for p in plans)
    assert max(p[1] for p in plans) - min(p[1] for p in plans) < 1e-9
    # ORACLE aims inside the perfect window before the strike
    assert abs(plans[0][1] - (10.5 - lab.PERFECT_S / 2)) < 1e-9


def test_ring_is_dodged_and_naive_presses_at_reaction():
    pol = lab.LabParryPulsePolicy(dict(PROFILES["PRO"]), random.Random(2))
    pol.decide(tell_obs(5.0, 5.0, 0.6, kind="ring"))
    assert pol.plan[0] == "dodge"
    nv = lab.LabParryPulsePolicy(dict(PROFILES["NAIVE"]), random.Random(2))
    nv.decide(tell_obs(5.0, 5.0, 0.6))
    assert nv.plan[0] == "parry" and abs(nv.plan[1] - 5.4) < 1e-9


def test_strides_break_at_plan_times_and_are_capped():
    pol = lab.LabParryPulsePolicy(dict(PROFILES["ORACLE"]), random.Random(3))
    _, n = pol.decide({"phase": "gap", "t": 1.0, "index": -1})
    assert n == lab.MAX_STRIDE
    _, n = pol.decide(tell_obs(2.0, 2.0, 0.5))
    press = pol.plan[1]
    assert 1 <= n <= lab.MAX_STRIDE and 2.0 + n / 60 <= press + 1e-9 + 1 / 60


def test_heavy_counter_only_when_stagger_is_long_enough():
    pol = lab.LabParryPulsePolicy(dict(PROFILES["ORACLE"]), random.Random(4))
    pol.decide(tell_obs(1.0, 1.0, 0.5))
    pol.decide({"phase": "gap", "t": 1.52, "index": 0, "stun_left": 0.78})
    a0, a1 = pol.counter
    assert a1 - a0 == pytest.approx(0.42)
    pol2 = lab.LabParryPulsePolicy(dict(PROFILES["ORACLE"]), random.Random(4))
    pol2.decide(tell_obs(1.0, 1.0, 0.5))
    pol2.decide({"phase": "gap", "t": 1.52, "index": 0, "stun_left": 0.38})
    assert pol2.counter[1] - pol2.counter[0] < 0.1


def test_outcome_mapping():
    o = lab.outcome({"won": False, "hearts": 0, "stats": {"hits_taken": 3, "whiffs": 1}, "tier": "C", "ticks": 900},
                    {"attacks": 24, "index": 12})
    assert o["win"] is False and o["survival"] == 0.5 and o["fail_reasons"] == {"hit": 3, "whiff": 1}


def test_lint_rng_regex(tmp_path):
    d = tmp_path / "cab"
    d.mkdir()
    (d / "cabinet.json").write_text(json.dumps({"id": "x"}))
    (d / "sim.gd").write_text("var rng := RandomNumberGenerator.new()\nfunc f():\n\tvar a = rng.randf()\n\tvar b = rng.randi_range(1, 2)\n")
    assert not any("global RNG" in e for e in lint_cabinet_dir(d)["errors"])
    (d / "sim.gd").write_text("func f():\n\treturn randf()\n")
    assert any("global RNG" in e for e in lint_cabinet_dir(d)["errors"])


def test_lint_manifest_remote_is_lenient():
    r = lint_manifest({"id": "parry_pulse", "inputs": {"parry": "press"}, "tick_hz": 60}, remote=True)
    assert r["errors"] == [] and r["warnings"]
    assert lint_manifest({"inputs": {"parry": "press"}, "tick_hz": 60}, remote=True)["errors"]


def test_bridge_launch_failure_is_a_sim_error():
    from arcadeh.sim import SimError
    spec = SimSpec("parry_pulse", "bridge", port=_free_port(), timeout_s=2.0, launch=("false",))
    with pytest.raises((SimError, OSError)):
        manifest_for(spec)


def _free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


@pytest.mark.skipif(not (GODOT.exists() and (SNAP / "project.godot").exists()), reason="Godot / arcade_lab snapshot not present")
def test_real_arcade_lab_bridge_oracle_wins_and_stride_invariant():
    port = _free_port()
    spec = SimSpec("parry_pulse", "bridge", port=port, timeout_s=20.0,
                   launch=(str(GODOT), "--headless", "--path", str(SNAP), "--", "--arcade-bridge", "--port", "{port}"))
    sim = make_sim(spec)
    try:
        man = manifest_for(spec, sim)
        a = run_episode(sim, "parry_pulse", man, "ORACLE", 11, 12)
        b = run_episode(sim, "parry_pulse", man, "ORACLE", 11, 12, stop_at=set(range(0, 4000, 7)), on_tick=lambda t, s: None)
        assert a["error"] is None and a["win"] is True
        assert a["state_hash"] == b["state_hash"]
    finally:
        sim.close()
