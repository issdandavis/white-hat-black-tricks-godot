# arcade_lab: the Cafe Row cabinet sandbox (Godot 4.7)

Separate Godot 4.7.2 project, **outside `godot_slice/`** (spec `studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md`
3.2). No town, no story: it loads one cabinet. AI agents may write and iterate cabinets here; only Gamer Grok copies a
cabinet into the game (`godot_slice/arcade/approved/<id>/`) after the promotion gate (spec 3.7). Original, PG, our palette
(coral `#FF3D6B`, gold `#FFCC40`). 480x270 viewport, GL Compatibility renderer, 60 physics ticks.

```
arcade_lab/
  project.godot                 480x270, stretch viewport, main scene scenes/lab.tscn
  scripts/arcade_sim.gd         ArcadeSim base: reset(seed, tuning) step(inputs, dt) observe() events() is_done() score() state_hash(); DT = 1/60
  scripts/arcade_session.gd     ArcadeSession: drives one cabinet lock-step (used by the batch runner, both bridges, the game's host)
  scripts/arcade_bridge_ops.gd  the arcade_list / arcade_start / arcade_step / arcade_stop actions (shared with godot_slice)
  scripts/tuning_export.gd      TuningExport.pack(): cabinet tuning -> godot_slice/data/tuning/<mechanic>.json "tuning pack"
  scripts/lab_main.gd           scenes/lab.tscn: play with keys/pad, watch a bot, or run the standalone bridge
  cabinets/parry_pulse/         cabinet #1: cabinet.json, sim.gd, view.tscn + view.gd, tuning.json, README.md, bots.gd (lab only)
  templates/minimal/            a copy-me cabinet with every ArcadeSim method filled in (ignored by Godot)
  tools/run_batch.gd            headless batch runner (no sockets)
  tools/arcade_client.py        stdlib client + demo policy for either bridge
  tools/lint_cabinet.py         static lint (forbidden OS/Time/File/network/load in sim.gd); defence in depth, not a sandbox
  tools/promote.py              Gamer Grok only: lint + copy a cabinet into godot_slice/arcade/approved/ (+ index.json)
  reports/ exports/             run output (git-ignored, rebuildable)
```
The three shared scripts are byte-identical copies of `godot_slice/scripts/arcade/*.gd` (both declare `class_name`s).
`G=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64` below. Run `$G --headless --path arcade_lab --import`
once after adding or renaming a script with a `class_name`. Never pipe Godot into grep/head; send output to a file.

## The cabinet contract (spec 3.3)
`sim.gd` `extends ArcadeSim`, no `class_name`, pure logic: no Node, no `Time.*`/`OS.*`, no files or network, no `load()`.
The sim owns its RNG (`rng`, seeded in `reset`). `step()` always advances one 1/60 s tick. Inputs are a dictionary of
held booleans; the sim finds press edges. `state_hash()` = sha256 of the canonical state (floats snapped to 1e-6) + RNG state.
`tuning.json` = the defaults; for a game-mechanic cabinet they equal today's game values, so a lab run starts from the game.

## Parry Pulse (cabinet #1)
Gold **pulses** close in on your shield ring: press **PARRY** so its window is open when one lands (perfect if the press
is within 0.11 s). Coral **rings** burst out of the core and can only be **DODGE**d (0.28 s i-frames). A parried pulse
staggers the core (0.40 s, 0.80 s after a perfect): tap **ATTACK** for a light counter, or hold it 0.40 s and release for
a heavy one. 24 attacks, 3 hearts, combo up to +100%. Tier = score / par: S >= 1.0, A >= 0.75, B >= 0.5, C >= 0.25.
Rules mirror `DiveMelee`: parry cooldown 0.35, dodge cooldown 0.60 (+0.10 at low Dive Focus), 0.15 s input buffer.
Tunables (all in `tuning.json`): `parry_window_s` 0.22 (+ `_low_s` 0.18, `_high_s` 0.25, picked by `focus_tier`), `perfect_s`,
`parry_cd_s`, `dodge_i_s`, `dodge_cooldown_s`, `dodge_cooldown_low_extra_s`, `input_buffer_s`, `hold_heavy_s`,
`tell_min_s`/`tell_max_s` (Floor 1: 0.467-0.60), `gap_min_s`/`gap_max_s`, `ring_chance`, `attacks`, `hearts`, `stun_s`, `perfect_stun_s`.
Obs (`observe()`): `phase` gap|tell|done, `kind` pulse|ring, `time_to_strike`, `tell_progress`, `hearts`, `score`, `combo`,
`window_s`, `parry_open`, `parry_cd`, `dodge_cd`, `iframe`, `stun_left`, `atk_held`, `heavy_ready`, `buffered`, `done`.
Events: `tell_start`, `parry_press`, `dodge_press`, `parry`, `perfect`, `dodge`, `hit`, `light`, `heavy`, `whiff`, `buffer_drop`, `stun_end`, `run_end`.

## 1. Headless batch (action-model scale, no sockets)
```bash
cd /workspace/college-hacker-game
$G --headless --path arcade_lab --script res://tools/run_batch.gd -- \
   --cabinet parry_pulse --episodes 20 --seed 1 --bots all --out reports/pp_s1_n20.json \
   --export-tuning exports/pp_s1_n20/dive_melee.json --mechanic dive_melee --run-id pp_s1_n20 > /tmp/batch.log 2>&1
```
Prints one line `ARCADE_BATCH {json}`: per bot (`random spammer naive humanish pro oracle`, or `--bots pro,oracle`)
mean/min/max score, tier counts, `win_rate`, `perfect_rate` (no heart lost), mean stats; `deterministic` (every episode
is run twice in-process and the final hashes compared); `batch_hash` (compare it across processes); `gate_p1` (spec 3.7
skill-ladder targets, advisory). Override tuning with `--tuning file.json` and/or `--set parry_window_s=0.25 --set focus_tier=low`.
Exit 0 ok, 1 nondeterministic, 2 bad args. 20 episodes x 6 bots x 2 runs (~257k ticks) take about 2 s here.
`--export-tuning` writes a tuning pack in the `godot_slice/data/tuning/dive_melee.json` format:
`{"format": "tuning-pack/1", "mechanic": "dive_melee", "cabinet_id", "run_id", "seed_set", "bot", "confidence", "summary",
"values": {"parry_window_low|mid|high", "dodge_cooldown_low", "input_buffer", "heavy_hold": {"value", "default", "source_key"}}}`.
It is **not** copied into the game automatically: Gamer Grok ports packs after the gate, then re-runs the game checks.

## 2. Standalone lab bridge (lock-step NDJSON, no town)
```bash
$G --headless --path arcade_lab -- --arcade-bridge --port 8775 > /tmp/lab_bridge.log 2>&1 &      # fast, no pixels
xvfb-run -a -s "-screen 0 1280x720x24" $G --path arcade_lab -- --arcade-bridge --port 8776 > /tmp/lab_bridge_r.log 2>&1 &   # rendered
python3 arcade_lab/tools/arcade_client.py --connect --port 8775          # or --launch lab [--rendered --shots 4]
```
One JSON object per line in, one reply per line out (same shape as the game bridge):
`{"action": "arcade_list"}`, `{"action": "arcade_start", "cabinet": "parry_pulse", "seed": 7, "tuning": {}}`,
`{"action": "arcade_step", "inputs": {"parry": true}, "frames": 1, "screenshot": true}`, `{"action": "arcade_stop"}`,
plus `hello`, `observe`, `quit`. Reply: `{ok, result | error{code, message}, step, obs: {arcade: {...}}, obs_hash}`;
`obs.arcade` = `{active, cabinet, title, seed, tick, frames, done, score, tier, state_hash, sim (observe()), events, result}`.
`screenshot: true` (rendered mode only) renders the 480x270 cabinet viewport once after the step and returns
`obs.screenshot_path` (`~/.local/share/godot/app_userdata/WHBT Arcade Lab/arcade_shots/`). Headless returns `""`.
A vision model should critique paused frames (spec 3.5), never play in real time.

**Harness asks (Dec 9, `studio/handoff/gamer-grok/arcade_harness/note.md` section 5):**
- **Juice-off capture (V3 A/B):** add `"juice": false` or `"variant": "no_juice"` to any request that takes a screenshot, e.g.
  `{"action": "observe", "screenshot": true, "juice": false}`. It re-renders the *same paused state* (the sim never steps;
  `state_hash` is unchanged) with the no-juice view: no score/result popup text (PERFECT, PARRY, HIT, +25 ...), no soft glow
  around the core, no decorative background rings. Tells, shield ring, core, HUD, hearts, stagger prompt and the RUN OVER
  panel stay. `"juice": true` / `"variant": "juice"` (also `"a"` / `"b"`) pick explicitly; an explicit `juice` wins over
  `variant`. A plain `observe {"screenshot": true}` always goes back to juice on. When asked, `result` gains
  `{"juice": bool, "variant": "juice"|"no_juice", "juice_applied": bool}`. View side: `view.juice` (default true) and
  `view.set_juice(on)`. The view has no screen shake, hit flash or burst particles, so there was nothing else to suppress.
- **Headless bridge speed:** with `--arcade-bridge`, `lab_main.gd` sets `OS.low_processor_usage_mode_sleep_usec = 0`
  (headless idle frames otherwise sleep ~6.9 ms). Measured 2,000 one-tick steps: 6.9 ms/step before, 0.6 ms/step after (~11x).
  `project.godot` is unchanged, so a normal (non-bridge) launch keeps the default idle sleep.
- **`mechanic`:** `cabinet.json` has an optional `"mechanic"` (Parry Pulse: `"dive_melee"`; it names the P5 pack
  `data/tuning/<mechanic>.json`). `arcade_list` summaries now include `mechanic` (falls back to `id`) and `obs_schema`.
  `tools/lint_cabinet.py` checks that `mechanic`, if present, is lower_snake_case; the minimal template has `"mechanic": "minimal"`.

## 3. The in-game cabinet through godot_slice's AgentBridge
```bash
$G --path godot_slice --headless --fixed-fps 60 -- --agent-bridge --port 18800 --agent-fast > /tmp/game_bridge.log 2>&1 &
python3 arcade_lab/tools/arcade_client.py --launch game --port 18801     # does reset day1, then the same arcade_* calls
python3 godot_slice/tools/agent_client/arcade_check.py                   # the full check (2 game copies + this lab)
```
Send `{"action":"reset","seed":1,"start":"day1"}` first. Same four actions, plus `arcade_start {pay: true}` (charges the
machine like `[E]`: $1, Fun +20, Energy -2, 15 min). The full game `obs` gains `obs.arcade` (+ `hi`, `plays`,
`at_machine`); arcade steps do not move the town or the clock. Rendered game copies take `views: ["arcade"]`.
Only approved cabinets (listed in `godot_slice/arcade/approved/index.json`) load in the game.

## 4. Play it yourself
`$G --path arcade_lab` (C / right-click / LB = parry, Space / A = dodge, F / click / X = attack, R = next seed, Esc = quit).
`$G --path arcade_lab -- --bot humanish --seed 3` watches a bot. In the game: `[E]` at the Cafe Row arcade machine.

## Results so far (Dec 9, default tuning = game values, seeds 1-20, both processes identical)
See the latest `reports/*.json`. On the default tuning: oracle and pro win 100%, humanish 30%, naive / random / spammer 0%.
So the gate's "humanish 50-80%" band fails at today's game numbers (with 24 attacks and 3 hearts); that is a lab
finding to tune against, not a reason to change the game yet. The humanish/pro reaction numbers are [O] assumptions.
