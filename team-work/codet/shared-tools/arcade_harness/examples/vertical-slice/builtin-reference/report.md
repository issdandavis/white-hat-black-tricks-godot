# Arcade Lab tuning report: Parry Pulse (reference sim) (`parry_pulse_ref`)

- **run_id:** `parry_pulse_ref-vslice-dec9` · **verdict:** **PASS** (exit 0) · harness `0.1.0`
- **sim:** `{"cabinet": "parry_pulse_ref", "kind": "builtin"}` · **seed:** 7 · **episodes/bot:** 500 · **sweep episodes/point:** 100
- **tuning overrides:** `{}` (everything else = cabinet defaults = today's game numbers)
- **reproduce:** `arcade-test run --seed 7 --episodes 500 --sweep-episodes 100 --jobs 3 --run-id parry_pulse_ref-vslice-dec9 --out examples/vertical-slice/builtin-reference`

## Promotion gates (spec 3.7)

| Gate | Name | Status |
|---|---|---|
| P0 | Contract | pass |
| P1 | Skill ladder | pass |
| P2 | Robustness | warn |
| P3 | Readability | pass |
| P4 | Human check | pending |
| P5 | Port pack | candidate (blocked on P4 human check) |

## Findings (prioritized P0 -> P5, fail -> warn -> info)

- **[P2 WARN]** Exploit score: SPAMMER's best run (2270) beats HUMAN-ISH's mean score (1872.84) — Score boards could be farmed by mashing. *Fix:* Weight score by clears, or cap score from blind inputs.
- **[P2 INFO]** dodge_cooldown_s barely matters to HUMAN-ISH over 0.3..0.9 — Win rate spans only 0.0 points (74%..74%) across the sweep. *Fix:* Either the mechanic is not exercised by this tier, or the number is safe to tune for feel.
- **[P2 INFO]** hold_heavy_s barely matters to HUMAN-ISH over 0.25..0.55 — Win rate spans only 1.0 points (73%..74%) across the sweep. *Fix:* Either the mechanic is not exercised by this tier, or the number is safe to tune for feel.
- **[P2 INFO]** HUMAN-ISH loses most to 'hit:heavy' (40% of hits) — Fail-reason histogram: hit:heavy 318, hit:strike 307, hit:ring 165, whiff 137 *Fix:* If that pulse type is rare in the mix, it is over-punishing.
- **[P3 INFO]** Tell contrast passes with a thin margin (3.77:1 vs floor 3.0:1) — Worst case is under protan/deutan simulation. *Fix:* Brighten the tell colour or darken what is behind it.
- **[P4 INFO]** Human check pending — Issac (or a named reviewer) plays 5 minutes and records Fun yes/no in human.md. *Fix:* Write 'Fun: yes' or 'Fun: no' plus a note to reports/<cabinet>/<run_id>/human.md.
- **[P5 INFO]** Port pack candidate (blocked on P4 human check): tuning/parry_timing.json (6 keys) — Gamer Grok applies it only via data/tuning/<mechanic>.json + TuningDB, then re-runs the regression suite.

## Bot ladder (action model, headless, seeded)

| Bot | Model | Win rate | 95% CI | P1 target | Mean score | Best | Survival | Top fail reasons |
|---|---|---|---|---|---|---|---|---|
| ORACLE | zero latency, perfect | 100.0% | 99%-100% | 99%-100% | 2620.46 | 2930 | 100% | - |
| PRO | reaction ~N(160, 25) ms | 99.8% | 99%-100% | 85%-100% | 2306.22 | 2670 | 100% | hit:heavy 97, hit:strike 30, hit:ring 18 |
| HUMAN-ISH | reaction ~N(230, 40) ms, 3% lapses | 75.0% | 71%-79% | 50%-80% | 1872.84 | 2730 | 93% | hit:heavy 318, hit:strike 307, hit:ring 165 |
| NAIVE | reacts after a fixed 400 ms, ignores what kind of tell it is | 0.0% | 0%-1% | 0%-25% | 368.0 | 1550 | 37% | whiff 990, hit:ring 990, hit:heavy 510 |
| RANDOM | random presses of random inputs | 0.0% | 0%-1% | 0%-5% | 116.16 | 860 | 23% | whiff 1885, locked_press 709, hit:strike 706 |
| SPAMMER | mashes every input at 10 Hz | 1.6% | 1%-3% | 0%-5% | 539.1 | 2270 | 45% | locked_press 41716, whiff 10540, hit:ring 653 |

Separation curve (win rate):

```
ORACLE     #################### 100.0%
PRO        ####################  99.8%
HUMAN-ISH  ###############.....  75.0%
NAIVE      ....................   0.0%
RANDOM     ....................   0.0%
SPAMMER    ....................   1.6%
```

![separation](separation.png)

## Sensitivity sweeps (P2, 7 points each)

- **parry_window_s** (HUMAN-ISH): 0.13: 47% · 0.16: 61% · 0.19: 65% · 0.22: 74% · 0.25: 81% · 0.28: 86% · 0.31: 91%
- **tell_s** (HUMAN-ISH): 0.31: 87% · 0.37: 84% · 0.43: 80% · 0.49: 72% · 0.55: 65% · 0.61: 60% · 0.67: 55%
- **input_buffer_s** (HUMAN-ISH): 0.0: 71% · 0.05: 72% · 0.1: 74% · 0.15: 74% · 0.2: 74% · 0.25: 74% · 0.3: 74%
- **dodge_cooldown_s** (HUMAN-ISH): 0.3: 74% · 0.4: 74% · 0.5: 74% · 0.6: 74% · 0.7: 74% · 0.8: 74% · 0.9: 74%
- **hold_heavy_s** (HUMAN-ISH): 0.25: 74% · 0.3: 74% · 0.35: 74% · 0.4: 74% · 0.45: 74% · 0.5: 74% · 0.55: 73%

![sweeps](sweeps.png)

## Vision rubric (paused frames, spec 3.5)

Backend: `offline` (pixel metrics only) · 5/5 pass · gate PASS (needs >= 4/5 and V4)

| # | Check | Pass | Metric | Model |
|---|---|---|---|---|
| V1 | Tell readability | yes | 10/10 strips detected within +/-2 frames (need 8). | - |
| V2 | HUD legibility | yes | x1.0: glyph 13px (min 8), contrast 17.7:1; x0.5: glyph 6px (min 5), contrast 8.59:1 | - |
| V3 | Juice / hit-stop | yes | impact energy A=4.1998 B=0.3347 ratio=12.548 hit-stop ok=True | - |
| V4 | Colour and contrast (CVD) | yes | worst contrast 3.77:1 (floor 3.0:1) | - |
| V5 | Clutter | yes | max distractors 2 (cap 3) | - |

![contact sheet](contact_sheet.png)

## P5 port pack: candidate (blocked on P4 human check)

| key | value | default | bot | confidence | why |
|---|---|---|---|---|---|
| parry_window_s | 0.22 | 0.22 | HUMAN-ISH | high | HUMAN-ISH 75% at the default is inside the band; keep today's value |
| tell_s_min | 0.467 | 0.467 | HUMAN-ISH | high | HUMAN-ISH 75% at the default is inside the band; keep today's value |
| tell_s_max | 0.6 | 0.6 | HUMAN-ISH | high | HUMAN-ISH 75% at the default is inside the band; keep today's value |
| input_buffer_s | 0.15 | 0.15 | HUMAN-ISH | high | HUMAN-ISH 75% at the default is inside the band; keep today's value |
| dodge_cooldown_s | 0.6 | 0.6 | HUMAN-ISH | high | win-rate neutral for HUMAN-ISH over the sweep; keep today's value (tune it for feel) |
| hold_heavy_s | 0.4 | 0.4 | HUMAN-ISH | high | win-rate neutral for HUMAN-ISH over the sweep; keep today's value (tune it for feel) |

*Vision scores are advisory. A 2D cabinet result is a starting point, not a proof: the 3D game confirms it.*
