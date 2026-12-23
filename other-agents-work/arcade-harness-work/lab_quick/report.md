# Arcade Lab tuning report: PARRY PULSE (`parry_pulse`)

- **run_id:** `parry_pulse-s7-4e085bc9` · **verdict:** **FAIL (P0/P1)** (exit 1) · harness `0.1.0`
- **sim:** `{"cabinet": "parry_pulse", "kind": "bridge", "port": 18900, "launch": ["/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64", "--headless", "--path", "/workspace/arcade-harness-work/arcade_lab_snapshot", "--", "--arcade-bridge", "--port", "{port}"]}` · **seed:** 7 · **episodes/bot:** 40 · **sweep episodes/point:** 0
- **tuning overrides:** `{}` (everything else = cabinet defaults = today's game numbers)
- **reproduce:** `arcade-test run --bridge-port 18900 --bridge-launch '/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path /workspace/arcade-harness-work/arcade_lab_snapshot -- --arcade-bridge --port {port}' --sim-timeout 30 --cabinet-dir /workspace/arcade-harness-work/arcade_lab_snapshot/cabinets/parry_pulse --episodes 40 --no-sweeps --no-capture --jobs 4 --out /workspace/arcade-harness-work/lab_quick`

## Promotion gates (spec 3.7)

| Gate | Name | Status |
|---|---|---|
| P0 | Contract | pass |
| P1 | Skill ladder | fail |
| P2 | Robustness | pass |
| P3 | Readability | warn |
| P4 | Human check | pending |
| P5 | Port pack | blocked |

## Findings (prioritized P0 -> P5, fail -> warn -> info)

- **[P0 INFO]** Only 240 ladder episodes ran (spec P0 bar: 0 errors in 500) *Fix:* Re-run with more --episodes before promotion.
- **[P1 FAIL]** HUMAN-ISH win rate 82% is outside 50%-80% — The cabinet is too easy for the HUMAN-ISH tier at this tuning. *Fix:* Narrow the window / shorten tells.
- **[P3 WARN]** Vision rubric not run *Fix:* Run with capture enabled (default) or arcade-test rubric.
- **[P4 INFO]** Human check pending — Issac (or a named reviewer) plays 5 minutes and records Fun yes/no in human.md. *Fix:* Write 'Fun: yes' or 'Fun: no' plus a note to reports/<cabinet>/<run_id>/human.md.
- **[P5 INFO]** Port pack not exported: P0-P3 must pass first

## Bot ladder (action model, headless, seeded)

| Bot | Model | Win rate | 95% CI | P1 target | Mean score | Best | Survival | Top fail reasons |
|---|---|---|---|---|---|---|---|---|
| ORACLE | zero latency, perfect | 100.0% | 91%-100% | 99%-100% | 7700.68 | 8977 | 100% | whiff 3 |
| PRO | reaction ~N(160, 25) ms | 100.0% | 91%-100% | 85%-100% | 6212.68 | 7769 | 100% | whiff 24, hit 5 |
| HUMAN-ISH | reaction ~N(230, 40) ms, 3% lapses | 82.5% | 68%-91% | 50%-80% | 4756.12 | 6364 | 95% | hit 60, whiff 30 |
| NAIVE | reacts after a fixed 400 ms, ignores what kind of tell it is | 0.0% | 0%-9% | 0%-25% | 1340.0 | 3420 | 45% | hit 120, whiff 11 |
| RANDOM | random presses of random inputs | 0.0% | 0%-9% | 0%-5% | 81.62 | 415 | 17% | whiff 138, hit 120 |
| SPAMMER | mashes every input at 10 Hz | 0.0% | 0%-9% | 0%-5% | 741.9 | 2410 | 35% | whiff 875, hit 120 |

Separation curve (win rate):

```
ORACLE     #################### 100.0%
PRO        #################### 100.0%
HUMAN-ISH  ################....  82.5%
NAIVE      ....................   0.0%
RANDOM     ....................   0.0%
SPAMMER    ....................   0.0%
```

![separation](separation.png)

## Vision rubric (paused frames, spec 3.5)

Not run.

## P5 port pack: blocked


*Vision scores are advisory. A 2D cabinet result is a starting point, not a proof: the 3D game confirms it.*
