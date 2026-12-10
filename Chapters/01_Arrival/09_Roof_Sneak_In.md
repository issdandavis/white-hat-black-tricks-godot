# Chapter 1 / Section 09 — Coal Chute Sneak-In

Jules uses the parkour from the hat chase to get into the assigned dorm through the frat house's old coal chute. Scruffy gang guys are smoking out there and will not let him in. This is a winnable brawl, slapstick and short, then a drop into Section 10.

## Beat 09.1 — Parkour to the coal chute

- A short authored route around the frat house: a dumpster or pipe, a ledge, a fence vault that rhymes with the QTE, then the side yard.
- Verbs now available: sprint, vault, a short mantle. Not a full Assassin's Creed climb of every facade — only this route is fully dressed.
- Ski may hang back at the last ledge. He is a guide, not a required combat partner.
- The old coal chute door sits low on the east side of the frat house, beside the former chapter room, and slides down into the basement. See the coal chute addendum in [06_Gym_Basement_Dorm.md](06_Gym_Basement_Dorm.md).

- Rebuild tie-in: the chute later becomes the Coal Chute Gate stage (see `docs/research/frat_basement_dorm_reference.md`).

## Beat 09.2 — The smokers who will not let him in

- Three or four **scruffy gang regulars** are in the side yard, smoking, blocking the coal chute. They are fight-club door muscle, not a named crew. Clothes are messy; tone is territorial, not stuck-up (save that voice for Section 11).
- They refuse entry. A short talk can fail; a shove starts the fight either way. Jules did not come this far to walk back down.
- This is the first real melee after the arrival; the cafe-steps fight later is the first moral-choice fight. Bully-readable, Chaos knockbacks, no gore, no weapons beyond fists, a clumsy grab, maybe a kicked bucket.

## Beat 09.3 — Side-yard brawl (winnable)

| | |
|--|--|
| Enemies | 3 regulars, or 4 on Hardcore / New Game+. One slightly heavier. |
| Win condition | All down or fled. The coal chute is free. |
| Loss condition | If Jules is dropped, a short wake-up in the side yard (or Ski yells); the brawl can be retried. This is **not** the scripted loss. |
| Space | About 12 × 8 m of frat house side yard, coal chute at one end, a fence. Do not let anyone fall to a death. Ragdolls stop at the fence. |
| Duration | About 30–60 seconds if the player is aggressive. |

After the win, Jules (and Ski, if present) can open the coal chute. A slide down leads into the chapter room and then the basement proper.

### Acceptance tests

- [ ] The coal-chute route can be completed with the parkour verbs taught in Section 05. The player is not soft-locked if they miss a jump; ledges have fail-forward catches.
- [ ] The side-yard door remains unusable as a sneak-in (locked, watched, or boxed off) so the coal chute is the intended entry.
- [ ] The side-yard fight is winnable and retryable. It never triggers the Chapter 1 scripted-loss path.
- [ ] No lethal fall around the frat house. Fights stay slapstick.
- [ ] Winning opens the coal chute and blends into the interior without a black load if the basement is a sublevel.
