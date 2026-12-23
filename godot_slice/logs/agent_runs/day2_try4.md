# Agent run: DAY TWO (play_day2.py)

- When: 2026-12-05 21:20 PT
- Seed: 1 · ID choice: return · result: **DAY TWO complete, summary card shown**
- Steps (bridge actions): 74 · errors returned: 0
- Game time: day 4 07:00 · sim time 439.7 s · wall time 39.4 s
- Meters: kind_cold 1, rule_rebel -2 · credits 2 · money $16 · energy 70 · id_choice `return` · party ['wren']
- Combat: {"attack": 28, "parry": 17, "parried": 13, "perfect": 13, "dodge": 0}
- Mission steps passed: class → id → dive → home → done
- Actions used: attack ×28, choose ×4, go_to ×13, interact ×9, parry ×17, reset ×1, sleep ×1, wait ×1
- Step log (JSONL): `logs/agent_runs/day2_try4.jsonl`

## Summary card (obs.summary)

```json
{
 "abs_day": 3,
 "d_kind": 1,
 "d_rebel": -2,
 "dive_note": "Dive was Lampwell Threshold with Wren*, 7h 27m.",
 "id_choice": "return",
 "ledger": [],
 "money": 16,
 "money_start": 16,
 "now": [
  1,
  -2
 ],
 "people": [
  {
   "day": 2,
   "line": "MATH 98. Rise over run, 2 of 2.",
   "name": "Prof. Izack Thorne"
  },
  {
   "day": 2,
   "line": "The quad. You gave her ID back; she's in rig two tonight.",
   "name": "Wren*"
  },
  {
   "day": 2,
   "line": "Dive Lab. Signed off the supervised floor.",
   "name": "Bram"
  }
 ],
 "reason": "You walked Wren*'s ID back to her.",
 "slices": {
  "Class": 50.0,
  "Dive": 446.92916666646,
  "Open": 63.7666666666701,
  "Town": 281.079166666731,
  "Travel": 0.0
 },
 "span": 841.774999999861,
 "story_day": 2,
 "turn_min": 1261.77499999986,
 "turn_text": "9:02 PM",
 "wake": [
  0,
  0
 ],
 "wake_min": 420.0,
 "wake_text": "7:00 AM",
 "weekday": "Tuesday"
}
```

## Trace

| # | action | args | ok | error | clock | step | hearts |
|---|---|---|---|---|---|---|---|
| 1 | reset | {"seed": 1, "start": "day2"} | True |  | 07:00 | class |  |
| 2 | go_to | {"target": "beat:academy:enter:lecture", "gait": "jog", "tim | True |  | 09:45 | class |  |
| 3 | interact | {"id": "beat:academy:enter:lecture"} | True |  | 09:45 | class |  |
| 4 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:49 | class |  |
| 5 | interact | {"id": "beat:academy:seat"} | True |  | 10:00 | class |  |
| 6 | choose | {"index": 0} | True |  | 10:00 | class |  |
| 7 | choose | {"index": 2} | True |  | 10:50 | id |  |
| 8 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 10:53 | id |  |
| 9 | interact | {"id": "beat:academy:exit"} | True |  | 10:53 | id |  |
| 10 | go_to | {"target": "beat:day2:id", "gait": "jog", "timeout_s": 400} | True |  | 11:12 | id |  |
| 11 | interact | {"id": "beat:day2:id"} | True |  | 11:13 | id |  |
| 12 | choose | {"index": 0} | True |  | 11:13 | id |  |
| 13 | go_to | {"target": "beat:day2:return_wren", "gait": "jog", "timeout_ | True |  | 12:15 | id |  |
| 14 | interact | {"id": "beat:day2:return_wren"} | True |  | 12:15 | dive |  |
| 15 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | True |  | 12:18 | dive |  |
| 16 | interact | {"id": "beat:academy:enter:dive"} | True |  | 12:18 | dive |  |
| 17 | go_to | {"target": "beat:academy:rig", "gait": "jog", "timeout_s": 4 | True |  | 12:22 | dive |  |
| 18 | interact | {"id": "beat:academy:rig"} | True |  | 12:23 | dive |  |
| 19 | choose | {"index": 1} | True |  | 16:23 | dive | 3 |
| 20 | go_to | {"target": "lampwell:next"} | True |  | 16:32 | dive | 3 |
| 21 | attack | {"target": "wickrunner_2", "hits": 3} | True |  | 16:36 | dive | 3 |
| 22 | attack | {"target": "wickrunner_1", "hits": 3} | True |  | 16:39 | dive | 3 |
| 23 | attack | {"target": "wickrunner_3", "hits": 3} | True |  | 16:42 | dive | 3 |
| 24 | go_to | {"target": "lampwell:next"} | True |  | 16:49 | dive | 3 |
| 25 | attack | {"target": "wickrunner_7", "hits": 3} | True |  | 16:55 | dive | 3 |
| 26 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 16:58 | dive | 2 |
| 27 | attack | {"target": "wickrunner_6", "hits": 3} | True |  | 17:00 | dive | 2 |
| 28 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:03 | dive | 2 |
| 29 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:05 | dive | 2 |
| 30 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:06 | dive | 1 |
| 31 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:08 | dive | 1 |
| 32 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:10 | dive | 1 |
| 33 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:13 | dive | 1 |
| 34 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:16 | dive | 3 |
| 35 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:32 | dive | 3 |
| 36 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:33 | dive | 3 |
| 37 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:35 | dive | 3 |
| 38 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:37 | dive | 3 |
| 39 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:38 | dive | 2 |
| 40 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:40 | dive | 2 |
| 41 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:41 | dive | 2 |
| 42 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:43 | dive | 2 |
| 43 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:46 | dive | 2 |
| 44 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:48 | dive | 2 |
| 45 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:49 | dive | 2 |
| 46 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:51 | dive | 2 |
| 47 | go_to | {"target": "lampwell:next"} | True |  | 18:29 | dive | 2 |
| 48 | attack | {"target": "banner_kite_10", "hits": 3} | True |  | 18:31 | dive | 2 |
| 49 | attack | {"target": "banner_kite_8", "hits": 3} | True |  | 18:32 | dive | 2 |
| 50 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 18:33 | dive | 2 |
| 51 | attack | {"target": "banner_kite_9", "hits": 3} | True |  | 18:34 | dive | 2 |
| 52 | go_to | {"target": "lampwell:next"} | True |  | 18:36 | dive | 2 |
| 53 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 18:39 | dive | 1 |
| 54 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 18:41 | dive | 1 |
| 55 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 18:42 | dive | 1 |
| 56 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 18:42 | dive | 1 |
| 57 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 18:43 | dive | 1 |
| 58 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 18:44 | dive | 1 |
| 59 | attack | {"target": "wickrunner_14", "hits": 3} | True |  | 18:45 | dive | 1 |
| 60 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 18:46 | dive | 1 |
| 61 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 18:47 | dive | 3 |
| 62 | attack | {"target": "wickrunner_13", "hits": 3} | True |  | 18:53 | dive | 3 |
| 63 | attack | {"target": "wickrunner_13", "hits": 3} | True |  | 18:57 | dive | 3 |
| 64 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 18:59 | dive | 2 |
| 65 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 19:01 | dive | 2 |
| 66 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 19:02 | dive | 2 |
| 67 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 19:03 | dive | 2 |
| 68 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 19:03 | dive | 2 |
| 69 | interact | {"id": "logout"} | True |  | 19:50 | home |  |
| 70 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 19:51 | home |  |
| 71 | interact | {"id": "beat:academy:exit"} | True |  | 19:51 | home |  |
| 72 | go_to | {"target": "beat:bed", "gait": "sprint", "timeout_s": 500} | True |  | 20:32 | home |  |
| 73 | wait | {"minutes": 27.59999999999991, "skip": true} | True |  | 21:00 | home |  |
| 74 | sleep | {} | True |  | 07:00 | done |  |
