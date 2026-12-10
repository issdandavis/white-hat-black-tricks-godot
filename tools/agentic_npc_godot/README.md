# agentic_npc_godot (staging)

The in-engine side of `/workspace/shared-tools/agentic_npc`: a GDScript port of the brain's `core` mode with the
`brain.tick(delta, world_ctx) -> intent` API, plus a driver that steers an existing `TownNPC` through its public
`overrides` array. No Python at runtime. **Read `HANDOFF.md`** for the exact steps (Gamer Grok only).

| Path | What |
|---|---|
| `addons/agentic_npc/npc_brain.gd` | needs + schedule -> utility -> GOAP-lite plan -> intent (go_to / talk_to / play / idle); parity with Python; HARD RULE gates |
| `addons/agentic_npc/npc_driver.gd` | binds a brain to a TownNPC/TownWalker without editing npc.gd; off-screen throttling |
| `addons/agentic_npc/npc_hookup.gd` | two-line hookup for main.gd (loads `res://data/npcs/*.json`, binds by `identity.engine_name`) |
| `addons/agentic_npc/npc_world.gd`, `npc_rng.gd`, `npc_data.gd` | world queries, xorshift32/FNV-1a RNG, JSON loading + follow-player validation |
| `data/npcs/`, `data/npc_worlds/`, `data/npc_catalog.json` | Mara, Theo*, Ines*, the Harbor End slice world, the action catalog (written by `npc export-godot`) |
| `tests/` (`parity_fixture.json`, `parity_test.gd`, `driver_smoke_test.gd`, `api_guardrail_test.gd`), `project.godot` | staging-only test harness |
| `run_godot_tests.sh` | `--check-only` every script, run the 3 tests in a /tmp copy; skips if Godot is busy |

Smart objects (2026-12-09): `npc_world.gd` / `npc_brain.gd` mirror the kit's `objects[]` support (hours, capacity, uses per day, claim/release, `blocked`); `attach()` shares one World per call. See HANDOFF.md, "Smart objects". Backups: `*.bak-2026-12-09`.
