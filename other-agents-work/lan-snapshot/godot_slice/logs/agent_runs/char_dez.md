# Character test: Dez* (`dez`)

route tech: restocks the campus snack machine, minds the Rec lockers. Run 2026-12-09 12:17 PST, seed 1, rendered (medium).

**Result: PASS** (36 checks, 0 failed)

## Timetable

| slot | window | place | action | reached | brain doing | smart use |
|---|---|---|---|---|---|---|
| breakfast | 06:30-08:00 | bakery_counter | buy_food | 06:40 |  |  |
| restock_am | 08:30-11:00 | campus_vending | work_shift | 08:40 | work_shift | vending -> buy_snack |
| lockers | 11:00-12:30 | rec_lockers | tidy | 11:10 | tidy | locker -> store |
| snack | 12:30-13:30 | campus_vending | grab_snack | 12:40 |  | vending -> buy_snack |
| quad_break | 13:30-15:30 | quad_bench | take_break | 13:40 | take_break | bench -> sit |
| plaza | 15:30-18:00 | plaza_bench | people_watch | 15:40 | people_watch | bench -> sit |
| caferow_bench | 18:00-20:00 | bench | take_break | 18:30 |  | bench -> sit |
| home_eve | 20:00-22:30 | home_b | tidy | 20:10 | tidy | bed -> sleep |
| sleep | 22:30-06:30 | home_b | sleep | 22:40 | sleep | bed -> sleep |

## Talk

- Dez* (route tech): "Day-old scones and a coffee. Fuel for the route." (voice hook: buy_food/0 res://audio/voice/dez/buy_food_0.ogg)
- Dez* (route tech): "Same scone as yesterday. Consistency is a virtue." (voice hook: buy_food/1 res://audio/voice/dez/buy_food_1.ogg)

## Views

- first: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_dez_first.png`
- second: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_dez_second.png`
- third: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_dez_third.png`

## Checks

- PASS reset
- PASS located
- PASS brain-driven (Codet's kit)
- PASS slot breakfast reached (bakery_counter)
- PASS slot restock_am reached (campus_vending)
- PASS smart object used at campus_vending (vending)
- PASS slot lockers reached (rec_lockers)
- PASS smart object used at rec_lockers (locker)
- PASS slot snack reached (campus_vending)
- PASS smart object used at campus_vending (vending)
- PASS slot quad_break reached (quad_bench)
- PASS smart object used at quad_bench (bench)
- PASS slot plaza reached (plaza_bench)
- PASS smart object used at plaza_bench (bench)
- PASS slot caferow_bench reached (bench)
- PASS smart object used at bench (bench)
- PASS slot home_eve reached (home_b)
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
- PASS view first rendered
- PASS view second rendered
- PASS view third rendered
