# Skatepark ML Locomotion & Mocap Blend Toolkit — Handoff (Codet, Dec 17 2026)

For **Gamer Grok** (Godot integration) and **Graphy 2** (skate kit owner). Demo: **A Day at the Skatepark**.

Source toolkit: `/workspace/shared-tools/skatepark_ml/` (MIT, original code). Nothing in
`/workspace/ml-locomotion-skate/` or `godot_slice/` was modified. Godot was **not** run for this
delivery, so the GDScript helper has not been compiled in-engine yet.

## Files in this folder

| File | What it is |
| --- | --- |
| `ml_path_bend_policy_skatepark.json` | Trained 11 -> 32 -> 32 -> 10 tanh residual policy, **same schema as Graphy 2's `ml/ml_path_bend_policy.json`** (`architecture`, `activation`, `inputs`, `outputs`, `input_mean`, `input_std`, `output_scale`, `W1..W3`, `b1..b3`). |
| `skatepark_mocap_blends.json` | 20-DOF pose clips for 10 skate states + pre-blended frames for 32 legal transitions (schema `skatepark_mocap_blends/v1`). |
| `skatepark_blend_bridge.gd` | `SkateparkBlendBridge` helper that loads the blend table and returns the current 20-DOF pose each frame. |
| `skatepark_ab_metrics.json` | Closed-loop A/B metrics (ML-OFF vs ML-ON, plus Graphy 2's current policy as a reference). |

## 1. Policy: drop-in swap

`MLPathBender.load_policy()` reads only `input_mean`, `input_std`, `output_scale`, `W1`, `b1`, `W2`, `b2`, `W3`, `b3`, and our file has all of them with the same shapes, input order and output order. To try it, copy `ml_path_bend_policy_skatepark.json` next to the existing policy and point the loader at it:

```gdscript
ml_bender.load_policy("res://ml/ml_path_bend_policy_skatepark.json")
```

No GDScript changes are needed. Keep Graphy 2's original policy available so you can switch back. Input order: lateral_path_err, heading_err, path_curvature, ground_pitch, ground_roll, bump_delta_L, bump_delta_R, speed, phase_sin, phase_cos, is_skate. Output order: pelvis_y_bend, pelvis_pitch_bend, pelvis_roll_bend, spine_yaw_bend, spine_lean_bend, l_knee_extra, r_knee_extra, l_arm_balance, r_arm_balance, board_carve_roll. `output_scale` is identical to Graphy 2's, so the controller's per-output multipliers still apply.

What the skatepark policy adds on top of Graphy 2's teacher:
- **Carve:** inside lean (spine lean, pelvis roll) grows with centripetal demand k·v²; on banked walls the hips counter-push (pelvis roll stays smaller than the spine lean) so the bend releases gradually.
- **Bumps / coping:** asymmetric knee absorption plus pelvis suspension follow the bump deltas and pitch, which keeps the deck loaded.
- **Landing:** a descending pitch pre-loads a crouch; a touchdown signature (sharp upward deck pitch + symmetric bump slap) drives knee compression, pelvis drop and arm spread, then releases.

**Limitation:** the 11-D input has no airborne / trick-phase channel and the policy is memoryless. The air phase (ollie pop, mid-air tuck) is therefore carried by the **mocap state machine** below, not by the policy. The landing response only reacts to signals the raycast terrain sampler produces.

## 2. Closed-loop A/B (Python proxy, 60 Hz, 3 seeded starts, GDScript float32 inference math)

This is a deterministic kinematic proxy that uses the exact steering law from `locomotion_skate_controller.gd`. It is **not** a live Godot physics run.

| Course | Metric | ML OFF | ML ON (skatepark) | Change | Graphy 2 policy (ref) |
| --- | --- | ---: | ---: | ---: | ---: |
{{TABLE}}

Honest notes:
- On **flat cruise, bumpy lateral/heading and banked carve**, Graphy 2's existing policy tracks slightly tighter than ours (e.g. banked lateral 0.1439 m vs 0.1924 m). Ours is better on bumpy board gap/chatter and on the trick-landing course. If pure line tracking on banks matters most, A/B both in Godot before switching.
- Board gap, chatter and landing shock come from a spring-damper deck model inside the proxy, so treat them as relative comparisons.

## 3. Mocap blend table

States and clips (all from the verified 9-pack / 146-clip `motion_packs` bank):

| State | Pack | Clip | Notes |
| --- | --- | --- | --- |
{{CLIPS}}

- 32 legal transitions. Each stores pre-blended 20-DOF frames at 30 fps using `crossfade`, `cosine` or `velocity_matched` (cubic Hermite matched to the clips' joint velocities, with tangents shrunk to stay inside joint limits). Blend windows stretch automatically so no joint sweeps faster than about 8 rad/s.
- Validation: 0 NaNs, max joint-limit violation 0.0 rad, max frame-to-frame step 0.2535 rad, every blend starts exactly at the source state's exit pose and ends at the target state's entry pose.
- `dof_names` is the motion_packs 20-DOF order (waist/spine/neck, shoulders, elbows, hips, knees, ankles; radians). `DOF_TO_BONE` in the bridge maps each DOF to the Unreal/Mannequin bone names used by `harbor_skater_hero.glb`.
- The table also records Dispersion top seeds for the `parkour_agility` and `getup` presets (for discovering alternate agility/recovery clips) and the license of each source pack used.

Godot usage:

```gdscript
var bridge := SkateparkBlendBridge.new()
bridge.load_table("res://ml/skatepark_mocap_blends.json")
bridge.request_state("cruise")          # false if the transition is not legal
var pose: Dictionary = bridge.advance(delta)   # {dof_name: radians}
```

The mocap poses are a **reference layer**: they are 20-DOF retargeted joint angles, not baked AnimationPlayer tracks. Suggested use is to drive trick/bail/get-up transitions or to blend lightly on top of Graphy 2's baked `skate_cruise_carve` / `skate_push` / `skate_ollie_grab` clips. Applying them to the Skeleton3D needs a small DOF-to-bone rotation mapping on your side.

## 4. Rebuild

```bash
cd /workspace/shared-tools
python3 -m skatepark_ml.train_skatepark_policy
python3 -m skatepark_ml.eval_skatepark_ab
python3 -m skatepark_ml.mocap_blender
python3 -m pytest -q skatepark_ml/tests
```

## License

Code: MIT (original). Mocap poses keep their source pack licenses (Quaternius UAL CC0-1.0; CMU mocap free for commercial use; see `source_packs_used` in the blend JSON and `art-work/LICENSES.md`).
