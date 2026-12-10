# Chapter 1 — Arrival

Working title: **White Hat, Black Tricks**  
Setting: **Harbor State College**, a fictional mid-size public campus in the river town of Harbor End  
Engine: **Unreal Engine 5.4+**  
Note: Unreal names in these files (classes, assets, maps, units) are placeholders for the job each does; the current one-block build is in Godot 4.7 (`godot_slice/`).  
Player character: **Jules** (face, height, build, and hobby are seeded in Section 03)

This chapter is the first playable slice of the game: a first-person prologue hack that also plants a fictional faculty-chief title, a cinematic arrival, a cafe stop, a hat-chase that teaches parkour, a tour that points out the dorm, a coal-chute sneak-in, an underground fight club, and a 'well, actually…' reveal.

## Chapter goal

Jules arrives at Harbor State thinking the housing system has been beaten. The "biggest room" is a decommissioned basement dorm under the frat house, already used as an underground fight club. In the prologue Jules also plants a fictional faculty-chief identity (CSSID) so the building has a chief — him. A first-year skater, Ski, steals the hat; the chase teaches parkour; Ski has another board and tours the campus, pointing out the dorm. Jules sneaks in over the roof, watches a smart new leader take the club, loses a gauntlet badly, then steps out of the shadows when a stuck-up rival crew announces that the new chief will shut the place down.

## Play order

| # | Section | File | Control / camera |
|---|---------|------|------------------|
| 01 | Intro | [01_Intro.md](01_Intro.md) | Tone, sandbox rules, chapter pillars |
| 02 | Prologue | [02_Prologue.md](02_Prologue.md) | First-person car, phone hack, cyberspace flight, server minigame |
| 03 | Character Design | [03_Character_Design.md](03_Character_Design.md) | Seeded during the minigame, revealed later |
| 04 | Arrival Action | [04_Arrival_Action.md](04_Arrival_Action.md) | Final Fantasy-quality exit cinematic blends into Watch Dogs-style gameplay, Bully art |
| 05 | Cafe and Hat Chase | [05_Cafe_and_Hat_Chase.md](05_Cafe_and_Hat_Chase.md) | Cafe visit, Assassin's Creed-style campus move, hat steal, first-person fence QTE, recruit Ski |
| 06 | Frat House Basement Dorm | [06_Gym_Basement_Dorm.md](06_Gym_Basement_Dorm.md) | Location packet: greybox, coal chute, cleanup, "start a frat to keep it" hook |
| 07 | Cutscenes and Assets | [07_Cutscenes_and_Assets.md](07_Cutscenes_and_Assets.md) | Master cutscene list, Fab / Megascans list, test index |
| 08 | Campus Tour | [08_Campus_Tour.md](08_Campus_Tour.md) | Ski has another board; tour cutscene ends when he points out the dorm |
| 09 | Coal Chute Sneak-In | [09_Roof_Sneak_In.md](09_Roof_Sneak_In.md) | Parkour to the coal chute; winnable brawl with scruffy smokers who will not let him in |
| 10 | Fight Club | [10_Fight_Club.md](10_Fight_Club.md) | Amari beats Holland; gauntlet; scripted loss |
| 11 | Chief Reveal | [11_Chief_Reveal.md](11_Chief_Reveal.md) | Stuck-up Charter shutdown; "well, actually…"; friendships; true villain |

Recommended beat order in play: **02 → 04 → 05 → 08 → 09 → 10 → 11**. Character design (03) is collected during 02 and shown in 04 and 05. The dorm greybox (06) is the location packet; Jules does not go in the official alley door. Interior entry is the coal chute in 09. Cleanup and the frat hook resume after 11. Arrival day is the day before orientation week; the dorm key Jules gets at orientation turns out to be for the basement. Build note: parkour and the coal-chute route come after the one-block slice, per the design doc's MVP scope.

## Tone and references

- **Look:** Bully — stylized, cartoon-but-real, readable silhouettes, slapstick-safe.
- **Arrival camera:** Final Fantasy-quality cinematic (smooth hero lenses, no jitters, no jump cuts into a loading screen).
- **Gameplay after the blend:** Watch Dogs — third-person urban walk, phone as a tool, a little swagger, diegetic UI.
- **Campus move:** Assassin's Creed-style traversal on a compact college town (vaults, fences, ledges), not a free-run sandbox of every facade.
- **Dorm start:** Saints Row 2 energy — a dump that is yours, and bigger than you expected — with a cyber-college hook.

References are feel only. This is not a crossover or a licensed partnership.

## Sandbox rule

Every "hack" stays on made-up Harbor State systems (HarborNet). The game never includes working real-world exploit code, never points at a real target, and never teaches a live attack. The prologue minigame is switches and timed action puzzles on a fictional housing-assignment server, including a fictional faculty-chief / CSSID plant. There is no real agency, and no real credential-fraud technique.

## Systems this chapter proves

- Enhanced Input context swaps (car, phone, cyberspace, minigame, on-foot, QTE).
- Hack score → bonus tier (shower, magazine, gecko egg, pet gecko).
- Character seed from minigame form choices.
- Cyberspace color-fill (black/green → full color near the server).
- Cinematic-to-gameplay blend (no hard cut to a black screen).
- QTE windows (X jump, Y vault, B board kick).
- Recruitable NPC who never stalks the player (Habits rule).
- Scripted-loss fight gauntlet (early waves fair, final wave unwinnable).
- Story flags for the invented CSSID faculty-chief title, used only in fiction.
