# camera_rig (Godot 4.7): smooth over-the-shoulder / first-person camera

A one-node camera rig for White Hat, Black Tricks (and any Godot 4.7 game). Original work, MIT (see LICENSE), with no outside assets.

- **Modes:**
  - **over-the-shoulder** with a gliding shoulder swap;
  - **first person**, with an optional visible body (the head is never drawn);
  - **climb**, which pulls back and frames up the wall (BotW / Jusant);
  - **aim / hunt**, with zoom, heart-rate sway and breath-hold steadying (theHunter / RDR2), from either over-the-shoulder or first person;
  - **framing hooks** for dialogue two-shots, sitting, and cutscene shots, including `pose_orbit`, a drop-in for godot_slice's scripted shots.
- **Smoothing:** every value runs on an exact critically damped spring. It behaves the same at any frame rate, never overshoots, and reversing mid-blend never pops.
- **Collision:** a SpringArm3D sphere cast that pulls in instantly and eases back out. It respects godot_slice's camera-only layer 5. The shoulder offset shrinks next to walls.
- **Input:** mouse and pad sensitivity curves (radial deadzone, response exponent, edge turn-boost) and zoom-scaled aim sensitivity.
- **Accessibility:** FOV sliders, a head-bob slider, FOV-kick and sway scales, one **reduced motion** switch, an auto-recentre toggle, and invert X/Y.
- **Locomotion:** works with or without Graphy 2's locomotion through a small duck-typed contract.

Research: `studio/design-research/CAMERA_POV_CLIMB_HUNT_DEC11.md`. Wiring for godot_slice: `studio/handoff/gamer-grok/camera_rig/note.md`.

## Files
| Path | What |
|---|---|
| `addon/camera_rig/camera_rig.gd` | `CameraRig` (Node3D). The rig, its API and signals |
| `addon/camera_rig/cam_modes.gd` | `CamRigModes`: mode presets, gait shapes, crouch, alert and FOV-kick tables |
| `addon/camera_rig/cam_settings.gd` | `CamRigSettings` (Resource): player options, clamped, saved to `user://camera_settings.json` |
| `addon/camera_rig/cam_input.gd` | `CamRigInput`: default bindings in InputConfig spec format, `register()`, conflict checker |
| `addon/camera_rig/cam_hud.gd` | `CamRigHud`: reticle, breath ring, climb stamina ring, optional mode label |
| `addon/camera_rig/cam_math.gd` | `CamMath`: pure maths, an identical copy of `/workspace/shared-tools/camera_feel/godot/cam_math.gd` |
| `demo/` | `demo.tscn`: a wall to climb, an archery target, pillars, an arch, an NPC, a bench, and a prefect with a sight cone |
| `tests/` | `tests.tscn` (headless GDScript checks) + `vectors.json` (camera_feel golden vectors) |
| `verify/run_verify.py` | one command: scratch project → import → tests → screenshots → `verify_report.json` |
| `verify/shots/` | `camrig_*.png` for each mode + `camrig_contact_sheet.png` |
| `verify/py_tests/` | pytest for the godot_slice bindings reader |

## Use
```gdscript
var rig := CameraRig.new()
add_child(rig)                       # anywhere; the rig is top_level and follows its target
rig.attach(player, {"yaw": 0.0})     # player: any Node3D (CharacterBody3D gets its velocity read + its body excluded)
rig.settings.load_file()             # user://camera_settings.json (optional)
CamRigInput.register()               # adds cam_pov_cycle / cam_shoulder_swap / cam_aim / cam_breath if missing
var hud := CamRigHud.new(); hud.rig = rig; $CanvasLayer.add_child(hud)
# movement: steer with rig.get_move_basis() so forward = where the camera looks
```

### API
| Call | Does |
|---|---|
| `set_mode("ots" \| "first_person" \| "climb")`, `cycle_pov()` | change the base mode (blended). The POV key cycles over-the-shoulder ↔ first person; while climbing or framed it only changes the mode you return to |
| `swap_shoulder(side := 0)` | 1 = right, -1 = left, 0 = flip |
| `set_aiming(bool)`, `aim_magnification`, `set_breath_hold(bool)` | aim / hunt. Zoom FOV = `fov_for_magnification`; breath-hold sways ×0.12 for about 4 s, then a 1.5 s gasp |
| `begin_climb(wall_normal, focus)`, `set_climb_focus(p)`, `end_climb()` | climb framing (also automatic from the hint) |
| `frame_dialogue(speaker_pos)`, `frame_sit(seat, facing_yaw)`, `frame_shot(cam, look, fov, hl)`, `pose_orbit(pivot, yaw, pitch, dist, fov, hl)`, `release_framing()` | dialogue, sit and cutscene hooks. `halflife = 0` cuts. Director shots (`frame_shot`/`pose_orbit`) ignore collision |
| `add_look(dyaw, dpitch)`, `add_look_mouse(rel)`, `add_look_stick(v, dt)` | look input, already curved and scaled |
| `external_look = true` + `set_look(yaw, pitch)` | the host owns yaw/pitch (godot_slice's player.gd does today) |
| `look_at_point(p)` | aims the camera **centre** at p, allowing for the shoulder offset (lock-on / focus / cutscenes) |
| `get_move_basis()`, `view_yaw()`, `recenter_offset()`, `get_aim_ray()`, `get_sway()`, `get_state()`, `snap()` | helpers. `snap()` after teleports also resets physics interpolation |
| `input_enabled`, `use_builtin_input`, `update_in_physics`, `collision_mask`, `gait_shape`, `body_node` | switches |

Signals: `mode_changed(old, new)`, `transition_finished(mode)`, `shoulder_changed(side)`, `aim_changed(aiming)`,
`breath_changed(holding, air)`, `body_visibility_changed(visible)`, `occlusion_changed(occluded, arm_length)`,
`framing_changed(active, kind)`.

### Locomotion contract (shared interface with Graphy 2's loco_v2)
The rig reads these, highest priority first:
1. the last `rig.set_locomotion_hint(dict)` (good for `hint_ttl` = 0.25 s);
2. `target.get_camera_hint()`;
3. `target.velocity`.

All hint keys are optional:

| Key | Type | Effect |
|---|---|---|
| `velocity` / `speed` | Vector3 / m/s | look-ahead, FOV kick (walk 1.5 → sprint 5.2 = 0 → +7°), head-bob rate |
| `gait` | "idle" / "walk" / "jog" / "sprint" | OTS arm and height from `gait_shape` (loco_v2: 3.8/1.38, 4.1/1.4, 4.5/1.4); sprint raises heart rate |
| `crouch` | bool | arm ×0.82, pivot −0.55 m, FOV −3° |
| `climbing`, `wall_normal`, `climb_focus`, `stamina` | bool, Vector3, Vector3, 0..1 | auto climb mode, recentre to the wall, lean toward the next hold, HUD ring |
| `grounded` | bool | head-bob only on the ground |
| `talking` | bool | tight OTS (3.0 m, FOV −8°) |
| `alert` | 0..1 | prefect nearby: arm +0.6 m, FOV +4° (off with reduced motion) |
| `move_input` + `facing_yaw` | Vector2 (y < 0 = forward), rad | loco_v2's sprint recentre: only when the stick points roughly camera-forward |

**Recentre** (climb: face the wall; sprint: behind the body, loco_v2's rule and 1.2 rate) is kept as an offset on top of yaw, so it also works when the host owns yaw (`external_look`). The host's yaw is never written. Steer movement with `get_move_basis()`, which includes the offset. Any look input by the player, a mode change, or aiming drops the offset.

Body visibility: the rig calls `target.set_camera_body_visible(visible, first_person)` when that exists, or else toggles `body_node.visible`.

## Default bindings (checked against godot_slice, Dec 11)
| Action | Keys / buttons | Note |
|---|---|---|
| `cam_pov_cycle` | **Y** | V is `route_view`, C is `low_cam`, K is Build Mode, P is photo mode. No free pad button |
| `cam_shoulder_swap` | middle mouse, X; **R3 while aiming** | X is only used inside Build and Photo mode |
| `cam_aim` | right mouse, LT | replaces player.gd's "hold RMB to drag-look" once the rig owns the look controls |
| `cam_breath` | Shift, L3 | read only while aiming (Run can't happen while aiming) |

## Verify
```bash
python3 tools/camera_rig_godot/verify/run_verify.py      # refuses (exit 3) if any Godot is running
python3 -m pytest -q tools/camera_rig_godot/verify/py_tests
```
