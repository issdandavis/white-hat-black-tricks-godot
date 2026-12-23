# Agent run: FIRST DAY (play_day1.py)

- When: 2026-12-10 01:11 PT
- Seed: 1 · result: **FIRST DAY complete**
- Steps (bridge actions): 62 · errors returned: 0
- Game time: day 3 07:00 · sim time 461.5 s · wall time 213.4 s
- Ending state: step `done`, finds ['latte', 'gull', 'lookout'], credits 0, license TRAINEE, money $16, area Cafe Row
- Mission steps passed: unpack → phone → bus → tour → class → dive → roam → home → done
- Actions used: choose ×6, go_to ×26, interact ×13, reset ×1, sleep ×1, wait ×15
- Step log (JSONL, one line per step): `logs/agent_runs/pacing_after_day1.jsonl`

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
  "Class": 41.899999999992,
  "Dive": 135.033333333224,
  "Open": 145.385833333325,
  "Town": 489.458333333217,
  "Travel": 0.0
 },
 "span": 811.777499999758,
 "story_day": 1,
 "turn_min": 1261.77749999976,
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
| 18 | go_to | {"target": "ione", "gait": "jog"} | True |  | 08:15 | class |
| 19 | wait | {"seconds": 8} | True |  | 08:31 | class |
| 20 | go_to | {"target": "beat:academy:enter:lab", "gait": "jog", "timeout | True |  | 08:35 | class |
| 21 | interact | {"id": "beat:academy:enter:lab"} | True |  | 08:35 | class |
| 22 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 08:38 | class |
| 23 | interact | {"id": "beat:academy:seat"} | True |  | 08:38 | class |
| 24 | choose | {"index": 0} | True |  | 08:38 | class |
| 25 | choose | {"index": 0} | True |  | 08:38 | class |
| 26 | choose | {"index": 0} | True |  | 09:20 | dive |
| 27 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 09:22 | dive |
| 28 | interact | {"id": "beat:academy:exit"} | True |  | 09:22 | dive |
| 29 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | True |  | 10:52 | dive |
| 30 | interact | {"id": "beat:academy:enter:dive"} | True |  | 10:52 | dive |
| 31 | go_to | {"target": "beat:academy:rig", "gait": "jog", "timeout_s": 4 | True |  | 10:57 | dive |
| 32 | interact | {"id": "beat:academy:rig"} | True |  | 10:57 | dive |
| 33 | choose | {"index": 0} | True |  | 10:57 | dive |
| 34 | wait | {"minutes": 5} | True |  | 13:12 | roam |
| 35 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 13:16 | roam |
| 36 | interact | {"id": "beat:academy:exit"} | True |  | 13:16 | roam |
| 37 | go_to | {"target": "beat:day1:latte", "gait": "jog", "timeout_s": 40 | True |  | 15:51 | roam |
| 38 | interact | {"id": "beat:day1:latte"} | True |  | 15:51 | roam |
| 39 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:46 | roam |
| 40 | wait | {"seconds": 4} | True |  | 16:54 | roam |
| 41 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:54 | roam |
| 42 | wait | {"seconds": 4} | True |  | 17:02 | roam |
| 43 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 17:03 | roam |
| 44 | wait | {"seconds": 4} | True |  | 17:11 | roam |
| 45 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:14 | roam |
| 46 | wait | {"seconds": 4} | True |  | 17:22 | roam |
| 47 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:22 | roam |
| 48 | wait | {"seconds": 4} | True |  | 17:30 | roam |
| 49 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:31 | roam |
| 50 | wait | {"seconds": 4} | True |  | 17:39 | roam |
| 51 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 17:49 | roam |
| 52 | wait | {"seconds": 4} | True |  | 17:57 | roam |
| 53 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:09 | roam |
| 54 | wait | {"seconds": 4} | True |  | 18:17 | roam |
| 55 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:32 | home |
| 56 | wait | {"seconds": 4} | True |  | 18:35 | home |
| 57 | go_to | {"target": "find:lookout", "gait": "sprint", "timeout_s": 40 | True |  | 19:03 | home |
| 58 | wait | {"seconds": 2} | True |  | 19:04 | home |
| 59 | go_to | {"target": "beat:bed", "gait": "sprint", "timeout_s": 400} | True |  | 19:37 | home |
| 60 | wait | {"minutes": 60, "skip": true} | True |  | 20:37 | home |
| 61 | wait | {"minutes": 22.339999999999918, "skip": true} | True |  | 21:00 | home |
| 62 | sleep | {} | True |  | 07:00 | done |
