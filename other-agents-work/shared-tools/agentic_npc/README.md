# agentic_npc

Data-driven **agentic NPC brains** plus **NPC dev tools** for agents and designers: scaffold an NPC from an
archetype, validate it, simulate a day headless, ask *why* it chose something, and diff behavior between
versions to catch regressions. Python 3.9+, standard library only. Built for *White Hat, Black Tricks*
(Godot 4.7) first, but nothing in the package is game-specific: the game content lives in `examples/whbt/`
and the built-in toy world JSON.

## How a brain thinks (one tick = 10 game minutes by default)

```
perceive ──> remember ──> pick a goal (utility) ──> plan (GOAP-lite) ──> act
 who's here,   short-term     needs + schedule        cheapest chain of      apply need effects,
 world events  ring buffer,   + personality + drives   actions + places       say a line
 (rain, the    long-term      + memory + seeded        (buy_food -> eat,
 player)       facts w/ decay  jitter                   travel costs)
```

* **Needs** (`energy hunger social fun duty comfort`, 0..1) decay every tick. **Goal score** for a need =
  `weight x (1-need)^2 x trait_mod x drive_mult` (+ memory bonus + inertia + jitter). Extraversion scales
  *social*, openness *fun*, conscientiousness *duty*, neuroticism *comfort*.
* **Schedule** blocks are a goal that competes with needs (agentic, not a lock): `adherence x (0.55 + 0.35 x
  conscientiousness) x priority`. A starving barista leaves the counter; a mildly peckish one doesn't.
* **Planner:** uniform-cost search over `(place, facts)` using only goal-relevant actions; moving is implicit
  and costs travel time. Respects opening hours, private homes, and `schedule_only` actions.
* **Execution** is behavior-tree-like: interrupts on a critical need, on a schedule change, or a periodic
  reconsider with hysteresis. `commit` actions (sleep) only yield to a near-zero need.
* **Memory:** short-term ring buffer; long-term keyed facts with importance + strength, decay, forgetting,
  eviction; definition `knowledge` seeds it. Memories nudge goal scores (`need_hint`) and steer social actions
  toward places where liked NPCs are usually seen. Periodic **reflection** writes a summary fact.
* **Determinism:** every NPC has its own xorshift32 stream seeded from `seed:npc_id` (FNV-1a), so the same
  seed gives the same log byte-for-byte, regardless of input order. Dialogue uses a separate stream, and lines
  never feed back into decisions, so swapping in an LLM cannot change behavior.
* **Modes:** `core` = needs/schedule/planner only (exactly what the Godot addon runs; parity-tested). `full`
  (default) = core + perception, memory, chat partners/relationships, world events, lines, reflection.
* **HARD RULE (Gamer Grok): NPCs never follow Jules (the player).** `npc validate` fails any definition that could
  produce a follow-player goal: a schedule place / home / start place that is the player (`player`, `jules`...),
  follow/chase/stalk/tail/seek/pursue actions, tags or drives, custom actions whose affordance or facts point at the
  player, `guardrails.never_seek_player: false`, or a world place named `player`. Planner output goes through
  `validate_plan()` and intents through `check_intent()`; the runtime raises `GuardrailViolation`. The GDScript
  addon enforces the same rules (`npc_data.check_definition`, `npc_brain.validate_plan/check_intent`). The player
  can be *perceived* (`player_present` world events) and reacted to with a line, never followed.
* **Game intents:** `NpcBrain.intent(nearby)` (and `simulate(..., record_intents=True)`) gives the same
  `go_to(marker)` / `talk_to(id)` / `play(gesture)` / `idle` the in-engine `brain.tick(delta, world_ctx)` returns;
  the parity fixture checks both match tick by tick.
* **world_build contract:** `list_archetypes()` (key `archetype_id`) is stable; world_build refers to NPCs as
  `<archetype>[.<variant>]` (`student.skater`). `parse_archetype_ref()` splits them and
  `npc new --archetype student.skater` stores `"variant": "skater"`.
* **Game names:** world place ids / `engine_spot` are godot_slice marker names, `area` is the `town_data.gd`
  `DISTRICTS` zone; tests check both against the game scripts (read-only).

## Smart objects (new)
Props that advertise what they offer, so an NPC's day is tied to real things in the world (the tide clock, the kayak desk, a bed).
In the world JSON (`agentic_npc/data/world.schema.json`):
```json
"objects": [{"id": "tide_clock", "place": "pier_end", "label": "the Tide Clock", "engine_object": "tide_clock",
             "capacity": 1, "hours": ["05:30", "22:00"], "uses_per_day": 6, "priority": 1,
             "advertises": [{"affordance": "tide_clock_service", "needs": {"duty": 0.1}, "mult": {"duty": 1.5}}]}]
```
* An object adds its affordances to its place. If the place does not afford it by itself, the object **gates** the action
  (`object_only`): no free object => the plan is infeasible and the schedule block falls back (never a silent no-op).
* `capacity` (default 1) = simultaneous users, `hours` = open window, `uses_per_day` = cap per game day; counters are runtime
  state (`World.reset_runtime()`, `World.set_time(day)`; the sim and the brains do this for you).
* A brain claims the best free object (priority desc, then id) when an action starts and releases it at the end or when
  interrupted. A lost race emits a `blocked` event. `needs` adds an extra rate per hour while using it, `mult` scales positive rates.
* Events: `use_object`, and `act`/`act_end` carry `object`; intents carry `object` and `engine_object` (so the game can bind a prop);
  snapshots carry `object` only when set (old logs/parity fixtures are unchanged).
* The GDScript brain mirrors all of it (`npc_world.gd`, `npc_brain.gd`); the parity test still passes.
* Test a whole character against it with [`../character_harness`](../character_harness/README.md).

## CLI

```bash
cd /workspace/shared-tools/agentic_npc          # or call ./npc by absolute path; python3 -m agentic_npc also works
./npc archetypes                                 # barista, bus_driver, jogger, librarian, neighbor, shopkeeper, student
./npc new --archetype barista --id benji --name "Benji*" --param home=home_a \
          --set personality.traits.extraversion=0.9 --world builtin --out /tmp/benji.json
./npc validate examples/whbt --world builtin --strict        # 0 ok · 1 invalid · errors carry JSON paths
./npc simulate examples/whbt --seed 7 --hours 24 --log /tmp/day.json --md /tmp/day.md
./npc inspect /tmp/day.json --npc mara --at "D1 12:05"       # score breakdown of every candidate goal
./npc inspect /tmp/day.json --npc mara --list                # every decision + winning margin
./npc diff /tmp/before.json /tmp/after.json --threshold 10   # exit 1 if any time share moved >= 10 pp
./npc schema [--world] [--print]                             # JSON Schema path/contents
./npc export-godot --defs examples/whbt --out /workspace/college-hacker-game/tools/agentic_npc_godot
#   -> data/npcs/*.json, data/npc_worlds/<world>.json, data/npc_catalog.json, tests/parity_fixture.json
./npc simulate examples/whbt --llm-cmd "llama-cli -m model.gguf -n 40 --simple-io"   # optional local LLM lines
```

Exit codes: `0` ok · `1` validation failed / diff found shifts · `2` bad input (missing file, bad args, file
exists without `--force`). Overwriting with `--force` always keeps a `.bak-YYYY-MM-DD-HHMMSS` copy.

**Tuning loop for agents:** simulate (baseline) -> edit the JSON -> `npc validate` -> simulate (same seed) ->
`npc diff` (what moved?) -> `npc inspect --at` (why?). Keep seeds fixed when comparing.

## Python API (stable; world_build imports this)

```python
import sys; sys.path.insert(0, "/workspace/shared-tools/agentic_npc")
from agentic_npc import (SCHEMA_PATH, SCHEMA_VERSION, load_schema, load_definition, load_definitions,
                         validate_definition, instantiate_archetype, list_archetypes, World, simulate)

w = World.load()                                     # builtin harbor_end_slice, or World.load("my_world.json")
npc = instantiate_archetype("librarian", "ines2", "Ines 2*", params={"home": "home_a"}, world=w)  # validated dict
issues = validate_definition("some.json", w)         # [Issue(path, message, severity)], never raises
log = simulate(load_definitions(["examples/whbt"], w), w, ticks=144, seed=7)
```

* **NPC definition schema:** `agentic_npc/data/npc_definition.schema.json` (draft 2020-12, `schema_version: "1.0"`):
  `identity`, `personality.traits` (Big Five 0..1) + quirks, `needs`, `drives`, `schedule`, `relationships`,
  `knowledge`, `dialogue.style` + line pools, `actions.allowed` (+ custom actions), `guardrails`, `tuning`.
* **World schema:** `agentic_npc/data/world.schema.json`: places (`pos [x,z]`, `affords`, `hours`, `indoor`,
  `private`, `engine_spot`) and timed events. Affordances like `work:{job}`, `food_counter`, `bed`, `hangout`
  connect actions to places (see `data/catalog.json`).
* Validation = the schema (checked by a bundled zero-dependency validator, cross-checked with `jsonschema` when
  installed) + semantic checks (unknown actions, overlapping schedule blocks incl. past midnight, unknown
  template fields, whole-word taboo hits, home/job requirements, private homes, places/affordances in a world).

## LLM hook (optional)

`TemplateBackend` (default) is offline and deterministic. `LLMBackend(complete)` wraps any `fn(prompt) -> str`
you supply; `CommandLLMBackend("cmd args")` pipes the prompt to a local command. The prompt carries the
persona, style, catchphrases, taboo list and the rules (PG-13, punch up, never ask the player to follow, no
real-world hacking instructions). Output is trimmed to one line and `max_words`, taboo hits are rejected, and
any error falls back to templates. There are no provider SDKs or keys in this package.

## Files

| Path | What |
|---|---|
| `agentic_npc/brain.py` `planner.py` `memory.py` `dialogue.py` | the runtime |
| `agentic_npc/sim.py` `report.py` `inspect_log.py` `diff.py` `analysis.py` `cli.py` | harness + dev tools |
| `agentic_npc/data/` | schemas (incl. smart `objects`), action catalog, 7 archetypes, `worlds/harbor_end_slice.json` |
| `examples/whbt/` | Mara, Theo*, Ines* (from the design doc, writing drafts and the slice rosters) |
| `samples/` | a real seed-7 day: JSON log + markdown |
| `tests/` | pytest (unit, determinism, CLI, smart objects, Godot bridge sync; live Godot parity with `AGENTIC_NPC_RUN_GODOT=1`) |

Godot bridge (in-engine GDScript port of `core` mode, parity-tested):
`/workspace/college-hacker-game/tools/agentic_npc_godot/` (see its `HANDOFF.md`).

## Tests
`python3 -m pytest -q` (about 4 s). Live Godot check: `AGENTIC_NPC_RUN_GODOT=1 python3 -m pytest -q tests/test_godot_bridge.py`
or `/workspace/college-hacker-game/tools/agentic_npc_godot/run_godot_tests.sh` (skips itself if Godot is busy).

## Gossip pass (full mode, Dec 16 2026)

When a chat starts in `full` mode, the speaker now passes ONE fact from its long-term memory to its partner.
The fact rides on the first chat message of that chat as an optional `fact` field; later ticks of the same chat
send the plain `{to, from, tick}` message as before.

- **Which fact:** one with `shareable: true` (the default) that is still strong enough to retell. The pick uses a
  separate seeded stream `(seed, speaker, "gossip", tick, listener)`, so decisions and dialogue are not re-rolled.
  A speaker won't hand a fact straight back to the NPC it heard it from.
- **What the listener stores:** a new long-term memory with `told_by` (the speaker), `origin` (the first NPC that
  knew it), `hops` (speaker hops + 1; the original holder is 0) and `confidence` (speaker confidence x 0.6).
  Each transfer is logged as a `gossip` event, and the final snapshot lists heard facts under `heard`.
- **When it stops:** a fact held at `hops >= 3` is not retold, and neither is one whose next copy would have
  `confidence < 0.2`. With the 0.6 fade, a rumor reaches at most 3 hops (1.0 -> 0.6 -> 0.36 -> 0.216).
- **Already known:** the listener keeps its copy unless the incoming one has higher confidence. A first-hand
  memory (confidence 1.0) is never replaced.
- **Private facts:** `shareable: false` (e.g. Mara's `grandpa_bus`) is never picked and is refused on receipt.
- **Old memories** without these fields count as hops 0, confidence 1.0, origin = the holder.
- **Compatibility:** `core` mode and the Godot addon are unchanged. `simulate(..., gossip_enabled=False)` gives the
  old no-gossip full-mode behavior. Heard facts are normal memories, so they can shift the listener's memory
  bonus and social-place bias; full-mode logs therefore differ from the pre-gossip logs. `samples/` was regenerated with gossip on Dec 16, 2026 (the pre-gossip copies are kept as `samples/*.bak.*`).
- Rules live in `agentic_npc/gossip.py`; tests are in `tests/test_gossip.py`.
