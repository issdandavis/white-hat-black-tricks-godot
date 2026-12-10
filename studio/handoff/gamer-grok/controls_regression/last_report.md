# Controls regression: hbt_controls  —  **PASS**

Godot 4.7.2-stable (official) · seed 1337 · 60 Hz physics · wall_s 130.1

| Control | Result | Scenarios |
|---|---|---|
| walk | PASS | walk_forward, walk_back, walk_left, walk_right, walk_camera_relative, walk_diagonal, walk_turn_in_place, walk_ignored_when_frozen |
| sprint | PASS | jog_hold_run, sprint_double_tap, sprint_slow_second_tap |
| interact | PASS | interact_pc, interact_talk_npc, interact_nothing_nearby |
| camera | PASS | camera_rig_idle, camera_rig_yawed, camera_right_stick, camera_right_stick_half, camera_arrow_keys, camera_pitch_clamp_up, camera_pitch_clamp_down, camera_mouse_right_button, camera_mouse_pitch_clamps, camera_mouse_needs_button, camera_low_toggle, camera_follows_walk |
| bindings | PASS | - |

## walk / walk_forward — PASS
W at camera yaw 0 walks away from the camera (-Z).

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — walk speed is 1.5 m/s (player.gd WALK) | 1.5 | = 1.5 ± 0.1 | ok |
| top_speed — no overshoot | 1.5 | <= 1.65 | ok |
| heading_dot — moves the expected way | 1 | >= 0.995 | ok |
| lateral_drift | 0 | <= 0.15 | ok |
| time_to_speed — reaches walk speed | 0.45 | in [0.2, 1.6] | ok |
| stopped_speed — stops after release | 0 | <= 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_forward.plateau_speed | 1.5 | - | - | no baseline |
| walk_forward.distance | 2.925 | - | - | no baseline |
| walk_forward.time_to_speed | 0.45 | - | - | no baseline |

## walk / walk_back — PASS
S at yaw 0 walks toward the camera (+Z).

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — walk speed is 1.5 m/s (player.gd WALK) | 1.5 | = 1.5 ± 0.1 | ok |
| top_speed — no overshoot | 1.5 | <= 1.65 | ok |
| heading_dot — moves the expected way | 1 | >= 0.995 | ok |
| lateral_drift | 0 | <= 0.15 | ok |
| time_to_speed — reaches walk speed | 0.45 | in [0.2, 1.6] | ok |
| stopped_speed — stops after release | 0 | <= 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_back.plateau_speed | 1.5 | - | - | no baseline |
| walk_back.distance | 2.925 | - | - | no baseline |
| walk_back.time_to_speed | 0.45 | - | - | no baseline |

## walk / walk_left — PASS
A at yaw 0 strafes -X.

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — walk speed is 1.5 m/s (player.gd WALK) | 1.5 | = 1.5 ± 0.1 | ok |
| top_speed — no overshoot | 1.5 | <= 1.65 | ok |
| heading_dot — moves the expected way | 1 | >= 0.995 | ok |
| lateral_drift | 0 | <= 0.15 | ok |
| time_to_speed — reaches walk speed | 0.45 | in [0.2, 1.6] | ok |
| stopped_speed — stops after release | 0 | <= 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_left.plateau_speed | 1.5 | - | - | no baseline |
| walk_left.distance | 2.925 | - | - | no baseline |
| walk_left.time_to_speed | 0.45 | - | - | no baseline |

## walk / walk_right — PASS
D at yaw 0 strafes +X.

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — walk speed is 1.5 m/s (player.gd WALK) | 1.5 | = 1.5 ± 0.1 | ok |
| top_speed — no overshoot | 1.5 | <= 1.65 | ok |
| heading_dot — moves the expected way | 1 | >= 0.995 | ok |
| lateral_drift | 0 | <= 0.15 | ok |
| time_to_speed — reaches walk speed | 0.45 | in [0.2, 1.6] | ok |
| stopped_speed — stops after release | 0 | <= 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_right.plateau_speed | 1.5 | - | - | no baseline |
| walk_right.distance | 2.925 | - | - | no baseline |
| walk_right.time_to_speed | 0.45 | - | - | no baseline |

## walk / walk_camera_relative — PASS
W with the camera yawed -90 deg walks +X (movement is camera-relative).

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — walk speed is 1.5 m/s (player.gd WALK) | 1.5 | = 1.5 ± 0.1 | ok |
| top_speed — no overshoot | 1.5 | <= 1.65 | ok |
| heading_dot — moves the expected way | 1 | >= 0.995 | ok |
| lateral_drift | 0 | <= 0.15 | ok |
| time_to_speed — reaches walk speed | 0.45 | in [0.2, 1.6] | ok |
| stopped_speed — stops after release | 0 | <= 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_camera_relative.plateau_speed | 1.5 | - | - | no baseline |
| walk_camera_relative.distance | 2.925 | - | - | no baseline |
| walk_camera_relative.time_to_speed | 0.45 | - | - | no baseline |

## walk / walk_diagonal — PASS
W+D together is normalised: same speed as straight, not 1.41x.

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed | 1.5 | = 1.5 ± 0.1 | ok |
| heading_dot | 1 | >= 0.99 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_diagonal.plateau_speed | 1.5 | - | - | no baseline |

## walk / walk_turn_in_place — PASS
Starting a walk 90 deg away from where Jules faces plays a turn-in-place first; he must still get moving within 0.9 s.

| Check | Measured | Expected | |
|---|---|---|---|
| start_delay — turn clip (0.55 s) then accelerates | 0.817 | in [0.3, 1.1] | ok |
| heading_dot | 1 | >= 0.99 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| walk_turn_in_place.start_delay | 0.817 | - | - | no baseline |

## walk / walk_ignored_when_frozen — PASS
A frozen player (menu, terminal, cutscene) ignores movement keys.

| Check | Measured | Expected | |
|---|---|---|---|
| distance | 0 | <= 0.05 | ok |
| top_speed | 0 | <= 0.05 | ok |

## sprint / jog_hold_run — PASS
Hold Shift + D: jog at 3.3 m/s.

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — JOG = 3.3 m/s | 3.3 | = 3.3 ± 0.15 | ok |
| gait | jog | == jog | ok |
| plateau_speed — clearly faster than walk | 3.3 | > 3 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| jog_hold_run.plateau_speed | 3.3 | - | - | no baseline |

## sprint / sprint_double_tap — PASS
Tap Shift, release, press Shift again within 0.32 s while moving: sprint at 5.2 m/s, then the skid when released.

| Check | Measured | Expected | |
|---|---|---|---|
| plateau_speed — SPRINT = 5.2 m/s | 5.2 | = 5.2 ± 0.2 | ok |
| plateau_speed — sprint is more than 3x walk | 5.2 | > 4.5 | ok |
| plateau_speed — sprint is clearly above jog | 5.2 | > 4.62 | ok |
| gait | sprint | == sprint | ok |
| time_to_sprint — builds up in about a second | 1.3 | in [0.5, 2.5] | ok |
| skid_played — letting go of a sprint plays the run_stop skid | 0.95 | > 0 | ok |
| heading_dot | 1 | >= 0.99 | ok |
| stopped_speed — skid ends in a stop | 0 | <= 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| sprint_double_tap.plateau_speed | 5.2 | - | - | no baseline |
| sprint_double_tap.time_to_sprint | 1.3 | - | - | no baseline |

## sprint / sprint_slow_second_tap — PASS
Second Shift press 0.6 s after the first is outside the 0.32 s window: jog, not sprint.

| Check | Measured | Expected | |
|---|---|---|---|
| gait | jog | == jog | ok |
| plateau_speed | 3.3 | = 3.3 ± 0.2 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| sprint_slow_second_tap.plateau_speed | 3.3 | - | - | no baseline |

## interact / interact_pc — PASS
Standing at Jules's PC the prompt shows; E opens CampusOS and freezes the player; Esc closes it (signal).

| Check | Measured | Expected | |
|---|---|---|---|
| prompt_seen — [E] prompt is on screen before pressing | 1 | true | ok |
| focus_before | pc | == pc | ok |
| opened_after — opens within 0.3 s of the E press | 0.517 | in [0.5, 0.8] | ok |
| frozen_when_open | 1 | true | ok |
| closed_count — terminal.closed fires once on Esc | 1 | == 1 | ok |
| open_at_end | 0 | false | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| interact_pc.opened_after | 0.517 | - | - | no baseline |

## interact / interact_talk_npc — PASS
Standing 1 m from the bus driver (town NPC), the prompt reads [E] talk to ...; E makes him speak (HUD line) without freezing Jules.

| Check | Measured | Expected | |
|---|---|---|---|
| prompt_seen | 1 | true | ok |
| focus_before | town:Gus* (bus driver) | contains town: | ok |
| spoke_before — nothing said before E | 0 | == 0 | ok |
| spoke_after — he speaks within 0.3 s of the E press | 0.517 | in [0.5, 0.8] | ok |
| frozen_ever | 0 | false | ok |

## interact / interact_nothing_nearby — PASS
E on an empty street does nothing: no focus, no terminal, still free to move.

| Check | Measured | Expected | |
|---|---|---|---|
| focus |  | ==  | ok |
| term_ever | 0 | false | ok |
| frozen_ever | 0 | false | ok |
| seated_ever | 0 | false | ok |
| moved | 0 | <= 0.05 | ok |

## camera / camera_rig_idle — PASS
At rest the camera is the current one and sits about 4 m behind and above Jules, directly behind the yaw.

| Check | Measured | Expected | |
|---|---|---|---|
| current | 1 | true | ok |
| follow_distance | 4.95 | in [2.5, 5.5] | ok |
| follow_alignment — camera is behind the player for this yaw | 1 | >= 0.98 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_rig_idle.follow_distance | 4.95 | - | - | no baseline |
| camera_rig_idle.spring | 4.2 | - | - | no baseline |

## camera / camera_rig_yawed — PASS
Same at yaw 2.0 rad: the rig swings round with the yaw.

| Check | Measured | Expected | |
|---|---|---|---|
| follow_distance | 3.982 | in [2.5, 5.5] | ok |
| follow_alignment | 1 | >= 0.98 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_rig_yawed.follow_distance | 3.982 | - | - | no baseline |

## camera / camera_right_stick — PASS
Right stick fully right for 1 s turns the camera by -2.2 rad (yaw -= 2.2 * dt).

| Check | Measured | Expected | |
|---|---|---|---|
| yaw_delta — 2.2 rad/s | -2.2 | = -2.2 ± 0.1 | ok |
| pitch_delta | 0 | = 0 ± 0.001 | ok |
| follow_alignment — camera followed the new yaw | 1 | >= 0.98 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_right_stick.follow_distance | 4.95 | - | - | no baseline |
| camera_right_stick.yaw_delta | -2.2 | - | - | no baseline |

## camera / camera_right_stick_half — PASS
Half stick is half speed (deadzone 0.25 re-mapped): yaw -1.1 rad/s after the deadzone curve.

| Check | Measured | Expected | |
|---|---|---|---|
| yaw_delta | -1.1 | = -1.1 ± 0.1 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_right_stick_half.yaw_delta | -1.1 | - | - | no baseline |

## camera / camera_arrow_keys — PASS
Left arrow 1 s turns +2.2 rad; Up arrow tilts up.

| Check | Measured | Expected | |
|---|---|---|---|
| yaw_delta | 2.2 | = 2.2 ± 0.1 | ok |
| pitch_delta — 1.5 rad/s for 0.4 s | 0.6 | = 0.6 ± 0.1 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_arrow_keys.yaw_delta | 2.2 | - | - | no baseline |
| camera_arrow_keys.pitch_delta | 0.6 | - | - | no baseline |

## camera / camera_pitch_clamp_up — PASS
Holding look-up for 3 s stops at the +0.25 rad clamp and never passes it.

| Check | Measured | Expected | |
|---|---|---|---|
| pitch_max | 0.25 | <= 0.25 | ok |
| pitch_end | 0.25 | = 0.25 ± 0.002 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_pitch_clamp_up.pitch_max | 0.25 | - | - | no baseline |

## camera / camera_pitch_clamp_down — PASS
Holding look-down for 3 s stops at the -1.2 rad clamp and never passes it.

| Check | Measured | Expected | |
|---|---|---|---|
| pitch_min | -1.2 | >= -1.2 | ok |
| pitch_end | -1.2 | = -1.2 ± 0.002 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_pitch_clamp_down.pitch_min | -1.2 | - | - | no baseline |

## camera / camera_mouse_right_button — PASS
Hold right mouse and drag: 10 moves of (+20, -10) px give yaw -1.0 (0.005/px) and pitch +0.4 (0.004/px).

| Check | Measured | Expected | |
|---|---|---|---|
| yaw_delta | -1 | = -1 ± 0.05 | ok |
| pitch_delta | 0.4 | = 0.4 ± 0.05 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_mouse_right_button.yaw_delta | -1 | - | - | no baseline |
| camera_mouse_right_button.pitch_delta | 0.4 | - | - | no baseline |

## camera / camera_mouse_pitch_clamps — PASS
Mouse drag far up then far down pins pitch at +0.25 then -1.2, never beyond.

| Check | Measured | Expected | |
|---|---|---|---|
| pitch_max | 0.25 | in [0.249, 0.25] | ok |
| pitch_min | -1.2 | in [-1.2, -1.199] | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_mouse_pitch_clamps.pitch_max | 0.25 | - | - | no baseline |
| camera_mouse_pitch_clamps.pitch_min | -1.2 | - | - | no baseline |

## camera / camera_mouse_needs_button — PASS
Mouse motion without right button (and no captured cursor) does not turn the camera.

| Check | Measured | Expected | |
|---|---|---|---|
| yaw_delta | 0 | = 0 ± 0 | ok |
| pitch_delta | 0 | = 0 ± 0 | ok |

## camera / camera_low_toggle — PASS
C toggles the low camera: it drops closer to Jules, and C again restores it.

| Check | Measured | Expected | |
|---|---|---|---|
| low_flag | 1 | true | ok |
| low_distance | 2.807 | < 3.96 | ok |
| end_flag | 0 | false | ok |
| restored_distance | 4.95 | = 4.95 ± 0.4 | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_low_toggle.normal_distance | 4.95 | - | - | no baseline |
| camera_low_toggle.low_distance | 2.807 | - | - | no baseline |

## camera / camera_follows_walk — PASS
While walking the camera keeps its distance and stays behind the yaw (damped follow does not drift away).

| Check | Measured | Expected | |
|---|---|---|---|
| follow_distance | 4.952 | in [2.5, 6] | ok |

| Baseline metric | Measured | Baseline | Allowed ± | |
|---|---|---|---|---|
| camera_follows_walk.follow_distance | 4.952 | - | - | no baseline |

## Input bindings

| Action | Expected | Found | |
|---|---|---|---|
| move_forward | W | W, JOY_AXIS_1- | ok |
| move_back | S | S, JOY_AXIS_1+ | ok |
| move_left | A | A, JOY_AXIS_0- | ok |
| move_right | D | D, JOY_AXIS_0+ | ok |
| cam_left | Left | Left, JOY_AXIS_2- | ok |
| cam_right | Right | Right, JOY_AXIS_2+ | ok |
| cam_up | Up | Up, JOY_AXIS_3- | ok |
| cam_down | Down | Down, JOY_AXIS_3+ | ok |
| run | Shift | Shift, JOY_BTN_10 | ok |
| jump | Space | Space, JOY_BTN_0 | ok |
| interact | E | E, JOY_BTN_2 | ok |
| low_cam | C | C, JOY_BTN_8 | ok |

## Warnings
- baseline written to /workspace/college-hacker-game/tests/controls_regression/baseline.json

