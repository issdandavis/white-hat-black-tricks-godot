import pytest
from arcadeh import gates as G
from arcadeh.cabinets import parry_pulse_ref as pp


def bot(wr, eps=200, errors=0, score=1000.0, best=1500, fails=None, timeouts=0):
    return {"episodes": eps, "errors": errors, "wins": int(wr * eps), "win_rate": wr, "win_ci95": [max(0, wr - 0.05), min(1, wr + 0.05)],
            "mean_score": score, "best_score": best, "mean_survival": wr, "fail_reasons": fails or {}, "timeouts": timeouts, "error_samples": []}


def ladder(**wr):
    base = {"ORACLE": 1.0, "PRO": 0.95, "HUMAN-ISH": 0.65, "NAIVE": 0.05, "RANDOM": 0.0, "SPAMMER": 0.01}
    base.update({k.replace("_", "-"): v for k, v in wr.items()})
    return {"episodes": 200, "tuning": {}, "bots": {k: bot(v, score=2000 * v + 100, best=int(2500 * v) + 200) for k, v in base.items()}}


def ids(fs):
    return {f["id"] for f in fs}


def good_contract():
    return {"lint": {"errors": [], "warnings": []}, "determinism": {"in_process_identical": True, "hashes": ["a", "a"],
                                                                     "fresh_processes": {"n": 3, "identical": True, "hashes": ["a"] * 3, "errors": []}}}


def test_p0_clean():
    assert [f for f in G.p0(good_contract(), ladder()) if f["severity"] == "fail"] == []


def test_p0_determinism_lint_errors():
    c = good_contract()
    c["determinism"]["in_process_identical"] = False
    c["determinism"]["fresh_processes"]["identical"] = False
    c["lint"]["errors"] = ["sim.gd uses forbidden identifier 'OS.'"]
    lad = ladder()
    lad["bots"]["PRO"]["errors"] = 2
    fs = G.p0(c, lad)
    assert {"P0-determinism", "P0-fresh-process", "P0-lint", "P0-errors"} <= ids(fs)
    assert G.exit_code(fs) == 1


def test_p0_small_sample_info():
    lad = ladder()
    for b in lad["bots"].values():
        b["episodes"] = 10
    assert any(f["id"] == "P0-sample-size" and f["severity"] == "info" for f in G.p0(good_contract(), lad))


def test_p1_clean():
    assert G.p1(ladder()) == []


def test_p1_band_violations():
    fs = G.p1(ladder(ORACLE=0.9, PRO=0.7, HUMAN_ISH=0.9, NAIVE=0.4, RANDOM=0.1, SPAMMER=0.2))
    assert {"P1-ORACLE", "P1-PRO", "P1-HUMAN-ISH", "P1-NAIVE", "P1-RANDOM", "P1-SPAMMER"} <= ids(fs)
    assert G.exit_code(fs) == 1


def test_p1_exploit_gap():
    fs = G.p1(ladder(HUMAN_ISH=0.5, SPAMMER=0.04, RANDOM=0.0))
    assert "P1-gap-SPAMMER" not in ids(fs)
    fs = G.p1(ladder(HUMAN_ISH=0.30, SPAMMER=0.04))
    assert "P1-gap-SPAMMER" in ids(fs)


def test_p1_degenerate_and_broken():
    easy = ladder(ORACLE=1, PRO=1, HUMAN_ISH=1, NAIVE=1, RANDOM=0.99, SPAMMER=0.97)
    assert "P1-degenerate-easy" in ids(G.p1(easy))
    broken = ladder(ORACLE=0, PRO=0, HUMAN_ISH=0, NAIVE=0, RANDOM=0, SPAMMER=0)
    assert "P1-broken" in ids(G.p1(broken))


def test_p1_inverted_order():
    fs = G.p1(ladder(PRO=0.86, HUMAN_ISH=0.80, NAIVE=0.9))
    assert "P1-order-HUMAN-ISH-NAIVE" in ids(fs)


def test_p1_regression_vs_baseline():
    base = {"ladder": ladder(HUMAN_ISH=0.75)}
    fs = G.p1(ladder(HUMAN_ISH=0.60), base)
    assert "P1-regression-HUMAN-ISH" in ids(fs) and G.exit_code(fs) == 1
    assert "P1-regression-HUMAN-ISH" not in ids(G.p1(ladder(HUMAN_ISH=0.70), base))


def sweep(name, vals, key=None):
    return {"name": name, "bot": "HUMAN-ISH", "points": [{"label": i, "tuning": {key or name: i}, "HUMAN-ISH": {"win_rate": v, "mean_score": 1, "errors": 0}}
                                                          for i, v in enumerate(vals)]}


def test_p2_cliff_flat_exploit():
    lad = ladder(HUMAN_ISH=0.6, SPAMMER=0.75)
    lad["bots"]["HUMAN-ISH"]["fail_reasons"] = {"hit:heavy": 9, "hit:strike": 3}
    fs = G.p2(lad, [sweep("w", [0.1, 0.2, 0.3, 0.7, 0.75, 0.8, 0.85]), sweep("flat", [0.6] * 7)])
    i = ids(fs)
    assert {"P2-cliff-w", "P2-flat-flat", "P2-exploit-SPAMMER", "P2-top-fail"} <= i
    assert G.exit_code(fs) == 0 and G.exit_code(fs, strict=True) == 1


def test_p2_exploit_score_warn():
    lad = ladder()
    lad["bots"]["SPAMMER"]["best_score"] = 99999
    assert any(f["id"] == "P2-exploit-score-SPAMMER" and f["severity"] == "warn" for f in G.p2(lad, []))


def rub(passes, v4_ratio=5.0):
    items = {}
    for it, ok in zip(["V1", "V2", "V3", "V4", "V5"], passes):
        items[it] = {"pass": ok, "metric_pass": ok, "name": it, "metric": {}, "disagreement": False}
    items["V4"]["metric"] = {"worst_ratio": v4_ratio, "floor": 3.0}
    n = sum(passes)
    return {"items": items, "passed": n, "gate_pass": n >= 4 and passes[3]}


def test_p3_statuses():
    assert [f for f in G.p3(rub([True] * 5)) if f["severity"] != "info"] == []
    fs = G.p3(rub([True, True, True, True, False]))
    assert next(f for f in fs if f["id"] == "P3-V5")["severity"] == "warn"
    fs = G.p3(rub([True, True, True, False, True]))
    assert next(f for f in fs if f["id"] == "P3-V4")["severity"] == "fail"
    fs = G.p3(rub([False, False, True, True, True]))
    assert all(f["severity"] == "fail" for f in fs if f["id"] in ("P3-V1", "P3-V2"))
    assert any(f["id"] == "P3-V4-margin" for f in G.p3(rub([True] * 5, v4_ratio=3.5)))
    assert G.p3(None)[0]["id"] == "P3-not-run"


def test_p4_human(tmp_path):
    assert G.p4(None)["status"] == "pending"
    h = tmp_path / "human.md"
    h.write_text("Played 5 min.\nFun: yes\n")
    assert G.p4(h)["status"] == "pass"
    h.write_text("Fun: NO - too twitchy")
    r = G.p4(h)
    assert r["status"] == "fail" and r["findings"][0]["severity"] == "fail"
    h.write_text("no verdict")
    assert G.p4(h)["findings"][0]["id"] == "P4-unreadable"


def test_p5_pack_entries_and_status():
    sw = [sweep("parry_window_s", [0.3, 0.5, 0.6, 0.66, 0.8, 0.9, 0.95]),
          {"name": "tell_s", "bot": "HUMAN-ISH", "points": [{"label": 1, "tuning": {"a": 1, "b": 2}, "HUMAN-ISH": {"win_rate": 0.5}}]}]
    lad = ladder(HUMAN_ISH=0.65)
    r = G.p5(pp.MANIFEST, lad, sw, "run1", {"seed": 7}, True, "pending")
    assert r["status"] == "candidate (blocked on P4 human check)" and r["mechanic"] == "parry_timing"
    e = r["entries"][0]
    assert set(e) >= {"key", "value", "default", "cabinet_id", "run_id", "seed_set", "bot", "confidence"}
    assert e["key"] == "parry_window_s" and e["value"] == 0.22 and len(r["entries"]) == 1
    lad = ladder(HUMAN_ISH=0.9)
    r = G.p5(pp.MANIFEST, lad, sw, "run1", {"seed": 7}, True, "pass")
    assert r["status"] == "ready" and r["entries"][0]["value"] == 3      # closest point to 65 %
    assert G.p5(pp.MANIFEST, lad, sw, "run1", {}, False, "pass")["status"] == "blocked"


def test_sorting_and_exit_codes():
    fs = [G._f("b", "P2", "info", "x"), G._f("a", "P0", "warn", "y"), G._f("c", "P0", "fail", "z"), G._f("d", "P1", "info", "w")]
    s = G.sort_findings(fs)
    assert [f["id"] for f in s] == ["c", "a", "d", "b"]
    assert G.exit_code(s) == 1
    assert G.exit_code([G._f("x", "P3", "fail", "t")]) == 0
    assert G.exit_code([G._f("x", "P3", "fail", "t")], strict=True) == 1
    assert G.gate_status(s, "P0") == "fail" and G.gate_status(s, "P2") == "pass" and G.gate_status(s, "P5") == "pass"


def test_p5_flat_sweep_keeps_default_and_multi_key_sweeps_emit_each_key():
    from arcadeh.gates import p5
    man = {"id": "cab", "mechanic": "parry_timing", "tunables": {"a": 1.0, "lo": 0.4, "hi": 0.5}}
    ladder = {"bots": {"HUMAN-ISH": {"win_rate": 0.9, "win_ci95": [0.87, 0.92]}}}
    flat = {"name": "a", "bot": "HUMAN-ISH", "points": [{"label": v, "tuning": {"a": v}, "HUMAN-ISH": {"win_rate": 0.9}} for v in (0.5, 1, 2)]}
    multi = {"name": "tell", "bot": "HUMAN-ISH",
             "points": [{"label": v, "tuning": {"lo": v, "hi": v + 0.1}, "HUMAN-ISH": {"win_rate": w}} for v, w in ((0.3, 0.95), (0.5, 0.66), (0.7, 0.3))]}
    r = p5(man, ladder, [flat, multi], "run", {"seed": 1}, True, "pending")
    assert r["mechanic"] == "parry_timing"
    by = {e["key"]: e for e in r["entries"]}
    assert by["a"]["value"] == 1.0 and "neutral" in by["a"]["why"]
    assert by["lo"]["value"] == 0.5 and by["hi"]["value"] == pytest.approx(0.6)
    assert all(set(e) >= {"key", "value", "default", "cabinet_id", "run_id", "seed_set", "bot", "confidence"} for e in r["entries"])


def test_p5_keep_means_the_runs_override_not_the_default():
    from arcadeh.gates import p5
    man = {"id": "cab", "tunables": {"w": 0.22}}
    ladder = {"bots": {"HUMAN-ISH": {"win_rate": 0.67, "win_ci95": [0.63, 0.71]}}}
    sw = {"name": "w", "bot": "HUMAN-ISH", "points": [{"label": v, "tuning": {"w": v}, "HUMAN-ISH": {"win_rate": r}}
                                                      for v, r in ((0.16, 0.38), (0.19, 0.62), (0.22, 0.85))]}
    e = p5(man, ladder, [sw], "run", {}, True, "pending", base_tuning={"w": 0.19})["entries"][0]
    assert e["value"] == 0.19 and e["default"] == 0.22
