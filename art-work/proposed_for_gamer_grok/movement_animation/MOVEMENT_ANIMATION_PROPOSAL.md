# Movement + animation proposal (Graphy 2 → Gamer Grok), Dec 5, 2026, ~12:05 PM PT

**Scope:**
- Art lane only. Nothing in `godot_slice/` was touched; I read it only.
- New clips are baked into `art-work/characters/3d/{jules,mara,theo}.glb`.
- Engine changes below are proposals for you. Research and citations are in `art-work/research/MOVEMENT_ANIMATION_RESEARCH_DEC5.md`.
- Numbers marked **(est.)** are our own design guesses. Everything else was measured or is cited.

## TL;DR

1. **The feet slide today, and the walk looks frantic.**
   - On foot you move at 2.4 m/s. The walk clip covers 0.85 m/s (Mara's covers 0.74).
   - The playback scale is clamped at 2.5, so Jules's planted foot slides 0.27 m/s and Mara's 0.56 m/s.
   - Cadence is 220 steps/min. A real walk is about 100–120.
   - Mara's run at 6.5 m/s slides 0.93 m/s. All of this was measured in Godot.
2. **2.4 m/s is faster than people walk before they break into a run** (about 2.0 m/s, cited). No walk clip can fix that.
3. **The fix is three speeds tied to clip speeds:**
   - brisk walk 1.5 m/s (default full tilt);
   - jog 3.3 (hold Run);
   - sprint about 5.2 (double-tap Run, Bully-style).
   - Use `speed_scale = speed / clip_speed[char][clip]`. The picker is `locomotion_sample.gd` and the speeds are in `clip_speeds.json`.
   - Measured slide at matched speed: 0.01–0.04 m/s.
4. **New clips on all three characters:**
   - loops: walk_brisk, jog, sprint;
   - root-motion one-shots: walk_start, walk_stop, run_stop (skid), turn_l90, turn_r90, pivot_180, vault;
   - in place: jump (no pelvis rise; physics owns the height), fidget_yawn, laugh, talk_explain, talk_angry;
   - keyframed: grip_r and grip_l (fists);
   - Jules only: zeus_raise and zeus_hold.

## 1. Audit of the current build (read-only, `godot_slice`)

| Area | What's there | Where | Numbers / finding |
|---|---|---|---|
| Player controller | CharacterBody3D, camera-relative stick (Sims 2 console style) | `scripts/player.gd` | Capsule r 0.35 h 1.8; floor snap 0.4; max floor angle 50° (lines 62–70) |
| Speeds | `WALK := 2.4`, `RUN := 6.5`, `JUMP := 4.6`, `FOOT_ACCEL := 14`, `FOOT_DECEL := 18`, `FALL_MUL := 1.3` | `player.gd:9–14` | Reaches walk speed in 0.17 s; stops from a run in 0.36 s. Jump apex = 4.6²/(2·9.81) = **1.08 m**, airtime about 0.88 s. A real standing jump raises the body about 0.3–0.5 m (est.) |
| Run input | Hold `run` (Shift / RB); move_toward with air control ×0.35 | `player.gd:237–255` | Two speeds only, no sprint |
| Turning | `model.rotation.y = lerp_angle(…, 12.0*delta)` | `player.gd:261` | Exponential with a 0.08 s time constant: about 90 % of any turn in 0.19 s, so a 180° flip happens in about 0.2 s with no turn animation |
| Parkour | Vault if hspeed > 4.5 m/s and dy 0.3–1.35 m (tween 0.42 s); climb/mantle dy 0.35–2.9 (tween 0.25 + dy·0.12 s); ledge grab while falling dy 0.9–2.1 (0.45 s) | `player.gd:270–300` | Moved by tweens. The body plays no clip, only `gesture(1.0)` (a raised arm) |
| Bail | Code-driven tumble, 1.8 s | `player.gd:588–606` | No clip |
| Input map | Built at runtime; `project.godot` has no `[input]` | `scripts/main.gd:46–76` | **Keys:** WASD move, arrows camera, Shift run, Space jump, E interact, F punch, Q board, G drop board, C low cam, R gesture wheel. **Pad:** A jump, X interact, Y punch, RB run, B board, LB skip hour, L3 manual, R3 low cam, D-pad up route view / down map / left drop board / right gesture wheel; sticks move and camera; deadzone 0.25. **No touch input anywhere** |
| Camera | SpringArm 5.5 m, margin 0.3, 0.25 m sphere; fov 62; pivot height 1.5 | `player.gd:92–103`, `_update_cam` `217–234` | **Mouse:** 0.005 rad/px yaw and 0.004 pitch, pitch clamp [-1.2, 0.25]. **Stick:** 2.2 rad/s yaw, 1.5 pitch. **Board:** L 4.6, h 1.35, auto-recenter at 2.2/s after 0.6 s idle. **low_cam:** h 0.85, L 2.4, fov 74. **On foot:** no positional lag, no look-ahead, no recenter |
| Animation | AnimationPlayer only (no AnimationTree), manual process | `scripts/hero_model.gd:72–75` | **Every clip is forced to LOOP_LINEAR except skate_push** (line 74). New one-shots would loop |
| Clip choice | idle_relaxed below 0.2 m/s; walk below 2.7 with `speed_scale = clamp(speed/0.85, 0.6, 2.5)`; run otherwise with `clamp(speed/3.8, 0.7, 1.8)`; 0.2 s crossfade | `hero_model.gd:16–17, 188, 219–245` | One `WALK_CLIP_SPEED` for every character, but the clips differ (Mara 0.738, Theo 0.874) |
| Gestures | Code bone turns over idle; wheel of 7 (Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute, Dramatic Bow, Shrug, Fart) | `hero_model.gd:300–320`, `gesture_wheel.gd:8–11` | No body clips |
| Mobile/web | `gl_compatibility` on mobile/web, which disables HeroModel (`allowed()`) | `project.godot` | Phones would get no 3D heroes today |

**Foot-slide measurements** (Godot 4.7.2 headless; `src/char3d/_move/godot/slide_check.gd`): the body moves at the game speed while the clip plays at the game's speed_scale. The number is the median speed of the planted foot.

| Case | Clip speed | Scale | Planted foot slides | Cadence |
|---|---|---|---|---|
| Jules walk at 2.4 (today) | 0.851 | 2.5 (clamped) | **0.27 m/s** | 220 /min |
| Mara walk at 2.4 (today) | 0.738 | 2.5 | **0.56 m/s** | 220 /min |
| Theo walk at 2.4 (today) | 0.874 | 2.5 | **0.22 m/s** | 220 /min |
| Jules run at 6.5 (today) | 3.77 | 1.71 | 0.07 m/s | 257 /min (sprinter cadence, jogger pose) |
| Mara run at 6.5 (today) | 3.271 | 1.8 (clamped) | **0.93 m/s** | 257 /min |
| Jules walk_brisk at 1.48 (proposed) | 1.48 | 1.0 | 0.01 m/s | 109 /min |
| Jules jog at 3.33 (proposed) | 3.329 | 1.0 | 0.02 m/s | 157 /min |
| Jules sprint at 4.13 (×1.0) / 5.16 (×1.25) | 4.126 | 1.0 / 1.25 | 0.04 / 0.23 m/s* | 171 / 214 /min |

\*Above 1.0× the clip still slides a little, because contact time doesn't shrink with playback in a real sprint. It's fine for a comedy sprint; a faster sprint clip would fix it (gap).

**Ramp test with the proposed picker** (`loco_test.gd`: speed goes 0 → 5.2 → 0 m/s over 24 s, real crossfades):
- Median slide: walk 0.00, brisk 0.02–0.06, sprint 0.05–0.06 m/s.
- Jog reads 0.03–0.33 m/s, but my contact detector is noisy on jog (few foot-down frames). Worth an eyeball.

## 2. What's built (art-side)

**Files.** All three glbs were re-exported with the missing-texture abort, then `s12_glb_alpha_fix.py`. Backups of the blends, glbs and info json are in `characters/3d/backups/before_moveanim_dec5/`. Triangle counts are unchanged:
- `characters/3d/jules.glb`: 61,066 tris, **24 clips**;
- `characters/3d/mara.glb`: 67,770 tris, **22 clips**;
- `characters/3d/theo.glb`: 63,360 tris, **21 clips** (no skate_push, as before).

The shipped idle, idle_relaxed, walk, run and skate_push clips are untouched.

| Clip | Frames @30 | Source | Type | Notes |
|---|---|---|---|---|
| walk_brisk | 33 | CMU 82_12 (same actor as walk) | loop, in place | Jules 1.48 / Mara 1.28 / Theo 1.52 m/s, stride (2 steps) 1.58 m, cycle 1.07 s |
| jog | 23 | CMU 35_17 | loop, in place | 3.33 / 2.89 / 3.42 m/s, stride 2.44 m, cycle 0.73 s |
| sprint | 21 | CMU 127_06 ("Run", forward lean) | loop, in place | 4.13 / 3.58 / 4.24 m/s at 1×. Play at about 1.25× for 5.2 m/s |
| walk_start | 69 | CMU 82_08 | root motion | 1.13 m in 2.3 s, ends at 1.0 m/s |
| walk_stop | 41 | CMU 16_33 | root motion | Starts at 0.98 m/s, 0.51 m to a stop |
| run_stop | 83 | CMU 127_05 | root motion | Skid from 4.7 m/s: 3.36 m in 2.73 s, with a flailing arm (comedy). Heading drifts −10° |
| turn_l90 | 57 | CMU 69_16 | root motion | +90.0° in place, 1.9 s |
| turn_r90 | 52 | CMU 69_18 | root motion | **−80.7°** in place, 1.7 s (scale the yaw by 90/80.7 in code) |
| pivot_180 | 96 | CMU 69_18 | root motion | −174° in place, 3.2 s (play at 1.6–2×) |
| vault | 53 | CMU 127_25 ("Run Jump Over") | root motion | 4.26 m in 1.73 s at 3.7 m/s. Takeoff about 0.45 s, landing about 1.0 s (est., from the sheet). Heading drifts +15° |
| jump | 51 | CMU 16_05 | in place, **no pelvis rise** | Crouch 0–0.38 s, air 0.38–0.9 s (legs extend, toes point), land 0.9 s, settle to 1.7 s |
| fidget_yawn | 138 | CMU 56_07 | in place, loopable | Big yawn and a two-arm stretch, 4.6 s |
| laugh | 120 | CMU 13_14 | in place, loopable | Big belly laugh, arms up, body twists ±60° |
| talk_explain | 120 | CMU 18_08 | in place, loopable | Explaining with both hands, feet locked |
| talk_angry | 93 | CMU 18_10 | in place, loopable | Quarrel, angry hand gestures |
| grip_r / grip_l | 2 | keyframed | pose | Fist on one hand over the relaxed idle. Use as a **finger-filtered overlay** |
| zeus_raise | 60 | keyframed (Jules) | one-shot | Bolt arm thrown straight up with a fist, other hand on the hip, chest out, chin up. 0.3 s up, with overshoot |
| zeus_hold | 60 | keyframed (Jules) | loop | Held end pose with a breath |

**How it's built.**
- `src/char3d/s19_anim_extra.py` uses the `s10_anim.py` retarget with three new modes:
  - `travel` puts root motion on the **Root** bone;
  - `nolift`;
  - loop/lock options.
- It prints a `SPEED` line for each loop and `TRAVEL` for each root-motion clip.
- `src/char3d/s19_pose_clips.py` holds the keyframed poses.
- Re-run order:
  1. Back up the blend.
  2. `blender -b <char>_build.blend --python s19_anim_extra.py`
  3. `src/char3d/_move/export_all.sh`, which exports from a throwaway copy inside `characters/3d/`, then deletes the copy and runs s12.

**Previews** (`proposed_for_gamer_grok/movement_animation/previews/`):
- `godot_forwardplus_{jules,mara,theo}_clips.png`: 12 clips each, Godot 4.7.2 Forward+.
- `godot_forwardplus_jules_oneshots.png`: jump, vault, run_stop, walk_start, walk_stop; the camera follows the root motion.
- `godot_forwardplus_zeus_grips.png` and `godot_forwardplus_zeus_bolt_grip_closeup.png`: the Zeus raise with the bolt, the fist closing on the bolt, the knight sword grip.
- `blender_contact_loops_jumps_turns.png`, `blender_contact_gestures_zeus.png`, `blender_contact_rootmotion.png`: 6-frame contact sheets.

## 3. Control scheme and input map (proposal)

Fable gets one context button and Mirror's Edge gets "Up" ([2][7] in the research doc). Bully gets a sprint button [5][6]. Existing bindings stay where they are.

| Action | Keyboard / mouse | Pad | Touch (phone) | Notes |
|---|---|---|---|---|
| Move | WASD | Left stick | Floating left stick (left 45 % of the screen) | Full keyboard tilt = brisk walk. On a stick, tilt below 0.6 = walk 0.85–1.2 m/s |
| Jog (hold) | Shift | RB | Push the stick past its outer ring | Same `run` action as today |
| **Sprint (new)** | Double-tap Shift and hold | Double-tap RB and hold | Push past the ring and hold 0.6 s | Bully-style. No stamina bar (est.: keep it fun); ends when you let go |
| Jump / "Up" | Space | A | Swipe up on the right half | Vaults or mantles when something is there (`try_parkour`) |
| Interact (context) | E | X | Tap the glowing prompt | The nearest valid thing decides (Fable) |
| **"Down" (new, optional)** | C held while moving (C stays low cam when standing) | B while on foot without a board → slide | Swipe down | Slide / duck / pratfall. Needs a clip (gap) |
| Gesture wheel | R | D-pad right | Gesture button (bottom right) | Uses the new clips (§6) |
| Quick 180 (new) | X (free key) | R3 tap while moving (low_cam moves to a long press) | Double-tap the stick backwards | Mirror's Edge quick turn [8][9]. Plays pivot_180 or a skid |
| Camera | Mouse / arrows | Right stick | Drag on the right half | As today |

## 4. Speeds and acceleration matched to the clips

Gameplay speeds are the same for every character. Playback differs per character via `clip_speeds.json`. Mara takes quicker steps because her clips are about 13 % slower, which is realistic for a shorter person.

| Gait | Gameplay speed | Clip used (Jules / Mara / Theo speed_scale) | Real-world check |
|---|---|---|---|
| Walk (stick < 0.6) | 0.85–1.2 m/s | walk (1.0–1.4 / 1.15–1.6 / 0.97–1.37) | Slow-to-usual walking, 0.82–1.31 m/s [17] |
| **Brisk walk (default)** | **1.5 m/s** | walk_brisk (1.01 / 1.17 / 0.99) | Medium pace 1.47 m/s [17] |
| **Jog (hold Run)** | **3.3 m/s** | jog (0.99 / 1.14 / 0.97) | Above the walk-to-run switch at about 2.0 m/s [18][19] |
| **Sprint** | **5.2 m/s** | sprint (1.26 / 1.45 / 1.23) | Recreational sprint 6–8 m/s (est.); 5.2 keeps the town small |

- **Pace trade-off.** The old walk was 2.4 m/s, so default walking is 37 % slower. If the town feels big, add an "auto-jog" option, or make jog the default full tilt (est.).
- **Acceleration (est.).**
  - Walk: 6 m/s², reaching 1.5 in 0.25 s.
  - Jog: 9 m/s², reaching 3.3 in 0.37 s.
  - Sprint: 3.5 m/s² from 3.3 to 5.2, about 0.55 s. Momentum you can feel, as in Mirror's Edge [8].
- **Deceleration (est.).**
  - Walk and jog: 10 m/s².
  - From sprint above 4.5 m/s with no input: play `run_stop` from 0.0 to about 1.2 s at 1.3× and ignore its root motion. Physics brakes at 6 m/s², which stops in about 0.85 s over about 2.2 m. The comedy skid; the arm flail is in the clip.
- **Starts and stops.**
  - Starting from standstill on full tilt: blend `walk_start` from 0.9 s for 0.6 s into walk_brisk. The first 0.9 s is the weight shift (optional; it feels sluggish for a game).
  - Stopping from a walk: `walk_stop` at 1.3× for 0.5 s, then idle.
- **Turn rate (est.).** Replace the `lerp_angle` at line 261 with a max yaw rate:
  - walk 720°/s, jog 540°/s, sprint 300°/s;
  - a spine lean (roll) proportional to the yaw rate, up to 10° when sprinting.
- **Turning while standing still (stick held, speed < 0.2):**
  - 45–135° → `turn_l90` or `turn_r90` at 1.5×, scaling the root yaw to the real angle;
  - more than 135° → `pivot_180` at 1.8×;
  - smaller angles just rotate.
- **Jump.**
  - Keep `JUMP` for fun, or use 3.8 for a 0.74 m apex (est.).
  - On press: launch the physics immediately and play `jump` from 0.30 s.
  - While airborne: loop 0.45–0.75 s (ping-pong).
  - On floor contact: seek 0.9 s and play out.
  - The clip has no pelvis rise, so the physics height isn't doubled.
- **Vault.** Keep the 4.5 m/s gate and the 0.42 s tween. Play `vault` from 0.40 to 1.05 s with `speed_scale = 0.65 / 0.42 ≈ 1.55`, ignoring its root motion because the tween moves the body.

## 5. Blend layout (AnimationTree)

```
AnimationTree (root_motion_track = "<Skeleton3D path>:Root", callback MANUAL as today)
└─ BlendTree
   ├─ StateMachine "body"   (xfade 0.15–0.25 s)
   │   ├─ Idle         → idle_relaxed; after 8–15 s random: OneShot fidget_yawn (1 in 3) or idle (hands on hips)
   │   ├─ Loco         → Animation node set by LocoPick.pick(speed): walk / walk_brisk / jog / sprint
   │   │                 + TimeScale = speed / clip_speed (from clip_speeds.json)
   │   ├─ Start, Stop, Turn90L/R, Pivot180, RunStop    (root-motion one-shots, auto-advance to Loco/Idle)
   │   ├─ Air          → jump (segmented: takeoff 0.30–0.45, loop 0.45–0.75, land 0.9–end)
   │   ├─ Vault        → vault 0.40–1.05 @ ×1.55
   │   ├─ Talk         → talk_explain / talk_angry loop (when `talking`; pick by mood)
   │   └─ Gesture      → laugh / zeus_raise→zeus_hold / (code poses for the rest, as today)
   ├─ Blend2 "grip_r"  filter = the 15 right-hand finger bones; amount 1 while a Zeus bolt or knight sword is equipped
   └─ Blend2 "grip_l"  filter = the left fingers; amount 1 while the knight shield is equipped
```

- **Set `loop_mode` per clip.** One-shots must be LOOP_NONE: walk_start, walk_stop, run_stop, turn_*, pivot_180, vault, jump, zeus_raise and grip_*. Today `hero_model.gd:74` makes all of them loop.
- **Loops are cut on matching foot phases**, from left-foot cross to left-foot cross. Loco transitions can use `xfade 0.2` with sync off. Same-foot phase matching is a nice-to-have (est.).
- **Far twins.** The FAR_SWAP twin (45 m) keeps today's simple walk/run picker. Root motion doesn't matter at that distance.

## 6. Root motion vs in place

- **Loops are in place.** Code moves the body, which keeps control responsive. Their Root track is identity.
- **One-shots carry root motion** on the Root bone: walk_start, walk_stop, run_stop, turn_l90, turn_r90, pivot_180 and vault.
  - Translation is in the Skeleton's space: forward = +Z in Godot. For example, walk_start = 1.11 m.
  - Rotation is about the **Root bone's local Z axis**: `get_root_motion_rotation().get_euler().z`.
  - Checked in Godot: turn_l90 = +90.0°, turn_r90 = −80.4°, pivot_180 = −174°.
- **Using it:**
  - `velocity = model.global_basis * tree.get_root_motion_position() / delta` while the one-shot is the active state;
  - rotate `model.rotation.y` by the root yaw.
  - Or ignore it and steer the body yourself. The pelvis stays relative to Root either way, so nothing breaks.
- **Gotcha.** If you play a root-motion clip on the plain AnimationPlayer (no `root_motion_track`), the mesh walks away from the capsule and snaps back at the end. Today's code would do that.

## 7. Foot IK (Godot 4.6+ `TwoBoneIK3D`, research [14][15])

- **Two `TwoBoneIK3D` modifiers under the Skeleton3D:**
  - chain thigh → calf → foot;
  - pole target 0.5 m in front of each knee;
  - target = a down-ray hit under each foot + ankle rest height 0.08 m.
- **Pelvis drop:** lower the pelvis by the larger of the two foot offsets (capped at 0.25 m), so the higher foot doesn't stretch the leg.
- **Weight:**
  - 1.0 at idle, talk and gestures;
  - 0.6 when walking (est.);
  - 0 for jog, sprint, air, vault and board;
  - fade over 0.15 s.
- **Payoff:** curbs, stairs and the Mill Square slope stop showing floating or buried feet. This is the cheap part of GTA IV's Euphoria look [10].

## 8. Camera follow spec (on foot; proposal, est.)

| Parameter | Walk | Jog | Sprint | Talk / gesture |
|---|---|---|---|---|
| Spring length | 4.2 m | 4.8 m | 5.4 m | 3.0 m |
| Pivot height | 1.55 m | 1.5 m | 1.45 m | 1.6 m |
| FOV | 60° | 64° | 70° (a speed kick) | 50° |
| Shoulder offset (right) | 0.25 m | 0.2 m | 0 m | 0.45 m (Fable-style over the shoulder) |
| Look-ahead along velocity | 0.3 m | 0.6 m | 1.0 m | 0 |

- **Position follow:** critically damped at about 10/s horizontal and 6/s vertical, so jumps don't bob the frame. Today the pivot is glued to the body (line 233).
- **Auto-recenter behind the hero:**
  - after 1.2 s without camera input;
  - only while moving faster than 1 m/s;
  - at 1.5 rad/s, the same idea as the board's 2.2/s.
- **Spring arm** as today. Keep low_cam.

## 9. Phone / touch option

- **Renderer.**
  - Today mobile uses `gl_compatibility`, which **disables HeroModel**.
  - To ship 3D heroes on phones, use the **Mobile** renderer, or allow HeroModel in compatibility with the far twin as the default.
  - Budget at 61–68k tris each (est.): 1 hero plus 2 NPC heroes at full detail, the rest as twins.
- **Controls:**
  - floating left stick: deadzone 12 px, full tilt at 70 px;
  - pushing past the ring = jog, holding 0.6 s = sprint;
  - right half: drag = camera, tap = interact on the highlighted thing, swipe up = jump/up, swipe down = down;
  - buttons: Gesture, Board, Map.
- **Comfort:** fov 66, auto-recenter always on, camera smoothing 8/s (est.).

## 10. What Gamer Grok needs to do (checklist)

1. Re-import `jules.glb`, `mara.glb` and `theo.glb` (new clips; meshes unchanged). Copy `clip_speeds.json` next to them.
2. In `hero_model.gd`:
   - set `loop_mode` per clip (§5);
   - replace the two `*_CLIP_SPEED` constants with `clip_speeds.json` per character (or drop in `LocoPick` from `locomotion_sample.gd`).
3. In `player.gd`:
   - speeds 1.5 / 3.3 / 5.2 plus a sprint double-tap;
   - acceleration and turn rate as in §4;
   - optionally the quick 180 and "Down" bindings (§3; `main.gd:46–76`).
4. One-shots:
   - start, stop and skid on speed changes;
   - turn-in-place and pivot on stick flicks at rest;
   - the jump segmentation;
   - the vault clip during the existing tween.
5. AnimationTree as in §5, with `root_motion_track` set to `<Skeleton3D path>:Root`.
6. Grip overlays: grip_r for the Zeus bolt and knight sword, grip_l for the shield. Wire them in `JulesCostume.apply`.
7. Gesture wheel mapping:
   - Point & Laugh → `laugh`;
   - Victory Pose / Heroic Salute → `zeus_raise` (Jules in the Zeus costume), otherwise today's code pose;
   - `talking` → talk_explain or talk_angry;
   - idle fidget → fidget_yawn.
8. Foot IK (§7) and the camera spec (§8) when there's time.
9. Credits: the CMU mocap line is already required (LICENSES.md).

## 11. Gaps (honest)

- **Missing comedy clips.** No Fart, Chicken, Dramatic Bow, Thumbs-up, Shrug or Facepalm body clips. CMU has no good fart. These need keyframed comedy poses (next batch; punch list #30).
- **No finger mocap.** CMU has no finger data, so fingers are static except in the grip poses.
- **Mocap quirks:**
  - turn_r90 turns 81°, not 90°;
  - run_stop drifts −10° and vault +15°;
  - laugh swings the body ±60° in place;
  - jump starts already crouched (blend 0.15 s in).
- **No sprint clip faster than 4.1 m/s.** At 5.2 m/s the sprint plays at 1.26× and slides about 0.2 m/s. A real sprint BVH would fix it.
- **Not built yet:**
  - no climb/mantle, ledge-grab or bail clips (still tweened or coded);
  - no strafe, backpedal, slide or skateboard ollie/turn clips.
- **Cloth.** Mara's apron and Theo's shorts are rigid in big poses (no cloth sim).
- **What I didn't run.** I did not run the real game (`godot_slice`), so that I wouldn't write import caches into your folder. All checks ran in `/workspace/jules-godot-check`. The jog foot-contact reading in the ramp test is noisy.
