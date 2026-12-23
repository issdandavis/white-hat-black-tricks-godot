# Agent run: DAY TWO (play_day2.py)

- When: 2026-12-05 21:26 PT
- Seed: 1 · ID choice: return · result: **DAY TWO complete, summary card shown**
- Steps (bridge actions): 23 · errors returned: 0
- Game time: day 4 07:00 · sim time 203.7 s · wall time 18.8 s
- Meters: kind_cold 1, rule_rebel -2 · credits 2 · money $16 · energy 100 · id_choice `return` · party ['wren']
- Combat: {"attack": 0, "parry": 0, "parried": 0, "perfect": 0, "dodge": 0}
- Mission steps passed: class → id → home → done
- Actions used: choose ×3, go_to ×6, interact ×5, reset ×1, sleep ×1, wait ×7
- Step log (JSONL): `logs/agent_runs/day2_try5.jsonl`

## Summary card (obs.summary)

```json
{
 "abs_day": 3,
 "d_kind": 1,
 "d_rebel": -2,
 "dive_note": "",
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
  }
 ],
 "reason": "You walked Wren*'s ID back to her.",
 "slices": {
  "Class": 50.0,
  "Dive": 0.0,
  "Open": 448.542499999991,
  "Town": 343.233333333164,
  "Travel": 0.0
 },
 "span": 841.775833333155,
 "story_day": 2,
 "turn_min": 1261.77583333316,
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
| 14 | interact | {"id": "beat:day2:return_wren"} | True |  | 12:15 | home |  |
| 15 | go_to | {"target": "beat:bed", "gait": "sprint", "timeout_s": 500} | True |  | 14:03 | home |  |
| 16 | wait | {"minutes": 60, "skip": true} | True |  | 15:03 | home |  |
| 17 | wait | {"minutes": 60, "skip": true} | True |  | 16:04 | home |  |
| 18 | wait | {"minutes": 60, "skip": true} | True |  | 17:04 | home |  |
| 19 | wait | {"minutes": 60, "skip": true} | True |  | 18:04 | home |  |
| 20 | wait | {"minutes": 60, "skip": true} | True |  | 19:04 | home |  |
| 21 | wait | {"minutes": 60, "skip": true} | True |  | 20:04 | home |  |
| 22 | wait | {"minutes": 55.77999999999997, "skip": true} | True |  | 21:00 | home |  |
| 23 | sleep | {} | True |  | 07:00 | done |  |
