# Next-gen look reference for Harbor End

**White Hat, Black Tricks** — art-direction targets for the Harbor State town in Godot 4.7.

Accessed 4 December 2026 (America/Los_Angeles). This is a research and target note. It does not change the game, and it does not copy names, buildings, or map shapes from *Bully* or any other game.

Companion files (original diagrams only):

- [look_refs/palette_swatches.svg](look_refs/palette_swatches.svg) — color chips from the current slice
- [look_refs/roles_and_lighting.md](look_refs/roles_and_lighting.md) — simple diagrams of color roles and day / sunset / night

## How to read this

Three kinds of statement are marked as we go:

- **Verified.** A fact I opened and read in a source, cited in MLA style. Quotes are word-for-word.
- **Unverified.** A rumor, a press guess, or a claim I could not confirm from a source I actually opened.
- **Our target.** What Harbor End should aim at in Godot. These numbers and hex values are ours (or already in our code). They are not official values from *Bully*, *Mirror's Edge*, PANLINE, or *Skate*.

A few technical words show up because they are the actual knobs in Godot. In plain language:

- **Albedo** is the base color of a surface, before light hits it.
- **Roughness** is how matte or shiny that surface is (0 is a mirror, 1 is chalky).
- **Metallic** is whether it behaves like bare metal (1) or like paint, stone, or cloth (0).
- **Field of view (FOV)** is how wide the camera sees, in degrees.

## What the current build already looks like

I only *read* the slice. I did not edit engine files, run Godot, or change any art.

The v4 art pass already built real building parts, coral-and-gold skate edges, and a day/night cycle (*Harbor End art pass (v4)*). A later pass (`look_pass.gd`, `tex_gen.gd`, `town_art.gd`) adds procedural surfaces: asphalt with cracks and puddle patches, slab sidewalks, and a mute function that pulls candy-bright wall colors toward a dustier tone while leaving neon and route accents alone.

A 4 December 2026 screenshot of Front St (`screenshots-town/85_after_front_st_west.png`) still reads a bit like a bright cartoon town: simple box buildings, pale speckled walls, mint-flat grass, and low-poly trees under a clean blue sky. The road now has cracks and stains, and shop signs exist, but many walls still feel like one flat fill. Characters are faceted low-poly bodies on the same old rig; clothes and faces are still placeholder (*Harbor End art pass (v4)*; `person.gd`).

That is the gap this note is for. Issac wants the town **grounded, stylized-realistic, and fun, not gloomy**. The mix we are coding toward is “next-gen *Bully*, with a clean *Mirror's Edge* / PANLINE sense of color-as-route, and *Skate 3* / *skate.* streets you can read at a glance.”

Current numbers already in code (verified from the scripts, 4 Dec. 2026):

| Thing | Current value |
| --- | --- |
| Coral route color (`TownArt.ROUTE`) | `#FF3D6B` — `Color(1.0, 0.24, 0.42)` |
| Gold (`ROUTE_GOLD` / `NEON_GOLD`) | `#FFCC40` — `Color(1.0, 0.8, 0.25)` |
| Character height (Jules's collision capsule) | 1.8 m tall, 0.35 m radius (`player.gd`) |
| Street camera | arm length 5.5 m, FOV 62° |
| Low close camera (already on a toggle) | arm length 2.4 m, height 0.85 m, FOV 74° |
| Board camera | arm length 4.6 m, height 1.35 m |
| Day sun energy | 0.15 + 1.4 at full day (about 1.55) |
| Night sun / moon energy | 0.15 |
| Depth fog | starts at 140 m, fades out by 380 m |
| Night wet-street control | asphalt `roughness_mul` eases to 0.42 |

---

## 1. What makes Bullworth feel like Bullworth

*Bully* (Rockstar Vancouver / Rockstar Games, 2006; *Scholarship Edition*, 2008) is a layout and tone guide for Harbor End, not a kit to copy. The town-map note already uses it that way (`bullworth_map.md`).

### Art direction (verified)

Steven Olds is credited as art director on *Bully: Scholarship Edition*. Andrew Wood and Jae Young Lee are credited for environment art, David Byun for graphic art, and Ken Nicholls for concept art (*Bully: Scholarship Edition* credits, from the manual as listed by MobyGames).

Wood, one of two environment artists who stayed through ship, later described how the look was formed. The game “was pitched to me as an Americana piece. The goal was to have it look and feel more akin to a Norman Rockwell painting.” Midway through production, “a mandate came in from the Rockstar head office… to make it more photoreal.” The team “had to redo all the textures” and “revisit models that were more stylised and wonky-looking — straighten them out, readjust them.” The result, he said, was “this mix of both that, in a very broken, strange, happy-accident kind of way, really worked for that particular game and narrative. It has its own identity because of that decision” (Cole).

That mix is the useful lesson. Bullworth does not look like a pure cartoon, and it does not look like a photoreal city either. It sits in between: stylized enough to be fun and readable, grounded enough that a boarding-school town feels like a real place.

About four-fifths of the engine and code came from *Grand Theft Auto: Vice City*. Wood put it at “a good 80% of the RenderWare engine and code” (Cole). The difference was in the brawling and in that hybrid look, not in inventing a new engine.

Jeff Gerstmann’s contemporary review did not write a long art-direction essay, but it does describe the characters as “over-the-top caricatures” of high-school types, and it calls the cutscene animation “lifelike” and the look “great” once you allow for the age of the PlayStation 2 (Gerstmann).

**Our target, not a Wood quote:** Harbor End should take the same *kind* of mix. Keep a stylized, slightly larger-than-life read. Add wear, real materials, and light that has weight. Do not slide all the way into grim realism, and do not stay in bright, flat, sitcom colors.

### Scale (verified, with a limit)

I did not find an official Rockstar size for Bullworth. One editorial later put it at about 5 km² (see `bullworth_map.md`). Treat that figure as **unverified as an official number**.

Harbor End is already much smaller on purpose: about 0.5 km east to west by 0.45 km north to south, short enough to skate across in about a minute (`harbor_end_town_map.md`). Tight and packed is the point, not a huge empty map.

Wood also recalled that skateboards arrived “two weeks before we released,” and that every curb had to be set at a 45-degree angle so boards could roll up onto them (Cole). The practical lesson: if the board is part of how you see the town, the curbs, ledges, and sidewalk lips have to be built for it, not stuck on at the end.

### Wear, signage, and a lived-in town (partly verified, partly our target)

I did not find an official art postmortem that says “use this much graffiti” or “paint shop signs this way.” What is on the record:

- The school year is written into the world. Wood says the story “takes place across a whole school year, marked by changing seasons and missions related to specific holidays like Halloween and Christmas” (Cole).
- There is a dedicated graphic-art credit (Byun), which at least shows signage and printed graphics were a real job, not an afterthought (*Bully: Scholarship Edition* credits).
- The town is small enough, and dense enough, that shops, classes, and street furniture do a lot of the storytelling (Cole; Gerstmann).

**Our target:** Harbor End should feel used, not abandoned and not brand-new. That means cracks, oil stains, faded paint, posters, named shop signs you can actually read, bus ads, and a little friendly graffiti. It does not mean piles of trash or a brown filter. Cafe Row already has the right instinct (a chalkboard, a laundry sign, a last-bus line). Extend that to every block.

### Seasons (verified)

Seasons are part of how Bullworth changes, not just a skybox tint. Wood’s “whole school year” line, with Halloween and Christmas missions, is the verified source (Cole). I did not open a primary source that spells out the exact start and end of the snowy chapter, so treat detailed “Chapter 3 is only winter” beat sheets from fan wikis as **unverified here** unless a later pass checks them.

**Our target:** Harbor End does not need a full four-season system in this pass. When seasons do come, they should change the streets you skate (wet leaves, slush, long summer evening light), not only the sky color. Keep the town fun in every season. Winter should look cold and bright, not bleak.

### Official sequel and remaster status (verified official vs rumor)

As of 4 December 2026, I found **no official Rockstar Games or Take-Two Interactive announcement** of a *Bully* sequel, a new remaster, or a 20th-anniversary edition for current consoles or PC.

What is official, or close to official:

- An enhanced *Scholarship Edition* came out in 2008 for Wii, Xbox 360, and PC (Cole).
- *Bully: Anniversary Edition* came to iOS and Android on 8 December 2016. Polygon, reporting Rockstar’s launch, says it includes the original game plus *Scholarship Edition* improvements, and that Rockstar described it as modified for “high resolution screens,” with touch controls and controller support (Stark).
- In September 2025, Dan Houser — Rockstar co-founder, by then no longer at the company — was asked at Los Angeles Comic Con why *Bully 2* never happened. GameSpot, citing IGN’s panel coverage, quotes him pointing to “bandwidth issues,” and adding, “If you’ve got a small lead creative team and a small senior leadership crew, you just can’t do all the projects you want” (Marnell). That is a former executive explaining a past gap. It is **not** an announcement of a new game.

What is reported, and should stay marked **unverified as official company statements**:

- In 2022, Blake Hester at *Game Informer* reported, from interviews with former Rockstar New England staff (most anonymous) and one former Rockstar New York staffer, that the New England studio worked on a *Bully 2* and that the project was later shelved in favor of other work, including *Max Payne 3* and *Red Dead Redemption* (Hester). Rockstar itself has not, in any page I opened, confirmed that project.
- Cole’s 2025 feature also says a sequel “reportedly” was in the works at Rockstar New England and was “quietly discontinued in favour of *Red Dead Redemption*” (Cole). The “reportedly” is doing real work there.
- Online speculation that *Bully* might be included in a future, unnamed Take-Two remaster slate is **unverified**. The Take-Two fiscal 2026 results release I opened (21 May 2026) does not name a *Bully* remaster or sequel (Take-Two Interactive).

**Our target:** do not wait on a Rockstar remaster to define this look. Build Harbor End’s own mix of stylized and grounded, and keep it original.

---

## 2. Mirror's Edge, Catalyst, and PANLINE

### Mirror's Edge (2008) (verified)

Art director Johannes Söderqvist was asked to “create an art direction that makes you recognize a *Mirror's Edge* screenshot immediately in a sea of other games.” The team built “a world where contrast in colors, lighting and space impacts your senses” and looks like it is seen “through the eyes of a runner.” On the famous red: “Red looks so awesome against white and it is a very strong vibrant color in a classic sense unlike hot pink, orange or turquoise.” The rest of the palette was tightly controlled: “The blue skies and shadows together with the white geometry create a minty cool look and all the other colors we used were chosen as a contrast to this, mainly warm autumn hues. Green was practically banned from exteriors and instead used in a lot of the interiors.” Reference photographs came from a trip to Tokyo (Rizkalla).

Lighting was heavy work. Söderqvist said lighting one level “could take more than 20 hours,” and DICE worked with Illuminate Labs on the bounce of colored light onto white walls (Rizkalla). We will not pre-bake lights for 20 hours. In Godot we already use live sky light, soft contact shadows, and (on a real graphics card, high quality) bounced light. The idea to keep is simple: **white or light walls, plus a few strong colors, and light that actually colors the surfaces it hits.**

Producer Nick Channon called the red “runner vision.” In parkour, he said, a runner sees stairs as something to jump or run, not only as stairs. “The red elements, and the runner vision, are elements that she feels that she can use to her advantage as she runs through the levels,” and they also work as hints for the player (Remo).

An early all-white, cartoon-outline look failed. Senior producer Owen O’Brien later said, “We tried doing it completely white and cel-shaded, but it didn’t work. You needed something between not too busy that it confused your brain, but not so clean that you couldn’t judge distances” (Gordon). That is a direct warning for us: a Super-flat white town, or a busy sticker-bomb town, will both be hard to run and skate.

I did not independently open the SIGGRAPH 2010 course slides or the “Behind the *Mirror's Edge*” studio PDF in this pass, so I am not quoting them here.

### Mirror's Edge Catalyst (2016) (verified)

Art director Jhony Ljungstedt said the City of Glass “needs to feel like a place that can actually exist,” even though it is a near-future city. The team looked at Singapore, Tokyo, and Shanghai for shape and infrastructure, and treated the skyline like nature: “you have mountains, you have valleys,” so a runner can get high, read the space, and pick a route. He called the careful placement of useful objects “the rhythm of details”: “Your eyes sort of connect those lines together.” The shared rule across districts: “This is a white and bright and shiny world… Everything needs to feel white. That together with the color accents makes up the visual style of the first game.” Districts then change shape and mood — some more angular, some heavier, some closer to water — without leaving that white-and-accent family (Webster).

Design director Erik Odeldahl described two layers of route-reading. First, the world itself: “scratch marks, foot marks on walls” to show a good place to run up or across, plus vents and railings of a set height that always work the same way. Second, a “Runner’s Vision” the player can switch on, which “algorithmically generates a crimson path” from where you are to where you are going (Wawro). Harbor End already has a version of that second layer: coral rails and the HarborNet route view (hold **V**). The first layer is the one to strengthen — ledges and rails should still make sense with the highlight turned off.

Ljungstedt’s “believable city” rule matters for us too. Accent colors should mark useful routes and local character, not float on surfaces that make no sense as paint or signs.

### What PANLINE actually is (verified, with a clear limit)

PANLINE is a first-person parkour and courier game from the studio Viridian Matters, listed as coming to Steam Early Access in **2027** (not 2026). The Steam page, opened 4 December 2026, is the official source for the following:

- It has been “under development since late 2025.”
- You play a runner doing jobs for the Charter crew in a post-scarcity city. PANLINE itself is the “Civic Flow Engine” that keeps the city supplied.
- Your PANLET is a jailbroken handheld that can hack city infrastructure and can crack if you land badly.
- There is no map, only a compass, landmarks, and memory.
- Days and nights are split; a Night Running Pass unlocks night runs.
- Early Access is planned to include the core move set, a courier-job sandbox, several districts, upgrades, and a taste of the story, with a rough hope to reach version 1.0 in a 1–3 year window (*PANLINE*, Steam).

The official site, panlinegame.com, lists the team under the heading “We build parkour games” and does **not** publish a written style guide, palette, or art-direction essay (*PANLINE*, official site).

Press descriptions of the *look* are not studio style guides. I am repeating them only as what reviewers said about the screenshots and clips:

- Justin Wagner at *PC Gamer* (15 March 2026) wrote that “the streaks of color splashed over each environment lack *Mirror's Edge*'s iconic red, instead opting for hues of bright blue, orange, algae green, and more,” and that it “takes place in a gleaming dystopia full of spotless white skyscrapers” (Wagner).
- Weronika Winiarczyk at *G2A News* (19 March 2026) called it “a futuristic white city with strong color accents like blue, orange, and green,” and also wrote that the studio previously created *Ikarus Parkour* (Winiarczyk). Treat that last point carefully: the *Ikarus Parkour* Steam page lists **Vanja Aleksić** as developer and publisher, not the company name Viridian Matters (*Ikarus Parkour*, Steam). Vanja Aleksić is listed on the Viridian Matters site as a generalist / environment artist. Related people, but not the same credit line.

Winiarczyk’s article still says “planned for 2026.” Steam, which is newer and official, says 2027. **Use Steam for the date.**

I did not watch trailer video frame by frame in this pass, and I found no official hex palette. Any “PANLINE color” we use is **our target**, borrowed in spirit (clean light city, strong accent colors as wayfinding), not a copy of their city or UI.

**Our target from this section:**

1. Keep walls light and a little dusty, not grim, and not a flat cartoon fill.
2. Use **our** coral and gold, not *Mirror's Edge* red and not PANLINE’s blue/orange/green, as the color that means “you can ride or climb this.”
3. Leave enough surface detail (cracks, joints, wear) that you can judge a jump or a grind. O’Brien’s “not so clean that you couldn’t judge distances” is the rule (Gordon).
4. Stay warm and fun. *Mirror's Edge* is minty and a little cold on purpose (Rizkalla). Harbor End should not become a chilly white mega-city. Shop-window light, a blue daytime sky, and coral-pink dusk already fit us better.

---

## 3. Skate 3 and skate. (2025)

### Skate 3 (2010) (verified)

*Skate 3* is set in Port Carverton, a new city after the first two games’ San Vanelona. Official and preview coverage frames it as a welcoming “skater’s paradise”: “unique districts, plazas, skateparks and endless lines,” and, in senior producer Jason DeLong’s words as reported by GameSpot, a place that “draws inspiration from famous skate spots from all over the world then drops them into one great big hodgepodge of benches, ledges, and impossibly inviting urban architecture,” where “the sun never seems to stop shining” (McInnis; see also the already-sourced note in `sims_skate3_zomboid.md`).

I did not find a formal *Skate 3* art-direction postmortem, and I did not find an official Black Box or EA document that calls the camera a fisheye. What is documented is a close-up camera and a farther one that shows more of the street (that split is discussed, with sources, in `sims_skate3_zomboid.md`). “Fisheye-ish” remains a player description to test, not a verified official term.

**Our target:** streets should invite a line — curb, ledge, rail, plaza — and those surfaces should read from a short distance. Daytime stays sunny. We already have a higher “see the street” camera and a lower close camera in `player.gd`. Do not force a distorted lens unless someone tries it and likes it.

### skate. (Early Access, 16 September 2025) (verified)

Electronic Arts and Full Circle launched *skate.* in Early Access on 16 September 2025, free-to-play, on current and last-generation PlayStation and Xbox consoles and on PC. It is set in San Vansterdam, “where every street and rooftop presents a new opportunity for tricks.” At launch the city has four neighborhoods with “their own unique terrain, atmosphere and skate spots.” Flick-It controls are back, and players can also get off the board and climb to spots above the street (Electronic Arts, “EA and Full Circle Launch skate.”).

Official camera options, from Full Circle’s own “Get Control!” post, include field of view on and off the board, follow strength, framing, camera offset, dynamic side switching, shake intensity, and speed blur (Electronic Arts, “Get Control!”). The studio also said Early Access would keep adding skateable areas over time (Electronic Arts, “Early Access Dev Update”; Hornshaw).

I did not find an official Full Circle art-direction bible for how concrete or ledges should be shaded. Reviewers, writing about Early Access, described a **stylized**, not photo-real, city. Hayden Nelson at MKAU Gaming called it “a stylised, cartoonish look” that is “not cel-shaded or over-the-top,” with “softer, exaggerated” edges, “bold colours,” and “clean lines,” and noted that different ground surfaces make different sounds (Nelson). Callum Marshall at Dualshockers, in an earlier preview, said the four-district map had “ledges, rails, ramps, and hillbombs,” but also that the Early Access build still had “rubbery textures” and other unfinished bumps (Marshall). Those are reviewer impressions of a game that was still in Early Access, not studio specs.

**Our target:** take the readable-street idea, the two-camera habit, and the “sun stays out” mood. Do not copy San Vansterdam, and do not chase Early Access jank (rubbery textures, odd lighting leaks) as if it were style.

### How a skateable surface should read (our target)

From the sources above, plus what Harbor End already started with coral copings:

- A ledge or rail should have a clear lip: a coping, a metal edge, or a painted corner.
- Rideable edges use coral (`#FF3D6B`). Ledge ends use gold (`#FFCC40`). They may glow a little at night. This is already in the v4 art pass.
- The top of a ledge can be a bit shinier (lower roughness) than the vertical face, so it reads as a worn, skateable plane.
- Asphalt stays darker and rougher than sidewalks. Sidewalk slabs show joints. Plaza tile can have a coral-and-gold border (Old Mill Square already does).
- Grass, dirt, and sand should look slow for a board, not just “green.”
- The hint color is a guide, not a substitute. As in Catalyst, the raw shape should still make sense with HarborNet view turned off (Wawro; Webster).

---

## 4. Concrete targets for Godot 4.7

These are **our targets** for the current slice. Hex values marked “current” are rounded from the `Color()` constants already in `town_art.gd`, `world_builder.gd`, `town_builder.gd`, `look_pass.gd`, and `day_night.gd`. Keep coral and gold as they are.

### Palette

Use color in layers. Bases stay quiet. Accents stay loud. See [look_refs/palette_swatches.svg](look_refs/palette_swatches.svg).

| Role | Hex | Notes |
| --- | --- | --- |
| Coral route | `#FF3D6B` | **Keep.** Rails, copings, climbable edges. Do not run through `TownArt.mute`. |
| Gold | `#FFCC40` | **Keep.** Ledge ends, hero trim, some signs. |
| Neon pink | `#FF40BF` | Signs and night glow only, not whole walls. |
| Neon cyan | `#33F2FF` | Laundry, transit, a few signs. |
| Neon lime | `#B2FF33` | Small signs only. Easy to overuse. |
| Light concrete | `#F2F2F7` | Corners, plinths, white “concrete” trim. |
| Dusty concrete | `#DBDBE6` | Second trim, worn panels. |
| Roof | `#CCCFDE` | Quiet, slightly cool. |
| Asphalt tint | `#45454C` | Darker than walls; cracks and faint lane paint do the detail. |
| Road constant (older) | `#38334C` | Still in `town_builder.gd`; prefer the asphalt tint on streets. |
| Sidewalk slab | `#C7C4C7` | Joints should show. |
| Sidewalk (older cool tint) | `#DBD9EB` / `#CCC7DB` | Fine as a slight tint, but don’t let walks go lavender-bright. |
| Grass, current | `#8CD98C` | This is the sitcom-lawn problem. |
| Grass, **target** | `#6B9A6E` | Same hue, less candy. Still healthy, not dead brown. |
| Apartment cream | `#FADB9E` | Local wall tint, after mute. |
| Cafe coral | `#F5856B` | One building’s accent, not a route color. |
| Laundry teal | `#61C7DB` | Same idea. |
| Glass tint | `#4C70AD` | Not neon cyan. |
| Window glow | `#FFCC85` | Warm interior light. |
| Trim / door | `#473873` / `#382E52` | Dark, a little purple, used sparingly. |
| Day sun | `#FFF7E6` | Warm white. |
| Day sky top / horizon | `#4099FF` / `#A6E6FF` | Cheerful blue, not steely. |
| Sunset sun / horizon | `#FF8C99` / `#FF808C` | Fits our coral family. Keep it fun. |
| Moonlight | `#9EADFF` | Low energy only. |
| Night sky, current | `#2E1461` / `#73268C` | A bit purple. See the lighting targets below. |

Rule of thumb: if a wall, a lawn, and a rail are all equally loud, the rail has lost. Mute the first two.

### Materials

Godot roughness is 0 to 1. These ranges are starting points for `StandardMaterial3D` or the `town_surface` shader’s `roughness_mul`, not measurements copied from another game.

| Material | Albedo (base color) | Roughness | Metallic | Notes |
| --- | --- | --- | --- | --- |
| Concrete | `#F2F2F7` to `#DBDBE6`, slight dust | 0.70–0.85 dry | 0 | Keep edge detail and formwork lines so jumps stay readable. |
| Brick (campus, some downtown) | muted red-brown, not candy red; vary the mortar | 0.75–0.90 | 0 | `TownArt.wall_kind` already picks brick for campus. Push it so campus does not look like the same speckled plaster as Cafe Row. |
| Siding (Larkspur houses) | muted house tints, painted wood or fiber | 0.65–0.80 | 0 | Boards or panels should be visible. |
| Asphalt | `#45454C`, darker in potholes | 0.80–0.95 by day; existing night path eases `roughness_mul` toward 0.42 | 0 | Cracks, faint yellow center lines, manholes, oil. |
| Sidewalk | `#C7C4C7` | 0.70–0.85 | 0 | Slab joints every couple of meters. |
| Painted metal (rails, signs, roll-up doors) | coral or gold on rideables; otherwise muted | 0.35–0.55 | 0.0–0.2 | Paint is not bare steel. A little chip and wear is enough. |
| Bare or brushed metal | cool gray | 0.30–0.50 | 0.8–1.0 | Use on raw rails, stair nosings, warehouse ribs. |
| Glass | `#4C70AD`, slightly see-through | 0.08–0.25 | 0 | Day: soft reflection. Night: occupied rooms pick up `#FFCC85` glow (about half the windows already do). |
| Grime / dirt decals | darker, a little brown or olive, never black sludge | 0.60–0.90 | 0 | Corners, base of walls, under ledges. |
| Oil / wet patches | darker than asphalt, slightly brown-green | oil about 0.25–0.40 (glossier); puddles already mix at 0.55 in `look_pass.gd` | 0 | Night can show more puddles. Do not flood the whole street. |
| Friendly tags / posters | coral, gold, cream, or ink | 0.70–0.90 | 0 | Ours, not copied marks. Place them like paper and paint, not random noise. |

`TownArt.wall_kind` already maps styles: houses to siding, campus to brick, industrial to metal, the data hall to concrete, and mixed downtown to brick / plaster / concrete. The next job is to make those types *look* different in color and roughness, not only in mesh trim.

### Lighting and fog

Keep the current clock (sunrise around 6:00, full day by 7:00, sunset centered near 20:48, night after 22:00 in `day_night.gd`). Adjust the *mood*, not the timetable. Times below are **game-clock hours**.

**Day (about 7:00–20:00)**

- Sun color `#FFF7E6`, energy up to about 1.55, as now.
- Sky stays cheerful blue (`#4099FF` top, `#A6E6FF` horizon).
- Keep daytime saturation near 0.98 and contrast near 1.08, so color is grounded and shadows stay crisp.
- Ambient light should stay a little blue on the white trim (the “minty” *Mirror's Edge* idea) without turning the whole town cold (Rizkalla).
- Depth fog still starts far away (140 m) and is gone by 380 m. Do not haze the block you are standing on.
- Height fog can stay very light by day (`fog_height_density` is already 0.004).

**Sunset (peak near 20:48)**

- Sun and horizon already go coral-pink (`#FF8C99`, `#FF808C`). Keep that. It matches our route color and stays fun.
- Do not grade this into a muddy brown or a gloomy red.
- Shadows get longer; shop signs can start to glow a little early.

**Night (after 22:00, and the last-bus hour at 23:45)**

- Moonlight `#9EADFF` at low energy (about 0.15) is fine.
- The current night sky (`#2E1461` / `#73268C`) is quite purple. **Target:** keep a hint of dusk purple at the horizon, but let the street itself be lit by warm windows (`#FFCC85`), shop signs, and lamps, so the town feels open and busy, not like a purple cave.
- Neon already boosts to about 2.8× its day emission, and lamps go to energy 2.2. Keep that pop on *signs and windows*, not on the whole air.
- Wet asphalt (`roughness_mul` toward 0.42) and, on a real graphics card at high quality, screen-space reflections, are the right night trick. Puddles should catch coral and gold, not only white lamps.
- Night height fog may thicken slightly (the code already goes up to about 0.014) but should still let you see down Front St.
- Saturation may rise a little at night so neon sings, as it does now. Contrast should not collapse.

Quality settings already in `day_night.gd` can stay: low for the browser build, medium for contact shadows, high for bounced light, wet-street reflections, and a little volumetric fog. Those high-quality features have not been captured on the bot computer, which has no graphics card (*Harbor End art pass (v4)*).

### Character proportions

I found **no official *Bully* proportion sheet** (no head-to-body ratio from Rockstar). Gerstmann’s “over-the-top caricatures” and Wood’s “stylised and wonky-looking” models, later straightened, are the available clues: stylized people, not photo doubles, and not sitcom-huge heads (Gerstmann; Cole).

**Our targets:**

- College-age height stays near **1.70–1.85 m**. Jules is already 1.8 m at the capsule (`player.gd`). Small natural variation for other people is good.
- Heads are already “scaled down to a real head” in `person.gd`, after an older, larger skull. Keep them only *slightly* larger than a real head, enough to read a face from across the street. Do not go back to big cartoon heads.
- Shoulders and outfits should make a clear silhouette (hoodie and backpack for Jules already help).
- Faceted low-poly parts can stay, as long as clothes, hair, and faces do more of the work. The v4 status note is still right: characters are only a little different, with no new clothes or faces.
- Skin, hair, and outfit colors should be muted the same way walls are, with coral or gold only as a small accent (a lace, a pin, a jacket stripe), not a whole-body glow.

### Top 10 changes, ranked by visual impact per effort

These are **our** build list, scored by how much the town will look better for the work involved. Higher on the list is more bang for the time.

1. **Mute the leftover candy colors, especially the lawn.** Drop grass from `#8CD98C` toward `#6B9A6E`, and keep running walls through `TownArt.mute`, so white trim and coral rails can actually pop. Low effort, immediate change from a sitcom read.
2. **Finish the skate-edge language on every rideable.** Coral copings, gold end caps, a slightly shinier lip, consistent on stairs, plazas, the rail spur, and the seawall. Already started; finishing it is low effort and high clarity.
3. **Add lived-in paper and signs.** Readable shop names, posters, a laundry cork board, bus-stop ads, a cafe chalkboard. Cheap, and it makes the block feel used.
4. **Place wear on purpose, not as random noise.** Cracks, oil, grime, a little rust, friendly tags, puddles at night — already begun in `look_pass.gd`. Aim them at corners, curb cuts, and ledge bases. Never gloomy piles of trash.
5. **Sharpen daytime light.** Keep the cheerful blue sky, give the sun crisp shadows, and let a little blue bounce onto white walls. Thin the nearby haze if the street still looks milky.
6. **Rework night so windows light the sidewalk.** Warm shop and apartment spill, glowing signs, coral rails that read in the dark, wet asphalt. Pull the purple fog back so 23:45 still feels like a fun last-bus night.
7. **Make district materials actually differ.** Brick campus, painted siding in Larkspur, ribbed metal in the Yards, plaster and concrete downtown. The style switch exists; the surfaces still blend together.
8. **Make glass behave.** Soft daytime reflection, occupied-room glow at night, darker empty panes. Medium effort, big help on shop fronts.
9. **A real character pass.** Faces, hair, clothes, and a slightly stylized but grounded proportion. Higher effort; do it once the street already reads, because people are what you look at in close-ups.
10. **Keep and polish the two cameras.** The 62° / 5.5 m street cam and the 74° / 2.4 m low cam are already the right pair. Tune framing while skating so ledges stay readable. Do not add a heavy fisheye unless a test shot earns it.

---

## What could not be verified

- An official Rockstar or Take-Two announcement of *Bully 2*, a new remaster, or a 20th-anniversary console/PC edition, as of 4 December 2026.
- Official confirmation of the Rockstar New England *Bully 2* project described by *Game Informer* and later repeated as “reportedly” in Cole’s feature (Hester; Cole).
- An official Rockstar figure for the size of Bullworth. The “about 5 km²” editorial figure stays unofficial.
- Official *Bully* character proportion sheets, signage rules, or a quantified “wear” guide.
- A primary source I opened in this pass that spells out the exact winter dates of Chapter 3 (fan walkthroughs exist; I did not rely on a page that failed to load).
- Official hex palettes or roughness numbers from *Bully*, *Mirror's Edge*, *Catalyst*, PANLINE, *Skate 3*, or *skate.*
- An official PANLINE art-direction document. The white-city, blue/orange/green-accent description is press reading of screenshots (Wagner; Winiarczyk), not a studio style guide.
- A studio credit that *Ikarus Parkour* was published under the name Viridian Matters. Steam lists Vanja Aleksić.
- “Fisheye” as an official *Skate 3* or *skate.* camera term.
- A formal *Skate 3* art postmortem.
- The SIGGRAPH 2010 *Mirror's Edge* slides and the “Behind the *Mirror's Edge*” PDF, which I did not open in this pass.
- “A strong sun with heavy glow” as a written *Mirror's Edge* rule (it shows in screenshots; I found no source that states it as policy).
- High-quality Godot bounced light and wet-street reflections on this bot computer, which has no graphics card.

---

## Works Cited

*Bully: Scholarship Edition* credits (Windows, 2008). *MobyGames*, www.mobygames.com/game/33002/bully-scholarship-edition/credits/windows/. Source listed as the manual. Accessed 4 Dec. 2026.

Cole, Sean. “‘Bully Was Chaotic from the Day I Started’: Inside the Making of Rockstar’s ‘GTA in Boarding School.’” *GamesRadar+*, 30 Dec. 2025, www.gamesradar.com/games/bully-was-chaotic-from-the-day-i-started-until-the-day-it-shipped-inside-the-making-of-rockstars-gta-in-boarding-school/. Originally published in *Retro Gamer*, no. 277. Accessed 4 Dec. 2026.

Electronic Arts. “EA and Full Circle Launch skate. in Early Access Today.” *EA Newsroom*, 16 Sept. 2025, news.ea.com/press-releases/press-releases-details/2025/EA-and-Full-Circle-Launch-skate--in-Early-Access-Today/default.aspx. Accessed 4 Dec. 2026.

---. “Get Control!” *EA / skate.*, 16 Sept. 2025, www.ea.com/games/skate/skate/news/get-control. Accessed 4 Dec. 2026.

---. “skate. Early Access Dev Update.” *EA / skate.*, 27 Aug. 2025, www.ea.com/games/skate/skate/news/early-access-dev-update. Accessed 4 Dec. 2026.

Gerstmann, Jeff. “Bully Review.” *GameSpot*, 19 Oct. 2006, www.gamespot.com/reviews/bully-review/1900-6160199/. Accessed 4 Dec. 2026.

Gordon, Lewis. “Mirror's Edge: An Oral History.” *designroom*, 13 Jan. 2026, www.designroom.site/mirrors-edge-an-oral-history/. Accessed 4 Dec. 2026.

*Harbor End Art Pass (v4), Status as of Fri Dec 4, 2026 (PT).* Project note, `godot_slice/docs/art_pass_v4_status.md`. Read 4 Dec. 2026.

Hester, Blake. “The Version of Bully 2 You'll Never Get to Play.” *Game Informer*, 7 Jan. 2022, www.gameinformer.com/2022/01/07/the-version-of-bully-2-youll-never-get-to-play. Accessed 4 Dec. 2026.

Hornshaw, Phil. “Skate: Hands-On Report.” *PlayStation Blog*, 27 Aug. 2025, blog.playstation.com/2025/08/27/skate-hands-on-report/. Accessed 4 Dec. 2026.

*Ikarus Parkour*. Steam store page, app 3167280, Vanja Aleksić, store.steampowered.com/app/3167280/Ikarus_Parkour/. Accessed 4 Dec. 2026.

Marnell, Blair. “Former Rockstar VP Talks GTA 6, Explains Why Bully 2 Never Happened.” *GameSpot*, 29 Sept. 2025, www.gamespot.com/articles/former-rockstar-vp-talks-gta-6-explains-why-bully-2-never-happened/1100-6535080/. Accessed 4 Dec. 2026.

Marshall, Callum. “Skate Early Access Review - Even Flow.” *Dualshockers*, 27 Aug. 2025, www.dualshockers.com/skate-early-access-review/. Accessed 4 Dec. 2026.

McInnis, Shaun. “Skate 3 Updated Hands-On.” *GameSpot*, 12 Feb. 2010, www.gamespot.com/articles/skate-3-updated-hands-on/1100-6250799/. Accessed 4 Dec. 2026.

Nelson, Hayden. “skate. (Xbox Series X) – Early Access Review.” *MKAU Gaming*, 21 Sept. 2025, www.mkaugaming.com/all-review-list/skate-xbox-series-x-early-access-review/. Accessed 4 Dec. 2026.

*PANLINE*. Official website, Viridian Matters, panlinegame.com. Accessed 4 Dec. 2026.

*PANLINE*. Steam store page, app 4171660, Viridian Matters, store.steampowered.com/app/4171660/PANLINE/. Accessed 4 Dec. 2026.

Remo, Chris. “The Philosophy of Faith: A Mirror's Edge Interview.” *Game Developer* (formerly *Gamasutra*), 7 Nov. 2008, www.gamedeveloper.com/design/the-philosophy-of-faith-a-mirror-s-edge-interview. Accessed 4 Dec. 2026.

Rizkalla, Peter. “'Mirror's Edge': A Leap of Faith.” *Animation World Network*, 29 Jan. 2009, www.awn.com/vfxworld/mirrors-edge-leap-faith. Accessed 4 Dec. 2026.

Stark, Chelsea. “Rockstar Brings Bully to iOS and Android.” *Polygon*, 8 Dec. 2016, www.polygon.com/2016/12/8/13879904/bully-anniversary-edition-ios-android/. Accessed 4 Dec. 2026.

Take-Two Interactive Software, Inc. “Take-Two Interactive Software, Inc. Reports Results for Fourth Quarter and Fiscal Year 2026.” 21 May 2026, taketwointeractivesoftwareinc.gcs-web.com/news-releases/news-release-details/take-two-interactive-software-inc-reports-results-fourth-2. Accessed 4 Dec. 2026.

Wagner, Justin. “This Indie Dev Is Making a Mirror's Edge-Inspired Freerunning Game, Complete with an In-Game PDA That Looks a Lot Like a PlayStation Portable.” *PC Gamer*, 15 Mar. 2026, www.pcgamer.com/games/action/this-indie-dev-is-making-a-mirrors-edge-inspired-freerunning-game-complete-with-an-in-game-pda-that-looks-a-lot-like-a-playstation-portable/. Accessed 4 Dec. 2026.

Wawro, Alex. “How Battlefield Devs Learned to Build an Open World for Mirror's Edge Catalyst.” *Game Developer*, 9 June 2016, www.gamedeveloper.com/design/how-i-battlefield-i-devs-learned-to-build-an-open-world-for-i-mirror-s-edge-catalyst-i-. Accessed 4 Dec. 2026.

Webster, Andrew. “Designing the Futuristic City of Glass for Mirror’s Edge Catalyst.” *The Verge*, 13 May 2016, www.theverge.com/2016/5/13/11670184/mirrors-edge-catalyst-city-design. Accessed 4 Dec. 2026.

Winiarczyk, Weronika. “PANLINE Is a Mirror's Edge-Inspired Parkour Game With an Open City and PSP-Like PDA.” *G2A News*, 19 Mar. 2026, www.g2a.com/news/game-spotlights/panline-is-a-mirrors-edge-inspired-parkour-game-with-an-open-city-and-psp-like-pda/. Accessed 4 Dec. 2026.
