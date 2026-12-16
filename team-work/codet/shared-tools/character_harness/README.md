# character_harness

Drop a **character package** in, get: layout/licence/name validation, a seeded multi-day simulation, guardrail, routine,
needs and smart-object assertions, an **AgentBridge test adapter** (probes + independence-from-Jules test), and an optional
**headless Godot parity run** of the in-engine GDScript brain. Wraps the NPC kit [`../agentic_npc`](../agentic_npc/README.md).
Python 3.9+, standard library only (pytest for the tests). Never edits `godot_slice` or any game file.

```bash
./chartest validate PKG                         # exit 0 ok / 1 invalid
./chartest run PKG [--seeds 1,7] [--days 7] [--godot] [--no-bridge] [--md r.md] [--json r.json] [-v]
./chartest export PKG --out ROOT [--with-catalog] [--dry-run]   # ROOT/data/npcs, data/npc_worlds, data/npc_catalog.json (backs up changed files)
./chartest world PKG [--out w.json]             # merged world (base + overlay) as JSON
./chartest scaffold --id pip --name "Pip*" --archetype student --param home=home_a --out DIR
./chartest bridge-serve PKG --port 8765         # adapter on 127.0.0.1 (protocol wbt-agent/1)
python3 -m pytest -q tests                      # the harness's own tests (also run by ../run_all_tests.sh)
```
Exit codes: `0` pass, `1` checks failed / package invalid, `2` bad input (missing folder, bad flag), `3` environment.
Example package: `examples/sample_char/` (Wick*). Real one: `/workspace/college-hacker-game/studio/handoff/gamer-grok/hollis/`.

## Package layout (`wbt-character-package/1`)
```
<pkg>/
  character.json        manifest: format, id (slug), display_name, engine_name (= TownNPC npc_name), version, license, original:true,
                        author, files{definition,spec[,world_overlay,roster_entry,extra_definitions]}, assets[], concept,
                        base_world ("builtin" or a path), keep_base_places ([] = overlay places only, omit = all), world_id
  npc/<id>.json         agentic_npc definition (needs, drives, actions, schedule, personality, dialogue ...)
  world/overlay.json    wbt-world-overlay/1: extra places (id, label, pos[x,z], affords, hours, area ...) + smart objects + events
  tests/spec.json       wbt-character-spec/1 (below)
  LICENSES.md           licence log (must mention the package licence; every asset needs path/licence/source in the manifest)
  roster_entry.txt      optional TownRoster snippet for Gamer Grok
```
Licences allowed: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, Zlib, CC0-1.0, CC-BY-3.0, CC-BY-4.0, and `original: true`.

### Validator (`chartest validate`)
Layout and JSON, path-traversal in `files`, manifest/spec/overlay schemas, licence + licence log, display/engine names against
reserved names (Jules, Mara, Theo, Ines, Izack) and, with `--game-root`, against `godot_slice/scripts/*.gd` and other packages,
overlay places vs the game's `SPOTS` markers and `DISTRICTS` zones, definition validity in the merged world (the kit's
validator, including the **never-follow-Jules** guardrail), spec references (places, objects, days, windows) that exist.

## Spec (`tests/spec.json`)
| key | meaning |
|---|---|
| `seeds`, `days`, `start`, `modes` | seeded runs; `modes`: `core` (needs/schedule/planner, parity-tested with GDScript) and/or `full` (+memory, chat) |
| `determinism` | same seed twice => identical digest; different seeds differ (if `randomness`>0) |
| `routine[]` | `{id, place, from, to, days?, min_fraction, max_late_minutes?}`: share of ticks of the window spent AT the place (worst day) |
| `forbidden[]`, `must_visit[]` | never at `place` in a window; visits the place every full day |
| `needs` | `critical_fraction` + per-need `rules{floor, mean_min, restored_each_day}`; ranges 0..1 always checked |
| `smart_objects` | `must_use[]`, `min_uses_per_day{}`, `min_uses_weekdays{}`, `respect_hours/capacity/uses_per_day`, `check_effects`, `max_blocked` |
| `bridge` | `independence`, `probes[]`: `{id, at:"D1 17:40", go_to, expect:{nearby_has, nearby_lacks, npc:{place,object,doing,goal}}}` |
| `godot` | `parity`, `seeds` |

### What a run asserts
* **Guardrails**: 7 forged definitions (schedule at Jules, follow action, `never_seek_player:false`, stalking drive, home=player,
  follow tag, player affordance), 5 forged intents and 2 forged smart objects must all be REJECTED; no row, goal, plan or intent
  in any timeline mentions Jules/player (`PLAYER_RE`); in the bridge the NPC's trajectory is identical whether Jules chases it or not.
* **Routine / needs / objects**: as in the spec table. Object checks: used where it lives and for an advertised affordance, inside
  its hours, never above capacity, never above `uses_per_day`, `blocked` events, and effects applied (core mode, steady-state ticks).
* **Determinism**, **bridge protocol** (hello, schema, errors, stubs, TCP on 127.0.0.1), probes in-process and over TCP, and
  "bridge timeline == offline timeline".
* `--godot`: runs `godot/char_run.gd` headless on a throwaway project in `/tmp` (copy of `tools/agentic_npc_godot/addons`), builds
  the command via `../godot_headless`, compares per tick (place, goal, action, object, intent, needs within 0.003), asks the GDScript
  validator to reject the forged definitions, and re-runs the routine/needs/object checks on the GDScript timeline.
  **Skips (advisory, not a failure)** if Godot is missing or another Godot process is running (`pgrep godot`): do not fight a build.

## AgentBridge
The real bridge is `godot_slice/scripts/agent_bridge.gd` (`wbt-agent/1`, lock-step newline-JSON on 127.0.0.1:8765, `docs/design/agent_bridge.md`).
It drives and observes JULES; it does not move or report NPC brains, and no agentic NPC is wired into godot_slice yet. So
`charharness.bridge.SimAgentBridge` is an **adapter** speaking the same protocol on top of the headless sim of the package:

* real fields: `schema_version, step, sim_s, day, clock, minute, place, area, jules{pos,...}, nearby[], events, dialogue, done ...`;
  actions `hello reset observe places wait go_to talk/interact quit`; everything else answers `not_available`.
* **adapter-only**: `obs.x_npcs[]` (NPC place/goal/doing/object/needs/intent). Probes using `expect.npc` are skipped against a real bridge.
* **assumptions** (documented, change in `bridge.py`): gait speeds walk 1.8 / jog 3.2 / sprint 5.5 m/s, "nearby" radius 15 m, talk range 4 m,
  1 game minute = 0.5 s sim (DayNight 2 game-min/s), Jules starts at the first place of the world (`jules_start=` overrides).
* `BridgeClient` + `TcpTransport("127.0.0.1", 8765)` work unchanged against the real bridge: `client.go_to("pier_end")`, `observe()`.

## Python API
```python
from charharness import load_package, build_context, run_python, validate_package
from charharness.suite import run_suite
rep = run_suite("pkg", game_root="/workspace/college-hacker-game", seeds=[7], days=3)   # rep.ok, rep.failed, rep.markdown(), rep.to_json()
ctx = build_context(load_package("pkg")); tl = run_python(ctx, seed=7, days=3, mode="core")   # tl.rows, tl.events, tl.digest()
```

## Smart objects (kit feature used here)
Objects live in the world JSON (`objects[]`: `id, place, label, kind, engine_object, capacity, hours, uses_per_day, priority,
advertises[{affordance, needs{need: +rate/h}, mult{need: factor}}]`). See the kit README. Brains claim the best free object when an
action starts and release it at the end; plans are infeasible when an object-only affordance has no free object.

## Files
`charharness/{package,runner,checks,suite,bridge,bridge_checks,godot,cli,schemas}.py`, `godot/char_run.gd`, `examples/sample_char/`, `tests/`.
Licence: MIT (original work).
