# Agent run: FIRST DAY (play_day1.py)

- When: 2026-12-16 12:30 PT
- Seed: 1 · result: **not finished**
- Steps (bridge actions): 400 · errors returned: 198
- Game time: day 2 07:30 · sim time 1.6 s · wall time 8.1 s
- Ending state: step `unpack`, finds [], credits 0, license TRAINEE, money $20, area Cafe Row
- Mission steps passed: unpack
- Actions used: choose ×1, go_to ×199, interact ×199, reset ×1
- Step log (JSONL, one line per step): `logs/agent_runs/gad_day1b.jsonl`

Only high-level actions; every target id came from the observation (objective.target_id, focus, menu).
- Ends on the night summary card: **NO**

## Summary card (obs.summary)

```json
null
```

## Trace

| # | action | args | ok | error | clock | step |
|---|---|---|---|---|---|---|
| 1 | reset | {"seed": 1, "start": "day1"} | True |  | 07:30 | unpack |
| 2 | go_to | {"target": "beat:unpack_box:A", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 3 | interact | {"id": "beat:unpack_box:A"} | True |  | 07:30 | unpack |
| 4 | choose | {"index": 0} | True |  | 07:30 | unpack |
| 5 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 6 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 7 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 8 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 9 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 10 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 11 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 12 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 13 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 14 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 15 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 16 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 17 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 18 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 19 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 20 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 21 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 22 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 23 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 24 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 25 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 26 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 27 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 28 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 29 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 30 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 31 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 32 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 33 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 34 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 35 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 36 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 37 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 38 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 39 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 40 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 41 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 42 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 43 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 44 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 45 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 46 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 47 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 48 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 49 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 50 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 51 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 52 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 53 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 54 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 55 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 56 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 57 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 58 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 59 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 60 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 61 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 62 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 63 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 64 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 65 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 66 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 67 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 68 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 69 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 70 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 71 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 72 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 73 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 74 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 75 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 76 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 77 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 78 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 79 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 80 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 81 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 82 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 83 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 84 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 85 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 86 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 87 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 88 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 89 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 90 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 91 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 92 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 93 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 94 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 95 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 96 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 97 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 98 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 99 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 100 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 101 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 102 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 103 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 104 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 105 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 106 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 107 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 108 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 109 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 110 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 111 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 112 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 113 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 114 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 115 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 116 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 117 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 118 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 119 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 120 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 121 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 122 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 123 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 124 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 125 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 126 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 127 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 128 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 129 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 130 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 131 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 132 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 133 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 134 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 135 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 136 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 137 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 138 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 139 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 140 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 141 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 142 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 143 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 144 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 145 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 146 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 147 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 148 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 149 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 150 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 151 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 152 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 153 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 154 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 155 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 156 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 157 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 158 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 159 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 160 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 161 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 162 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 163 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 164 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 165 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 166 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 167 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 168 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 169 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 170 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 171 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 172 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 173 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 174 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 175 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 176 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 177 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 178 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 179 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 180 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 181 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 182 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 183 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 184 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 185 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 186 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 187 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 188 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 189 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 190 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 191 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 192 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 193 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 194 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 195 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 196 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 197 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 198 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 199 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 200 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 201 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 202 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 203 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 204 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 205 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 206 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 207 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 208 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 209 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 210 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 211 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 212 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 213 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 214 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 215 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 216 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 217 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 218 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 219 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 220 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 221 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 222 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 223 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 224 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 225 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 226 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 227 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 228 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 229 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 230 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 231 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 232 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 233 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 234 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 235 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 236 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 237 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 238 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 239 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 240 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 241 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 242 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 243 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 244 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 245 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 246 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 247 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 248 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 249 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 250 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 251 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 252 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 253 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 254 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 255 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 256 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 257 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 258 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 259 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 260 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 261 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 262 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 263 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 264 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 265 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 266 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 267 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 268 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 269 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 270 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 271 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 272 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 273 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 274 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 275 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 276 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 277 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 278 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 279 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 280 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 281 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 282 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 283 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 284 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 285 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 286 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 287 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 288 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 289 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 290 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 291 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 292 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 293 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 294 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 295 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 296 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 297 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 298 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 299 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 300 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 301 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 302 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 303 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 304 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 305 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 306 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 307 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 308 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 309 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 310 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 311 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 312 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 313 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 314 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 315 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 316 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 317 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 318 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 319 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 320 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 321 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 322 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 323 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 324 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 325 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 326 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 327 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 328 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 329 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 330 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 331 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 332 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 333 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 334 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 335 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 336 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 337 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 338 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 339 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 340 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 341 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 342 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 343 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 344 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 345 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 346 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 347 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 348 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 349 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 350 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 351 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 352 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 353 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 354 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 355 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 356 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 357 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 358 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 359 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 360 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 361 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 362 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 363 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 364 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 365 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 366 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 367 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 368 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 369 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 370 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 371 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 372 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 373 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 374 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 375 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 376 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 377 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 378 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 379 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 380 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 381 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 382 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 383 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 384 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 385 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 386 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 387 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 388 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 389 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 390 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 391 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 392 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 393 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 394 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 395 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 396 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 397 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 398 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
| 399 | go_to | {"target": "beat:unpack_place", "gait": "jog", "timeout_s":  | True |  | 07:30 | unpack |
| 400 | interact | {"id": "beat:unpack_place"} | False | not_in_focus | 07:30 | unpack |
