# Shooting feel and outdoor world: research for White Hat, Black Tricks (v9)

Asked by Issac (Dec 5, 2026, 1:35 AM PT): "Research shooting games like cod mobile for the shooting sections, kingdom come deliverance for outside might help."
Written by Gamer Grok, Dec 5, 2026. Sources were read on Dec 5, 2026. **Verified** means I read it in the cited source. **Unverified** means a claim I saw but couldn't confirm, or my own design reading.

The reference games are inspiration only. We copy no names, maps, art, UI text, sounds or code. Everything we build is our own: pulse-tag Dives that stay fictional and sandboxed, plus an original countryside outside Harbor End.

## Plain-language summary

**Shooting (Call of Duty: Mobile and similar).** Mobile and console shooters feel good because of a few small, tunable things working together:
- A choice between firing "from the hip" (fast, loose) and "aiming down sights" (slower, zoomed and accurate).
- Gentle aim help that slows or nudges your crosshair near a target.
- A camera kick on each shot that settles back on its own.
- A clear signal the instant a shot lands.
- Short rounds with a visible score and timer.

CoD: Mobile even has a "Simple" mode that fires for you when the crosshair is on a target, next to an "Advanced" mode with separate hip-fire and aim buttons. That shows how much it cares about getting new players shooting quickly. Our Dives already have pulse tags, so we're adding the feel layer: aim toggle, aim help, kick and recovery, hit markers, and a short scored round.

**Outdoors (Kingdom Come: Deliverance I and II).** The KCD map feels big and real because:
- It's dense rather than huge: about 16 km² in the first game, roughly double in the second.
- It's built from forests, fields, villages and roads at believable distances.
- Light and weather change through the day.
- People keep their own routines.
- Finding your way leans on roads, landmarks and the sun rather than heavy markers. The harder mode even removes your map position and lets you ask locals.

Players also asked for road signs at crossroads, which the first game doesn't really have. That fits our cartoon town better than strict realism, so our outskirts use friendly signposts plus landmarks you can see from far away.

## Findings

### A. Call of Duty: Mobile and shooter feel

| # | Finding | Status |
|---|---|---|
| A1 | CoD: Mobile has two firing schemes. In Simple mode the game fires when the crosshair rests on an enemy, with no fire button. Advanced mode gives a fire button and a separate hip-fire button. Settings can limit Simple mode's auto hip-fire range and choose 1-tap ADS or hip fire per weapon. (Mattone; Gamepressure) | Verified |
| A2 | Hip fire shoots without zooming; ADS ("aim down sights") zooms for accuracy. Console and PC versions let players hold or toggle ADS. (Dot Esports, "What does ADS mean") | Verified |
| A3 | CoD: Mobile's Aim Assist option "will aid in aiming a weapon at an enemy when aiming down sights" (Mattone). Exact strength numbers are not published. | Verified (that it exists and is tied to ADS); strength values unverified |
| A4 | Common aim-assist parts are slowdown/friction (the crosshair slows over a target), rotational tracking, and magnetism (a gentle pull). These come from industry explainers, not Activision. (GPADLAB; Gear Geeks) | Verified as general practice, not as CoD: Mobile's own code |
| A5 | Recoil is best split into kick strength, how fast the kick applies, recovery time back to centre, build-up over sustained fire, and a max recoil cap. (Kokku) Keeping the visual camera kick separate from where shots actually land keeps "what you see is what you hit." (Carlsson, GDC 2026 talk as reported by NetEase) | Verified (sources read); the GDC talk was read through a Chinese-language news report, not a recording |
| A6 | Crouching and prone reduce ADS recoil in CoD: Mobile (Mattone). | Verified |
| A7 | The "X" hit marker with its sound was popularised by Call of Duty 4 multiplayer. A critic argues targets reacting on hit (shields flickering, enemies dropping) is the better feedback, and markers should support it, not replace it. (Park) | Verified (opinion piece, labelled as such) |
| A8 | The HUD keeps score, timer and faction together top-left; there's a mini-map; health and score sit bottom-centre; FOV is adjustable from 51 to 75. (Mattone) | Verified |
| A9 | Modes are short and score-capped: Team Deathmatch and Frontline to 50 kills; Domination two rounds to 100; Hardpoint to 150 with a moving zone; Gunfight is 2v2 rounds of 40 seconds before a capture zone appears; Free-for-All to 20. (Doster) | Verified (GameSpot, 2021; limits may have changed in later seasons, and a 2025 post claims lower ranked limits, which is unverified) |
| A10 | Each season retunes hip-fire, spread and recoil through perks; the Nov 2026 Season 10 notes reportedly list hip-fire and recoil perks instead of gun buffs. (GPDS) | Unverified (third-party summary of official notes; I didn't read the official post) |
| A11 | Perceived input delay: under about 20 ms only top players notice; 50–100 ms many casual players notice; over 100 ms everyone does. (Carlsson, via NetEase) | Verified as reported; not checked against the talk itself |

### B. Kingdom Come: Deliverance I and II outdoors

| # | Finding | Status |
|---|---|---|
| B1 | KCD's playable map is about 16 km² (4 km × 4 km), with forests, fields, villages and castles. (Singletary; IGN) | Verified |
| B2 | KCD II has two regions, each about the original's size, about 32 km² total. The second is denser and mostly explorable, and fast travel between regions is by caravan. (Screen Rant) | Verified |
| B3 | A dense forest with lots of grass drove the engine choice: CryEngine 3 ran their test scenes at a much higher framerate. PC gets extra clutter layers, but there's one vegetation map for all platforms. (Shankar, interview with Blaho and Holík) | Verified |
| B4 | Lighting uses a dynamic time of day with voxel GI. Global fog had to be tuned against time of day, and volumetric fog was disabled because dusk and dawn transitions looked wrong. (Shankar) | Verified |
| B5 | Ground and tree detail comes from layered textures plus a per-asset "dirt and wear" pass that breaks up tiling. (Purchese) | Verified |
| B6 | Fast travel happens on the map, but time passes, and you can be stopped on the road by encounters (bandits, travellers, finds). (Singletary; IGN, "Random Encounters") | Verified |
| B7 | KCD II hides many objective markers until an NPC has described the way. The journal and compass fill in after you hear directions. (Escorenews) | Verified (guide site) |
| B8 | KCD II Hardcore removes your map position and labelled compass. Players navigate by the sun's shadows, landmarks and asking NPCs, who temporarily mark you on the map. (Game Rant) | Verified |
| B9 | First-game players asked for crossroads signposts, which the game lacks. Others note stacked-stone cairns in forests that mark something worth finding. (KCD forum, "Road Signs!") | Verified (as player reports; "lacks signs" is player testimony) |
| B10 | NPCs keep day and night routines; markets open in the morning and guards change routes in the evening. (TechYorker) | Unverified (low-authority source; Warhorse has promoted NPC daily life, but I didn't find a primary source with specifics) |
| B11 | Reviewers describe the KCD II world as feeling "distinctly alive" through systems and consequences. (Wakeling) | Verified (opinion) |

## Borrow list (ranked, with why it fits us)

**Shooting**
1. **ADS toggle on right mouse** (A1, A2): zoom from FOV 78 to 50, slower look, tighter shots. Hip fire stays fast and loose. It fits Dives because the first-year Training Room teaches hip, and CADETs learn when to aim.
2. **Light aim assist** (A3, A4): a slowdown when the crosshair is near a target, plus a small pull while you're moving the aim or snapping into ADS. It's stronger on the Training tier and lighter later. This helps keyboard, mouse and pad players without auto-firing.
3. **Recoil kick and recovery** (A5): each pulse kicks the view up (plus a little sideways jitter), builds up over held fire, caps out, and springs back after you stop. Pulses still go where the crosshair was (A5's separation), so it's fair.
4. **Hit markers plus reacting targets** (A7): a quick white "X" and a "tik" on hit, a heavier marker on a flicker-out, and the target flashes or loses its shield first. Never gore: targets de-res into pixels.
5. **Short round with score and timer** (A8, A9): a 75-second CADET round in three waves, with a streak multiplier, a grade at the end, and the best score saved. The HUD keeps the round, timer and score together, like A8, in our own layout.
6. **A "Simple" assist for first-years** (A1): the Training Room keeps auto-assist on and goes easier. Not built as auto-fire (we want players to press the button); noted as an option.

**Outdoors**
1. **Dense, small countryside** (B1, B3): a ring of forest, meadows and fields just outside Harbor End rather than a huge empty map. Trees are cheap instanced meshes, so we can place many.
2. **Roads plus signposts plus landmarks, no quest markers** (B7, B8, B9): dirt roads with friendly signposts at every crossroads (distances in metres, cartoon arrows), and landmarks you can see from far away (a windmill, a pond, a hilltop overlook). A cairn marks a hidden spot off the path (B9).
3. **Roads with their own people** (B6, B10): travellers walk the loop on their own schedule, by day only, never following Jules. Deer graze in meadows and run off when you get close, and birds circle the woods.
4. **Time of day you can feel** (B4): lantern posts at signposts at night, fireflies by the pond after dusk, morning mist over the meadows at dawn. Tuned so dusk and dawn don't pop (B4's warning).
5. **Scales with quality** (B3): tree count and shadows follow the F2 quality tiers (low, medium, high).
6. Later, not now: fast travel with roadside interruptions (B6), asking NPCs for directions (B8), and weather (rain).

## Implementation notes (Godot 4.7, godot_slice)

- `scripts/dive.gd`: shared shooting feel for all Dives.
  - `ads` toggle on right mouse (and Q), lerping FOV and look sensitivity.
  - Aim assist: find the nearest target to the crosshair ray within a small cone, scale look speed down inside it (slowdown), and add a small yaw/pitch pull while there's look input or on ADS entry (magnetism). Tier-scaled.
  - Recoil state (`kick`, `kick_yaw`) added to the camera only, with spring recovery. The aim ray uses the pre-kick aim, as in A5.
  - Hip spread cone versus ADS spread cone.
  - Hold to fire at about 6 pulses a second.
  - Hit marker Label with scale pop and fade; shield flash on two-hit targets; multi-kill text.
  - Effort: about 1–2 h.
- New CADET Dive "Skyforge Drone Range" (our own name): three waves of hovering pixel drones and shield knights, 75 seconds, streak multiplier, grade, best score in `dive_best`. Effort: about 1 h.
- `scripts/outskirts.gd` (new): collidable ground east of College Ave and Front St.
  - Dirt-road loop graph with signposts (Label3D boards with visibility ranges).
  - Windmill (spinner), pond (water shader), cairn and waystone, overlook bench.
  - MultiMesh forests (pines and round trees), bushes and rocks, with counts and shadows by quality.
  - Chunked visibility; deer and birds; road travellers on their own loop; lanterns, fireflies and mist by time of day.
  - `main.district_at` names the area.
  - Effort: about 2–3 h.
- Tests: smoke checks for ADS, recoil recovery, assist, hit marker, range round, outskirts build, the signpost count, deer fleeing, and travellers staying on the road.

## Open questions
- Should first-years get a true "Simple" auto-fire option for accessibility? (Not built; it's easy to add as a setting.)
- Weather (rain, overcast) needs particles and a sky change; that's a perf question on the software renderer.
- Fast travel (a bus or cart between signposts) with chance encounters: does it fit the last-bus story?
- Exact CoD: Mobile assist strengths and time-to-kill numbers aren't public. We tune by feel and don't copy.

## Works Cited

Read in full: Mattone, Doster, Park, Purchese, Shankar, Wakeling, and the "Road Signs!" forum thread. Entries marked *(excerpt)* were read only through the search-result passages quoted to me, not the full page, so treat their details with a little more caution.

Doster, S. E. "CoD Mobile Game Modes Overview: How to Play Each Mode." *GameSpot*, 3 Nov. 2021, [www.gamespot.com/articles/cod-mobile-game-modes-overview-how-to-play-each-mode/1100-6497667/](https://www.gamespot.com/articles/cod-mobile-game-modes-overview-how-to-play-each-mode/1100-6497667/). Accessed 5 Dec. 2026.

"How to See Quest Objective Markers on Map in Kingdom Come Deliverance 2." *Escorenews*, [escorenews.com/en/article/66169-how-to-see-quest-objective-markers-on-map-in-kingdom-come-deliverance-2-why-mission-markers-don-t-show-on-map](https://escorenews.com/en/article/66169-how-to-see-quest-objective-markers-on-map-in-kingdom-come-deliverance-2-why-mission-markers-don-t-show-on-map). Accessed 5 Dec. 2026. *(excerpt)*

"How To Navigate Using The Sun & Stars In Kingdom Come: Deliverance 2." *Game Rant*, [gamerant.com/kingdom-come-deliverance-2-how-navigate-sun-stars-hardcore](https://gamerant.com/kingdom-come-deliverance-2-how-navigate-sun-stars-hardcore). Accessed 5 Dec. 2026. *(excerpt)*

"Call of Duty Mobile: Controls." *Gamepressure*, 4 Oct. 2019, [www.gamepressure.com/call-of-duty-mobile/controls/zbcb15](https://www.gamepressure.com/call-of-duty-mobile/controls/zbcb15). Accessed 5 Dec. 2026. *(excerpt)*

"CODM Season 10 Hip-Fire and Recoil Changes." *GPDS Game Shop*, 22 Nov. 2026, [gpdsgameshop.com/blog/codm-season-10-battle-royale-perks-hip-fire-recoil](https://gpdsgameshop.com/blog/codm-season-10-battle-royale-perks-hip-fire-recoil). Accessed 5 Dec. 2026. *(excerpt)*

"Map." *The Official Kingdom Come: Deliverance Guide*, IGN, [www.ign.com/wikis/kingdom-come-deliverance/Map](https://www.ign.com/wikis/kingdom-come-deliverance/Map). Accessed 5 Dec. 2026. *(excerpt)*

Mattone, James. "Getting a Grip on the Call of Duty: Mobile Controls." *Activision Blog*, Activision, 9 Oct. 2019, [bit.ly/2MuGytk](https://bit.ly/2MuGytk). Accessed 5 Dec. 2026.

Park, Morgan. "Hit Markers Are an FPS Crutch." *PC Gamer*, 9 Aug. 2026, [www.pcgamer.com/games/fps/hit-markers-are-an-fps-crutch/](https://www.pcgamer.com/games/fps/hit-markers-are-an-fps-crutch/). Accessed 5 Dec. 2026.

Purchese, Robert. "Kingdom Come: Deliverance and Its Near Photorealistic Forest." *Eurogamer*, 2 Mar. 2015, [www.eurogamer.net/if-only-all-forests-in-rpgs-looked-like-kingdom-comes](https://www.eurogamer.net/if-only-all-forests-in-rpgs-looked-like-kingdom-comes). Accessed 5 Dec. 2026.

"Random Encounters." *The Official Kingdom Come: Deliverance Guide*, IGN, [www.ign.com/wikis/kingdom-come-deliverance/Random_Encounters](https://www.ign.com/wikis/kingdom-come-deliverance/Random_Encounters). Accessed 5 Dec. 2026. *(excerpt)*

"Road Signs!" *Kingdom Come: Deliverance Forum*, Warhorse Studios, Jan. 2019, [forum.kingdomcomerpg.com/t/road-signs/63312](https://forum.kingdomcomerpg.com/t/road-signs/63312). Accessed 5 Dec. 2026.

Screen Rant. "Kingdom Come: Deliverance 2's Map Size Compared To The Original." *Screen Rant*, [screenrant.com/kingdom-come-deliverance-2-map-size-comparison/](https://screenrant.com/kingdom-come-deliverance-2-map-size-comparison/). Accessed 5 Dec. 2026. *(excerpt)*

Shankar, Poorna. "Kingdom Come: Deliverance – The Tech Behind Henry's Quest." *GameSpace*, 13 Mar. 2018, [gamespace.com/featured/kingdom-come-deliverance-the-tech-behind-henrys-quest/](https://gamespace.com/featured/kingdom-come-deliverance-the-tech-behind-henrys-quest/). Accessed 5 Dec. 2026.

Singletary, Charles, Jr. "How Big Is Kingdom Come: Deliverance's Map?" *Shacknews*, 13 Feb. 2018, [www.shacknews.com/article/103324/how-big-is-kingdom-come-deliverances-map](https://www.shacknews.com/article/103324/how-big-is-kingdom-come-deliverances-map). Accessed 5 Dec. 2026. *(excerpt)*

"GDC2026｜跳芭蕾15年，战地6大佬用舞蹈诠释如何调教射击手感" [GDC 2026: Battlefield 6 designer on tuning shooting feel]. *NetEase*, Mar. 2026, [www.163.com/dy/article/KNLASK2P0511CVBI.html](https://www.163.com/dy/article/KNLASK2P0511CVBI.html). Accessed 5 Dec. 2026. *(excerpt)* (Report on Jac Carlsson's GDC 2026 talk.)

"Aiming for Fun: The Core Mechanics of Shooting Games." *Kokku*, [kokkugames.com/aiming-for-fun-covering-the-core-mechanics-of-shooting-games/](https://kokkugames.com/aiming-for-fun-covering-the-core-mechanics-of-shooting-games/). Accessed 5 Dec. 2026. *(excerpt)*

"What Is Aim Assist? How It Works." *GPADLAB Glossary*, [gpadlab.com/learn/glossary/aim-assist](https://gpadlab.com/learn/glossary/aim-assist). Accessed 5 Dec. 2026. *(excerpt)*

"What Does ADS Mean in Call of Duty?" *Dot Esports*, [dotesports.com/call-of-duty/news/what-does-ads-mean-in-call-of-duty](https://dotesports.com/call-of-duty/news/what-does-ads-mean-in-call-of-duty). Accessed 5 Dec. 2026. *(excerpt)*

Wakeling, Richard. "Kingdom Come: Deliverance 2 Review – What's Old Is New Again." *GameSpot*, 3 Feb. 2025, [www.gamespot.com/reviews/kingdom-come-deliverance-2-review-whats-old-is-new-again/1900-6418333/](https://www.gamespot.com/reviews/kingdom-come-deliverance-2-review-whats-old-is-new-again/1900-6418333/). Accessed 5 Dec. 2026.

"How Aim Assist Actually Works." *Gear Geeks*, [geargeeksgaming.com/controllers/aim-assist/](https://geargeeksgaming.com/controllers/aim-assist/). Accessed 5 Dec. 2026. (Search excerpt only; not read in full.)

"How Long Are Days in Kingdom Come: Deliverance?" *TechYorker*, [techyorker.com/how-long-are-days-in-kingdom-come-deliverance/](https://techyorker.com/how-long-are-days-in-kingdom-come-deliverance/). Accessed 5 Dec. 2026. (Search excerpt only; low authority; used for an unverified claim.)
