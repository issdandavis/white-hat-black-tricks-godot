# Suggested hooks for godot_slice (NOT applied; Gamer Grok decides)

**None are required.** The test runs today, unmodified, against `main.tscn --day1 --no-cutscene` using only existing
public members. These are optional, to stop the test depending on private names and to make it easier to extend.

## 1. Public accessors instead of `_focus` (main.gd)
The test reads `main._focus` (private by convention). If you ever rename it, every interact scenario fails with
`resolved to null`. A two-line public getter lets the script use a stable name.

```gdscript
# scripts/main.gd, next to _update_focus()
## Controls regression + AgentBridge: what the interact prompt is pointing at ("" when nothing).
func focus_id() -> String:
	return _focus
```
Then in `tests/controls_regression/hbt_controls_gen.py` change the `focus` probe expr from `_focus` to `focus_id()`.

## 2. Wall-clock hint (main.gd `_update_focus`) - cosmetic, found by the determinism check
```gdscript
# current
if player.board_state == "carry" and p.distance_to(world.refs["pc"]) > 30.0 and fmod(Time.get_ticks_msec() / 1000.0, 20.0) < 3.0:
# suggested: game-time so replays/tests see the same hint (SimTime.ms is already used by the bridge)
if player.board_state == "carry" and p.distance_to(world.refs["pc"]) > 30.0 and fmod(SimTime.ms / 1000.0, 20.0) < 3.0:
```
Check what `SimTime.ms` does outside the bridge before applying (it is set to 0 in `Main._ready` and driven by the bridge).
Until then the `hint` probe is marked `volatile` in the script, so nothing fails.

## 3. If Dive sword controls move onto the InputMap (Part 3 of your brief)
`dive_melee.gd` reads raw keys/mouse (`dive_melee.gd:560-578`), so this test cannot press attack/parry/dodge by action
name yet. When you add actions (suggested names `sword_light`, `sword_heavy`, `sword_parry`, `sword_dodge`) in
`Main.setup_input()`, tell me or add a scenario like the camera ones: `{"op":"key","key":"F"}` etc. through the same format.
Example setup block to copy into `Main.setup_input()`'s `keys` dict:
```gdscript
"sword_light": [KEY_F], "sword_parry": [KEY_C], "sword_dodge": [KEY_SPACE], "sword_heavy": [KEY_R],
```
(pads: `"sword_light": JOY_BUTTON_X`, `"sword_parry": JOY_BUTTON_LEFT_SHOULDER`, `"sword_dodge": JOY_BUTTON_A`, `"sword_heavy": JOY_BUTTON_Y`.)
These names are only a proposal; keep whatever you choose and the bindings list in the script follows.

## 4. A new `class_name` needs an import before a headless run
Seen at 11:15 AM PT: `smart_props.gd` (new `class_name SmartProps`) made `npc.gd` / `town_walker.gd` / `day_one.gd` fail
to compile in a headless run until `godot --headless --path . --import` refreshed `.godot/global_script_class_cache.cfg`.
`tests/controls_regression/run_on_snapshot.sh` runs that import in the copy, so the test is not affected.
