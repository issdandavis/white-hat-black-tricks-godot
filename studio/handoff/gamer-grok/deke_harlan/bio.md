# Deke Harlan\* [NEW]: one-page bio

> **PENDING ISSAC'S REVIEW.** New Bot 1 (writing lane), Wed Dec 9, 2026. Part of Peyton's Dec 9 ask: every bot makes one new character and tests it. Nothing here is in the build. `[NEW]` marks an invention. The `\*` on the name marks a placeholder, as in the other writing files. Original character: no real person, and no Bryce.

**One-line pitch:** the overnight host of **Harbor Static 88.3** [NEW], the college radio station. He gives every caller a space-crew call sign, and he is the one person on campus who makes sure the night staff get thanked by name.

## Role on campus
Deke hosts the overnight shift, 10 PM to 6 AM, from a tiny booth on the top floor of the Student Union [NEW location for the booth]. The station's rule is that the host has to be awake so nobody else has to be. By day he studies library science and shelves books on Ines\*'s floor. Off air he is shyer than his radio voice, which is half the joke: he practises the big voice on the walk over.

## What he wants
For somebody to call in. Most nights the phone never rings, so he talks to the booth mic, the moths on the window and "whoever's up". He also wants the overnight people, meaning cleaners, night IT, Gus's last-bus crew and the diner cook, to stop being invisible.

## Flaw
He tells everyone's story on air before he asks whether they want it told. He is kind about it, but he is still careless, and it is the same reflex a hacker has: grabbing the information because it is interesting. That makes him a light mirror for Jules's Theme C habit (the skill that makes you good also makes you wrong), played for laughs.

## Running gag: call signs
Deke gives every caller a space-crew call sign, and the sign is based on one thing they did. Examples: **"Sofa Wrangler"** (after the moving-day couch), **"Knight of the Steps"** (after punching up at Tanner\*), **"Lord of the Printer Jam"** (a senior who blames the printer). He never gives the same person two signs, and he keeps a paper list of them taped inside the booth door.

## How he ties into the hacker and reputation systems
- **Reputation mirror [NEW].** Deke airs a **"Harbor Static Rumor Report"** [NEW] once a night. It reports the player's public deeds, reading the existing flags: `railing` (`punch_up` / `walk_away` / `pile_on`), `couch_choice`, `latte_bet`, `hearing_result`, `rode_last_bus`. Punching up gets a fanfare. Punching down gets a disappointed "...we heard." The report is the town talking back, the way Fable's townsfolk comment on your legend.
- **Kind / Cold meter.** The build already has `kind_cold` and `rule_rebel` in `game_state.gd`, logged by `Meters.deed(...)`. Deke is a soft Kind-side NPC: being kind to him, or to the night staff he champions, earns a small Kind deed. He never rewards a Rebel deed. He isn't a rule-breaker, just nosy.
- **Rapport.** He uses the existing per-NPC `rel` record through `qualify("deke", ...)`, with at most one qualifying visit per shift, like everyone else.
- **Hacker angle, fictional only.** He is a *listener*, not a hacker. He once heard "someone in a cardboard helmet" bragging in the lab at 2 AM. He never explains a method. If the Name Log / Nate Briggs thread comes up, Deke can be the person who says the night IT crew's names on air, which is the Theme A answer ("I write the names") turned into radio.

## Where he shows up in the daily routine
| time | where | what |
|---|---|---|
| 10:00–14:00 | library floor (with Ines\*) | off-air Deke, quiet, shelving. Short barks. |
| 14:00–22:00 | home / quad | not usually seen (sleeps) |
| 22:00–06:00 | Student Union radio booth [NEW] | on air, big voice |
| any time, in Jules's basement room | **the basement radio prop** (already in the build: `[E] radio off / on`, `beats.gd`, flag `radio_on`) | when the radio is on at night, short spoken bumpers and rumor reports from Deke can play over MELON's instrumental station bed |

This fills a gap: the cast has a cafe, a bus, a library, a landing, inspectors and a Dive Lab, but no voice for the town's gossip or for night-time. Deke covers both, and he gives the basement radio something to say.

## The dark undertone (light, per `docs/research/darkness_tone_guide.md`)
Every night at 3:00 AM Deke does **"The Night Roll"** [NEW]: he reads the first names of the people working overnight, from a list they leave him. One night, a name on the list has a line through it: a night IT tech who was written up and had shifts suspended. Deke reads the crossed-out name anyway, plainly, and then the next song starts. No joke on top, and then life goes on. This links to tone-guide hook 1 (the prologue plant has a name on it) and to the existing **Nate Briggs** Name Log thread. Whether the crossed-out name is Nate's is **Issac's call**. The pack does not lock it in.

## Don'ts for Deke
- No occult radio, no creepy late-night-host horror. Late night is cozy, not spooky.
- No real hacking methods, and no real radio stations or call letters.
- Never mean to the night staff, and never mocks Pip\*-style sincerity.
