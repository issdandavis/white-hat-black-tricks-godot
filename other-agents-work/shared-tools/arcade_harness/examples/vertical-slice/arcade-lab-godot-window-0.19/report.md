# Arcade Lab tuning report: PARRY PULSE (`parry_pulse`)

- **run_id:** `arcade-lab-godot-s7-window019` · **verdict:** **PASS** (exit 0) · harness `0.1.0`
- **sim:** `{"cabinet": "parry_pulse", "kind": "bridge", "port": 18900, "launch": ["/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64", "--headless", "--path", "/workspace/arcade-harness-work/arcade_lab_snapshot", "--", "--arcade-bridge", "--port", "{port}"]}` · **seed:** 7 · **episodes/bot:** 500 · **sweep episodes/point:** 60
- **tuning overrides:** `{"parry_window_s": 0.19}` (everything else = cabinet defaults = today's game numbers)
- **reproduce:** `arcade-test run --bridge-port 18900 --bridge-launch '/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path /workspace/arcade-harness-work/arcade_lab_snapshot -- --arcade-bridge --port {port}' --capture-bridge-port 18950 --capture-bridge-launch 'xvfb-run -a -s '"'"'-screen 0 1280x720x24'"'"' /workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 --rendering-driver opengl3 --path /workspace/arcade-harness-work/arcade_lab_snapshot -- --arcade-bridge --port {port}' --sim-timeout 60 --cabinet-dir /workspace/arcade-harness-work/arcade_lab_snapshot/cabinets/parry_pulse --episodes 500 --sweep-episodes 60 --jobs 4 --tuning parry_window_s=0.19 --run-id arcade-lab-godot-s7-window019 --force --out examples/vertical-slice/arcade-lab-godot-window-0.19`

## Promotion gates (spec 3.7)

| Gate | Name | Status |
|---|---|---|
| P0 | Contract | pass |
| P1 | Skill ladder | pass |
| P2 | Robustness | pass |
| P3 | Readability | pass |
| P4 | Human check | pending |
| P5 | Port pack | candidate (blocked on P4 human check) |

## Findings (prioritized P0 -> P5, fail -> warn -> info)

- **[P2 INFO]** dodge_cooldown_s barely matters to HUMAN-ISH over 0.3..0.9 — Win rate spans only 0.0 points (62%..62%) across the sweep. *Fix:* Either the mechanic is not exercised by this tier, or the number is safe to tune for feel.
- **[P2 INFO]** input_buffer_s barely matters to HUMAN-ISH over 0.0..0.3 — Win rate spans only 0.0 points (62%..62%) across the sweep. *Fix:* Either the mechanic is not exercised by this tier, or the number is safe to tune for feel.
- **[P3 INFO]** Tell contrast passes with a thin margin (3.96:1 vs floor 3.0:1) — Worst case is under protan/deutan simulation. *Fix:* Brighten the tell colour or darken what is behind it.
- **[P4 INFO]** Human check pending — Issac (or a named reviewer) plays 5 minutes and records Fun yes/no in human.md. *Fix:* Write 'Fun: yes' or 'Fun: no' plus a note to reports/<cabinet>/<run_id>/human.md.
- **[P5 INFO]** Port pack candidate (blocked on P4 human check): tuning/parry_pulse.json (6 keys) — Gamer Grok applies it only via data/tuning/<mechanic>.json + TuningDB, then re-runs the regression suite.

## Bot ladder (action model, headless, seeded)

| Bot | Model | Win rate | 95% CI | P1 target | Mean score | Best | Survival | Top fail reasons |
|---|---|---|---|---|---|---|---|---|
| ORACLE | zero latency, perfect | 100.0% | 99%-100% | 99%-100% | 7624.76 | 9315 | 100% | whiff 65 |
| PRO | reaction ~N(160, 25) ms | 100.0% | 99%-100% | 85%-100% | 6570.0 | 8462 | 100% | whiff 448, hit 84 |
| HUMAN-ISH | reaction ~N(230, 40) ms, 3% lapses | 67.4% | 63%-71% | 50%-80% | 4432.19 | 7524 | 90% | hit 924, whiff 503 |
| NAIVE | reacts after a fixed 400 ms, ignores what kind of tell it is | 0.4% | 0%-1% | 0%-25% | 1224.22 | 4760 | 42% | hit 1498, whiff 154 |
| RANDOM | random presses of random inputs | 0.0% | 0%-1% | 0%-5% | 79.26 | 658 | 17% | whiff 1720, hit 1500 |
| SPAMMER | mashes every input at 10 Hz | 0.0% | 0%-1% | 0%-5% | 644.45 | 3145 | 34% | whiff 10952, hit 1500 |

Separation curve (win rate):

```
ORACLE     #################### 100.0%
PRO        #################### 100.0%
HUMAN-ISH  #############.......  67.4%
NAIVE      ....................   0.4%
RANDOM     ....................   0.0%
SPAMMER    ....................   0.0%
```

![separation](separation.png)

## Sensitivity sweeps (P2, 7 points each)

- **parry_window_s** (HUMAN-ISH): 0.13: 15% · 0.16: 38% · 0.19: 62% · 0.22: 85% · 0.25: 93% · 0.28: 98% · 0.31: 98%
- **tell_s** (HUMAN-ISH): 0.31: 87% · 0.37: 82% · 0.43: 72% · 0.49: 63% · 0.55: 43% · 0.61: 35% · 0.67: 27%
- **input_buffer_s** (HUMAN-ISH): 0.0: 62% · 0.05: 62% · 0.1: 62% · 0.15: 62% · 0.2: 62% · 0.25: 62% · 0.3: 62%
- **dodge_cooldown_s** (HUMAN-ISH): 0.3: 62% · 0.4: 62% · 0.5: 62% · 0.6: 62% · 0.7: 62% · 0.8: 62% · 0.9: 62%
- **hold_heavy_s** (HUMAN-ISH): 0.25: 62% · 0.3: 62% · 0.35: 62% · 0.4: 62% · 0.45: 65% · 0.5: 65% · 0.55: 65%

![sweeps](sweeps.png)

## Vision rubric (paused frames, spec 3.5)

Backend: `offline` (pixel metrics only) · 5/5 pass · gate PASS (needs >= 4/5 and V4)

| # | Check | Pass | Metric | Model |
|---|---|---|---|---|
| V1 | Tell readability | yes | 10/10 strips detected within +/-2 frames (need 8). | - |
| V2 | HUD legibility | yes | x1.0: glyph 10px (min 8), contrast 17.53:1; x0.5: glyph 5px (min 5), contrast 9.42:1 | - |
| V3 | Juice / hit-stop | yes | impact energy A=7.432 B=None ratio=None hit-stop ok=True | - |
| V4 | Colour and contrast (CVD) | yes | worst contrast 3.96:1 (floor 3.0:1) | - |
| V5 | Clutter | yes | max distractors 1 (cap 3) | - |

![contact sheet](contact_sheet.png)

## P5 port pack: candidate (blocked on P4 human check)

| key | value | default | bot | confidence | why |
|---|---|---|---|---|---|
| parry_window_s | 0.19 | 0.22 | HUMAN-ISH | high | HUMAN-ISH 67% at this run's tuning is inside the band; keep it |
| tell_min_s | 0.467 | 0.467 | HUMAN-ISH | high | HUMAN-ISH 67% at this run's tuning is inside the band; keep it |
| tell_max_s | 0.6 | 0.6 | HUMAN-ISH | high | HUMAN-ISH 67% at this run's tuning is inside the band; keep it |
| input_buffer_s | 0.15 | 0.15 | HUMAN-ISH | high | win-rate neutral for HUMAN-ISH over the sweep; keep today's value (tune it for feel) |
| dodge_cooldown_s | 0.6 | 0.6 | HUMAN-ISH | high | win-rate neutral for HUMAN-ISH over the sweep; keep today's value (tune it for feel) |
| hold_heavy_s | 0.4 | 0.4 | HUMAN-ISH | high | HUMAN-ISH 67% at this run's tuning is inside the band; keep it |

*Vision scores are advisory. A 2D cabinet result is a starting point, not a proof: the 3D game confirms it.*
