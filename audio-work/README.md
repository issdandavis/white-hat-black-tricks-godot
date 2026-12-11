# audio-work (MELON DIABLO's staging folder)

Finished sounds wait here until Gamer Grok brings them into the game. Nothing in here is hooked up yet.

- `AUDIO_GAP_LIST.md`: what's missing for the Harbor End block, with a status table at the top
- `LICENSES.md`: where every sound came from (rebuilt by `tools/make_license_log.py`)
- `previews/day_night_preview.mp3`: about 60 s of the day theme, the sunset sting, then the night theme (for a quick listen)
- `previews/brief_sfx_preview.mp3`: about 45 s of the remaining first-playable brief sounds (boxes, the Hearing, hologram cards, trivia, Gus's voyage, the soda offering, the Excalibur sofa)
- `QA_REPORT.txt`: length, loudness, peak and loop-join check for every file (rebuilt by `tools/verify.py`)
- `third_party/kenney/`: the free CC0 sound packs I used, with their license texts
- `tools/`: the scripts that make everything (listed at the bottom)

All files are .ogg, 44.1 kHz, stereo. Loudness: music -14 LUFS; background loops -26 LUFS; one-off stings, door and fight sounds about -18 LUFS or a peak of -5 to -9 dBFS; footsteps peak -14 to -18 dBFS (quiet on purpose).

## What loops (set `loop = true`) and where it goes

| File | Loops? | Length | Where it plays |
|---|---|---|---|
| `music/harbor_end_jaunt.ogg` | loop | 34.3 s | Walking around Cafe Row by day (Fable-tavern bounce); a short, bouncy extra |
| `music/harbor_day_theme.ogg` | loop | 71.1 s | Main daytime theme for campus and town (G major, 108 BPM). Catchy recorder hook, lute, light percussion |
| `music/harbor_night_theme.ogg` | loop | 71.1 s | Main nighttime theme: the same hook, slower and softer (G major, 81 BPM). Soft keys, gentle bass, starry chimes |
| `music/harbor_sunset_sting.ogg` | plays once | 6.6 s | Optional bridge from the day theme into the night theme |
| `ambience/amb_cafe_interior.ogg` | loop | 48.0 s | Inside Mara's cafe. Fade it down for any heavy or quiet moment (the confession scene gets room tone only, no music) |
| `ambience/amb_crowd_campus_day.ogg` | loop | 56.0 s | The campus quad by day: a lively crowd murmur and the odd laugh (no words). Play under the day theme, outdoors |
| `ambience/amb_crowd_night_street.ogg` | loop | 64.0 s | Night street: a few passersby walking through, distant laughter, a faint town hush. Sparse on purpose |
| `ambience/amb_crowd_cafe_murmur.ogg` | loop | 48.0 s | A murmur layer to play under `amb_cafe_interior.ogg` (same 48 s length, so the two stay in step) |
| `ambience/amb_laundromat_interior.ogg` | loop | 40.0 s | Inside the laundromat; quieter through the floor in Jules's apartment |
| `sfx/bus/bus_idle_loop.ogg` | loop | 12.0 s | On the bus while it waits at the stop (same node as the old engine sound) |
| everything else | plays once | | see below |

## Play-once sounds, by folder

| Folder | Files | Where each goes |
|---|---|---|
| `sfx/bus/` | `bus_arrive`, `bus_depart` | Every bus arrival and departure at the stop |
| `sfx/footsteps/<surface>/` | `concrete` (sidewalk), `wood` (floors), `carpet` (apartment), `tile` (laundromat, cafe), `wood_stairs` (the stairwell up to the apartment), `metal_stairs` (fire stairs, the yards) | One random file of five per step. Vary the pitch a little (about 4%) and never repeat the last one |
| `sfx/doors/` | `door_apartment_open_1/2`, `_close_1/2`, `_creaky`, `door_knock` | Jules's apartment door; knock for Theo* or anyone at the door |
| | `door_cafe_open_1/2`, `_close_1/2` | Cafe door with its **plain bell** — this is the everyday version. `door_cafe_bell_tada` is the toy-trumpet joke, saved for special moments only, not the default cafe door |
| | `door_laundromat_open`, `_close` | The laundromat's glass door |
| `sfx/gestures/` | `gesture_thumbs_up`, `_point_laugh`, `_victory_pose`, `_heroic_salute`, `_dramatic_bow`, `_shrug`, `_fart_disqualified` | When Jules does that gesture on the wheel. `_fart_disqualified` stays in the library as an **optional extra** (Mara's "Fart: Disqualified" joke). Only hook it up if the wheel actually has that gesture |
| | `wheel_open`, `wheel_close`, `wheel_tick`, `wheel_select` | The gesture wheel itself |
| | `reaction_delighted`, `reaction_meh` | When an NPC likes or doesn't like the gesture (rapport up or not) |
| `sfx/fight/` | `duel_start`, `taunt_flourish` | Start of the cafe-steps fight; the taunt step |
| | `whiff_1-3`, `punch_light_1-3`, `punch_heavy_1-3`, `hurt_oof_1-2` | Swings that miss, hits that land, Jules getting hit. Pick one at random |
| | `block_sign_shield_1-2`, `bonk_1-2`, `prop_grab`, `prop_smash_bonk` | The A-frame sign shield, comic bonks, grabbing and smashing a chair or sign |
| | `knockdown`, `yield_kneel`, `knighted_baguette` | Tanner* goes down, yields on one knee, Pip* knights Jules with a baguette |
| | `pigeons_scatter`, `red_faced_tanner` | The pigeons burst off the steps; Point & Laugh makes Tanner* go red |
| `sfx/moving_day/` | `couch_labor_sting`, `couch_creak_1-3` | The couch scene ("HERCULES' 13th LABOR"; creaks as you push) |
| `sfx/lab/` | `lab_artifact_acquired` | "NEW ARTIFACT ACQUIRED" when the tool unlocks |
| | `lab_pass`, `lab_fail_funny` | The lab passes or fails (the fail is a goofy sad trombone, not a harsh buzz) |
| | `lab_check_pass_soft`, `lab_check_fail_soft` | Each check line in the results |
| | `lab_hint_oracle`, `lab_offline_deflate` | A hint from the Oracle; "CampusOS is offline" |
| `sfx/boxes/` | `box_pickup_1/2`, `box_set_down_1/2`, `box_slide`, `box_tape_rip` | Unpacking and moving cardboard boxes. Pick a pickup or set-down at random |
| | `box_stack_topple`, `box_collapse_comic` | A stack of boxes going over; one box crumpling in a silly way |
| `sfx/hearing/` | `hearing_thunderclap` | The dean's tribunal "thunder" — booming and rumbly, but a gag, not a scare. A little triangle wink at the end. Matches the joke: "is that thunder? no, the radiator" |
| | `hearing_toupee_lift` | A whoosh, a flap, and a wig flutter when the toupee lifts |
| | `hearing_radiator_clank` | The punchline version: pipe clanks, steam, and a little whistle (it was the radiator) |
| `sfx/evidence/` | `holo_appear`, `holo_flip`, `holo_slide`, `holo_slam_objection` | Hologram evidence cards: appear, flip, slide into place, and a slam-down "objection!" sting (bright and funny, not grim) |
| `sfx/trivia/` | `trivia_correct`, `trivia_wrong_funny`, `trivia_streak`, `trivia_buzzer_in` | Trivia: a right-answer ding, a wrong-but-funny trombone, a streak sparkle, and a playful lock-in (not a harsh fail buzzer) |
| `sfx/voyage/` | `gus_voyage_sting` | Gus's "Odysseus on a city bus" moment: short heroic seafaring sting (brass and recorder, waves, a seagull, then a pothole bump). Instrumental only — no singing, no speech |
| `sfx/soda/` | `soda_can_crack`, `soda_fizz`, `soda_crack_and_fizz` | The soda-can crack, the fizz, and both together for the handoff |
| | `soda_offering_shimmer` | The holy "ahh" after the offering: harp, bells and a warm pad only. No choir, no voices |
| | `soda_thunder_approval` | A tiny, friendly rumble of approval (not a scare) |
| `sfx/excalibur/` | `sofa_sword_shing`, `sofa_heroic_fanfare`, `sofa_spring_boing`, `sofa_cushion_poof` | Theo's Excalibur sofa: the sword-from-stone shing, a short heroic fanfare, the couch-spring boing, and a cushion poof |

Darkness rule (from `docs/research/darkness_tone_guide.md`): for a heavy moment, fade the music out and leave the room sound (cafe, bus engine) playing. The comic sounds above come back only after the quiet moment.


## Interim decisions (Dec 5)

- **Cafe door:** use the plain bell (`door_cafe_open_*` / `door_cafe_close_*`) for everyday arrivals. Save `door_cafe_bell_tada` for special moments only.
- **Fart gesture:** `gesture_fart_disqualified` stays in the library as an optional extra. Do not hook it up unless the gesture wheel actually has that move.
- **Apartment radio:** when those stations are made, they stay instrumental (no sung vocals).

## Voices v5 (Dec 5, 2026): real spoken English, ElevenLabs paid plan

Issac said the babble and Kokoro previews "sounded weird", and asked for real words like the ambient chatter in Bully and GTA. So the voices are now real sentences, 479 lines, all driven by one file: **`voice/lines.csv`** (id, speaker, text, context, mood, source, `tagged` = text with acting tags, `el_voice`). The final pick for every row is in **`voice/lines_final.csv`** (path, which engine, recogniser score).
- **Audio:** `voice/elevenlabs/<speaker>/<id>.ogg`, 44.1 kHz stereo, about -18 LUFS. ElevenLabs `eleven_v4` with acting tags, paid plan, commercial licence, generated Dec 2026 (logged in `LICENSES.md` Part 5). 44 speakers: the 9 main cast, plus about 35 townsfolk with different ages, accents and genders (maya, priya, june, ruby, kai, omar, felix, leo, ottilie, hale, barista, rider, and others). 477 lines are ElevenLabs; 2 fall back to the Kokoro file in `voice/lines/` because the referee did not confirm the ElevenLabs take (`vo_ht_tie_1`, `vo_mara_b_shrug`).
- **Campus chatter:** barks per townsperson (`npc_<who>_greet|bump|idle|react|walkby_N`), 12 overheard two/three-person snippets (`voice/overheard/snip_01..12.ogg`), and three new walla beds made of those real lines (`ambience/amb_crowd_campus_day|night_street|cafe_murmur.ogg`, quiet, overlapping, only snatches are clear). Old Kokoro beds: `ambience/archive/*kokoro_v4.ogg`.
- **Checked** with faster-whisper `small.en` float32 on every file: 476 of 479 pass, mean match 0.985 (`voice/lines_asr_small.json`, `QA_VOICES.txt`). This tells me the words are there, not that the acting is good. I can't listen, so casting and delivery still need Issac's ears.
- **Previews:** `previews/voices_preview_v5.mp3` (87 s, -16 LUFS): a walk through the campus with 12 NPC barks and 3 overheard snippets over the crowd bed, then a main-character sampler (Jules, Tanner, Pip, Mara, Theo, Gus, Dean, Izack, Herald). Older reels are superseded, not deleted.
- **Old gibberish sets** are archived, not deleted: `voice/babble_nonsense_v3/`, `voice/babble_grain_v2/`, `voice/babble_synth_v1/`. Free-tier ElevenLabs audition clips: `voice/elevenlabs/_archive_freetier/` (not for shipping).
- **Edit and rebuild:** change a row in `voice/lines.csv`, then `bash tools/rebuild_voices.sh`. Offline steps rebuild the recogniser check, final index, snippets, beds, preview and licences. A new or changed ElevenLabs line needs one new generation first: `tools/el_plan.py` writes the prompts (`voice/elevenlabs/_packs/`), `tools/el_split.py` cuts the returned audio into per-line files (several lines per request, cut at the `[long pause]` gaps; `--asr pack_NNN` re-cuts a pack with recogniser word times). Never re-roll a line without asking: each generation spends credits.
- **Honest limits:** cuts between packed lines were fixed by the recogniser after the pause-based cut mis-split some packs (12 packs re-cut); sources for each line (Issac's books, Peyton's notes, `11_vo_scripts_v2.md`, my placeholder townsfolk lines) are in the `source` column; canon flags: the Old Clinic bus stop, Nate Briggs (not Marcus Webb), Riley Cho (not Dev 3B), Book-Mara is not cafe Mara.

The older "Voices (people talking)" section below describes the superseded babble and Kokoro work.

## Voices (people talking): babble, barks and spoken samples (superseded by v5 above)

Added Dec 5, rebuilt the same afternoon after Issac heard `previews/voices_preview.mp3` and said the formant babble sounded like a robot (the crowd beds were fine). Checked with meters, spectrograms and a speech recogniser (see `QA_VOICES.txt`). I still can't listen.

**1. Babble voices, v2** (`voice/babble/<who>/`): the Sims / Animal Crossing trick, now made like the crowd beds so they sound like people mumbling, not a synth. When someone talks, play one `speak_N` at random, or a `bark_<mood>_N`, as the text box types. No words, just a voice with a personality. About -18 LUFS.
- Method: Kokoro-82M (Apache-2.0, offline) speaks a few sentences in that person's stock voice. The speech is sliced at natural energy valleys into syllable-sized grains (~0.08–0.16 s), then reassembled in a new order with short crossfades, word-like grouping, pauses, and a gentle phrase-final pitch drop or rise. Emotion barks are the same voice saying interjections (ooh, hah, ugh, hmm, ha-ha-ha). `tools/make_voices.py`.
- Each person has 5 `speak_1..5` lines (a long one, a question, a long one with a pause, an excited short one, a tiny "uh-huh") and 2 versions of each mood bark: `bark_happy`, `bark_surprised`, `bark_annoyed`, `bark_laugh`, `bark_hmm`. 15 files each.
- People: `jules` (am_liam), `mara` (af_nova), `izack` (am_michael), `gus` (am_onyx), `theo` (bm_fable), `dean` (bm_daniel). Bonus: `tanner` (am_adam) and `pip` (af_sky).
- `townsfolk_a..d` (am_echo, af_jessica, af_kore, bm_george): four generic voices (low, bright, young, older), each with 3 lines and one bark of each mood, for anyone without their own voice. Pick one per NPC.
- The old formant-synth set is kept in `voice/babble_synth_v1/` (same file names). It may be useful for a robot or computer character. File names in `voice/babble/` are unchanged so nothing downstream breaks.
- Listen-through of v2: `previews/voices_preview_v2.mp3` (~42 s, -16 LUFS). The first reel (`voices_preview.mp3`) still has the robotic babble, plus the crowd beds and spoken samples.

**2. Spoken samples** (`voice/spoken_samples/<who>_1..3.ogg`): three short, funny, in-character lines for each main person, as a taste of real voice acting. Spoken by **Kokoro-82M** (Apache-2.0, free, runs offline here). Line text is in `voice/spoken_samples/_lines.json`. Placeholder jokes from the writing drafts' character notes; Issac can swap any line. They are TTS, so they won't have the acting of Suno or a real actor. Whether to use TTS lines in the game or only babble is Issac's call.

**3. Crowd beds** (`ambience/amb_crowd_*`, see the loops table): made from Kokoro speech chopped into pieces shorter than a word and shuffled, so it sounds like a crowd but no word can be understood (a speech recogniser found nothing). All three loop with no click.

How to rebuild: `/workspace/voice-venv/bin/python tools/make_spoken.py`, `.../make_crowd.py`, `/workspace/voice-venv/bin/python tools/make_voices.py`, `python3 tools/make_voice_preview.py`, then `python3 tools/make_license_log.py` and `python3 tools/verify_voice.py`. The Kokoro model files (350 MB, not in git) come from `tools/fetch_kokoro.sh`; the Python environment recipe is in that script's last line. `make_voices.py` caches its source takes in the scratch folder, so a rebuild of the lines is fast once those exist.

## To rebuild everything
`cd tools && for s in make_block_theme make_bus_stop make_laundromat make_cafe make_footsteps_doors make_gestures make_fight make_lab make_day_night_themes make_brief_sfx; do python3 $s.py; done && python3 make_license_log.py && python3 verify.py > ../QA_REPORT.txt`

Scripts: `synthlib.py` (sound toolkit), `music_core.py` (instruments, from my first pass), `toys.py` (cartoon and orchestra-toy instruments), `kenney_src.py` (reads the CC0 zips), and the `make_*.py` files above. Needs Python with numpy, scipy, soundfile and pyloudnorm, plus ffmpeg.

## Full voiced scenes (`scenes/`)

Six playful 2-3 minute multi-character scenes: `moving_day_couch`, `bag_on_the_railing`, `cafe_counter`, `izack_office_hours`, `the_hearing`, `tabletop_night`. Each folder has the full mix (`*_full.mp3` at -16 LUFS, `*_full.ogg` at -18), the dry dialogue stem, `lines/NN_speaker.ogg`, `*_timing.json` and `*_lipflap.json` (for subtitles and mouth flaps), `*_script.md` (lines marked doc / build / DRAFT), and an Ardour 8 session in `ardour/` (plus `*_ardour_mix.wav`, the bounce of that session). QA is in `scenes/QA_SCENES.txt`. Preview: `previews/scenes_preview.mp3`.
