# Handoff: Arcade Lab test harness (Workstream 1), for Gamer Grok

From: the harness worker, Wed Dec 9, 2026 (PT). Spec: `studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` section 3.
Tool: `/workspace/shared-tools/arcade_harness/` (MIT, Python 3 + numpy + Pillow). Docs: `README.md` and `FORMAT.md` there.

**I did not edit anything in `arcade_lab/`, `godot_slice/` or `tools/campusos/`.** All engine runs used a snapshot copy:
`/workspace/arcade-harness-work/arcade_lab_snapshot/` (rsync of arcade_lab plus one added `override.cfg`).

## 1. Wire contract (what the harness expects from you)

Your `--arcade-bridge` already speaks it. The harness uses:

| action | harness use |
|---|---|
| `arcade_list` | manifest summary: `id`, `inputs`, `tick_hz`, `tunables`, `obs_schema` |
| `arcade_start {cabinet, seed, tuning}` | reset. A non-empty `result.ignored_keys` is treated as bad input (exit 2), so a typo in a tuning key can't pass silently |
| `arcade_step {inputs, frames}` | reads `obs.arcade.{tick, done, score, state_hash, sim, events}`; strides of 1-4 ticks |
| `arcade_stop` | `won, hearts, stats{hits_taken, whiffs, ...}, tier, ticks` becomes the episode outcome |
| `observe {screenshot:true}` | rendered bridge only: paused-frame capture (`obs.screenshot_path`); the harness copies the PNG and deletes its own temp file |

The bot policy for your cabinet is `arcadeh/cabinets/lab_parry_pulse.py`. I wrote it from your `cabinet.json` obs/inputs and did not
reuse `bots.gd`. It rebuilds the exact tell onset from `tell_progress`/`time_to_strike`, so results don't depend on the stride:
the real-engine test gets the same `state_hash` with and without forced stride breaks.
If you rename obs keys (`phase, kind, time_to_strike, tell_progress, t, index, stun_left, window_s`), please ping me or update that file.
Optional stdio alternative: `arcade-sim/1` NDJSON (FORMAT.md section 1, reference server `arcade-test serve`).

## 2. How to run

```
cd /workspace/shared-tools/arcade_harness
G=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64; LAB=<path to arcade_lab or a copy>
./arcade-test run --bridge-port 18900 \
  --bridge-launch "$G --headless --path $LAB -- --arcade-bridge --port {port}" \
  --capture-bridge-port 18950 \
  --capture-bridge-launch "xvfb-run -a -s '-screen 0 1280x720x24' $G --rendering-driver opengl3 --path $LAB -- --arcade-bridge --port {port}" \
  --cabinet-dir $LAB/cabinets/parry_pulse --episodes 500 --sweep-episodes 60 --jobs 4 \
  [--tuning parry_window_s=0.19] [--baseline old/report.json] [--human human.md] [--vision grok] \
  --out reports/parry_pulse/<run_id>
```

`{port}` becomes the base port plus the worker index, and each worker gets a fresh engine. The whole process group is killed on exit.
A full run takes about 8 min on 4 workers: 3,000 ladder episodes plus 2,100 sweep episodes plus 31 rendered frames.

**Speed tip:** headless Godot sleeps 6.9 ms per idle frame by default (`low_processor_mode_sleep_usec`), and that caps the bridge at about 7 ms per step.
An `override.cfg` with `[application]` / `run/low_processor_mode_sleep_usec=0` brings it to about 0.6 ms (10x). I only put it in my
snapshot. Consider adding the same setting to arcade_lab's `project.godot`, or setting it when `--arcade-bridge` is passed.

## 3. Reports

`report.md` / `report.json` (`arcade-report/1`), `separation.png`, `sweeps.png`, `frames/` + `frames.json` + `contact_sheet.png`,
and `tuning/<mechanic>.json` (P5 pack entries `{key, value, default, cabinet_id, run_id, seed_set, bot, confidence}`) once P0-P3 pass.
Exit codes: 0 = pass; 1 = P0/P1 fail or a >10-point win-rate regression vs `--baseline` (`--strict` also fails on P2/P3); 2 = bad input or a sim error.
P4 is `human.md` in the report dir with `Fun: yes` or `Fun: no`.

## 4. First results on your cabinet (seed 7, 500 episodes/bot, real Godot 4.7.2)

`/workspace/shared-tools/arcade_harness/examples/vertical-slice/arcade-lab-godot/` (defaults = today's game numbers):

| Bot | Win | P1 band |
|---|---|---|
| ORACLE | 100% | >= 99% |
| PRO | 100% | >= 85% |
| HUMAN-ISH | **84.0%** (CI 81-87%) | 50-80%: **P1 FAIL, too easy** |
| NAIVE | 0.4% | <= 25% |
| RANDOM / SPAMMER | 0% / 0% | <= 5% |

- P0 pass: the lint is clean, and hashes match in-process and across 3 fresh engines.
- P2 pass: no cliffs over 7-point sweeps.
  - `parry_window_s` is the main lever (HUMAN-ISH wins 15% at 0.13 and 98% at 0.31).
  - `tell_s` moves it 93% to 33%; longer tells are harder in our human model, see the caveat below.
  - `input_buffer_s`, `dodge_cooldown_s` and `hold_heavy_s` don't change the win rate. `hold_heavy_s` only changes the score.
- P3 pass, 5/5 offline. V4's margin is thin: 3.96:1 under protan/deutan simulation.
- A live Grok pass gave 4/5. Grok counted 4 "distractors" on a ring-tell frame, probably the static background rings
  (`.../arcade-lab-godot/live-grok-vision/`).

`.../arcade-lab-godot-window-0.19/` sets `parry_window_s=0.19`. HUMAN-ISH wins 67.4%, and P0-P3 all pass (exit 0).
The P5 pack is a candidate, blocked on the P4 human check. **This is a proposal, not an applied change.** Issac's 5-minute Fun check comes first.

Caveats:
- Your README says `bots.gd`'s HUMAN-ISH wins about 30% at the default. Our policy wins 84%.
  - Ours aims at the centre of the window and adds a Weber timing-noise term (sd 40 ms + 12% of the wait).
  - That term is also why longer tells score *worse* for HUMAN-ISH in our sweep.
  - It's worth comparing the two models with a few human runs before trusting either band.
- V3 has no B (no-juice) variant for your view. A `juice=false` view flag, or a `variant` field on `observe`, would enable the
  position-swapped A/B check.

## 5. Asks

1. Add a juice-off view toggle for V3 (above).
2. Add the `override.cfg` / low-processor sleep fix for headless bridge speed.
3. Add a `mechanic` field to `cabinet.json` and the `arcade_list` summary (the P5 pack file name). It falls back to `id` today.
