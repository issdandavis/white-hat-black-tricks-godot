# Handoff: camera_rig → Gamer Grok

- **From:** Codet (Dec 11, 2026)
- **What:** `tools/camera_rig_godot/addon/camera_rig/` is a smooth over-the-shoulder / first-person / climb / aim-hunt / framing camera rig. It's a separate addon that sits alongside Graphy 2's locomotion and doesn't replace it.
- **Why:** Issac's Dec 11 ask: "POV of the character to feel smooth, so over the shoulder or first person options… look up climbing and hunting games".
- **Done when:** in godot_slice, Y switches between over-the-shoulder and first person, right mouse / LT aims with zoom, X / middle mouse swaps shoulders, walls pull the camera back while climbing, dialogue uses the two-shot, all existing scripted shots still match, and controls_regression stays green.
- **Proof (final run 13:16 PST, Dec 11):** verify OK: 246/246 headless checks, 7/7 mode screenshots, 0 errors/warnings, godot_slice unchanged. `tools/camera_rig_godot/verify/verify_report.json` and `verify/shots/camrig_*.png` (plus `camrig_contact_sheet.png`).
- **Research:** `studio/design-research/CAMERA_POV_CLIMB_HUNT_DEC11.md`.

I didn't edit godot_slice. Every step below is for you to apply.

---

## How it fits Graphy 2's locomotion (`skin_mesh_movement_fix`, loco_v2)
- **Movement stays Graphy 2's.** The rig only places the camera. Their `LocoFeel` speeds, turns and stick shaping are untouched.
- **The rig's on-foot shape uses Graphy 2's CAM_V2 numbers.** Walk is 3.8 m / h 1.38, jog 4.1 / 1.4, sprint 4.5 / 1.4. FOV goes 58 → 65 (here a smooth +0…7° kick by speed). Talk is 3.0 / 1.55. Rest pitch is −0.12. So turning the rig on doesn't change today's look on foot; it adds the new modes on top. For the older v10 §8 numbers, set `rig.gait_shape = CamRigModes.GAIT_SHAPE_V10`.
- **Physics interpolation:** Graphy 2 turns it on for the player subtree. The rig ticks in `_physics_process` (`update_in_physics = true`, the default), so it interpolates with Jules. Call `rig.snap()` after a teleport; it also calls `reset_physics_interpolation()`.
- **Recentre parity:** see step 4. The rig's sprint recentre copies loco_v2's rule and rate, and it never writes the player's yaw.
- **Only one thing should shape the right stick.** If player.gd keeps its look code (`LocoFeel.look_input`), use **Option A** below and the rig never reads the stick. If the rig owns look (Option B), remove the player's look code.
- **Shared interface:** the locomotion contract. Hint keys are `velocity`, `gait`, `crouch`, `climbing`, `wall_normal`, `climb_focus`, `stamina`, `grounded`, `talking` and `alert`, plus `set_camera_body_visible(visible, first_person)`. It's listed in the README and at the top of `camera_rig.gd`. If loco_v2 renames `gait` values, map them in `get_camera_hint()`.

## Option A (recommended first): the player keeps yaw/pitch, the rig places the camera
This is the smallest change. Around 20 call sites set `player.yaw`, `player.pitch`, `player.camera` and `player.spring`/`cam_pivot` (main.gd, beats.gd, academy.gd, day_one.gd, v8_demo.gd, agent_bridge.gd, dive.gd, hearing.gd, player_build). Option A keeps all of them working except the direct `spring`/`cam_pivot` pokes (step 5).

1. **Copy the addon** (keep it in sync with `tools/camera_rig_godot/addon/camera_rig/`):
   `cp -r tools/camera_rig_godot/addon/camera_rig godot_slice/addons/camera_rig` (back up godot_slice first, as usual).
   Add to CREDITS.txt: "camera_rig addon: original, MIT (White Hat, Black Tricks team)".
2. **Bindings.**
   - `input_config.gd` DEFAULTS: add
     `"cam_pov_cycle": [{"key": "Y"}], "cam_shoulder_swap": [{"mouse": 3}, {"key": "X"}], "cam_aim": [{"mouse": 2}, {"axis": "LT"}], "cam_breath": [{"key": "Shift"}, {"pad": "L3"}],`
   - `main.gd` `keys` table: add `"cam_pov_cycle": [KEY_Y], "cam_shoulder_swap": [KEY_X], "cam_breath": [KEY_SHIFT]`.
   - `rebind()` groups these with "world", so conflict-swaps work. Remember that Shift (run) and L3 (manual) are deliberately shared with breath (aim-only).
   - `tests/controls_regression/controls_regression.json` (InputMap binding checks): add the four actions.
3. **player.gd `_ready()`**, after building the model. Keep the old camera behind a flag, like loco_v2's `--old-loco`:
   ```gdscript
   var use_rig := not ("--old-cam" in OS.get_cmdline_user_args())
   var rig: CameraRig
   ...
   if use_rig:
       rig = CameraRig.new()
       rig.name = "CameraRig"
       rig.external_look = true             # player.gd keeps yaw/pitch (everyone else writes them)
       rig.use_builtin_input = true         # POV / shoulder / aim / breath keys (mouse look stays in player.gd)
       add_child(rig)
       rig.attach(self, {"yaw": yaw, "pitch": pitch})
       rig.settings.load_file()
       rig.body_node = null                 # we implement set_camera_body_visible below
       camera = rig.camera                  # player.camera keeps working for main/dive/beats/player_build
       spring = rig.arm                     # (read-only use; see step 5 for writers)
   else:
       ... existing cam_pivot / SpringArm3D / Camera3D code ...
   ```
   With `external_look`, the rig ignores mouse motion for yaw/pitch, so player.gd's `_unhandled_input` mouse look stays as it is. Delete the `Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)` drag-look branch, because right mouse is now aim.
4. **player.gd `_update_cam(delta)`:** when `use_rig`, replace the body with:
   ```gdscript
   rig.set_look(yaw, pitch)
   var mi := LocoFeel.move_input("move_left", "move_right", "move_forward", "move_back")
   rig.set_locomotion_hint({"velocity": velocity, "gait": gait if Vector2(velocity.x, velocity.z).length() > 0.2 else "idle",
       "move_input": mi, "facing_yaw": model.rotation.y,   # loco_v2 sprint recentre (only when the stick points camera-forward)
       "crouch": low_cam, "climbing": climbing, "grounded": is_on_floor(), "talking": model.talking,
       "alert": 0.0})   # Phase 2: authority proximity x trouble meter
   if board_state == "ride": rig.set_mode("ots")   # board keeps OTS; first person on a board = sick
   return
   ```
   Then add the body toggle:
   ```gdscript
   func set_camera_body_visible(v: bool, first_person: bool) -> void:
       if _model_hidden_by_other: return
       model.visible = v
       if first_person and model.has_method("set_head_visible"): model.set_head_visible(false)   # HeroModel: hide head/hair/cap
   ```
   (The old "hide Jules inside 0.9 m" logic is now in the rig, with the same 0.9 / 1.1 m hysteresis.)
   - **Aim-facing:** while `rig.aiming`, turn Jules to face the camera's forward (`-rig.get_move_basis().z`), as third-person shooters do.
   - **Climbing:** `try_parkour` / `_try_ledge_grab` already set `climbing`, and the hint passes it on. The rig then pulls back and recentres. Pass `wall_normal` from the ledge ray if you have it.
5. **Scripted shots that write `player.spring` / `cam_pivot`** (main.gd `_cam`, `_pose`, `_take_screenshots`, the 27 low-street shot): replace with
   `player.rig.pose_orbit(pos + Vector3(0, 1.4, 0), yaw, pitch, dist, fov, 0.0)` and call `player.rig.release_framing()` when done.
   `pose_orbit` uses exactly the old `cam_pivot.rotation = (pitch, yaw)` + spring-length geometry, and it ignores walls, so shots won't move. Lines: main.gd 1147-1151, 1160, 1186-1188, 1338-1342, 1410-1413.
6. **Dialogue / sit / cutscene:**
   - `beats` lunch / couch: `player.rig.frame_sit(seat_pos, seat_yaw)`, then `release_framing()`.
   - NPC talk: `player.rig.frame_dialogue(npc.global_position)`.
   - `cutscene_player.gd` 3D beats: `frame_shot(cam, look, fov, 0.4)`.
   Each one blends in and out over 0.4-0.5 s.
   **Recentre:** the rig reproduces loco_v2's sprint recentre (same 1.2 rate, same "stick points camera-forward" gate: `mi.y < -0.3 and absf(mi.x) < 0.5*absf(mi.y)`) and adds the climb wall-facing recentre. It keeps them as an offset on top of your yaw, so player.gd's yaw is never written and scripts that read it see no change. The offset is dropped on any look input, on a mode change, and when aiming starts. Movement already steers with `Basis(Vector3.UP, yaw)`, which matches the recentred view only while no recentre is active. For exact parity, steer with `rig.get_move_basis()` instead (it's the camera's view yaw, offset included). Any look input from the player drops the offset at once.
7. **Turn the rig's input off** in Build Mode, photo mode, menus, terminal, Dives and the gesture wheel: `player.rig.input_enabled = false` (photo mode and Dive already own their cameras). Also set `rig.input_enabled = not frozen` every frame.
8. **Settings UI** (pause → Camera): bind sliders to `rig.settings` (`fov`, `fov_first_person`, `head_bob`, `fov_kick`, `sway`, `mouse_sensitivity`, `pad_sensitivity`, `invert_y`, `reduced_motion`, `auto_recenter`, `fp_body`, `hold_to_aim`), then call `rig.settings.save()`.
9. **Agent bridge** (optional): add `obs.camera = player.rig.get_state()` and the actions `camera {pov|shoulder|aim:on/off}`, so AI playtesters can try every mode.

## Option B (later): the rig owns look
Set `rig.external_look = false`. Delete player.gd's mouse/stick look and read `yaw = rig.yaw` where scripts need it, or keep a `yaw` property that forwards to the rig. Every writer of `player.yaw`/`pitch` then has to go through `rig.set_look()`/`rig.yaw`. This is cleaner, but it touches about 15 files, so do it after Option A is proven.

## Conflicts I found (please decide)
- **V** is already `route_view`, so the POV key defaults to **Y**. If you'd rather have V, move `route_view`, and `CamRigInput.DEFAULTS` + the test will follow.
- **Pad has no free button for POV.** Back = save, the D-pad is fully used (DRIGHT = gesture wheel), L3 = manual and R3 = low_cam. The rig gives R3 → shoulder swap **while aiming** only. Suggestion: hold Back (0.5 s) = POV cycle, tap Back = save.
- **Right mouse:** player.gd drag-looks with RMB when the cursor is free, and the Dive ADS uses RMB inside Dives. The rig's aim is the overworld-only RMB, so turn rig input off in Dives (step 7).
- **`low_cam` (C)** overlaps with the rig's crouch modifier. Simplest: pass `low_cam` as `crouch` in the hint (step 4) and drop the old low-cam numbers.

## Test commands
```bash
python3 tools/camera_rig_godot/verify/run_verify.py         # scratch project; refuses while any Godot runs
python3 -m pytest -q tools/camera_rig_godot/verify/py_tests  # godot_slice bindings reader + no hard key conflicts
/workspace/shared-tools/run_all_tests.sh                     # includes camera_feel (maths + Godot port sync)
```
