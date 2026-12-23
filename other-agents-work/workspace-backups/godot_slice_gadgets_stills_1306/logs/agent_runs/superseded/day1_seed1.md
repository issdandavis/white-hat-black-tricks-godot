# Agent run: FIRST DAY (play_day1.py)

- When: 2026-12-05 15:31 PT
- Seed: 1 · result: **not finished**
- Steps (bridge actions): 400 · errors returned: 0
- Game time: day 3 00:14 · sim time 531.4 s · wall time 138.5 s
- Ending state: step `home`, finds ['latte', 'gull', 'lookout'], credits 0, license TRAINEE, money $16, area Cafe Row
- Mission steps passed: unpack → phone → bus → tour → class → dive → roam → home
- Actions used: choose ×6, go_to ×301, interact ×13, reset ×1, wait ×79
- Step log (JSONL, one line per step): `logs/agent_runs/day1_seed1.jsonl`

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
| 37 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 09:22 | dive |
| 38 | interact | {"id": "beat:academy:exit"} | True |  | 09:22 | dive |
| 39 | go_to | {"target": "beat:academy:enter:dive", "gait": "jog", "timeou | True |  | 10:52 | dive |
| 40 | interact | {"id": "beat:academy:enter:dive"} | True |  | 10:52 | dive |
| 41 | go_to | {"target": "beat:academy:rig", "gait": "jog", "timeout_s": 4 | True |  | 10:57 | dive |
| 42 | interact | {"id": "beat:academy:rig"} | True |  | 10:57 | dive |
| 43 | choose | {"index": 0} | True |  | 13:12 | dive |
| 44 | go_to | {"target": "beat:academy:rig", "gait": "jog", "timeout_s": 4 | True |  | 13:12 | roam |
| 45 | go_to | {"target": "beat:academy:exit", "gait": "jog", "timeout_s":  | True |  | 13:17 | roam |
| 46 | interact | {"id": "beat:academy:exit"} | True |  | 13:17 | roam |
| 47 | go_to | {"target": "beat:day1:latte", "gait": "jog", "timeout_s": 40 | True |  | 15:52 | roam |
| 48 | interact | {"id": "beat:day1:latte"} | True |  | 15:52 | roam |
| 49 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:47 | roam |
| 50 | wait | {"minutes": 0.2} | True |  | 16:47 | roam |
| 51 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:47 | roam |
| 52 | wait | {"minutes": 0.2} | True |  | 16:47 | roam |
| 53 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:47 | roam |
| 54 | wait | {"minutes": 0.2} | True |  | 16:48 | roam |
| 55 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:48 | roam |
| 56 | wait | {"minutes": 0.2} | True |  | 16:48 | roam |
| 57 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:48 | roam |
| 58 | wait | {"minutes": 0.2} | True |  | 16:48 | roam |
| 59 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:48 | roam |
| 60 | wait | {"minutes": 0.2} | True |  | 16:49 | roam |
| 61 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:49 | roam |
| 62 | wait | {"minutes": 0.2} | True |  | 16:49 | roam |
| 63 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:49 | roam |
| 64 | wait | {"minutes": 0.2} | True |  | 16:49 | roam |
| 65 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:49 | roam |
| 66 | wait | {"minutes": 0.2} | True |  | 16:49 | roam |
| 67 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:49 | roam |
| 68 | wait | {"minutes": 0.2} | True |  | 16:50 | roam |
| 69 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:50 | roam |
| 70 | wait | {"minutes": 0.2} | True |  | 16:50 | roam |
| 71 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:50 | roam |
| 72 | wait | {"minutes": 0.2} | True |  | 16:50 | roam |
| 73 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:50 | roam |
| 74 | wait | {"minutes": 0.2} | True |  | 16:50 | roam |
| 75 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:50 | roam |
| 76 | wait | {"minutes": 0.2} | True |  | 16:50 | roam |
| 77 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:50 | roam |
| 78 | wait | {"minutes": 0.2} | True |  | 16:51 | roam |
| 79 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:51 | roam |
| 80 | wait | {"minutes": 0.2} | True |  | 16:51 | roam |
| 81 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:51 | roam |
| 82 | wait | {"minutes": 0.2} | True |  | 16:51 | roam |
| 83 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:52 | roam |
| 84 | wait | {"minutes": 0.2} | True |  | 16:52 | roam |
| 85 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:52 | roam |
| 86 | wait | {"minutes": 0.2} | True |  | 16:52 | roam |
| 87 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:52 | roam |
| 88 | wait | {"minutes": 0.2} | True |  | 16:52 | roam |
| 89 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:53 | roam |
| 90 | wait | {"minutes": 0.2} | True |  | 16:53 | roam |
| 91 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 16:55 | roam |
| 92 | wait | {"minutes": 0.2} | True |  | 16:55 | roam |
| 93 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:56 | roam |
| 94 | wait | {"minutes": 0.2} | True |  | 16:56 | roam |
| 95 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:56 | roam |
| 96 | wait | {"minutes": 0.2} | True |  | 16:57 | roam |
| 97 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:57 | roam |
| 98 | wait | {"minutes": 0.2} | True |  | 16:57 | roam |
| 99 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:57 | roam |
| 100 | wait | {"minutes": 0.2} | True |  | 16:57 | roam |
| 101 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:58 | roam |
| 102 | wait | {"minutes": 0.2} | True |  | 16:58 | roam |
| 103 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:58 | roam |
| 104 | wait | {"minutes": 0.2} | True |  | 16:58 | roam |
| 105 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:58 | roam |
| 106 | wait | {"minutes": 0.2} | True |  | 16:58 | roam |
| 107 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:58 | roam |
| 108 | wait | {"minutes": 0.2} | True |  | 16:59 | roam |
| 109 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:59 | roam |
| 110 | wait | {"minutes": 0.2} | True |  | 16:59 | roam |
| 111 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:59 | roam |
| 112 | wait | {"minutes": 0.2} | True |  | 16:59 | roam |
| 113 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:59 | roam |
| 114 | wait | {"minutes": 0.2} | True |  | 16:59 | roam |
| 115 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:59 | roam |
| 116 | wait | {"minutes": 0.2} | True |  | 16:59 | roam |
| 117 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 16:59 | roam |
| 118 | wait | {"minutes": 0.2} | True |  | 17:00 | roam |
| 119 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:00 | roam |
| 120 | wait | {"minutes": 0.2} | True |  | 17:00 | roam |
| 121 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:00 | roam |
| 122 | wait | {"minutes": 0.2} | True |  | 17:00 | roam |
| 123 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:00 | roam |
| 124 | wait | {"minutes": 0.2} | True |  | 17:00 | roam |
| 125 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:01 | roam |
| 126 | wait | {"minutes": 0.2} | True |  | 17:01 | roam |
| 127 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:01 | roam |
| 128 | wait | {"minutes": 0.2} | True |  | 17:01 | roam |
| 129 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:01 | roam |
| 130 | wait | {"minutes": 0.2} | True |  | 17:02 | roam |
| 131 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:02 | roam |
| 132 | wait | {"minutes": 0.2} | True |  | 17:02 | roam |
| 133 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:03 | roam |
| 134 | wait | {"minutes": 0.2} | True |  | 17:03 | roam |
| 135 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:05 | roam |
| 136 | wait | {"minutes": 0.2} | True |  | 17:05 | roam |
| 137 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:09 | roam |
| 138 | wait | {"minutes": 0.2} | True |  | 17:09 | roam |
| 139 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 17:29 | roam |
| 140 | wait | {"minutes": 0.2} | True |  | 17:29 | roam |
| 141 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:01 | roam |
| 142 | wait | {"minutes": 0.2} | True |  | 18:01 | roam |
| 143 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 18:02 | roam |
| 144 | wait | {"minutes": 0.2} | True |  | 18:02 | roam |
| 145 | go_to | {"target": "gull:5", "gait": "jog", "timeout_s": 300} | True |  | 18:12 | roam |
| 146 | wait | {"minutes": 0.2} | True |  | 18:12 | roam |
| 147 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:24 | roam |
| 148 | wait | {"minutes": 0.2} | True |  | 18:25 | roam |
| 149 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:25 | roam |
| 150 | wait | {"minutes": 0.2} | True |  | 18:25 | roam |
| 151 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:25 | roam |
| 152 | wait | {"minutes": 0.2} | True |  | 18:25 | roam |
| 153 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:25 | roam |
| 154 | wait | {"minutes": 0.2} | True |  | 18:25 | roam |
| 155 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:25 | roam |
| 156 | wait | {"minutes": 0.2} | True |  | 18:26 | roam |
| 157 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:26 | roam |
| 158 | wait | {"minutes": 0.2} | True |  | 18:26 | roam |
| 159 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:26 | roam |
| 160 | wait | {"minutes": 0.2} | True |  | 18:26 | roam |
| 161 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:26 | roam |
| 162 | wait | {"minutes": 0.2} | True |  | 18:26 | roam |
| 163 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:26 | roam |
| 164 | wait | {"minutes": 0.2} | True |  | 18:27 | roam |
| 165 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:27 | roam |
| 166 | wait | {"minutes": 0.2} | True |  | 18:27 | roam |
| 167 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:27 | roam |
| 168 | wait | {"minutes": 0.2} | True |  | 18:27 | roam |
| 169 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:27 | roam |
| 170 | wait | {"minutes": 0.2} | True |  | 18:27 | roam |
| 171 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:27 | roam |
| 172 | wait | {"minutes": 0.2} | True |  | 18:28 | roam |
| 173 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:28 | roam |
| 174 | wait | {"minutes": 0.2} | True |  | 18:28 | roam |
| 175 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:28 | roam |
| 176 | wait | {"minutes": 0.2} | True |  | 18:28 | roam |
| 177 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:28 | roam |
| 178 | wait | {"minutes": 0.2} | True |  | 18:28 | roam |
| 179 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:28 | roam |
| 180 | wait | {"minutes": 0.2} | True |  | 18:29 | roam |
| 181 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:29 | roam |
| 182 | wait | {"minutes": 0.2} | True |  | 18:29 | roam |
| 183 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:29 | roam |
| 184 | wait | {"minutes": 0.2} | True |  | 18:29 | roam |
| 185 | go_to | {"target": "gull:4", "gait": "jog", "timeout_s": 300} | True |  | 18:30 | home |
| 186 | wait | {"minutes": 0.2} | True |  | 18:30 | home |
| 187 | go_to | {"target": "find:lookout", "gait": "sprint", "timeout_s": 40 | True |  | 19:00 | home |
| 188 | wait | {"seconds": 2} | True |  | 19:01 | home |
| 189 | wait | {"minutes": 60, "skip": true} | True |  | 20:01 | home |
| 190 | wait | {"minutes": 58.17000000000007, "skip": true} | True |  | 21:00 | home |
| 191 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:18 | home |
| 192 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:19 | home |
| 193 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:19 | home |
| 194 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:19 | home |
| 195 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:19 | home |
| 196 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:20 | home |
| 197 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:20 | home |
| 198 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:20 | home |
| 199 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:20 | home |
| 200 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:21 | home |
| 201 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:21 | home |
| 202 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:21 | home |
| 203 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:21 | home |
| 204 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:22 | home |
| 205 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:22 | home |
| 206 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:22 | home |
| 207 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:23 | home |
| 208 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:23 | home |
| 209 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:23 | home |
| 210 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:23 | home |
| 211 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:24 | home |
| 212 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:24 | home |
| 213 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:24 | home |
| 214 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:24 | home |
| 215 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:25 | home |
| 216 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:25 | home |
| 217 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:25 | home |
| 218 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:25 | home |
| 219 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:26 | home |
| 220 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:26 | home |
| 221 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:26 | home |
| 222 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:27 | home |
| 223 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:27 | home |
| 224 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:27 | home |
| 225 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:27 | home |
| 226 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:28 | home |
| 227 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:28 | home |
| 228 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:28 | home |
| 229 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:28 | home |
| 230 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:29 | home |
| 231 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:29 | home |
| 232 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:29 | home |
| 233 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:29 | home |
| 234 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:30 | home |
| 235 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:30 | home |
| 236 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:30 | home |
| 237 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:31 | home |
| 238 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:31 | home |
| 239 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:31 | home |
| 240 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:31 | home |
| 241 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:32 | home |
| 242 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:32 | home |
| 243 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:32 | home |
| 244 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:32 | home |
| 245 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:33 | home |
| 246 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:33 | home |
| 247 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:33 | home |
| 248 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:33 | home |
| 249 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:34 | home |
| 250 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:34 | home |
| 251 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:34 | home |
| 252 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:35 | home |
| 253 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:35 | home |
| 254 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:35 | home |
| 255 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:35 | home |
| 256 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:36 | home |
| 257 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:36 | home |
| 258 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:36 | home |
| 259 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:36 | home |
| 260 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:37 | home |
| 261 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:37 | home |
| 262 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:37 | home |
| 263 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:37 | home |
| 264 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:38 | home |
| 265 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:38 | home |
| 266 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:38 | home |
| 267 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:39 | home |
| 268 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:39 | home |
| 269 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:39 | home |
| 270 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:39 | home |
| 271 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:40 | home |
| 272 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:40 | home |
| 273 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:40 | home |
| 274 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:40 | home |
| 275 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:41 | home |
| 276 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:41 | home |
| 277 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:41 | home |
| 278 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:41 | home |
| 279 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:42 | home |
| 280 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:42 | home |
| 281 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:42 | home |
| 282 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:43 | home |
| 283 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:43 | home |
| 284 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:43 | home |
| 285 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:43 | home |
| 286 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:44 | home |
| 287 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:44 | home |
| 288 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:44 | home |
| 289 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:44 | home |
| 290 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:45 | home |
| 291 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:45 | home |
| 292 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:45 | home |
| 293 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:45 | home |
| 294 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:46 | home |
| 295 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:46 | home |
| 296 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:46 | home |
| 297 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:47 | home |
| 298 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:47 | home |
| 299 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:47 | home |
| 300 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:47 | home |
| 301 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:48 | home |
| 302 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:48 | home |
| 303 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:48 | home |
| 304 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:48 | home |
| 305 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:49 | home |
| 306 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:49 | home |
| 307 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:49 | home |
| 308 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:49 | home |
| 309 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:50 | home |
| 310 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:50 | home |
| 311 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:50 | home |
| 312 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:51 | home |
| 313 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:51 | home |
| 314 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:51 | home |
| 315 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:51 | home |
| 316 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:52 | home |
| 317 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:52 | home |
| 318 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:52 | home |
| 319 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:52 | home |
| 320 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:53 | home |
| 321 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:53 | home |
| 322 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:53 | home |
| 323 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:53 | home |
| 324 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:54 | home |
| 325 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:54 | home |
| 326 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:54 | home |
| 327 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:55 | home |
| 328 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:55 | home |
| 329 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:55 | home |
| 330 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:55 | home |
| 331 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:56 | home |
| 332 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:56 | home |
| 333 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:56 | home |
| 334 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:56 | home |
| 335 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:57 | home |
| 336 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:57 | home |
| 337 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:57 | home |
| 338 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:57 | home |
| 339 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:58 | home |
| 340 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:58 | home |
| 341 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:58 | home |
| 342 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:59 | home |
| 343 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:59 | home |
| 344 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:59 | home |
| 345 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 23:59 | home |
| 346 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:00 | home |
| 347 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:00 | home |
| 348 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:00 | home |
| 349 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:00 | home |
| 350 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:01 | home |
| 351 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:01 | home |
| 352 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:01 | home |
| 353 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:01 | home |
| 354 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:02 | home |
| 355 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:02 | home |
| 356 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:02 | home |
| 357 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:03 | home |
| 358 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:03 | home |
| 359 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:03 | home |
| 360 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:03 | home |
| 361 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:04 | home |
| 362 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:04 | home |
| 363 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:04 | home |
| 364 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:04 | home |
| 365 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:05 | home |
| 366 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:05 | home |
| 367 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:05 | home |
| 368 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:05 | home |
| 369 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:06 | home |
| 370 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:06 | home |
| 371 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:06 | home |
| 372 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:07 | home |
| 373 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:07 | home |
| 374 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:07 | home |
| 375 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:07 | home |
| 376 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:08 | home |
| 377 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:08 | home |
| 378 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:08 | home |
| 379 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:08 | home |
| 380 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:09 | home |
| 381 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:09 | home |
| 382 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:09 | home |
| 383 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:09 | home |
| 384 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:10 | home |
| 385 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:10 | home |
| 386 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:10 | home |
| 387 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:11 | home |
| 388 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:11 | home |
| 389 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:11 | home |
| 390 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:11 | home |
| 391 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:12 | home |
| 392 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:12 | home |
| 393 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:12 | home |
| 394 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:12 | home |
| 395 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:13 | home |
| 396 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:13 | home |
| 397 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:13 | home |
| 398 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:13 | home |
| 399 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:14 | home |
| 400 | go_to | {"target": "beat:bed", "gait": "jog", "timeout_s": 400} | True |  | 00:14 | home |
