# Academy town, backroom talks, seeded origins: 007 First Light + The Godfather (2006) + SWTOR / Dragon Age: Origins, translated for Harbor End (Godot 4.7 Forward+)

**Graphy 2, Thu Dec 10 2026 (PT).** Asked by Issac (Dec 10): "007 firstlight, but its an academy story in a town where that stuff happens outside the town on the news and in the city or in the arcade. The godfather video game for interactions and cutscenes. Swtor for the origins with some dragon age origins sorta seeds. Go for it you can write them in." Standing rules: Godot 4.7.2 Forward+, GTX 1660 Ti 6 GB, realistic PBR with Fable-style charm, **no toon shading, no outlines**, **PG**, original/CC0 only, nothing in `godot_slice`, no pushes.

**Builds on (cited, not repeated):** `SINGLE_LANDSCAPE_DISTRICTS_DEC9.md` (six districts, lamp colours), `PA_SEATTLE_TOWN_MICROPATHS_DEC10.md` (Marquee Alley), `SLY_HIGH_ON_LIFE_DEC9.md` (warm where you act / cool where you don't; route gold `#FFCC40`, coral `#FF3D6B`), `docs/lore/lore_and_tone_bible.md` §4.2 Spirewater (the city), §4.5 factions (Hum Club, Crown Row Optimizers, The Long Table, Grievance Copies), Pixel Arcade.

**Tags:** **[V]** verified from a named source I read today. **[R]** reputable press / community wiki, not the studio. **[U]** unverified or not found. **[O]** my own recommendation or derivation.

---

## 0. The short version
1. **007 First Light is an origin story built on a training cohort, and the stakes are "out there".** IOI's young Bond is 26, recruited to MI6's soon-to-be-rebooted 00 programme, and the first act is a training camp + flat-share with fellow recruits Cressida Bright and Lennox Monroe under mentor John Greenway [V GameSpot; V Polygon]. That is our shape: **Harbor State is the academy, Harbor End is the flat-share**, and the spy-sized world only arrives **through screens (HARBOR NEWS 7), the Spirewater skyline on the horizon, and the Pixel Arcade** (our TacSim-style training game, *Dead Drop: Daybreak*) [O].
2. **The Godfather (2006) did its talking by walking in, not by cutting away.** "There are no cutscenes or load times when I walk into a business"; you find the owner (a hand icon over his head), lean on a weakness, and the racket "out back" opens up [V IGN hands-on]. Respect changes how the street talks to you [V IGN review]. We keep the **walk-in backroom + respect + territory tells**, swap extortion for **favours, persuasion and reputation** (PG) [O].
3. **The look of a Godfather talk is Gordon Willis: one soft top light, no front fill, eyes allowed to fall into shadow, amber all the way down** [V IndieWire; V Golden Ratio Studios; R StillsLab]. In Godot that is one shadowed warm SpotLight3D straight down from the practical lamp, a weak cool fill from the window, and deep blacks [O].
4. **Origins = different first hours, same town.** SWTOR's eight origin stories pick a starting world (Tython, Ord Mantell, Korriban, Hutta) before you converge on the capital [R SWTOR wiki]. Dragon Age: Origins' six origins each give "a unique series of locations, characters and events", several hours long, that shape "how they perceive the world and how the world perceives them" [V BioWare via IGN]. Ours: **3 origins, 3 starting districts, 1 shared Main St**, each with a lighting mood, a trunk trim, a clothing accent and a callback in every district [O].
5. **Built and verified today:** 4 original PBR props, an animated news/arcade screen shader, `origin_seeds.json`, a reusable cutscene rig with 4 presets, and a backroom nook off Marquee Alley, in Godot 4.7.2 Forward+ with 0 errors / 0 warnings (section 6).

---

## 1. 007 First Light (IO Interactive, 2026): what it is, what we take
**Facts**
- Released **27 May 2026** on PS5, Xbox Series X|S, PC and Switch 2 [V GameSpot game hub]. Game director Hakan Abrak; narrative & cinematics director Martin Emborg [V VGC credits].
- Bond is **26, still in the military, recruited to MI6's soon-to-be-rebooted 00 programme**, making enemies of fellow recruits and his supervisor **John Greenway** (Lennie James) [V GameSpot].
- After a cold open in Iceland, the tutorial is an **'80s training montage on a private island off Malta repurposed as an MI6 training camp**: boxing, driving, parkour, the range, push-ups in the rain, cut "in a blink" [V Polygon, Abrak / Vogt / Krogh interview].
- The trainees then **share a flat in London**; the training cohort was built so you *feel* the later losses ("you need to feel you've been through hell") [V Polygon].
- Post-launch updates added **TacSim** challenge content (a "roguelite tacsim challenge mode", new TacSim missions) [V Rock Paper Shotgun, 10 Dec 2026; R Eurogamer headline].
- Reviewers single out "imaginatively conceived, stunningly presented" locations and a balance of humour and seriousness [V Eurogamer; V VGC].
- Not found: any IOI art-direction talk on First Light's lighting or palette [U]. So we borrow **structure and staging**, not a specific look.

**Translation to Harbor End (rules)** [O]
- **R1 The world arrives on a screen.** Every big beat (a Spirewater blackout, a port "incident", a Crown Row launch) first appears on a **HARBOR NEWS 7** TV: café flank, backroom sideboard, dorm lobby, a Flats shed bench. One screen per district at most, so it stays an event, not wallpaper. Screens use `news_screen.gdshader` mode 0: static frame + scrolling ticker + blinking LIVE bug; the café TV faces Marquee Alley so you catch it in passing.
- **R2 The city is a silhouette, not a place (yet).** Spirewater is a skyline with one spire on the TV graphic and (next pass) on the horizon card. No Spirewater geometry in the playable valley; stakes stay outside town.
- **R3 The arcade is the training camp.** *Dead Drop: Daybreak* (our original title, no IOI marks) is our TacSim: top-down floor plans, guard cones, a gold dotted route. It reuses our route gold `#FFCC40` and coral `#FF3D6B`, so "training" and "real town routes" share a visual language. The cabinet is the montage machine: cut between cabinet, booth, alley, dorm in quick 1–2 s shots for the tutorial (a Polygon-style montage).
- **R4 A cohort, not a lone hero.** Two-shots and OTS framing are the default in every talk (rig presets below), so friends share the frame the way First Light's trainees do.
- **R5 Grounded first, spectacle second.** Town scenes are lit by practicals only (lamps, screens, windows). The only "spectacle" glows are screen emissives. That matches our 80 % grounded / 20 % weird rule from the High on Life study.

## 2. The Godfather (EA, 2006): interactions, cutscenes and the Willis look
**Facts**
- **Walk-in interactions:** "there are no cutscenes or loadtimes when I walk into a business. You just walk in"; the owner is marked with a black hand over his head; you "extort" or "persuade" by finding each owner's weakness; the racket is "out back" [V IGN hands-on, Feb 2006].
- **Respect and ranks:** Outsider, then Associate, Soldier, Capo and Underboss. Passers-by first mock you, then thank you as you take over [V IGN hands-on; V IGN 360 review]. The 360 version added more passers-by gossiping about your exploits [V Eurogamer].
- **Structure:** a Mob Face character creator (EA's Game Face tool) [V IGN review]. An opening that sets your motive (your father's death), then the wedding-day favour that brings you in. Five districts (Little Italy, New Jersey, Hell's Kitchen, Brooklyn, Midtown). A map of which businesses each family owns. Film scenes recreated with the original actors' voices [V GameSpot review; V Eurogamer; V IGN hands-on].
- **Content warning for us:** the game is violent (executions, beatings) [V GameSpot]. **Not used.** We take only the walk-in staging, respect and territory readability.
- **Film look:** Gordon Willis lit interiors with **a single soft top light, no fill in the eyes**. It was nicknamed "coffin box lighting". He underexposed on purpose and gave the film an amber cast. Each location had its own palette (New York brown and black, Hollywood brighter, Sicily warm) [V IndieWire, 50th-anniversary roundtable; V Golden Ratio Studios; R StillsLab]. The film opens with a **slow reverse zoom** out of darkness [V IndieWire].

**Translation: PG backroom rules for Harbor End** [O]
| Rule | Godot 4.7 implementation |
|---|---|
| **Walk in, no load.** The backroom is a real room off a real alley. The cutscene happens where you stand. | `BackroomNook` (x 46..54.5, z 139..147.5) off Marquee Alley. `GodfatherCutsceneRig.play_shot()` takes over the camera without moving the player. |
| **One warm practical top light.** Faces read from above. The "asker" may lose their eyes to shadow (intrigue, not menace). | `BoothKeyTop`: SpotLight3D straight down from the banker's pendant, `#FFB25E`, 52° cone, 3.4 m range, **shadowed**. Shade spill: an unshadowed 0.35 OmniLight. |
| **Cool exterior fill, weak and striped.** | `CoolWindowFill`: `#8FB0FF` spot from the alley, through a 16-slat venetian blind (35° slats), so you get blue stripes on shoulders and the table. The rig adds a small unshadowed cool fill on `exterior_dir`. |
| **No front fill, deep blacks.** | No ambient boost in the nook. Sodium-night mood. Dark plaster upper walls `#4A4136`, walnut wainscot. |
| **Framing: OTS A/B, two-shot from the open side, doorway reveal with a slow push.** | Rig presets `over_shoulder_a/b` (38° FOV, shoulder on the open side), `table_two_shot` (40°, side-on, distance = 1.25 × speaker gap, at least 2.1 m), `doorway_reveal` (50° → 42° over a 4 s push-in, Willis's slow zoom). |
| **Handheld breath, never shaky.** | About 0.25° yaw, 0.2° pitch and 4 mm drift, from two slow sines per axis. `sway_amount` 0..2. |
| **Respect = how the street reacts** (PG: reputation from favours, honesty and helping). | Data hook only: an NPC line set and lamp/sign states per reputation tier (for Codet / writers). |
| **Territory tells** (the ownership map, made diegetic). | One visual tell per faction on doors, windows and screens: **Hum Club**: hand-written honest labels and receipts taped in windows, teal tape. **Crown Row Optimizers**: identical white dashboard screens, cold 6500 K strips. **The Long Table**: warm string lights and mismatched chairs at the door. **Grievance Copies**: photocopied flyers layered over each other, curling. (Props are next-pass; colours are fixed now.) |

## 3. SWTOR + Dragon Age: Origins: seeded origins
**Facts**
- SWTOR has **8 origin stories** (formerly "classes"), chosen at character creation and unchangeable; they set your faction and story; each has its own arcs and companions up to level 50 [R SWTOR wiki, "Origin story"].
- **Starter planets:** Jedi on Tython, Troopers and Smugglers on Ord Mantell, Sith on Korriban, Bounty Hunters and Imperial Agents on Hutta. After the prelude everyone goes through a station and a flashpoint to the faction capital (Coruscant or Dromund Kaas) [R SWTOR wiki, "Story progression"].
- Each class story "started from a single core idea" (for example, the Knight faces the dark side alone; the Consular faces threats that can't simply be seen and fought) [R Massively Overpowered, citing StarWars.com].
- Dragon Age: Origins has **six origin stories** (Dalish Elf, City Elf, Dwarf Commoner, Dwarf Noble, Mage, Human Noble). Each "starts the player off with a unique series of locations, characters and events", has "several hours of unique game play", and made DA:O "the first BioWare game to offer … multiple beginnings". The origin shapes "how they perceive the world and how the world perceives them" and changes dialogue, story elements and plot branches [V BioWare press release via IGN, 12 Feb 2009; V Kotaku].

**Translation** [O]
- **One core idea per origin** (SWTOR). **A different first hour in a different place, with characters who recur** (DA:O). **Everyone converges on Main St / the Pixel Arcade** (the "capital").
- Each origin is **visual first**: its own starting district, opening room, lighting mood, camera opener, clothing accent colour, trunk trim, and **one callback in each of the six districts** (an object that "remembers" you; this ties to the lore bible's "the town remembers").

## 4. Harbor End visual rules (do / don't)
- **Do:** screens are the only "news" light in a scene, kept to a 1.6–1.8 emission energy so they glow without washing faces. **Don't:** fill a room with screens (that's a Crown Row tell, only for them).
- **Do:** every conversation has one warm practical in frame or just above it (pendant, desk lamp, shop light). **Don't:** light faces with an un-motivated front fill.
- **Do:** keep cool fill at roughly 15–25 % of the key's on-face brightness, from a window or door. **Don't:** use purple fill (Peyton asked to pull purple back; violet stays on Aethermoor).
- **Do:** let a faction's territory read from **20 m** through one repeated tell (above). **Don't:** use gang signs, weapons or threats (PG).
- **Do:** origin accents are small, about 5 % of the costume: patch, lanyard, drawstrings. **Don't:** recolour whole outfits.
- **Do:** show the city only as a silhouette (TV graphic, horizon). **Don't:** model Spirewater streets in the valley.

## 5. The three seeded origins (data: `world_kit/districts/origin_seeds.json`)
| | **Harbor Flats Local** | **Campus Hill Scholar** | **Arcade Backroom Runner** |
|---|---|---|---|
| Core idea | working kid who knows machines and gets an outside offer | sheltered institution, a test, watched by authority | street-smart runner who owes the arcade a favour |
| Seeds | DA:O Dwarf Commoner + SWTOR Trooper | DA:O Mage + SWTOR Consular | DA:O City Elf + SWTOR Smuggler / Imperial Agent + Godfather walk-in ask |
| Starting district | `industrial_flats` | `campus_hill` | `main_st` |
| Spawn (x, y, z) / yaw | (-14.0, -2.37, -431.0) / 89° (faces the water tower) | (708.0, 42.67, 85.0) / 65° (faces the bell tower) | (52.6, 0.05, 145.4) / -141° (faces the booth) |
| Opening room | family repair shed (utility shed at -22, -432) | dorm lawn and lobby (dorm block at 708, 67) | BackroomNook off Marquee Alley |
| Mood | PNW_OVERCAST 07:10, mercury `#D9F2E6` work light, sage grade | GOLDEN_HOUR 18:40, warm-white lanterns `#FFD9A8` | SODIUM_NIGHT 23:05, amber pendant `#FFB25E` vs cool blind fill `#8FB0FF` |
| Camera opener | `doorway_reveal` through the roll door | `table_two_shot` over the trunk, bell tower in the gap | `doorway_reveal`, then OTS A/B on the ask, two-shot on the handshake |
| Accent / emblem | rust `#C8642D` + navy, tide wave + anchor | gold `#D6AC48` + crimson, laurel + open book | teal `#40E6C8` + coral, pixel bolt + joystick |
| Trunk | `origin_locker_trunk` variant 0 at (-18.5, -429) | variant 1 at (708, 82) | variant 2 in the nook (46.65, 146.2) |
| Callbacks (6 districts each) | water-tower stencil · café ticker line · footbridge padlock · heron-blind knot · cairn charm · campus maintenance door | banner laurel · wetland sample station · ridge survey disc · Flats overdue textbook · gully field stake · your initials on the Dead Drop board | alley chalk bolt · gully desire-path sticker · Flats crate stencil · boardwalk token (a dead drop) · campus flyer · marquee seen from the ridge |

All spawns are checked against `WKDistrictMap` (they match their starting district) and against the heightmap (dy 0.00, nook +0.05 floor). Every origin's callbacks cover all 6 districts.

## 6. What is built (World Graphics Kit, `res://world_kit/`)
- **Props** (Blender 5.3, `tools/props_build.py`; original; origin bottom-centre, front +Z, scale 1.0; convex `-convcolonly` colliders):
  - `tv_news_monitor` (74 tris);
  - `arcade_cabinet_spy` (246);
  - `backroom_booth_lamp` (1,008; `light_anchor` [0, 1.38, 0]; seats at ±1.0 m);
  - `origin_locker_trunk` (228; 3 trims through `uv1_offset`).
- **Textures** (ours, PIL; `tools/gen_academy_textures.py`): news frame and ticker, arcade attract screen, marquee and side art, the origin-trims atlas, tufted leather and walnut (+ normal maps).
- **Shader** `shaders/news_screen.gdshader`: news ticker / LIVE blink (mode 0) or CRT attract sweep (mode 1); 2 texture taps, no loops.
- **Scripts:**
  - `scripts/academy_setpiece.gd` (`WKAcademySetpiece`: `dress_screens`, `set_origin_variant`, `add_booth_light`);
  - `scripts/godfather_cutscene_rig.gd` (`WKGodfatherCutsceneRig.play_shot(preset, a, b)`);
  - `tools/origin_seeds_build.py`.
- **Scene:** the `AcademySetpiece` node in `harbor_valley_world.tscn`. The root toggle `use_academy_kit` (default on; off gives the exact Dec 10 town kit).

## 7. Gaps and next
1. Spirewater is not on the horizon yet. It needs a skyline card or a low-poly ring (see the kit's gap #2, "no backdrop").
2. Faction territory-tell props (labels, dashboards, string lights, flyers) are specified here but not modelled yet.
3. The callbacks are coordinates and descriptions. The small decals and props for each one are not made yet (about 18 items).
4. The backroom is a stand-in room. When world_build places a real Pixel Arcade interior, move the nook contents there (they are plain props with a rig).
5. Respect tiers and NPC reactions are a design hook for Codet and the writers, not code.
6. No real-GPU timing, as with the rest of the kit (lavapipe only).

---

## Works Cited
"007 First Light Review – Youth in Revolt." *GameSpot*, 26 May 2026, www.gamespot.com/reviews/007-first-light-review-youth-in-revolt/.

"007 First Light Review: IO Nails the James Bond Fantasy with a Globetrotting Epic." *Video Games Chronicle*, 26 May 2026, www.videogameschronicle.com/review/007-first-light-review/.

"BioWare Reveals All Six Dragon Age Origin Stories." *IGN*, 12 Feb. 2009, www.ign.com/articles/2009/02/12/bioware-reveals-all-six-dragon-age-origin-stories.

"BioWare Reveals Six Beginnings for Dragon Age: Origins." *Kotaku*, 12 Feb. 2009, kotaku.com/bioware-reveals-six-beginnings-for-dragon-age-origins-5152401.

"The Godfather Cinematography: Gordon Willis and the Case for Burying the Eyes." *StillsLab*, 4 Aug. 2026, stillslab.com/news/the-godfather-cinematography-gordon-willis-and-the-case-for-burying-the-eyes.

"The Godfather Hands-On." *IGN*, 22 Feb. 2006, www.ign.com/articles/2006/02/22/the-godfather-hands-on.

"The Godfather Lighting: How Gordon Willis Lit Brando from Above." *Golden Ratio Studios*, 24 Nov. 2026, goldenratio-studios.com/godfather-lighting-gordon-willis.

"The Godfather Review." *GameSpot*, 20 Mar. 2006, www.gamespot.com/reviews/the-godfather-review/1900-6146252/.

"'The Godfather' 50th Anniversary: Why Gordon Willis Changed Cinematography Forever." *IndieWire*, 14 Apr. 2022, www.indiewire.com/2022/04/godfather-50th-anniversary-cinematography-1234712372/.

"The Godfather Xbox 360 Version Review." *IGN*, 15 Sept. 2006, www.ign.com/articles/the-godfather-review.

Lane, Rick. "007 First Light Review - A Narrative Tour-de-Force, though One Lacking the Replayability of Hitman's Fathomless Sandboxes." *Eurogamer*, 26 May 2026, www.eurogamer.net/007-first-light-review.

Lefebvre, Eliot. "How Star Wars: The Old Republic's Class Stories Were Made." *Massively Overpowered*, 16 Feb. 2016, massivelyop.com/2016/02/16/how-star-wars-the-old-republics-class-stories-were-made/.

Notis, Ari. "007 First Light's Brilliant Tutorial Would've Been Impossible to Make '5, 10 Years Ago'." *Polygon*, 28 Nov. 2026, www.polygon.com/007-first-lights-tutorial-interview-io-interactive/.

"Origin Story." *Star Wars: The Old Republic Wiki*, Fandom, swtor.fandom.com/wiki/Origin_story. Accessed 10 Dec. 2026.

Reed, Kristan. "The Godfather Review." *Eurogamer*, 6 Oct. 2006, www.eurogamer.net/r-godfather-x360.

"Story Progression." *Star Wars: The Old Republic Wiki*, Fandom, swtor.fandom.com/wiki/Story_progression. Accessed 10 Dec. 2026.

Warren, Mark. "You Only Live Once in 007 First Light's Free New DLC, Cos It Adds Campaign Permadeath alongside a Roguelite Challenge Mode and Weakness-Detecting Techno Goggles." *Rock Paper Shotgun*, 10 Dec. 2026, www.rockpapershotgun.com/you-only-live-once-in-007-first-lights-free-new-dlc-cos-it-adds-campaign-permadeath-alongside-a-roguelite-challenge-mode-and-weakness-detecting-techno-goggles.
