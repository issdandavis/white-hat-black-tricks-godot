# Phase 1 status: the four needs + per-NPC memory

Wed Dec 9, 2026, 8:45 PM PT · Gamer Grok · Peyton's Dec 9 priority 3 (Issac approved the Phase 1 → 4 order).
Backup taken first: `../godot_slice.bak-2026-12-09-phase1.tgz` (no `.godot`, no `logs`).
Still parked: basement stages, skating, the valley terrain. Still held: New Bot 1's two text fixes, MELON's `control_feel` audio, Hollis* opt-in.

## What's in the game now

### The four needs (`scripts/needs.gd`)

- **Energy, Hunger, Social, Fun**, 0–100 each, higher is better. Start values: 100 / 80 / 65 / 65.
- **Decay per game hour while awake** (core_loop.md): Energy −4, Hunger −7, Social −3, Fun −4. It runs only on the game clock (`clock.day * 1440 + clock.minute`), never wall time. A paused clock (FIRST DAY morning, Lampwell) decays nothing. A jump over 180 game minutes (sleep, load, a scripted day start) re-syncs without decay. Lampwell's 45 minutes do decay, as the design says.
- **Refills wired into real interactions:**

  | Where | What it does |
  |---|---|
  | Bed (sleep) | Energy back to 100. You wake up a little hungry (Hunger −10). No decay overnight |
  | Mara's counter | Latte or tea: Energy +10, Hunger +4. Mystery muffin: Hunger +22. Just chatting is a talk |
  | Lunch with Mara | Hunger +35, Social +6. Hangout picks (stories, trivia, gesture judging): Fun +8, Social +5 once per shift, then Fun +2 |
  | FIRST DAY latte bet | Energy +8, Hunger +4 |
  | Talking to anyone (generic talk, scripted meetings, classes, Bram) | Social +6 the first time today with that person, +2 the second time, then 0. 1.5x when Lonely |
  | Green couch, PC | The advertised smart-object offers (`smart_objects.gd`): couch Energy +5 / Fun +3, PC Fun +8 / Energy −3. 30-game-minute cooldown each |
  | **New food and fun stations** (`[E]`, 1.1 m reach, also `need:*` ids on the bridge) | Cafe Row noodle bar: Hunger +40, Social +3, $5, 20 min. Cafe Row arcade: Fun +20, Energy −2, $1, 15 min. Harbor Bakery: Hunger +25, Fun +3, $3. Commons snack machine: Hunger +12, $2. Harbor Ice Cream: Fun +8, Hunger +8, $3. The time only passes when the clock runs |
  | Classes | Energy −10 (core_loop.md's morning-class cost) |
  | Training / arcade Dives | Fun +15, Energy −10 (the rig's offer) |
  | Lampwell log-out | Energy −30, Hunger −15, Fun +15 for a clear (+5 for a fail), Social +10 with Wren* in the party |

- **What low needs do (you can feel them):**
  - Energy under 20: heavy legs (sprint ×0.85), and Bram's rig says no to Lampwell until you eat or sleep. ("Eat something that didn't come from a headset.") This is a wait at the rig, not a lock for the day, so DAY TWO's dive step can't be skipped by it.
  - Hunger under 25: Energy drains 1.5x.
  - Hunger under 30 or Social under 20 at Lampwell: Bram warns ("You look hollow") but lets you in.
  - **Dive Focus** is the average of the four needs at Lampwell log-in. Under 40, the parry window drops from 0.22 to 0.18 s and dodge cooldown goes up 0.10 s. At 80 or more, the parry window is 0.25 s. It never blocks play.
  - The first time each need goes low on a story day, Jules has a one-line thought (a toast) saying where to fix it.
- **HUD:** a compact strip at the bottom left (`scripts/hud_needs.gd`) with four thin bars, numbers and a tick at each low line. It sits at 72% opacity when all is well. A low bar turns amber (red under 10), and one line names it with where to go ("Hungry — noodles / bakery"). It hides with the rest of the HUD in the Dive and in cutscenes. Stills: `renders/phase1/01–03`.
- **Save:** `GameState.to_dict` is now **version 4**. `flags.energy` stays where Day 2 put it. `flags.needs = {hunger, social, fun, at, low_seen, uses}`. A v3 save loads with the defaults (checked).
- **Bridge:** `obs.needs = {energy, hunger, social, fun, low, mood, dive_focus, dive_parry_window, heavy_legs}`. Stations show in `nearby` with their offers. `obs.dive` adds `parry_window` and `dive_focus`. New high-level actions: `save` and `load` (the per-port slot).

### Per-NPC memory (`scripts/npc_memory.gd`)

- Kept in `flags.npc_memory`, keyed by a stable id ("Wren* (first-year)" → `wren`, "Prof. Izack Thorne" → `prof_izack_thorne`). Each entry has `{name, talks, talks_today, first_day, last_day, fam, tags, events [[day, tag]] (last 12), pinned_firsts (first 3), last_favor, last_slight}`. Old saves load with `{}`.
- **Every meeting counts** through `Meters.saw` (so scripted beats count too: Ione's tour, classes, Bram, Wren*, Mara's counter), plus Mara's counter, lunch and chat options. The lost-and-found return is not counted as a meeting with Wren*.
- **Familiarity:** +1 per story day you see someone. Tags add more: `id_returned` +3 (favor), `id_sold` −3 (slight), `party_dive` +2, `helped` +2, `tour_done` / `latte_bet` / `lunch` / `regular` / `class_pass:<id>` / `lampwell_cleared` +1. `id_kept` is a secret: Wren* never learns it.
- **Tagged events wired:** Ione `tour_done`; Mara `latte_bet`, `lunch`, `regular` (after 3 meetings); Wren* `id_returned` / `id_kept` / `id_sold` and `party_dive`; the Icarus sophomore `bought_id`; profs `class_pass:<class>` / `class_fail:<class>`; Bram `dive_run`, `lampwell_cleared` / `lampwell_failed`.
- **You can hear it:** the generic `[E] talk` (block NPCs and town walkers) adds a short lead-in from what they remember before this talk. The scripted Day 1 / Day 2 lines are untouched.
  - First meeting: no lead-in.
  - Same day again: "Twice in one day, Jules." / "Back again?"
  - A later day: "Oh, hey, Jules." (or "Jules! Good to see you." once familiarity is 4+).
  - Tagged beats come first. Wren* after the return: "ID hero! Lanyard's double-knotted now." After a sale: "Someone's been swiping into Annex B as me..." After a keep: "Have you seen a student ID? Blue lanyard? ...No? Okay." Mara after lunch: "Lunch buddy." Ione after the tour: "My fastest tour-taker!"
  - Mara's existing Familiar "Jules!" greeting wins over the generic lead-in.
  - The day summary's people line still quotes the NPC's own line, not the lead-in.
- **Bridge:** `obs.npc_memory = {id: {name, talks, last_day, fam, talked_today, tags (last 6), last_favor, last_slight}}`, for people Jules has met.
- Memory never edits a schedule or moves anyone, so NPCs still never follow Jules.

## Verification (Dec 9, 8:2x–8:4x PM PT, this box, Godot 4.7.2)

| Check | Result |
|---|---|
| `--smoke` incl. new `Phase1Smoke` (31 checks: decay rates + step-size independence, hungry 1.5x drain, clamps, heavy legs, Dive Focus timings, 30-min tick, 10 h jump re-sync, couch cooldown, noodles money/refill, no-money arcade, station focus incl. town ground height, sleep, memory ids / first / repeat / tagged / next-day lead-ins, familiarity, save v4 round trip, v3 save defaults, obs fields, HUD) | `PHASE1_SMOKE OK`, `SMOKE OK` |
| `tools/agent_client/phase1_check.py` (bridge, DAY TWO, 2 copies) | **PHASE1_CHECK PASS** (16/16), **PHASE1_REPLAY_IDENTICAL** (22 steps). 60 game minutes: 100/80/77/65 → 96/73/74/61. Noodles Hunger 73 → 100, $16 → $11. Arcade Fun 59 → 79. Dot* twice: "Twice in one day, Jules. Dryer 4 eats quarters..." Save → 30 min → load restores needs + memory + clock 09:25. Sleep: Energy 100. Next morning Dot*: "Oh, hey, Jules. ..." Log `logs/agent_runs/phase1_check.md` |
| `play_day1.py` seed 1 | FIRST DAY complete, 62 steps, 0 errors, ends on the summary card (same step count as the 8:19 PM pre-change run) |
| `play_day2.py` seed 1 | DAY TWO complete, 100 steps, 0 errors, summary card. Combat unchanged (attack 28 / parry 17, 13 parried, 13 perfect / dodge 1). The bot never eats, so Dive Focus was 36 (parry window 0.18) and it still cleared |
| `replay_check.py` Day 1 (new action list) | **REPLAY_IDENTICAL** (62 steps, both end day 3 07:00 done) |
| `replay_check.py` Day 2 (new action list) | **REPLAY_IDENTICAL** (100 steps, both end day 4 07:00 done) |
| `hbt_checks.py --with-godot` | game 100, campusos 332, choicescript 30, godot_runs 49 passed, godot PASSED. Drift WARNING only (pre-existing CampusOS copies) |
| `controls_regression` | CONTROLS PASS (walk, sprint, interact, camera, bindings) |

## Files

- **New:** `scripts/needs.gd`, `scripts/npc_memory.gd`, `scripts/hud_needs.gd`, `scripts/phase1_smoke.gd`, `tools/agent_client/phase1_check.py`, `tools/agent_client/phase1_shots.py`, `renders/phase1/*.png`, this doc.
- **Changed:** `game_state.gd` (v4, defaults), `meters.gd` (`saw` → memory + Social), `main.gd` (tick, HUD strip, station focus/use, couch/PC refills, talk lead-ins, load re-sync, smoke hook), `beats.gd` (counter, lunch, hangout, sleep), `day_one.gd` / `day_two.gd` / `academy.gd` (tags, class cost), `dive.gd` / `dive_melee.gd` (Energy gate, Dive Focus, Dive spend), `player.gd` (`sprint_mul`), `smart_objects.gd` (station offers, comment), `agent_obs.gd` (needs, npc_memory, stations, parry_window), `agent_actions.gd` (`save` / `load`), `docs/design/agent_bridge.md`, `tools/agent_client/README.md` (backups `*.bak-2026-12-09-phase1`).

## Known limits / next steps

- "Missing the last bus leaves Energy at 70" and the basement `sleep_score` cap are not wired yet. The second waits for basement Stage 1, which is parked.
- NPCs' own needs (the agentic addon's `needs`/`drives`) don't read Jules's memory yet. That addon is opt-in.
- No phone/needs page yet. The strip is the only UI.
- Tuning: a bot that never eats ends DAY TWO at Hunger 0, which is the intended pull. Numbers are design values to tune after Issac plays.
