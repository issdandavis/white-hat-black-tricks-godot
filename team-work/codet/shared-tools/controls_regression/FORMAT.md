# controls-regression/1: input-script format

One JSON file describes a whole controls test. `controls_regression.py validate FILE` checks it (exit 2 on a
mistake); `compile` turns it into the tick-based form the Godot driver plays. The driver never judges; Python
does, from the trace it writes.

```jsonc
{
  "format": "controls-regression/1",
  "name": "my_game_controls",             // identifier
  "main_scene": "res://scenes/main.tscn", // loaded unchanged and added to the root
  "game_args": ["--day1"],                // user args after "--" (the game's own switches)
  "physics_hz": 60, "seed": 1337,         // fixed tick rate; seed() is called before the scene loads
  "boot_ticks": 120,                      // physics ticks to let the game finish _ready / deferred starts
  "window_size": [1280, 720],             // optional: pins the (tiny) headless window so mouse deltas match a player's
  "bindings": {"interact": ["E"]},        // optional: InputMap must contain these keys for the action
  "probes": {                             // what to record every tick
    "pos": {"node": "$player", "expr": "global_position"},
    "hint": {"node": ".", "expr": "hud_hint.text", "volatile": true}   // volatile = ignored by --runs N determinism check
  },
  "signals": [{"id": "closed", "node": "$terminal", "signal": "closed"}],  // counted per scenario
  "setup": [ /* ops run once, after boot */ ],
  "scenarios": [ /* see below */ ]
}
```

## Nodes and expressions
`node` is one of: `"."` the main scene root; a path relative to it (`"World/Player"`); an absolute path
(`"/root/AgentBridge"`); or `"$prop.chain"` = read a property chain from the root script (`"$player"`, `"$world.root"`).
`expr` is a dotted chain evaluated on that node: properties on objects, `.x/.y/.z` on vectors, keys on dictionaries,
`name[3]` indexes arrays, and `name()` calls a no-argument method (`is_on_floor()`; `size()` / `length()` work on
arrays, dictionaries and strings). Vectors are recorded as `[x, y, z]`.

## Ops (setup, teardown, timeline entries)
| op | fields | what it does |
|---|---|---|
| `press` / `release` | `action`, `strength?` | `Input.action_press/release` (bypasses the keymap) |
| `key` | `key` (Godot name: `D`, `Shift`, `Space`, `Escape`, `Left`), `pressed?` (default true) | a real `InputEventKey` through the InputMap |
| `mouse_button` | `button` (left/right/middle), `pressed?` | real mouse button event |
| `mouse_motion` | `dx`, `dy` | real relative motion; carries the currently held button mask |
| `joy_axis` | `axis` (left_x, left_y, right_x, right_y, trigger_left, trigger_right), `value` -1..1 | real joypad motion |
| `joy_button` | `button` (int), `pressed?` | real joypad button |
| `set` | `node?`, `prop` (dotted: `model.rotation`), `value` | set a property (teleport, reset state) |
| `call` | `node?`, `method`, `args?` | call a method (`stand_up`, `set_gait`) |
| `release_all` | | release everything the script pressed |
| `note` | `text` | prints `CTRL_NOTE` to the log |

Values: numbers, strings, bools, arrays; `{"v3": [x,y,z]}`, `{"v2": [x,y]}`; and a **runtime value**
`{"from": {"node": ".", "expr": "town_npcs[2].global_position"}, "add": {"v3": [1,0.1,0]}}` = "read this from the running
game (plus an offset)". Everything the script presses is released at the end of each scenario.

## Scenarios
```jsonc
{ "id": "walk_right", "control": "walk",      // control = walk | sprint | interact | camera | other  (groups the report)
  "description": "D at yaw 0 strafes +X.",
  "duration": 2.8,                           // seconds of physics ticks to record
  "pre_ticks": 3,                            // ticks to settle after setup, before t=0 (default 3)
  "setup": [ ... ], "teardown": [ ... ],
  "timeline": [                               // t in seconds or tick in physics ticks; sorted, stable for ties
    {"t": 0.2, "op": "key", "key": "D"},
    {"t": 2.2, "op": "key", "key": "D", "pressed": false},
    {"t": 0.6, "op": "mouse_motion", "dx": 20, "dy": -10, "repeat": 10, "every_ticks": 3}   // repeat + every / every_ticks
  ],
  "metrics": { "plateau": {"fn": "mean_hspeed", "probe": "vel", "t0": 1.0, "t1": 2.2, "track": true} },
  "asserts": [ {"metric": "plateau", "op": "approx", "value": 1.5, "tol": 0.1, "why": "WALK = 1.5 m/s"} ] }
```
Sampling: at the start of tick k the driver records the state produced by tick k-1, then applies the events due at
tick k. So `t=0` events show up in the sample at t=1/hz.

## Metric functions (`fn`)
All take optional `t0`/`t1` (seconds, inclusive). `probe` names a probe; `comp` picks a vector component (`x|y|z|0|1|2`).

| fn | returns |
|---|---|
| `max_hspeed`, `mean_hspeed`, `final_hspeed` | horizontal (x,z) speed of a velocity probe (default probe `vel`) |
| `time_to_hspeed` (`value`) | first time speed >= value, else -1 |
| `distance`, `heading_dot` (`dir:[x,z]`), `lateral_drift` (`dir`) | horizontal displacement of a position probe (default `pos`); cosine to a direction; sideways deviation from the straight line |
| `min`, `max`, `mean`, `first`, `last`, `delta`, `max_abs_step` | scalar aggregates of a probe/component |
| `any_true`, `first_true_time` | booleans (or numbers >= 0.5) |
| `final_string`, `any_string` (`contains`) | string probes |
| `signal_count` (`id`) | how many times a declared signal fired |
| `follow_distance`, `follow_alignment` (`target`, `cam`, `yaw`) | camera rig: mean 3D distance; cosine of (camera - target) on the ground vs "behind the yaw" = (sin yaw, cos yaw) |
| `const` (`value`) | a number |

`"track": true` (or `{"abs": 0.05, "rel": 0.03}`) on a metric records it in the baseline; later runs flag drift beyond
`max(abs, rel*|baseline|)`.

## Asserts
`op`: `approx` (`tol` absolute), `rel` (`tol` fraction), `gt ge lt le eq ne`, `between` (`value: [lo, hi]`),
`true`, `false`, `contains`. `value` may be `{"ref": "other_scenario.metric" | "local_metric", "mul": 2.0, "add": 0}`
so "sprint is more than 3x walk" survives a speed retune. `why` is shown in the report.

## Trace (driver output, `controls-trace/1`)
`{godot, physics_hz, seed, errors[], bindings{action:{exists,events[],deadzone}}, completed, scenarios{id:{ticks, samples[{k,t,<probe>...}], signals[{id,k}]}}}`.
`errors` are *harness* problems (a node/probe/signal the script needs is missing, an op failed): they fail the run.
