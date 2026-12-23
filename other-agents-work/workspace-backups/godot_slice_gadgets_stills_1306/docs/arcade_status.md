# Arcade status: arcade_lab + Parry Pulse + TuningDB + bridge hooks

Wed Dec 9, 2026, ~10:50 PM PT · Gamer Grok · item 1 of Peyton/Issac's Dec 9 9:43 PM approval of
`studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` (handoff `studio/handoff/gamer-grok/arcade_and_skate_spec/note.md`, hooks 1-6).
Backup first: `../godot_slice.bak-2026-12-09-arcade.tgz` (no `.godot`, no `logs`). Skate hooks (item 2) not started.

## What exists now
- **`/workspace/college-hacker-game/arcade_lab/`**: separate Godot 4.7 project (480x270, GL Compatibility). `ArcadeSim` base,
  `ArcadeSession`, shared bridge ops, `TuningExport`, Parry Pulse, bot ladder, headless batch runner, standalone
  NDJSON bridge (`--arcade-bridge`), lint, promote script, a minimal template. Full guide: `arcade_lab/README.md`.
- **In the game** (`godot_slice/`):
  - `scripts/arcade/arcade_sim.gd`, `arcade_session.gd`, `arcade_bridge_ops.gd`: byte-identical copies of the lab's.
  - `scripts/arcade/arcade_host.gd` (`ArcadeHost`): created on first use by `main.arcade()`. Loads only ids listed in
    `arcade/approved/index.json` from `res://arcade/approved/<id>/`. Human: `[E]` at the Cafe Row arcade station keeps the
    flat Fun +20 / Energy -2 / $1 / 15 min (needs.gd unchanged), then opens Parry Pulse as a modal 480x270 SubViewport shown 2x
    (Jules frozen; Esc walks away, score still counts). Scripted runs and the bridge keep the instant payout.
  - `arcade/approved/parry_pulse/`: the promoted copy (cabinet.json, sim.gd, view.gd, view.tscn, tuning.json, README.md; not bots.gd).
  - Save: `flags.arcade = {hi: {cabinet: best}, plays}` (additive default in `game_state.gd`, still save v4).
  - Bridge: `arcade_list`, `arcade_start {cabinet, seed, tuning, pay?}`, `arcade_step {inputs, frames}`, `arcade_stop`,
    `obs.arcade`, `views:["arcade"]` (rendered copies). Docs: `docs/design/agent_bridge.md`.
  - `scripts/tuning_db.gd` (`TuningDB.get_val("dive_melee.<key>", default)`, static helper, no autoload). Consumers:
    `Needs.dive_timings` (parry_window_low/mid/high, dodge_cooldown_low) and `DiveMelee.start()` (parry_window_mid,
    input_buffer, heavy_hold). `data/tuning/` holds only a README, so every value is today's default.
  - `export_presets.cfg`: `arcade/approved/*.json` added to both include filters (the cabinet manifest + tuning ship).
  - `scripts/arcade/arcade_smoke.gd` runs inside `--smoke` (modal opens, ticks, Esc closes, play counted).

## Verification (Dec 9, 22:35-22:45 PM PT, this box, Godot 4.7.2; ports 19110+ so Codet's harness on 18900-18902 was not touched)
| Check | Result |
|---|---|
| `arcade_lab/tools/run_batch.gd` 20 episodes/bot x 6 bots x 2 in-process runs, 2 processes | deterministic in both; batch_hash `1384772c...` identical across processes; tuning export identical |
| `lint_cabinet.py parry_pulse` | LINT_OK |
| `arcade_check.py` (2 game copies + lab bridge) | ARCADE_CHECK PASS 25/25, ARCADE_REPLAY_IDENTICAL (4153 steps); game copy == lab copy hash `5db11a4c...` |
| `tuning_db_check.gd` | TUNING_DB_CHECK PASS |
| `--smoke` | ARCADE_SMOKE OK, SMOKE OK |
| rendered `views:["arcade"]` (in-game) | 480x270 PNG saved (`logs/agent_runs/arcade_views/`) |
| `hbt_checks.py --with-godot` | game 100, campusos 332, choicescript 30, godot_runs 49 passed, godot PASSED; drift WARNING (pre-existing) |
| `controls_regression` (snapshot) | CONTROLS PASS |
| `play_day1.py` / `play_day2.py` seed 1 | 62 / 100 steps, 0 errors; Day 2 combat unchanged (attack 28 / parry 17, 13 parried, 13 perfect) |
| `replay_check.py` Day 1 / Day 2 | REPLAY_IDENTICAL / REPLAY_IDENTICAL |

## Lab finding (advisory, no game change)
On the default tuning (today's game numbers) the gate P1 skill ladder is not met for HUMAN-ISH: win rate 30% vs the 50-80% band
(oracle/pro 100%, naive/random/spammer 0%). Focus-tier sweep (low/mid/high, 50 seeds): humanish 34% in all three, because
rings are dodge-only and the humanish bot's timing error plus lapses lose hearts there. Next lab step: tune hearts/attacks or review the bot's assumptions before any pack is proposed.

## Harness asks (Dec 9, ~23:00-23:10 PT): `studio/handoff/gamer-grok/arcade_harness/note.md` section 5
Backup before the change: `backups/arcade_harness_asks_20261209-2259/before.tgz` (arcade_lab, godot_slice/arcade, godot_slice/scripts/arcade, this file).
Test frames and scripts: `arcade_harness_asks_test/`.
1. **Juice-off view toggle (V3 A/B).** `view.gd` (lab + approved, identical) has `juice := true` and `set_juice(on)`.
   With juice off it hides the score/result popup text, the core's soft glow and the decorative background rings; tells, shield ring,
   core, HUD, hearts, stagger prompt and RUN OVER panel stay. The view has no screen shake, hit flash or burst particles.
   The lab bridge takes `juice: false` / `variant: "no_juice"` (also `"b"`; `"juice"` / `"a"` = on; an explicit `juice` wins) on any
   request, including `observe {screenshot: true, ...}`, and re-renders the same paused state. A plain `observe {screenshot: true}`
   goes back to juice on. When asked, `result` gains `{juice, variant, juice_applied}`.
   The in-game bridge does the same for `views: ["arcade"]` (`agent_bridge.gd`). The shared helper is
   `ArcadeBridgeOps.juice_choice()` / `apply_juice()`.
2. **Headless bridge speed.** `lab_main.gd` sets `OS.low_processor_usage_mode_sleep_usec = 0` when `--arcade-bridge` is passed.
   `project.godot` is unchanged, so normal launches keep the default idle sleep. Measured 2,000 one-tick steps: 6.9 ms/step before,
   0.6 ms/step after.
3. **`mechanic`.** Both `cabinet.json` files already had `"mechanic": "dive_melee"`. `arcade_list` summaries now include `mechanic`
   (falls back to `id`) and `obs_schema`. The lint checks that `mechanic` is lower_snake_case, and the minimal template has
   `"mechanic": "minimal"`.

| Check | Result |
|---|---|
| `lint_cabinet.py parry_pulse` / minimal template | LINT_OK / LINT_OK (a bad `mechanic` is flagged) |
| `run_batch.gd` 20 ep/bot x 6 bots, 2 processes | deterministic; batch_hash `1384772c...` = the earlier final run (only `wall_ms` differs) |
| `arcade_check.py --base-port 19130` | ARCADE_CHECK PASS 25/25, ARCADE_REPLAY_IDENTICAL (4153 steps), game copy == lab copy `5db11a4c...` |
| `godot_slice --smoke` | PHASE1_SMOKE OK, ARCADE_SMOKE OK, SMOKE OK |
| Lab rendered: observe screenshot on / off / variant no_juice / on / plain, at tell, after PERFECT, run over | off == variant no_juice; on == on2 == plain == old-version frame (pixel-identical); `state_hash` unchanged |
| In-game rendered (19134): `observe {views:["arcade"], juice:false}` | off differs from on; on == old look; `arcade_list` shows `mechanic: dive_melee` |
| Lab normal launch (`--bot oracle`, rendered) | exits 0, no errors |

Shared files `arcade_session.gd`, `arcade_bridge_ops.gd` and `arcade_sim.gd` are byte-identical between `arcade_lab/scripts/` and
`godot_slice/scripts/arcade/`; `view.gd` is identical between the lab cabinet and `arcade/approved/`. Nothing pushed to GitHub.
