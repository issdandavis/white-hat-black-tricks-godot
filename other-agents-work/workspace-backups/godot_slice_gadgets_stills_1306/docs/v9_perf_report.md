# BENCH regression report

- Baseline: `/workspace/gamer_grok_tools/v9_bench_BASE.log` (before (03:47 PT))
  26 sample(s), 26 scene+tier key(s)
- Candidate: `/workspace/gamer_grok_tools/v9_bench_AFTER.log` (after (04:13 PT))
  26 sample(s), 26 scene+tier key(s)
- Thresholds: avg or p95 slower by ≥ 5%

## Summary

- Compared: 26
- Regressions: 19
- Improvements: 5
- Unchanged (within threshold): 2
- Missing from candidate: 0
- Missing from baseline: 0
- Malformed / skipped: 0 baseline, 0 candidate
- Status: **FAIL**

## Regressions

| Scene | Quality | Variant | Metric | Baseline | Candidate | Δ ms | Δ % |
|---|---|---|---|---|---|---|---|
| aerial_1100 | low | out_off | avg | 58.8ms | 70.5ms | +11.7ms | +19.9% |
| aerial_1100 | low | out_off | p95 | 63.8ms | 77.3ms | +13.5ms | +21.2% |
| aerial_1100 | low | out_on | p95 | 93.3ms | 99.9ms | +6.6ms | +7.1% |
| aerial_1100 | high | out_off | p95 | 269.3ms | 331.6ms | +62.3ms | +23.1% |
| campus_quad_1100 | low | out_off | avg | 82.7ms | 98.9ms | +16.2ms | +19.6% |
| campus_quad_1100 | low | out_off | p95 | 89.3ms | 108.0ms | +18.7ms | +20.9% |
| campus_quad_1100 | low | out_on | avg | 92.4ms | 99.4ms | +7.0ms | +7.6% |
| campus_quad_1100 | medium | out_off | avg | 121.4ms | 142.6ms | +21.2ms | +17.5% |
| campus_quad_1100 | medium | out_off | p95 | 132.8ms | 180.7ms | +47.9ms | +36.1% |
| campus_quad_1100 | medium | out_on | p95 | 139.6ms | 162.4ms | +22.8ms | +16.3% |
| campus_quad_1100 | high | out_off | avg | 341.8ms | 406.8ms | +65.0ms | +19.0% |
| campus_quad_1100 | high | out_off | p95 | 387.4ms | 495.9ms | +108.5ms | +28.0% |
| crossroads_1100 | low | out_off | avg | 39.7ms | 50.0ms | +10.3ms | +25.9% |
| crossroads_1100 | low | out_off | p95 | 43.8ms | 55.9ms | +12.1ms | +27.6% |
| crossroads_1100 | medium | out_off | avg | 56.2ms | 69.5ms | +13.3ms | +23.7% |
| crossroads_1100 | medium | out_off | p95 | 63.4ms | 83.0ms | +19.6ms | +30.9% |
| crossroads_1100 | medium | out_on | p95 | 108.8ms | 114.6ms | +5.8ms | +5.3% |
| crossroads_1100 | high | out_off | p95 | 267.9ms | 282.6ms | +14.7ms | +5.5% |
| crossroads_1100 | high | out_on | avg | 314.5ms | 353.4ms | +38.9ms | +12.4% |
| pond_2100 | low | out_off | avg | 58.9ms | 73.3ms | +14.4ms | +24.4% |
| pond_2100 | low | out_off | p95 | 62.9ms | 79.9ms | +17.0ms | +27.0% |
| pond_2100 | low | out_on | p95 | 88.4ms | 100.2ms | +11.8ms | +13.3% |
| pond_2100 | medium | out_on | avg | 114.6ms | 121.7ms | +7.1ms | +6.2% |
| pond_2100 | medium | out_on | p95 | 123.1ms | 134.4ms | +11.3ms | +9.2% |
| pond_2100 | high | out_off | avg | 247.8ms | 297.9ms | +50.1ms | +20.2% |
| pond_2100 | high | out_off | p95 | 275.5ms | 364.0ms | +88.5ms | +32.1% |
| range_play | medium | out_off | avg | 109.7ms | 209.8ms | +100.1ms | +91.2% |
| range_play | medium | out_off | p95 | 142.8ms | 284.1ms | +141.3ms | +98.9% |
| range_play | medium | out_on | avg | 94.2ms | 101.1ms | +6.9ms | +7.3% |

## Improvements

| Scene | Quality | Variant | Metric | Baseline | Candidate | Δ ms | Δ % |
|---|---|---|---|---|---|---|---|
| aerial_1100 | medium | out_on | avg | 121.4ms | 110.2ms | -11.2ms | -9.2% |
| aerial_1100 | medium | out_on | p95 | 151.6ms | 119.4ms | -32.2ms | -21.2% |
| aerial_1100 | high | out_on | avg | 355.7ms | 268.1ms | -87.6ms | -24.6% |
| aerial_1100 | high | out_on | p95 | 395.3ms | 232.0ms | -163.3ms | -41.3% |
| campus_quad_1100 | high | out_on | avg | 455.1ms | 189.3ms | -265.8ms | -58.4% |
| campus_quad_1100 | high | out_on | p95 | 454.9ms | 207.1ms | -247.8ms | -54.5% |
| crossroads_1100 | low | out_on | avg | 71.9ms | 68.1ms | -3.8ms | -5.3% |
| crossroads_1100 | low | out_on | p95 | 82.8ms | 74.5ms | -8.3ms | -10.0% |
| pond_2100 | high | out_on | avg | 317.3ms | 178.9ms | -138.4ms | -43.6% |
| pond_2100 | high | out_on | p95 | 333.6ms | 221.2ms | -112.4ms | -33.7% |

## Missing from candidate (present only in baseline)

None.

## Missing from baseline (present only in candidate)

None.
