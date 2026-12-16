# Screenshot visual diff

- Baseline: `/workspace/shared-tools/shot_diff/examples/art_before` (art before)
  8 image(s), 0 non-image file(s)
- Candidate: `/workspace/shared-tools/shot_diff/examples/art_after` (art after)
  10 image(s), 0 non-image file(s)
- Thresholds: pixel Δ ≥ 1% (tolerance 8) or SSIM < 0.95

## Summary

- Compared: 8
- Regressions: 8
- Unchanged (within threshold): 0
- Size mismatches: 0
- Unreadable pairs: 0
- Missing from candidate: 0
- Missing from baseline: 2
- Ignored non-image files: 0
- Status: **FAIL**
- Artifacts: `/workspace/shared-tools/shot_diff/examples/art-before-after`

![contact sheet](contact_sheet.png)

## Regressions (largest first)

| Name | Pixel Δ % | SSIM | Size | Flags | Heatmap |
|---|---:|---:|---|---|---|
| `06_shore_dr_sunset.png` | 99.933% | 0.9483 | 1280x720 | pixel, ssim | [view](diffs/06_shore_dr_sunset_heatmap.png) |
| `01_cafe_row_morning.png` | 97.952% | 0.9394 | 1280x720 | pixel, ssim | [view](diffs/01_cafe_row_morning_heatmap.png) |
| `04_hill_stairs_scale.png` | 97.162% | 0.9150 | 1280x720 | pixel, ssim | [view](diffs/04_hill_stairs_scale_heatmap.png) |
| `05_cast_scale_lineup.png` | 97.051% | 0.9518 | 1280x720 | pixel | [view](diffs/05_cast_scale_lineup_heatmap.png) |
| `03_mill_square_afternoon.png` | 94.863% | 0.8325 | 1280x720 | pixel, ssim | [view](diffs/03_mill_square_afternoon_heatmap.png) |
| `07_downtown_night.png` | 92.823% | 0.9336 | 1280x720 | pixel, ssim | [view](diffs/07_downtown_night_heatmap.png) |
| `08_town_aerial_midday.png` | 90.739% | 0.8856 | 1280x720 | pixel, ssim | [view](diffs/08_town_aerial_midday_heatmap.png) |
| `02_front_st_west_midday.png` | 82.403% | 0.9110 | 1280x720 | pixel, ssim | [view](diffs/02_front_st_west_midday_heatmap.png) |

## Unchanged (within threshold)

None.

## Missing from candidate (present only in baseline)

None.

## Missing from baseline (present only in candidate)

- `09_golden_hour_front_st.png`  (`09_golden_hour_front_st.png`)
- `10_golden_hour_mill_st.png`  (`10_golden_hour_mill_st.png`)

## Ignored non-image files

None.
