# v10 after-bench (Dec 5, 2026, America/Los_Angeles)

Compared `gamer_grok_tools/v10_bench_BASE.log` (11:43–11:53 AM PT, before the movement pass) to a completed after-bench. The first after-bench run at 1:52 PM PT (`run.py v9_bench`) exited `BENCH_FAILED`: the outskirts-on half printed no `BENCH_V9` lines (about 90 s, then the recipe moved on). The outskirts-off half finished. The outskirts-on half was re-run at 2:10–2:16 PM PT with a full Godot log (`/tmp/v10_bench_out_on.log`) and merged into `v10_bench_AFTER.log` (26 samples).

**How to read this:** draw counts are almost unchanged, so the big swings are mostly Lavapipe / box load, not a new wall of meshes. The BASE outskirts-off pass started at load 14.52, which makes those "improvements" look bigger than they are. The outskirts-on retry started at load 2.98 (BASE was 0.78). High-tier pond and campus quad are clearly better (the ugly 427.9 ms / 414.0 ms p95 spikes are gone). Several low/medium outskirts-on views are slower; treat those as "watch on a later pass," not as a confirmed art regression.

# BENCH regression report

- Baseline: `/workspace/gamer_grok_tools/v10_bench_BASE.log`
  26 sample(s), 26 scene+tier key(s)
- Candidate: `/workspace/gamer_grok_tools/v10_bench_AFTER.log`
  26 sample(s), 26 scene+tier key(s)
- Thresholds: avg or p95 slower by ≥ 5%

## Summary

- Compared: 26
- Regressions: 8
- Improvements: 17
- Unchanged (within threshold): 1
- Missing from candidate: 0
- Missing from baseline: 0
- Malformed / skipped: 0 baseline, 0 candidate
- Status: **FAIL**

## Regressions

| Scene | Quality | Variant | Metric | Baseline | Candidate | Δ ms | Δ % |
|---|---|---|---|---|---|---|---|
| aerial_1100 | low | out_on | avg | 96.5ms | 176.0ms | +79.5ms | +82.4% |
| aerial_1100 | low | out_on | p95 | 125.8ms | 221.7ms | +95.9ms | +76.2% |
| aerial_1100 | medium | out_on | avg | 152.7ms | 231.6ms | +78.9ms | +51.7% |
| aerial_1100 | medium | out_on | p95 | 229.9ms | 287.4ms | +57.5ms | +25.0% |
| campus_quad_1100 | low | out_on | avg | 118.5ms | 187.0ms | +68.5ms | +57.8% |
| campus_quad_1100 | low | out_on | p95 | 174.6ms | 229.2ms | +54.6ms | +31.3% |
| campus_quad_1100 | medium | out_on | avg | 140.5ms | 257.3ms | +116.8ms | +83.1% |
| campus_quad_1100 | medium | out_on | p95 | 163.9ms | 301.6ms | +137.7ms | +84.0% |
| crossroads_1100 | medium | out_on | avg | 126.5ms | 184.4ms | +57.9ms | +45.8% |
| crossroads_1100 | medium | out_on | p95 | 185.9ms | 217.8ms | +31.9ms | +17.2% |
| crossroads_1100 | high | out_on | avg | 151.3ms | 181.4ms | +30.1ms | +19.9% |
| crossroads_1100 | high | out_on | p95 | 192.2ms | 216.0ms | +23.8ms | +12.4% |
| pond_2100 | low | out_on | avg | 99.5ms | 149.7ms | +50.2ms | +50.5% |
| pond_2100 | low | out_on | p95 | 140.7ms | 176.0ms | +35.3ms | +25.1% |
| pond_2100 | medium | out_on | avg | 148.9ms | 227.1ms | +78.2ms | +52.5% |
| pond_2100 | medium | out_on | p95 | 213.2ms | 278.7ms | +65.5ms | +30.7% |

## Improvements

| Scene | Quality | Variant | Metric | Baseline | Candidate | Δ ms | Δ % |
|---|---|---|---|---|---|---|---|
| aerial_1100 | low | out_off | avg | 122.1ms | 84.4ms | -37.7ms | -30.9% |
| aerial_1100 | low | out_off | p95 | 185.0ms | 94.2ms | -90.8ms | -49.1% |
| aerial_1100 | medium | out_off | avg | 155.1ms | 125.6ms | -29.5ms | -19.0% |
| aerial_1100 | medium | out_off | p95 | 263.5ms | 152.0ms | -111.5ms | -42.3% |
| aerial_1100 | high | out_off | avg | 229.6ms | 152.2ms | -77.4ms | -33.7% |
| aerial_1100 | high | out_off | p95 | 305.0ms | 165.2ms | -139.8ms | -45.8% |
| campus_quad_1100 | low | out_off | avg | 168.7ms | 128.9ms | -39.8ms | -23.6% |
| campus_quad_1100 | low | out_off | p95 | 244.2ms | 142.0ms | -102.2ms | -41.9% |
| campus_quad_1100 | medium | out_off | avg | 182.4ms | 165.2ms | -17.2ms | -9.4% |
| campus_quad_1100 | medium | out_off | p95 | 210.0ms | 181.8ms | -28.2ms | -13.4% |
| campus_quad_1100 | high | out_off | avg | 290.2ms | 208.4ms | -81.8ms | -28.2% |
| campus_quad_1100 | high | out_off | p95 | 408.1ms | 244.4ms | -163.7ms | -40.1% |
| campus_quad_1100 | high | out_on | avg | 312.8ms | 208.1ms | -104.7ms | -33.5% |
| campus_quad_1100 | high | out_on | p95 | 414.0ms | 227.8ms | -186.2ms | -45.0% |
| crossroads_1100 | low | out_off | avg | 96.4ms | 67.9ms | -28.5ms | -29.6% |
| crossroads_1100 | low | out_off | p95 | 132.1ms | 102.1ms | -30.0ms | -22.7% |
| crossroads_1100 | low | out_on | p95 | 132.2ms | 91.5ms | -40.7ms | -30.8% |
| crossroads_1100 | medium | out_off | avg | 111.5ms | 91.9ms | -19.6ms | -17.6% |
| crossroads_1100 | medium | out_off | p95 | 139.5ms | 114.4ms | -25.1ms | -18.0% |
| crossroads_1100 | high | out_off | avg | 153.7ms | 138.4ms | -15.3ms | -10.0% |
| crossroads_1100 | high | out_off | p95 | 223.3ms | 184.4ms | -38.9ms | -17.4% |
| pond_2100 | low | out_off | avg | 128.7ms | 96.5ms | -32.2ms | -25.0% |
| pond_2100 | low | out_off | p95 | 184.0ms | 129.2ms | -54.8ms | -29.8% |
| pond_2100 | medium | out_off | avg | 161.6ms | 130.6ms | -31.0ms | -19.2% |
| pond_2100 | medium | out_off | p95 | 189.4ms | 151.4ms | -38.0ms | -20.1% |
| pond_2100 | high | out_off | avg | 237.1ms | 143.1ms | -94.0ms | -39.6% |
| pond_2100 | high | out_off | p95 | 303.1ms | 154.8ms | -148.3ms | -48.9% |
| pond_2100 | high | out_on | avg | 223.5ms | 192.0ms | -31.5ms | -14.1% |
| pond_2100 | high | out_on | p95 | 427.9ms | 202.8ms | -225.1ms | -52.6% |
| range_play | medium | out_off | avg | 186.1ms | 109.6ms | -76.5ms | -41.1% |
| range_play | medium | out_off | p95 | 260.8ms | 157.8ms | -103.0ms | -39.5% |
| range_play | medium | out_on | avg | 153.6ms | 113.8ms | -39.8ms | -25.9% |
| range_play | medium | out_on | p95 | 258.6ms | 150.7ms | -107.9ms | -41.7% |

## Missing from candidate (present only in baseline)

None.

## Missing from baseline (present only in candidate)

None.


## Step 8 idle confirmation (before the dither fix)

Re-benched outskirts-on only, 2:22–2:27 PM PT, 1-minute load at start **1.18** (under 2). Frames=90, same views as v9_bench. Medium quad stayed slow, so this is not just box load.

| View | Tier | BASE mean/p95/draws | Idle-before mean/p95/draws | Δ mean |
|---|---|---|---|---|
| campus_quad_1100 | low | 118.5 / 174.6 / 275 | 163.8 / 193.3 / 276 | +45.3 ms (+38%) |
| campus_quad_1100 | medium | 140.5 / 163.9 / 292 | 239.4 / 292.5 / 312 | +98.9 ms (+70%) |
| pond_2100 | medium | 148.9 / 213.2 / 361 | 211.8 / 250.8 / 361 | +62.9 ms (+42%) |
| aerial_1100 | medium | 152.7 / 229.9 / 543 | 205.2 / 242.8 / 553 | +52.5 ms (+34%) |
| crossroads_1100 | medium | 126.5 / 185.9 / 515 | 165.3 / 198.0 / 515 | +38.8 ms (+31%) |
| crossroads_1100 | low | 80.7 / 132.2 / 453 | 68.0 / 79.0 / 453 | −12.7 ms (−16%) |

Draw counts barely moved. Cause: `DISTANCE_FADE_PIXEL_DITHER` was on the **shared** foliage material, so every tree paid a Lavapipe discard tax. Fix in `outskirts.gd`: cheap material by default; the near-fade material (min 0.8 m, max 3.2 m, same pine fix) is swapped on only when the camera is within 8 m of a 100 m forest chunk.


**Deferred (3:05 PM PT priority change):** the after-fix outskirts-on re-bench, private export rebuild, and board-row update were not started. The dither fix is in `outskirts.gd` but has not been measured on an idle box yet.

