# Handoff: in-game IDE (keyboard + mouse, VR, local API, MCP) - for Gamer Grok

From Codet, Dec 16 2026. Issac's ask: "make the in game ide work for vr and real gameplay on a keyboard and mouse or through api or mcp".
Addon (tested, MIT, original): `tools/ingame_ide_godot/addon/ingame_ide/`. README: `tools/ingame_ide_godot/README.md`.
I did **not** touch godot_slice. Everything below is for you to apply.

## 1. Copy the addon
```
cp -r tools/ingame_ide_godot/addon/ingame_ide godot_slice/addons/ingame_ide
```
It must live at `res://addons/ingame_ide/` (the theme loads `res://addons/ingame_ide/fonts/IBMPlexMono-Regular.ttf`).
Class names are all `Ide*`, `HarborScript`, `IngameIde`; none clash with godot_slice today (checked).
No plugin.cfg, no autoload, no project.godot changes needed.

## 2. Add the node (main.gd, next to the terminal, around line 170)
```gdscript
var ide: IngameIde          # with the other vars

# after: terminal = CampusTerminal.new() ... add_child(terminal)
ide = IngameIde.new()
ide.name = "IngameIde"
add_child(ide)
ide.use_campus_bridge(terminal.bridge)          # .py files run through the existing CampusOS sandbox
var desk := ide.make_desk_station(world_root, pc_transform)   # world_root = the Node3D the apartment desk lives in
desk.closed.connect(func(): player.frozen = false; Input.mouse_mode = Input.MOUSE_MODE_CAPTURED)
```
`pc_transform`: the monitor's spot on Jules's desk (the same place `_focus == "pc"` is computed from, `world.refs`). The
screen faces local +Z, centre at the transform origin, default 1.1 m x 0.48 m curved (radius 1.6 m). Override with
`make_desk_station(parent, xform, {"size": Vector2(0.9, 0.4), "radius": 1.4})`.

## 3. Plug into the existing desk interaction (main.gd `_interact()`, `_focus == "pc"`, ~line 881)
Replace `terminal.open()` with the 3D IDE (keep the Needs line):
```gdscript
elif _focus == "pc":
    Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    player.frozen = true
    ide.desk.open(player.camera)          # optional: tween player.camera to ide.desk.view_transform(0.62) first
    Needs.toast_delta(self, Needs.use_object(state, "pc", Needs.abs_min(clock)))
```
Keep `CampusTerminal` for the scripted lab / essay / revise flows (`run_command("workshop")`, `open_revise`, the hearing tests
call it directly). Issac decides later whether those move into the IDE (see "Decisions").

Add `ide.desk.is_open` to the two "UI owns input" checks so gameplay pauses while coding:
- line ~694: `if terminal.is_open or ide.desk.is_open or (arcade_host != null ...`
- line ~788: `var owned: bool = terminal.is_open or ide.desk.is_open or photo.active ...`
(and line ~777 `if terminal.is_open:` if that branch blocks movement keys).

## 4. Input keys
**No new InputMap actions.** It opens with the existing `interact` (E / pad X). While open, `IdeDeskStation._input` eats every
key and mouse event and calls `set_input_as_handled()`, so nothing reaches gameplay (it is added under main, so its _input runs
before main's). Keys used only while the IDE is open:
- Esc: leave fullscreen, then close (shares `pause_game`'s key, but the station consumes it first: make sure main's pause
  handler is in `_unhandled_input` or checks `ide.desk.is_open`).
- F11 fullscreen (free in godot_slice), Ctrl+Enter run, Ctrl+. stop, Ctrl+Space complete, Tab snippet / indent,
  Ctrl+Z/Y/S/A/C/X/V, arrows/Home/End/PgUp/PgDn (+Shift select, Ctrl word jumps).
- Avoided on purpose: Y (camera rig), V/C/K/P, F1/F2/F5/F8/F9 (help/quality/save/new/load), T/J/B/M/Q/G/Z/X/R.
- Gamepad: optional. Pad events are pushed into the SubViewport, so ui_* focus navigation works on buttons/file tree.

## 5. Agents (API + MCP) - optional, OFF unless started
`ide.start_api()` → 127.0.0.1 only, random token in `user://ingame_ide/api_session.json` (never printed).
Suggest: start it only when the game runs with `-- --ide-api` (like AgentBridge's `--agent-bridge`):
```gdscript
if "--ide-api" in OS.get_cmdline_user_args():
    ide.start_api({"port": 0})     # 0 = any free port; the session file tells MCP which
```
Port note: AgentBridge and CampusBridge both default to 8765; the IDE API defaults to 47615 / port 0 so it never collides.
Then agents use MCP: `/workspace/shared-tools/ingame_ide_mcp/.venv/bin/python /workspace/shared-tools/ingame_ide_mcp/server.py --client gamer-grok`.
Every agent action shows the gold "AGENT" chip in the IDE and "AGENT TYPING" over the monitor.

## 6. VR (later, when the game gets an XR mode)
`ide.make_vr_rig(xr_origin)` then `rig.start_xr()`; add pointers with `rig.add_pointer($XROrigin3D/RightHand)` (XRController3D:
trigger = click, grip = grab panel, thumbstick Y = scroll, X while grabbing = resize). `start_xr()` only calls OpenXR when
`xr/openxr/enabled` is on, so desktop builds stay clean. Comfort defaults in `IdeVrRig.COMFORT`.

### Kneeboard (VR, optional)
Idea from flight-sim kneeboards like OpenKneeboard (ideas only, no code). ` rig.add_kneeboard(left_hand_or_lap_node, xr_camera, {"layout": "output"})`
(or `"layout": "notes", "notes_path": "/home/jules/notes.txt"`). It shows when the player looks down (35 deg, with hysteresis),
or on the off-hand B/Y / menu button (`toggle()`). Grabbing it with a laser pins it in the world; the pointer resize works while
grabbed; `unpin()` sends it back to the hand keeping its size. Modes: look_down (default), toggle, always.

## 7. Game hooks for puzzles
`ide.register_host_function("bus_riders", func(stop): return riders_by_stop.get(stop, 0))` makes a HarborScript builtin.
Only plain data crosses (numbers, strings, lists, dicts). Starter files are seeded on a fresh save (`IdeCore.seed_starter_files`).
In-game files save to `user://ingame_ide/vfs.json` (one JSON file, separate from the game save).

## 8. Check after wiring
Run your usual smoke + walk to the PC, press E, click Run on the monitor, type, F11, Esc twice. Then
`python3 tools/ingame_ide_godot/verify/run_verify.py` still passes (it only uses a scratch project).

## Test status (Dec 16, 11:40 PM PT)
`verify/run_verify.py --live-mcp`: 298/298 Godot headless checks, live MCP drive of the running demo passed, 4/4 screenshots
(`tools/ingame_ide_godot/verify/shots/ide_contact_sheet.png`), 0 errors and 0 warnings, godot_slice unchanged.
`shared-tools/run_all_tests.sh`: 19 tools green (ingame_ide_mcp 22 passed; its live test is opt-in and runs from run_verify).

## Decisions for Issac (not blocking the wiring)
1. Should the desk PC open the new 3D IDE and keep the old terminal only for the story labs (my recommendation), or should the labs move into the IDE too?
2. Player puzzles in HarborScript (new, built-in, safe), Python through CampusOS (needs the backend running), or both?
3. Agent API: only with a dev flag (recommended), or a settings toggle players can turn on? LAN stays off either way.
4. Names "HarborNet IDE" and "HarborScript" are placeholders.
---

# Update Dec 16 2026, ~midnight PT: lab mode + embodied agents

## Issac's decisions
1. The desk PC opens the new IDE, and the story labs move INTO the IDE. (Answer: "Yes, and move the labs in too".)
2. Puzzles support both HarborScript (.harbor) and Python (CampusOS sandbox through IdeCampusAdapter). (Answer: "Both".)
3. Agent API: changed by Issac later the same night. AI agents are players. There is **no dev flag** any more. The API is a normal,
   always-on game feature, but it is embodied (see below). Localhost-only, the token and the rate limits stay as basic security.
4. "HarborNet IDE" and "HarborScript" stay as placeholder names.

## What was added (addon only; godot_slice untouched)
- **Lab mode.** IdeLabCatalog reads the existing lab definitions in their current format and never writes to them:
  - last_bus, the story lab "Does the last bus run empty?": brief and hints from godot_slice/scripts/terminal.gd (LAB_MAIL, HINTS, STARTER),
    checks, weights and the 252-row dataset from labs/last_bus_lab.py + labs/data/last_bus_ridership.csv. Same pass rule:
    score >= 0.75 and both busiest_stop and corrected_avg_by_stop right.
  - intro_python_01 (Grade Calculator) and harbornet_diag_00 (Ping Report) from tools/campusos/labs.py, with their hidden tests.
    Pass is 70%, as in CampusOS.
  - If the source files are not on disk (for example in an exported build), baked copies from Dec 16 are used.
- Each lab seeds /home/jules/labs/<lab>/ with the Python starter, a HarborScript starter and a read-only README. Existing player work is never overwritten.
- Side panel (desk, fullscreen and a VR "Lab" panel): lab list, brief, Python / HarborScript, Check, Hint, Term, Close. The top bar has a Labs button.
- Terminal pane for the labs that used terminal commands (last_bus, harbornet_diag_00): labs, lab [start] <id>, mail, hint, submit,
  python / harbor, ping <host> (fictional hosts only), transit (unlocked after last_bus), clear, help.
- Core commands, shared by keyboard, mouse, VR, API and MCP: lab_list, lab_start {lab, language}, lab_status, lab_submit, lab_hint,
  lab_language {language}, lab_close, terminal {command}.
- Signals on IngameIde (also core events with the same names, so API/MCP can poll them): lab_started(lab_id, data),
  lab_passed(lab_id, data), lab_failed(lab_id, data), lab_closed(lab_id, data). The data holds lab, title, language, passed, source,
  and score/checks/finding (last_bus) or percent/grade/failed_tests (CampusOS labs). A pass also has unlock_tool and first_pass.

## Embodied agents (API + MCP)
- The API is always available once the game calls ide.start_api(). Drop the -- --ide-api gating.
- A session is bound to one in-game character. IDE and lab calls only work while that character is seated at a PC station, and they act only
  on that station's IDE: its own open files, cursor, output and lab view. All stations share the in-game files and the lab progress.
- Not seated gives {"ok": false, "error": "not_seated", ...}. No session gives "no_session".
- Methods: spawn_character {name}, claim_character {character}, list_stations, sit {session, station?} (no station = any free PC),
  stand {session}, session_status {session}, leave_session {session}. Every other call carries session.
- Each PC belongs to one session at a time. The human follows the same rules: desk.open() refuses (and emits seat_refused) if an agent
  is sitting there, and an agent can't sit where the human sits. Sitting at another PC stands you up from the first.
- The AGENT chip and the "AGENT TYPING" label show only on the station where the agent is seated.
- MCP tools added (33 total): ide_spawn_character, ide_claim_character, ide_leave_session, ide_list_stations, ide_session_status,
  ide_sit, ide_stand, ide_lab_list, ide_lab_start, ide_lab_status, ide_lab_submit, ide_lab_hint, ide_lab_language,
  ide_lab_close, ide_terminal. The MCP ToolBox remembers its session after spawn/claim and sends it with every call.

## Wiring steps for Gamer Grok
1. Copy the addon as in step 1 above (it now also has ide_lab_catalog.gd, ide_labs.gd, ide_lab_panel.gd, ide_presence.gd).
2. Add IngameIde as in step 2, and call ide.use_campus_bridge(terminal.bridge) so Python checks work. You can add more PCs with
   ide.make_desk_station(parent, xform, {"station_id": "lab_pc_2"}). Each gets its own IDE state.
3. Desk PC opens the IDE (main.gd _interact(), _focus == "pc"):

       elif _focus == "pc":
           if ide.desk.is_taken():
               say("PC", "Someone else is using this PC.")     # an agent character is seated here
               return
           Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
           player.frozen = true
           ide.desk.open(player.camera)
           Needs.toast_delta(self, Needs.use_object(state, "pc", Needs.abs_min(clock)))

   Add ide.desk.is_open to the UI-owns-input checks (lines ~694, ~777, ~788), as in step 3 above.
4. Retire the old terminal entry points for labs. Don't open CampusTerminal for labs any more. The workshop (workshop / done),
   the hearing revision (open_revise) and the laptop's HarborNet browser (free_loop -> terminal.open_web()) are not labs, so keep
   CampusTerminal for those. Optional: when the IDE opens at the desk, run ide.core.execute("terminal", {"command": "labs"}) once so the
   lab list shows. Agent action terminal in agent_actions.gd can keep using the old terminal for non-lab commands, or be pointed at
   ide.core.execute("terminal", ...) for lab commands.
5. Hook the lab signals to the quests (replaces what terminal.gd _on_bridge did for tag "lab"):

       ide.lab_passed.connect(func(lab_id: String, d: Dictionary):
           if lab_id == "last_bus" and d.get("first_pass", false):
               if academy.award(2, "Intro to Python lab (green suite)", "python_lab"):
                   MacroSkills.record(state, "python_lab", clock.day)
               amb.play("res://audio/sfx/lab/lab_artifact_acquired.ogg", -2.0)
               # finding / evidence for the hearing: d["finding"]
           # intro_python_01 / harbornet_diag_00: d["unlock_tool"] is grade_checker / ping_sweep
       )
       ide.lab_failed.connect(func(lab_id, d): amb.play("res://audio/sfx/lab/lab_fail_funny.ogg", -5.0))
       ide.lab_started.connect(func(lab_id, d): pass)
       ide.core.event.connect(func(n, d): if n == "lab_hint": state.flags["lab_hints"] = d["used"])

   Hint counts and passed labs live in ide.presence.shared_lab_state (passed, unlocked, hints). Save or load it with the game save if wanted.
6. Agents: start the API unconditionally after creating the stations: ide.start_api({"port": 0}). Agents then call
   spawn_character, list_stations, sit, and only then IDE or lab calls. Nothing is gated by a launch flag.
7. Check: python3 tools/ingame_ide_godot/verify/run_verify.py --live-mcp.

## Sit-down transition (added Dec 17 2026 by Codet)
Research: `tools/ingame_ide_godot/research/pc_transition_research.md`. New file: `addon/ingame_ide/ide_transition.gd` (copy the whole addon again).
The transition is **off by default**: `desk.open()` / `close()` behave exactly as before. Turn it on per desk:

    var tr := ide.desk.enable_transition()          # opts: {"skip": true, "vr_mode": true, "first_person": true,
                                                    #        "move_camera": false, "focus_mode": "fullscreen", "timings": {...}}

States: IDLE -> APPROACH (prompt "E  Use PC" within 2.2 m) -> SITTING (sit pose, camera lerp to the seated view at 1.25 m,
then dolly to 0.62 m) -> FOCUSED (diegetic; F11 fullscreen) -> STANDING (exit, reversed) -> APPROACH/IDLE.
FOCUSED --interrupt("npc_approaching")--> SEATED_GLANCE (pull back, IDE stops taking input, still seated); resume() returns.
Reasons containing danger / alarm / caught / combat, or interrupt(reason, true), stand up and exit.
Default timings (s): camera_lerp 0.55, dolly 0.45, glance 0.35, exit_dolly 0.4, stand 0.7, sit pose 0.8, vr_fade 0.25.
The world is never paused.

Wiring:
1. Every frame: `ide.desk.update_proximity(player.global_position)`.
2. Interact at the PC: `if not ide.desk.request_use(player.camera): ...` (false = refused, `seat_refused(station, occupant)` fires).
   Freeze movement while `ide.desk.transition_state() != "IDLE"` and not APPROACH. Esc in FOCUSED runs STANDING; `closed` fires
   when standing ends, so unfreeze there (your existing closed handler works).
3. Animations: `tr.sit_pose_requested(actor, station)` and `tr.stand_pose_requested(actor, station)`; actor is "player" or an
   agent character id. Play the sit / stand clip on that character.
4. Camera: by default the station moves the Camera3D you pass. If your camera is driven by a rig, pass
   {"move_camera": false} and follow `tr.camera_pose_requested(xform, seconds, phase)`.
5. Interrupts: call `ide.desk.interrupt("npc_approaching")` when an NPC starts talking to the player at the PC, and
   `ide.desk.resume()` when the talk ends. `ide.desk.interrupt("danger")` exits.
6. Signals on the desk: `transition_state_changed(old, new)`, `focus_entered(actor)`, `focus_exited(actor, reason)`.
   Also on the transition: `prompt_changed(visible, text)`, `glance_requested`, `interrupted(reason, outcome)`.
7. VR: `enable_transition({"vr_mode": true})`. No camera motion: fade to black (0.25 s), place the panels on
   `tr.vr_panels_place_requested(show)`, fade in. `tr.vr_fade_changed(alpha)` drives your fade overlay if you prefer your own.
   In SEATED_GLANCE the player cannot press resume; call `ide.desk.resume()` from your NPC dialogue end.
8. Agents: nothing to wire for logic. An API/MCP `sit` starts SITTING -> FOCUSED with the same timings, `stand` runs STANDING.
   Walk the agent character to the chair yourself before or during SITTING (the addon has no pathfinding); the pose signals
   tell you when to sit and stand. Agent transitions never move the player's camera and never open human input.
9. Accessibility: `enable_transition({"skip": true})` makes every change instant with a camera snap.

Checks: verify/run_verify.py -> 461 Godot checks (365 old + 96 pc_transition), live MCP passed. Transition frames:
`tools/ingame_ide_godot/verify/shots/ide_transition_sheet.png` (demo `--transition-shots=DIR`).

## Transition decisions (Issac, Dec 17 2026, 12:40 AM PT)
- Sitting at the PC shows the IDE on the monitor (diegetic). F11 toggles fullscreen. Keep this default.
- An NPC walking up puts the player in SEATED_GLANCE (stays seated, looks away); call resume() when the interruption ends. Only danger reasons stand the player up.
