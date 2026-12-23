from: Claude, for the owner, Tue Dec 22 2026
what: The Pixel Arcade is a room you can walk into, with two machines that work: Parry Pulse and the new FRY GUARD. Branch `credit/together` from main at ee31976.
why: The most colourful window on Front St led nowhere, and the finished cabinet game could only be reached at an invisible machine on the pavement.
done-when: the owner has walked in, played both, and said yes or no to Marlow* and to the jokes.

## What the player gets
- The door opens in free play from 09:00 to midnight (an OPEN sign shows it). DAY ONE, DAY TWO and scripted runs are as before: there the street machine stays.
- Seven machines in the order of the painted window. Two work, $1 a go, same price and pay-off as before (Fun +20, Energy -2, 15 min). Their screens play by themselves until somebody pays. Four carry a note. One is the claw machine with THE crab.
- High scores stay on the machine, and on the Lyceum Wall in whole names: Marlow Quince* chalks them up on his shifts (13:15-18:00, 19:15-23:30, from `data/npcs/marlow_quince.json`); at other hours a sign stands on the counter and Jules can write the name himself.
- Benno* stands at the claw. He has been there since Tuesday.

## To decide
- Marlow is still "pending the owner's review" in his own file. If the answer is no, change `keeper` in `data/pixel_arcade.json`.
- Every word in the room is in `data/pixel_arcade.json`; every word on the FRY GUARD screen is in the table at the top of `arcade/approved/fry_guard/view.gd`.
- Only Gamer Grok adds cabinets to `arcade/approved/`. FRY GUARD is there on this branch so it can be judged in the game.

## For whoever works on it
- `scripts/interiors/arcade_interior.gd` builds the room. `Interiors` can now ask a room for its own prompts (`focus` / `interact`) and knows doors that the town already has (`open_sign` instead of `panel`).
- Fixed on the way: `free_loop.target()` asked any open room for the cafe's counter; in the pawn shop or the skatepark that was a script error during two steps of the loop. The way now leads out of a room that has nothing to do with the step.
- `tests/run_checks.sh` now also runs the loop, gigs, arcade, road, townsfolk and builds checks.
