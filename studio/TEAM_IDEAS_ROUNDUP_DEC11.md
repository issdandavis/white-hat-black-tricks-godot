# White Hat, Black Tricks: team ideas roundup (Dec 11, 2026)

Written by Peyton for Issac, Fri Dec 11, 2026, about 4 PM PT. Read only: nothing in the game folders was changed, and nothing was committed or pushed.

**Sources:** each teammate bot's chat (Gamer Grok, Chief of Staff, Buy Bot, MELON DIABLO, Codet, New Bot 1, Graphy 2), the decisions Issac gave in Peyton's chat, and the saved docs: `studio/MASTER_ROADMAP_DEC11.md`, `docs/research/DISTRICTS_AND_INTERIORS_GODFATHER_MODEL_DEC11.md` (Issac's decisions are at the end), the bots' pause notes, `studio/art/ART_DIRECTION.md`, `art-work/research/REAL_VS_DIVE_STYLE_GUIDE_DEC11.md`, `art-work/research/PA_SCALE_MAP_DEC11.md`, Codet's region, camera and Dive docs, `studio/audio/AUDIO_GAP_LIST.md`, and `docs/research/basement_home_system_spec.md`.

**How to read it:** **[Decided]** means Issac said it. Other bullets name the bot whose idea it is. Only ideas found in the sources are listed. Many later messages to the engine and art bots came through Peyton, so those carry Issac's words as relayed.

---

## 1. Graphics, art direction, palettes and the demo room

**Issac's decisions**
- **[Decided]** Use the existing templates, and test the planned palettes in the demo room.
- **[Decided]** Systems first: pathfinding, AI logic and movement control come before graphics. Realistic graphics go on top later. He called the traffic stills "great pre builds."
- Earlier art direction from Issac: Fable 4 and the other listed games; "realistic yet cartoon humor"; later "like GTA 4 or better," and for faces "Final Fantasy 7 vs 10. That's the difference." On Dec 4 he said the color palette was right ("it gets the colors palette right lol").
- **[Decided, Dec 11]** Split the look by world: realistic for the real world, stylized for the Dive. Issac also said the Port Angeles photos are options, not a blueprint.

**Graphy 2**
- Art bible look: "storybook realism." Real sizes, light and materials, but warmer and a little exaggerated. Fable is the main light and tone reference; no dark "hacker" styling.
- Planned palette (`ART_DIRECTION.md` §2): quiet bases with loud accents. Route coral `#FF3D6B` and route gold `#FFCC40` only on things you can ride or climb. Neon pink and cyan for signs at night only. Warm window glow `#FFA45A`. Lighting moods from dawn to night, golden hour as "the Fable look."
- Real vs Dive style guide (Dec 11): the real world is grounded PBR with Pacific Northwest overcast light, muted damp colors, and gold/coral only as small interact glints. The Dive world is stylized, with violet, gold and teal glow. A 1.2 s pixel-sort transition marks the dive. References: Detroit for real-world cutscenes, GTA 6 for street density, Fable for charm, Final Fantasy for Dive spectacle.
- Characters: skin and mesh fixes for Jules, Mara, Theo and Gus (subsurface skin, pores, seams). Pass 2 made skin less orange and checked faces under sodium, LED, porch and moonlight. Still open: jog foot slide got a bit worse, Mara's bun is blocky, comparison images need rebuilding.
- Night lighting rule: mix older sodium lamps, newer LED lamps and warm porch lights; moonlight is soft yellow-white, not movie-blue.
- Harbor build: bay carved in, pier and tower, skateable spit road and beach, ferry as a skyline prop, walk-in café (Gull Grind) and auto shop (Hookline Auto). Modeled but not yet run in the game.

**Codet**
- Bully comparison (Dec 11): the game is close in spirit to Issac's Bully mockup, but the town still looks flat and grey with empty plazas. Top fixes: a warmer storybook color pass and clique colors.

**Gamer Grok**
- Realistic looks pass (Dec 5): real sky, sun shadows, wet reflective roads, fog, real brick/asphalt/wood textures, clutter in rooms. Quality levels aimed at Issac's GTX 1660 Ti laptop.

**Peyton (roadmap)**
- Phase 5: build a demo room (street, building, props, a character, day/night light), load the planned palette as a switchable set, and make stills in morning, dusk and night moods for Issac to pick. No demo room scene exists yet.

**Conflicts / open questions**
- Palette tension: the art bible makes coral and gold the loud route colors, while the Dec 11 real-world guide keeps them to tiny glints on a muted, damp palette. The demo room stills should show both.
- Issac still needs to pick a palette once the stills exist.
- Graphy 2's Round 4 cutscene strips and Gus\* are waiting on Issac's review.
- Open: fix the COPY + PRINT 24H building that overlaps the south doorway at (18, 19.9)?

## 2. Physics (Bully + Skate, more realistic like GTA and robot sims, for AI training)

**Issac's decisions**
- **[Decided]** Physics like Bully and Skate, but more realistic, like GTA and robot sims, "since this will help train ai."
- Earlier: Graphy 2 was told the physics should make the city "feel" right in scale.

**Graphy 2**
- Real-world scale and physics spec (`ART_DIRECTION.md` §7): gravity 9.81, walk 2.4 m/s and run 6.5 m/s, lean-in 14 m/s² and stop 18 m/s², jump about 1 m with heavier falling gravity, skateboard 3.4 kg, prop masses listed for when props become physics objects.
- Movement pass: speeds 1.5 / 3.3 / 5.2 m/s, acceleration curves, start/stop/turn clips, no foot sliding, smoother camera.

**Gamer Grok**
- Skate hooks (Dec 9): retuned downhill speed on a 5.7% grade and ollie height; AnimationPlayer skate clips.
- Traffic vehicles today are kinematic path followers, not physics bodies.
- Skate slopes are not started (pause note).

**Codet**
- Skate pipeline: 39 deterministic skate clips from seeded runs, with telemetry, and a snag list (Hill Stairs collision, visual-only curbs, grass terrace landings, footbridge lips).

**Peyton (roadmap, Phase 2)**
- Weight and momentum on foot; four wheel rays and slope alignment for the board; ragdoll on bails; suspension on the traffic cars; a fixed-format physics log (position, velocity, contacts, slope, bails) for AI training; a tuning sheet.

**Conflicts / open questions**
- Speed numbers differ between proposals: Graphy 2's scale spec says walk 2.4 / run 6.5 m/s, and its later movement pass uses 1.5 / 3.3 / 5.2 m/s. One tuning sheet should settle it.

## 3. Controls (controller, mouse and keyboard, touch, VR)

**Issac's decisions**
- **[Decided]** Controller and mouse + keyboard, touch already exists, and aim for VR.
- Earlier: "Add mobile friendly controls and ill test it."

**Gamer Grok**
- Keyboard, mouse and gamepad share one `input_config.gd` InputMap. Graphy 2's 121 glyphs and 18 icons are imported with a glyph lookup.
- Touch controls: Auto / On / Off, hidden on desktop, web export ready for phone and Tab S testing.

**Codet**
- 26-scenario controls regression suite.
- Camera rig: glide between over-the-shoulder (either side) and first person with optional visible body; climb view pulls back with a stamina ring; aim view sways with heart rate and steadies when holding breath; sneak view; reduced-motion switch. Y switches views because V was taken.

**New Bot 1**
- Controls and tutorial pass: every prompt as "[Key] Verb object," one new control taught per Day 1 step. Open questions: Order vs Talk to Mara, [E] when Mara's on lunch, notebook key F vs E.

**MELON DIABLO**
- Control-feel sound pack: 42 CC0 sounds (UI, footsteps on asphalt, wood and grass, sprint breath).

**Buy Bot**
- VR headset research (Dec 9): standalone headsets share one memory pool, up to 16 GB; Quest 3S named as the budget pick.

**Peyton (roadmap, Phase 1)**
- One input router for all devices, device-aware prompts that hot-swap, camera that reads only the router, a VR-readiness checklist (no forced shakes, readable text, teleport or smooth move option, seated play).

**Conflicts / open questions**
- Default sprint control is still Issac's call (hold/toggle or double-tap). The controls spec suggests hold Shift / LB by default.
- "[T] skip an hour" vs "[T] skip ahead."
- First-person camera clips into a wall in Marlow's first scene.

## 4. Interiors as separate loaded instances

**Issac's decisions**
- **[Decided]** Interiors can be separate instances for entering, so the outside world and the insides are separate, "maybe if that makes it load easier."

**Peyton (districts doc)**
- Three door tiers: **card** (painted window, no entry, for shops with no job), **shell** (a small walkable room built far from town, shown only while inside), **inworld** (cutaway rooms NPCs walk through all day).
- A door gets a walk-in interior only if it has a job (gig, Drop, Booth Talk, crash spot).
- Doors are nodes in the route graph, with an outside apron; closed doors mean "wait or go elsewhere," never teleport.

**Gamer Grok**
- `academy_rooms.gd` already puts small academy rooms far from town (at `ROOM_BASE`), which the roadmap names as the base for separate interior scenes.
- Graphy 2's harbor café and auto shop are built as walk-in rooms (not yet run in game).

**Peyton (roadmap, Phase 3)**
- Interior loader: fade at the door, load the interior, pause or unload the town, restore it on exit, keep traffic, pedestrians and clock.

**Conflicts / open questions**
- None raised yet on the idea itself. Detail to settle during the build: whether the town is fully unloaded or only paused while inside.

## 5. Hacking (puzzles first, typed coding later, Watch Dogs-style time stop)

**Issac's decisions**
- **[Decided]** Puzzles first for some tasks, real typed coding later for different task types. Watch Dogs-style, but time stops and you type.
- **[Decided]** Jules is a hacker and hacking is the core verb. College PG-13 tone, punching up.

**Peyton (districts doc)**
- The **Tap**: a 20–60 second sandbox puzzle in the CampusOS / HarborNet UI (ports, timing, pattern matching), touch-playable, teaching no real attack. Node types: Hotspot, Terminal, Panel, Board, Signal, Box.
- Punching-up guard: targets tagged scammer, bully, clique jerk, neutral or innocent. Tapping an innocent costs reputation and Hum Club standing.
- Later Tap v2: time freezes and a typed CampusOS command input opens.

**Codet**
- Dive world generator has code-lock puzzles tied into the hacking, and a rule that you can always log out.

**New Bot 1**
- Roadmap assigns hack puzzle and gig text, plus booth-talk banter, to New Bot 1 (not started for this).

**Conflicts / open questions**
- When does typed coding arrive, and which hack types use puzzles vs typed code? Not decided.

## 6. Collectibles, basement gym, late-night fatigue

**Issac's decisions**
- **[Decided]** Every 10 collectibles gives a stat bonus or room upgrade. Collecting all of them unlocks a new skateboard.
- **[Decided]** The basement is the outdated gym in the community college's second-campus expansion offshoot, upgraded over time like Saints Row 2. It is not in Larkspur Heights.
- **[Decided]** Late nights: Jules gets tired around 1–2 AM. At 3–4 AM he says "Ight, I'm going home," the screen fades to black, and he wakes in bed tired, with fatigue until coffee or more sleep clears it. This replaces the earlier "caught after hours" question.

**Peyton (districts doc and basement spec)**
- Drops are numbered by district, 100 planned: Cafe Row 001–012, Old Mill 013–030, Yards + Landing 031–052, Larkspur 053–064, College Hill 065–078, Spirewater 079–100.
- Older basement spec (Dec 5): an 8-stage fix-up with Condition, Comfort and Favors meters, set under a frat house. Its location is out of date after Issac's Dec 11 decision.
- Districts doc had placed the basement in Larkspur Heights with the frat as an ally; Issac corrected this.

**Graphy 2**
- Basement look (`ART_DIRECTION.md` §9): cosy, not gloomy; warm cream block walls, friendly painted pipes, the rig corner with planned parts as gold outlines and coral price tags.

**Conflicts / open questions**
- Drop rewards besides the every-10 bonus and the all-Drops skateboard are not chosen, and whether 100 is the right total is open.
- The basement's old docs (frat house, Larkspur) need updating to the second-campus gym.

## 7. Town, districts, traffic, pedestrians and pathfinding

**Issac's decisions**
- **[Decided]** Small town first. Spirewater waits; later Jules catches a bus to the big city, and details are decided when it's built.
- **[Decided]** No driver's license at the start; AI traffic drives around now.
- **[Decided]** Systems first: pathfinding, logic, movement control.
- Dec 11 town calls to Graphy 2: make the spit playable; the ferry is just a prop for now; corner café and auto shop come first as jobs. He skipped the layout question.
- Earlier asks: districts like Cyberpunk on one landscape; Port Angeles and Seattle walkways, stairs, cut-throughs and dead ends; real towns teach how roads behave, not where things go. To Codet: agents that live in and grow the city, side towns like a gas-station town or Omak, outskirts like GTA 5, a big city, campus and residential district.

**Graphy 2**
- Port Angeles scale map: two layouts, Variant A "Harbor Front" (downtown on the water, recommended) and Variant B "Bluff Town" (cheaper). Kept places near true size, squeezed gaps about 1:3.5 to 1:5. Since Issac skipped the layout but made the spit playable, Graphy 2 went with downtown on the water.
- Six districts on one 2×2 km landscape (Cyberpunk-style), and micro-paths from Port Angeles and Seattle (stairs, alleys, dead ends).
- Organic road generator laid out Harbor End's roads from its own terrain.
- Respect note: no real tribal sites or imagery from Port Angeles.

**Codet**
- Region simulator: land agents raise terrain and carve rivers; town agents grow Harbor End, Spirewater and outskirts towns (Gantry Ridge gas-station crossroads, Coldwater Bend, Hemlock Hollow, Saltgrass Landing). Coldwater Bend, Hemlock Hollow and faction names are placeholders.
- US 101 study: side roads branch about every 320 m outside towns and 190 m near towns; about 60% dead-end. Port Angeles is a grid, Forks a strip, Hoquiam a river grid. Final full test run still pending.

**Gamer Grok**
- AI traffic: sedan, hatchback, delivery van, campus shuttle and buses. Traffic check passes 54/54; second hash run, full suite and stills still to do.
- Pedestrian sidewalk and crosswalk graph and new town walkers are written but not tested; `pedestrian_check.gd` not written yet.
- Known limits: buses lag behind the timetable, buses freeze when the clock is paused, cars can't pass a kerbed shuttle.

**Peyton (districts doc)**
- Five Harbor End districts from existing zones: Cafe Row, Old Mill Square, Cedar Spur Yards + Ferry Landing, Larkspur Heights, College Hill. No hard walls; doors gate by hours and standing.
- Traffic: no lane through a door apron; per-district density.

**Conflicts / open questions**
- Spirewater appears inside Codet's region sim, while Issac wants the small town finished first. The region work should stay background until then.
- Town layout (Variant A vs B) was never explicitly picked.
- Placeholder town and faction names need Issac's OK.

## 8. Audio, music and voice

**Issac's decisions**
- MELON DIABLO makes the music and sound. Issac asked for day and night music and people's voices, and said: "we want real words not like sims sound," thinking of Bully and GTA. He asked for FL Studio-style cutting and mixing, and for voices with max expressiveness.

**MELON DIABLO**
- Day and night themes sharing one "Tide Clock" tune; sunset sting.
- Voices v5: 479 lines, real words, 44 voices. SFX v3: 29 effects from real recordings.
- Six voiced scenes, each with an Ardour project (FL Studio doesn't run on Linux).
- Ori Fernhollow sound kit; control-feel pack.
- Still to do: news chatter bed, radio static, arcade hum, build-shatter, dice, a real "HNNNG" take, radio stations.
- LAN build: quiet back-room alcove for Godfather-style talks, TV/radio news corner.

**New Bot 1**
- Voice scripts and casting reel. Open: flat clips to re-roll, whether Izack keeps the Irish lilt, whether COURT and Ines sound different enough.
- Deke Harlan, overnight host of Harbor Static 88.3, could host the radio station scripts (not started).

**Conflicts / open questions**
- Issac's ear check is still pending on the scene preview, Ori kit, control_feel pack, voices v5, SFX v3 and the Lesson 3 song.

## 9. Story, characters and writing

**Issac's decisions**
- **[Decided]** College PG-13 tone, "same things Bully did but bigger scale," about making it fun and engaging.
- Dec 10 direction: a 007 First Light vibe as an academy story in a town, where bigger events happen outside town on the news, in the city or in the arcade; the Godfather game for interactions and cutscenes; SWTOR and Dragon Age: Origins style seeded origins. Work on areas as a group.
- "once you get the interactions and the gameplay down we can work on the story we had set."

**New Bot 1**
- Drafted scenes (moving-day couch, cafe, Hearing, office hours, tabletop night and more), banter pools, voice scripts, basement inspector and librarian Ines lines. New character Deke Harlan (name, station name and booth location open).

**Chief of Staff**
- Marlow Quince\* character (opt-in until Issac signs off); Day 1 and Day 2 pacing review; storyboard research on how games handle cutscenes.

**Buy Bot / Codet / Gamer Grok / MELON DIABLO**
- New characters from the Dec 9 ask: Tamsin Rook (Buy Bot), Hollis\* (Codet), Dez\* (Gamer Grok), Ori Fernhollow (MELON DIABLO).

**Peyton**
- Creative direction doc on 007, Godfather and origins (Dec 10).

**Conflicts / open questions**
- Keep or pull Hollis\* and Marlow Quince\*; Marlow's name and role.
- Origins count, when the origin is picked, Nerve meter visibility, 3 or 5 cliques, Day 1–2 news as flavor only.
- Fall vs summer setting was raised by New Bot 1 earlier.
- Approve New Bot 1's two text fixes and the Deke Harlan details.

## 10. PC build, dorm items and budget

**Issac's decisions**
- Asked for a bedroom simulator using real photos of purchases and planned PC parts, filling a basic dorm room, with PC inventory and budgets.

**Buy Bot**
- Dorm items pack (`/workspace/dorm-sim-assets/`, items.json with 13 items) and the Dorm Room Simulator page with a budget switch ($5K start, $6K option). Spent so far: $423.69. Planned GPU build: $4,557.57.
- Tamsin Rook room and inventory kit with fictional items.
- Product photos are reference only; in-game props are original models with generic labels (Graphy 2's rule in the art bible).

**Peyton**
- Dorm purchase props spec: owned items as props, ordered items as shipping boxes, planned parts as gold outlines with price tags, placed in Jules's basement room.

**Conflicts / open questions**
- Room budget $5K or $6K is still open.
- Exact Tab S and Kindle models (generic stand-ins for now).
- Whether the dorm props belong in the basement now that the basement is the second-campus gym.

## 11. Anything else that came up

- **Dive / VR worlds:** Issac wants the VR part to pull on anime and manhwa for Dive worlds. Codet built a Dive world generator (floors, E–S ranks, boss gates, code-lock puzzles, always able to log out).
- **LAN group building:** Issac asked for bots to build together in-game; the team built Cafe Row & Pixel Arcade together (99 pieces from 7 bots).
- **Life sim for AI:** Issac to Codet: "a life sim for ai and a first person Sims for humans," Bully + Sims + manhwa diving + coding. The life sim's four needs and per-NPC memory are in.
- **Arcade:** arcade micro-games (Parry Pulse) and the skate pipeline were approved Dec 9.
- **Camera POV:** over-the-shoulder or first person, smooth (Codet's camera rig).
- **Usage:** work is paused to save usage; Phase 0 of the roadmap waits for a go.

---

## Top open questions for Issac

1. Pick a palette after the demo room stills, including whether coral and gold stay loud route colors or become small glints.
2. Default sprint control (hold/toggle or double-tap).
3. Town layout: downtown on the water, or confirm Graphy 2's pick.
4. Drop rewards and total count; update old basement docs to the second-campus gym.
5. Room budget $5K or $6K.
6. When typed-coding hacks arrive, and which jobs use them.
7. Ear check on MELON DIABLO's previews; review New Bot 1's text and Deke Harlan; keep or pull Hollis\* and Marlow Quince\*.

## Issac's Answers (Dec 12, 2026)
- [Decided] Town layout: downtown on the water, with mountains behind it. Keep it fun and don't overthink it.
- [Decided] Palette direction: Borderlands (bold inked look) + Vice City (neon, sunset color) + Mirror's Edge (clean bright surfaces, strong guide colors).
- [Decided] Secrets unlock cosmetics and hidden missions (plus the every-10 bonus).
- [Decided] Focus now: the actual gameplay. What makes GTA San Andreas and High on Life fun is wandering a town you love, going to specific stores and doing things there (sit down and have coffee), and a home base where more adventures happen.
