# Character test: Hollis* (`hollis`)

Harbor End's Tide Clock keeper and kayak-hut attendant. Run 2026-12-12 04:27 PST, seed 1, headless.

**Result: FAIL** (44 checks, 2 failed)

## Timetable

| slot | window | place | action | reached | brain doing | smart use |
|---|---|---|---|---|---|---|
| morning_tea | 06:00-07:00 | home_b | tea_and_toast | 06:10 |  | bed -> sleep |
| morning_clock | 07:10-11:45 | pier_end | tend_clock | 07:20 | tend_clock |  |
| weekend_ferry | 07:10-11:45 | ferry_slip | watch_ferry | n/a (sat,sun only) |  |  |
| lunch_bench | 12:00-13:00 | boardwalk_bench | eat_packed_lunch | 12:10 | eat_packed_lunch | bench -> sit |
| kayak_desk_early | 13:00-15:30 | kayak_hut | run_kayak_desk | 13:10 | run_kayak_desk | counter -> order |
| afternoon_tea | 15:30-16:00 | kayak_hut | afternoon_tea | 15:40 | afternoon_tea | counter -> order |
| kayak_desk_late | 16:00-17:30 | kayak_hut | run_kayak_desk | 16:10 | run_kayak_desk | counter -> order |
| evening_clock | 17:30-19:00 | pier_end | tend_clock | 17:40 | tend_clock |  |
| supper_and_chat | 19:00-19:40 | fish_bar | eat_supper | 19:10 | eat_supper |  |
| fish_bar_chat | 19:40-20:30 | fish_bar | chat | 19:50 | chat |  |
| quiet_hours | 20:30-22:30 | home_b | read | 20:40 | read | bed -> sleep |
| sleep | 22:30-06:00 | home_b | sleep | 22:40 | sleep | bed -> sleep |

## Talk

- Hollis* (tide keeper): "Wound, checked, still right. It's the only honest clock in town." (voice hook: tend_clock/0 res://audio/voice/hollis/tend_clock_0.ogg)
- Hollis* (tide keeper): "Eleven seconds slow. I'll let it have that one." (voice hook: tend_clock/1 res://audio/voice/hollis/tend_clock_1.ogg)

## Views


## Checks

- PASS reset
- PASS located
- PASS brain-driven (Codet's kit)
- PASS slot morning_tea reached (home_b)
- PASS smart object used at home_b (bed)
- PASS slot morning_clock reached (pier_end)
- PASS slot lunch_bench reached (boardwalk_bench)
- PASS smart object used at boardwalk_bench (bench)
- PASS slot kayak_desk_early reached (kayak_hut)
- PASS smart object used at kayak_hut (counter)
- PASS slot afternoon_tea reached (kayak_hut)
- PASS smart object used at kayak_hut (counter)
- PASS slot kayak_desk_late reached (kayak_hut)
- PASS smart object used at kayak_hut (counter)
- PASS slot evening_clock reached (pier_end)
- PASS slot supper_and_chat reached (fish_bar)
- PASS slot fish_bar_chat reached (fish_bar)
- PASS slot quiet_hours reached (home_b)
- PASS smart object used at home_b (bed)
- PASS slot sleep reached (home_b)
- PASS smart object used at home_b (bed)
- PASS near: in obs.roster (LOD rendered)
- PASS near: in obs.nearby with talk verb
- PASS near: rendered, not far
- PASS far: LOD data (not rendered)
- PASS far: not in obs.roster / nearby
- PASS far: day keeps moving (data-simulated)
- PASS talk 1 ok
- PASS talk 1: line from the JSON pools
- PASS talk 1: voice hook fired for that line
- PASS talk 2 ok
- PASS talk 2: line from the JSON pools
- PASS talk 2: voice hook fired for that line
- PASS talk: lines rotate (or a one-line pool)
- PASS views (skipped: headless)
- PASS shift morning_tea held 06:00-07:00 at home_b (brain only, no fixed slot)
- **FAIL** shift morning_clock held 07:10-11:45 at pier_end (brain only, no fixed slot) (['07:30 ferry_slip', '07:40 ferry_slip', '07:50 ferry_slip', '08:00 ferry_slip'])
- **FAIL** shift weekend_ferry held 07:10-11:45 at ferry_slip (brain only, no fixed slot) (['09:40 kayak_hut', '09:50 kayak_hut', '10:00 kayak_hut', '10:10 kayak_hut'])
- PASS shift lunch_bench held 12:00-13:00 at boardwalk_bench (brain only, no fixed slot)
- PASS shift kayak_desk_early held 13:00-15:30 at kayak_hut (brain only, no fixed slot)
- PASS shift afternoon_tea held 15:30-16:00 at kayak_hut (brain only, no fixed slot)
- PASS shift kayak_desk_late held 16:00-17:30 at kayak_hut (brain only, no fixed slot)
- PASS shift evening_clock held 17:30-19:00 at pier_end (brain only, no fixed slot)
- PASS shift supper_and_chat held 19:00-19:40 at fish_bar (brain only, no fixed slot)
