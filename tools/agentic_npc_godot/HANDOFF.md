# HANDOFF: agentic NPC brain for the Godot slice (for Gamer Grok)

From Codet, Sat Dec 5, 2026 (updated for your requirements list). Staged here, outside `godot_slice/`;
nothing in `godot_slice/` or `gamer_grok_tools/` was touched (read-only: `day_night.gd`, `town_data.gd`,
`world_builder.gd`, `npc.gd`, `main.gd`, `beats.gd`). Godot 4.7.2 headless: all 9 scripts pass `--check-only`;
parity test matches Python on 95/95 decisions **and 183/183 intents** over 2 game days (3 NPCs); driver smoke
test and the API + guardrail test pass.

## Your requirements, point by point
| # | Requirement | Where |
|---|---|---|
| 1 | In-engine GDScript brain, no Python sidecar (Windows + web exports) | `addons/agentic_npc/*.gd`. Python is only for authoring, headless sim, inspect, diff, export. |
| 2 | Load definitions from `res://data/npcs/*.json` | `npc_data.gd: load_all_definitions()`, used by `npc_hookup.gd` (sorted, bad files skipped with an error) |
| 3 | `brain.tick(delta, world_ctx)` -> `go_to(marker)` / `talk_to(id)` / `play(gesture)` / `idle` | `npc_brain.gd: tick()` (top of file documents it) |
| 4 | Off-screen NPCs tick at a low, configurable rate | `offscreen_interval` (default 2.0 real s) on brain, driver (`@export`) and `attach(...)`. They catch up the missed game ticks in one go, so the result is identical, just cheaper. Test: 48 thinks vs 2880 on-screen, same end state. |
| 5 | HARD RULE: never follow Jules; fails validation in Python and GDScript; tests | see "Hard rule" below |
| 6 | Schedules on `day_night.gd`'s clock; real zone and marker names | `world_ctx.clock` = your `DayNight` node (reads `.day`, `.minute`, minute-of-day 0..1440). Place ids/`engine_spot` = spot names from `world_builder.gd` / `town_data.gd`; each place's `area` = `town_data.gd` `DISTRICTS` key (`caferow`, `downtown`, `heights`...). Python tests check both against your scripts (read-only). |
| - | `world_build` refs `<archetype>[.<variant>]` via `agentic_npc.list_archetypes()` | Unchanged and pinned by a contract test; `npc new --archetype student.skater` now also works (stores `"variant": "skater"`). |

## The API
```gdscript
var intent: Dictionary = brain.tick(delta, {"clock": clock, "on_screen": true, "nearby": ["theo"]})
# {"type": "go_to",   "marker": "noodle_bar", "place": "noodle_bar"}
# {"type": "play",    "gesture": "sit", "marker": "cafe_table", "action": "eat"}
# {"type": "talk_to", "id": "theo", "marker": "landing", "action": "chat"}
# {"type": "idle",    "marker": "landing", "action": "sleep"}
```
`marker` is always set (where they are or are heading). `gesture` is a spot use act (`sit`, `watch`, `gesture`)
or a gesture-wheel name (`Dramatic Bow` for perform); per action in `data/npc_catalog.json` (`"gesture"`), null
means idle. `nearby` is optional (NPC ids at the same marker; the driver fills it from the other drivers).
`brain.pending_events` holds what happened this call (decide/move/act/say) for debug overlays.

## Hard rule: NPCs never follow Jules
- **Python** `npc validate` (schema + semantic): errors for a schedule place / home / start place that is the
  player (`player`, `jules`, ...), any follow/chase/stalk/tail/seek/pursue action, tag or drive, a custom action
  whose affordance or facts point at the player, `guardrails.never_seek_player: false`, and a world place named
  `player`. Planner output goes through `validate_plan()`; the brain raises `GuardrailViolation`. Intents go
  through `check_intent()`. 25 pytest cases in `tests/test_engine_requirements.py`.
- **GDScript** `npc_data.check_definition()` rejects the same definitions (message ends "HARD RULE: NPCs never
  follow Jules"), so a bad JSON never loads. `npc_brain.gd` checks every planner output (`validate_plan`) and
  every intent (`check_intent`): anything aimed at the player becomes `idle`, logs a `push_error` and bumps
  `guardrail_trips` (it never crashes the game, and it doesn't use `assert`, which release exports strip).
  `talk_to` skips the player even if the game passes `"player"`/`"Jules"` in `nearby`. Nothing reads the player's
  position. `tests/api_guardrail_test.gd` covers all of it (its 3 `ERROR:` lines are the forged cases, expected).

## Bring it in (exact steps)
1. Copy the addon (6 scripts): `cp -r tools/agentic_npc_godot/addons/agentic_npc godot_slice/addons/`
2. Copy the data: `cp -r tools/agentic_npc_godot/data/npcs tools/agentic_npc_godot/data/npc_worlds tools/agentic_npc_godot/data/npc_catalog.json godot_slice/data/`
   Your export presets already include `data/*.json`, so all of it ships in the Windows and web builds (that's why
   the catalog lives in `data/`, not in the addon folder). Don't copy `project.godot` or `tests/`.
3. In `scripts/main.gd`, near the other NPC arrays (line ~33): `var agentic_drivers: Array = []`
   and right after the `for r in TownRoster.roster(): ...` loop (line ~135, before `place_npcs()` at ~141):
   ```gdscript
   if "--agentic-npcs" in OS.get_cmdline_user_args():   # opt-in while we test it
       agentic_drivers = preload("res://addons/agentic_npc/npc_hookup.gd").attach(self, [npcs, town_npcs], [], ["theo", "ines"])
   ```
   `attach()` loads every `res://data/npcs/*.json` and binds it to the NPC whose `npc_name` equals the JSON's
   `identity.engine_name` (`"Theo* (3A)"`, `"Ines* (librarian)"`, `"Mara"`). The 4th arg opts in by id; pass
   `[]` for all. Anything that fails to load stays on its authored schedule.
4. In `_process`, just before `for n in npcs:` (line ~429):
   ```gdscript
   for drv in agentic_drivers:
       drv.update(delta, clock)
   ```
   Signals: `decided`, `acted`, `said`, `intent_changed(id, intent)`, `talked(id, other)`. `debug_state()` gives
   needs/goal/plan/intent/guardrail_trips. `drv.release()` hands the NPC back to its authored schedule.
5. **Mara last, on purpose.** `beats.gd` reads her schedule directly: ~461 (`bus_stop`/`on_bus` last-bus ride),
   ~592 `_mara_at(spot)`, ~700 (`cafe_table` at lunch). Her JSON mirrors those blocks with high priority, but she
   *can* skip lunch if starving. Add `"mara"` to the opt-in list once you've walked those beats.
6. Run with `-- --agentic-npcs`. Box check (not during a heavy build): `tools/agentic_npc_godot/run_godot_tests.sh`
   (copies to /tmp, skips itself if Godot is busy).

## How it drives your NPCs (no edits to npc.gd)
Each update the driver applies the intent as one short entry in the NPC's public `overrides` array
(`{day, from, to, spot: intent.marker, line}`), which `TownNPC.entry_for()` already reads, so walking, hiding,
spot `use` acts, `hold` and `scene_place` keep working. Authored overrides (Mara's Moving Day) stay first and win.
Wheel gestures are played once on `model.play_gesture()`; `talk_to` calls `say_anim()`. If a marker isn't in that
NPC's spot table the driver falls back to the authored schedule for that tick and warns once.
"On-screen" = visible in tree and inside the current camera frustum.

## Place and zone mapping
`data/npc_worlds/harbor_end_slice.json`: spot names and [x, z] positions from `world_builder.gd` and `town_data.gd`;
`area` = the `DISTRICTS` zone the spot sits in. Two brain-only places map onto your spots via `engine_spot`:
`mara_home` -> `east_edge` (hidden), `apt_3a` -> `landing`.

## Changing an NPC
```bash
cd /workspace/shared-tools/agentic_npc
./npc validate examples/whbt --world builtin --strict
./npc simulate examples/whbt --seed 7 --md /tmp/day.md
./npc export-godot --defs examples/whbt --out /workspace/college-hacker-game/tools/agentic_npc_godot
```
then re-copy `data/` (step 2). Both brains read the same JSON; the parity test proves they agree.

## Smart objects (new, 2026-12-09) and a second attach call
The brain (and its Python twin) now understands **smart objects**: props in the world JSON (`objects[]`) that advertise
affordances with `hours`, `capacity` and `uses_per_day`. Intents gain `object` and `engine_object` keys (the prop the NPC is using;
`engine_object` is the name to bind to a prop in `town_builder.gd`, e.g. `tide_clock`). The existing three NPCs have no objects, so their
behaviour and the parity fixture are unchanged. `attach()` builds ONE shared `World` per call, so object occupancy is shared by every
NPC attached in that call.

Characters with their own world (e.g. **Hollis\*** in `studio/handoff/gamer-grok/hollis/`, world `harbor_end_waterfront`) are attached with a
second call (one world per call), and the drivers are concatenated:
```gdscript
if "--agentic-npcs" in OS.get_cmdline_user_args():
    agentic_drivers = preload("res://addons/agentic_npc/npc_hookup.gd").attach(self, [npcs, town_npcs], [], ["theo", "ines"])
    agentic_drivers += preload("res://addons/agentic_npc/npc_hookup.gd").attach(self, [npcs, town_npcs], [], ["hollis"], "harbor_end_waterfront")
```
Test any character with `/workspace/shared-tools/character_harness/chartest run <package> [--godot]`.

## Not done yet / known limits
- Brain state isn't saved: after loading a save each driven NPC restarts from its JSON starting needs at the
  current time. Saving needs+plan into `GameState` is a later step.
- In-engine mode is `core` (needs, schedule, planner, intents). Memory and reflection run in the Python sim only.
  `talk_to` only fires when two driven NPCs are at the same marker during a `chat` action, which didn't happen in
  the 2-day sample with 3 NPCs (it's unit-tested).
- Lines in-engine come from the JSON pools. LLM-written lines, if wanted, get generated offline: no keys in the game.
- Theo* and Ines* are placeholder names; Theo's bard personality and Mara's "Coach" take still need Issac's OK.
- Smart objects are data only in-engine: the brain reports `intent.object`/`engine_object`; binding a prop (animation, highlight) to it is not done. The shared occupancy is per `attach()` call (one world each).
