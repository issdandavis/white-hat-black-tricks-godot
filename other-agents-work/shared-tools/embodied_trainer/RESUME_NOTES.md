# embodied_trainer resume notes (Codet, Dec 17 2026)

Status log, newest last. Times PST.

- Physics engine: game's project.godot sets none -> DEFAULT = GodotPhysics3D (verified: identical numbers to explicit GodotPhysics3D). Scratch project matches.
- GodotPhysics Generic6DOF motors/limits are too soft for a 68 kg humanoid. Fixes that worked: HingeJoint3D for the 7 one-dof joints,
  explicit implicit-PD torques (pd_coupling 1.0) with 0.3 kg*m^2 armature per part, extra one-sided limit torque, targets kept 0.05 rad inside range,
  distal torques cut (neck 40, elbow 70, ankle 100 N*m). Godot joint angles have the opposite sign -> limits mirrored (MOTOR_SIGN).
- Random-target stress (before the margin change): limit violations >0.2 rad in ~0.2-1.3 % of joint-steps, mostly shoulders/elbows.
- 01:25 first crawl run (runs/crawl, old torques, no margin): 198 gens, 7.5 min, best centre 3.4 m / 6 s but the centre flips often (lr 0.03 too high).
- 01:35 launched run_curriculum.sh (nohup, log runs/curriculum.log): roll2 -> crawl2 (init from runs/crawl best, lr 0.015) -> stand -> walk.
  Resume any stage: python3 train.py --stage <s> --out runs/<dir> --resume --gens N
- Next after training: copy best policies to addon/embodied_body/policies/{roll,crawl,stand,walk}.json, run evaluate.py (GDScript runtime),
  Godot tests (tools/embodied_body_godot/tests), demo + crawl_sheet.png, verify script, handoff note, README, run_all_tests.sh.
- Left to write: tools/embodied_body_godot/demo (shots + --ide-api live mode), verify/run_verify.py, README/LICENSE, live pytest, mesh visuals in EmbodiedBody.
- 01:36 roll2 finished: 70 gens, 1.8 min, best centre R 2.56; the centre flips between rolled and not rolled, so evaluate.py must confirm.
- 01:40 while crawl2 runs: wrote demo/ (shots and --ide-api), verify/run_verify.py, README and LICENSE (tool and trainer), and the visual meshes export.
  train.py has --center-evals K (best policy = mean of K seeds) and --set-lr. evaluate.py takes several policies and --stress-limits.
  Godot test updated for target_margin. pytest is at 27 passed.
- 01:48 crawl2 stopped by hand (SIGTERM, clean) at gen 253 after it plateaued: 12.6 min, centre progress about 1.5-2.2 m per 6 s.
- 01:48-01:51 stand: FAILED. Always falls, alive about 15 % (worse than a still statue, which tips backward in about 2 s; diag in runs/diag_stand.py).
- 01:51-01:59 walk (init from failed stand): lunges forward and always falls, so this is not walking.
- 02:01 run_curriculum2.sh (log runs/curriculum2.log): roll2 resume (4 centre seeds), stand2 (CPG amplitude 0, sigma 0.04, 4 s), walk2 from stand2.
  train.py has --init-amp and --target-margin (pose offset now matches the body's margin mapping).
- 02:08 stopped stand2 at gen 175 (2.9 min): stuck at statue level (alive about 25 %), so walk2 was skipped. Stand and walk are NOT learned.
- 02:10 roll2 latest: 62.5 % roll success over 16 seeds in 8 s, mean 2.2 s. Kept policy_latest; policy_best is a lucky gen-10 single seed.
- 02:15 limits: found Euler wrap. An elbow folded past its stop read as +3 rad, so the limit torque pushed it further in.
  Fixed with _unwrap() (branch nearest the range centre). Worst violation went from about 3.1 to about 1.5 rad; joint-sample rate past 0.2 rad is still about 2 %, mostly shoulder pitch (arm swung back) and elbows under load.
- 02:20 crawl2 best on the fixed body: 2.6 m per 10 s but flips in 94 % of 10 s runs. Fine-tuning runs/crawl3 (10 s episodes, 3 centre seeds, lr 0.01, 9 min).
- 02:18 crawl3 finished normally (budget), gen 128. It did not die in the 02:22 interruption.
- 02:25 final evaluation through the GDScript runtime (16 bodies):
  - crawl3 best (shipped as crawl.json): 4.28 m per 10 s, 56 % flip in 10 s; 3.0 m and 37.5 % flip in 6 s.
  - crawl2 best: 3.03 m per 10 s, 50 % flip in 10 s; 62.5 % flip in 6 s. crawl3 chosen.
  - roll2 latest (shipped as roll.json): 62.5 % roll success.
  - stress limits after the soft end stop: 7.6-9 % of body samples have a joint >0.2 rad past the range, worst 1.9-2.4 rad.
- 02:3x tests all green: embodied verify 136 checks / 0 failures, IDE verify 461 / 0, trainer pytest 27, MCP 31 passed + 1 skipped, run_all_tests "ALL SHARED TOOLS GREEN (20)".
  Handoff note: studio/handoff/gamer-grok/embodied_body/note.md
- NEXT for stand/walk:
  1. (optional) decide GodotPhysics vs Jolt.
  2. stand: python3 train.py --stage stand --init-amp 0 --sigma 0.03 --lr 0.01 --bodies 51 --center-evals 3 --seconds 6 --out runs/stand3 --max-minutes 8
     If it still fails, raise ankle kp 300 -> 600 in body_spec.gd (back it up first) and retrain roll/crawl too.
  3. getup: python3 train.py --stage getup --init-amp 0 --out runs/getup --max-minutes 8
  4. walk: python3 train.py --stage walk --init-from runs/stand3/policy_best.json --sigma 0.04 --lr 0.01 --bodies 51 --center-evals 3 --out runs/walk3 --max-minutes 8
  5. crawl: continue runs/crawl3 --resume with a stronger flip penalty if the curriculum is changed. Evaluate with:
     python3 evaluate.py runs/<d>/policy_best.json runs/<d>/policy_latest.json --seconds 10 --bodies 16 --compare-python --stress-limits

## Jolt pass (Dec 17, from 06:30 PST): Issac chose "Try Jolt"
- The scratch project (/workspace/embodied-body-check) now defaults to Jolt.
  - protocol.ENGINE comes from the EMBODIED_ENGINE env var, default "Jolt Physics"; use EMBODIED_ENGINE=DEFAULT for GodotPhysics3D.
  - JOLT_SETTINGS: penetration_slop 0.002, position_steps 4. The game is NOT touched.
- Addon picks settings per engine (EmbodiedBodySpec.engine_key()):
  - GAIN_PROFILES.jolt: stronger ankles, knees and hips.
  - PART_OVERRIDES.jolt: longer heel.
  - POSE_OVERRIDES.jolt: stand with soft knees and flat feet.
  - Jolt also uses drive="motor" (solver motors) and 4 mm shape margins.
  - GodotPhysics keeps the exact old body, so its fallback policies stay valid.
- Policies are now in policies/<engine>/ (godotphysics/ holds the old roll and crawl). EmbodiedBodyApi.load_policies uses the subfolder for the active engine.
- Still-body check on Jolt (runs/diag_still.py):
  - quadruped holds for 12 s+ in both drives (on GodotPhysics it tipped sideways in about 1.5 s);
  - stand still topples backward in 2-8 s, even with joints held to 0.05 rad (motor drive). The feet rock on the heel and the wobble grows.
  - A balance reflex was tried and did not fix it: balance_assist and balance_lateral exports, default off.
- 06:51 run_jolt.sh (nohup, log runs/jolt.log): jolt_roll (5 min), then jolt_crawl (9 min).
- 06:38-06:52 jolt_roll (5 min, 129 gens): 100 % roll in about 1.0 s. jolt_crawl (9 min, 167 gens): best = 8.31 m per 10 s, 6 % flip, drift 4.5 m.
  Both copied to addon policies/jolt/. GodotPhysics policies are in policies/godotphysics/.
- 06:54-07:12 run_jolt2.sh. stand: FAILED (best at gen 1). getup: FAILED, head ends at 0.56 m. walk: FAILED (lunge, 4.9 m per 10 s, falls 100 %).
- 07:20 all green: addon checks 142/142 on Jolt and on DEFAULT (run_verify.py --engine DEFAULT), IDE 461, pytest 27, MCP 31+1 skipped, run_all_tests green. New Jolt shots.
- NEXT (stand/walk on Jolt). Blocker: a still statue topples. Find the energy source:
  1. EMBODIED_ENGINE="Jolt Physics" python3 runs/diag_still.py '[{}]' 12   # baseline
  2. try JOLT_SETTINGS velocity_steps 20 and baumgarte 0.3 in protocol.py; armature 0.3 -> 0.05 (configure); feet as two boxes or wider.
  3. When stand holds 10 s: python3 train.py --stage stand --init-amp 0 --sigma 0.03 --lr 0.01 --bodies 51 --center-evals 3 --seconds 6 --out runs/jolt_stand2 --max-minutes 6
  4. then getup, then walk --init-from runs/jolt_stand2/policy_best.json (6-minute slices, --resume to continue).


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


## Dispersion / motion_packs warm start (Dec 17, 13:20–13:55 PST): crawl and walk on the 20-dof Jolt body
**How it works (new: warmstart.py, train.py flags, tests/test_warmstart.py)**
- `train.py --dispersion-goal G [--seed-pack a,b] [--seed-clip ID] [--seed-amp 0.5] [--seed-offset-blend 0] [--seed-freq F]`: jack_in(packs) -> Dispersion(goal).sample_seeds(ridge) -> reference clip (picked id, else top ridge clip) -> resample to control dt -> map q_ref into action space and atanh -> find the gait frequency (strongest shared Fourier peak 0.3–2.5 Hz) -> per-dof least-squares fit c + s·sin + k·cos -> CPG amp (scaled), phase, log-freq. Offsets stay on the stage start pose (blend 0). The MLP is untouched (last layer zero), so gen 0 plays the fitted mocap cycle open loop. Metadata goes to <out>/warm_start.json and policy meta.warm_start.
- `--stage-param KEY=VALUE` (repeatable) overrides stage reward params. Defaults unchanged; trainer pytest 33 (28 old + 5 new).
- No reference-tracking reward term was added (trainer_bridge.trajectory_tracking_reward is still unused). Puppet assist was 0 in every run, eval and shot.
- Scripts: run_warm.sh, run_warm2.sh. Logs runs/warm.log, runs/warm2.log. Evals runs/warm_eval_*.json.

**Crawl** (goal crawl, packs tactical_fps+locomotion, clip 111_03 "Crawling"; ridge seeds 111_06, 111_03, 127_29, 127_13). The 111_03 fit is weak (mean r2 ~0.25, fitted 0.30 Hz), so frequency was overridden to 1.0 Hz (learned crawls sit at ~1.2 Hz), amp ×0.6. It keeps the mocap's left/right anti-phase hips (~2.4 rad). 6 min (57 gens) + 4 min resumed top-up (to gen 96), best gen 88.
| 16 bodies, 10 s | before (shipped 11:55) | after slice 1 | after top-up (shipped) |
|---|---|---|---|
| distance | 1.51 m | 4.84 m | **6.98 m** (min 6.33) |
| flips / falls | 0 % / 0 % | 0 % / 0 % | **0 % / 0 %** |
| lateral drift | 0.36 m | 0.77 m | 1.29 m |
| trunk clear | 5 % | 7 % | 7.5 % (still drags the belly) |
| head final | 0.12 m | 0.14 m | 0.17 m |
Beats the lost 6.49 m policy; still below the old 18-dof 8.31 m. Shipped to policies/jolt/crawl.json (old one backed up .bak.20261217-135231). Run backups: runs/warm_crawl/policy_best.json.bak.*.

**Walk** (goal walk, pack locomotion, clip 02_01 "walk"; ridge seeds 09_01, 02_03, 07_01, 02_01). Fit is good (0.90 Hz stride, hips anti-phase 3.09 rad, hip/shoulder r2 0.8–0.95). Note: the retargeted arms swing with the same-side leg (hipL–shoulderL phase −0.2 rad, real walking is ~π); check retarget.py arm sides. Not fixed.
| 16 bodies, 10 s | before | slice 1 (amp 0.4, 5 min) | slice 2 (resume, 5 min) | slice 3 (fresh, amp 0.2, alive_w 6, progress_w 1.5, 5 min) |
|---|---|---|---|---|
| distance | 3.17 m | 2.19 m | 2.69 m | 2.17 m |
| falls | 100 % | 100 % | 100 % | 100 % |
| upright at end | 0 % | 0 % | 0 % | 0 % |
| head final | – | 0.26 m | 0.31 m | 0.18 m |
| drift | – | 0.29 m | 0.47 m | 0.58 m |
- **Walk is still not learned.** Even amp 0.2 of the mocap cycle tips the body in ~2 s (alive fraction ~0.2–0.25 in training). Not shipped; walk_sheet/walk.gif still show the stand pose with no walk policy.
- Next ideas: start from amp 0 and grow amplitude over gens (curriculum), add the tracking term plus a fall penalty, let the policy drive tendon tone, a stance-phase ankle strategy, and fix the arm-swing side.

**Tests (13:55 PST)**: addon 227/227 Jolt, 146/146 DEFAULT, godot_slice unchanged during the runs; trainer pytest 33; motion_packs 28; run_all_tests.sh ALL SHARED TOOLS GREEN (21). Fresh Jolt shots in verify/shots (crawl 4.04 m in the 6 s clip).


- 17:00-17:20 Active tendon-web policy control + Stand & Walk breakthroughs (Jolt):
  - Applied Graphy 2's shoulder retarget fix (`codet_retarget_arm_fix.diff`) to `motion_packs/retarget.py`, rebuilt 4 packs, added contralateral arm-leg pytest on `02_01` (+0.95/+0.89). (Graphy 2's 5 new packs in `studio/handoff/codet/mocap_art_packs/` remain staged for post-run merge.)
  - Wired 4 active tendon-group outputs (`spine`, `hips`, `knees`, `ankles`) into `body_spec.gd`, `embodied_body.gd`, `train_server.gd`, `protocol.py`, `train.py` (`--active-tendons`), and `warmstart.py`. 100% backwards-compatible with 20-DOF/18-DOF policies.
  - Added `fall_pen` (default 4.0) to `walk` (and optional `fall_pen` to `stand`) in `curriculum.py`.
  - Key ES tuning discovery: `sigma=0.03, lr=0.02, hidden=32` knocks a standing body over by gen 5; `sigma=0.008..0.015, lr=0.003..0.008, hidden=16` keeps the population upright from gen 1.
  - `runs/stand_tendon2` (38 gens, 4.6 min, 12 N*s shoves): 16/16 upright (100%, 0% fall) at 10 s & 30 s both with and without 12 N*s shove. Shipped to `policies/jolt/stand.json` (old backed up).
  - `runs/walk_tendon1` (3 slices, 100 gens total, ~15.4 min, init from new `stand.json`, `fall_pen=6..7`): Slice 2 (gen 64) 1.17 m/10s, 16/16 upright (0% fall), 0.24 m drift; Slice 3 (gen 98) 5.77 m/10s (min 2.44, max 6.80), 14/16 upright (87.5%, 12.5% fall), head 1.495 m, drift 1.32 m, 0.0 limit violations. Policy actively modulates tendon groups (e.g. relaxes knees 0.76x, stiffens hips 1.34x). Shipped to `policies/jolt/walk.json`.
  - Next: add foot-lift / mocap trajectory tracking (`trainer_bridge.trajectory_tracking_reward`) on top of `walk_tendon1` to turn the fast upright shuffle into a wider, lower-energy human stride; merge Graphy 2's 5 new mocap packs when ready.
