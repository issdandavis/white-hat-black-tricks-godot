# Rockstar's GTA IV, V and VI development roadmaps, compared with White Hat, Black Tricks

Research for Issac Davis (via Chief of Staff), Dec 18, 2026. Read-only: `godot_slice/` was not edited and nothing was pushed.

**Important caveat:** Rockstar has never published an internal "roadmap doc." Everything below is put together from developer interviews, Take-Two earnings calls, and reputable reporting. Where a phase order is my own reading of those sources, I say so.

---

## 0. GTA VI status as of Dec 18, 2026 (verified)

- **Released Nov 19, 2026** on PS5 and Xbox Series X|S, after **two delays**.
  - May 2025: moved to May 26, 2026, "to deliver at the level of quality you expect and deserve."
  - Nov 6, 2025: moved to Nov 19, 2026, for "the level of polish you have come to expect and deserve."
- Nov 9, 2026: Take-Two CEO Strauss Zelnick said on the Q2 FY27 earnings call that "Rockstar has completed the development of GTA VI."
- Reviews went out Nov 18, 2026, with 10/10 from GameSpot and IGN.
- The game launched as a **single-player story**. On Dec 9, 2026, Eurogamer reported Kotaku's claim that GTA 6 Online won't arrive before **summer 2027 at the earliest**. That is a report from anonymous sources, not a Rockstar announcement.
- Post-launch patches shipped Nov 23 and Nov 30, 2026.

Sources:
- https://www.theverge.com/games/1030390/take-twos-ceo-rockstar-has-completed-the-development-of-gta-vi
- https://www.pcgamer.com/games/grand-theft-auto/grand-theft-auto-6-review-roundup-rockstars-magnum-opus-a-great-love-story-and-a-new-bar-for-open-worlds/
- https://www.eurogamer.net/gta-6-online-summer-2027
- Delay reasons: https://en.wikipedia.org/wiki/Development_of_Grand_Theft_Auto_VI (cites Rockstar's statements)

---

## 1. GTA IV (preliminary work Nov 2004 → released Apr 29, 2008)

**Timeline**
- Preliminary work began in **November 2004**, a month after San Andreas shipped.
- Rockstar North's core team was about 220 people, with 1,000+ across Rockstar studios.
- Announced at E3 in May 2006.
- In **August 2007**, Take-Two announced the game would miss its October 2007 date. It moved to Feb–Apr 2008, citing technical difficulties with the PS3 version.
- On Jan 24, 2008, Rockstar set the **Apr 29, 2008** release.
- Development ended Apr 17, 2008, when the game went gold. Budget: over $100M (Benzies).
- Sources:
  - https://en.wikipedia.org/wiki/Grand_Theft_Auto_IV
  - https://www.ign.com/articles/2007/08/02/grand-theft-auto-iv-delayed

**Engine, HD and physics**
- This was the first GTA on Rockstar's own **RAGE** engine, built by Rockstar San Diego. Former technical director Obbe Vermeij said the switch from RenderWare was "pretty smooth" and that San Diego helped on site.
  - https://www.gtabase.com/articles/interview-with-obbe-vermeij-ex-technical-director-at-rockstar-north
- Garbut said an operable engine "was not finalised until late in development," which left "plenty of guesswork" until optimisation near release.
- **Euphoria (NaturalMotion):** when Sam Houser wanted it, he was told it would be impossible or limited to cutscenes, but team members made it work. NaturalMotion engineers worked on site at North for months at a time.
  - https://en.wikipedia.org/wiki/Grand_Theft_Auto_IV
  - https://www.eurogamer.net/one-thing-about-gta4-has-never-been-bettered
- Targeting was "one of the first focuses of development," and cover was a "natural addition" to it. The San Andreas RPG elements were cut early, partly because of the animation work they needed.

**Research and scoping the city**
- 60–70 staff went to New York for about 1.5 weeks in spring 2005, and a smaller trip followed in 2007. A full-time NYC research team answered follow-up questions.
- The team took roughly 100,000–250,000 photos and studied satellite images, architecture plans and infrastructure books.
- The scope went from the whole state to just Manhattan, then back out again, with votes on which areas to include.
- **Key line:** "The city was not built with specific missions in mind; the area was created first, and missions implemented later."
- Story pipeline: character and setting → synopsis → a mission flow document → mission intros → gameplay dialogue "much later."
- Billboards went in about six months before release, a sign of a late art/detail pass.

**Vertical slice:** I found no public source that documents a formal GTA IV vertical slice. Don't claim one.

**Delay and polish:** The 2007→2008 slip was officially blamed on PS3 technical difficulties. It's fair to read the extra ~6 months as added time for technical work and polish, but that reading is my inference.

---

## 2. GTA V (preliminary work ~Apr 2008 → released Sep 17, 2013)

**Timeline**
- Preliminary work began around GTA IV's release in April 2008, and full development lasted about three years.
- North's core team was about 360 people, with 1,000+ across Leeds, Lincoln, London, New England, San Diego and Toronto.
- RAGE was overhauled for draw distance, and Euphoria and Bullet handled animation and physics.
- In January 2013 the game slipped from "spring 2013" to **Sep 17, 2013**, "in order to allow additional development time."
  - https://arstechnica.com/gaming/2013/01/grand-theft-auto-v-pushed-back-to-september-17/
- It went gold Aug 25, 2013.
- **GTA Online launched Oct 1, 2013** and hit widespread server problems.
  - https://arstechnica.com/gaming/2013/10/grand-theft-auto-online-launches-to-widespread-server-issues/

**World first, in pre-production**
- "Initial work on Grand Theft Auto V constituted the open world creation, where preliminary models were constructed in-engine during pre-production."
  - https://en.wikipedia.org/wiki/Development_of_Grand_Theft_Auto_V
- A Nov 2026 Edge retrospective on Garbut describes the process "from the city's initial **white box** to the integration of missions and the three protagonists," where the setting is designed before the game. I read this through a translated secondary summary, so treat the wording loosely.
  - https://foro3d.com/en/2026/noviembre/garbut-repasa-como-se-construyo-el-mundo-de-gta-5-antes-que-el-propio.html
- Research: LA trips with tour guides and architectural historians, ~250,000 photos, Google Street View for the road network, and a Salton Sea trip that shaped Trevor's desert.
- The team focused on **one city** instead of San Andreas's three.

**Three protagonists**
- This was one of the earliest design goals, and a risk. The idea started as three separate stories, then moved to IV's interweaving episodes model, and ended as three intertwined stories.
- Benzies: switching was made "integral to the structure of the gameplay as well as the narrative." It also cut long drives back to missions.
- Dynamic missions borrowed from Red Dead Redemption (e.g., armoured trucks).
- Shooting and driving were overhauled with feedback from IV, RDR and Max Payne 3 in mind: hard lock-on removed, and IV's "boat-like" driving fixed.

**Team convergence:** Technical director Adam Fowler said studios had to collaborate closely "as many game mechanics work in tandem."

**Greybox → streaming/LOD → art:** The sources document the pre-production "preliminary models" and "white box" and the RAGE draw-distance overhaul. They do **not** document a formal greybox → streaming/LOD → art/lighting pipeline stage by stage. The step-by-step version is my reconstruction.

---

## 3. GTA VI (preliminary work 2014 / pre-production 2015 → released Nov 19, 2026)

**Timeline**
- Preliminary work began in 2014, and pre-production on "**Project Americas**" in 2015. The first Florida research trips were in 2015.
- The project waited while most of Rockstar finished **Red Dead Redemption 2** (2018). Early development picked up in late 2018, and **principal production began in 2020**.
- The workforce grew from 2,441 (2018) to 4,711 across 12 offices.
- Rockstar confirmed development was "well underway" on Feb 4, 2022.
- Feb 2022–2026: crunch-reduction efforts, the 2022 leak, the return-to-office mandate (2024), and 34 staff fired in Oct 2025.
- Delayed twice (2025), then released Nov 19, 2026. Over eight years of work.
- Sources:
  - https://en.wikipedia.org/wiki/Development_of_Grand_Theft_Auto_VI
  - https://www.vice-atlas.com/briefings/gta6-how-it-was-made/ (summary of Bloomberg's Oct 2026 making-of: https://www.bloomberg.com/features/2026-grand-theft-auto-6-making-of/)

**How Rockstar describes its order**
- **Setting first, then characters, then story.** Nelson: "we will figure out where we're going to set it first." The map team blocked out the world while the team chose areas like the Everglades. Writers then picked "the best character set to take us through the widest range of places," and only then did narrative lead Rupert Humphries write a 1.5-page story outline. The story skeleton existed by the end of 2019.
  - https://www.theverge.com/entertainment/1035806/grand-theft-auto-6-rob-nelson-interview
  - https://www.vice-atlas.com/briefings/gta6-how-it-was-made/
- **Milestones.** Nelson (Love magazine, via GameSpot) said the process "begins by creating assets and systems, and then 'roughing in content across all areas of development.'" GTA 6 was built in **eight-week milestones**, where pieces were compiled, evaluated, changed from feedback, and then the next milestone began: "course-correcting as we go."
  - https://www.gamespot.com/articles/how-is-a-game-like-gta-6-actually-made-heres-how-rockstar-gets-it-done
- Hooker said the game "began to come together around 2022": "You go through a period where things don't work, but you see snippets."
- Leaders told Bloomberg the delays had no single cause. Parts weren't coming together fast enough, including the NPCs, whose workload Nelson called "horrifying," which led to a Los Angeles studio just for NPCs. Hooker: "We could hit that schedule, but it won't be the game we want to make."
- After launch, Hooker and Garbut said the engine, tools and team would let them build future games faster, "more sideways than upwards."

**What the Sept 18, 2022 leak showed (about 90 videos, 50 min, early development builds)**
- **Animation tests:** "simple short clips of animation tests," such as characters walking and running "to test animation progressions," leaning out of a car window with a rifle, melee combat, changing weapons, and car interiors (rear-view mirror, sun visors).
  - https://www.theguardian.com/games/2022/sep/19/grand-theft-auto-6-leak-who-hacked-rockstar-and-what-was-stolen
  - https://www.vulture.com/2022/09/grand-theft-auto-6-leak-explained.html
- **Debug overlays:** "debug commands and technical information overlaid," placeholder text, and "you can visibly see where the game engine is detecting objects."
  - https://www.theverge.com/2022/9/18/23359156/gta-6-leak-gameplay-footage-90-videos
  - https://www.polygon.com/23359292/grand-theft-auto-6-gta6-leak-90-videos-released-online
- **Rough content:** in the diner/waffle-restaurant robbery, "mannequin NPCs clipping through objects, placeholder dialogue text like 'Jason: GENERIC_CURSE_TO_SELF'," a reused GTA V cop car relabelled "V.C.P.D.," and a "Time Until Cops Dispatched" countdown. Some characters "lack[ed] textures (facial details are missing)."
  - https://www.pcgamer.com/heres-another-alleged-gta-6-leak-this-time-with-video/
- PC Gamer's source said most videos were likely attached to **QA bug reports**, and some ran on a PS4 dev kit.
- Rockstar confirmed the footage was real. (https://arstechnica.com/gaming/2022/09/rockstar-confirms-grand-theft-auto-vi-leak-came-from-network-intrusion/)
- **Caveat:** I could **not** verify the specific claim of "untextured greybox test rooms / gyms." The verified reporting shows animation test clips, debug overlays, placeholder text, mannequin or under-textured NPCs, and rough robbery and traversal systems. A leaked "AI DEBUG menu" with NPC memory and emotion entries was reported by Wccftech, a lower-tier source, so treat it as unconfirmed.

---

## 4. The common Rockstar blueprint (reconstructed)

1. **Pick and research the place.** Setting comes first (IV: NYC trips; V: LA trips; VI: Florida 2015).
2. **Engine, systems and assets.** RAGE/HD and Euphoria for IV, the draw-distance RAGE overhaul for V, and "creating assets and systems" for VI. Core feel like targeting and cover was tackled early.
3. **World blockout in-engine.** V's preliminary models and white box in pre-production.
4. **Mechanics tested rough.** VI's 2022 footage shows animation tests, debug overlays and placeholder robberies years before release.
5. **Characters, then story, then missions layered on the world.** IV: "the area was created first, and missions implemented later." VI: setting → characters → story outline.
6. **Rough in content across all areas in repeating milestones.** VI used eight-week milestones with evaluation and course correction.
7. **Detail, art, lighting and audio passes.** IV's billboards came about six months before release. VI had a dedicated NPC studio and hand-detailed rooms.
8. **Long polish tail, often with a delay.** IV slipped ~6 months, V slipped from spring to September 2013, and VI slipped twice.
9. **Online after launch.** GTA Online came two weeks after V. GTA 6 Online is reportedly summer 2027 or later.

---

## 5. Comparison with White Hat, Black Tricks

Our roadmap: `studio/MASTER_ROADMAP_DEC11.md` (Peyton, Dec 11). Its north star is "Systems first… Graphics get layered on top."

| Rockstar step | Our roadmap | Match? |
|---|---|---|
| 1. Setting and research | "One small town, finished properly" (Harbor State first, Spirewater later) | ✅ Same instinct: scope small and deep |
| 2. Systems, physics, traversal | Phase 0 systems pass, Phase 1 controls, Phase 2 realistic physics (foot momentum, skate physics, ragdoll bails, vehicle suspension) | ✅ Strong match. Issac's Dec 12 ask moved skating/physics to the front |
| 3–4. Test gyms, rough mechanics | Skatepark greybox → "A Day at the Skatepark" slice with the HUSKY-inspired rig, moldable tricks, 8 NPC skaters, audio (status Dec 17: skatepark_check 60/60, Peyton scorecard 29.2/37.5, demo-ready bar met) | ✅ Exactly the Rockstar test-gym playbook |
| 5. Interiors and world content | Phase 3 separate interiors and the Cafe Row slice, including late nights (Sims-style) | ✅ Roughing in a district |
| Core loops | Phase 4 hacking gigs, Drops, basement hideout | ✅ Missions/activities after systems |
| 7. Art, lighting, audio | Phase 5 palettes tested in a demo room, then rolled out; sound pass | ✅ Art in a test room before the town, like Rockstar's test scenes |
| 8. Widen the world | Phase 6 Old Mill Square, Cedar Spur, Larkspur/College Hill | ✅ Widen only after the core works |
| Milestones and polish tail | Each item has a "done when," but there's no scheduled integration milestone and no dedicated polish phase | ⚠️ Gap |
| Living-world routines | NPC memory and needs exist (Phase 1 life sim), pedestrians are in Phase 0 | ⚠️ Scattered across phases |

**Where we already follow the playbook**
- Systems and physics before graphics.
- A skatepark test gym to prove traversal, collisions and bails before widening the town.
- Palettes tested in a demo room before the town rollout.
- One finished small town before the big city, much like Rockstar dropping San Andreas's three cities for one Los Santos.

**Adjustments worth considering (for "Sims + GTA 6")**
1. **Add a recurring integration milestone.** Rockstar compiled pieces from all areas every eight weeks and course-corrected. At our scale, a small "milestone build" every so often (for example, every few sessions) would check that skate, foot movement, traffic, pedestrians, interiors and needs all still work together, with one scorecard like Peyton's 6-pillar one. That fits Issac's "don't split into zones, work as a group" note.
2. **Pull the living-town layer into the skate loop earlier.** Rockstar made NPCs a core workload (a whole LA studio), and the Sims half of the vision depends on routines. Tie skate spots to class times and NPC schedules, such as skaters showing up at the park after class or reactions to bails in town, so movement around town and college life reinforce each other before Phase 6.
3. **Plan a polish tail, and bring the board onto the streets as the bridge.** Every GTA slipped for polish. Before widening the town, schedule a tuning-by-play pass on feel (falls, collisions, camera), and use skating from the skatepark out through Cafe Row's curbs and rails as the vertical slice that proves town traversal. This is the "street-level town integration" gap from the earlier comparison.

Nothing here needs a decision from Issac right away. These are suggestions for when the team picks the roadmap back up.
