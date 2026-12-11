# Harbor End block: what sounds are missing (ranked)

By MELON DIABLO, Dec 4, 2026. This covers the Harbor End block: the laundromat building with Jules's apartment upstairs, Mara's cafe, and the last-bus stop.
Nobody on the team can listen to audio, so I checked every file with loudness meters and pictures of the sound (spectrograms), and went through the file list.

**Tone rule (from Issac):** fun comes first. Playful, a bit ridiculous, Fable-style, with nods to knights, Greek gods, adventure and sci-fi. No dark "hacker noir" mood. So I ranked sounds partly by how much they make the block feel fun.

## Status update (Dec 5, about 4:40 AM PT): remaining first-playable brief sounds

Made the leftover cues from `docs/research/first_playable_gameplay_brief.md`. Playful Fable tone; darkness guide followed (no choirs, no horror stingers, no drones). The dean's thunder is a rumbly gag with a little triangle wink, not a scare. The soda "ahh" is instrumental shimmer only.

| What | Status | Where |
|---|---|---|
| Cardboard boxes | **Done**. Pickup (2), set down (2), slide, tape rip, stack topple, a box collapsing in a silly way. | `sfx/boxes/` |
| The Hearing | **Done**. Comedic thunderclap, toupee lift (whoosh, flap, wig flutter), and the radiator-clank punchline. | `sfx/hearing/` |
| Hologram evidence cards | **Done**. Appear, flip, slide, and a slam-down "objection!" sting. | `sfx/evidence/` |
| Trivia dings | **Done**. Correct, wrong-but-funny, streak, and a playful buzzer-in. | `sfx/trivia/` |
| Gus's voyage moment | **Done**. Short heroic seafaring sting (brass and recorder, waves, a seagull, then a pothole bump). Instrumental only. | `sfx/voyage/gus_voyage_sting.ogg` |
| Soda offering to the gods | **Done**. Can crack, fizz, crack-and-fizz, a holy instrumental shimmer (no choir, no voices), and a tiny thunder of approval. | `sfx/soda/` |
| Theo's Excalibur sofa | **Done**. Sword-from-stone shing, heroic fanfare, couch-spring boing, cushion poof. | `sfx/excalibur/` |
| Listen-through | **Done**. About 45 s, all of the above, at -16 LUFS. | `previews/brief_sfx_preview.mp3` |

Still not made from the brief: picking up the baguette. Voice *performances* for the Hearing, Gus's voyage speech, and the couch-push "HNNNG" are still waiting (the sound effects for those moments are done). Apartment radio stations are still not made; when they are, they stay instrumental.

## Status update (Dec 5, early morning): day and night walking-around music

Made after reading `research/persona3_music_research.md`. Takeaways used: write music you can leave on, give the game a catchy hook, and let night be its own cue (not just a darker copy of day). Both themes share the same "Tide Clock" tune in G major, so the switch still feels like one town. Playful Fable-tavern mood; no choirs, horror stings or drones.

| What | Status | Where |
|---|---|---|
| Daytime campus and town theme | **Done** (made from scratch). Bright, bouncy, G major, 108 BPM, 32-bar loop (~71 s). Lute, recorder, light hand-drum. | `music/harbor_day_theme.ogg` |
| Nighttime campus and town theme | **Done**. The same hook, slower and sparser: G major, 81 BPM, 24 bars (also ~71 s). Soft keys, gentle bass, a few starry chimes. Cozy and safe, not grim. | `music/harbor_night_theme.ogg` |
| Sunset sting (optional) | **Done**. The hook's first climb, then a warm G chord that hands day off to night (~6.6 s). | `music/harbor_sunset_sting.ogg` |
| Listen-through | **Done**. About 60 s: day, the sting, then night, at -16 LUFS. | `previews/day_night_preview.mp3` |

The older short block jaunt (`music/harbor_end_jaunt.ogg`) can stay as a fun extra or a title sting. These two new themes are the ones meant to play while you walk around. Night *street ambience* (gap 9) is still a separate, not-yet-made background bed (wind, neon, a cat) — the night *theme* is the music, not that bed.

## Status update (Dec 5): voices and crowd chatter

| # | What | Status | Where |
|---|---|---|---|
| 11 | Voices | **Done in a first pass**, in two flavors: Sims-style babble (speak lines + 5 mood barks) for Jules, Mara, Prof. Izack Thorne, Gus, Theo, the dean, plus Tanner, Pip and 4 townsfolk; and 18 spoken sample lines (3 each for the six main people) from the free Kokoro TTS model. Real acted voices and sung radio songs still wait on Issac's OK for Suno or ElevenLabs. | `voice/babble/`, `voice/spoken_samples/` |
| 9 (part) | Night street crowd | **Crowd bed done** (passersby, distant laughter). Street sounds (cars, crickets, distant music) are still not made. | `ambience/amb_crowd_night_street.ogg` |
| new | Campus quad crowd, and a murmur layer for the cafe | **Done** | `ambience/amb_crowd_campus_day.ogg`, `ambience/amb_crowd_cafe_murmur.ogg` |
| new | Listen-through | **Done**, 79 s, -16 LUFS | `previews/voices_preview.mp3` |

Still missing for voices: the couch-push "HNNNG", the dean's thunderclap voice moment, Gus's voyage speech, and any sung or radio voice.

**Update, Dec 5 afternoon (voices v5):** the voice gap is closed with real spoken English: 479 lines (main cast plus about 35 townsfolk), campus chatter snippets and new crowd beds, all in `voice/` and `ambience/`; see README "Voices v5". Preview: `previews/voices_preview_v5.mp3`. Still open: Issac's ear check on casting and delivery, the couch-push "HNNNG" as a spoken grunt, any sung or radio voice, and new lines as the scripts change (edit `voice/lines.csv`, run `bash tools/rebuild_voices.sh`).

**Update, later Dec 5:** Issac heard `previews/voices_preview.mp3` and said the formant babble sounded like a robot (the crowd was fine). The character babble in `voice/babble/` was rebuilt from sliced Kokoro speech so it mumbles like a person. The old synth set is in `voice/babble_synth_v1/`. New listen-through: `previews/voices_preview_v2.mp3`.


## Status update (Dec 4, evening): what's done now

Rules followed: playful first ("Fable tavern" by day, light and playful for the computer), and Issac's darkness guide (no horror stings, no Latin choirs, no scary drones; silence and room tone for heavy moments).

| # | What | Status | Where |
|---|---|---|---|
| 1 | Playful block theme | Done | `music/harbor_end_jaunt.ogg` |
| 2 | Last-bus stop sounds | Done | `sfx/bus/` |
| 3 | Laundromat inside | Done | `ambience/amb_laundromat_interior.ogg` |
| 4 | Mara's cafe inside | **Done** (made from scratch) | `ambience/amb_cafe_interior.ogg` |
| 5 | Footsteps | **Done**: 6 surfaces, 5 versions each (sidewalk, wood floor, carpet, tile, wood stairs, metal stairs). Skateboard not done. | `sfx/footsteps/` |
| 6 | Doors | **Done**: apartment (2 open, 2 close, creaky, knock), cafe with bell (2 open, 2 close, plus a toy-trumpet "ta-da" joke bell), laundromat glass door (open, close). Bus doors were done earlier. | `sfx/doors/` |
| 7 | Things you can open or use (fridge, SNAX machine, TV...) | Not yet | |
| 8 | Apartment radio stations | Not yet | |
| 9 | Night street on the block | Not yet | |
| 10 | Couch push | Partly: 3 creaks plus a mock-heroic "HERCULES' 13th LABOR" brass sting (brass, not a choir). The "HNNNG" voice would need a voice tool. | `sfx/moving_day/` |
| 11 | Voices | **Done (first pass, Dec 5)**, see the Dec 5 voices update above | `voice/` |
| new | **Gesture wheel** (from Peyton's brief) | **Done**: Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute, Dramatic Bow, Shrug, plus the wheel's open/close/tick/select and two NPC reactions (delighted, meh). Bonus: "Fart: Disqualified" (Mara's joke line in the brief). | `sfx/gestures/` |
| new | **Cafe-steps fight** | **Done**: whiffs, light and heavy punches, "oof" when Jules is hit, A-frame sign shield blocks, comic bonks, grab and smash, knockdown, Tanner yields (kneel), Pip knights Jules with a baguette, duel start, knightly taunt, pigeons scatter, Tanner's red face | `sfx/fight/` |
| new | **Python lab** | **Done**: "NEW ARTIFACT ACQUIRED", lab pass, funny fail, soft ding and soft dunk for each check line, the Oracle-of-Delphi hint, "CampusOS offline" | `sfx/lab/` |

**Still not covered from the brief:** picking up the baguette. Boxes, the Hearing (thunderclap, toupee, radiator), hologram cards, trivia dings, Gus's voyage sting, the soda offering, and the Excalibur sofa are now done (see the Dec 5, 4:40 AM PT update). Real acted voices (Theo*'s "Respect.", the knight taunts, Mara's ratings, plus spoken lines for the Hearing and Gus's voyage) would still need a voice tool and Issac's OK, beyond the Kokoro sample lines already in `voice/spoken_samples/`.

**Honest limits:** I can't listen, so every file was checked with loudness meters and pictures of the sound, not by ear. The cafe chatter is made from code, so it sounds like a crowd murmuring but not like real people. A free CC0 crowd recording would make it better.

**Earlier files still waiting for a playful redo:** see the list at the end of this file (unchanged).

## What we have now

| Sound | File | What I found |
|---|---|---|
| Laundromat | `godot_slice/audio/laundromat.wav` | 4.8 s loop, mono, low quality (22 kHz). Mostly a 60 Hz hum, which laptop speakers barely play. The repeat will be easy to hear. |
| Cafe | `cafe.wav` | 8 s loop, mono, low quality. A rough crowd murmur with cup clinks. No espresso machine. |
| Bus engine | `bus_engine.wav` | 3 s loop, mono. Almost all of it is a 45 Hz rumble, so **on laptop speakers you will hear nearly nothing.** |
| Bus chime | `bus_chime.wav` | A plain two-beep chime. Fine, but not fun. |
| Night street | `night.wav`, `city_day.wav`, `neon_buzz.wav` | 8 s loops, mono, low quality. They work as fillers. |
| Apartment radio | `apartment_radio.wav` | 10.7 s, a quiet four-chord loop. It repeats a lot for something you leave switched on. |
| My first pass | `godot_slice/audio/music`, `sfx`, `ambience` | 3 music loops, 4 short music cues ("stingers"), 23 computer and menu sounds, 3 background loops. Clean and well-balanced, **but the mood is too serious for the new tone** (see the end of this file). |

Not there at all: footsteps, doors, fridge and drawers, washer doors, the SNAX machine, the change machine, the TV, the couch push, people's voices, and any **playful music for walking around the block**.

## Ranked gap list

"Make" means I build it in code from scratch (original, free to use). "Source" means a free-licensed download (CC0 preferred).

| # | What | Where it plays | Make or source | License |
|---|---|---|---|---|
| **1** | **Playful block theme music.** A bouncy, silly tune with a little knightly fanfare, for walking around Cafe Row by day. Right now the daytime music is laid-back lo-fi and the computer music is tense, and nothing is *fun*. | Outside on the block in daytime, and when Jules's day starts. | Make (**done**: `music/harbor_end_jaunt.ogg`) | Original |
| **2** | **Last-bus stop sounds:** an engine you can actually hear, the bus pulling in, a cheeky horn toot, a mock-heroic "da-da-DAAA!" stop chime, air brakes, doors, and pulling away. The 23:45 last bus is a key moment in the story and the old engine can't be heard. | Cafe Row bus stop, on the bus, every bus arrival. | Make (**done**: `sfx/bus/` 3 files) | Original |
| **3** | **Laundromat inside:** washers, dryers tumbling and clunking (in a goofy rhythm), buzzing lights, a washer going "glorp", coins in the change machine. You hear it every time you go home. | Inside Harbor Coin Laundry; quieter through the floor in Jules's apartment. | Make (**done**: `ambience/amb_laundromat_interior.ogg`) | Original |
| 4 | **Mara's cafe inside:** espresso grinder, milk steamer, cups, the till, a door bell, chatter that sounds like people. | Inside Cafe Row Coffee. | Make (chatter that sounds real may need a CC0 crowd recording) | Original, or CC0 |
| 5 | **Footsteps:** sidewalk, wooden stairs to the apartment, tile in the laundromat and cafe, plus the skateboard. | Everywhere Jules walks. | Source (Kenney's CC0 sound packs, or Freesound CC0), or make | CC0 |
| 6 | **Doors:** apartment door, laundromat glass door, cafe door with a bell. The cafe bell could be a tiny trumpet "ta-da" as a joke. | Every door in the block. | Make | Original |
| 7 | **Things you can open or use:** fridge, drawers, washer door, the SNAX machine (with a silly over-the-top "victory" sound when a snack drops), change machine, pastry case, TV on and off. | Apartment, laundromat, cafe. | Make | Original |
| 8 | **Apartment radio stations:** 2 or 3 short, cheerful "stations" (a jingle, a knightly ballad played on a toy keyboard, a fake ad). The radio is something you leave on, so it needs more than 10 s of music. **Interim decision: stay instrumental (no sung vocals).** | The radio in Jules's living room. | Make (instrumental). | Original |
| 9 | **Night street on the block:** neon hum, distant cars, the crosswalk chirp, and the odd cat. Stereo, longer loops. | Cafe Row at night. | Make | Original |
| 10 | **Couch push:** a scrape and creak plus a mock-epic "HNNNG" swell while you tap to push. | Moving-day couch scene. | Make (the grunt itself would be a voice clip, see 11) | Original |
| 11 | **Voices:** short sounds for Mara, Theo* and the bus driver (laughs, "hey!", sighs), like Sims-style gibberish. | Talking scenes. | Make gibberish from code, or use ElevenLabs later | Original (ElevenLabs: check terms) |

## Earlier sounds that are too serious (rework later, not deleted)

These are in `godot_slice/audio/` (Gamer Grok's folder, so I'm not changing them there). New versions will go in `audio-work/`.

- `music/campusos_tension.ogg`: the computer music is minor-key and tense, like a hacker thriller. **Rework** into a bouncy, curious "tinkering" tune (think a wizard's workshop or a sci-fi robot lab), still good for concentrating.
- `music/stinger_alert_caught.ogg`: dark and scary. **Rework** into a comic "uh-oh" (a sad trombone, a cartoon clang).
- `sfx/ui_alert_intrusion.ogg`: an alarm beep that sounds serious. Make it a goofier warning (a squeaky siren, or a tiny herald's horn).
- `sfx/ui_login_fail.ogg`, `ui_check_fail.ogg`: blunt buzzes. Swap in friendly "bonk" or "nope" sounds.
- `music/night_town.ogg`: dreamy and a bit lonely. It's OK for the late bus, but needs a lighter night tune for normal evenings.
- `music/campus_day.ogg`: relaxed, not silly. Keep it for quiet moments like the couch, and use the new theme for walking around.
- `AUDIO_PLAN.md`, "musical identity": the "cold blue edge" wording is out of date. Update it when Gamer Grok next brings audio in.

## Gaps found while building the full voiced scenes (Dec 2026)

Scenes in `scenes/` use what exists. These would make them better:

- **Arcade room tone** (cabinet blips, coin clinks, a distant claw machine) for `tabletop_night`. Right now it sits on cafe-style room tone.
- **Tabletop SFX:** dice roll on a table, a kettle whistle, a heavy "ding" for a Sphinx riddle.
- **Courtroom gavel** and a wood-room echo for `the_hearing` (the doc's gavel is currently a stand-in knock).
- **Close-up voice grunts** (couch push "HNNNG") as real voice takes, not synth.
