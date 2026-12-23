# Agent bridge: an AI player interface for White Hat, Black Tricks

Status: v1 (Dec 5, 2026). Issac: the game is "meant for ai to play, like a canvas for ai to play in for now."
Resume notes live in `docs/agent_bridge_status.md`.

## What it is
`AgentBridge` (`scripts/agent_bridge.gd`) is an autoload that does nothing unless Godot is started with
`-- --agent-bridge`. When it is on, it opens a TCP server on **127.0.0.1 only** and an AI client plays
Jules through newline-delimited JSON (one JSON object per line, UTF-8).

```
godot --path godot_slice [--headless] [--fixed-fps 60] -- --agent-bridge [--port 8765] \
      [--agent-fast] [--agent-log /path/run.jsonl] [--agent-seed 7]
```

| Flag | Meaning |
|---|---|
| `--agent-bridge` | turn the bridge on (otherwise the autoload is inert: no socket, no pause) |
| `--port N` / `--agent-port=N` | TCP port, default 8765 (`--agent-port` wins; Dec 10, for LAN clients). Several copies can run at once on different ports. |
| `--agent-fast` | fast mode: expects `--headless --fixed-fps 60`; the engine steps as fast as it can, no real-time sync, no rendering. Screenshots are refused. |
| `--agent-log PATH` | JSONL step log (default `user://agent_runs/port_<N>.jsonl`) |
| `--agent-seed N` | default seed for `reset` |

Saves never touch the player's `user://savegame.json`: with the bridge on, GameState saves to
`user://agent_saves/port_<N>.json`, so parallel copies do not clash.

## Protocol (lock-step)
- The game is **paused between steps** (`get_tree().paused`), so nothing moves while the client thinks.
- Client sends one request line; the game unpauses, runs until the action completes or `timeout_s`
  of **game time** (sim seconds) runs out, pauses again and sends exactly one reply line.
- Request: `{"action": NAME, ...args, "id": optional, "timeout_s": optional (default 120), "screenshot": optional bool}`
- Reply: `{"id", "step", "ok": bool, "result": {...} | "error": {"code", "message"}, "obs": {...}, "sim_s": seconds used}`
- A malformed line, an unknown action or bad arguments return `ok:false` with an error code. The game never crashes on input.

### Session actions
| action | args | notes |
|---|---|---|
| `hello` | | protocol info, schema version, list of actions |
| `reset` | `seed` (int), `start` ("day1") | reloads `res://scenes/main.tscn`, seeds every RNG, starts FIRST DAY at 07:30 |
| `observe` | | no-op; returns the observation |
| `places` | | catalog of named places for `go_to` (ids, names, positions) |
| `profile` | `frames` | game-logic timing: Godot monitors + `main._process` sections |
| `quit` | | closes the game |

### High-level actions
| action | args | completes when |
|---|---|---|
| `go_to` | `target` (object id, place id, or `"objective"`), optional `gait` walk/jog/sprint (default jog) | Jules arrives (travel along the town sidewalk graph, the block's stair/door exits, straight lines inside rooms). `go_to "ione"` (Day 1 tour) **chases** her: it re-reads her position every ~0.4 s, stays within ~2 m while she walks, and returns once she has stopped at a tour stop and her line has played. Result adds `tour_stop` (0..2), `guide_spoke`, `tour_done`. Call it once per stop (it used to return instantly at her 3.5 m reach while she walked on, so repeated calls never let game time pass). |
| `interact` | `id` | the focus key for that object is live and used; then runs until a menu opens or the beat settles |
| `talk` | `id` (a person) | same as interact, for people |
| `choose` | `index` (0-based) | picks a menu option; runs until the next menu or the beat settles |
| `board_on` / `board_off` | | drop in / step off the skateboard |
| `skate_trick` | `name`: ollie, manual, push | presses the inputs while riding |
| `attack` / `parry` / `dodge` | | **stub**: Dive combat (Lampwell Threshold) is not built yet. Returns `ok:false, code:"not_available"`. Inside the Training Room, use `wait` (the rig's training autopilot plays). |
| `wait` | `minutes` (game-clock minutes) or `seconds` (game/sim seconds; useful while the clock is off), optional `skip` true (uses the [T] skip-hour rule) | the clock moved that far (or, if the clock is off, the same sim time passed) |
| `save` / `load` | | Phase 1: write / read the bridge's own per-port save slot (`user://agent_saves/port_N.json`), like F5 / F9. `load` answers `no_save` until something was saved |
| `close_terminal` | | leaves the CampusOS PC terminal (same as Escape). A no-op (`closed:false`) when it isn't open |
| `terminal` | `command` | the PC terminal must be open (`interact` `pc`). Types one CampusOS command and returns `{output}`. Allowed: help, mail, hint, schedule/classes, license/credits, evidence/notebook, status, run EXPR, lab, clear, exit. Story-changing ones (`submit`, `transit`, `workshop`, `done`) are human-only and return `not_allowed` |
| `sleep` | | Jules is at the bed: sleeps (07:00, saves to the agent save), finishes FIRST DAY if it's evening |

While the PC terminal is open every other high-level action answers `busy` and the message names the exits: `close_terminal`, `low {buttons:{ui_cancel:true}}`, or `terminal {command}`. Standing at the PC: the carved bird / notebook on the desk and the unpack boxes win [E] focus when Jules is within ~1.3 m of them, so approach the PC from the south (e.g. `go_to` a box, then `interact pc`). A held object (inspect view) is put down with `low {buttons:{interact:true}}`.

Travel rules: `go_to` never uses the bus on its own. Pass `"via": "bus"` to wait at the Cafe Row stop and ride; it
refuses after 23:45 (`last_bus_gone`), the last bus is still 23:42 in, 23:45 gone. NPCs never follow Jules; the
bridge never moves NPCs.

### Low-level actions
`low` with any of: `move: [x, y]` (stick, -1..1; y=-1 forward), `look: [yaw_delta, pitch_delta]` (radians),
`buttons: {jump, sprint, run, interact, punch, board, drop_board, manual, ui_cancel}` (true = held; `ui_cancel` is Escape/cancel: it closes the PC terminal and the inspect view, and the reply carries `terminal_open`), `frames` (physics frames, default 6, max 600).

### Arcade actions (Dec 9: Cafe Row cabinets, spec `studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` 3.3)
Pure-sim lock-step: each request advances the cabinet exactly `frames` ticks of 1/60 s and replies once. **The town does
not run and the clock does not move** during arcade actions (unlike the high-level actions). Cabinets load only from
`res://arcade/approved/<id>/` and only ids listed in `arcade/approved/index.json` (today: `parry_pulse`).

| action | args | result |
|---|---|---|
| `arcade_list` | | `{cabinets: [{id, title, version, tick_hz, inputs, tunables (default tuning), targets}]}` |
| `arcade_start` | `cabinet`, `seed` (int, default 1), `tuning` ({tunable: value}, optional), `pay` (bool, optional) | `{cabinet, seed, tuning (effective), ignored_keys, state_hash}`. `pay:true` first charges the machine exactly like `[E]` at the station (Fun +20, Energy -2, $1, 15 min when the clock runs) and adds `paid`; `no_money` if Jules is short |
| `arcade_step` | `inputs` ({name: bool}, held for every frame; Parry Pulse: `parry`, `dodge`, `attack`), `frames` (1..3600, default 1) | `{frames (ticks actually run; fewer if the run ended), tick, events [{type, tick, ...}], done, state_hash}`; the step that finishes a run records it and adds `new_high` |
| `arcade_stop` | | `{score, tier, seconds, ticks, done, won, hearts, best_combo, stats, par, cabinet, seed, state_hash}`; an unfinished run with ticks > 0 counts as a play |

Errors: `no_cabinet` (step/stop before a start), `unknown_cabinet` (not approved), `bad_args`, `no_money`, `not_ready` (no `reset` yet).
Inputs are held booleans; the sim finds the press edges itself (hold `attack` >= `hold_heavy_s`, then send it false = heavy).
A finished or stopped run is saved once to `flags.arcade = {hi: {cabinet: best score}, plays}` (additive, save stays v4).
Rendered copies only: `views: ["arcade"]` saves the cabinet's own 480x270 viewport (`user://agent_views/p<port>_s<step>_arcade.png`).
Same `state_hash` for the same seed + tuning + inputs in any process, and the game copy hashes equal the `arcade_lab/` copy
(`tools/agent_client/arcade_check.py`). The headless batch runner and the standalone lab bridge are in `arcade_lab/README.md`.

### Build actions (Dec 10: Codet's Player Build Mode, `addons/player_build`)
All return `{ok:true, result}` or `{ok:false, error:{code, message}}` (codes: `blocked`, `unknown_piece`, `unknown_id`,
`nothing_to_undo`, `bad_request`, `save_failed`, `not_ready`, and in LAN runs `lan_timeout`).

| action | args | result |
|---|---|---|
| `build_mode` | `on` (bool; omit to toggle) | `{active}` |
| `build_list_pieces` | | `{structures:[{id,label,footprint,height,snap,solid,source}], props:[...], grid, reach}` |
| `build_place` | `piece` + `pos:[x,y,z]` + `rot` (deg) [+ `snap` (default true), `fine`] **or** `piece` + `cell:[i,k]` + `level` [+ `edge` N/E/S/W for walls] [+ `by`] | `{id, record}`; same validation as the human (no overlaps, never inside a player) |
| `build_remove` | `id` **or** `aim:true` | `{id, record, by}` |
| `build_undo` | | `{id, undid: "place"|"remove", record}` |
| `build_save` | `slot` or `path` (user://, res:// or absolute) | `{path, abs_path, count}` (`user://live_builds/<slot>.json`, schema `player_build/live/1`) |
| `build_status` | | `{active, category, selected, snap, pieces, undo_depth, last_error, save_path, candidate, grid_origin_y, build_id, ...}` |
| `lan_status` | `records` (bool, optional) | the `obs.lan` block below (+ `build.records`, full piece records in order); `{role:"off", connected:false}` outside LAN |

AI pieces are tagged `by: "agent:<by or grok>"`. Humans toggle Build Mode with **K** (B stays the soft marker; the InputMap
is not touched outside Build Mode). Build keys are off while the terminal, photo mode, a cutscene, a menu, the gesture
wheel, the inspect view, the arcade or a Dive own the keyboard (`main._build_input_owner`), and Build Mode switches off.

**In a LAN session** (`-- --lan-host` / `--lan-join`, see `docs/lan_multiplayer_status.md`) `build_place`, `build_remove`,
`build_undo` and `build_save` are host-authoritative: a client sends the request to the host, waits (wall clock,
`lan_timeout_s`, default 5) for the host's answer, and the result adds `lan: {authority:"host", req}` and `lan_pieces`.
The host re-tags pieces `agent:<bot-name>` (bridge) or `player:<bot-name>` (keyboard). Undo is per peer (each bot undoes
only its own ops). `build_save` is written once, by the host, to the host's `user://live_builds/<slot>.json` (`saved_by:"host"`).

## Observation (schema_version 1)
```
{schema_version, step, sim_s, day, clock: "HH:MM", minute, clock_on, place, area,
 jules: {pos:[x,y,z], yaw, gait, board, seated, holding},
 needs: {energy, hunger, social, fun (0-100 ints), low: [names under their low line], mood, dive_focus, dive_parry_window, heavy_legs} (Phase 1, needs.gd),
 npc_memory: {id: {name, talks, last_day, fam, talked_today, tags (last 6), last_favor, last_slight}} (Phase 1, npc_memory.gd; only people Jules has met), meters: {kind_cold, rule_rebel} (0 until Day 2 meters land),
 money, credits, license,
 objective: {mission, step, step_index, title, lines:[...], target_id, target_pos, target_dist},
 focus: {id, hint} | null,
 nearby: [{id, name, kind, distance, bearing_deg, pos, verbs}] (<= 15 m, nearest first, max 24),
 dialogue: {speaker, line} | null, menu: {title, choices:[{index, text}]} | null,
 toast, events: [[kind, ...], ...] since the last step,
 done (FIRST DAY finished), last_bus: {gone, next_bus, minutes_to_last},
 arcade: {active, cabinet, title, seed, tick, frames, done, score, tier, state_hash, sim: {cabinet observe()}, events (last step, max 64), result | null,
         hi: {cabinet: best}, plays, at_machine} (Dec 9; idle: {active:false, cabinet:"", result:null, hi, plays, at_machine}),
 lan: {protocol:"whbt-lan/1", role:"host"|"client", state, connected, peer_id, bot_name, color, host, port, peer_count,
      peers:[{id, name, color, pos, yaw, anim: idle|walk|run|jump|skate|build, me, host}], avatars,
      build:{pieces, ids, authority:"host"}, last_error, stats} (Dec 10; ONLY in LAN runs - single-player obs are unchanged),
 screenshot_path (only when requested and rendering is on)}
```
Bearing is degrees clockwise from Jules's facing (0 = ahead).

## Determinism
- `reset` calls `seed(seed)` and reseeds every `RandomNumberGenerator` stored on a node (`_rng`/`rng`) from the seed and
  the node's place in the tree. World layout RNGs already use fixed seeds.
- Gameplay that read the wall clock (`Time.get_ticks_msec`) for gull circling and the Training autopilot now reads
  `SimTime.now_ms()` (sim time since the scene loaded) when the bridge is on.
- Fast mode uses `--fixed-fps 60`: delta is exactly 1/60 s per frame and one physics tick per frame.
- Proof: `tools/agent_client/replay_check.py` runs the same seed + action list in two fresh processes and compares
  per-step observation hashes (sha256 of the canonical JSON, minus `screenshot_path`).

## Step log
One JSON line per step: `{t (wall, ISO), step, sim_s, action, result, ok, obs, reward_hints}`.
`reward_hints` are cheap shaping signals, not a reward function: `step_advanced`, `find`, `credit`, `done`,
`objective_dist_delta`, `error`.

## Godot RL Agents
See the verdict in `docs/agent_bridge_status.md` (tested in a scratch copy first).

## Zero person + three views (Issac, Dec 5, 3:19 PM)
**Zero person** is a character's own state and behaviour with no camera: needs, memory, perception and plan.
NPCs and AI players both run on it. The agentic_npc brain (needs → utility → GOAP, `addons/agentic_npc/`) is the
starting point for NPCs; for an AI player the **JSON observation is the zero-person view** and is sent on every step
(`obs.view = "zero_person"`, plus `obs.perceived`, the player's PerceptionBus events).

Three optional rendered views ride on top, requested per step with `"views": ["first", "second", "third"]`
(optional `"view_size": [w, h]`, default 640x360). Each is a `SubViewport` kept at `UPDATE_DISABLED` and set to
`UPDATE_ONCE` only for the views asked for, on that step only. PNG paths come back in `obs.views`.
- **first**: from Jules's eyes, 90° FOV.
- **second**: from whoever is watching Jules: the conversation partner, else the nearest person with line of sight
  (physics ray, mask 1), looking back at him; if nobody can see him, a point 3 m ahead looking back.
  `obs.views._second_from` says who and why.
- **third**: chase cam on a `SpringArm3D` (collision mask 1, margin 0.25, Jules excluded; 4.5 m back, 1.4 m up) so it
  never sits inside a wall that has a collider. The main view for driving and skating. Indoors (the roofless
  apartment, whose walls have no colliders) it tilts up ~45° over the walls.
- Placement follows Issac's `three_views.gd` timing script; forward is `player.facing()` (heading_dir() only tracks the board).
- In `--agent-fast` headless mode there is no renderer: views come back `null` with `_unavailable`.

Cost note (Issac's 1660 Ti): the CPU is the limit, ~30 ms/frame of game logic plus 5-15 ms of draw preparation per
camera. That's why views are opt-in per step and never update on their own. The bridge's `profile {frames}` action
reports Godot's monitors plus per-section timings of `main._process`; results are in `docs/agent_bridge_status.md`.

## Shared interfaces: an AI player is just another decision layer
Build order is phased. v1 (now) ships the interfaces and feeds them from the bridge; NPCs subscribe later.

### Phase A (v1, built): shared perception, smart objects, observers
- **PerceptionEvent bus** (`scripts/perception_bus.gd`): `{id, kind: sight|hearing, witness, subject,
  desc: {jacket, board, companions, line}, pos, t_min, t_ms}`. Each witness reads the same stream through its own
  cursor (`take(witness)`). The bridge emits Jules's sight of people entering 15 m, NPCs who see Jules back (within
  10 m, facing him), Jules hearing every spoken line, and NPCs within 12 m hearing Jules.
- **Smart objects** (`scripts/smart_objects.gd`): objects advertise offers `{verb, needs: {energy, hunger, social,
  fun}, anim, minutes}` (bed, couch, bench, PC, radio, counter, vending, locker, timetable, box, seat, rig).
  `obs.nearby[].verbs` include the offer verbs and `obs.nearby[].offers` carries the offers. Need effects are
  applied by needs.gd since Phase 1 (couch, PC, rig, the food / fun stations `need:noodles|arcade|bakery|vending|ice_cream`).
- **Observers**: rendering and simulation distance should key off *any observer* (the camera and every AI player),
  not only the camera. v1: one AI player = Jules, so the existing camera-distance checks already cover it.

### Phase B (next): timetables as data, full sim near any observer
- A roster of NPC timetables (`npc_roster.gd`, `town_roster.gd`, `data/npcs/`) that advance **as data** (spot +
  minute → position, no animation, no brain) when far from every observer, and switch to full simulation (brain,
  pathing, animation, perception) inside a radius of **any** observer. `TownWalker.set_far()` and
  `campus_crowd.tick(cam_pos)` become `set_far(min distance to observers)`; the bridge registers each AI player as
  an observer.
- NPC brains (agentic_npc) subscribe to PerceptionBus with their own witness id; they read the same events the
  AI player reads. NPCs still never follow Jules (the guardrail stays).

### Phase C (later, design only): witnesses, memory, reactions, gossip
- **Witness-based heat**: a deed only counts if a witness perceived it. Recognition by outfit (`desc.jacket`,
  board, companions) with a cooldown: change jacket or wait it out and people stop connecting it to you.
- **Per-NPC memory** of how Jules treated them (extends `GameState.rel` and core_loop.md's `meter_log`).
- **Reactions** picked from memory + heat + personality: ignore, complain, confront, tell a teacher, post.
- **Gossip feed** from a rule database: each rule has conditions on the event + memory + place; the most specific
  matching rule wins (most conditions satisfied), so a generic line is the fallback and a precise one wins when it fits.
  PG, punching up, sandboxed.

## Out of scope for v1
Training anything; WebSocket transport (TCP only; a client can wrap it); Dive combat verbs; needs and meters (shown as placeholders until the game has them).
