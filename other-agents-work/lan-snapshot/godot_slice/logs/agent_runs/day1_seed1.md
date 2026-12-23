# Agent run: FIRST DAY (play_day1.py)

- When: 2026-12-09 13:03 PT
- Seed: 1 · result: **FIRST DAY complete**
- Steps (bridge actions): 74 · errors returned: 0
- Game time: day 3 07:00 · sim time 485.2 s · wall time 43.1 s
- Ending state: step `done`, finds ['latte', 'gull', 'lookout'], credits 0, license TRAINEE, money $16, area Cafe Row
- Mission steps passed: unpack → phone → bus → tour → class → dive → roam → home → done
- Actions used: choose ×6, go_to ×32, interact ×13, reset ×1, sleep ×1, wait ×21
- Step log (JSONL, one line per step): `logs/agent_runs/day1_seed1.jsonl`

Only high-level actions; every target id came from the observation (objective.target_id, focus, menu).
- Ends on the night summary card: **yes** (abs_day 2, dive note "Dive was the Training Room, 2h 15m.", money $16 from $20)

## Summary card (obs.summary)

```json
{
 "abs_day": 2,
 "d_kind": 0,
 "d_rebel": 0,
 "dive_note": "Dive was the Training Room, 2h 15m.",
 "id_choice": "",
 "ledger": [
  {
   "amount": -4,
   "label": "First latte of term"
  }
 ],
 "money": 16,
 "money_start": 20,
 "now": [
  0,
  0
 ],
 "people": [
  {
   "day": 1,
   "line": "The Hill tour. She walked ahead; you caught up.",
   "name": "Ione"
  },
  {
   "day": 1,
   "line": "Intro to Python, 1 of 3.",
   "name": "Prof. Ada*"
  },
  {
   "day": 1,
   "line": "Dive Lab. The Training Room.",
   "name": "Bram"
  },
  {
   "day": 1,
   "line": "Cafe counter. The latte bet, settled.",
   "name": "Mara"
  }
 ],
 "reason": "",
 "slices": {
  "Class": 41.3666666666592,
  "Dive": 135.033333333224,
  "Open": 143.686666666658,
  "Town": 491.716666666556,
  "Travel": 0.0
 },
 "span": 811.803333333097,
 "story_day": 1,
 "turn_min": 1261.8033333331,
 "turn_text": "9:02 PM",
 "wake": [
  0,
  0
 ],
 "wake_min": 450.0,
 "wake_text": "7:30 AM",
 "weekday": "Monday"
}
```

## Trace

| # | action | args | ok | error | clock | step |
|---|---|---|---|---|---|---|
| 1 | reset | {"seed": 1, "start": "day1"} | True |  | 07:30 | unpack |
| 2 | go_to | {"target": "beat:unpack_box:A", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 3 | interact | {"id": "beat:unpack_box:A"} | True |  | 07:30 | unpack |
| 4 | choose | {"index": 0} | True |  | 07:30 | unpack |
| 5 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 6 | interact | {"id": "beat:unpack_place"} | True |  | 07:30 | unpack |
| 7 | go_to | {"target": "beat:unpack_box:A", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 8 | interact | {"id": "beat:unpack_box:A"} | True |  | 07:30 | unpack |
| 9 | choose | {"index": 0} | True |  | 07:30 | unpack |
| 10 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 11 | interact | {"id": "beat:unpack_place"} | True |  | 07:30 | phone |
| 12 | go_to | {"target": "beat:day1:phone", "gait": "jog", "timeout_s": 40 | True |  | 07:30 | phone |
| 13 | interact | {"id": "beat:day1:phone"} | True |  | 07:30 | bus |
| 14 | go_to | {"target": "beat:day1:bus", "gait": "jog", "timeout_s": 400} | True |  | 07:30 | bus |
| 15 | interact | {"id": "beat:day1:bus"} | True |  | 07:30 | tour |
| 16 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 17 | wait | {"seconds": 8} | True |  | 07:30 | tour |
| 18 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 19 | wait | {"seconds": 8} | True |  | 07:30 | tour |
| 20 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 21 | wait | {"seconds": 8} | True |  | 07:30 | tour |
| 22 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 23 | wait | {"seconds": 8} | True |  | 07:30 | tour |
| 24 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 25 | wait | {"seconds": 8} | True |  | 07:30 | tour |
| 26 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 27 | wait | {"seconds": 8} | True |  | 07:30 | tour |
| 28 | go_to | {"target": "ione", "gait": "jog"} | True |  | 08:16 | class |
| 29 | wait | {"seconds": 8} | True |  | 08:32 | class |
| 30 | go_to | {"target": "beat:academy:enter:lab", "gait": "jog", "timeout | True |  | 08:35 | class |
| 31 | interact | {"id": "beat:academy:enter:lab"} | True |  | 08:35 | class |
| 32 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 08:38 | class |
| 33 | interact | {"id": "beat:academy:seat"} | True |  | 08:38 | class |
| 34 | choose | {"index": 0} | True |  | 08:38 | class |
| 35 | choose | {"index": 0} | True |  | 08:38 | class |
| 36 | choose | {"index": 0} | True |  | 09:20 | dive |
| 37 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 09:22 | dive |
| 38 | interact | {"id": "beat:academy:exit"} | True |  | 09:22 | dive |
| 39 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | True |  | 10:52 | dive |
| 40 | interact | {"id": "beat:academy:enter:dive"} | True |  | 10:52 | dive |
| 41 | go_to | {"target": "beat:academy:rig", "gait": "jog", "timeout_s": 4 | True |  | 10:57 | dive |
| 42 | interact | {"id": "beat:academy:rig"} | True |  | 10:57 | dive |
| 43 | choose | {"index": 0} | True |  | 10:57 | dive |
| 44 | wait | {"minutes": 5} | True |  | 13:12 | roam |
| 45 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 13:16 | roam |
| 46 | interact | {"id": "beat:academy:exit"} | True |  | 13:16 | roam |
| 47 | go_to | {"target": "beat:day1:latte", "gait": "jog", "timeout_s": 40 | True |  | 15:51 | roam |
| 48 | interact | {"id": "beat:day1:latte"} | True |  | 15:51 | roam |
| 49 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:46 | roam |
| 50 | wait | {"seconds": 4} | True |  | 16:54 | roam |
| 51 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:54 | roam |
| 52 | wait | {"seconds": 4} | True |  | 17:02 | roam |
| 53 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 17:03 | roam |
| 54 | wait | {"seconds": 4} | True |  | 17:11 | roam |
| 55 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:14 | roam |
| 56 | wait | {"seconds": 4} | True |  | 17:22 | roam |
| 57 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:22 | roam |
| 58 | wait | {"seconds": 4} | True |  | 17:30 | roam |
| 59 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:31 | roam |
| 60 | wait | {"seconds": 4} | True |  | 17:39 | roam |
| 61 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 17:48 | roam |
| 62 | wait | {"seconds": 4} | True |  | 17:56 | roam |
| 63 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:05 | roam |
| 64 | wait | {"seconds": 4} | True |  | 18:13 | roam |
| 65 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:13 | roam |
| 66 | wait | {"seconds": 4} | True |  | 18:21 | roam |
| 67 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 18:33 | home |
| 68 | wait | {"seconds": 4} | True |  | 18:36 | home |
| 69 | go_to | {"target": "find:lookout", "gait": "sprint", "timeout_s": 40 | True |  | 19:04 | home |
| 70 | wait | {"seconds": 2} | True |  | 19:06 | home |
| 71 | go_to | {"target": "beat:bed", "gait": "sprint", "timeout_s": 400} | True |  | 19:39 | home |
| 72 | wait | {"minutes": 60, "skip": true} | True |  | 20:39 | home |
| 73 | wait | {"minutes": 20.61999999999989, "skip": true} | True |  | 21:00 | home |
| 74 | sleep | {} | True |  | 07:00 | done |
