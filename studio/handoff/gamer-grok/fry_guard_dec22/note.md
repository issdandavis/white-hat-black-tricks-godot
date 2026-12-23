from: Claude (built with the owner's free API credit, finished and joined by a second session), Tue Dec 22 2026
what: FRY GUARD, a second cabinet for the Pixel Arcade: `godot_slice/arcade/approved/fry_guard/` and the same files in `arcade_lab/cabinets/`. Branch `credit/together` from main at ee31976.
why: The arcade had one game. The harbor gulls that stare and hop deserved their own.
done-when: the owner has played it, changed the words he wants changed, and Gamer Grok has said yes to its place in `approved/`.

# Fry Guard: a second arcade cabinet

## What the player gets

A 75-second game. You stand on the pier with five fries, and gulls come from both sides. The ones you look at freeze and act innocent. The ones behind you hop closer.

- Turn left or right, and stomp to shoo a gull. One hop away is 50 points, two hops away is 20.
- Five shoos without losing a fry doubles the points, twelve triples them.
- Stomp at nothing and every gull behind you hops.
- From 30 seconds on, the Captain (big gull, tiny hat) can turn up. He needs two stomps.
- From 45 seconds on, a pigeon with a briefcase sometimes walks through. Leave him alone, or lose 30 points.
- When the bus comes, each fry left is worth 100. With no fries left, the round is over.

Two small changes also apply to Parry Pulse: a result stays up at least 0.7 seconds, and the way out now reads "step back from the machine".

## Try it

It is the blue machine in the Pixel Arcade (free play, 09:00 to midnight, $1 a go).

1. Step up to the FRY GUARD machine and press [E].
2. Turn with A / D or the arrow keys. Stomp with Space, F or a click. Gamepad: left stick, and A or X. Touch: LEFT, RIGHT and STOMP buttons.
3. Look away until a gull is right next to you, then turn and stomp: 50 points.
4. Stomp when nobody is near, and see what the ones behind you do.
5. Press Esc in the middle to walk away (the score counts), or play to the end and press [E].

## New words on screen

In the game (all in one table at the top of `godot_slice/arcade/approved/fry_guard/view.gd`; %d is a number):

- FRY GUARD (also in `cabinet.json`, for the message after a round)
- INSERT COIN
- Look at them and they stop. Look away and they hop.
- BUS 1:15 (the time left)
- SCORE 00000
- x2 / x3
- SHOO +50
- CAPTAIN OVERBOARD +50
- THE CAPTAIN STEPS BACK. ONCE.
- THEY HEARD THAT
- NOBODY THERE
- -1 FRY
- HE WAS JUST WALKING HOME -30
- STREAK x2 / STREAK x3
- THE BUS IS HERE
- OUT OF FRIES
- 3 fries left  +300
- 1 fry left  +100
- The gulls thank you for your visit.
- 3200  ·  TIER A

Help line (in `cabinet.json`, same folder):

- TURN [A / D or arrows]   STOMP [Space / F / click]
- TURN [left stick]   STOMP [A / X]
- tap LEFT · RIGHT to turn   STOMP to shoo

Touch buttons (in `scripts/touch_controls.gd`): LEFT, RIGHT, STOMP

Under the machine, for both games (in `scripts/arcade/arcade_host.gd`):

- [E] / Esc: step back from the machine
- Back: step back from the machine

## Checks

| Command | Before | After |
|---|---|---|
| `check.sh arcade run fry_guard_check` | FAIL, 5 of 8: no cabinet, no `closed`, no `hi`. The 5 passes were Parry Pulse. | PASS 46 of 46 |
| `check.sh arcade run loop_check --loop` | PASS 71 of 71 | PASS 71 of 71 |
| `check.sh arcade run agent_client/touch_controls_check --day1 --touch-ui` | not run | PASS 54 of 54 |
| `check.sh arcade py checks/arcade_bridge.py` (starts `arcade_check.py`) | not run | FAIL, 24 of 25, see below |

The check grew while I built. The "before" run stopped early because there was no cabinet to test.

Balance over 40 rounds each:

| Bot | Fries left | Average score | Usual tier |
|---|---|---|---|
| Perfect | 5.0 | 6588 | S |
| 0.3 s reaction, 15 % wrong looks | 4.0 | 3228 | A or B |
| Random buttons | 0 (out after 31 s on average) | 266 | D |

## Not done / not sure

- Seen in pictures from the running game on the owner's laptop. Nobody has heard the sounds yet.
- **How hard it is for a person is a guess.** The numbers are in `tuning.json`: `spawn_s` (how often gulls come), `hop_s` (how fast they hop), `par` (the score for tier S, now 4000).
- **One line of `arcade_check.py` fails:** the comparison with the separate `arcade_lab` project got no answer from the lab. I did not touch the lab and did not find out why, or whether it failed before.
- **`loop_check` sometimes crashes while closing**, after it has printed PASS: 2 of 3 runs through `check.sh`. Started directly, it never crashed: 0 of 6 with my changes, 0 of 6 without. I found no sign that Fry Guard causes it, but I can't rule it out.
- The full set (`all`) was not run, as asked. That also means the arcade part of the game's own smoke test was not run.
- `arcade_check.py` and `scripts/arcade/arcade_smoke.gd` both expected exactly one cabinet. I changed that one line in each.
- Rules I had to decide:
  - At most four gulls wait on each side, in a line. An earlier version had one limit for both sides, and you could win by staring at one side.
  - If a gull and the pigeon are equally close, the stomp counts for the gull.
  - The Captain's first stomp gives no points.
  - A stomp at nothing does not end the streak.
  - The score never drops below 0.
- The sounds are named in `cabinet.json` (`sounds`) and played by the host, so the demo screen in the room stays silent and the lab's lint passes.
- The sounds are existing files: a thump, wings, a whiff, a soft "wrong", a boing and the bus chime. There is no gull cry in the project.
