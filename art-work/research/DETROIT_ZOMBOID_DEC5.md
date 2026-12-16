# Detroit: Become Human and Project Zomboid: research for the core loop (Graphy 2, Sat Dec 5, 2026, PT)

Issac asked: "Research Detroit becoming human and project zomboid." This page is that research, written to feed the current loop: a school-town life game, choices that shape you (Kind–Cold and Rule-keeper–Rebel, −3..+3, **no town HUD**, an end-of-day summary card), and a full-dive sword world. The look target is realistic, "like GTA 4 or better," not toon, running on a **GTX 1660 Ti with 6 GB** at 1080p / 30 fps as the High floor (`godot_slice/docs/design/core_loop.md`, Performance and art; read only).

Art-side notes already on file: `art-work/proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md` and `DAY_SUMMARY_MOCKUP.png`. Earlier Zomboid notes (first-zone, Dec 4) stay in `docs/research/sims_skate3_zomboid.md`. This page is the new pass, aimed at faces, choice UI, rooms, and the day loop.

**How to read it.**
- **[V]** = verified: I opened the source and it says this. The link is next to it.
- **[U]** = I could not confirm it, or the only write-up is unofficial.
- **[O]** = my own reading or a design number. If a number is ours, the line says so.
- Quotes are word for word from the page I read, except Japanese Famitsu lines, which are my translation and are marked as such.
- Links only. No images, maps, UI art, names, or assets from either game are saved in the repo.
- Reference games are inspiration only. We copy no art, maps, names, code or text.

---

## Where we stand (so the takeaways have somewhere to land)

- Characters: MakeHuman / MPFB bodies in `art-work/characters/3d/{jules,mara,theo}.glb`, 55-bone rig, 38 face shapes, 2K face textures with an SSS / redness map, eye bones. No performance capture. Animation is free CMU mocap plus keyframes.
- Meters: stored as `kind_cold` and `rule_rebel` (−3..+3). In town they show through posture, clothes and (in the Dive) avatar glow. Names appear **only on the day-summary screen**. Energy may show a label only when it is below 40, or when a Dive is offered (`core_loop.md`).
- Lighting: `ArtDirection.MOODS` and `day_night.gd`. SDFGI, SSIL, SSR and volumetric fog are **High only** (the 1660 Ti). The box's software Vulkan must never be quoted as the 1660 Ti figure.
- Rooms and town: Cafe Row plus Mill Square shop-window cards, quiet props (`props/quiet/`), hobby and cafe props. A modular facade kit (punch list F4) is not started.
- Open UI questions already on the punch list: a mood diamond over talkable NPCs (item 31) needs a yes, because it adds a visible town UI element.

---

## 1. Detroit: Become Human (Quantic Dream, 2018)

### 1.1 Faces and acting: performance capture, eyes, skin, wrinkles

1. **They record body, face and voice at the same time.** After *Heavy Rain*, body capture was shot separately from face and voice in a booth, and "the performances were disjointed – the eyes wouldn’t look in the right direction." For the 2012 *Kara* demo, and then for later games, they moved to performance capture: "record body, face and voice simultaneously," with "no helmet, no face camera, no backpack and no wires," plus "a system precise enough to track eye movements simultaneously." [V] David Cage, PlayStation Blog, Nov 28 2017: https://blog.playstation.com/archive/2017/11/28/five-years-later-david-cage-revisits-quantic-dreams-detroit-become-human-tech-demo-kara
2. **The capture stage grew, and they added muscle, wrinkle and skin tech around the acting.** On *Kara* they could shoot one actor in a 2 m² area; on *Beyond: Two Souls*, four actors in 9 m²; on *Detroit*, "six actors in sixteen metres square." Cage also lists "a muscle simulation system, a wrinkle simulation, a shot by shot lighting rig to allow for soft and detailed shadows, real time translucency (picture how your ears become red when there is a light behind you)." After *Heavy Rain* they "wanted to improve the rendering of skin and eyes to allow for more subtle lighting and shadow on faces." [V] same PlayStation Blog post.
3. **An official behind-the-scenes video (studio staff, auto-generated captions — wording may be slightly off).** Shooting director Benjamin Diebling: three kinds of shoots; performance capture (the whole actor: voice, face and body) is "a hundred days of filming"; body-only shoots are "around 250 days." Lead facial animation Yann Gaborieau describes a FACS-style "identity card" for each actor: a range of facial expressions is captured, then applied to a puppet and refined ("stretch the lip, re-inflate a cheek"). The same talk says their mocap often arrives **without** eye movement, "so the character has that dead look," and animators have to put the gaze back in. [V, captions] *Detroit: Become Human – Mocap Behind-The-Scenes*, YouTube: https://www.youtube.com/watch?v=HIm9PtAdRVs
4. **Digital Foundry on the shipped face look.** "Detroit makes use of extremely high polygon character models." Eyes use "a bespoke eye shader and movement mapped to the performance capture data," so "in most scenes, the eyes no longer have that dead look you may remember from *Heavy Rain*." Skin uses "a screen-space sub-surface scattering technique." Objects "within a 10 metre radius also receive an additional close-up shadow." [V] John Linneman, *Digital Foundry*, May 24 2018: https://www.digitalfoundry.net/articles/digitalfoundry-2018-detroit-become-human-tech-analysis

**What is reachable for us, cheaply, in Godot 4.7 with MakeHuman characters.** These are our judgements, not Quantic Dream's.

| Detroit piece | Reachable on our pipeline? | 1660 Ti cost (ours) |
|---|---|---|
| Full performance capture (body + face + voice at once, 16 m² stage) | **No.** We have no stage, no marker volume, and no budget for 100 days of shoots. | Not applicable |
| Muscle simulation / wrinkle simulation as they built it | **No**, not as a solver. | Not applicable |
| A FACS-style expression set, refined by an artist | **Yes, we already have this:** 38 blend shapes on Jules, Mara and Theo. Add wrinkle *masks* (normal + albedo) driven by those shapes, not a muscle sim. | Cheap. Extra 2K maps, no extra lights. |
| Eyes that aim, and a custom eye shader | **Partly yes.** Eye bones already exist. Punch list 28 is the look-at and blink work. A simple iris / wet-sclera / catchlight material is in reach; a "bespoke" shader at their level is not required. | Cheap (look-at is CPU). Eye material is a few texture samples. |
| Screen-space subsurface scattering | **Yes, on High.** Godot 4 Forward+ spatial shaders already support subsurface scattering and a `sss_mode_skin` render mode (Godot 4.7 docs: https://docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html). We already author a redness / SSS map. Keep SSS **off on Low and Medium** so the software renderer and weaker laptops stay inside the "medium no more than ~10% slower" rule. | Medium on High only. Full-screen SSS can be spendy; measure it. A cheap wrap / transmission fallback is for Medium. |
| Shot-by-shot close-up lights and a 10 m close-up shadow | **Partly yes.** Extra `SpotLight3D` / `OmniLight3D` on dialogue cameras, and a short-range shadow-quality bump while a close-up is active, then restore town settings. Not their 1536² extra maps. | Cheap to medium, only while a close-up is up. Do not leave the bump on in the open street. |
| "Papery" faces in bright sun | Already flagged (punch list 29). Soft key 35–50° and a thin cool rim. | Cheap |

Honest gap: our faces are still script-built, not actor-scanned. Wrinkle masks and eye-lines will help a close-up more than another 2K albedo pass.

### 1.2 Lighting and colour: by scene, not one global grade

I did **not** find a developer source that publishes a "LUT per character" or a named grade per chapter. What they *did* document is tighter than that, and more useful.

1. **Photometric lights, and exposure set per "Scene Zone" by a director of photography.** Artists had been baking light into albedo and scenes did not match each other, so the team moved lights to real units (directional lights in lux, other lights in lumens, mandatory quadratic attenuation). "Our levels are split into 'Scene Zone' (SZ). Director of Photography provides exposure for each 'SZ'. Fixed values, no transitions. Apply exposure when camera enters a 'SZ'." Exposures are in EV100. Auto-exposure is "not recommended." [V] Guillaume Caurant and Thibault Lambert, "The Lighting Technology of Detroit: Become Human," GDC 2018 slides: https://media.gdcvault.com/gdc2018/presentations/CAURANT_GUILLAUME_The_Lighting_Technology.pdf (talk page: https://gdcvault.com/play/1025274/The-Lighting-Technology-of-Detroit ; YouTube: https://www.youtube.com/watch?v=7dVv6XwkLbM)
2. **Close-up lighting is a movie set, not the room lights.** "Want to lit each camera shot like on a movie set. Scene lighting edited per shot." A set of lights can "replace regular lighting," with its own cluster (11×11×4) and its own effect on GI / IBL. [V] same GDC slides.
3. **Close-up shadows.** "Up to 2 additional shadows at 1536²px each," on artist-flagged objects (for example characters) "inside 10m radius." Their whole shadow system is large (they quote a 276 MB shadow-memory budget). That budget is **theirs**, not a target for us. [V] same slides. Digital Foundry's "10 metre" close-up shadow matches this. [V] Linneman, link above.
4. **The engine is clustered forward**, the same broad family as Godot 4's Forward+ renderer. [V] GDC slides, and Digital Foundry (link above).
5. **Cameras follow real-lens rules.** Cage: "We invested a lot of time in having optics that are physically correct… For Detroit, we worked on making sure to use rules that are commonly accepted by our audience." They added bokeh, lens flares, motion blur, volumetric lights. [V] PlayStation Blog, link above.

**For us:** keep the named town moods (`MOODS`) as the outdoor clock. Add a small set of **dialogue Scene Zones** (cafe table, dorm desk, classroom, Dive Lab, Lampwell close-up) with a fixed EV-style exposure and a key/fill/rim rig that turns on only in that shot. Do not invent Detroit's numbers; our values are proposals in the takeaway list.

### 1.3 The flowchart, and how a choice is shown in the moment

1. **The end-of-sequence flowchart was a deliberate change from "invisible design."** After each sequence (and from the pause menu during a mission) the game "presents you with a flowchart that spells out the route you took." Online, "the game will show percentages for the community’s choices." A later option can depend on an earlier optional act; the chart marks that with "an unlocked padlock." Cage: "I’ve always been, as a designer, for invisible design — things that are totally organic, and you don’t see the interface, you don’t see behind the curtains." After *Heavy Rain* and *Beyond*, testers sometimes did not realise a failure had been *their* result. "Adding this flowchart was a big thing for us, because it was a way to show people, ‘Look, this is your narrative path in the scene, but this is also all the stuff that you missed.’" [V] Samit Sarkar, *Polygon*, May 24 2018 (interview with Cage): https://www.polygon.com/2018/4/23/17268876/detroit-become-human-ps4-gameplay-david-cage/
2. **They accepted a load-cut to make the chart possible.** In a later interview Cage said that in *Heavy Rain*, a player who failed a tail early on thought the miss was scripted. For *Detroit* they wanted people to notice the branches they had spent time building. "It was actually a painful decision, too": they had built seamless loading, "but introducing the flowchart meant we had to put a cut between scenes." He still calls it the right call, because it also leads people to replay. [V] IGN Japan interview with Cage (my paraphrase of the published Japanese; not a word-for-word official English translation): https://jp.ign.com/detroit-become-human/64160/interview/detroit-become-humanheavy-rain
3. **Choices are meant to be real, including rarely seen scenes.** Cage to *Official PlayStation Magazine* UK, quoted by Wccftech: "I tried to put in a choice each time it was possible." And: "It was important for me not to use smoke and mirrors… It had a cost in production to say 'Okay, we're going to produce scenes that maybe 20% of the players will see in their first playthrough, but let's do it.'" [V] Alessio Palumbo, Wccftech, Jul 6 2017 (quoting OPM UK #138): https://web.archive.org/web/20230814184155/https://wccftech.com/cage-choice-every-time-possible-detroit/
4. **In-moment meters that *are* on the record.** Polygon's preview describes keeping a deviant's "stress level in a range from 55-75 percent" during an interrogation — a game-y on-screen meter in that scene. [V] Sarkar, Polygon, link above.

**Software instability and relationship-status popups.** These are on-screen in the shipped game (a brief up/down arrow labelled software instability on Connor; a short relationship label such as a change toward Friend or Hostile). I did **not** find a developer interview, GDC talk or official design post that explains how those widgets were designed, or that gives official thresholds. Fan wikis and Reddit threads discuss them; I am not treating those as sources for numbers. So: the *existence* of a short, in-moment status toast is observable in the released game, but any specific point values or colour rules from unofficial guides are **[U]** and are not used here.

### 1.4 Environmental storytelling and near-future city dressing

Graphic director Christophe Brusseaux, to *Famitsu* (May 26 2018). Translations below are mine from the Japanese page.

- They do not aim at "beauty alone." The studio uses the term **"narrative graphics"**: graphics and costumes should let you feel the story even if you only look at them. Telling the story without words is, he says, tightly tied to how they make games.
- During production they used the slogan **"invisible narrative"**: every little prop and the set itself is given meaning, so a player can learn more about the background story and the character just from the room. His example: an old mansion has a billiard table, but magazines sit on it and dust has gathered — the resident liked the game enough to own a table, then stopped playing; "something in their life had changed."
- The art team sometimes feeds character details back to Cage. One idea they offered for the detective Hank: he listens to music on old records, not a cloud service. Extra-story facts go into a shared **"bible."**

Costume designer Emilie Lago, same interview: android clothes were designed to feel like ordinary clothes, using fashion-designer tools, and were accurate enough that a Tokyo Game Show 2017 booth could dress physical costumes from the same data. [V] Famitsu, May 26 2018: https://www.famitsu.com/news/201805/26157764.html

Cage also says the city of Detroit itself suggested the setting because it "had already an incredible story by itself of history and themes," and that a team travelled there. [V] official "The Art of Detroit" video on PlayStation's channel (auto-generated captions): https://www.youtube.com/watch?v=QVcCNw7Qd_8

**For us:** this is the same rule as `ART_DIRECTION.md` §0A (the dark lives in ordinary things) and as the Name Log, write-up and carved bird. Near-future dressing, if we use any, stays *one step* ahead of a real college town (a slightly too-clean kiosk, a campus ID pad), never a cyberpunk overhaul, and never edgy or purple-cave (`CORE_LOOP_VISUAL_NOTES.md`).

### 1.5 Detroit takeaways for our game

| # | Takeaway | Ties to | Who | 1660 Ti cost | Conflict? |
|---|---|---|---|---|---|
| D1 | **Put a Detroit-style flowchart on the day-summary card, not in the street.** After sleep, show today's path and the locked / missed branches (the ID returned, kept, or sold; who was met; whether Wren* joins the Dive). Community percentages are optional and need a yes (they need a server). Cage added the chart so players would *see* that a miss was theirs. | `DAY_SUMMARY_MOCKUP.png`, `day_summary.gd` (planned), `core_loop.md` "The day summary" | Graphy 2: a flowchart strip for the card. Gamer Grok: data from `meter_log` / `id_choice`. Peyton: the quiet line of copy. | Cheap (2D UI). | **No conflict** with "no town HUD" if it only appears after sleep, on the existing summary. |
| D2 | **Do not put a software-instability meter, a relationship bar, or a Kind–Cold badge in town.** That would break the standing rule (`core_loop.md` Q8; visual notes §1). If we want in-moment feedback, use a **one-line toast that fades in about 2 s** ("Mara noticed you waited.") or no text at all — only posture and wear. **Issac should pick.** | `meters.gd` (planned), `jules.glb` pose layers, visual notes §1.1 | Gamer Grok: toast or none. Graphy 2: a 2-second toast card if yes. | Cheap. | **Yes, if the toast is treated as a HUD.** A 2 s line is a milder version of Detroit's popups. A standing meter is a hard no. |
| D3 | **Close-up lighting kit for talks.** When a dialogue camera starts, swap in a key / fill / rim, a slightly lower exposure, and a short-range shadow bump; restore town lights on exit. This is their "shot like a movie set," scaled down. Proposed starting values (ours, not theirs): key at 35–50°, fill about 30% of the key, a thin cool rim, shadow atlas one step higher only in this shot. | punch list 29; `jules_face.gd`; cafe / dorm / classroom cameras | Gamer Grok: shot rig. Graphy 2: a three-time-of-day close-up sheet to tune it. | Cheap to medium, only in close-ups. | No. |
| D4 | **SSS on High, wrinkle masks on all qualities.** Hook the existing face SSS map through Godot `sss_mode_skin` on High. Author wrinkle normal / albedo masks for brow, crow's feet and nasolabial folds, driven by the 38 shapes. Skip their muscle solver. | `characters/3d/textures/*_face_sss.png`, `characters_3d/README.md` §2 | Graphy 2: masks. Gamer Grok: material flags, High-only SSS. | Masks cheap. SSS medium, High only. Measure VRAM (6 GB cap). | No, if Medium keeps the wrap fallback. |
| D5 | **Eyes first, capture later (or never).** Finish look-at, blinks and a wet-eye material (item 28). That is the cheap fix for the "dead look" both Cage and the facial lead describe. Do not wait on a capture stage. | `jules_face.gd`, eye materials | Gamer Grok + Graphy 2 (curves and textures) | Cheap. | No. |
| D6 | **"Invisible narrative" in every enterable room.** Three story-bearing props per named room, readable without a label (the dusty-billiard-table test). Start with Jules's room, the cafe, the landing, Izack's office, Wren*'s beat if the ID is involved. Put extras in a short "bible" note Peyton can sign off. | `props/quiet/`, `props/hobby/`, punch list 12 and 15, `ART_DIRECTION.md` §0A | Graphy 2: props. Peyton: which facts may be shown. Gamer Grok: placement. | Cheap (draw cost of a few props). | No, as long as a gag prop is never in a heavy-beat frame (§0A). |
| D7 | **Dialogue Scene Zones with a fixed exposure**, in the same spirit as their SZ / EV100 list. Proposed (ours): cafe table, dorm desk, classroom, Dive Lab, Lampwell close-up. No auto-exposure in those shots (they advise against it). | `ArtDirection.MOODS`, new keys beside them | Gamer Grok: zone trigger. Graphy 2: values. | Cheap. | No. |
| D8 | **Make rare branches real.** The ID's "sell" path should change a room or a morning hook, not only a line of text (Cage: no smoke and mirrors; some scenes exist for a smaller share of players). We already have a next-morning hook in `core_loop.md`; give it a visible prop change. | `id_choice`, morning hook, `props/` | Graphy 2: the prop variant. Gamer Grok: the swap. Peyton: the line. | Cheap. | No. |

---

## 2. Project Zomboid (The Indie Stone)

A longer first-zone pass already lives in `docs/research/sims_skate3_zomboid.md` (Dec 4). This section adds the day loop, moodles, isometric readability, and how a small team got scale, and reties the older map/clutter findings to the new core loop. Standing limits from that page still hold: we want the lived-in town, **not** the outbreak, **not** permadeath, and Issac already rejected Zomboid's fast-forward.

### 2.1 A small town that feels dense and lived-in

1. **They chose a designed map so it would feel like a real place.** "Muldraugh (and the surrounding areas as we expand) needs to feel like a real place, not just a collection of buildings sprayed into a world." Invented local brands (Spiffo’s, Pizza Whirled, Zippee Market, Citr-8) and messy ads were meant to "add flavour to the game without the player really noticing." [V] The Indie Stone, "Happy New Year (and map stuff)," Dec 31 2012: https://projectzomboid.com/blog/news/2012/12/happynewyear/
2. **Towns are not interchangeable.** In-game Muldraugh is "in the spirit of its real-world equivalent. Small, rural, lacking in major amenities." If every town felt like the dense demo map, there would be "never any good reason to leave." West Point is smaller, denser, more "self-contained." [V] The Indie Stone, "Welcome to West Point," Jun 12 2013: https://projectzomboid.com/blog/news/2013/06/welcome-to-west-point/
3. **Loot sits where you would look, and rooms tell a story.** Official Build 41 notes highlight "loot in the containers you would expect from real life – and not in a jumble," plus "randomized environmental storytelling elements." Clothing matches the place ("cop zeds in [the] police station, … Chef zeds in restaurant kitchens"). [V] The Indie Stone, "Project Zomboid - Build 41 - Released!," Dec 2021: https://projectzomboid.com/blog/news/2021/12/project-zomboid-build-41-released/
4. **Build 42 doubled down on unique, lived-in places.** The aim was "new and reworked areas, that feel more lived-in, more natural, and more believable as places that existed long before everything went wrong." Standards for the revamp: "An idiosyncratic style for each town; All buildings and houses are now unique; Consistent landscaping between buildings; Unique tiles where necessary." The art department delivered "1,400 new unique buildings, and 20,000 new tiles — which brings the game’s tile total up to 35,000." Build 42 also has "400 procedural basements, and 75 unique ones. Hundreds of posters and wall decorations." [V] The Indie Stone, "42.20: The Big Glow Up," Jul 2026 (Ayrton Orio, Art Director): https://projectzomboid.com/blog/news/2026/07/42-20-the-big-glow-up/ and "Features Overview: Build 42.20": https://projectzomboid.com/blog/features-overview-build-42-20/
5. **Tile reuse is how a small map team reaches that count.** Official mapping tools from The Indie Stone are **TileZed** and **WorldEd** (plus later BuildingEd, distributed separately). They paint the world from a shared tile set. [V] PZwiki, "Mapping tools (official)," describing the studio's own tools page (the wiki itself is secondary; the tools' existence is also stated in later official "Going Forward" notes about mapping tools for modders): https://pzwiki.net/wiki/Mapping_tools_(official)
6. **South Muldraugh was a style test, then they hired.** Orio: the south of Muldraugh was "our proving ground to experiment on a much more detailed style of world building." Player reaction to that style on Unstable "triggered the hiring of the new enlarged team." [V] "The Big Glow Up," link above.

### 2.2 Day / night and the daily routine

1. **Default day length (community wiki, reading the game's sandbox).** PZwiki, last marked for an older 42.20.2 page, says: "As of Build 42.10.0, by default 1 in-game day equals 1 hour 30" (real minutes). I did not find that figure on an official blog post. Treat it as a **wiki reading of the default sandbox value**, not a studio quote. [V as a wiki claim] https://pzwiki.net/wiki/Game_time
2. **Night is meant to mean something visually.** Official B42 lighting: light "bounce[s] off walls and leak[s] through windows, doors and other spaces more realistically," with a pass "made to reflect 1990’s era-bulbs, with streetlights and exterior lighting especially looking better than ever before. Nights are darker, blacker, and more beautiful now." [V] Features Overview: Build 42.20, link above.
3. **Our clock is much shorter.** `day_night.gd` runs 2 game-minutes per real second (about 12 real minutes a day), with a slower golden hour (about 14 minutes if punch list 23 is in). That is **our** timing, chosen so a school day still fits a play session. We should not stretch to 90 real minutes. We *should* keep a readable routine: morning class, afternoon errands, evening Dive, last bus, sleep, summary (`core_loop.md` day structure).

### 2.3 Moodles: state without a full HUD

1. **Moodles began as a homage to The Sims' Moodlets.** In a 2011 interview, Andy "Binky" Hodgetts: "we, er... paid 'homage' to the way The Sims works with it's Moodlets and we were thinking, what sorts of moods would your character be feeling in a zombie apocalypse?" That choice also pushed the game darker. [V] John Walker, *Rock Paper Shotgun*, Jun 1 2011: https://www.rockpapershotgun.com/interview-indie-stone-on-project-zomboid
2. **What a moodle is, in the shipped game.** They are stacked status icons (commonly the top-right) that appear when a need or condition crosses a level (hunger, thirst, tired, panic, pain, and so on), with several severity steps. I did **not** find an official design post that lists every threshold. Community wikis that read the Build 42 files (for example PZwiki and file-based databases) describe four levels on many moodles and give percentages; those numbers are **[U] for our purposes** unless we later dump the files ourselves. The useful design fact, which *is* on the record, is: **icons show up when something is wrong (or unusually good), they stack, and the rest of the time the screen stays clear.**
3. **Build 41 already shipped a "Sims-style cutaway vision system"** for seeing into buildings. [V] Build 41 release notes, link above. That is a readability tool, not a HUD meter.

**Conflict with our "no town HUD" rule.** A permanent stack of icons in the corner *is* a HUD, even if it hides when you are fine. `core_loop.md` already allows an Energy label only below 40, or when a Dive is offered. A Zomboid-style stack for every need would widen that exception. **Issac should pick** how far it goes (see decisions).

### 2.4 Isometric readability (what I can and cannot cite)

I did **not** find a GDC talk or official art post that is *about* isometric readability as a formal lesson. What follows is **[O]**, drawn from how the official map and tools work, not from a quoted theory:

- Furniture and clutter sit on a regular tile, so a room's job is readable from the doorway (a bed and a wardrobe mean a bedroom; a counter and a till mean a shop).
- Shared tiles, unique *arrangement*: 35,000 tiles support 1,400 unique buildings because the kit is reused, not because every mesh is new.
- Cutaway walls (officially "Sims-style") let you read a room from the street without a roof in the way.
- Lighting leaking from windows is part of how a block reads at night (official B42 lighting, [V] above).

We are a third-person 3D game, not isometric. We take the *room-function* and *kit-reuse* lessons, not their camera.

### 2.5 How a tiny team got scale

1. **At announcement, the studio was very small.** The 2011 RPS interview names four people at The Indie Stone (Andy "Binky" Hodgetts, Chris "Lemmy" Simpson, Nick "Nickenstein" Cowen, Marina "Mash" Siu-Chong), plus Will Porter writing and Zach Beever on music. They point to *Minecraft*'s early-access model as the thing that made a long, deep game seem possible without years of upfront funding. [V] Walker, RPS, link above.
2. **They planned to update for years**, and treated community ideas as part of the design, as long as those ideas did not conflict. [V] same interview.
3. **Scale later came from a proven style, then hiring, still on a shared tile kit.** Orio's 2026 account: a more detailed style was tested on south Muldraugh, reception was strong, four new map artists were hired, and the existing towns were rebuilt to "all buildings and houses are now unique" on a 35,000-tile set. [V] "The Big Glow Up."
4. **A technical reason the world feels continuous:** Chris Simpson, 2012, describes map streaming and "a lack of any loading screens when walking around the map." [V] "The Coding of the Living Dead," Oct 2012: https://projectzomboid.com/blog/news/2012/10/the-coding-of-the-living-dead/

**For us:** we will not match 35,000 tiles. We *can* match the method: a small modular kit (the F4 facade kit, plus a room-clutter kit), unique arrangements, invented local brands we already have (Night Owl Diner, Harbor Coin Laundry, SPINS, STORMFRONT), and no loading screen between the block and the rooms Jules can enter.

### 2.6 Project Zomboid takeaways for our game

| # | Takeaway | Ties to | Who | 1660 Ti cost | Conflict? |
|---|---|---|---|---|---|
| Z1 | **Loot and clutter in the place you would look.** Every container Jules can open holds what that container should hold (a washer, a pastry case, a desk drawer, a locker), never a jumble, never a gun closet. Build 41's official wording is the test. | `props/`, `items.json` dorm parts, punch list 12–15, basement kit (13) | Graphy 2: container contents and meshes. Gamer Grok: "open container" hooks. | Cheap if instances are shared. | No, if the tone stays PG and pre-outbreak. |
| Z2 | **No two enterable houses are the same layout.** Use a shared furniture kit, unique arrangement, and "an idiosyncratic style" per district (Cafe Row vs College Hill vs Larkspur), the way B42 did per town. | F4 facade kit, punch list 13 and 35, `harbor_end_town_map.md` | Graphy 2: kit + whitebox. Gamer Grok: instancing and LODs. | Medium if we instance; High if every room is unique mid-poly and always drawn. Hide the outskirts in a Dive (`core_loop.md`). | No. |
| Z3 | **Moodles as a hidden-until-needed tell, not a corner stack.** Closest fit to our rules: when Energy (and later Hunger / Tired, if Phase 1 needs ship) crosses a mid level, a **single** small icon or the already-planned Energy label appears; it goes away when the need is fine. A four-icon stack in the corner is a HUD and needs a yes. | `needs.gd` (Phase 1), Energy label rule in `core_loop.md`, day-summary "awake span" | Gamer Grok: trigger. Graphy 2: 3 severity icons, original art, no Zomboid copies. | Cheap (2D). | **Yes, if icons stay up in town all day.** Aligns if they only appear when a need is mid or worse, matching the Energy-below-40 rule. |
| Z4 | **The day is a routine you can read from the clock and the street**, not from a quest log: classes in session, cafe busy at lunch, last-bus light on, windows glowing after blue hour. Night "means something" (warm bulbs, darker street) without going black or grimdark. | `MOODS`, punch list 1, 5, 22, 23, 32; last-bus beat | Gamer Grok: moods and clock. Graphy 2: interior glow and window cards (partly done). | Cheap. Volumetric fog stays High only. | No. Do not adopt 90-minute days or their blacker nights as a literal grade. |
| Z5 | **Kit reuse is the scale trick.** Start the F4 facade kit as a *tile-like* modular set (sill, frame, awning, sign box, kerb, drainpipe) and dress unique shops from it, rather than modelling each building from scratch. 35,000 tiles is *their* count; our kit can start at a few dozen pieces. | punch list F4, 33, 35; `city/` | Graphy 2: the kit. Gamer Grok: snapping and LODs. | Medium once a street is fully dressed; instance aggressively on 6 GB. | No. |
| Z6 | **Cutaway or pulled-back camera when Jules is indoors**, so a small room stays readable (official B41 "Sims-style cutaway"). We already want a free orbit / photo mode (F2). A walls-down or ceiling-hidden view in the apartment, cafe and basement is the borrow. | F2 camera, punch list 12 and 13 | Gamer Grok: camera and wall hide. Graphy 2: ceiling / wall splits in the kits. | Cheap. | No. |
| Z7 | **Local brands and messy paper do the flavour work** ("without the player really noticing"). We already have Night Owl, Harbor Transit, Hermes Express, the Zeus mural, quest boards. Keep adding flyers, a radio left on, a newspaper box — not more neon. | `posters/`, punch list 11, 37 | Graphy 2: paper. Gamer Grok: placement. | Cheap. | No. |
| Z8 | **Off-screen life, no loading screens, no stalking.** Simpson's streaming idea, plus our standing rule that NPCs never follow Jules. Vignettes keep running if Jules is away (punch list 27). | `campus_crowd.gd`, `npc_roster.gd` | Gamer Grok. Graphy 2: vignette props (27). | Cheap if counts stay modest on Medium. | No. |

---

## 3. Conflicts with our current direction (plain list)

1. **In-town meters and popups vs "no town HUD."** Detroit's software-instability arrow and relationship toast, and Zomboid's moodle stack, are all on-screen status. Our rule is: no meter, badge or moral colour in town; names only on the day summary. **Proposed compromise:** posture, clothes and Dive glow always; a 2-second story line or a single need icon only when a need is mid or worse; a flowchart **only** on the day-summary card.
2. **Mood diamond (punch list 31)** is the same family of decision as (1). Still waiting on a yes.
3. **Tone.** Zomboid is dark by design (Binky, 2011). Our tone is fun, Fable-playful, PG, punching up. We take clutter, kits and routines, not the outbreak, not permadeath, not blacker-than-black nights.
4. **Day length.** Their default is about 90 real minutes (wiki). Ours is about 12–14. Keep ours.
5. **Camera.** We stay third-person in town and on Dive floor 1. Isometric lessons are about room layout, not a camera change.
6. **Fidelity vs the 6 GB cap.** Detroit's close-up shadow budget (they quote 276 MB for shadows alone) and high-poly actor scans are not a High-quality target for the 1660 Ti. SSS and a short-range shadow bump, in close-ups only, are.

---

## 4. Decisions Issac needs to make

1. **Day-summary flowchart.** Add a small branch chart to the existing one-column summary (your path plus missed locks), yes or no? Default recommendation: **yes**, no community percentages in the first slice (percentages need a server and can wait).
2. **In-moment choice feedback in town.** (A) no text, only posture and clothes; (B) a 2-second fade line, no meter; (C) a Detroit-style standing toast or badge. Default recommendation: **B**, and never a meter.
3. **Need icons (moodle-style).** (A) Energy label only below 40, as already planned, nothing else; (B) the same rule extended to later needs (Hungry / Tired), one icon at a time; (C) a corner stack. Default recommendation: **A now, B in Phase 1**, never C.
4. **Mood diamond over talkable NPCs** (punch list 31), yes or no? Separate from (2) and (3). Still open.

---

## 5. Open questions / not found

- No official Quantic Dream post on the software-instability widget or relationship-toast thresholds.
- No official "LUT per character" or named chapter grade list for *Detroit*. Scene Zones + shot lighting are what they documented.
- No official numeric list of Zomboid moodle thresholds (wiki / file dumps exist; I did not treat them as studio figures).
- No official Zomboid blog post quoting the 1 hour 30 default day length (PZwiki only).
- No GDC talk that is specifically "isometric readability."
- Detroit polygon counts, wrinkle-map resolutions and exact EV100 tables were not in the pages I opened.

---

## Works Cited (MLA, accessed 5 Dec. 2026)

Cage, David. "Five Years Later, David Cage Revisits Quantic Dream’s Detroit: Become Human Tech Demo Kara." *PlayStation.Blog*, 28 Nov. 2017, blog.playstation.com/archive/2017/11/28/five-years-later-david-cage-revisits-quantic-dreams-detroit-become-human-tech-demo-kara/.

Caurant, Guillaume, and Thibault Lambert. "The Lighting Technology of Detroit: Become Human." GDC 2018, media.gdcvault.com/gdc2018/presentations/CAURANT_GUILLAUME_The_Lighting_Technology.pdf. Talk listing: gdcvault.com/play/1025274/The-Lighting-Technology-of-Detroit. Video: www.youtube.com/watch?v=7dVv6XwkLbM.

Godot Engine. "Spatial shaders." *Godot 4.7 documentation*, docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html.

Linneman, John. "Detroit: Become Human Is a Different Kind of Tech Showcase." *Digital Foundry*, 24 May 2018, www.digitalfoundry.net/articles/digitalfoundry-2018-detroit-become-human-tech-analysis.

Palumbo, Alessio. "Cage: I Tried To Put In A Choice Each Time It Was Possible; There Won't Be Smoke & Mirrors in Detroit." *Wccftech*, 6 July 2017, web.archive.org/web/20230814184155/https://wccftech.com/cage-choice-every-time-possible-detroit/. Quoting *Official PlayStation Magazine* UK, issue 138.

PZwiki contributors. "Game time." *PZwiki*, pzwiki.net/wiki/Game_time. Page flagged as last updated for 42.20.2.

---. "Mapping tools (official)." *PZwiki*, pzwiki.net/wiki/Mapping_tools_(official). Page flagged as last updated for 41.78.19.

Quantic Dream. *Detroit: Become Human – Mocap Behind-The-Scenes*. YouTube, www.youtube.com/watch?v=HIm9PtAdRVs. Auto-generated captions.

---. "Detroit: Become Human – Art of Detroit." YouTube, www.youtube.com/watch?v=QVcCNw7Qd_8. Auto-generated captions.

Sarkar, Samit. "Detroit: Become Human’s Risky Storytelling Approach Is a New Direction for David Cage." *Polygon*, 24 May 2018, www.polygon.com/2018/4/23/17268876/detroit-become-human-ps4-gameplay-david-cage/.

"『Detroit Become Human』や『HEAVY RAIN 心の軋むとき』のクリエイターがゲームならではの物語の魅力について語る." *IGN Japan*, jp.ign.com/detroit-become-human/64160/interview/detroit-become-humanheavy-rain.

"『Detroit』インタビュー リアルなだけのグラフィックは無意味!? 小物ひとつに意味を込めるアートチーム【Quantic Dream特集その3】." *Famitsu*, 26 May 2018, www.famitsu.com/news/201805/26157764.html. Japanese; English lines in this doc are Graphy 2's translation.

The Indie Stone. "42.20: The Big Glow Up." *Project Zomboid*, July 2026, projectzomboid.com/blog/news/2026/07/42-20-the-big-glow-up/.

---. "Features Overview: Build 42.20." *Project Zomboid*, 2026, projectzomboid.com/blog/features-overview-build-42-20/.

---. "Happy New Year (and map stuff)." *Project Zomboid*, 31 Dec. 2012, projectzomboid.com/blog/news/2012/12/happynewyear/.

---. "Project Zomboid - Build 41 - Released!" *Project Zomboid*, Dec. 2021, projectzomboid.com/blog/news/2021/12/project-zomboid-build-41-released/.

---. "Welcome to West Point." *Project Zomboid*, 12 June 2013, projectzomboid.com/blog/news/2013/06/welcome-to-west-point/.

Simpson, Chris. "The Coding of the Living Dead." *Project Zomboid*, Oct. 2012, projectzomboid.com/blog/news/2012/10/the-coding-of-the-living-dead/.

Walker, John. "Interview: Indie Stone On Project Zomboid." *Rock Paper Shotgun*, 1 June 2011, www.rockpapershotgun.com/interview-indie-stone-on-project-zomboid.

Also used, not quoted at length: `docs/research/sims_skate3_zomboid.md` (Dec 4 pass); `art-work/proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md`; `godot_slice/docs/design/core_loop.md` (read only).
