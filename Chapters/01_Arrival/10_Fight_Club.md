# Chapter 1 / Section 10 — Underground Fight Club and the Gauntlet

Inside, the "unused" basement is an underground fight club. The dump from the greybox is still true — milk crates, old banners, a sticky floor — but the main hall is a ring. Jules watches a title fight, then runs a gauntlet, and **loses badly at the end** on a scripted loss. There is no hidden "win Chapter 1" path.

Combat stays in the Bully tradition: readable, slightly cartoon, Chaos shoves, no gore.

## Cast

- **Amari** — Jules's future #2. The incoming leader. Smart, unlike a generic Bully bruiser-boss: she reads stances, changes tactics mid-exchange, and talks while she fights. When she wins the title, it is because she was better, not just heavier.
- **Holland** — the old fight-club leader. Proud, not stupid, and not a villain. Loses the belt (or the chalk mark, or the beat-up chair that means "you run this") to Amari in the cutscene. Will matter in Section 11 as one of the two rival-friends.
- Club regulars — the gauntlet waves. Distinct silhouettes, not a copy-paste mob.

## Beat 10.1 — Drop-in and the dump-that-is-a-ring

- Jules drops in from the coal chute into the former chapter room or the edge of the main hall. This is the first full interior look (the earlier alley door never opened).
- The space is still a dump, and it is still huge, and it is *his* assignment — but tonight it is a club. A ring in the main hall, stacked crates for seats, a noisy crowd of students (all college-aged).
- Ski is here as a club regular on his own night out. He can stay by the chute or slip to the edge. He does not have to fight.
- Jules is noticed as a new face, not yet as "the chief." He can fade to the shadows at the ring edge for the title fight.

## Beat 10.2 — Cutscene: Amari takes the club

- A locked cinematic, about 40–60 seconds. Jules is watching, not controlling.
- Holland starts confident, forward, heavy. Amari gives ground, then changes rhythm, baits a miss, and ends it cleanly. A line or two should prove she is thinking: she names what Holland always does, then breaks it.
- The club accepts her. Holland is beaten, not erased. He stays in the room.
- Someone clocks Jules: new kid, coal-chute entry, prove it. The gauntlet is the door fee. Amari allows it — curious, not cruel.

## Beat 10.3 — Fight gauntlet (player is meant to win the early waves)

Implemented by `ACHFightGauntletManager`. Waves spawn in the main hall (the 13 × 8 m dump). Between waves, a short breath (about 2 seconds) and a crowd bark.

| Wave | Enemies | Player goal | Notes |
|------|---------|-------------|-------|
| 1 — Rookies | 2 light regulars | Win | Tutorial timing: punch, shove, a simple block or dodge. They go down cleanly. |
| 2 — Mixed | 1 heavy + 1 quick | Win | Teaches target swap. The heavy shoves; the quick circles. |
| 3 — Crowd | 3 mixed regulars | Win | Jules can look hot here. A little too confident is useful for the loss. |
| 4 — The end | Amari, with the residual crowd as pressure (they do not all have to be attackable) | **Scripted loss** | Amari is not a health bar to empty. She reads Jules, tags the openings the player just showed, and puts him down hard. |

### Scripted-loss rules

- Waves 1–3 can be failed and retried (or a generous last-health save can shove Jules back to a wave start). They are fair.
- Wave 4 cannot be won. `bScriptedLossOnFinalWave` is true. After a short exchange (about 8–12 seconds of real input, so it does not feel like a cutscene immediately), the manager locks a win condition, drains or caps Jules's stamina/health, and plays the knockdown.
- If the player is extremely aggressive, the loss still hits — Amari adapts. No damage race to skip the story.
- "Loses badly" means clearly outclassed: on the mat, breath gone, maybe a ringing-ear dip in the mix. It should not be cruel or humiliating in a punching-down way. Amari is precise. She can even offer a hand after, which Jules may be too cooked to take before Section 11 interrupts.

### Acceptance tests

- [ ] The first interior camera reads both "dump" and "fight club" in one look.
- [ ] The Amari vs Holland cutscene is unskippable the first time (or skippable only after one full play), and Amari's win is visibly tactical, not a cut to a punch.
- [ ] Waves 1–3 are winnable; wave 4 always ends in the scripted knockdown no matter how well the player plays.
- [ ] There is no debug-looking "you win the club" branch in Chapter 1.
- [ ] Combat stays slapstick and bloodless. All fighters are authored as college-aged.
- [ ] Holland and Amari both remain in the space after the loss, alive and on their feet, for Section 11.
