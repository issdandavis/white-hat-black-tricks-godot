# Agent run: FIRST DAY (play_day1.py)

- When: 2026-12-05 15:25 PT
- Seed: 1 · result: **not finished**
- Steps (bridge actions): 400 · errors returned: 364
- Game time: day 2 09:20 · sim time 124.2 s · wall time 44.6 s
- Ending state: step `dive`, finds [], credits 0, license TRAINEE, money $20, area Harbor State · Computer Lab (Annex B)
- Mission steps passed: unpack → phone → bus → tour → class → dive
- Actions used: choose ×5, go_to ×379, interact ×8, reset ×1, wait ×7
- Step log (JSONL, one line per step): `logs/agent_runs/try2.jsonl`

Only high-level actions; every target id came from the observation (objective.target_id, focus, menu).
Day 1 has no separate summary screen yet: it ends on the 'FIRST DAY ✔' toast after sleeping (the day-summary card is a Day 2 item in core_loop.md).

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
| 37 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 38 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 39 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 40 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 41 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 42 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 43 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 44 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 45 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 46 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 47 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 48 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 49 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 50 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 51 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 52 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 53 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 54 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 55 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 56 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 57 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 58 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 59 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 60 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 61 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 62 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 63 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 64 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 65 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 66 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 67 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 68 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 69 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 70 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 71 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 72 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 73 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 74 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 75 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 76 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 77 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 78 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 79 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 80 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 81 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 82 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 83 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 84 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 85 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 86 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 87 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 88 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 89 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 90 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 91 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 92 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 93 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 94 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 95 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 96 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 97 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 98 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 99 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 100 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 101 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 102 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 103 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 104 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 105 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 106 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 107 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 108 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 109 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 110 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 111 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 112 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 113 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 114 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 115 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 116 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 117 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 118 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 119 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 120 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 121 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 122 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 123 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 124 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 125 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 126 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 127 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 128 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 129 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 130 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 131 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 132 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 133 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 134 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 135 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 136 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 137 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 138 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 139 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 140 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 141 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 142 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 143 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 144 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 145 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 146 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 147 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 148 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 149 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 150 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 151 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 152 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 153 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 154 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 155 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 156 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 157 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 158 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 159 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 160 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 161 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 162 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 163 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 164 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 165 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 166 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 167 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 168 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 169 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 170 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 171 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 172 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 173 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 174 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 175 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 176 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 177 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 178 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 179 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 180 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 181 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 182 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 183 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 184 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 185 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 186 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 187 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 188 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 189 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 190 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 191 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 192 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 193 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 194 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 195 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 196 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 197 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 198 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 199 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 200 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 201 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 202 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 203 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 204 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 205 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 206 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 207 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 208 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 209 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 210 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 211 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 212 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 213 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 214 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 215 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 216 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 217 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 218 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 219 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 220 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 221 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 222 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 223 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 224 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 225 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 226 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 227 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 228 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 229 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 230 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 231 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 232 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 233 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 234 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 235 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 236 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 237 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 238 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 239 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 240 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 241 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 242 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 243 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 244 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 245 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 246 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 247 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 248 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 249 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 250 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 251 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 252 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 253 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 254 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 255 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 256 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 257 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 258 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 259 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 260 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 261 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 262 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 263 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 264 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 265 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 266 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 267 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 268 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 269 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 270 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 271 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 272 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 273 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 274 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 275 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 276 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 277 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 278 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 279 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 280 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 281 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 282 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 283 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 284 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 285 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 286 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 287 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 288 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 289 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 290 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 291 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 292 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 293 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 294 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 295 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 296 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 297 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 298 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 299 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 300 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 301 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 302 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 303 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 304 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 305 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 306 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 307 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 308 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 309 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 310 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 311 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 312 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 313 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 314 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 315 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 316 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 317 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 318 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 319 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 320 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 321 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 322 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 323 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 324 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 325 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 326 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 327 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 328 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 329 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 330 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 331 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 332 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 333 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 334 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 335 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 336 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 337 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 338 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 339 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 340 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 341 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 342 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 343 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 344 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 345 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 346 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 347 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 348 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 349 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 350 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 351 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 352 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 353 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 354 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 355 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 356 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 357 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 358 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 359 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 360 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 361 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 362 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 363 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 364 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 365 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 366 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 367 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 368 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 369 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 370 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 371 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 372 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 373 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 374 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 375 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 376 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 377 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 378 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 379 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 380 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 381 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 382 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 383 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 384 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 385 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 386 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 387 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 388 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 389 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 390 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 391 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 392 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 393 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 394 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 395 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 396 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 397 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 398 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 399 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
| 400 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | False | unknown_target | 09:20 | dive |
