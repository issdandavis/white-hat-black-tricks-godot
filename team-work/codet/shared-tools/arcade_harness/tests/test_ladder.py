import pytest

from arcadeh.ladder import (SimSpec, determinism_trace, episode_seeds, run_bot, run_episode, run_ladder, run_sweeps,
                            summarize, wilson)
from arcadeh.cabinets import parry_pulse_ref as pp
from arcadeh.sim import ArcadeSim, SimError


def test_wilson():
    assert wilson(0, 0) == (0.0, 0.0)
    lo, hi = wilson(50, 100)
    assert lo < 0.5 < hi and hi - lo < 0.21
    assert wilson(100, 100)[1] == 1.0


def test_common_random_numbers():
    a = episode_seeds(7, 3, "PRO")
    b = episode_seeds(7, 3, "NAIVE")
    assert a[0] == b[0] and a[1] != b[1]


def test_jobs_parity(spec):
    assert run_bot(spec, "HUMAN-ISH", 5, 80, jobs=1) == run_bot(spec, "HUMAN-ISH", 5, 80, jobs=4)


def test_summary_fields(spec):
    s = summarize(run_bot(spec, "HUMAN-ISH", 5, 40))
    for k in ("episodes", "errors", "wins", "win_rate", "win_ci95", "mean_score", "sd_score", "best_score",
              "mean_survival", "mean_clear_s", "fail_reasons", "timeouts"):
        assert k in s
    assert s["episodes"] == 40 and s["errors"] == 0


def test_determinism_trace(spec):
    a, b = determinism_trace(spec, 9), determinism_trace(spec, 9)
    assert a == b and a["ticks"] == 600
    assert determinism_trace(spec, 10) != a


class BrokenSim(pp.ParryPulseSim):
    def step(self, inputs, dt=1 / 60):
        if self.tick > 50:
            raise SimError("boom")
        super().step(inputs, dt)


def test_errors_are_recorded_not_raised():
    r = run_episode(BrokenSim(), "parry_pulse_ref", pp.MANIFEST, "PRO", 1, 2)
    assert r["error"] and "boom" in r["error"]
    s = summarize([r])
    assert s["errors"] == 1 and s["error_samples"]


def test_unknown_tunable_raises(spec):
    with pytest.raises(ValueError):
        run_episode(pp.ParryPulseSim(), "parry_pulse_ref", pp.MANIFEST, "PRO", 1, 2, tuning={"bogus": 1})


def test_record_trace(spec):
    r = run_episode(pp.ParryPulseSim(), "parry_pulse_ref", pp.MANIFEST, "PRO", 1, 2, record=True)
    assert len(r["trace"]) == r["ticks"] + 1 and r["trace"][0]["tick"] == 0


def test_tuning_changes_difficulty(spec):
    easy = summarize(run_bot(spec, "HUMAN-ISH", 2, 60, {"parry_window_s": 0.32}))
    hard = summarize(run_bot(spec, "HUMAN-ISH", 2, 60, {"parry_window_s": 0.10}))
    assert easy["win_rate"] > hard["win_rate"] + 0.2


def test_sweeps_shape(spec):
    sw = pp.sweeps()
    assert all(len(s["points"]) == 7 for s in sw)
    out = run_sweeps(spec, 1, 5, sw[:1], extra_bots=["PRO"])
    assert out[0]["name"] == "parry_window_s" and len(out[0]["points"]) == 7
    assert "HUMAN-ISH" in out[0]["points"][0] and "PRO" in out[0]["points"][0]


def test_ladder_bots_subset(spec):
    r = run_ladder(spec, 1, 5, bots=["oracle", "spammer"])
    assert list(r["bots"]) == ["ORACLE", "SPAMMER"]
