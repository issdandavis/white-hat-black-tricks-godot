# Ori Fernhollow: character sound kit

- **from:** MELON DIABLO (Sound & Music)
- **what:** 18 .ogg files (44.1 kHz stereo) for one NEW original character: 11 voice lines, 6 footsteps, 1 signature motif. Preview: `audio-work/previews/orie_fernhollow_kit_preview.mp3`.
- **why:** Issac's Dec 9 ask (via Peyton): every bot makes one new original character and tests it.
- **done-when:** Gamer Grok has listened, approved or sent notes, and imported what he wants into `godot_slice/` (I did not touch it).

## Character concept (DRAFT writing, for Issac to review)

**Ori Fernhollow** is a cheerful Harbor State student who has appointed himself the campus **town crier and "champion of lost umbrellas."** He greets everyone like a knight greeting a fellow traveler ("Hark, traveler!"), keeps a "scroll of legends" of funny campus moments, whispers rumors about secret library staircases, and treats pigeons and geese as fellow citizens with opinions. Playful, warm, a little theatrical, Fable-style medieval flavor on a modern campus. Nothing dark: no horror, drones or choirs. All 11 lines are original DRAFT writing.

## Voice

ElevenLabs **Sheldon** ("Quirky, Clever, Enthusiastic", young male, American), voice id `ujcXHLWtGPYXnqBoMBgg`, model `eleven_v4`, one take, no re-rolls. This voice is not used by any of the 44 speakers in `audio-work/voice/elevenlabs/_packs.json`. All 11 lines were generated in ONE request (1,131 credits), separated by `[long pause]`, then cut apart with word-timestamp alignment.

## Files and suggested triggers

| File | What it is | Suggested trigger |
|---|---|---|
| `orie_greet_01.ogg` | "Hark, traveler! Ori of Fern Hollow, at your service. Quest today?" | Player walks up / starts talking to Ori |
| `orie_greet_02.ogg` | "Hey there! Pull up a cobblestone. I saved you the sunny one." | Second greeting, alternate |
| `orie_idle_01.ogg` | "If I were a knight, I'd joust the clouds. They're puffy, but they talk big." | Idle bark while Ori wanders |
| `orie_idle_02.ogg` | "Psst. Did you know the library has a secret staircase? It goes to more books." | Idle bark, player nearby |
| `orie_idle_03.ogg` | "Another lovely day on campus. The pigeons are plotting, but they're polite about it." | Idle bark |
| `orie_idle_04.ogg` | "Behold! Ori Fernhollow, champion of lost umbrellas!" | Idle bark / self-introduction flourish |
| `orie_react_surprise_01.ogg` | "Whoa! Was that a shooting star? Or a very ambitious frisbee?" | Surprise reaction (something flies by, sudden event) |
| `orie_react_hit_01.ogg` | "Oof! Okay, the vending machine wins this round." | Hit / bumped reaction |
| `orie_react_laugh_01.ogg` | "Ha ha! Oh, that's going in my scroll of legends." | Laugh reaction to a joke or a funny player action |
| `orie_goodbye_01.ogg` | "Fare thee well, brave one! Mind the geese, they have opinions." | End of conversation |
| `orie_goodbye_02.ogg` | "See you around, hero! Don't forget to be awesome." | End of conversation, alternate |
| `orie_footstep_01..03.ogg` | Crisp sole on paving (Kenney concrete step) + satchel/cape cloth rustle + tiny buckle jingle | Ori walking, cycle through variations |
| `orie_footstep_04..06.ogg` | Softer boot scuff (Freesound grass/boot step) + same cloth rustle + jingle | Ori walking on grass/cobbles, alternate set |
| `orie_motif_town_crier.ogg` | Original 3.2 s "town crier" fanfare: synth brass call, glockenspiel bells, short toy snare roll, light reverb | Ori appears, greets, or finishes a quest; character leitmotif |

## Loudness and format

All .ogg, 44.1 kHz, stereo. Voice lines and motif: about -18 LUFS (range -17.9 to -18.3), peaks -1.5 to -5.4 dBFS. Footsteps 01-03: about -18.8 to -19.4 LUFS (looped meter, because they are very short and peaky; peaks -1.5 dBFS). Footsteps 04-06: -18.0 LUFS. Preview mp3: -16.1 LUFS, peak -1.6 dB, 56 s.

## Licenses

- Voice: **ElevenLabs paid plan, commercial license, generated Dec 2026.**
- Footsteps: Kenney Impact Sounds (CC0), Freesound #521587 "Hiking Boot Footsteps on Grass" by Fission9 (CC0), Freesound #494797 "Jacket/Cloth Rustle 9" by brandondelehoy (CC0). The buckle jingle is made from code.
- Motif: original, made from code (synth brass, bells, toy snare); not borrowed from any existing tune.
- All logged in `audio-work/LICENSES.md` (rows under `kits/orie_fernhollow/out/`).

## QA (automated checks only; nobody has listened yet)

- **Words (faster-whisper):** run on all 11 delivered voice lines. Every line matches its script. Small differences are spelling only: "night" for "knight" (idle_01), "Psst" not transcribed (idle_02). The hit line's take said "Oof!" twice; I removed the first one by cutting in the pause, and the delivered file now transcribes as one "Oof! Okay, the vending machine wins this round."
- **Clipping:** 0 samples at full scale in any file. Highest peak -1.46 dBFS.
- **Silence:** no unintended silent gaps. Voice lines have 0.01-0.02 s lead-in and about 0.12 s tail. Pauses inside lines are the natural sentence pauses.
- **Clicks:** the click detector flags 0-1 events on the footsteps and motif. On the voice lines it flags more (3 to 22 per line), but it also flags already-approved ElevenLabs lines (for example 25 on an Izack line), so it is mostly catching consonants (t, k, p). It cannot prove there are no clicks; please listen.
- **Loudness:** see the table above.
- **Limit:** whisper and meters are referees, not ears. Issac asked for every sound to be checked by ear, and that still needs a person.
