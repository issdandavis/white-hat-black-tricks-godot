# 20 · Voice Casting Bible (v2: ElevenLabs-structured prompts, expressive v3 renders)

> **Status: DRAFT for Issac's review. Nothing here is in the build.** By New Bot 1 (writing lane), Dec 5, 2026 (t213u, revised by t216u). **Real voices are still not approved for the game:** the ElevenLabs clips below are *audition* clips so Issac can hear tone and pacing. The in-game placeholder stays Sims-style gibberish (see the gibberish note under each character). C17 (Mara take) and C09 (villains) stay open; both Mara takes are cast. **No Bryce.**
>
> **What changed in this revision (t216u):** every voice-design prompt was rewritten to ElevenLabs' recommended structure; every audition line now has a **tagged** version (v3 audio tags, ellipses, CAPS); all 27 clips were re-rendered on **Eleven v3** into `audio/auditions_eleven/`; exact tagged text, voice IDs and settings are logged in Part 4.

## Sources I followed (read Dec 5, 2026)

- **Voice Design prompting guide:** <https://elevenlabs.io/docs/creative-platform/voices/voice-design>. Recommended format: `Native <language>, <dialect>. <Gender>, <age>. <Quality>. Persona: <2 to 5 words>. Emotion: <2 to 3 adjectives>.` then 1 to 2 sentences on timbre, pacing and delivery. Pitfalls it lists: don't say "accent" when you mean intonation; avoid FX words (reverb, echo, phone, tape); name the language and dialect first. Quality words: *Studio quality* / *Excellent quality*. Longer, in-character preview text gives more expressive voices. **Guidance scale:** high for accent or tone accuracy, low when performance matters more than nailing the prompt. Voice Design is "experimental"; a Professional Voice Clone is the most consistent option.
- **TTS best practices, "Prompting Eleven v4 / v3":** <https://elevenlabs.io/docs/overview/capabilities/text-to-speech/best-practices>. v3 and v4 do **not** support SSML break tags. Control pauses with **ellipses (...)**, emphasis with **CAPITALS**, delivery with **square-bracket audio tags** (`[laughs]`, `[whispers]`, `[sighs]`, `[sarcastic]`, `[curious]`, `[excited]`, `[mischievously]`, `[snorts]`). Describe the *voice quality* in a tag ("[low, gravelly voice]") so it isn't read as a sound cue. Match tags to the voice: "a meditative voice shouldn't shout." Don't over-tag.
- **ElevenLabs plugin skills** `text-to-speech` and `creative-studio` (this bot's skill store): models (`eleven_v3` = highest emotional range), voice settings (stability low = more emotional range; style exaggerates; style applies to v2+), and "use `eleven_v3` when the script uses inline audio tags."
- **ElevenReader:** it is ElevenLabs' reading app, not a generation surface I can drive from here; I used the ElevenLabs creative tools (same company, same voice library).

## How the expressiveness was maxed (and what I could not set)

| Lever | What I did | Limit |
|---|---|---|
| **Model** | `eleven_v3` for all 27 clips (the tool also offers `eleven_v4`, which the docs call a "net upgrade", but also say tags may be *less performative* on v4 for Voice Design voices; v3 is the more theatrical choice for auditions). | |
| **Stability** | Wanted the most creative (lowest) setting, "Creative" on v3. | The `creative_generate_speech` tool **has no stability, style or speed parameter** (only voice, model, count). The clips were rendered at the voice's saved defaults. The settings in each character block are the **targets to set in the ElevenLabs UI/API** (`voice_settings`) for any re-roll or the production pass. |
| **Style / exaggeration** | Targets are 0.40 to 0.80 (higher for the comic characters). | Same tool limit. Style is a v2-class control; the v3 UI exposes only the Creative / Natural / Robust stability stops, so treat the style number as "use if the model honors it." |
| **Audio tags** | 1 to 3 tags per clip, matched to the character (palette per character below). Ellipses for pauses, CAPS for the stressed word. | Tags are text and cost credits (about 1 credit per character). |
| **Voices** | Premade library voices (no voice slots spent, no custom Voice Design generation yet). Voice Design prompts below are ready for when Issac wants a custom voice. | Free plan. The per-minute generation limit forced batches of 7 with a 60 s pause. |

## Part 1 · Casting summary (one line per voice)

| voice | age / energy | texture · pace · pitch | reference vibe | ElevenLabs stand-in (library voice) |
|---|---|---|---|---|
| **JULES** | 20 to 24; steady, a little tired, quick to a joke | clean American mid-range voice, a little rasp when he strains · quick, 1.0x · mid, a touch below average | a man who knows the situation is silly and takes it seriously anyway | Carl - Upbeat, Crisp & Friendly |
| **MARA, Take A "Coach"** | mid 20s; crisp, in command, warm under the crisp | low-mid, clear, a little smoky · brisk, 1.05x · low-mid | a judge at a very small, very serious competition who is secretly rooting for you | Jennifer - Calm & Professional |
| **MARA, Take B "Keeper"** | mid 20s; quiet, steady, observant | the same voice as Take A with the volume down: soft, close to the mic, almost no vibrato · slow, 0.88x · low | a friend who doesn't talk much, so when she does, you listen | Julia - Meditative, calm, soothing |
| **THEO*** | late 30s to 40s; unhurried, gently amused | soft baritone, a little gravel, very even · slow, 0.9x · low | a very calm man who has seen everything on the landing and approves of most of it | Roger - Laid-Back, Casual, Resonant |
| **IZACK (Prof. Izack Thorne)** | ageless; sounds 40s, but with the calm of centuries | warm, a little breathy, a faint uncanny resonance (as if the room is slightly bigger than it is) · slow, 0.92x · low-mid | an ancient, tired, kind teacher who is playing along with the century | Callum - Husky Trickster |
| **GUS*** | late 50s to 60s; weathered, patient | gravel and patience: low, a little cracked, warm · slow, 0.88x · low | a man who believes every word he says, and knows it is funny | Bill - Wise, Mature, Balanced |
| **THE DEAN** | late 50s; stuffy, rounded, unhurried | round, plummy, a little nasal · measured, 0.94x · mid-low | a very important man with a very small amount of evidence | Arthur - Mature & Articulate |
| **COURT** | ageless; a kind clerk | clear, bright, slightly formal · even, 0.95x · mid | a very fair clerk who loves a good biscuit | Aurora - British female resonant, wise |
| **INES*** | 50s; warm, crisp, amused | light, slightly papery, a trace of a smile · brisk, 1.0x · mid | a librarian who has read everything and thinks you will like it | Dot - Dry, Sarcastic Social Media Voice |
| **TANNER*** | 21 to 25; big, bright, a little too loud | (see Part 3) | a man who has practised in a mirror for two minutes | none yet |
| **PIP*** | 18 to 20; eager, breathless | (see Part 3) | a kid who truly believes in knights; never mocked | none yet |
| **BENJI*** | 19 to 22; nervous, kind | (see Part 3) | three weeks on the job and trying very hard | none yet |
| **THE ORACLE (CampusOS)** | ageless; a theatrical teaching computer | (see Part 3) | Delphi with a help desk | none yet |
| **HERMES (lab hints)** | young; fast and smug | (see Part 3) | a very fast courier who has already delivered it | none yet |
| **OTTILIE* (gallery hints)** | late 60s to 70s; warm and stern | (see Part 3) | a grandmother who knows exactly which statement is guessing | none yet |

## Part 2 · The nine main voices

### JULES
*the player; a first-year hacker-turned-knight; dry and quick*

| | |
|---|---|
| **Age and energy** | 20 to 24; steady, a little tired, quick to a joke |
| **Accent / texture** | clean American mid-range voice, a little rasp when he strains; warm but never gushing |
| **Pace** | quick, 1.0x; slows down when he is honest |
| **Pitch** | mid, a touch below average; goes up for a taunt, down for the quiet beats |
| **Reference vibe (no real actor)** | a man who knows the situation is silly and takes it seriously anyway |
| **Audio-tag palette** | [dramatic] [mock-heroic] [deadpan] [dry chuckle] [mischievously] [excited] [sighs] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | Unhand the satchel, foul knave! | `[dramatic, mock-heroic, projecting] UNHAND the satchel... [excited] foul KNAVE!` | `audio/auditions_eleven/jules_1.mp3` (3.6 s) |
| 2 | Order is restored. The bag is safe. The cafe may resume its latte. | `[deadpan, quietly pleased] Order is restored. The bag is safe. [dry chuckle] The cafe... may resume its latte.` | `audio/auditions_eleven/jules_2.mp3` (6.6 s) |
| 3 | Hades called. He says the line for you is short. | `[dry, smirking] Hades called... [mischievously] He says the line for you is SHORT.` | `audio/auditions_eleven/jules_3.mp3` (3.7 s) |

**Voice Design prompt (ElevenLabs structure, 303 characters):**

> Native English, American (General American). Male, 22-25. Studio quality. Persona: dry-witted student knight. Emotion: wry, warm, quietly tired. Mid-to-low timbre with a light rasp when he strains. Quick, natural pacing with a deadpan beat before each punchline, brightening into mock-heroic on a taunt.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [dramatic, mock-heroic] UNHAND the satchel, foul knave! [deadpan] Order is restored. The bag is safe. [dry chuckle] The cafe... may resume its latte. [mischievously] Hades called. He says the line for you is SHORT.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **30%** (lower: performance over prompt accuracy), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.20 on the numeric scale) · similarity 0.75 · style **0.70** · speaker boost on · speed 1.05 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Carl - Upbeat, Crisp & Friendly` (`BisSY1UaEgMipJLxtUuX`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** short onset+vowel syllables (d m l k b n r f t v + a i o e u); fast; ends up on '!'. **Rough local audition (edge-tts, Microsoft neural; free):** `en-US-BrianNeural`, rate +4%, pitch +0Hz → `audio/auditions_rough/jules_1..3.mp3`.

### MARA, Take A "Coach"
*the cafe counter; a judge with a scorecard*

| | |
|---|---|
| **Age and energy** | mid 20s; crisp, in command, warm under the crisp |
| **Accent / texture** | low-mid, clear, a little smoky; every consonant is clean |
| **Pace** | brisk, 1.05x; the score is always spoken as a word ('nine out of ten') |
| **Pitch** | low-mid; a half-step up when she is delighted |
| **Reference vibe (no real actor)** | a judge at a very small, very serious competition who is secretly rooting for you |
| **Audio-tag palette** | [crisp] [dry] [flat] [arch] [slight sigh] [softly] [amused] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | Dramatic Bow. Nine out of ten. Fart: disqualified. | `[crisp, judge-like, a hint of amusement] Dramatic Bow. Nine out of ten. [dry] Fart... disqualified.` | `audio/auditions_eleven/mara_a_1.mp3` (6.2 s) |
| 2 | Thumbs up. Baseline. Five out of ten. | `[flat, businesslike] Thumbs up. Baseline. [slight sigh] Five out of ten.` | `audio/auditions_eleven/mara_a_2.mp3` (3.2 s) |
| 3 | A salute? In my cafe? Permission granted. | `[arch, secretly delighted] A salute? In my cafe? [softly] ...Permission granted.` | `audio/auditions_eleven/mara_a_3.mp3` (6.5 s) |

**Voice Design prompt (ElevenLabs structure, 288 characters):**

> Native English, American (General American). Female, 25-28. Studio quality. Persona: crisp cafe scorekeeper. Emotion: dry, amused, secretly delighted. Low-mid, slightly smoky timbre with very clean consonants. Brisk, precise pacing, a half-step lift and a hidden smile on the high scores.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [crisp, judge-like] Dramatic Bow. Nine out of ten. [dry] Fart... disqualified. [flat] Thumbs up. Baseline. Five out of ten. [arch, delighted] A salute? In my cafe? [softly] ...Permission granted.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **32%** (lower: performance over prompt accuracy), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.25 on the numeric scale) · similarity 0.75 · style **0.60** · speaker boost on · speed 1.05 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Jennifer - Calm & Professional` (`ktKyGIhgZlWuw9Scb5cF`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** onsets k r n sh t l v + a e i o; clipped; two-syllable words. **Rough local audition (edge-tts, Microsoft neural; free):** `en-US-AvaNeural`, rate +8%, pitch -2Hz → `audio/auditions_rough/mara_a_1..3.mp3`.

### MARA, Take B "Keeper"
*the cafe counter; says less, means more*

| | |
|---|---|
| **Age and energy** | mid 20s; quiet, steady, observant |
| **Accent / texture** | the same voice as Take A with the volume down: soft, close to the mic, almost no vibrato |
| **Pace** | slow, 0.88x; long pauses; she lets silence do the work |
| **Pitch** | low; stays low, even on a laugh |
| **Reference vibe (no real actor)** | a friend who doesn't talk much, so when she does, you listen |
| **Audio-tag palette** | [quiet] [softly] [whispers] [quiet laugh] [understated] (few tags; she says little) |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | Fair. | `[quiet, understated, a small nod in the voice] Fair.` | `audio/auditions_eleven/mara_b_1.mp3` (1.0 s) |
| 2 | That one, I like. | `[soft, low] That one... [quiet laugh] I like.` | `audio/auditions_eleven/mara_b_2.mp3` (3.1 s) |
| 3 | ...Thanks for riding. | `[whispers, warm] ...Thanks for riding.` | `audio/auditions_eleven/mara_b_3.mp3` (1.4 s) |

**Voice Design prompt (ElevenLabs structure, 285 characters):**

> Native English, American (General American). Female, 25-28. Excellent quality, close and intimate. Persona: quiet, observant keeper. Emotion: calm, warm, understated. Soft, low, near-breathy timbre with almost no vibrato. Slow pacing with long natural pauses, and one rare, real laugh.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [quiet, understated] Fair. [soft laugh] That one... I like. [whispers, warm] ...Thanks for riding. [softly] It's good to sit down. Somebody's baking.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **32%** (lower: performance over prompt accuracy), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.30 on the numeric scale) · similarity 0.75 · style **0.40** · speaker boost on · speed 0.90 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Julia - Meditative, calm, soothing` (`PISHAuUdpudHJD4YWh9r`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** same Mara palette (k r n sh t l v), but 1 to 2 syllables per line; most lines are a single 'Mm.'. **Rough local audition (edge-tts, Microsoft neural; free):** `en-US-JennyNeural`, rate -14%, pitch -4Hz → `audio/auditions_rough/mara_b_1..3.mp3`.

### THEO*
*the landing; a deadpan generous neighbor*

| | |
|---|---|
| **Age and energy** | late 30s to 40s; unhurried, gently amused |
| **Accent / texture** | soft baritone, a little gravel, very even |
| **Pace** | slow, 0.9x; never rushes; 'Respect.' is its own sentence |
| **Pitch** | low; no rises, even on a question |
| **Reference vibe (no real actor)** | a very calm man who has seen everything on the landing and approves of most of it |
| **Audio-tag palette** | [deadpan] [low] [gently amused] [warm] [sincere] [exhales] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | Respect. The couch respects you too. | `[deadpan, slow, deep] Respect. ...The couch respects you too.` | `audio/auditions_eleven/theo_1.mp3` (4.2 s) |
| 2 | That's the whole trick. | `[low, quiet, sincere] That's the whole trick.` | `audio/auditions_eleven/theo_2.mp3` (1.4 s) |
| 3 | She's not mean. She's behind on her rent. What would you like to do? | `[gently amused, unhurried] She's not mean. She's behind on her rent. [warm] What would you like to do?` | `audio/auditions_eleven/theo_3.mp3` (7.4 s) |

**Voice Design prompt (ElevenLabs structure, 282 characters):**

> Native English, American (General American). Male, 38-45. Studio quality. Persona: deadpan, generous neighbor. Emotion: calm, gently amused, sincere. Soft baritone with a little gravel, very even. Slow, unhurried pacing with long pauses and no upward inflection, even on a question.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [deadpan, slow] Respect. ...The couch respects you too. [low, sincere] That's the whole trick. [gently amused] She's not mean. She's behind on her rent. [warm] What would you like to do?

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **32%** (lower: performance over prompt accuracy), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.30 on the numeric scale) · similarity 0.75 · style **0.45** · speaker boost on · speed 0.92 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Roger - Laid-Back, Casual, Resonant` (`CwhRBWXzGAHq8TQ4Fs17`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** onsets m d n b p + m o u ee; slow, low; lots of 'm'. **Rough local audition (edge-tts, Microsoft neural; free):** `en-US-EricNeural`, rate -12%, pitch -3Hz → `audio/auditions_rough/theo_1..3.mp3`.

### IZACK (Prof. Izack Thorne)
*the elven warlock; professor; dimensional-storage mage*

| | |
|---|---|
| **Age and energy** | ageless; sounds 40s, but with the calm of centuries |
| **Accent / texture** | warm, a little breathy, a faint uncanny resonance (as if the room is slightly bigger than it is); a soft, hard-to-place accent |
| **Pace** | slow, 0.92x; a pause before every punchline |
| **Pitch** | low-mid; the pitch drops, never rises, on the quiet lines |
| **Reference vibe (no real actor)** | an ancient, tired, kind teacher who is playing along with the century |
| **Audio-tag palette** | [warm] [wry] [sighs] [soft laugh] [tender] [playful] [leaning in] [whispers] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | Door's open. It always is. The hinge needs calibrating. I've given up. | `[warm, wry, unhurried] Door's open. It always is. [sighs] The hinge needs calibrating... [soft laugh] I've given up.` | `audio/auditions_eleven/izack_1.mp3` (7.8 s) |
| 2 | That one's waiting for somebody. | `[quiet, tender, ancient] That one's... waiting for somebody.` | `audio/auditions_eleven/izack_2.mp3` (3.0 s) |
| 3 | Don't tell me what the program does. Tell me what it's for. | `[gently curious, playful] Don't tell me what the program DOES. [leaning in] Tell me what it's FOR.` | `audio/auditions_eleven/izack_3.mp3` (4.7 s) |

**Voice Design prompt (ElevenLabs structure, 327 characters):**

> Native English, soft and neutral, hard to place, with a faint Irish lilt. Male, ageless, reads late 40s. Studio quality. Persona: ancient, playful elven professor. Emotion: warm, wry, tender. Low-mid, breathy timbre with a faint uncanny resonance. Slow pacing, a pause before every punchline, pitch dropping on the quiet lines.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [warm, wry] Door's open. It always is. [sighs] The hinge needs calibrating... [soft laugh] I've given up. [quiet, tender] That one's... waiting for somebody. [playful] Don't tell me what the program DOES. Tell me what it's FOR.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **38%** (higher: the dialect has to be right), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.20 on the numeric scale) · similarity 0.75 · style **0.70** · speaker boost on · speed 0.95 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Callum - Husky Trickster` (`N2lVS1w4EtoT3dr4eOWO`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** onsets m l th w s r + ah el en ori ol u; long vowels, slow, soft. **Rough local audition (edge-tts, Microsoft neural; free):** `en-IE-ConnorNeural`, rate -12%, pitch -5Hz → `audio/auditions_rough/izack_1..3.mp3`.

### GUS*
*the last-bus driver; twenty-two years of tally marks*

| | |
|---|---|
| **Age and energy** | late 50s to 60s; weathered, patient |
| **Accent / texture** | gravel and patience: low, a little cracked, warm |
| **Pace** | slow, 0.88x; every sentence lands like a stop on the route |
| **Pitch** | low; drops at the end of each line |
| **Reference vibe (no real actor)** | a man who believes every word he says, and knows it is funny |
| **Audio-tag palette** | [gravelly] [slow] [deadpan] [chuckles] [quiet, grand] [low] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | I've logged every rider. Names, faces, snacks. | `[gravelly, proud, slow] I've logged every rider. Names... faces... [chuckles] snacks.` | `audio/auditions_eleven/gus_1.mp3` (6.9 s) |
| 2 | They call it the ghost bus. I call it the good bus. | `[low, deadpan] They call it the ghost bus. [warm] I call it the GOOD bus.` | `audio/auditions_eleven/gus_2.mp3` (5.6 s) |
| 3 | The last bus doesn't leave. It sails. | `[quiet, grand, steady] The last bus doesn't leave. ...It sails.` | `audio/auditions_eleven/gus_3.mp3` (5.4 s) |

**Voice Design prompt (ElevenLabs structure, 302 characters):**

> Native English, American, weathered, regional working-class. Male, 60-66. Studio quality. Persona: proud night-bus driver. Emotion: dignified, deadpan, quietly funny. Low, gravelly, slightly cracked timbre. Slow, steady pacing, with pitch dropping at the end of every sentence like a stop on the route.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [gravelly, proud, slow] Twenty-eight nights I sailed that loop, like Odysseus... but with more potholes. [deadpan] Ten stops. One driver. No Wi-Fi. [chuckles] I've logged every rider. Names... faces... snacks.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **32%** (lower: performance over prompt accuracy), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.25 on the numeric scale) · similarity 0.75 · style **0.55** · speaker boost on · speed 0.90 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Bill - Wise, Mature, Balanced` (`pqHfZKP75CvOlQylNhV4`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** onsets g m h d w b + ar oh ul oo ag; low, slow, rounded. **Rough local audition (edge-tts, Microsoft neural; free):** `en-US-ChristopherNeural`, rate -16%, pitch -10Hz → `audio/auditions_rough/gus_1..3.mp3`.

### THE DEAN
*presides at the Hearing; pompous and persuasive; unnamed (C09 open)*

| | |
|---|---|
| **Age and energy** | late 50s; stuffy, rounded, unhurried |
| **Accent / texture** | round, plummy, a little nasal; the voice of a man who has practised in a mirror |
| **Pace** | measured, 0.94x; speeds up when flustered, then clears his throat |
| **Pitch** | mid-low; pitch climbs when he is cornered |
| **Reference vibe (no real actor)** | a very important man with a very small amount of evidence |
| **Audio-tag palette** | [pompous] [plummy] [self-satisfied] [smugly] [clears throat] [flustered] [dry] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | I have a sign. It says 'University.' That's evidence enough. | `[pompous, plummy, self-satisfied] I have a sign. It says 'University.' [smugly] That is evidence ENOUGH.` | `audio/auditions_eleven/dean_1.mp3` (6.3 s) |
| 2 | The bus is empty. I've seen it. Once. From a car. | `[stuffy, declarative] The bus is empty. I've seen it. [clears throat] Once. ...From a car.` | `audio/auditions_eleven/dean_2.mp3` (6.3 s) |
| 3 | A zero, while people boarded. Then the machine isn't accurate. It's merely confident. | `[flustered, then composed] A zero... while people boarded. [clears throat] Then the machine isn't ACCURATE. [dry] It's merely... confident.` | `audio/auditions_eleven/dean_3.mp3` (9.0 s) |

**Voice Design prompt (ElevenLabs structure, 314 characters):**

> Native English, British, formal and plummy (Received Pronunciation). Male, 55-62. Studio quality. Persona: pompous, self-satisfied dean. Emotion: smug, grand, easily flustered. Round, mid-low, slightly nasal timbre. Measured, theatrical pacing with dramatic pauses, speeding up and climbing in pitch when cornered.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [pompous, plummy] Order. ORDER. [self-satisfied] I have a sign. It says 'University.' [smugly] That is evidence ENOUGH. [clears throat] The bus is empty. I've seen it. Once. ...From a car.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **40%** (higher: the dialect has to be right), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.20 on the numeric scale) · similarity 0.75 · style **0.75** · speaker boost on · speed 0.97 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Arthur - Mature & Articulate` (`HUhzc6T3O7ac6SwrrqL2`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** onsets h b v m d g t + ur or en um ar; rounded, pompous, ends with a throat-clear 'hm'. **Rough local audition (edge-tts, Microsoft neural; free):** `en-GB-ThomasNeural`, rate -6%, pitch -2Hz → `audio/auditions_rough/dean_1..3.mp3`.

### COURT
*the voice that runs the Hearing's rules, meter and Recess (replaces the Herald)*

| | |
|---|---|
| **Age and energy** | ageless; a kind clerk |
| **Accent / texture** | clear, bright, slightly formal; a gavel is always nearby |
| **Pace** | even, 0.95x; deadpan; a smile on the funny lines |
| **Pitch** | mid; steady |
| **Reference vibe (no real actor)** | a very fair clerk who loves a good biscuit |
| **Audio-tag palette** | [dry] [official] [formal, amused] [solemn] [taps gavel] [hidden smile] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | The court has run out of patience and biscuits. Recess. | `[dry, official, hidden smile] The court has run out of patience... and biscuits. [taps gavel] Recess.` | `audio/auditions_eleven/court_1.mp3` (6.6 s) |
| 2 | By ancient custom, the defendant proposes a penalty. | `[formal, amused] By ancient custom... the defendant proposes a penalty.` | `audio/auditions_eleven/court_2.mp3` (4.8 s) |
| 3 | The vote is tied. By ancient custom, a tie goes to the defendant. Tabled. | `[solemn, then a flicker of mirth] The vote is tied. By ancient custom, a tie goes to the defendant. [taps gavel] Tabled.` | `audio/auditions_eleven/court_3.mp3` (7.9 s) |

**Voice Design prompt (ElevenLabs structure, 266 characters):**

> Native English, British, clear and gently formal. Female, 38-45. Studio quality. Persona: fair, dry court clerk. Emotion: calm, even, hidden amusement. Clear, bright, mid-pitched timbre. Even, deliberate pacing, deadpan, with a smile in the voice on the funny lines.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [dry, official] The court has run out of patience... and biscuits. [taps gavel] Recess. [formal, amused] By ancient custom... the defendant proposes a penalty. [solemn] The vote is tied. [taps gavel] Tabled.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **40%** (higher: the dialect has to be right), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.30 on the numeric scale) · similarity 0.75 · style **0.50** · speaker boost on · speed 0.97 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Aurora - British female resonant, wise` (`36vXZVpHB6kztsgZIQYZ`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** HERALD palette: onsets t d k v h r + a ah or ail o; even, clipped, formal. **Rough local audition (edge-tts, Microsoft neural; free):** `en-GB-SoniaNeural`, rate -6%, pitch -1Hz → `audio/auditions_rough/court_1..3.mp3`.

### INES*
*the librarian; dry, pleased with her own jokes, kind to readers*

| | |
|---|---|
| **Age and energy** | 50s; warm, crisp, amused |
| **Accent / texture** | light, slightly papery, a trace of a smile; clear at the back of a quiet room |
| **Pace** | brisk, 1.0x; slows for the quiet beats |
| **Pitch** | mid; rises on a joke, falls on a kindness |
| **Reference vibe (no real actor)** | a librarian who has read everything and thinks you will like it |
| **Audio-tag palette** | [brisk] [mischievously] [smug but kind] [sing-song] [softly] [warm] [gently] |

**Audition lines: plain and tagged** (the tagged text is exactly what was sent to v3)

| # | plain | tagged (v3) | clip |
|---|---|---|---|
| 1 | I'll just pop into the stacks. If I'm not back in a minute, assume the card catalog has eaten me again. | `[brisk, delighted with herself] I'll just pop into the stacks. [mischievously] If I'm not back in a minute... assume the card catalog has eaten me again.` | `audio/auditions_eleven/ines_1.mp3` (7.7 s) |
| 2 | Back for the first half, are we? The ink went home to the gods. I'll send a runner. | `[smug but kind] Back for the first half, are we? [sing-song] The ink went home to the gods. [warm] I'll send a runner.` | `audio/auditions_eleven/ines_2.mp3` (7.7 s) |
| 3 | Some people leave halfway through. They don't come back. I keep their bookmarks. | `[quiet, gentle, no joke] Some people leave halfway through. They don't come back. [softly] I keep their bookmarks.` | `audio/auditions_eleven/ines_3.mp3` (7.0 s) |

**Voice Design prompt (ElevenLabs structure, 253 characters):**

> Native English, British, bookish and warm. Female, 52-58. Studio quality. Persona: delighted, dry librarian. Emotion: amused, warm, sincere. Light, slightly papery, mid-pitched timbre. Brisk, crisp pacing that slows and softens on the quiet, kind lines.

**Preview text for Voice Design** (in character, with tags, longer for expressiveness):

> [brisk, delighted] I'll just pop into the stacks. [mischievously] If I'm not back in a minute... assume the card catalog has eaten me again. [quiet, gentle] Some people leave halfway through. [softly] I keep their bookmarks.

**Settings**

| where | setting |
|---|---|
| Voice Design | guidance scale **40%** (higher: the dialect has to be right), loudness default, quality phrase *Studio quality* is already in the prompt |
| TTS (target, for re-rolls and production) | model **eleven_v3** · stability **Creative** (about 0.20 on the numeric scale) · similarity 0.75 · style **0.70** · speaker boost on · speed 1.00 |
| TTS (what the clips were rendered with) | `eleven_v3`, voice defaults (the tool exposes no stability, style or speed) |

**Rendered with:** `Dot - Dry, Sarcastic Social Media Voice` (`VWH2c3eNaWZMOIq4VMUS`) · flow `mx37lvACrmCaxhd6Tn9G`.

**Gibberish (placeholder babble, for MELON):** no babble set yet: reuse the HERALD or Gus-light palette (t d k v h r + a ah or), soft and papery. **Rough local audition (edge-tts, Microsoft neural; free):** `en-GB-LibbyNeural`, rate -4%, pitch -2Hz → `audio/auditions_rough/ines_1..3.mp3`.

## Part 3 · Supporting cast (prompt, preview text, one signature line; not rendered)

Same structure. Not rendered yet, to stay at about 27 clips. All of them are placeholders until Issac approves real voices.

| voice | signature line | Voice Design prompt | preview text (tagged) | settings (v3 target) |
|---|---|---|---|---|
| **TANNER*** | Did you just call me a KNAVE? | Native English, American (General American). Male, 21-25. Studio quality. Persona: pompous senior in a sash. Emotion: big, bright, wobbling. Mid-high, trumpet-like timbre that is not sure of itself. Grand, declamatory pacing with a tiny wobble when it gets real. | [booming, regal] Did you just call me a KNAVE? [wobbling] ...I am the HIGH... [clears throat] ...the high-ish... knight of this staircase. | stability Creative (~0.15) · style 0.80 · guidance 28% · speed 1.05 · tags: [booming] [regal] [wobbling] [clears throat] [sheepish] |
| **PIP*** | I'd give you a sword, but I only have bread. | Native English, American (General American). Young adult, gender-neutral voice, 18-20. Studio quality. Persona: earnest first-year knight-fan. Emotion: eager, breathless, sincere. Light, mid-high timbre. Quick pacing with excited run-on sentences, never mocking and never silly. | [eager, breathless] I'd give you a sword, but I only have bread! [excited] It's a VERY good bread. [sincere, softly] ...Sir Jules. I mean it. | stability Creative (~0.20) · style 0.60 · guidance 28% · speed 1.08 · tags: [eager] [breathless] [excited] [sincere, softly] |
| **BENJI*** | Oat milk's on the left. Or right. ...Left. | Native English, American (General American). Male, 19-22. Studio quality. Persona: nervous barista trainee. Emotion: anxious, hopeful, endearing. Mid timbre that squeaks a little when worried. Quick pacing with self-corrections and half-restarts. | [nervous, rushed] Oat milk's on the left. Or right. [self-correcting] ...Left. [hopeful] Is that left? [sheepish laugh] It's my third week. | stability Creative (~0.20) · style 0.50 · guidance 28% · speed 1.08 · tags: [nervous] [rushed] [self-correcting] [sheepish laugh] [hopeful] |
| **THE ORACLE (CampusOS)** | The Oracle has seen your work. She says: 'Huh. Okay.' | Native English, mid-Atlantic, theatrical. Female, 45-60. Studio quality. Persona: polite, grand teaching computer. Emotion: stately, patient, a little fussy. Resonant mid timbre with a faint synthetic polish. Stately pacing with dry asides. | [stately, theatrical] The Oracle has seen your work. [dry] She says: [flat] 'Huh. Okay.' [fussy] Please take a ticket. | stability Creative (~0.25) · style 0.60 · guidance 35% · speed 0.95 · tags: [stately] [theatrical] [dry] [flat] [fussy] |
| **HERMES (lab hints)** | Fast version: loop, filter, divide. | Native English, American (General American). Male, 25-30. Studio quality. Persona: swift, smug courier god. Emotion: playful, quick, pleased with himself. Light, mid-high timbre. Fast, breezy pacing with a grin in the voice. | [fast, smug] Fast version: loop, filter, divide. [playful] Already delivered. [grinning] You're welcome. | stability Creative (~0.20) · style 0.70 · guidance 28% · speed 1.12 · tags: [fast] [smug] [playful] [grinning] |
| **OTTILIE* (gallery hints)** | Athena's owl is out. The right cards are glowing. Shh. | Native English, British or Irish, warm and homely. Female, 65-75. Studio quality. Persona: porch-sitting bus counter. Emotion: kind, a little stern, conspiratorial. Mellow, mid timbre. Unhurried pacing with confiding half-whispers. | [confiding whisper] Athena's owl is out. [warm] The right cards are glowing. [conspiratorial] Shh. | stability Creative (~0.30) · style 0.50 · guidance 35% · speed 0.92 · tags: [confiding whisper] [warm] [conspiratorial] [stern] |

**Gibberish for the supporting cast:**
- **TANNER*:** onsets br gr h v d m g b + o u a oh; big, trumpet-like, ends up
- **PIP*:** onsets p w b y g n + i ee a u o; light, quick
- **BENJI*:** onsets b n m + e i o; wobbly, many restarts (no set yet: use Pip's, lowered)
- **THE ORACLE (CampusOS):** CampusOS has no babble set: use a clean synth-like hum and Mara's low palette
- **HERMES (lab hints):** onsets f t v + a i e; fast, light, sparkly
- **OTTILIE* (gallery hints):** onsets m p d b w + ah o oo ee; warm, whispery

### Inspectors and the basement stages (file 16): one voice note each

| inspector | delivery | signature line |
|---|---|---|
| Ski | enthusiastic, loud and kind; clipboard that is a pizza-box lid | Floor: not sticky! Heroes have died in stickier mazes. |
| Amari | thorough and deadpan; a patient lecturer | I'm not mad. I'm just thorough. |
| Holland | laconic; says a pass like a favor | It's a pass. Don't push it. |
| Dana (RA) | by-the-book, dry, quietly funny | Boring. Approved. |
| Trey | cheerful, jealous, a house president | I felt that in my molars. |
| Pell (Fire Marshal) | flat, exasperated, fair | A throne is not an exit. |

Tag idea for all six inspectors: one tag per line at most (`[deadpan]`, `[flat]`, `[exasperated sigh]`, `[cheerful]`), no laughs; the humor is in the paperwork.

## Part 4 · Render log (Eleven v3, `audio/auditions_eleven/`)

All 27 clips: model `eleven_v3`, 1 generation each, flow `mx37lvACrmCaxhd6Tn9G`, voice defaults. Status: completed. Credits are what ElevenLabs reported per clip.

| clip | voice | tagged text sent | secs | session | credits |
|---|---|---|---|---|---|
| `jules_1.mp3` | Carl | `[dramatic, mock-heroic, projecting] UNHAND the satchel... [excited] foul KNAVE!` | 3.6 | `EOAoJTP6WI2OeUnwk9IT` | 79 |
| `jules_2.mp3` | Carl | `[deadpan, quietly pleased] Order is restored. The bag is safe. [dry chuckle] The cafe... may resume its latte.` | 6.6 | `GeOiStWoIbn5kZlCfSPx` | 110 |
| `jules_3.mp3` | Carl | `[dry, smirking] Hades called... [mischievously] He says the line for you is SHORT.` | 3.7 | `4BHfZ4C8LORtx9vZ3Di2` | 82 |
| `mara_a_1.mp3` | Jennifer | `[crisp, judge-like, a hint of amusement] Dramatic Bow. Nine out of ten. [dry] Fart... disqualified.` | 6.2 | `B0wgulQEYxaoKoOGa1pX` | 99 |
| `mara_a_2.mp3` | Jennifer | `[flat, businesslike] Thumbs up. Baseline. [slight sigh] Five out of ten.` | 3.2 | `lFrP4DHyX8uuO7KvPmtw` | 72 |
| `mara_a_3.mp3` | Jennifer | `[arch, secretly delighted] A salute? In my cafe? [softly] ...Permission granted.` | 6.5 | `dWFQ1jTyMBPGh9vreRFj` | 80 |
| `mara_b_1.mp3` | Julia | `[quiet, understated, a small nod in the voice] Fair.` | 1.0 | `oN5b6G2W1GPqJDLaFlrR` | 52 |
| `mara_b_2.mp3` | Julia | `[soft, low] That one... [quiet laugh] I like.` | 3.1 | `WAPgm6NquM4a51kg2BV2` | 45 |
| `mara_b_3.mp3` | Julia | `[whispers, warm] ...Thanks for riding.` | 1.4 | `8Ym7ybCCnFsbSmo1UzFp` | 38 |
| `theo_1.mp3` | Roger | `[deadpan, slow, deep] Respect. ...The couch respects you too.` | 4.2 | `bw5QOWfYdbjJqsyY3jvb` | 61 |
| `theo_2.mp3` | Roger | `[low, quiet, sincere] That's the whole trick.` | 1.4 | `vrbBrVuAWXw9LRu6ETDE` | 45 |
| `theo_3.mp3` | Roger | `[gently amused, unhurried] She's not mean. She's behind on her rent. [warm] What would you like to do?` | 7.4 | `uvbm7aXj8lM7nS6az2Vh` | 102 |
| `izack_1.mp3` | Callum | `[warm, wry, unhurried] Door's open. It always is. [sighs] The hinge needs calibrating... [soft laugh] I've given up.` | 7.8 | `zwxIVlZ7xMDD32jSKyMR` | 116 |
| `izack_2.mp3` | Callum | `[quiet, tender, ancient] That one's... waiting for somebody.` | 3.0 | `LKsm4X3CwXzQemYuNSSP` | 60 |
| `izack_3.mp3` | Callum | `[gently curious, playful] Don't tell me what the program DOES. [leaning in] Tell me what it's FOR.` | 4.7 | `qKbcuK7hFkKHU7qs5cZB` | 98 |
| `gus_1.mp3` | Bill | `[gravelly, proud, slow] I've logged every rider. Names... faces... [chuckles] snacks.` | 6.9 | `Lm7nCljCJbQTsr5YHMzr` | 85 |
| `gus_2.mp3` | Bill | `[low, deadpan] They call it the ghost bus. [warm] I call it the GOOD bus.` | 5.6 | `yFvcwlFATKPfVQmp0LHM` | 73 |
| `gus_3.mp3` | Bill | `[quiet, grand, steady] The last bus doesn't leave. ...It sails.` | 5.4 | `kiC8DWKISAIRiTfGY2IY` | 63 |
| `dean_1.mp3` | Arthur | `[pompous, plummy, self-satisfied] I have a sign. It says 'University.' [smugly] That is evidence ENOUGH.` | 6.3 | `huEghOEHhIPOoXaGtkKA` | 104 |
| `dean_2.mp3` | Arthur | `[stuffy, declarative] The bus is empty. I've seen it. [clears throat] Once. ...From a car.` | 6.3 | `4uLNg4r29NHk6Kl2ossG` | 90 |
| `dean_3.mp3` | Arthur | `[flustered, then composed] A zero... while people boarded. [clears throat] Then the machine isn't ACCURATE. [dry] It's merely... confident.` | 9.0 | `cGIH7dPeQuWRNEhfHmKs` | 139 |
| `court_1.mp3` | Aurora | `[dry, official, hidden smile] The court has run out of patience... and biscuits. [taps gavel] Recess.` | 6.6 | `OC9Mp583mMV9VoAAKey2` | 101 |
| `court_2.mp3` | Aurora | `[formal, amused] By ancient custom... the defendant proposes a penalty.` | 4.8 | `2aezT4OZ53rSC7GqiXML` | 71 |
| `court_3.mp3` | Aurora | `[solemn, then a flicker of mirth] The vote is tied. By ancient custom, a tie goes to the defendant. [taps gavel] Tabled.` | 7.9 | `cQr5tvPDdL95OC3oW8lP` | 120 |
| `ines_1.mp3` | Dot | `[brisk, delighted with herself] I'll just pop into the stacks. [mischievously] If I'm not back in a minute... assume the card catalog has eaten me again.` | 7.7 | `HDxkURtoMJDJGKM0xPc5` | 153 |
| `ines_2.mp3` | Dot | `[smug but kind] Back for the first half, are we? [sing-song] The ink went home to the gods. [warm] I'll send a runner.` | 7.7 | `ugGVgTbWU5E1A5ceeAdm` | 118 |
| `ines_3.mp3` | Dot | `[quiet, gentle, no joke] Some people leave halfway through. They don't come back. [softly] I keep their bookmarks.` | 7.0 | `6WjvXvwCOrw4qmgxWshy` | 114 |
| **total** | | | | | **2370** |

**Earlier plain renders (superseded):** before this revision I rendered 23 *plain* (untagged, default model) clips to the same flow. They are still in the flow for A/B comparison but were not downloaded (only `jules_1` is saved, in `audio/auditions_eleven_plain_v4/`). The tagged v3 set replaces them.

**Re-rolls:** none used. I cannot listen to audio on this box, so I could not judge "flat"; I only checked that every clip finished and that clip lengths fit the text (no clip is long enough to suggest the tags were read aloud). **Issac: flag any flat voices and I will use the one re-roll per character** (suggested fixes in the table below).

| if it sounds... | try |
|---|---|
| flat | add a second tag mid-line, push CAPS on the joke word, set stability to Creative and style to 0.7 in the UI |
| tag read out loud ("bracket laughs") | describe the quality instead: `[amused, warm voice]` rather than `[laughs]`; or drop the tag |
| too fast | add an ellipsis before the punchline, speed 0.9 |
| wrong age / wrong accent | switch the library voice, or run the Voice Design prompt above (3 previews per click, one voice slot when saved) |

## Part 5 · Rough local auditions (edge-tts), pacing check

Free Microsoft neural voices through `edge-tts` (installed in a venv at `/workspace/nb1_work/tts_venv`). Placeholders for pacing only; the ElevenLabs clips above supersede them.

| clip | voice | rate / pitch | secs | words | words per sec |
|---|---|---|---|---|---|
| `jules_1.mp3` | en-US-BrianNeural | +4% / +0Hz | 2.02 | 5 | 2.48 |
| `jules_2.mp3` | en-US-BrianNeural | +4% / +0Hz | 4.82 | 13 | 2.69 |
| `jules_3.mp3` | en-US-BrianNeural | +4% / +0Hz | 3.0 | 10 | 3.33 |
| `mara_a_1.mp3` | en-US-AvaNeural | +8% / -2Hz | 4.37 | 8 | 1.83 |
| `mara_a_2.mp3` | en-US-AvaNeural | +8% / -2Hz | 3.34 | 7 | 2.1 |
| `mara_a_3.mp3` | en-US-AvaNeural | +8% / -2Hz | 3.48 | 7 | 2.01 |
| `mara_b_1.mp3` | en-US-JennyNeural | -14% / -4Hz | 1.87 | 1 | 0.53 |
| `mara_b_2.mp3` | en-US-JennyNeural | -14% / -4Hz | 2.69 | 4 | 1.49 |
| `mara_b_3.mp3` | en-US-JennyNeural | -14% / -4Hz | 2.28 | 3 | 1.32 |
| `theo_1.mp3` | en-US-EricNeural | -12% / -3Hz | 4.68 | 6 | 1.28 |
| `theo_2.mp3` | en-US-EricNeural | -12% / -3Hz | 2.47 | 4 | 1.62 |
| `theo_3.mp3` | en-US-EricNeural | -12% / -3Hz | 7.18 | 14 | 1.95 |
| `izack_1.mp3` | en-IE-ConnorNeural | -12% / -5Hz | 8.52 | 12 | 1.41 |
| `izack_2.mp3` | en-IE-ConnorNeural | -12% / -5Hz | 2.83 | 5 | 1.77 |
| `izack_3.mp3` | en-IE-ConnorNeural | -12% / -5Hz | 5.38 | 12 | 2.23 |
| `gus_1.mp3` | en-US-ChristopherNeural | -16% / -10Hz | 6.65 | 7 | 1.05 |
| `gus_2.mp3` | en-US-ChristopherNeural | -16% / -10Hz | 5.66 | 12 | 2.12 |
| `gus_3.mp3` | en-US-ChristopherNeural | -16% / -10Hz | 5.18 | 7 | 1.35 |
| `dean_1.mp3` | en-GB-ThomasNeural | -6% / -2Hz | 6.26 | 10 | 1.6 |
| `dean_2.mp3` | en-GB-ThomasNeural | -6% / -2Hz | 6.84 | 11 | 1.61 |
| `dean_3.mp3` | en-GB-ThomasNeural | -6% / -2Hz | 7.73 | 13 | 1.68 |
| `court_1.mp3` | en-GB-SoniaNeural | -6% / -1Hz | 4.56 | 10 | 2.19 |
| `court_2.mp3` | en-GB-SoniaNeural | -6% / -1Hz | 4.3 | 8 | 1.86 |
| `court_3.mp3` | en-GB-SoniaNeural | -6% / -1Hz | 6.7 | 14 | 2.09 |
| `ines_1.mp3` | en-GB-LibbyNeural | -4% / -2Hz | 8.57 | 21 | 2.45 |
| `ines_2.mp3` | en-GB-LibbyNeural | -4% / -2Hz | 8.02 | 18 | 2.25 |
| `ines_3.mp3` | en-GB-LibbyNeural | -4% / -2Hz | 7.7 | 13 | 1.69 |

## Open questions for Issac

1. **Which stand-ins survive?** The library voices are fine for auditions; for production the docs say a Professional Voice Clone is the most consistent. A custom voice needs a real person's recorded consent. Not requested.
2. **v3 or v4 for the final pass?** v3 is more theatrical; v4 follows tags more reliably and is the docs' default. Worth a side-by-side on Izack and the dean.
3. **Izack's lilt:** "faint Irish" is in the prompt as a dialect hint. Keep, or go fully neutral so he sounds ageless?
4. **COURT and Ines are both British women** at different ages (38 to 45, 52 to 58). Different enough, or move one?
5. **Mara A and B are one actor in two modes** (loud-crisp vs quiet). C17 decides which is kept.

