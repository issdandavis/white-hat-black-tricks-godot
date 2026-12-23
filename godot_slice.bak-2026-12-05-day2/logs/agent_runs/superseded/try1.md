# Agent run: FIRST DAY (play_day1.py)

- When: 2026-12-05 15:22 PT
- Seed: 1 · result: **not finished**
- Steps (bridge actions): 401 · errors returned: 33
- Game time: day 2 09:12 · sim time 98.4 s · wall time 45.2 s
- Ending state: step `class`, finds [], credits 0, license TRAINEE, money $20, area Harbor State · Computer Lab (Annex B)
- Mission steps passed: unpack → phone → bus → tour → class
- Actions used: choose ×2, go_to ×199, interact ×40, reset ×1, wait ×159
- Step log (JSONL, one line per step): `logs/agent_runs/try1.jsonl`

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
| 17 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 18 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 19 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 20 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 21 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 22 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 23 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 24 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 25 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 26 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 27 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 28 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 29 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 30 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 31 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 32 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 33 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 34 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 35 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 36 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 37 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 38 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 39 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 40 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 41 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 42 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 43 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 44 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 45 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 46 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 47 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 48 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 49 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 50 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 51 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 52 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 53 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 54 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 55 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 56 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 57 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 58 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 59 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 60 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 61 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 62 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 63 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 64 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 65 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 66 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 67 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 68 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 69 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 70 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 71 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 72 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 73 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 74 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 75 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 76 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 77 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 78 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 79 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 80 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 81 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 82 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 83 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 84 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 85 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 86 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 87 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 88 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 89 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 90 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 91 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 92 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 93 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 94 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 95 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 96 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 97 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 98 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 99 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 100 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 101 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 102 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 103 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 104 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 105 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 106 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 107 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 108 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 109 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 110 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 111 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 112 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 113 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 114 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 115 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 116 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 117 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 118 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 119 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 120 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 121 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 122 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 123 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 124 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 125 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 126 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 127 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 128 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 129 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 130 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 131 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 132 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 133 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 134 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 135 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 136 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 137 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 138 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 139 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 140 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 141 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 142 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 143 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 144 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 145 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 146 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 147 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 148 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 149 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 150 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 151 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 152 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 153 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 154 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 155 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 156 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 157 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 158 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 159 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 160 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 161 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 162 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 163 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 164 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 165 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 166 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 167 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 168 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 169 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 170 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 171 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 172 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 173 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 174 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 175 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 176 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 177 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 178 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 179 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 180 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 181 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 182 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 183 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 184 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 185 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 186 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 187 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 188 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 189 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 190 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 191 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 192 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 193 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 194 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 195 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 196 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 197 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 198 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 199 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 200 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 201 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 202 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 203 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 204 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 205 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 206 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 207 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 208 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 209 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 210 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 211 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 212 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 213 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 214 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 215 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 216 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 217 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 218 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 219 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 220 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 221 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 222 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 223 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 224 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 225 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 226 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 227 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 228 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 229 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 230 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 231 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 232 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 233 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 234 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 235 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 236 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 237 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 238 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 239 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 240 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 241 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 242 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 243 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 244 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 245 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 246 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 247 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 248 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 249 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 250 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 251 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 252 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 253 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 254 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 255 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 256 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 257 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 258 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 259 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 260 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 261 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 262 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 263 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 264 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 265 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 266 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 267 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 268 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 269 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 270 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 271 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 272 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 273 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 274 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 275 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 276 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 277 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 278 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 279 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 280 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 281 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 282 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 283 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 284 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 285 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 286 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 287 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 288 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 289 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 290 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 291 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 292 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 293 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 294 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 295 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 296 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 297 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 298 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 299 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 300 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 301 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 302 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 303 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 304 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 305 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 306 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 307 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 308 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 309 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 310 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 311 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 312 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 313 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 314 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 315 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 316 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 317 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 318 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 319 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 320 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 321 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 322 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 323 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 324 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 325 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 326 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 327 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 328 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 329 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 330 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 331 | wait | {"minutes": 0.3} | True |  | 07:30 | tour |
| 332 | go_to | {"target": "ione", "gait": "jog"} | True |  | 07:30 | tour |
| 333 | wait | {"minutes": 0.3} | True |  | 08:15 | class |
| 334 | go_to | {"target": "beat:academy:enter:lab", "gait": "jog", "timeout | True |  | 09:09 | class |
| 335 | interact | {"id": "beat:academy:enter:lab"} | True |  | 09:09 | class |
| 336 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 337 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 338 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 339 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 340 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 341 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 342 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 343 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 344 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 345 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 346 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 347 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 348 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 349 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 350 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 351 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 352 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 353 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 354 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 355 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 356 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 357 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 358 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 359 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 360 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 361 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 362 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 363 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 364 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 365 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 366 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 367 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 368 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 369 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 370 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 371 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 372 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 373 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 374 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 375 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 376 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 377 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 378 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 379 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 380 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 381 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 382 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 383 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 384 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 385 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 386 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 387 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 388 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 389 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 390 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 391 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 392 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 393 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 394 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 395 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 396 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 397 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 398 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 399 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
| 400 | go_to | {"target": "beat:academy:seat", "gait": "jog", "timeout_s":  | True |  | 09:12 | class |
| 401 | interact | {"id": "beat:academy:seat"} | False | not_in_focus | 09:12 | class |
