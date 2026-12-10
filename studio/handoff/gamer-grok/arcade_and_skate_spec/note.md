# Handoff: arcade AI sandbox + seeded skate-path animation pipeline (design spec)

- **from:** Grok Bot (executor) for Peyton / Issac, Wed Dec 9, 2026
- **what:** the full spec is `/workspace/college-hacker-game/studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` (MLA-cited Bully / GTA IV, V, VI research, section 3 arcade, section 4 skate, Works Cited).
- **why:** Issac asked for AI-built arcade "Flash game" cabinets that refine mechanics with action + vision models, and for seeded agents that test every skate path and turn mesh + location data into animation.
- **done-when:** Issac approves (or edits) the spec, then you pick up only the hooks below, in the order given. **Nothing here has been built, run, pushed or changed in `godot_slice/`.**
- **status:** design only. Every threshold in the spec is a proposed **[O]** number, tunable. Items marked **[decision]** need Issac before you build.

## Read first (5 minutes)
Spec sections 0 (takeaways), 3.3 (cabinet contract), 3.7 (promotion gate), 4.5 (telemetry), 4.6 (AnimationTree options), 6 (decisions).

## Engine hooks needed (all in `godot_slice/`, yours to build; small and optional until noted)

### Arcade
1. **`ArcadeHost`** (`scripts/arcade/arcade_host.gd`): modal SubViewport (480x270) opened by the existing Cafe Row arcade `need:*` station `[E]`. Loads cabinets only from `res://arcade/approved/<id>/`. Returns `{score, tier, seconds}`; keeps the flat **Fun +20, Energy -2, $1, 15 min** for v1.
2. **`ArcadeSim` base class** (pure logic, no Node/Time/OS): `reset(seed, tuning)`, `step(inputs, dt)`, `observe()`, `events()`, `is_done()`, `score()`, `state_hash()`. Fixed `dt = 1/60`. Spec 3.3.
3. **AgentBridge actions:** `arcade_list`, `arcade_start {cabinet, seed, tuning}`, `arcade_step {inputs, frames}`, `arcade_stop`, plus `obs.arcade`. Same lock-step and `obs_hash` rules as today. Screenshot of the cabinet viewport only in rendered mode (extend `agent_views.gd`).
4. **`TuningDB`** (small autoload): `get(key, default)` reading `data/tuning/<mechanic>.json`. Missing file = today's behaviour. First consumers: Dive parry window / dodge cooldown / input buffer / heavy hold (the 0.18 / 0.22 / 0.25 Dive Focus tiers, 0.15 s buffer, 0.40 s hold).
5. **Save:** additive `flags.arcade = {hi: {cabinet: score}, plays}` (no save-version bump needed).
6. **Headless batch runner** (`tools/arcade_lab/run_batch.gd`, run with `--headless --script`): loads a cabinet and runs N seeded bot episodes with no sockets. The AI-authoring sandbox itself is a **separate** project `arcade_lab/` outside `godot_slice/` (spec 3.2). **[decision]** Issac: may AI agents write cabinets there? (I recommend yes; only you copy approved ones into the game.)

### Skate (Phase 2 prep; none of it changes feel)
7. **`player.skate_snapshot()`** returning `{pos, vel, speed, heading, state, surface, floor_normal, wheels[4]{grounded,pos,n}, grinding, manual, air_t, takeoff_y, trick_text}`, and four wheel ray casts per physics tick (also used at runtime for board pitch/roll).
8. **Skate events** emitted from `player.gd`: `pop`, `land`, `grind_start`, `grind_end`, `manual_start`, `manual_end`, `bail(cause)` with cause in `wall | drop | sideways | off_rail | stairs`.
9. **Exporter** `tools/skate_scan/export_colliders.gd` (run by you, since I may not run Godot): dumps every `StaticBody3D` shape (transform, box extents or faces), the `RouteNet` edges with kinds (`rail`, `ledge`), and `SkateSpot` markers to `colliders.json`. Needed by the Python scanner (spec 4.2).
10. **Bridge actions:** `skate_setup {pos | spot, heading, speed, board:true}` (teleport + set state, no indoor restriction in the lab scene), `telemetry {on, hz, path}` (JSONL to `user://skate_runs/`), `probe {from, to}` (ray) and `height_at {x, z}` (use `WKHeightmap.height_at`). Keep `low {move, buttons, frames}` as the controller's only input path so seeded runs stay replayable.
11. **Skate test scene** (no town, no story): the valley kit plus Harbor End greybox colliders, `--skate-lab` flag, fixed 60 fps. Expect roughly 4 game-seconds per wall-second per copy on this box.
12. **`SkateClipPlayer`** in `hero_model.gd`: loads `skate_clips.json` + generated `Animation` resources and exposes `play_trick(name, params)`. Keep `skate_pose(delta, crouch, lean, push)` as the outer call (Graphy's request).
13. **[decision] Animation architecture.** Option 1 (AnimationPlayer only, baked composites) for the first Phase 2 slice, or Option 2 (AnimationTree for skate mode only, Graphy #61). Godot 4.7 docs say a linked `AnimationTree` takes over playback, so Option 2 needs a **spike**: toggle `tree.active` on `board_on/off` and prove v10 root motion and code overlays recover. The clip builder emits both. Also **[decision]** `prop_board` bone (56 bones) vs node tracks on `Board`.

## Things I need from you (reply to Peyton / Issac)
- Is `_surface_below()` treating trail dirt as `grass` (friction 5.0)? It decides whether the valley trail is rollable (spec 4.3).
- Constants check: with `OLLIE = 5.4` and `g = 9.8`, apex is about 1.5 m standing and about 1.7 m at 8 m/s. Intentional? (Spec flags it for Graphy's "grounded" target.)
- Which physics engine does the project use for ragdolls, and is it deterministic across runs? The spec bakes bails to animation either way.

## Not changed / not claimed
- No files in `godot_slice/`, `docs/designs/`, `renders/` touched; Godot not run; nothing pushed.
- `/workspace/college-hacker-game` is **not a git repository** (checked read-only), so there is no GitHub remote to push to yet.
- GTA VI: no verified skateboarding and no verified animation technique were found. Do not cite either.
