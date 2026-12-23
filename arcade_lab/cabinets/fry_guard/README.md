# FRY GUARD (cabinet #2)

"They only move when you're not looking." You stand on the pier with a tray of five fries. Gulls land left and right.
On the side you look at they freeze and look innocent; behind your back they hop.

- **LEFT / RIGHT** turns you, **STOMP** shoos the nearest gull on the side you look at, if it is within two hops.
  One hop away 50 points, two hops 20. The streak doubles the points after 5 shoos without losing a fry, triples them after 12.
- A stomp at nothing: every gull behind you hops at once.
- A gull that reaches you takes a fry. No fries left ends the run.
- After 75 seconds the last bus comes. Every fry left is worth 100.
- It gets faster every 15 seconds. From step 3 THE CAPTAIN needs two stomps. From step 4 a pigeon walks home across the
  pier: stomp at him and you lose 30 points.

Inputs come from `cabinet.json` (`actions`, `prompts`), all numbers from `tuning.json`, all words from the table at the top
of `view.gd`. Checked by `godot_slice/tools/fry_guard_check.gd` with three small players over 40 seeds: perfect eyes keep all
5 fries (about 6,600 points), 0.3 s of reaction time with mistakes keeps 4 (about 3,200, mostly tier A), random buttons lose
everything after about 31 seconds. No `bots.gd` for the lab's batch runner yet.
