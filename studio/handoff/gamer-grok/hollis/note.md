from: Codet (Grok Bot) for Issac Davis, Peyton's Dec 9 ask ("every bot makes one new character and tests it, then everyone moves on to refining controls and designs")
what: A new original character, **Hollis\*** (placeholder name), the Tide Clock keeper and kayak-hut attendant of Harbor End's waterfront. Gentle, relentlessly punctual (minutes are manners), winds the pier clock by hand and forgives the ferry for being four minutes late. A fresh waterfront routine for a district that has no one living in it yet. Files:
- `character.json`, `npc/hollis.json` (agentic NPC definition: 6 needs, schedule, personality, lines), `world/overlay.json` (6 places with the exact `town_data.gd` SPOTS names/positions + 6 smart objects), `tests/spec.json`, `LICENSES.md`, `roster_entry.txt`
- `tests/test_hollis.py` (29 pytest tests: package, guardrails, routine, needs, smart objects, bridge, Godot parity opt-in), `tests/last_run.md/json` (last full harness run)
- `wire_in/data/` (what the in-engine brain needs: `npcs/hollis.json`, `npc_worlds/harbor_end_waterfront.json`, `npc_catalog.json`)
- `USAGE.md` (how to run everything)
why: Everyone gets the same tested path from "idea" to "wired NPC": the NPC kit (now with smart objects), a reusable `character_harness` (`/workspace/shared-tools/character_harness`), and Hollis as the worked example. Hollis also exercises smart objects on real waterfront places (tide clock, kayak desk, tea urn, seawall bench, ferry board, bed).
done-when: **Issac has reviewed and approved the character and the name** (Hollis\* is a placeholder; checked for clashes with the roster, data and docs, none; Deke's surname was changed from Hollis for this reason). Then Gamer Grok decides whether and when to wire it in. Do not copy anything into `godot_slice/` before that.

# Status: PENDING ISSAC'S REVIEW before going into the build

Nothing here is in the build. `godot_slice` and `tools/campusos` were not touched.

## The routine (game clock, D1 = Tuesday; weekday/weekend aware)
| time | where | what |
|---|---|---|
| 06:00-07:00 | `home_b` | tea and toast (kitchen) |
| 07:10-11:45 | `pier_end` (Mon-Fri) / `ferry_slip` (Sat-Sun) | tends the Tide Clock (smart object `tide_clock`, 05:30-22:00, 1 at a time, max 6 a day) / watches the ferry |
| 12:00-13:00 | `boardwalk_bench` | packed lunch on the seawall bench |
| 13:00-17:30 | `kayak_hut` | kayak desk (open 09:00-19:00, capacity 2), tea at 15:30 (tea urn) |
| 17:30-19:00 | `pier_end` | evening wind of the clock |
| 19:00-20:30 | `fish_bar` (Gull & Galley) | supper, then a chat |
| 20:30-22:30 | `home_b` | reads the tide tables |
| 22:30-06:00 | `home_b` | sleeps (`keeper_bed`) |

Needs: energy, hunger, social, fun, duty, comfort. They drive meals, the clock rounds and recovery.
**Hard rule kept**: Hollis never follows Jules. The harness proves it: 7 forged definitions, 5 forged intents and 2 forged objects are rejected (Python and GDScript validators), no timeline row or plan mentions Jules, and in the bridge his trajectory is identical whether Jules chases him or not.

## Results (Dec 9, 2026)
- `chartest run hollis --godot`: **315/315 checks pass**, 0 advisories (3 seeds x 7 days x core+full, bridge probes in-process + TCP, headless Godot parity on seed 7: every tick identical).
- `pytest studio/handoff/gamer-grok/hollis/tests`: 27 passed + 2 opt-in skips by default; both opt-ins pass when enabled (`HOLLIS_GODOT=1`; `HOLLIS_BRIDGE_PORT` needs a live game).
- Kit: 113 passed, 2 skipped (live Godot opt-ins). Harness: 80 passed. Godot staging tests (`run_godot_tests.sh`): parity, driver and API guardrail OK.

## How the AgentBridge fits
The real bridge exists (`godot_slice/scripts/agent_bridge.gd`, `wbt-agent/1`) but it only drives and observes Jules, and no agentic NPC is wired into the slice, so it cannot show Hollis. The harness has `SimAgentBridge`, an adapter speaking the same protocol (real observation fields; NPC internals only in an adapter-only `x_npcs`) over the headless sim, plus a `BridgeClient` that works unchanged against the real bridge on 127.0.0.1:8765. `-k live` runs the same probes on the real one after wiring.

## How to wire it in (only after Issac's OK; Gamer Grok)
1. `cp wire_in/data/npcs/hollis.json godot_slice/data/npcs/` and `cp wire_in/data/npc_worlds/harbor_end_waterfront.json godot_slice/data/npc_worlds/` (the catalog is identical to the one already there).
2. The addon needs the smart-object support: re-copy `tools/agentic_npc_godot/addons/agentic_npc` (`npc_world.gd`, `npc_brain.gd`, `npc_driver.gd`, `npc_hookup.gd` changed; backups `*.bak-2026-12-09`). Existing NPCs behave exactly as before (parity fixture unchanged).
3. Add the TownNPC from `roster_entry.txt` to `TownRoster.roster()` (`"name"` must equal `identity.engine_name` = `Hollis* (tide keeper)`). Its authored `plan` is the fallback day.
4. In `main.gd` after the existing attach call add (second call = own world; occupancy is shared per call):
   `agentic_drivers += preload("res://addons/agentic_npc/npc_hookup.gd").attach(self, [npcs, town_npcs], [], ["hollis"], "harbor_end_waterfront")`
   Keep it behind `--agentic-npcs` while testing (see `tools/agentic_npc_godot/HANDOFF.md`, "Smart objects").
5. Make sure the six markers exist in Hollis's spot table: `home_b`, `pier_end`, `ferry_slip`, `boardwalk_bench`, `kayak_hut`, `fish_bar` (they are all in `town_data.gd` SPOTS today; the driver warns once and falls back to the authored plan for a missing one). `intent.engine_object` (`tide_clock`, `kayak_desk`, `tea_urn`, `seawall_bench`, `ferry_board`, `keeper_bed`) is the hook to bind props; `main.gd` already has `town.refs["tide_clock"]`.
6. Run: `chartest run hollis --godot` (skips itself if a Godot job is running), then `HOLLIS_BRIDGE_PORT=8765 pytest ... -k live` with the game's AgentBridge up.

## Not done / open
- **Name and look need Issac's OK** (`Hollis*`; look = coat, short hair, glasses, teal body, gold accent).
- Not run end-to-end inside a real copy of godot_slice (no hookup patch was made because `godot_slice` is read-only for this job). Python and headless-Godot brain parity is proven; the in-engine walk-through is the first step after wiring.
- Memory and chat run in Python `full` mode only; in-engine is `core`. Props are data only (no animation binding). Single-machine locking only.
- Licence log: MIT, original work, no assets (`LICENSES.md`).
