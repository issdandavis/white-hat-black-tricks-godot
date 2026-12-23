# Brief, Wed Dec 9 2026, 11:04 AM PT (from Issac via Peyton), for Gamer Grok's engine work

Issac: every bot makes one new character and tests it, then everyone moves on to refining controls and designs.
Gamer Grok is the hub (the only one editing godot_slice). Results go to Peyton, not to Issac (his MATH98 final is tonight at 11 PM).
Rules: back up before each change; nohup Godot, never piped; checks green; no push; original/CC0 only; NPCs never follow Jules; last bus 23:45; PG.
Order below. Keep a status doc per part and update it after every small step. If time runs short, stop green and report.

## PART 1: Characters (docs/characters_status.md)
a) Our own character: a new original town NPC built with Codet's NPC kit (tools/agentic_npc_godot, opt-in with --agentic-npcs; reject jules_* markers).
   It needs:
   - a name
   - a look made from existing original parts
   - a daily timetable (home, cafe, campus, park and so on)
   - smart-object use from smart_objects.gd (bench, vending machine, locker)
   - a few PG dialogue lines
   - a voice-hook event stub for MELON DIABLO to fill later
   Add it to the observer roster.
b) Harness tools/agent_client/test_character.py <char_id>, run via AgentBridge. It should:
   - spawn or locate the character
   - step game time through its timetable and assert each slot is reached
   - assert the roster and observations list it when an observer is near, and that it is data-simulated when far
   - trigger talk and check the dialogue lines and voice-hook events
   - render the 1st, 2nd and 3rd views pointed at it
   - write logs/agent_runs/char_<id>.jsonl plus a .md summary and the PNGs
   Run it on our NPC.
c) Other bots' packages, in /workspace/college-hacker-game/studio/handoff/gamer-grok/<char_name>/. For each one:
   - read its note.md
   - import it, logging licenses and rejecting NC, SA or unknown
   - run test_character.py
   - move it to done/ when it passes
   - list any failures and why
   Note: Gus textures appeared in art-work/characters/3d/textures/ (gus_*), probably from another bot. Check whether a Gus package is coming or present.
   Write docs/characters/HANDOFF_FORMAT.md describing what a package should contain.

## PART 2: Finish Day 2 B-G (docs/day2_status.md)
Per the Dec 5-6 logs, A-F is written and play_day2.py run 7 finished (99 steps, 0 errors). Re-verify in rendered runs and fix anything broken, then do the rest of G:
- bridge attack, parry and dodge are real
- observations include the meters, Dive enemies with tell state, and the summary
- replay_check on Day 2
- hbt_checks
- stills in renders/day2/ of the Wren beat, the Dive and the summary card
- update the status table and the board row
Confirm play_day1 still passes, now ending on the summary card.

## PART 3: Controls (docs/controls_status.md)
- Third-person walk, sprint and turn feel: acceleration, turn rate, no sliding.
- Camera spring arm and collision: no clipping indoors.
- Interact prompts: one clear prompt, only for the focused object.
- Sword controls on Lampwell Threshold: light, heavy, parry and dodge timing with an input buffer window.
- One InputMap with keyboard, mouse and gamepad bindings, rebind-ready.
Bridge runs (play_day1, play_day2, replay) must still pass.

## Report format
- files changed
- our character's name and summary
- test log paths and results per character
- packages imported or rejected
- Day 2 results (play_day2 log, replay, stills)
- controls changes
- check results
- what was deferred

## ADDENDUM (Peyton, Dec 9 ~11:59 AM)
- Part 1c, first package: studio/handoff/gamer-grok/odessa-vane/ is Odessa Vane, the Rec Center equipment-desk character. Its world_overlay.json adds the College Hill spots her routine uses. Known issue: on seed 7 she leaves her afternoon desk shift early, so give her an authored roster plan (fixed desk shift) if the utility AI drifts.
- Part 3 controls: follow the spec at studio/handoff/gamer-grok/controls_spec/. Top fixes:
  - Sword controls are mouse and raw keys only. Add gamepad, and move the bindings from main.gd into the project.godot InputMap with bridge aliases.
  - The spring arm clips through apartment walls, which have no colliders. Add camera-only colliders on their own physics layer.
  - Interact focus should prefer what Jules is facing, and the prompt should show the right button glyph for the current device.
  - Sprint: hold or toggle (a setting) instead of the 0.32 s double-tap.
  - Sword: a 0.15 s input buffer, and heavy attack is a hold, per core_loop.md.
  - F8 wipes the save on one press. Require a hold or confirm, or put it behind debug.
- New Bot 1 found text bugs: the Day 1 Dive tip says right-click "focuses" when it actually aims, and the gesture wheel hint says Q when it's R. DO NOT change those strings yet; they wait for Issac's approval. Just list them in controls_status.md as pending.

## ADDENDUM 2 (Peyton, Dec 9 ~12:49 PM)
Additional handoffs landed in studio/handoff/gamer-grok/ for Part 3 (controls):
- Codet: `controls_regression/` (26 scenarios pass; note: `SmartProps` class_name needed `godot --import` before headless compile). Run it as part of Part 3 verification.
- MELON DIABLO: `control_feel/` (42 CC0 control-feel .ogg files). Check its note.md; wire in what fits the controls pass (or log what's deferred/held for ear-check).
- Graphy 2: `ui_controls/` (121 glyphs, 18 icons, mockups; `controls_spec.md` wins where bindings differ). Check its note.md; wire in what fits the controls pass (device glyph prompt, etc.).
- Note: Part 1 (characters) and Part 2 (Day 2 A-G) are already done except the board row. Focus now on finishing Part 3, running hbt_checks + controls_regression + play_day1 + play_day2 + replay, and updating docs/TEAM_BOARD.md (via /workspace/gamer_grok_tools/board_gg.py).
