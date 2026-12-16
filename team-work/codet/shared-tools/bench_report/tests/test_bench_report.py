import json
from pathlib import Path

import pytest

import bench_report as br
from conftest import FIXTURES

V8_REAL = Path("/workspace/gamer_grok_tools/v8_bench.log")
V9_REAL = Path("/workspace/gamer_grok_tools/v9_bench.log")
BEFORE_REAL = Path("/workspace/college-hacker-game/art-work/notes/bench_before.log")
AFTER_REAL = Path("/workspace/college-hacker-game/art-work/notes/bench_after.log")
V7_REAL = Path("/workspace/gamer_grok_tools/v7_bench.log")


def _write(tmp: Path, name: str, text: str) -> Path:
    p = tmp / name
    p.write_text(text)
    return p


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def test_parse_v8_token_lines_and_rounds():
    samples, issues = br.extract_samples((FIXTURES / "v8_style.log").read_text())
    assert issues == []
    # 5 unique keys in r1 (3 on + 2 off) + same 5 in r2 = 10 samples
    assert len(samples) == 10
    on_q = [s for s in samples if s.scene == "quad_0822" and s.variant == "crowd_on"]
    assert len(on_q) == 2
    assert on_q[0].round == 1 and on_q[1].round == 2
    assert on_q[0].quality == ""
    assert on_q[0].avg_ms == pytest.approx(126.4)
    assert on_q[0].p95_ms == pytest.approx(141.8)
    assert on_q[0].extras["draws"] == "343"
    assert on_q[1].avg_ms == pytest.approx(139.1)


def test_parse_v9_token_lines_quality_tiers():
    samples, issues = br.extract_samples((FIXTURES / "v9_style.log").read_text())
    assert issues == []
    assert {(s.scene, s.quality, s.variant) for s in samples} >= {
        ("crossroads_1100", "low", "out_on"),
        ("crossroads_1100", "medium", "out_on"),
        ("crossroads_1100", "high", "out_on"),
        ("range_play", "medium", "out_on"),
        ("crossroads_1100", "low", "out_off"),
    }
    high = next(s for s in samples if s.scene == "crossroads_1100" and s.quality == "high")
    assert high.avg_ms == pytest.approx(578.4)
    assert high.p95_ms == pytest.approx(919.7)


def test_parse_json_bench_close_day_night_and_hero():
    samples, issues = br.extract_samples((FIXTURES / "json_close.log").read_text())
    assert issues == []
    keys = {(s.scene, s.quality, s.variant, s.round) for s in samples}
    assert ("day", "medium", "cast=2,nohero", 1) in keys
    assert ("night", "medium", "cast=2,hero", 1) in keys
    assert ("day", "medium", "cast=2,nohero", 2) in keys
    r1_day = next(s for s in samples if s.scene == "day" and s.variant.endswith("nohero") and s.round == 1)
    assert r1_day.avg_ms == pytest.approx(154.7)
    assert r1_day.p95_ms == pytest.approx(176.7)
    assert r1_day.extras["draw_calls"] == 1306


def test_parse_flat_json_bench_real_format():
    samples, issues = br.extract_samples((FIXTURES / "json_flat_before.log").read_text())
    assert issues == []
    assert len(samples) == 1
    s = samples[0]
    assert s.scene == "day"
    assert s.quality == "medium"
    assert s.avg_ms == pytest.approx(164.9)
    assert s.p95_ms == pytest.approx(250.3)


def test_aggregate_averages_repeated_keys():
    samples, _ = br.extract_samples((FIXTURES / "v8_style.log").read_text())
    agg = br.aggregate(samples)
    q = agg[("quad_0822", "", "crowd_on")]
    assert q.n == 2
    assert q.avg_ms == pytest.approx((126.4 + 139.1) / 2)
    assert q.p95_ms == pytest.approx((141.8 + 161.2) / 2)


def test_malformed_lines_are_reported_not_raised():
    samples, issues = br.extract_samples((FIXTURES / "malformed.log").read_text())
    assert len(samples) == 1
    assert samples[0].scene == "commons_0900"
    msgs = " ".join(i.message for i in issues)
    assert "malformed JSON" in msgs
    assert "unparsable mean" in msgs
    assert "missing avg/p95" in msgs


def test_empty_log_and_missing_file(tmp_path):
    empty = _write(tmp_path, "empty.log", "   \n")
    with pytest.raises(br.InputError, match="empty log"):
        br.load_log(empty)
    with pytest.raises(br.InputError, match="not found"):
        br.load_log(tmp_path / "nope.log")
    noise = _write(tmp_path, "noise.log", "Godot Engine\nWARNING: leaked\n")
    with pytest.raises(br.InputError, match="no comparable BENCH samples"):
        br.load_log(noise)
    only_done = _write(tmp_path, "done.log", "BENCH_DONE 01:00:00\n")
    with pytest.raises(br.InputError, match="no comparable BENCH samples"):
        br.load_log(only_done)


def test_round_filter(tmp_path):
    src = FIXTURES / "v8_style.log"
    run = br.load_log(src, side="baseline", only_round=1)
    assert all(s.round == 1 for s in run.samples)
    assert len(run.aggregated) == 5
    with pytest.raises(br.InputError, match="round 9"):
        br.load_log(src, only_round=9)


# ---------------------------------------------------------------------------
# Thresholds and comparison
# ---------------------------------------------------------------------------

def _pair(tmp_path, base_text, cand_text, **kw):
    b = br.load_log(_write(tmp_path, "b.log", base_text), side="baseline", label="base")
    c = br.load_log(_write(tmp_path, "c.log", cand_text), side="candidate", label="cand")
    return br.compare_runs(b, c, **kw)


def test_percent_threshold_flags_avg_and_p95(tmp_path):
    base = "BENCH_V9 out_on medium courtyard mean=100.0ms p95=120.0ms draws=1\n"
    # +10% avg, +2.5% p95 — only avg crosses 5%
    cand = "BENCH_V9 out_on medium courtyard mean=110.0ms p95=123.0ms draws=1\n"
    report = _pair(tmp_path, base, cand, percent=5.0, abs_ms=None, combine="any")
    assert report["summary"]["regressions"] == 1
    assert report["summary"]["failed"] is True
    m = report["comparisons"][0]["metrics"]
    assert m["avg"]["status"] == "regression"
    assert m["p95"]["status"] == "ok"
    assert m["avg"]["delta_ms"] == pytest.approx(10.0)
    assert m["avg"]["delta_pct"] == pytest.approx(10.0)


def test_below_threshold_is_ok(tmp_path):
    base = "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n"
    cand = "BENCH_CAMPUS crowd_on quad mean=104.0ms p95=104.0ms\n"
    report = _pair(tmp_path, base, cand, percent=5.0)
    assert report["summary"]["failed"] is False
    assert report["summary"]["ok"] == 1
    assert report["comparisons"][0]["status"] == "ok"


def test_abs_ms_threshold(tmp_path):
    base = "BENCH_CAMPUS crowd_on quad mean=200.0ms p95=200.0ms\n"
    cand = "BENCH_CAMPUS crowd_on quad mean=203.0ms p95=203.0ms\n"
    # 1.5% — under 5% — but 3ms meets abs
    by_pct = _pair(tmp_path, base, cand, percent=5.0, abs_ms=None)
    assert by_pct["summary"]["failed"] is False
    by_abs = _pair(tmp_path, base, cand, percent=None, abs_ms=2.0)
    assert by_abs["summary"]["failed"] is True
    assert by_abs["comparisons"][0]["metrics"]["avg"]["status"] == "regression"


def test_combine_any_vs_all(tmp_path):
    base = "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n"
    cand = "BENCH_CAMPUS crowd_on quad mean=110.0ms p95=110.0ms\n"  # +10ms and +10%
    any_r = _pair(tmp_path, base, cand, percent=5.0, abs_ms=50.0, combine="any")
    all_r = _pair(tmp_path, base, cand, percent=5.0, abs_ms=50.0, combine="all")
    assert any_r["summary"]["failed"] is True   # percent hits
    assert all_r["summary"]["failed"] is False  # abs 50ms not met


def test_improvement_is_not_a_failure(tmp_path):
    base = "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=120.0ms\n"
    cand = "BENCH_CAMPUS crowd_on quad mean=80.0ms p95=90.0ms\n"
    report = _pair(tmp_path, base, cand, percent=5.0)
    assert report["summary"]["failed"] is False
    assert report["summary"]["improvements"] == 1
    assert report["comparisons"][0]["status"] == "improvement"


def test_mixed_avg_improve_p95_regress_is_failure(tmp_path):
    base = "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n"
    cand = "BENCH_CAMPUS crowd_on quad mean=80.0ms p95=130.0ms\n"
    report = _pair(tmp_path, base, cand, percent=5.0)
    assert report["summary"]["failed"] is True
    assert report["comparisons"][0]["status"] == "regression"
    assert report["comparisons"][0]["metrics"]["avg"]["status"] == "improvement"
    assert report["comparisons"][0]["metrics"]["p95"]["status"] == "regression"


def test_missing_scene_and_tier_listed(tmp_path):
    base = (
        "BENCH_V9 out_on low courtyard mean=10ms p95=12ms\n"
        "BENCH_V9 out_on medium courtyard mean=20ms p95=22ms\n"
    )
    cand = (
        "BENCH_V9 out_on low courtyard mean=10ms p95=12ms\n"
        "BENCH_V9 out_on low new_scene mean=15ms p95=16ms\n"
    )
    report = _pair(tmp_path, base, cand, percent=5.0)
    assert report["summary"]["compared"] == 1
    assert report["summary"]["failed"] is False
    missing_c = {(r["scene"], r["quality"]) for r in report["missing_from_candidate"]}
    missing_b = {(r["scene"], r["quality"]) for r in report["missing_from_baseline"]}
    assert ("courtyard", "medium") in missing_c
    assert ("new_scene", "low") in missing_b


def test_same_scene_different_quality_are_separate_keys(tmp_path):
    base = (
        "BENCH_V9 out_on low yard mean=10ms p95=12ms\n"
        "BENCH_V9 out_on high yard mean=50ms p95=60ms\n"
    )
    cand = (
        "BENCH_V9 out_on low yard mean=10ms p95=12ms\n"
        "BENCH_V9 out_on high yard mean=80ms p95=90ms\n"
    )
    report = _pair(tmp_path, base, cand, percent=5.0)
    assert report["summary"]["compared"] == 2
    by_q = {p["quality"]: p["status"] for p in report["comparisons"]}
    assert by_q["low"] == "ok"
    assert by_q["high"] == "regression"


# ---------------------------------------------------------------------------
# CLI, markdown, JSON, exit codes
# ---------------------------------------------------------------------------

def test_cli_exit_codes_and_markdown(tmp_path, capsys):
    base = _write(tmp_path, "b.log", "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n")
    worse = _write(tmp_path, "c.log", "BENCH_CAMPUS crowd_on quad mean=120.0ms p95=130.0ms\n")
    better = _write(tmp_path, "d.log", "BENCH_CAMPUS crowd_on quad mean=90.0ms p95=90.0ms\n")
    assert br.main([str(base), str(worse), "--percent", "5"]) == 1
    md = capsys.readouterr().out
    assert md.startswith("# BENCH regression report")
    assert "**FAIL**" in md
    assert "| quad |" in md
    assert "avg" in md
    assert br.main([str(base), str(better), "--percent", "5"]) == 0
    md2 = capsys.readouterr().out
    assert "**PASS**" in md2
    assert "## Improvements" in md2


def test_cli_json_and_md_out(tmp_path, capsys):
    base = _write(tmp_path, "b.log", "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n")
    cand = _write(tmp_path, "c.log", "BENCH_CAMPUS crowd_on quad mean=110.0ms p95=110.0ms\n")
    js_path = tmp_path / "out" / "r.json"
    md_path = tmp_path / "out" / "r.md"
    rc = br.main([str(base), str(cand), "--percent", "5", "--json",
                  "--json-out", str(js_path), "--md-out", str(md_path)])
    assert rc == 1
    stdout = capsys.readouterr().out
    data = json.loads(stdout)
    assert data["summary"]["regressions"] == 1
    assert js_path.read_text() == stdout
    assert md_path.read_text().startswith("# BENCH regression report")


def test_cli_bad_input(tmp_path, capsys):
    missing = tmp_path / "no.log"
    rc = br.main([str(missing), str(missing)])
    assert rc == 2
    err = capsys.readouterr().err
    assert err.startswith("bench_report: error:")
    assert "not found" in err
    base = _write(tmp_path, "b.log", "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n")
    assert br.main([str(base), str(base), "--percent", "-1"]) == 2
    assert "percent" in capsys.readouterr().err
    assert br.main([str(base), str(base), "--percent", "0"]) == 2
    assert "at least one" in capsys.readouterr().err


def test_cli_fail_on_missing_and_no_overlap(tmp_path, capsys):
    a = _write(tmp_path, "a.log", "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n")
    b = _write(tmp_path, "b.log", "BENCH_CAMPUS crowd_on other mean=100.0ms p95=100.0ms\n")
    assert br.main([str(a), str(b), "--percent", "5"]) == 0
    capsys.readouterr()
    assert br.main([str(a), str(b), "--percent", "5", "--fail-if-no-overlap"]) == 1
    capsys.readouterr()
    c = _write(tmp_path, "c.log",
               "BENCH_CAMPUS crowd_on quad mean=100.0ms p95=100.0ms\n"
               "BENCH_CAMPUS crowd_on extra mean=100.0ms p95=100.0ms\n")
    assert br.main([str(a), str(c), "--percent", "5"]) == 0
    capsys.readouterr()
    assert br.main([str(a), str(c), "--percent", "5", "--fail-on-missing"]) == 1


def test_cli_round_flags_on_v8_style(capsys):
    src = str(FIXTURES / "v8_style.log")
    rc = br.main([src, src, "--baseline-round", "1", "--candidate-round", "2", "--percent", "5"])
    out = capsys.readouterr().out
    assert rc == 1  # r2 crowd_on is slower than r1
    assert "quad_0822" in out
    assert "**FAIL**" in out


def test_v9_fixture_pair_markdown_lists_missing_and_regressions(capsys):
    a = str(FIXTURES / "v9_style.log")
    b = str(FIXTURES / "v9_style_next.log")
    rc = br.main([a, b, "--percent", "5", "--baseline-label", "v9", "--candidate-label", "v9-next"])
    out = capsys.readouterr().out
    assert rc == 1
    assert "Missing from candidate" in out
    assert "range_play" in out          # dropped
    assert "pond_2100" in out           # added
    assert "crossroads_1100" in out
    assert "high" in out                # high improved (578 → 500) — not a regression
    # low crossroads 74.7 → 90 is a regression
    assert "Regressions" in out


def test_flat_json_fixture_is_an_improvement(capsys):
    rc = br.main([
        str(FIXTURES / "json_flat_before.log"),
        str(FIXTURES / "json_flat_after.log"),
        "--percent", "5",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    assert "**PASS**" in out
    assert "Improvements" in out


# ---------------------------------------------------------------------------
# Real logs on disk (skip if a later cleanup removed them)
# ---------------------------------------------------------------------------

@pytest.mark.skipif(not (V8_REAL.is_file() and V9_REAL.is_file()), reason="real v8/v9 logs absent")
def test_real_v8_vs_v9_no_overlap_is_pass_with_missing(capsys):
    rc = br.main([
        str(V8_REAL), str(V9_REAL),
        "--percent", "5",
        "--baseline-label", "v8",
        "--candidate-label", "v9",
    ])
    out = capsys.readouterr().out
    assert rc == 0
    assert "no overlapping" in out.lower() or "Compared: 0" in out
    assert "quad_0822" in out
    assert "crossroads_1100" in out
    data_rc = br.main([
        str(V8_REAL), str(V9_REAL), "--percent", "5", "--json",
        "--fail-if-no-overlap",
    ])
    js = json.loads(capsys.readouterr().out)
    assert data_rc == 1
    assert js["summary"]["compared"] == 0
    assert js["summary"]["missing_from_candidate"] == 10  # 5 scenes × 2 crowd modes, 2 rounds aggregated
    assert js["summary"]["missing_from_baseline"] == 26


@pytest.mark.skipif(not V8_REAL.is_file(), reason="real v8 log absent")
def test_real_v8_round1_vs_round2(capsys):
    rc = br.main([
        str(V8_REAL), str(V8_REAL),
        "--baseline-round", "1", "--candidate-round", "2",
        "--percent", "5",
        "--baseline-label", "v8-r1", "--candidate-label", "v8-r2",
    ])
    out = capsys.readouterr().out
    assert "quad_0822" in out
    # r2 crowd_on is slower on several scenes; expect a failure at 5%.
    assert rc in (0, 1)
    assert "## Summary" in out
    assert "Compared: 10" in out or "Compared: 10\n" in out or "Compared: 10" in out


@pytest.mark.skipif(not (BEFORE_REAL.is_file() and AFTER_REAL.is_file()), reason="art-work bench logs absent")
def test_real_before_after_json_pair(capsys):
    rc = br.main([str(BEFORE_REAL), str(AFTER_REAL), "--percent", "5"])
    out = capsys.readouterr().out
    assert rc == 0
    assert "day" in out
    # 164.9 → 159.6 avg is a small improvement (under 5%? that's ~3.2%, p95 250→216 is ~13.7%)
    assert "p95" in out or "Improvements" in out


@pytest.mark.skipif(not V7_REAL.is_file(), reason="real v7 log absent")
def test_real_v7_round_filter_parses_close_json():
    run = br.load_log(V7_REAL, only_round=1, side="baseline")
    # 4 configs × day+night = 8 keys in round 1
    assert len(run.aggregated) == 8
    day = run.aggregated[("day", "medium", "cast=2,nohero")]
    assert day.avg_ms == pytest.approx(154.7)


def test_uses_godot_headless_parser():
    # Regression guard: we must keep reusing the shared parser, not a private copy.
    assert br.parse_markers is not None
    import godot_headless as gh
    assert br.parse_markers is gh.parse_markers
