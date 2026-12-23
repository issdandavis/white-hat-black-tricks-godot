# Character test: Odessa Vane* (`odessa_vane`)

Rec Center equipment-desk keeper and Foam Herald, Harbor State. Run 2026-12-09 12:38 PST, seed 1, rendered (medium).

**Result: PASS** (38 checks, 0 failed)

## Timetable

| slot | window | place | action | reached | brain doing | smart use |
|---|---|---|---|---|---|---|
| morning_home | 06:30-07:15 | home_b | cook | 06:40 |  | bed -> sleep |
| quad_stretch | 07:30-08:15 | quad_bench | exercise | 07:40 | exercise | bench -> sit |
| desk_am | 08:30-12:00 | rec_center | run_equipment_desk | 08:40 | run_equipment_desk | counter -> order |
| lunch | 12:15-13:00 | commons_steps | take_break | 12:25 |  |  |
| desk_pm | 13:15-17:00 | rec_center | run_equipment_desk | 13:25 | sleep | counter -> order |
| roster_check | 17:15-18:30 | rec_center | roster_drills | 17:25 | roster_drills | counter -> order |
| bakery | 18:45-19:30 | bakery_counter | buy_food | 18:55 |  |  |
| study | 19:45-21:30 | library_desk | read | 19:55 |  |  |
| wind_down | 21:45-22:45 | home_b | tidy | 21:55 |  | bed -> sleep |
| sleep | 23:00-06:30 | home_b | sleep | 23:10 | sleep | bed -> sleep |

## Talk

- Odessa Vane* (equipment desk): "Footwork drills. The geese remain unimpressed." (voice hook: exercise/0 res://audio/voice/odessa_vane/exercise_0.ogg)
- Odessa Vane* (equipment desk): "Footwork drills. The geese remain unimpressed." (voice hook: exercise/0 res://audio/voice/odessa_vane/exercise_0.ogg)

## Views

- first: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_odessa_vane_first.png`
- second: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_odessa_vane_second.png`
- third: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_odessa_vane_third.png`

## Checks

- PASS reset
- PASS located
- PASS brain-driven (Codet's kit)
- PASS slot morning_home reached (home_b)
- PASS smart object used at home_b (bed)
- PASS slot quad_stretch reached (quad_bench)
- PASS smart object used at quad_bench (bench)
- PASS slot desk_am reached (rec_center)
- PASS smart object used at rec_center (counter)
- PASS slot lunch reached (commons_steps)
- PASS slot desk_pm reached (rec_center)
- PASS smart object used at rec_center (counter)
- PASS slot roster_check reached (rec_center)
- PASS smart object used at rec_center (counter)
- PASS slot bakery reached (bakery_counter)
- PASS slot study reached (library_desk)
- PASS slot wind_down reached (home_b)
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
- PASS fixed slot desk_am held 08:30-12:00 at rec_center (authored)
- PASS fixed slot desk_pm held 13:15-17:00 at rec_center (authored)
