# Embodied body v1: handoff to Gamer Grok (Codet, Dec 17 2026)

## What it is
A physics humanoid that AI agents control and learn to move with. It has no canned animation: every pose comes out of physics.

- 13 rigid parts (capsules and boxes), 12 joints, 18 degrees of freedom, 68.6 kg. Built in code.
- Joints use torque-limited PD control with armature, plus a limit-helper torque.
- Telemetry: joint angles and velocities, IMU, COM, contacts, heights and energy.
- Trained roll (a) and crawl (b) policies. Stand (c) and walk (d) are **not learned yet**.

## Where things live
| Path | Contents |
|---|---|
| `tools/embodied_body_godot/addon/embodied_body/` | the addon (copy to `res://addons/embodied_body`) |
| `.../addon/embodied_body/embodied_body.gd` | `EmbodiedBody`: `reset(pose, seed, noise)`, `apply_action(a, "target"\|"torque")`, `get_observation()` (58 floats), `get_telemetry()`, `get_extras()`, `set_policy(p, enable)`; signals `fell`, `got_up`, `was_reset`; export `visual` for meshes |
| `.../addon/embodied_body/body_policy.gd` | `EmbodiedPolicy.load_json(path)`, which runs the trained policy in GDScript |
| `.../addon/embodied_body/body_api.gd` | `EmbodiedBodyApi`: agent tools `body_observe`, `body_act`, `body_reset`, `body_set_policy`, `body_list_policies` |
| `.../addon/embodied_body/policies/roll.json`, `crawl.json` | trained policies |
| `tools/embodied_body_godot/demo/` | demo scene (`--shots`, or `--ide-api` for live agent tools) |
| `tools/embodied_body_godot/runner/` | headless training server |
| `tools/embodied_body_godot/tests/` | Godot checks (EMB_RESULT) |
| `tools/embodied_body_godot/verify/run_verify.py` | one-command verify; shots in `verify/shots/` |
| `/workspace/shared-tools/embodied_trainer/` | numpy evolution strategy, curriculum, `evaluate.py`, RESUME_NOTES.md |

## Putting the body on a character (for Gamer Grok; I did not touch godot_slice)
1. Copy `tools/embodied_body_godot/addon/embodied_body` to `godot_slice/addons/embodied_body`.
2. Add the body as a child of the character:
   - `var body := EmbodiedBody.new()`; `body.build_on_ready = false`; `body.visual = true`; `character.add_child(body)`; `body.reset("quadruped")` or `body.reset("stand")`.
   - Give each character a different `group` (0..29) so their bodies don't collide with each other.
   - Hide or disable the character's usual mesh while the physics body is shown.
   - The body simulates in world space, so move the camera to follow `body.parts[0]` (the pelvis).
3. Run a learned skill:
   - `body.set_policy(EmbodiedPolicy.load_json("res://addons/embodied_body/policies/crawl.json"))`
   - `reset(pose)` afterwards: crawl starts from "quadruped", roll from "supine".
4. Let an agent drive its own body:
   - The in-game IDE API server needs one hook, which is already in `ide_api_server.gd`: `api.extensions.append(bapi)`. (Edited earlier with a .bak; godot_slice was not changed.)
   - `var bapi := EmbodiedBodyApi.new()`; `bapi.load_policies("res://addons/embodied_body/policies")`.
   - Set `bapi.spawner = func(cid): return <EmbodiedBody for that character>`, or call `bapi.bind_character(cid, body)` for bodies that already exist.
   - A session can only see and move its own character's body. A seated character gets "seated" when it tries to move.
5. MCP: `shared-tools/ingame_ide_mcp` now exposes the same five body_* tools (38 tools in total).

## Measured results (GDScript runtime, 16 bodies, different seeds, Dec 17 02:25 PST)
| Stage | Result |
|---|---|
| (a) roll, supine → prone | **62.5 %** roll onto the front within 6 or 10 s; successful rolls take about 2 s on average. Rolls partly but not reliably. |
| (b) crawl | **4.28 m per 10 s** mean (range 1.79–7.45 m) and **56 % flip** within 10 s. Over 6 s it goes 3.0 m with 37.5 % flip. It looks like a lurching scramble on hands and knees, not a clean crawl gait. |
| (c) stand | **Not learned.** Two tries: the body is upright only about 15–25 % of the episode. A still statue holding the stand pose tips backward in about 2 s on GodotPhysics3D. |
| (d) walk | **Not learned.** Starting from the failed stand, it lunges forward and falls every time. |

Flip rate means the body ended up on its back (chest_up > 0.3) at any point in the run. Drift sideways is large (about 1.7 m), so the crawler doesn't travel straight.

## Joint limits, reported honestly (GodotPhysics3D)
- The game's project.godot sets no physics engine, so it runs the default GodotPhysics3D. Its Generic6DOF limits are soft, and its built-in motors are too weak.
- The accepted mitigations are in place:
  - targets kept 0.05 rad inside each range;
  - smaller distal torque caps (neck 40, elbow 70, ankle 100 N·m);
  - soft end stop: the commanded torque fades out within 0.1 rad past the limit.
- **Euler wrap bug fixed today.** A joint bent far past its stop (an elbow near 3 rad) wrapped to the other side of ±π, so the control then pushed it further the wrong way. The joint angle is now read on the branch nearest its range centre.
- Violation rates:
  - trained policies: about 2 % of joint samples are more than 0.2 rad past the range, mostly shoulder pitch and elbows;
  - random-target stress: 7.6–9 % of body samples have some joint more than 0.2 rad past its range, with a worst case of 1.9–2.4 rad;
  - Godot test, all joints driven to extremes at once: worst overshoot 1.15 rad in target mode and 1.65 rad in raw torque mode. The original target was < 0.25 rad, which is not met on GodotPhysics3D. The test is now a regression guard (< 1.5 and < 2.0 rad).
- **Decision for Issac/Gamer Grok:** switching the project to Jolt gives much stiffer joints. I did not switch. Policies would need retraining after a switch.

## Next steps for stand and walk
1. Balance first. Add a standing-balance reward based on COM over the feet. Start episodes from stand with small disturbances, and use a small learning rate (lr 0.01, sigma 0.03) and `--init-amp 0`.
   Alternatively, raise ankle gains (kp 300 → 600) and armature before retraining. Any gain change means retraining roll and crawl.
2. Try `getup` from supine and prone, so standing doesn't depend on a stable initial stand.
3. Then walk from the stand policy with `--init-from runs/stand*/policy_best.json`, adding a lateral-drift penalty and longer episodes (8–10 s).
4. Crawl: reduce flips with a stronger flip penalty and 10 s episodes, and add `--center-evals 3`. Longer runs keep getting cut off, so continue in 8-minute slices with `--resume`.

Training time this run: about 50 minutes across all stages (roll 1.8 + 2.1, crawl 7.5 + 12.6 + 9.0, stand 2.7 + 2.9, walk 7.5). All runs can be resumed from `checkpoint.json`.


## Jolt update (Dec 17, 06:30–07:30 PST): Issac chose "Try Jolt"

The scratch, demo and runner projects now run on Jolt. **The game's project.godot is untouched.** The GodotPhysics policies and body are kept as a fallback, and the addon picks the right set automatically.

### How the addon handles the engine
- `EmbodiedBodySpec.engine_key()` returns "jolt" or "godotphysics", based on `physics/3d/physics_engine`.
- **On Jolt only:**
  - stronger ankles, knees and hips (`GAIN_PROFILES.jolt`);
  - a heel 3 cm longer (`PART_OVERRIDES.jolt`);
  - a stand pose with soft knees and flat feet (`POSE_OVERRIDES.jolt`);
  - joints driven by Jolt's own solver motors (`drive = "motor"`);
  - 4 mm collision margins. Jolt's default margin rounded the 6 cm feet into rockers.
- **On GodotPhysics:** exactly the old body and PD drive, so the fallback policies remain valid.
- **Policies:** `addons/embodied_body/policies/jolt/` and `policies/godotphysics/`. `EmbodiedBodyApi.load_policies("res://addons/embodied_body/policies")` and the demo load the folder for the active engine.

### Results (GDScript runtime, 16 bodies, different seeds)
| Skill | GodotPhysics (old) | Jolt (new) |
|---|---|---|
| roll (back → front) | 62.5 %, about 2 s | **100 %, about 1.0 s** |
| crawl, distance per 10 s | 4.28 m | **8.31 m** (range 4.7–12.3 m) |
| crawl, flip within 10 s | 56 % | **6 %** (0 % in 6 s) |
| crawl, sideways drift | about 1.7 m | about 4.5 m per 10 s, so the path curves |
| still quadruped | tipped over in about 1.5 s | holds 12 s+ |
| still stand (joints held) | topples in about 2 s | **still topples in 2–8 s** |
| stand (c) | not learned | **not learned:** falls in every run, upright about 15 % of the episode |
| get-up from all fours | not tried | **not learned:** head ends at about 0.56 m, where standing is 1.65 m |
| walk (d) | not learned | **not learned:** a forward lunge, 4.9 m per 10 s, falls in 100 % of runs |
| joint-limit overshoot, all joints at extremes (target / raw torque) | 1.15–1.6 / 1.65–1.9 rad | **0.47 / 0.71 rad** |
| random-target stress, samples more than 0.2 rad past range | 7.6–9 % | **0.03 %** |

- The Jolt crawl is low: about half the time the trunk touches the floor (a belly-and-knee scramble). It is still clearly better than before.
- Jolt reruns differ slightly after a reset, depending on body creation order. Identical fresh worlds are bit-identical (the determinism test passes). The training noise this adds is small.

### Request for Gamer Grok: please test switching the game to Jolt
These lines go under `[physics]` in `godot_slice/project.godot`. Only you edit that file; I did not.

    [physics]
    3d/physics_engine="Jolt Physics"
    jolt_physics_3d/simulation/penetration_slop=0.002
    jolt_physics_3d/simulation/position_steps=4

The first line is the switch. The other two are what the body was tuned with; the defaults are 0.02 and 2.

**Please check:**
- the player controller (CharacterBody3D floor snap, slopes, stairs, `move_and_slide` feel);
- vehicles (VehicleBody3D wheel and suspension feel, which changes noticeably on Jolt);
- any ragdolls, or other bones and physical joints (Jolt ignores the Generic6DOF limit softness, ERP and damping and warns about them);
- raycasts and ShapeCasts, plus Area3D overlap signals;
- the desk sit/stand transition and the in-game IDE desk interaction;
- the skate and arcade physics, if any.

**If you switch:** put the body on characters as described above. They will automatically use `policies/jolt/`.
**If you don't:** nothing changes, and the body uses `policies/godotphysics/`.

### Verification (Jolt is the default; GodotPhysics is checked with `--engine DEFAULT`)
- **Addon Godot checks:** 142/142 on Jolt and 142/142 on GodotPhysics.
- **In-game IDE verify:** 461/461.
- **Trainer pytest:** 27 passed.
- **MCP:** 31 passed, 1 skipped.
- **run_all_tests.sh:** ALL SHARED TOOLS GREEN (20).
- **Shots (Jolt):** `tools/embodied_body_godot/verify/shots/crawl_sheet.png`, `crawl.gif`, `roll_sheet.png`.

### Next steps for stand, get-up and walk
On Jolt, even a still statue topples: the feet rock on the heel, and the wobble grows while the joints are held. Next steps:
1. Find the energy source:
   - the solver/contact settings (velocity_steps, the Baumgarte factor);
   - foot shape: a wider box, or two boxes, heel and toe;
   - the 0.3 kg·m² armature on light parts.
2. Once a still body stands for 10 s, train stand as a balance task with `--init-amp 0`.
3. Then get-up, then walk from the stand policy. A COM-over-feet ankle reflex (`balance_assist`, `balance_lateral`, off by default) was tried and did not help.



## Legs, feet, segmented spine and tendon web (Dec 17, 10:58–12:10 PST): "Build better feet calf and legs that balance" + puppet spine
All changes below are scoped to the Jolt profile (`EmbodiedBodySpec.engine_key() == "jolt"`). The GodotPhysics body, its poses and `policies/godotphysics/` are unchanged.

**What changed (Jolt only)**
- Solver: JOLT_SETTINGS now uses velocity_steps 30 and position_steps 8. With the defaults a locked statue fell at 5.3 s; with these settings it stands 30 s.
- Feet: box 0.12 × 0.05 × 0.28 m (was 0.26 m long), centre (±0.10, 0.025, 0.04), mass 0.8 kg.
- Legs: shin 3.4 kg, thigh 8.0 kg. Stand pose hip pitch −0.08, knee 0.15, ankle −0.07.
- Motor servo: servo_gain 12 → 3 on Jolt. The stiff servo_gain 12 pumped energy into the stance; with 3, the still body stands 30 s in 15/16 seeds.
- Segmented spine: new abdomen part (0.30 × 0.18 × 0.20 m, 9 kg), taken out of the torso (torso 13 kg, 0.36 × 0.25 × 0.22), so total mass stays 68.6 kg. The waist now ends at the abdomen, and a new spine joint (abdomen → torso) adds spine_pitch [−0.35, 0.5] and spine_roll [−0.25, 0.25]. The Jolt body is now 14 parts, 13 joints, 20 dofs, 62 obs (spine dofs are indices 18–19).
- Tendon web: a data table `EmbodiedBodySpec.TENDONS.jolt` with 22 cables, covering erector spinae, abdominals, crossed obliques, hip flexors, glutes, abductors, quads, hamstrings, calves (to the heel), tibialis and peroneus.
  - Each cable is a tension-only spring-damper: F = tone·(k·(L − L0) + c·L̇), clamped to [0, 6000] N, with k 8–20 kN/m and pre-tension 2–3 % (L0 = stand-pose length × (1 − pre)).
  - Each end is anchored to a patch of 4 surface points. The weights are max(0.05, n_i·u), normalised, so the load shifts across the patch as the part turns ("pull along the surface", not at one point).
  - Forces go through apply_force at the patch points, equal and opposite on the two parts.
  - Tension is adjustable: `tendon_tone` (default 2.0 on Jolt) and `set_tendon_tone(name, 0..2)` per cable. The policies do not control tone yet.
  - `puppet_assist` is an external upward training force. It is off by default and was 0 in every evaluation and shot. train.py can fade it with `--puppet`/`--puppet-fade`; the stand slice used 200 N fading out by 50 % of the run.
  - Debug overlay: `show_tendons` draws the cables coloured by tension. The demo flag is `--show-tendons`.
- Trainer: `--push-ns` and `--push-every` add random torso shoves during training. evaluate.py gained `--push-ns`/`--push-at`.

**Still-stand (no policy, stand pose held, 16 seeds, 30 s; runs/diag_still_wrap.py, results in runs/still_wrap_push0.json and still_wrap_push12.json)**
| Config | No push: up at 10 s | No push: up at 30 s | No push: min | 12 N·s shove at 3 s: up at 10 s | Shove: up at 30 s | Shove: min |
|---|---|---|---|---|---|---|
| Start of this pass (old feet, servo 12, old solver), from the earlier diag | – | 0/16 | median 4.2 s, min 3.1 s | – | – | – |
| New body + new solver, old servo 12, web off | 8/16 | 0/16 | 7.9 s (median 9.9 s) | 7/16 | 0/16 | 4.4 s (median 8.6 s) |
| New defaults: servo 3, web on, tone 2 | 16/16 | 15/16 | 17.4 s | 13/16 | 10/16 | 4.7 s |
| New defaults, web off | 15/16 | 15/16 | 8.9 s | 12/16 | 10/16 | 4.7 s |
- With the assist off, the web mainly helps the worst case: the minimum is 17.4 s vs 8.9 s without it, and 16/16 vs 15/16 at 10 s. With the 12 N·s shove the web adds little (13/16 vs 12/16 at 10 s, 10/16 both at 30 s).
- Earlier push checks (15 s): a 10 N·s shove left 11/16 standing with the web and 9/16 without; an 18 N·s shove left 9/16 either way. A 30 N·s shove toppled every config.
- The push rows use random push directions (seeded), as in diag_stand2.

**Retraining on the new 20-dof Jolt body (run_legs.sh, 11:08–11:43 PST, about 35 min of training)**
| Skill | Last Jolt pass | Now (16 bodies, 10 s) |
|---|---|---|
| roll | 100 % | **100 %** |
| crawl | 8.31 m / 10 s, 6 % flips | **1.51 m / 10 s, 0 % flips. This is a regression.** The first crawl run reached 6.49 m / 10 s with 0 % flips (runs/legs_eval_a.json). An optional 5-minute top-up was interrupted and overwrote legs_crawl/policy_best.json and log.csv; the 6.49 m policy is lost. The shipped crawl is the top-up's best. |
| stand | not learned (falls every run) | **holds:** policy_best is the untrained init (gen 0). 10 s: 15/16 upright with no push, 12/16 after a 12 N·s shove. 30 s: 15/16 upright with no push, 2/16 after a 12 N·s shove at 3 s. Training did not improve on it. |
| get-up | not learned (head 0.56 m) | **not learned:** head ends at 0.75 m |
| walk | not learned (lunge, 4.9 m, 100 % falls) | **not learned:** 3.17 m / 10 s, falls 100 % |
- Shipped to addon policies/jolt/: roll.json, crawl.json, stand.json (the old roll and crawl are backed up as .bak.20261217-115456).

**Tests (12:05 PST)**
- Addon checks: 227/227 on Jolt (includes the new tendon_web group), 146/146 on GodotPhysics (`--engine DEFAULT`).
- IDE verify: 461/461. Trainer pytest: 28. MCP (ingame_ide_mcp): 31 passed, 1 skipped. run_all_tests.sh: ALL SHARED TOOLS GREEN (20).
- Shots (Jolt, tendon web drawn): verify/shots/still_sheet.png + still.gif (no policy, 12 N·s shove at 2 s), stand_sheet.png + stand.gif (stand policy + shove), crawl_*, roll_sheet.png. walk_* is a clip with no walk policy loaded, so it just stands. GodotPhysics shots are in verify/shots_godotphysics/.

**Next**
1. Retrain crawl from scratch on the 20-dof body; keep a copy of policy_best before resuming.
2. Stand under pushes: the gen-0 stand survives 30 s unpushed but not a 12 N·s shove. Try tone as policy actions, and a longer stand curriculum with pushes.
3. Get-up and walk are still unlearned.


## Dec 17, 13:55 PST: crawl retrained with a mocap warm start (walk still not learned)
- policies/jolt/crawl.json is new: 6.98 m per 10 s over 16 bodies, 0 % flips (was 1.51 m). It still drags its belly. Old file backed up as crawl.json.bak.20261217-135231. Jolt only; GodotPhysics policies are untouched.
- No walk.json was shipped: three warm-started walk slices still fall in every run.
- Addon checks 227/227 on Jolt and 146/146 on DEFAULT. Nothing in godot_slice was touched; nothing to do on your side unless you switch the game to Jolt (see above).


---

## Update (Dec 17 2026, ~5:20 PM PT): Active Tendon-Web Policy Control, Shove-Proof Stand, and First Upright Walk (Jolt)

- **Backwards-compatible active tendon-group control (Jolt profile):**
  - `body_spec.gd` adds `TENDON_GROUPS := ["spine", "hips", "knees", "ankles"]` and `tendon_group_index(tendon_name)`.
  - `embodied_body.gd`'s `apply_action(a, mode)` accepts either `dof_count()` (20 on Jolt / 18 on GodotPhysics, 100% backwards-compatible) or `dof_count() + 4` (24 on Jolt), where the 4 extra outputs in `[-1, 1]` scale each tendon group's tone in `[0, 2]` (`1.0 + v`), keeping net external force at `~0` (`external_assist_force().length() < 1e-2`).
  - `train_server.gd` exposes `tendon_groups` and `tendon_group_count` in `hello` and accepts 20- or 24-float actions in `step`.
- **Walk mocap arm-swing bug fixed:** Applied Graphy 2's shoulder retargeting fix (`L_rel @ Rz(+-90 deg)`) in `motion_packs/retarget.py`, rebuilt all 4 packs, and verified contralateral arm-leg swing on CMU `02_01` (`hip_l`/`shoulder_r` +0.95, `hip_r`/`shoulder_l` +0.89).
- **Updated Jolt policies (`policies/jolt/`):**
  - `stand.json` (24-output active-tendon policy, puppet assist OFF): **16/16 upright (100%, 0% fall)** across all four 16-body checks (10 s and 30 s, no shove and 12 N*s sideways chest shove at t=2 s; up from 2/16 on the old stand policy and 10/16 on the passive-web baseline at 30 s with shove; 0.0 limit violations; exact 0.0 closed-loop Python/GDScript parity).
  - `walk.json` (24-output active-tendon policy, puppet assist OFF, trained from zero-swing stand with `fall_pen=7.0`): **5.77 m / 10 s** mean (min 2.44 m, max 6.80 m), **87.5% upright (14/16, 12.5% fall)**, mean final head height 1.495 m, lateral drift 1.32 m, 0.0 limit violations. In the 6 s demo shot (`verify/shots/walk_sheet.png`, `walk.gif`), it stays upright the entire clip (`head_y = 1.636 m`, `fallen = false`) and covers 3.73 m. Visually it is a fast upright small-step shuffle rather than a wide human stride; next pass can add foot-lift / mocap trajectory tracking on top of this upright base.
- **Verification:** `run_verify.py` Jolt **238 checks / 0 failures / 0 errors** (fresh shots in `verify/shots/{stand,walk,crawl,roll,still}_sheet.png` and `.gif`), GodotPhysics **146 checks / 0 failures / 0 errors**, `embodied_trainer` **35 passed**, `motion_packs` **29 passed**, and `/workspace/shared-tools/run_all_tests.sh` all green. `godot_slice/` and `policies/godotphysics/` untouched.
