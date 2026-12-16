# bench_report

Compare two Godot BENCH logs per **scene** and **quality tier** (plus a mode/variant
such as `crowd_on` / `out_off`), flag avg frame-time and p95 slowdowns over a
configurable percent and/or absolute-ms threshold, and print a short markdown
summary (optional JSON). Exit code is **1** when regressions are found, so it can
gate checks. Never launches Godot — it only reads logs.

Reuses [`godot_headless.parse_markers`](../godot_headless/README.md) for line
decoding. Understands the formats already on disk:

- `BENCH_CAMPUS crowd_on quad_0822 mean=126.4ms p95=141.8ms draws=343 walkers=17`
- `BENCH_V9 out_on low crossroads_1100 mean=74.7ms p95=111.5ms draws=453 walkers=0`
- `BENCH {"quality":"medium","result":{"day":{"avg_ms":164.9,"p95_ms":250.3},...}}`
- `BENCH_CLOSE {"cast":2,"hero":false,"quality":"medium","result":{"day":{...},"night":{...}}}`

Repeated measurements of the same scene+tier+variant in one log (e.g. v8 rounds 1
and 2) are averaged. `round N` header lines and `r1` / `r2` tokens are tracked so
you can compare two rounds of the same file. Malformed lines, missing keys, and
empty logs produce clear messages (they do not crash). Python 3.9+, stdlib only.

## Usage
```bash
cd /workspace/shared-tools/bench_report

# Real v8 vs v9 logs (different scenes — the report lists added/removed keys)
python3 bench_report.py /workspace/gamer_grok_tools/v8_bench.log /workspace/gamer_grok_tools/v9_bench.log \
    --baseline-label v8 --candidate-label v9

# Same log, round 1 vs round 2 (v8 campus benches were run twice)
python3 bench_report.py /workspace/gamer_grok_tools/v8_bench.log /workspace/gamer_grok_tools/v8_bench.log \
    --baseline-round 1 --candidate-round 2 --percent 5 --abs-ms 2

# Flat JSON before/after pair
python3 bench_report.py \
    /workspace/college-hacker-game/art-work/notes/bench_before.log \
    /workspace/college-hacker-game/art-work/notes/bench_after.log \
    --percent 5

# Write both formats; use the exit code as a check gate
python3 bench_report.py base.log cand.log --percent 5 --abs-ms 2 --combine any \
    --json-out /tmp/bench-report.json --md-out /tmp/bench-report.md
echo $?    # 0 = no regressions, 1 = regressions (or --fail-on-missing / --fail-if-no-overlap)
```
```python
import sys; sys.path.insert(0, "/workspace/shared-tools/bench_report")
from pathlib import Path
from bench_report import load_log, compare_runs, render_markdown

base = load_log(Path("v8_bench.log"), label="v8")
cand = load_log(Path("v9_bench.log"), label="v9")
report = compare_runs(base, cand, percent=5.0, abs_ms=2.0, combine="any")
print(render_markdown(report))
```

Options:

| Flag | Meaning |
|---|---|
| `--percent N` | Flag a slowdown of ≥ N% (default **5**; `0` disables) |
| `--abs-ms N` | Flag a slowdown of ≥ N milliseconds (unset = not used) |
| `--combine any\|all` | When both thresholds are set: flag if **any** (default) or **all** are met |
| `--marker NAME` | Marker to extract (repeatable; default `BENCH`, which also matches `BENCH_*`) |
| `--baseline-label` / `--candidate-label` | Names in the report |
| `--baseline-round N` / `--candidate-round N` | Keep only that round's samples |
| `--json` | JSON to stdout instead of markdown |
| `--json-out FILE` / `--md-out FILE` | Also write the report to a file |
| `--fail-on-missing` | Exit 1 if a scene+tier exists in only one run |
| `--fail-if-no-overlap` | Exit 1 when the two runs share no keys |

A key is `(scene, quality, variant)`. Quality is `low` / `medium` / `high` when
present (v9), otherwise `—`. Variant holds modes such as `crowd_on` or `cast=2,hero`.
Avg and p95 are classified independently; a row fails if either metric is a
regression (a mixed "avg improved, p95 worse" row is still a failure).
Improvements are listed but do not fail the check. Missing keys are listed and,
by default, do not fail.

Exit codes: `0` no regressions · `1` regressions found (or a `--fail-*` condition) · `2` bad input
(missing/empty log, no BENCH samples, invalid threshold).

## Tests
`cd /workspace/shared-tools/bench_report && python3 -m pytest -q` (no Godot launched;
fixtures are built from the real v8 / v9 / `BENCH_CLOSE` / flat-JSON log formats, and
read-only tests exercise the real logs under `/workspace/gamer_grok_tools/` when present).
