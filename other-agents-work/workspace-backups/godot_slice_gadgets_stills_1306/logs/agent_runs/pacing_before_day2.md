# Agent run: DAY TWO (play_day2.py)

- When: 2026-12-10 01:01 PT
- Seed: 1 · ID choice: return · result: **DAY TWO complete, summary card shown**
- Steps (bridge actions): 100 · errors returned: 0
- Game time: day 4 07:00 · sim time 323.6 s · wall time 30.1 s
- Meters: kind_cold 1, rule_rebel -2 · credits 2 · money $16 · energy 99 · id_choice `return` · party ['wren']
- Combat: {"attack": 28, "parry": 17, "parried": 13, "perfect": 13, "dodge": 1, "evaded": 1}
- Mission steps passed: class → id → dive → home → done
- Actions used: attack ×28, choose ×4, dodge ×1, go_to ×13, interact ×9, parry ×17, reset ×1, sleep ×1, wait ×26
- Step log (JSONL): `logs/agent_runs/pacing_before_day2.jsonl`

## Summary card (obs.summary)

```json
{
 "abs_day": 3,
 "d_kind": 1,
 "d_rebel": -2,
 "dive_note": "Dive was Lampwell Threshold with Wren*, 45m.",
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
  "Dive": 45.0333333333338,
  "Open": 445.40416666666,
  "Town": 301.337499999992,
  "Travel": 0.0
 },
 "span": 841.774999999986,
 "story_day": 2,
 "turn_min": 1261.77499999999,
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
| 15 | wait | {"minutes": 15, "skip": true} | True |  | 12:30 | dive |  |
| 16 | wait | {"minutes": 15, "skip": true} | True |  | 12:45 | dive |  |
| 17 | wait | {"minutes": 15, "skip": true} | True |  | 13:00 | dive |  |
| 18 | wait | {"minutes": 15, "skip": true} | True |  | 13:15 | dive |  |
| 19 | wait | {"minutes": 15, "skip": true} | True |  | 13:30 | dive |  |
| 20 | wait | {"minutes": 15, "skip": true} | True |  | 13:45 | dive |  |
| 21 | wait | {"minutes": 15, "skip": true} | True |  | 14:00 | dive |  |
| 22 | wait | {"minutes": 15, "skip": true} | True |  | 14:16 | dive |  |
| 23 | wait | {"minutes": 15, "skip": true} | True |  | 14:31 | dive |  |
| 24 | wait | {"minutes": 15, "skip": true} | True |  | 14:46 | dive |  |
| 25 | wait | {"minutes": 15, "skip": true} | True |  | 15:01 | dive |  |
| 26 | wait | {"minutes": 15, "skip": true} | True |  | 15:16 | dive |  |
| 27 | wait | {"minutes": 15, "skip": true} | True |  | 15:31 | dive |  |
| 28 | wait | {"minutes": 15, "skip": true} | True |  | 15:46 | dive |  |
| 29 | wait | {"minutes": 15, "skip": true} | True |  | 16:01 | dive |  |
| 30 | wait | {"minutes": 15, "skip": true} | True |  | 16:16 | dive |  |
| 31 | wait | {"minutes": 15, "skip": true} | True |  | 16:31 | dive |  |
| 32 | wait | {"minutes": 15, "skip": true} | True |  | 16:46 | dive |  |
| 33 | wait | {"minutes": 15, "skip": true} | True |  | 17:01 | dive |  |
| 34 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | True |  | 17:04 | dive |  |
| 35 | interact | {"id": "beat:academy:enter:dive"} | True |  | 17:04 | dive |  |
| 36 | go_to | {"target": "beat:academy:rig", "gait": "jog", "timeout_s": 4 | True |  | 17:09 | dive |  |
| 37 | interact | {"id": "beat:academy:rig"} | True |  | 17:09 | dive |  |
| 38 | choose | {"index": 1} | True |  | 17:09 | dive | 3 |
| 39 | wait | {"seconds": 0.5} | True |  | 17:09 | dive | 3 |
| 40 | wait | {"seconds": 0.5} | True |  | 17:09 | dive | 3 |
| 41 | wait | {"seconds": 0.5} | True |  | 17:09 | dive | 3 |
| 42 | wait | {"seconds": 0.5} | True |  | 17:09 | dive | 3 |
| 43 | go_to | {"target": "lampwell:next"} | True |  | 17:09 | dive | 3 |
| 44 | attack | {"target": "wickrunner_2", "hits": 3} | True |  | 17:09 | dive | 3 |
| 45 | attack | {"target": "wickrunner_1", "hits": 3} | True |  | 17:09 | dive | 3 |
| 46 | attack | {"target": "wickrunner_3", "hits": 3} | True |  | 17:09 | dive | 3 |
| 47 | go_to | {"target": "lampwell:next"} | True |  | 17:09 | dive | 3 |
| 48 | attack | {"target": "wickrunner_7", "hits": 3} | True |  | 17:09 | dive | 3 |
| 49 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:09 | dive | 2 |
| 50 | attack | {"target": "wickrunner_6", "hits": 3} | True |  | 17:09 | dive | 2 |
| 51 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 2 |
| 52 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:09 | dive | 2 |
| 53 | dodge | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 54 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 55 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 1 |
| 56 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:09 | dive | 1 |
| 57 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 1 |
| 58 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 1 |
| 59 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:09 | dive | 3 |
| 60 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:09 | dive | 3 |
| 61 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 3 |
| 62 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:09 | dive | 3 |
| 63 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 64 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:09 | dive | 2 |
| 65 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 66 | attack | {"target": "plinth_guard_4", "hits": 3} | True |  | 17:09 | dive | 2 |
| 67 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 2 |
| 68 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:09 | dive | 2 |
| 69 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 70 | attack | {"target": "plinth_guard_5", "hits": 3} | True |  | 17:09 | dive | 2 |
| 71 | go_to | {"target": "lampwell:next"} | True |  | 17:09 | dive | 2 |
| 72 | attack | {"target": "banner_kite_10", "hits": 3} | True |  | 17:09 | dive | 2 |
| 73 | attack | {"target": "banner_kite_8", "hits": 3} | True |  | 17:09 | dive | 2 |
| 74 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 75 | attack | {"target": "banner_kite_9", "hits": 3} | True |  | 17:09 | dive | 2 |
| 76 | go_to | {"target": "lampwell:next"} | True |  | 17:09 | dive | 2 |
| 77 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 1 |
| 78 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 1 |
| 79 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 1 |
| 80 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 1 |
| 81 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 1 |
| 82 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 1 |
| 83 | attack | {"target": "wickrunner_14", "hits": 3} | True |  | 17:09 | dive | 1 |
| 84 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 1 |
| 85 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 3 |
| 86 | attack | {"target": "wickrunner_13", "hits": 3} | True |  | 17:09 | dive | 3 |
| 87 | attack | {"target": "wickrunner_13", "hits": 3} | True |  | 17:09 | dive | 3 |
| 88 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 2 |
| 89 | parry | {"at_tell_left": 0.1, "within_s": 3.0} | True |  | 17:09 | dive | 2 |
| 90 | parry | {"at_tell_left": 0.1, "within_s": 1.0} | True |  | 17:09 | dive | 2 |
| 91 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 2 |
| 92 | attack | {"target": "seneschal_11", "hits": 3} | True |  | 17:09 | dive | 2 |
| 93 | interact | {"id": "logout"} | True |  | 17:54 | home |  |
| 94 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 17:58 | home |  |
| 95 | interact | {"id": "beat:academy:exit"} | True |  | 17:58 | home |  |
| 96 | go_to | {"target": "beat:bed", "gait": "sprint", "timeout_s": 500} | True |  | 18:59 | home |  |
| 97 | wait | {"minutes": 60, "skip": true} | True |  | 19:59 | home |  |
| 98 | wait | {"minutes": 60, "skip": true} | True |  | 20:59 | home |  |
| 99 | wait | {"minutes": 0.900000000000091, "skip": true} | True |  | 21:00 | home |  |
| 100 | sleep | {} | True |  | 07:00 | done |  |
