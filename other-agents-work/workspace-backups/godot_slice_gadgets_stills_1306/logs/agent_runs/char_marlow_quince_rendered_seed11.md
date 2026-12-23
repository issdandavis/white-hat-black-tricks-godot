# Character test: Marlow Quince* (`marlow_quince`)

Pixel Arcade counter keeper and keeper of the Lyceum Wall, Cafe Row. Run 2026-12-10 02:01 PST, seed 11, rendered (medium).

**Result: PASS** (34 checks, 0 failed)

## Timetable

| slot | window | place | action | reached | brain doing | smart use |
|---|---|---|---|---|---|---|
| sleep | 00:30-08:00 | home_b | sleep | 00:40 | sleep | bed -> sleep |
| coffee | 08:15-09:00 | bakery_counter | buy_food | 08:25 |  |  |
| reading | 09:15-12:00 | library_desk | read | 09:25 |  |  |
| lunch | 12:15-13:00 | noodle_bar | buy_food | 12:25 |  |  |
| counter_pm | 13:15-18:00 | arcade | mind_counter | 13:25 | mind_counter | counter -> order |
| break | 18:15-19:00 | bench | take_break | 18:25 |  | bench -> sit |
| counter_eve | 19:15-23:30 | arcade | mind_counter | 19:25 |  | counter -> order |
| wind_down | 23:45-00:15 | home_b | tidy | 23:55 |  | bed -> sleep |

## Talk

- Marlow Quince* (arcade counter): "Welcome to Pixel Arcade. Tokens on the left, legends on the wall." (voice hook: mind_counter/0 res://audio/voice/marlow_quince/mind_counter_0.ogg)
- Marlow Quince* (arcade counter): "The cabinet says 'AAA'. The wall says 'Anika, who beat Rafa on a Tuesday.' Whole name, please." (voice hook: mind_counter/1 res://audio/voice/marlow_quince/mind_counter_1.ogg)

## Views

- first: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_marlow_quince_first.png`
- second: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_marlow_quince_second.png`
- third: `/workspace/college-hacker-game/godot_slice/logs/agent_runs/char_marlow_quince_third.png`

## Checks

- PASS reset
- PASS located
- PASS brain-driven (Codet's kit)
- PASS slot sleep reached (home_b)
- PASS smart object used at home_b (bed)
- PASS slot coffee reached (bakery_counter)
- PASS slot reading reached (library_desk)
- PASS slot lunch reached (noodle_bar)
- PASS slot counter_pm reached (arcade)
- PASS smart object used at arcade (counter)
- PASS slot break reached (bench)
- PASS smart object used at bench (bench)
- PASS slot counter_eve reached (arcade)
- PASS smart object used at arcade (counter)
- PASS slot wind_down reached (home_b)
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
- PASS shift counter_pm held 13:15-18:00 at arcade (brain only, no fixed slot)
- PASS shift counter_eve held 19:15-23:30 at arcade (brain only, no fixed slot)
