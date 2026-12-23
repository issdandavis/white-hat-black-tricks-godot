#!/usr/bin/env python3
"""Arcade check through the agent bridge (standard library): Cafe Row cabinets + TuningDB.

Runs one scripted session in two fast headless game copies at once (same seed, same actions) plus the standalone
arcade_lab bridge, and checks:
  list     arcade_list returns parry_pulse (approved copy, res://arcade/approved/) with today's default tuning
  errors   arcade_step before a start -> no_cabinet; an unknown cabinet -> unknown_cabinet
  lockstep arcade_start / arcade_step {inputs, frames} / arcade_stop: every step advances exactly `frames` ticks,
           obs.arcade (tick, sim, events, state_hash) updates, the town clock and Jules do not move
  hash     same seed + same inputs -> same state_hash: twice in one copy, across both copies, and equal to the
           arcade_lab copy of the cabinet (the promoted game copy behaves exactly like the lab one)
  tuning   arcade_start {tuning} applies known keys, reports unknown ones (ignored_keys), changes the hash
  save     a finished run lands in flags.arcade {hi: {parry_pulse: score}, plays}; abandoned runs count a play;
           save -> another play -> load restores plays/hi; pay:true charges the flat $1 / Fun like [E]
  tuningdb no data/tuning/dive_melee.json -> obs.needs.dive_parry_window is today's 0.22, and
           tuning_db_check.gd (Godot, no bridge) passes: defaults == DiveMelee/Needs constants, overrides work
  replay   both game copies give identical per-step obs hashes

    python3 arcade_check.py [--seed 1] [--base-port 18990]
Writes logs/agent_runs/arcade_check.{jsonl,md}. Prints ARCADE_CHECK PASS|FAIL and ARCADE_REPLAY_IDENTICAL|DIFFERS.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import GODOT, SLICE, Bridge, launch  # noqa: E402

LAB = os.path.abspath(os.path.join(SLICE, "..", "arcade_lab"))
CAB_SEED = 7


def policy(sim, st):
    """Deterministic timing policy that reads only obs.arcade.sim (same as arcade_lab/tools/arcade_client.py)."""
    inp = {"parry": False, "dodge": False, "attack": False}
    if sim["phase"] == "tell" and 0 <= sim["time_to_strike"] <= (0.10 if sim["kind"] == "ring" else 0.05) and st.get("done_idx") != sim["index"]:
        inp["dodge" if sim["kind"] == "ring" else "parry"] = True
        st["done_idx"] = sim["index"]
    if sim["stun_left"] > 0 and not sim["heavy_ready"]:
        inp["attack"] = True
    return inp


def play(call, seed, tuning=None):
    """One full episode. Returns (start reply, last step reply, stop reply, n requests, tick_ok)."""
    r0 = call("arcade_start", cabinet="parry_pulse", seed=seed, tuning=tuning or {})
    st, n, tick_ok = {}, 0, True
    o = r0["obs"]["arcade"]
    last = None
    while True:
        sim = o["sim"]
        inp = policy(sim, st)
        frames = 1 if (any(inp.values()) or sim["phase"] == "tell" or sim["stun_left"] > 0) else 4
        before = o["tick"]
        r = call("arcade_step", inputs=inp, frames=frames)
        o = r["obs"]["arcade"]
        if not r.get("ok") or (o["tick"] - before != r["result"]["frames"]) or (not r["result"]["done"] and r["result"]["frames"] != frames):
            tick_ok = False
        last = r
        n += 1
        if r["result"]["done"] or n > 5000:
            break
    stop = call("arcade_stop")
    return r0, last, stop, n, tick_ok


def game_session(port, seed, logdir, out):
    tag = "arcade_check" if port % 2 == 0 else "arcade_check_b"
    proc = launch(port=port, fast=True, log=os.path.join(logdir, tag + ".jsonl"), stdout_path=os.path.join(logdir, tag + "_godot.log"))
    checks, hashes, notes = [], [], []

    def check(ok, what):
        checks.append((bool(ok), what))

    try:
        b = Bridge(port)

        def call(action, **kw):
            r = b.call(action, **kw)
            hashes.append(r.get("obs_hash"))
            return r

        r = call("reset", seed=seed, start="day1")
        check(r.get("ok"), "reset day1")
        o = call("observe")["obs"]
        a0 = o["arcade"]
        check(a0["active"] is False and a0["plays"] == 0 and a0["hi"] == {}, "obs.arcade idle at start: %s" % {k: a0[k] for k in ("active", "plays", "hi", "at_machine")})
        check(abs(o["needs"]["dive_parry_window"] - 0.22) < 1e-9 and 40 <= o["needs"]["dive_focus"] < 80,
              "TuningDB defaults in obs: Dive Focus %d -> parry window %s (today's 0.22)" % (o["needs"]["dive_focus"], o["needs"]["dive_parry_window"]))
        clock0, pos0, money0 = o["clock"], o["jules"]["pos"], o["money"]
        # --- errors
        e1 = call("arcade_step", inputs={"parry": True}, frames=1)
        check(not e1["ok"] and e1["error"]["code"] == "no_cabinet", "arcade_step before a start -> no_cabinet")
        e2 = call("arcade_start", cabinet="definitely_not_approved", seed=1)
        check(not e2["ok"] and e2["error"]["code"] == "unknown_cabinet", "unknown cabinet -> unknown_cabinet (only index.json ids load)")
        # --- list
        lst = call("arcade_list")
        cabs = {c["id"]: c for c in lst["result"]["cabinets"]}
        check(list(cabs) == ["parry_pulse", "fry_guard"], "arcade_list -> %s" % list(cabs))
        tn = cabs.get("parry_pulse", {}).get("tunables", {})
        check(tn.get("parry_window_s") == 0.22 and tn.get("input_buffer_s") == 0.15 and tn.get("hold_heavy_s") == 0.4
              and tn.get("parry_window_low_s") == 0.18 and tn.get("parry_window_high_s") == 0.25,
              "parry_pulse default tuning = game values (0.18/0.22/0.25, buffer 0.15, hold 0.40)")
        # --- run 1 (seed 7, default tuning)
        r0, last, stop, n, tick_ok = play(call, CAB_SEED)
        check(r0["ok"] and r0["obs"]["arcade"]["active"] and r0["obs"]["arcade"]["tick"] == 0,
              "arcade_start ok, obs.arcade active at tick 0 (state_hash %s..)" % r0["result"]["state_hash"][:12])
        check(tick_ok, "lock-step: every arcade_step advanced exactly `frames` ticks and obs.arcade.tick followed (%d requests)" % n)
        ev_types = set()
        with open(os.path.join(logdir, tag + ".jsonl")) as f:
            for line in f:
                row = json.loads(line)
                if row["action"].get("action") == "arcade_step" and row.get("ok"):
                    ev_types.update(e["type"] for e in row["result"].get("events", []))
        check({"tell_start", "parry_press", "perfect"} <= ev_types, "events flow through arcade_step: %s" % sorted(ev_types))
        res = stop["result"]
        o1 = stop["obs"]
        check(stop["ok"] and res["score"] > 0 and res["tier"] in "SABCD" and res["seconds"] > 0,
              "arcade_stop -> score %d, tier %s, %.2f s, won %s" % (res["score"], res["tier"], res["seconds"], res.get("won")))
        check(last["result"].get("new_high") is True, "the finished run was recorded on its last step (new_high)")
        check(o1["arcade"]["plays"] == 1 and o1["arcade"]["hi"].get("parry_pulse") == res["score"], "flags.arcade: plays 1, hi %s" % o1["arcade"]["hi"])
        check(o1["clock"] == clock0 and o1["jules"]["pos"] == pos0 and o1["money"] == money0, "town clock / Jules / money untouched by a bridge run (%s)" % o1["clock"])
        # --- run 2: same seed, same inputs -> same hash
        _, _, stop2, _, _ = play(call, CAB_SEED)
        check(stop2["result"]["state_hash"] == res["state_hash"] and stop2["result"]["score"] == res["score"], "same seed + inputs -> same state_hash (%s..)" % res["state_hash"][:12])
        check(stop2["obs"]["arcade"]["plays"] == 2 and stop2["result"].get("new_high") is None, "second run counted (plays 2), recorded once")
        # --- run 3: tuning override changes the run; unknown keys reported
        r3, _, stop3, _, _ = play(call, CAB_SEED, tuning={"parry_window_s": 0.04, "bogus_knob": 3})
        check(r3["result"]["tuning"]["parry_window_s"] == 0.04 and r3["result"]["ignored_keys"] == ["bogus_knob"], "tuning applied (parry_window_s 0.04), ignored_keys %s" % r3["result"]["ignored_keys"])
        check(stop3["result"]["state_hash"] != res["state_hash"] and stop3["result"]["score"] < res["score"], "tuned run has a different state_hash (score %d vs %d)" % (stop3["result"]["score"], res["score"]))
        hi = max(res["score"], stop3["result"]["score"])
        # --- save / load round trip of flags.arcade, and pay:true
        sv = call("save")
        check(sv.get("ok"), "save")
        pay = call("arcade_start", cabinet="parry_pulse", seed=99, tuning={}, pay=True)
        check(pay["ok"] and pay["result"]["paid"].get("ok") and pay["obs"]["money"] == money0 - 1,
              "pay:true charges the machine like [E]: $%d -> $%d, needs %s" % (money0, pay["obs"]["money"], pay["result"].get("paid", {}).get("needs")))
        call("arcade_step", inputs={}, frames=120)
        ab = call("arcade_stop")
        check(ab["obs"]["arcade"]["plays"] == 4 and ab["obs"]["arcade"]["hi"]["parry_pulse"] == hi, "abandoned run counts a play (plays 4), hi unchanged (%d)" % hi)
        ld = call("load")
        check(ld.get("ok") and ld["obs"]["arcade"]["plays"] == 3 and ld["obs"]["arcade"]["hi"] == {"parry_pulse": hi}, "load restores flags.arcade (plays 3, hi %s)" % ld["obs"]["arcade"]["hi"])
        notes.append("run1 seed %d: score %d tier %s %.2fs won %s, %d requests, hash %s" % (CAB_SEED, res["score"], res["tier"], res["seconds"], res.get("won"), n, res["state_hash"]))
        notes.append("tuned run (parry_window_s 0.04, the policy presses 0.05 s early so pulses get through): score %d tier %s" % (stop3["result"]["score"], stop3["result"]["tier"]))
        out[port] = {"checks": checks, "hashes": hashes, "notes": notes, "hash": res["state_hash"]}
        b.call("quit")
    except Exception as e:  # noqa: BLE001
        checks.append((False, "exception: %r" % e))
        out[port] = {"checks": checks, "hashes": hashes, "notes": notes, "hash": None}
    finally:
        try:
            proc.wait(60)
        except Exception:
            proc.kill()


def lab_session(port, out):
    args = [GODOT, "--path", LAB, "--headless", "--", "--arcade-bridge", "--port", str(port)]
    logf = open(os.path.join(SLICE, "logs", "agent_runs", "arcade_check_lab_godot.log"), "w")
    proc = subprocess.Popen(args, stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)
    try:
        b = Bridge(port)
        _, _, stop, n, ok = play(lambda a, **k: b.call(a, **k), CAB_SEED)
        out["lab"] = {"hash": stop["result"]["state_hash"], "score": stop["result"]["score"], "n": n, "tick_ok": ok}
        b.call("quit")
    except Exception as e:  # noqa: BLE001
        out["lab"] = {"hash": None, "error": repr(e)}
    finally:
        try:
            proc.wait(30)
        except Exception:
            proc.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--base-port", type=int, default=18990)
    a = ap.parse_args()
    logdir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(logdir, exist_ok=True)
    out = {}
    subprocess.run([GODOT, "--headless", "--path", LAB, "--import"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
    ths = [threading.Thread(target=game_session, args=(a.base_port + i, a.seed, logdir, out)) for i in range(2)]
    ths.append(threading.Thread(target=lab_session, args=(a.base_port + 5, out)))
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    tdb_log = os.path.join(logdir, "arcade_check_tuning_db.log")
    with open(tdb_log, "w") as f:
        subprocess.run([GODOT, "--headless", "--path", SLICE, "--script", "res://tools/agent_client/tuning_db_check.gd"], stdout=f, stderr=subprocess.STDOUT, timeout=300)
    tdb_ok = "TUNING_DB_CHECK PASS" in open(tdb_log).read()
    p0, p1 = a.base_port, a.base_port + 1
    main_out = out.get(p0, {"checks": [(False, "copy A missing")], "hashes": [], "notes": []})
    checks = list(main_out["checks"])
    checks.append((tdb_ok, "tuning_db_check.gd: TUNING_DB_CHECK PASS (log %s)" % os.path.basename(tdb_log)))
    lab = out.get("lab", {})
    checks.append((lab.get("hash") is not None and lab.get("hash") == main_out.get("hash"),
                   "game copy == arcade_lab copy: same final state_hash for seed %d (%s.., lab score %s)" % (CAB_SEED, str(lab.get("hash"))[:12], lab.get("score"))))
    same = p0 in out and p1 in out and out[p0]["hashes"] == out[p1]["hashes"] and len(out[p0]["hashes"]) > 0
    b_ok = all(c[0] for c in out.get(p1, {"checks": [(False, "")]})["checks"])
    checks.append((b_ok, "copy B: all its checks pass too"))
    passed = sum(1 for c in checks if c[0])
    allok = passed == len(checks)
    lines = ["# arcade_check", "", "%s · seed %d · ports %d/%d + lab %d · Godot 4.7.2 headless" % (datetime.datetime.now().strftime("%a %b %d %Y, %I:%M %p PT"), a.seed, p0, p1, a.base_port + 5), "",
             "**ARCADE_CHECK %s** (%d/%d) · **%s** (%d steps)" % ("PASS" if allok else "FAIL", passed, len(checks), "ARCADE_REPLAY_IDENTICAL" if same else "ARCADE_REPLAY_DIFFERS", len(main_out["hashes"])), ""]
    lines += ["- [%s] %s" % ("x" if ok else " ", what) for ok, what in checks]
    lines += ["", "## Notes"] + ["- " + n for n in main_out.get("notes", [])]
    open(os.path.join(logdir, "arcade_check.md"), "w").write("\n".join(lines) + "\n")
    for ok, what in checks:
        print(("  ok   " if ok else "  FAIL ") + what)
    for n in main_out.get("notes", []):
        print("  note " + n)
    print("ARCADE_CHECK %s (%d/%d)" % ("PASS" if allok else "FAIL", passed, len(checks)))
    print("ARCADE_REPLAY_IDENTICAL (%d steps)" % len(main_out["hashes"]) if same else "ARCADE_REPLAY_DIFFERS")
    sys.exit(0 if allok and same else 1)


if __name__ == "__main__":
    main()
